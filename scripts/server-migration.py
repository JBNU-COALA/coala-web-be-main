#!/usr/bin/env python3
"""Private migration bundles. No secrets are printed or committed.

online is a preliminary copy; stopped is the final copy after ALL writers stop.
This tool never stops services, starts services, or restores a database itself.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tarfile
import uuid
from datetime import datetime, timezone
from urllib.parse import urlsplit, parse_qs
from storage_config import external_storage, read_values, storage_compose_files

ROOT = Path(__file__).resolve().parents[1]
PROJECT = 'coala-web-be-main'
VOLUMES = ['hermes-data', 'contest-data', 'object-data', 'redis-data', 'hermes-budget']
HELPER = 'alpine:3.20'
DOCKER = 'docker'


def run(args, **kwargs):
    return subprocess.run(args, check=True, **kwargs)


def output(args, **kwargs):
    return subprocess.check_output(args, text=True, **kwargs).strip()


def compose(source):
    for cmd in [['/snap/bin/docker', 'compose'], ['docker', 'compose'], ['docker-compose']]:
        if shutil.which(cmd[0]) and subprocess.run(cmd + ['version'], stdout=subprocess.DEVNULL,
                                                  stderr=subprocess.DEVNULL).returncode == 0:
            return cmd
    raise RuntimeError('Docker Compose is required')


def config(source):
    return json.loads(output(compose(source) + ['config', '--format', 'json'], cwd=source))


def digest(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda: f.read(4 * 1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


def pg_environment(env):
    u = urlsplit(env['DB_URL'].removeprefix('jdbc:'))
    if u.scheme != 'postgresql' or not u.hostname:
        raise ValueError('Expected a JDBC PostgreSQL DB_URL')
    result = os.environ.copy()
    result.update(PGHOST=u.hostname, PGPORT=str(u.port or 5432),
                  PGDATABASE=u.path.lstrip('/'), PGUSER=env['DB_USERNAME'],
                  PGPASSWORD=env['DB_PASSWORD'], PGCONNECT_TIMEOUT='15')
    query = parse_qs(u.query)
    for key in ['sslmode', 'sslcert', 'sslkey', 'sslrootcert']:
        if key in query:
            result['PG' + key.upper()] = query[key][-1]
    return result


def private_copy(src, dest):
    shutil.copyfile(src, dest)
    dest.chmod(0o600)


def write_json(path, obj):
    path.write_text(json.dumps(obj, indent=2, ensure_ascii=False) + '\n')


def stream_to_file(command, path, **kwargs):
    with path.open('wb') as f:
        run(command, stdout=f, **kwargs)


def archive_mount(source, path):
    # Binary tar output must NEVER also enter Docker's json-file logs: escaping
    # binary data can consume many times the archive's size on the source disk.
    name = 'coala-migration-' + uuid.uuid4().hex
    try:
        stream_to_file([DOCKER, 'run', '--name', name, '--rm', '--log-driver', 'none',
                        '--network', 'none', '-v', str(source) + ':/data:ro', HELPER,
                        'tar', '-czf', '-', '-C', '/data', '.'], path)
    finally:
        # Only this invocation's helper; also handles disk-full/client errors.
        subprocess.run([DOCKER, 'rm', '-f', name], stdout=subprocess.DEVNULL,
                       stderr=subprocess.DEVNULL)


def host_archive(path, sources):
    # No frontend trees, home credentials, caches, or operating-system binaries.
    with tarfile.open(path, 'w:gz') as tar:
        for src in sources:
            if src.exists():
                tar.add(src, arcname=str(src).lstrip('/'), recursive=True)


def agent_source_metadata(source, pinned):
    """Require the reviewed companion checkout before starting any data export."""
    source = source.resolve()
    if Path(output(['git', '-C', str(source), 'rev-parse', '--show-toplevel'])).resolve() != source:
        raise RuntimeError('Agent source must be a repository root')
    commit = output(['git', '-C', str(source), 'rev-parse', 'HEAD'])
    if commit != pinned['commit']:
        raise RuntimeError('Agent checkout differs from migration-sources.json; checkout the pinned commit')
    if output(['git', '-C', str(source), 'status', '--porcelain']):
        raise RuntimeError('Agent checkout has uncommitted files; refusing an incomplete source export')
    return {**pinned, 'archive': 'agent-source.tar.gz', 'bundle': 'agent-source.bundle'}


def export_agent_source(source, dest, metadata):
    stream_to_file(['git', '-C', str(source), 'archive', '--format=tar.gz', metadata['commit']],
                   dest / metadata['archive'])
    run(['git', '-C', str(source), 'bundle', 'create', str(dest / metadata['bundle']), 'HEAD'],
        stdout=subprocess.DEVNULL)
    # Fail if HEAD changed between validation and the bundle operation.
    head = output(['git', 'bundle', 'list-heads', str(dest / metadata['bundle'])])
    if head != metadata['commit'] + ' HEAD':
        raise RuntimeError('Agent checkout changed during source export')


def required_volumes(all_volumes, services):
    names = [PROJECT + '_' + name for name in VOLUMES]
    if external_storage(services.get('coala-web-be-main', {}).get('environment', {})):
        names.remove(PROJECT + '_object-data')
    # Support the integrated overlay and the standalone agent deployment.
    for name in [PROJECT + '_agent-state', 'coala-agent_state']:
        if name in all_volumes or (name == PROJECT + '_agent-state' and 'coala-agent' in services):
            names.append(name)
    if PROJECT + '_maintenance-state' in all_volumes or 'maintenance-worker' in services:
        names.append(PROJECT + '_maintenance-state')
    return names


def restored_runtime(values):
    overrides = {'COMPOSE_FILE': storage_compose_files('docker-compose.yml:compose.migration.yml', values)}
    profiles = [p.strip() for p in values.get('COMPOSE_PROFILES', '').split(',') if p.strip()]
    if 'agent' in profiles:
        overrides['COMPOSE_FILE'] += ':../coala-agent/deploy/compose.backend.yml'
        overrides['COALA_AGENT_SOURCE'] = '../coala-agent'
    if 'maintenance' in profiles:
        overrides['COMPOSE_FILE'] += ':compose.maintenance.yml'
        overrides['COALA_MAINTENANCE_SOURCE'] = '.'
    return overrides


def backup(args):
    source = args.source.resolve()
    dest = args.bundle.resolve()
    if dest.exists():
        raise RuntimeError('Bundle path must not already exist')
    pinned = json.loads((ROOT / 'migration-sources.json').read_text())['coala-agent']
    agent_source = (getattr(args, 'agent_source', None) or source.parent / 'coala-agent').resolve()
    agent_metadata = agent_source_metadata(agent_source, pinned)
    cfg = config(source)
    ids = output([DOCKER, 'ps', '-aq']).split()
    containers = json.loads(output([DOCKER, 'inspect', *ids])) if ids else []
    all_volumes = output([DOCKER, 'volume', 'ls', '-q']).split()
    required = required_volumes(all_volumes, cfg['services'])
    if not set(required).issubset(all_volumes):
        raise RuntimeError('Required source volumes missing; refusing an incomplete backup')
    selected = all_volumes if args.all_volumes else required
    running = [c['Name'].lstrip('/') for c in containers if c['State']['Running'] and
               (c['Config'].get('Labels', {}).get('com.docker.compose.project') == PROJECT or
                any(m.get('Name') in selected for m in c['Mounts']))]
    if args.mode == 'stopped' and running:
        raise RuntimeError('Stop all writers first: ' + ', '.join(running))
    # Validate source bind mounts BEFORE producing a bundle.
    mounts = cfg['services']['coala-web-be-main']['volumes']
    uploads = next(Path(m['source']) for m in mounts if m['target'] == '/data/uploads')
    external = external_storage(cfg['services']['coala-web-be-main']['environment'])
    garage = None if external else next(Path(m['source']) for m in cfg['services']['object-storage']['volumes']
                                       if m['target'] == '/etc/garage.toml')
    for p in [uploads, source / '.env'] + ([garage] if garage else []):
        if not p.exists():
            raise RuntimeError('Required source path missing: ' + str(p))
    pg_env = pg_environment(cfg['services']['coala-web-be-main']['environment'])
    run(['pg_dump', '--version'], stdout=subprocess.DEVNULL)
    dest.mkdir(mode=0o700, parents=True)
    # COMPLETE is written only after every archive and checksum succeeds.
    private_copy(source / '.env', dest / 'backend.env')
    if garage:
        private_copy(garage, dest / 'garage.toml')
    manifest = {'format': 3, 'created_utc': datetime.now(timezone.utc).isoformat(),
                'storage': {'mode': 'external' if external else 'local',
                            'objects_in_bundle': not external},
                'mode': args.mode, 'running_writers': running, 'project': PROJECT,
                'commit': output(['git', '-C', str(ROOT), 'rev-parse', 'HEAD']),
                'agent_repository': agent_metadata,
                'required_volumes': required, 'volumes': selected,
                'excluded': ['coala-web-fe', 'coala-web-fe-research', 'home login credentials'],
                'database': 'postgres.dump; source external DB is not changed',
                'containers': [{'name': c['Name'], 'image': c['Config']['Image'],
                                'image_id': c['Image'], 'mounts': c['Mounts'],
                                'running': c['State']['Running']} for c in containers]}
    write_json(dest / 'manifest.json', manifest)
    print('Exporting PostgreSQL snapshot...', flush=True)
    run(['pg_dump', '--format=custom', '--no-owner', '--no-acl',
         '--file=' + str(dest / 'postgres.dump')], env=pg_env)
    run(['pg_restore', '--list', str(dest / 'postgres.dump')], stdout=subprocess.DEVNULL)
    stream_to_file(['git', '-C', str(ROOT), 'archive', '--format=tar.gz', 'HEAD'], dest / 'source.tar.gz')
    run(['git', '-C', str(ROOT), 'bundle', 'create', str(dest / 'source.bundle'), 'HEAD'],
        stdout=subprocess.DEVNULL)
    export_agent_source(agent_source, dest, agent_metadata)
    print('Archiving uploads and supplementary server files...', flush=True)
    # Uploads may be owned by the backend container's root UID. Read through a
    # read-only helper mount instead of changing permissions on production data.
    archive_mount(uploads, dest / 'uploads.tar.gz')
    host_archive(dest / 'supplementary.tar.gz', [source.parent / 'coala-runtime-ops',
                 source.parent / 'coala-harness-check', source.parent / 'backup',
                 source / '.claude', Path('/etc/nginx'), Path('/etc/lighttpd'),
                 Path('/etc/systemd/system'), Path('/etc/cron.d'), Path('/etc/crontab'),
                 Path('/var/www')])
    # Capture host-level PostgreSQL (if installed) separately; do not replay onto app DB.
    if args.host_postgres:
        stream_to_file(['sudo', '-n', '-u', 'postgres', 'pg_dumpall'], dest / 'host-postgres.sql')
    crontab = subprocess.run(['crontab', '-l'], capture_output=True, text=True)
    if crontab.returncode == 0:
        (dest / 'user-crontab.txt').write_text(crontab.stdout)
    for name in selected:
        print('Archiving volume ' + name, flush=True)
        archive_mount(name, dest / (name + '.tar.gz'))
    records = {p.name: digest(p) for p in sorted(dest.iterdir()) if p.is_file()}
    write_json(dest / 'checksums.json', records)
    (dest / 'COMPLETE').write_text(args.mode + '\n')
    print('Bundle complete: ' + str(dest), flush=True)
    if args.mode == 'online':
        print('PRELIMINARY ONLINE COPY: final cutover requires a stopped backup; live files may differ.')


def verify(bundle):
    if not (bundle / 'COMPLETE').is_file():
        raise RuntimeError('Incomplete bundle')
    records = json.loads((bundle / 'checksums.json').read_text())
    for name, expected in records.items():
        if Path(name).name != name or digest(bundle / name) != expected:
            raise RuntimeError('Checksum mismatch: ' + name)
    manifest = json.loads((bundle / 'manifest.json').read_text())
    required = ['manifest.json', 'backend.env', 'uploads.tar.gz',
                'postgres.dump', 'source.tar.gz', 'source.bundle', 'supplementary.tar.gz']
    if manifest.get('format', 1) < 3 or manifest.get('storage', {}).get('mode') != 'external':
        required.append('garage.toml')
    required += [v + '.tar.gz' for v in manifest['volumes']]
    if manifest.get('format', 1) >= 2:
        if not manifest.get('agent_repository'):
            raise RuntimeError('Missing agent repository in migration manifest')
        required += ['agent-source.tar.gz', 'agent-source.bundle']
    if not set(required).issubset(records):
        raise RuntimeError('Missing required checksum entries')
    print('Verified ' + str(len(records)) + ' files; mode=' + manifest['mode'])
    return manifest


def restore(args):
    bundle = args.bundle.resolve()
    manifest = verify(bundle)
    if manifest['mode'] != 'stopped' and not args.allow_online:
        raise RuntimeError('Online bundles are rehearsal-only; use --allow-online for a rehearsal')
    target = args.target.resolve()
    private = target / '.migration'
    names = manifest['required_volumes']
    if private.exists():
        raise RuntimeError('Target .migration already exists; refusing to overwrite')
    existing = set(output([DOCKER, 'volume', 'ls', '-q']).split())
    if existing.intersection(names):
        raise RuntimeError('Target volumes already exist; use a fresh Docker host')
    # Never extract auxiliary host configuration automatically.
    if not (target / 'compose.migration.yml').is_file():
        raise RuntimeError('Clone the migration branch into --target first')
    if (target / '.env').exists():
        raise RuntimeError('Target .env already exists; refusing to overwrite')
    text = (bundle / 'backend.env').read_text()
    runtime = restored_runtime(read_values(text))
    if 'COALA_MAINTENANCE_SOURCE' in runtime and not (target / 'compose.maintenance.yml').is_file():
        raise RuntimeError('Maintenance overlay missing from target checkout')
    if external_storage(read_values(text)) and not (target / 'compose.storage-external.yml').is_file():
        raise RuntimeError('External storage overlay missing from target checkout')
    private.mkdir(mode=0o700)
    upload_dir = private / 'uploads'
    upload_dir.mkdir()
    # Preserve UID/GID via Docker; input is our checksum-verified trusted archive.
    with (bundle / 'uploads.tar.gz').open('rb') as f:
        run([DOCKER, 'run', '--rm', '-i', '--network', 'none',
             '-v', str(upload_dir) + ':/data', HELPER,
             'tar', '-xzpf', '-', '-C', '/data'], stdin=f)
    for name in names:
        run([DOCKER, 'volume', 'create', name], stdout=subprocess.DEVNULL)
        with (bundle / (name + '.tar.gz')).open('rb') as f:
            run([DOCKER, 'run', '--rm', '-i', '--network', 'none',
                 '-v', name + ':/data', HELPER, 'tar', '-xzpf', '-', '-C', '/data'], stdin=f)
    if (bundle / 'garage.toml').exists():
        private_copy(bundle / 'garage.toml', private / 'garage.toml')
    overrides = {'COMPOSE_PROJECT_NAME': PROJECT,
                 'HERMES_PRESERVE_STATE': 'true',
                 **runtime,
                 'APP_STORAGE_HOST_PATH': str(upload_dir),
                 'APP_OBJECT_CONFIG_PATH': str(private / 'garage.toml')}
    lines = [line for line in text.splitlines() if line.split('=', 1)[0].strip() not in overrides]
    lines += [key + '=' + value for key, value in overrides.items()]
    (target / '.env').write_text('\n'.join(lines) + '\n')
    (target / '.env').chmod(0o600)
    print('Files restored. No services started. Retain DB_URL if keeping the existing DB; restore the dump only into a NEW empty DB.')
    if external_storage(read_values(text)):
        print('External S3 objects remain on their server; allow the new app server source IP before startup.')
    print('Legacy/anonymous volumes and supplementary files remain archived for manual review.')
    if manifest.get('agent_repository'):
        print('Agent source is in agent-source.bundle; clone the pinned companion checkout before enabling its profile.')


def main():
    os.umask(0o077)
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command', required=True)
    p = sub.add_parser('backup')
    p.add_argument('--source', type=Path, default=ROOT)
    p.add_argument('--agent-source', type=Path, help='Pinned coala-agent checkout; defaults to a sibling of --source')
    p.add_argument('--bundle', type=Path, required=True)
    p.add_argument('--mode', choices=['online', 'stopped'], required=True)
    p.add_argument('--all-volumes', action='store_true')
    p.add_argument('--host-postgres', action='store_true')
    p = sub.add_parser('verify')
    p.add_argument('--bundle', type=Path, required=True)
    p = sub.add_parser('restore')
    p.add_argument('--bundle', type=Path, required=True)
    p.add_argument('--target', type=Path, default=ROOT)
    p.add_argument('--allow-online', action='store_true')
    args = parser.parse_args()
    try:
        if args.command == 'backup':
            backup(args)
        elif args.command == 'verify':
            verify(args.bundle)
        else:
            restore(args)
    except (RuntimeError, ValueError, OSError, subprocess.CalledProcessError) as e:
        print('Migration failed: ' + str(e), file=sys.stderr)
        sys.exit(1)


if __name__ == '__main__':
    main()
