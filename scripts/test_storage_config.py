import importlib.util
from pathlib import Path
import tempfile
import unittest

from storage_config import external_storage, read_values, storage_compose_files

spec = importlib.util.spec_from_file_location('storage_setup', Path(__file__).with_name('setup-local-object-storage.py'))
setup = importlib.util.module_from_spec(spec)
spec.loader.exec_module(setup)


class StorageConfigurationTests(unittest.TestCase):
    def test_external_setup_preserves_credentials_and_existing_overlays(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            text = ('APP_S3_ENDPOINT=http://db.example:10106\nAPP_S3_BUCKET=collected\n'
                    'APP_S3_REGION=garage\nAPP_S3_ACCESS_KEY=fixture-access\n'
                    'APP_S3_SECRET_KEY=fixture-secret\nCOMPOSE_FILE=docker-compose.yml:custom.yml\n')
            (root / '.env').write_text(text)
            self.assertFalse(setup.configure_storage(root))
            result = (root / '.env').read_text()
            values = read_values(result)
            self.assertEqual('fixture-secret', values['APP_S3_SECRET_KEY'])
            self.assertEqual('docker-compose.yml:custom.yml:compose.storage-external.yml', values['COMPOSE_FILE'])
            self.assertFalse(setup.configure_storage(root))
            self.assertEqual(result, (root / '.env').read_text())
            self.assertEqual(0o600, (root / '.env').stat().st_mode & 0o777)
            self.assertEqual(['.env'], [p.name for p in root.iterdir()])

    def test_incomplete_external_setup_fails_without_generating_local_credentials(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            text = 'APP_S3_ENDPOINT=http://db.example:10106\n'
            (root / '.env').write_text(text)
            with self.assertRaisesRegex(ValueError, 'missing'):
                setup.configure_storage(root)
            self.assertEqual(text, (root / '.env').read_text())

    def test_local_setup_retains_existing_keys_and_rpc_configuration(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            config = root / 'garage.toml'
            config.write_text('existing-rpc-configuration')
            (root / '.env').write_text('APP_S3_ACCESS_KEY=fixture-access\nAPP_S3_SECRET_KEY=fixture-secret\n'
                                       f'APP_OBJECT_CONFIG_PATH={config}\n')
            self.assertTrue(setup.configure_storage(root))
            values = read_values((root / '.env').read_text())
            self.assertEqual('fixture-secret', values['APP_S3_SECRET_KEY'])
            self.assertEqual('http://object-storage:3900', values['APP_S3_ENDPOINT'])
            self.assertEqual('existing-rpc-configuration', config.read_text())

    def test_restore_selects_external_overlay_and_local_default_remains_local(self):
        files = 'docker-compose.yml:compose.migration.yml'
        self.assertEqual(files, storage_compose_files(files, {}))
        self.assertEqual(files, storage_compose_files(files, {'APP_S3_ENDPOINT': 'http://object-storage:3900'}))
        self.assertEqual(files + ':compose.storage-external.yml',
                         storage_compose_files(files, {'APP_S3_ENDPOINT': 'http://db.example:10106'}))

    def test_invalid_or_credential_bearing_endpoint_rejected(self):
        for url in ('ftp://db.example', 'http://user:secret@db.example', 'not-a-url'):
            with self.assertRaises(ValueError):
                external_storage({'APP_S3_ENDPOINT': url})


if __name__ == '__main__':
    unittest.main()
