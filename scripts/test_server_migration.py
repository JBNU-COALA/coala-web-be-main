import importlib.util
import json
import subprocess
import tarfile
from pathlib import Path
import tempfile
import unittest
from types import SimpleNamespace
from unittest.mock import patch

spec = importlib.util.spec_from_file_location('migration', Path(__file__).with_name('server-migration.py'))
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)


class MigrationTests(unittest.TestCase):
    def test_maintenance_schedule_volume_and_portable_overlay_are_preserved(self):
        volume = m.PROJECT + '_maintenance-state'
        self.assertIn(volume, m.required_volumes([volume], {}))
        self.assertIn(volume, m.required_volumes([], {'maintenance-worker': {}}))
        runtime = m.restored_runtime({'COMPOSE_PROFILES': 'agent,maintenance',
                                      'COALA_MAINTENANCE_SOURCE': '/old/worktree'})
        self.assertTrue(runtime['COMPOSE_FILE'].endswith(':compose.maintenance.yml'))
        self.assertEqual('.', runtime['COALA_MAINTENANCE_SOURCE'])

    def test_integrated_agent_restore_preserves_profile_with_portable_source_path(self):
        values = {'COMPOSE_PROFILES': 'research,agent', 'COALA_AGENT_SOURCE': '/old/host/coala-agent',
                  'APP_S3_ENDPOINT': 'http://db.example:10106'}
        overrides = m.restored_runtime(values)
        self.assertEqual('docker-compose.yml:compose.migration.yml:compose.storage-external.yml:../coala-agent/deploy/compose.backend.yml', overrides['COMPOSE_FILE'])
        self.assertEqual('../coala-agent', overrides['COALA_AGENT_SOURCE'])

    def test_inactive_agent_is_not_enabled_during_restore(self):
        overrides = m.restored_runtime({'COMPOSE_PROFILES': 'research'})
        self.assertEqual({'COMPOSE_FILE': 'docker-compose.yml:compose.migration.yml'}, overrides)

    def test_external_storage_does_not_require_retired_local_volume(self):
        services = {'coala-web-be-main': {'environment': {'APP_S3_ENDPOINT': 'http://db.example:10106'}}}
        names = m.required_volumes([], services)
        self.assertNotIn(m.PROJECT + '_object-data', names)
        self.assertIn(m.PROJECT + '_contest-data', names)
        self.assertIn(m.PROJECT + '_hermes-data', names)

    def test_external_bundle_restore_keeps_endpoint_without_starting_local_storage(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            bundle = root / 'bundle'
            bundle.mkdir()
            self.bundle(bundle)
            manifest = json.loads((bundle / 'manifest.json').read_text())
            manifest.update(format=3, storage={'mode': 'external', 'objects_in_bundle': False},
                            agent_repository={'commit': 'fixture'})
            m.write_json(bundle / 'manifest.json', manifest)
            (bundle / 'garage.toml').unlink()
            (bundle / 'backend.env').write_text('APP_S3_ENDPOINT=http://db.example:10106\nDB_URL=jdbc:postgresql://db.example:13106/app\n')
            for name in ('agent-source.tar.gz', 'agent-source.bundle'):
                (bundle / name).write_text('fixture')
            m.write_json(bundle / 'checksums.json', {p.name: m.digest(p) for p in bundle.iterdir()
                                                    if p.name not in ('checksums.json', 'COMPLETE')})
            target = root / 'target'
            target.mkdir()
            (target / 'compose.migration.yml').write_text('{}')
            (target / 'compose.storage-external.yml').write_text('{}')
            with patch.object(m, 'output', return_value=''), patch.object(m, 'run') as run:
                m.restore(SimpleNamespace(bundle=bundle, target=target, allow_online=False))
            result = (target / '.env').read_text()
            self.assertIn('APP_S3_ENDPOINT=http://db.example:10106', result)
            self.assertIn('DB_URL=jdbc:postgresql://db.example:13106/app', result)
            self.assertIn('COMPOSE_FILE=docker-compose.yml:compose.migration.yml:compose.storage-external.yml', result)
            self.assertFalse((target / '.migration/garage.toml').exists())
            self.assertTrue(all('up' not in call.args[0] for call in run.call_args_list))

    def test_agent_source_export_roundtrip_omits_ignored_private_state(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source, dest = root / 'repo', root / 'bundle'
            source.mkdir()
            dest.mkdir()
            (source / '.gitignore').write_text('.env\n.state/\n')
            (source / 'README.md').write_text('agent source')
            (source / '.env').write_text('PRIVATE_FIXTURE=do-not-export')
            subprocess.run(['git', 'init', '-q', str(source)], check=True)
            subprocess.run(['git', '-C', str(source), 'add', '.'], check=True)
            subprocess.run(['git', '-C', str(source), '-c', 'user.name=Test', '-c', 'user.email=test@example.org',
                            'commit', '-qm', 'fixture'], check=True)
            commit = m.output(['git', '-C', str(source), 'rev-parse', 'HEAD'])
            pinned = {'repository': 'https://example.org/coala-agent.git', 'commit': commit}
            metadata = m.agent_source_metadata(source, pinned)
            m.export_agent_source(source, dest, metadata)
            with tarfile.open(dest / 'agent-source.tar.gz') as tar:
                self.assertEqual({'.gitignore', 'README.md'}, set(tar.getnames()))
            clone = root / 'restored'
            subprocess.run(['git', 'clone', '-q', str(dest / 'agent-source.bundle'), str(clone)], check=True)
            self.assertEqual(commit, m.output(['git', '-C', str(clone), 'rev-parse', 'HEAD']))
            self.assertFalse((clone / '.env').exists())
            with self.assertRaisesRegex(RuntimeError, 'pinned commit'):
                m.agent_source_metadata(source, {**pinned, 'commit': '0' * 40})
            (source / 'README.md').write_text('uncommitted')
            with self.assertRaisesRegex(RuntimeError, 'uncommitted'):
                m.agent_source_metadata(source, pinned)

    def test_new_agent_state_is_required_when_present_or_configured(self):
        existing = [m.PROJECT + '_' + v for v in m.VOLUMES]
        self.assertEqual(existing, m.required_volumes(existing, {}))
        for volume in [m.PROJECT + '_agent-state', 'coala-agent_state']:
            self.assertIn(volume, m.required_volumes(existing + [volume], {}))
        self.assertIn(m.PROJECT + '_agent-state', m.required_volumes(existing, {'coala-agent': {}}))

    def test_v2_bundle_requires_agent_archive_and_bundle(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.bundle(root)
            manifest = json.loads((root / 'manifest.json').read_text())
            manifest.update(format=2, agent_repository={'commit': 'fixture'})
            m.write_json(root / 'manifest.json', manifest)
            records = json.loads((root / 'checksums.json').read_text())
            records['manifest.json'] = m.digest(root / 'manifest.json')
            m.write_json(root / 'checksums.json', records)
            with self.assertRaisesRegex(RuntimeError, 'Missing required checksum'):
                m.verify(root)
            for name in ['agent-source.tar.gz', 'agent-source.bundle']:
                (root / name).write_text('fixture')
                records[name] = m.digest(root / name)
            m.write_json(root / 'checksums.json', records)
            m.verify(root)

    def test_binary_backup_has_no_docker_logs_and_cleans_up_after_failure(self):
        with patch.object(m, 'stream_to_file', side_effect=OSError('disk full')) as stream, \
                patch.object(m.subprocess, 'run') as cleanup:
            with self.assertRaisesRegex(OSError, 'disk full'):
                m.archive_mount('fixture-volume', Path('/unused/archive'))
            cmd = stream.call_args.args[0]
            self.assertEqual('none', cmd[cmd.index('--log-driver') + 1])
            self.assertIn('fixture-volume:/data:ro', cmd)
            name = cmd[cmd.index('--name') + 1]
            self.assertTrue(name.startswith('coala-migration-'))
            self.assertEqual(['docker', 'rm', '-f', name], cleanup.call_args.args[0])

    def bundle(self, root, mode='stopped'):
        manifest = {'mode': mode, 'required_volumes': ['test_hermes-data'], 'volumes': ['test_hermes-data']}
        names = ['backend.env', 'garage.toml', 'uploads.tar.gz', 'postgres.dump', 'source.tar.gz',
                 'source.bundle', 'supplementary.tar.gz', 'test_hermes-data.tar.gz']
        for name in names:
            (root / name).write_text('fixture')
        m.write_json(root / 'manifest.json', manifest)
        m.write_json(root / 'checksums.json', {p.name: m.digest(p) for p in root.iterdir()})
        (root / 'COMPLETE').write_text(mode)

    def test_checksum_rejects_changed_private_configuration(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.bundle(root)
            m.verify(root)
            (root / 'backend.env').write_text('changed')
            with self.assertRaisesRegex(RuntimeError, 'Checksum mismatch'):
                m.verify(root)

    def test_partial_backup_is_not_accepted(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaisesRegex(RuntimeError, 'Incomplete'):
                m.verify(Path(tmp))

    def test_missing_archive_checksum_is_not_accepted(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.bundle(root)
            records = json.loads((root / 'checksums.json').read_text())
            del records['test_hermes-data.tar.gz']
            m.write_json(root / 'checksums.json', records)
            with self.assertRaisesRegex(RuntimeError, 'Missing required'):
                m.verify(root)

    def test_online_backup_never_restores_without_explicit_rehearsal_flag(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(m, 'run') as run:
            root = Path(tmp)
            self.bundle(root, 'online')
            with self.assertRaisesRegex(RuntimeError, 'rehearsal-only'):
                m.restore(SimpleNamespace(bundle=root, target=root / 'target', allow_online=False))
            run.assert_not_called()

    def test_existing_volume_is_never_overwritten(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(m, 'run') as run:
            root = Path(tmp)
            self.bundle(root)
            with patch.object(m, 'output', return_value='test_hermes-data'):
                with self.assertRaisesRegex(RuntimeError, 'volumes already exist'):
                    m.restore(SimpleNamespace(bundle=root, target=root / 'target', allow_online=False))
            run.assert_not_called()
            self.assertFalse((root / 'target').exists())

    def test_existing_env_is_never_overwritten(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(m, 'run') as run:
            root = Path(tmp)
            self.bundle(root)
            target = root / 'target'
            target.mkdir()
            (target / 'compose.migration.yml').write_text('{}')
            (target / '.env').write_text('existing')
            with patch.object(m, 'output', return_value=''):
                with self.assertRaisesRegex(RuntimeError, '.env already exists'):
                    m.restore(SimpleNamespace(bundle=root, target=target, allow_online=False))
            self.assertEqual('existing', (target / '.env').read_text())
            run.assert_not_called()

    def test_pg_credentials_are_environment_only_and_ssl_is_preserved(self):
        env = m.pg_environment({'DB_URL': 'jdbc:postgresql://db.example:5433/app?sslmode=require',
                                'DB_USERNAME': 'app', 'DB_PASSWORD': 'fixture-secret'})
        self.assertEqual('db.example', env['PGHOST'])
        self.assertEqual('app', env['PGDATABASE'])
        self.assertEqual('5433', env['PGPORT'])
        self.assertEqual('require', env['PGSSLMODE'])
        self.assertEqual('fixture-secret', env['PGPASSWORD'])


if __name__ == '__main__':
    unittest.main()
