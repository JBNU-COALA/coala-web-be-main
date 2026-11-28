import importlib.util
import unittest
from pathlib import Path
spec=importlib.util.spec_from_file_location('knowledge',Path(__file__).with_name('build-hermes-knowledge.py'))
knowledge=importlib.util.module_from_spec(spec);spec.loader.exec_module(knowledge)

class KnowledgeTests(unittest.TestCase):
    def test_questions_must_reuse_exact_source_quotes(self):
        item={'sourceUrl':'https://example.org/notice','evidence':'접수 기간은 11월 20일까지이며 대상은 학부 재학생입니다.'}
        record={'sourceUrl':item['sourceUrl'],'quality':'usable','summary':'학부 재학생을 대상으로 진행되었던 행사의 참가 신청 기한을 안내한 과거 학과 공지입니다.',
                'facts':[{'fact':'신청 기간 안내','evidenceQuote':'접수 기간은 11월 20일까지이며'},{'fact':'참가 대상 안내','evidenceQuote':'대상은 학부 재학생입니다.'}],
                'questions':[{'question':'참가 신청 기한은 언제인가요?','expectedAnswerQuote':'접수 기간은 11월 20일까지이며'},{'question':'행사 참가 대상은 누구인가요?','expectedAnswerQuote':'대상은 학부 재학생입니다.'}]}
        self.assertEqual(2,len(knowledge.validate_record(record,item)['questions']))
        record['facts'][0]['evidenceQuote']='접수 기간은 12월 31일까지이며'
        with self.assertRaises(ValueError):knowledge.validate_record(record,item)
        record['quality']='insufficient'
        with self.assertRaises(ValueError):knowledge.validate_record(record,item)

if __name__=='__main__':unittest.main()
