import importlib.util
import hashlib
import io
from pathlib import Path
from types import SimpleNamespace
import unittest
from unittest.mock import Mock
from botocore.exceptions import ClientError

spec = importlib.util.spec_from_file_location('migrate_s3', Path(__file__).with_name('migrate-s3.py'))
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)


class MemoryS3:
    def __init__(self, url, objects, etag_prefix=''):
        self.meta = SimpleNamespace(endpoint_url=url)
        self.objects = dict(objects)
        self.etag_prefix = etag_prefix
        self.puts = []

    def etag(self, key):
        return self.etag_prefix + hashlib.sha256(self.objects[key]).hexdigest()

    def head_bucket(self, **kwargs):
        pass

    def get_paginator(self, name):
        return SimpleNamespace(paginate=lambda **kwargs: [{'Contents': [
            {'Key': key, 'Size': len(body), 'ETag': self.etag(key)} for key, body in self.objects.items()]}])

    def get_object(self, Bucket, Key, IfMatch):
        if IfMatch != self.etag(Key):
            raise m.MigrationError('modified during read')
        return {'Body': io.BytesIO(self.objects[Key]), 'ContentType': 'application/pdf',
                'Metadata': {'origin': 'fixture'}}

    def put_object(self, Bucket, Key, Body, ContentLength, IfNoneMatch, **metadata):
        assert IfNoneMatch == '*'
        if Key in self.objects:
            raise m.MigrationError('precondition failed')
        self.objects[Key] = Body.read()
        assert len(self.objects[Key]) == ContentLength
        self.puts.append((Key, metadata))

    def head_object(self, Bucket, Key):
        if Key not in self.objects:
            raise ClientError({'Error': {'Code': '404'}, 'ResponseMetadata': {'HTTPStatusCode': 404}}, 'HeadObject')
        return {'ContentLength': len(self.objects[Key]), 'ETag': self.etag(Key)}


class StorageMigrationTests(unittest.TestCase):
    def test_server_ignoring_conditional_header_is_detected_and_probe_removed(self):
        client = Mock()
        self.assertFalse(m.conditional_create_supported(client, 'bucket'))
        self.assertEqual(2, client.put_object.call_count)
        key = client.put_object.call_args_list[0].kwargs['Key']
        client.delete_object.assert_called_once_with(Bucket='bucket', Key=key)

    def test_server_enforcing_conditional_header_is_detected_and_probe_removed(self):
        client = Mock()
        client.put_object.side_effect = [None, ClientError({'Error': {'Code': 'PreconditionFailed'},
            'ResponseMetadata': {'HTTPStatusCode': 412}}, 'PutObject')]
        self.assertTrue(m.conditional_create_supported(client, 'bucket'))
        self.assertEqual(1, client.delete_object.call_count)

    def test_target_appearing_after_inventory_is_not_overwritten(self):
        source = MemoryS3('http://source', {'a': b'a'})
        target = MemoryS3('http://target', {})
        original = source.get_object

        def raced(**kwargs):
            target.objects['a'] = b'external'
            return original(**kwargs)

        source.get_object = raced
        with self.assertRaisesRegex(m.MigrationError, 'target_changed_before_upload'):
            m.transfer(source, 'bucket', target, 'bucket', 'copy')
        self.assertEqual(b'external', target.objects['a'])
        self.assertEqual([], target.puts)

    def test_copy_preserves_payload_metadata_and_resumes_without_reupload(self):
        source = MemoryS3('http://source', {'a': b'first', 'b': b'second'})
        target = MemoryS3('http://target', {}, 'different-etag-format:')
        result = m.transfer(source, 'bucket', target, 'bucket', 'copy')
        self.assertEqual((2, 2, 'verified'), (result['copied'], result['verified'], result['status']))
        self.assertEqual(source.objects, target.objects)
        self.assertEqual('application/pdf', target.puts[0][1]['ContentType'])
        self.assertEqual({'origin': 'fixture'}, target.puts[0][1]['Metadata'])
        result = m.transfer(source, 'bucket', target, 'bucket', 'copy')
        self.assertEqual((0, 2), (result['copied'], result['verified']))

    def test_existing_different_bytes_are_not_overwritten_even_at_same_size(self):
        source = MemoryS3('http://source', {'a': b'first'})
        target = MemoryS3('http://target', {'a': b'other'})
        with self.assertRaisesRegex(m.MigrationError, 'sha256_mismatch'):
            m.transfer(source, 'bucket', target, 'bucket', 'copy')
        self.assertEqual(b'other', target.objects['a'])
        self.assertEqual([], target.puts)

    def test_unrelated_target_objects_are_preserved_and_block_cutover(self):
        source = MemoryS3('http://source', {'a': b'a'})
        target = MemoryS3('http://target', {'other': b'b'})
        with self.assertRaisesRegex(m.MigrationError, 'extra_objects'):
            m.transfer(source, 'bucket', target, 'bucket', 'copy')
        self.assertEqual({'other': b'b'}, target.objects)

    def test_verify_never_writes_and_rejects_missing_objects(self):
        source = MemoryS3('http://source', {'a': b'a'})
        target = MemoryS3('http://target', {})
        with self.assertRaisesRegex(m.MigrationError, 'incomplete'):
            m.transfer(source, 'bucket', target, 'bucket', 'verify')
        self.assertEqual([], target.puts)

    def test_source_mutation_is_detected_after_copy(self):
        source = MemoryS3('http://source', {'a': b'a'})
        target = MemoryS3('http://target', {})
        original = target.put_object

        def mutate(**kwargs):
            original(**kwargs)
            source.objects['new'] = b'new'

        target.put_object = mutate
        with self.assertRaisesRegex(m.MigrationError, 'source_changed'):
            m.transfer(source, 'bucket', target, 'bucket', 'copy')

    def test_same_endpoint_and_bucket_is_rejected(self):
        store = MemoryS3('http://same', {'a': b'a'})
        with self.assertRaisesRegex(m.MigrationError, 'source_equals_target'):
            m.transfer(store, 'bucket', store, 'bucket', 'copy')


if __name__ == '__main__':
    unittest.main()
