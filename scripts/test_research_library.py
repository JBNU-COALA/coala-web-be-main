import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import research_library as library


class LibraryRefreshTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.url = 'https://lab.example.org/publications'
        self.catalog = {'labName': 'Lab', 'sources': [self.url], 'papers': [
            {'title': 'Existing verified paper', 'year': 2024, 'affiliationEvidenceUrl': self.url}]}
        (self.root/'research').mkdir()
        self.path = self.root/'research/lab-1.json'
        self.path.write_text(json.dumps(self.catalog))
        (self.root/'research-sources.json').write_text(json.dumps({'Lab': ['https://lab.example.org']}))
        self.patch = patch.object(library, 'ROOT', self.root)
        self.patch.start()
        self.addCleanup(self.patch.stop)

    def test_provider_failure_preserves_catalogue(self):
        before = self.path.read_bytes()
        with patch.object(library, 'fetch_public', return_value='Verified page'), patch.object(library, 'call_model', side_effect=ValueError('Model HTTP 400')):
            with self.assertRaises(ValueError): library.main(1)
        self.assertEqual(before, self.path.read_bytes())

    def test_model_cannot_introduce_unretrieved_evidence(self):
        result = {'papers': [{'affiliationEvidenceUrl': 'https://evil.example.org'}]}
        with patch.object(library, 'fetch_public', return_value='Verified page'), patch.object(library, 'call_model', return_value=(result, 'deepseek-v4-flash', {})):
            with self.assertRaisesRegex(ValueError, 'Unretrieved evidence'): library.main(1)
        self.assertEqual(self.catalog, json.loads(self.path.read_text()))

    def test_unchanged_evidence_does_not_make_another_model_call(self):
        pages = [{'url': self.url, 'text': 'Verified page'}]
        report = self.root/'research-audit/lab-1.json'
        report.parent.mkdir()
        report.write_text(json.dumps({'fingerprint': library.digest(json.dumps({"version": 2, "pages": pages}, ensure_ascii=False)), 'next': 0}))
        with patch.object(library, 'fetch_public', return_value='Verified page'), patch.object(library, 'call_model') as model:
            library.main(1)
            model.assert_not_called()
        self.assertEqual('unchanged', json.loads(report.read_text())['status'])


if __name__ == '__main__': unittest.main()
