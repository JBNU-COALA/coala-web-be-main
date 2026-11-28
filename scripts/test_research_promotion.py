"""Exercise the publication gate without network or model calls."""
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

spec = importlib.util.spec_from_file_location('promoter', Path(__file__).with_name('promote-research-catalog.py'))
promoter = importlib.util.module_from_spec(spec)
spec.loader.exec_module(promoter)


class PromotionTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.artifact = self.root / 'input.json'
        self.destination = self.root / 'research' / 'lab-1.json'
        self.url = 'https://lab.example.org/publications'
        self.paper = {'title': 'Verified research title', 'year': 2024,
                      'affiliationEvidenceUrl': self.url, 'sourceUrl': self.url,
                      'summary': '공식 출판 목록의 제목과 서지정보를 확인한 연구입니다.', 'authors': ['Researcher']}

    def run_document(self, papers):
        self.artifact.write_text(json.dumps({'labName': 'Example Lab', 'sources': [self.url], 'papers': papers}))
        with patch.object(promoter, 'fetch', return_value='Verified research title 202 4 Another verified paper 2023'), \
                patch.object(promoter, 'public_url', side_effect=lambda url: url):
            return promoter.promote(self.artifact, self.destination, ['https://lab.example.org'])

    def test_unapproved_or_fabricated_paper_cannot_replace_published_catalogue(self):
        self.run_document([self.paper])
        before = self.destination.read_bytes()
        for change in ({'affiliationEvidenceUrl': 'https://lab.example.org.evil.test/publications'},
                       {'title': 'Invented research findings'}, {'year': 2022}):
            with self.assertRaisesRegex(ValueError, 'No verified papers'):
                self.run_document([self.paper | change])
            self.assertEqual(before, self.destination.read_bytes())

    def test_same_title_year_with_distinct_authors_is_not_dropped(self):
        other = self.paper | {'authors': ['Other Researcher'], 'sourceUrl': 'https://lab.example.org/other'}
        report = self.run_document([self.paper, other])
        self.assertEqual(2, report['accepted'])
        self.assertEqual(2, len(json.loads(self.destination.read_text())['papers']))

    def test_partial_checkpoint_preserves_previous_papers_and_doi_enrichment_is_not_duplicate(self):
        second = self.paper | {'title': 'Another verified paper', 'year': 2023}
        self.run_document([self.paper, second])
        self.run_document([self.paper | {'doi': '10.1234/verified'}])
        papers = json.loads(self.destination.read_text())['papers']
        self.assertEqual(2, len(papers))
        self.assertEqual('10.1234/verified', papers[0]['doi'])

    def test_year_revision_does_not_keep_an_older_copy_of_the_same_source_and_authors(self):
        self.run_document([self.paper])
        self.run_document([self.paper | {'year':2023}])
        papers=json.loads(self.destination.read_text())['papers']
        self.assertEqual(1,len(papers))
        self.assertEqual(2023,papers[0]['year'])

    def test_abbreviated_status_suffix_requires_the_exact_doi_title_link(self):
        paper=self.paper | {'title':'Verified research title: work-in-progress','doi':'10.1234/verified'}
        self.artifact.write_text(json.dumps({'labName':'Example Lab','sources':[self.url],'papers':[paper]}))
        for doi in ['10.1234/wrong','10.1234/verified']:
            text='Verified research title 2024\nDOI_TITLE:'+doi+':verifiedresearchtitle\n'
            with patch.object(promoter,'fetch',return_value=text),patch.object(promoter,'public_url',side_effect=lambda url:url):
                if doi.endswith('wrong'):
                    with self.assertRaises(ValueError):promoter.promote(self.artifact,self.destination,['https://lab.example.org'])
                else:self.assertEqual(1,promoter.promote(self.artifact,self.destination,['https://lab.example.org'])['accepted'])

    def test_mixed_checkpoint_only_promotes_supported_rows(self):
        report = self.run_document([self.paper, self.paper | {'title': 'Unverified title'}])
        self.assertEqual(1, report['accepted'])
        self.assertEqual(1, len(report['rejected']))
        self.assertEqual(1, len(json.loads(self.destination.read_text())['papers']))


if __name__ == '__main__':
    unittest.main()
