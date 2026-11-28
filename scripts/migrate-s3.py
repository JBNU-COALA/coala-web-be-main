#!/usr/bin/env python3
"""Copy between independent S3 endpoints; never delete or replace existing objects.

Requires boto3 >= 1.42.0 for conditional PUT. Credentials come only from private env files. Stop writers before
the final copy/verify. This tool never changes the application's configuration.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import tempfile
import uuid
from urllib.parse import urlsplit

import boto3
from botocore.config import Config
from botocore.exceptions import BotoCoreError, ClientError


class MigrationError(Exception):
    pass


def read_env(path):
    values = {}
    for line in path.read_text().splitlines():
        if not line.strip() or line.lstrip().startswith('#') or '=' not in line:
            continue
        key, value = line.split('=', 1)
        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
            value = value[1:-1]
        values[key.strip()] = value
    return values


def client_from(values, endpoint_override=None):
    endpoint = endpoint_override or values['APP_S3_ENDPOINT']
    url = urlsplit(endpoint)
    if url.scheme not in {'http', 'https'} or not url.hostname or url.username or url.password or url.query:
        raise MigrationError('invalid_endpoint')
    client = boto3.client('s3', endpoint_url=endpoint, region_name=values.get('APP_S3_REGION', 'garage'),
                          aws_access_key_id=values['APP_S3_ACCESS_KEY'],
                          aws_secret_access_key=values['APP_S3_SECRET_KEY'],
                          config=Config(connect_timeout=5, read_timeout=60, proxies={},
                                        retries={'max_attempts': 1}, s3={'addressing_style': 'path'}))
    return client, values['APP_S3_BUCKET']


def inventory(client, bucket):
    client.head_bucket(Bucket=bucket)
    objects = {}
    for page in client.get_paginator('list_objects_v2').paginate(Bucket=bucket):
        for row in page.get('Contents', []):
            objects[row['Key']] = {'size': row['Size'], 'etag': row['ETag']}
    return objects


def stream_digest(body, output=None):
    sha = hashlib.sha256()
    size = 0
    try:
        for block in iter(lambda: body.read(1024 * 1024), b''):
            sha.update(block)
            size += len(block)
            if output is not None:
                output.write(block)
    finally:
        body.close()
    return size, sha.hexdigest()


def object_response(client, bucket, key, expected):
    # Source/destination modification during a read fails rather than passing a
    # mixed snapshot. ETag is a concurrency token, never a content hash here.
    return client.get_object(Bucket=bucket, Key=key, IfMatch=expected['etag'])


def conditional_create_supported(client, bucket):
    """Check semantics, not just accepted headers; clean up only our random key."""
    key = '__coala_migration_probe/' + uuid.uuid4().hex
    created = False
    try:
        client.put_object(Bucket=bucket, Key=key, Body=b'first', IfNoneMatch='*')
        created = True
        try:
            client.put_object(Bucket=bucket, Key=key, Body=b'second', IfNoneMatch='*')
        except ClientError as error:
            if error.response['ResponseMetadata']['HTTPStatusCode'] == 412:
                return True
            raise
        return False
    finally:
        if created:
            client.delete_object(Bucket=bucket, Key=key)


def assert_missing(client, bucket, key):
    try:
        client.head_object(Bucket=bucket, Key=key)
    except ClientError as error:
        if error.response['ResponseMetadata']['HTTPStatusCode'] == 404:
            return
        raise
    raise MigrationError('target_changed_before_upload_no_overwrite')


def transfer(source, source_bucket, target, target_bucket, mode, progress=None):
    if source.meta.endpoint_url.rstrip('/') == target.meta.endpoint_url.rstrip('/') and source_bucket == target_bucket:
        raise MigrationError('source_equals_target')
    # Probe the target first: an unreachable target never triggers source reads.
    before_target = inventory(target, target_bucket)
    before_source = inventory(source, source_bucket)
    result = {'mode': mode, 'source_objects': len(before_source),
              'source_bytes': sum(v['size'] for v in before_source.values()),
              'target_objects_before': len(before_target), 'copied': 0, 'verified': 0}
    if mode == 'probe':
        return result
    if set(before_target) - set(before_source):
        raise MigrationError('target_has_extra_objects_review_before_migration')
    if mode == 'verify' and set(before_source) != set(before_target):
        raise MigrationError('target_inventory_incomplete')
    expected_target = dict(before_target)
    for key, record in sorted(before_source.items()):
        response = object_response(source, source_bucket, key, record)
        if key in before_target:
            source_hash = stream_digest(response['Body'])
        else:
            # Disk usage is at most one object, not the entire bucket.
            with tempfile.TemporaryFile() as tmp:
                source_hash = stream_digest(response['Body'], tmp)
                if source_hash[0] != record['size']:
                    raise MigrationError('source_size_changed')
                tmp.seek(0)
                assert_missing(target, target_bucket, key)
                metadata = {k: response[k] for k in ['ContentType', 'CacheControl', 'ContentDisposition',
                            'ContentEncoding', 'ContentLanguage', 'Expires', 'Metadata'] if k in response}
                target.put_object(Bucket=target_bucket, Key=key, Body=tmp, IfNoneMatch='*',
                                  ContentLength=source_hash[0], **metadata)
            head = target.head_object(Bucket=target_bucket, Key=key)
            expected_target[key] = {'size': head['ContentLength'], 'etag': head['ETag']}
            result['copied'] += 1
        target_response = object_response(target, target_bucket, key, expected_target[key])
        target_hash = stream_digest(target_response['Body'])
        if source_hash[0] != record['size'] or source_hash != target_hash:
            raise MigrationError('content_sha256_mismatch_existing_target_not_overwritten')
        result['verified'] += 1
        if progress and result['verified'] % 100 == 0:
            progress({'verified': result['verified'], 'copied': result['copied'], 'total': len(before_source)})
    if inventory(source, source_bucket) != before_source:
        raise MigrationError('source_changed_stop_writers_and_retry')
    if inventory(target, target_bucket) != expected_target:
        raise MigrationError('target_changed_stop_writers_and_retry')
    result['status'] = 'verified'
    return result


def main():
    os.umask(0o077)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=['probe', 'copy', 'verify'])
    parser.add_argument('--source-env', type=Path, required=True)
    parser.add_argument('--target-env', type=Path, required=True)
    parser.add_argument('--source-endpoint', help='Optional reachable address for the original internal service')
    parser.add_argument('--report', type=Path)
    parser.add_argument('--exclusive-target', action='store_true',
                        help='Target is reserved for this migration with ALL other writers stopped; '
                             'required when the server does not enforce conditional PUT')
    args = parser.parse_args()
    try:
        source, source_bucket = client_from(read_env(args.source_env), args.source_endpoint)
        target, target_bucket = client_from(read_env(args.target_env))
        if args.mode == 'copy' and 'IfNoneMatch' not in target.meta.service_model.operation_model('PutObject').input_shape.members:
            raise MigrationError('conditional_put_sdk_required_install_boto3_1_42_0_or_newer')
        conditional = None
        if args.mode == 'copy':
            conditional = conditional_create_supported(target, target_bucket)
            if not conditional and not args.exclusive_target:
                raise MigrationError('target_lacks_conditional_put_stop_other_writers_and_use_exclusive_target')
        result = transfer(source, source_bucket, target, target_bucket, args.mode,
                          progress=lambda event: print(json.dumps(event), flush=True))
        result.update(conditional_put_enforced=conditional, exclusive_target=args.exclusive_target)
        print(json.dumps(result, indent=2))
        if args.report:
            args.report.write_text(json.dumps(result, indent=2) + '\n')
            args.report.chmod(0o600)
    except MigrationError as error:
        raise SystemExit(str(error)) from None
    except KeyboardInterrupt:
        raise SystemExit('migration_interrupted: rerun to verify and resume copied objects') from None
    except (BotoCoreError, ClientError, OSError, KeyError, ValueError) as error:
        # Do not log request URLs, credentials, headers or server error bodies.
        raise SystemExit('migration_failed:' + type(error).__name__) from None


if __name__ == '__main__':
    main()
