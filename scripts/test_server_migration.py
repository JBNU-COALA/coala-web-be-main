import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
from types import SimpleNamespace
from unittest.mock import patch

spec = importlib.util.spec_from_file_location('migration', Path(__file__).with_name('server-migration.py'))
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)


class MigrationTests(unittest.TestCase):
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
