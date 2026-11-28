import importlib.util
from pathlib import Path
import unittest
from unittest.mock import patch

spec = importlib.util.spec_from_file_location('editorial', Path(__file__).with_name('polish-hermes-content.py'))
editorial = importlib.util.module_from_spec(spec)
spec.loader.exec_module(editorial)

class EditorialTests(unittest.TestCase):
    def test_human_content_never_calls_the_model(self):
        with patch.object(editorial, 'call_model') as model:
            with self.assertRaises(ValueError):
                editorial.polish({'kind': 'INFO', 'managed': False}, 'openai')
            model.assert_not_called()

    def test_repeated_numbers_cannot_be_silently_removed(self):
        with self.assertRaises(ValueError):
            editorial.apply_edits('1학년 1명 대상입니다.', [{'before': '1학년 1명', 'after': '1학년', 'reason': 'invalid'}])

    def test_source_links_and_overlapping_spans_are_rejected(self):
        for body, edits in [
            ('출처 https://example.test/a', [{'before': 'https://example.test/a', 'after': '다른 출처', 'reason': 'invalid'}]),
            ('학생 교류 신청 안내문', [{'before': '학생 교류 신청', 'after': '학생 신청', 'reason': 'shorten'}, {'before': '교류 신청 안내문', 'after': '신청 안내', 'reason': 'overlap'}]),
        ]:
            with self.assertRaises(ValueError): editorial.apply_edits(body, edits)

    def test_acceptance_wording_retains_year_and_links(self):
        body = '연구 내용 소개입니다. 2027년 학회 채택 기록이며 출판 완료를 뜻하지 않는다.\n출처 https://example.test/paper\n저자와 연구 방법은 그대로 유지합니다.'
        result, rate = editorial.apply_edits(body, [{'before': '2027년 학회 채택 기록이며 출판 완료를 뜻하지 않는다.', 'after': '2027년 학회에 채택됐다.', 'reason': '확인된 상태를 직접 표현'}])
        self.assertIn('2027년 학회에 채택됐다.', result)
        self.assertIn('https://example.test/paper', result)
        self.assertLess(rate, .5)

if __name__ == '__main__': unittest.main()
