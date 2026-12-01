import importlib.util
import unittest
import tempfile
import json
import hashlib
import io
import maintenance_common
import sqlite3
from unittest.mock import patch
from pathlib import Path
spec=importlib.util.spec_from_file_location('knowledge',Path(__file__).with_name('build-hermes-knowledge.py'))
knowledge=importlib.util.module_from_spec(spec);spec.loader.exec_module(knowledge)

class KnowledgeTests(unittest.TestCase):
    def test_truncated_or_empty_model_output_is_a_provider_failure(self):
        for finish, content, error in [('length', '{}', 'Incomplete model response'),
                                       ('stop', '', 'Empty model response')]:
            response={'choices':[{'finish_reason':finish,'message':{'content':content}}]}
            with self.subTest(finish=finish),patch.dict('os.environ',{'JPU_API_KEY':'fixture-only'}), \
                    patch.object(maintenance_common.urllib.request,'urlopen',return_value=io.BytesIO(json.dumps(response).encode())):
                with self.assertRaisesRegex(ValueError,error):knowledge.call_model([], 'deepseek')

    def test_provider_failure_stops_the_run_without_repeating_the_same_batch(self):
        with tempfile.TemporaryDirectory() as temp,patch.object(knowledge,'ROOT',Path(temp)), \
                patch.dict('os.environ',{'JPU_API_KEY':'fixture-only'}), \
                patch('sys.argv',['build-knowledge','--limit','48']), \
                patch.object(knowledge,'call_model',side_effect=ValueError('Empty model response')) as model, \
                patch.object(knowledge.time,'sleep'),patch('signal.signal'):
            evidence=Path(temp)/'media/evidence';evidence.mkdir(parents=True)
            for number in range(12):
                (evidence/f'{number}.json').write_text(json.dumps({'sourceUrl':f'https://example.org/{number}',
                    'title':'Fixture','sourceDate':'2026-11-28','tag':'notice','rawOfficialPageText':'Official evidence. '*10}))
            with self.assertRaisesRegex(SystemExit,'provider request failed'):
                knowledge.main()
            self.assertEqual(1,model.call_count)
            self.assertEqual(4,len(model.call_args.args[0]))

    def test_missing_provider_key_fails_before_creating_or_changing_state(self):
        with tempfile.TemporaryDirectory() as temp,patch.object(knowledge,'ROOT',Path(temp)), \
                patch.dict('os.environ',{},clear=True),patch('sys.argv',['build-knowledge']):
            with self.assertRaisesRegex(SystemExit,'Missing provider credential'):
                knowledge.main()
            self.assertEqual([],list(Path(temp).iterdir()))

    def test_provider_outage_is_reported_to_scheduler_without_spending_evidence_retries(self):
        with tempfile.TemporaryDirectory() as temp,patch.object(knowledge,'ROOT',Path(temp)), \
                patch.dict('os.environ',{'JPU_API_KEY':'fixture-only'}), \
                patch('sys.argv',['build-knowledge','--limit','1']), \
                patch.object(knowledge,'call_model',side_effect=ValueError('Model HTTP 400')), \
                patch.object(knowledge.time,'sleep'),patch('signal.signal'):
            root=Path(temp);evidence=root/'media/evidence';evidence.mkdir(parents=True)
            (evidence/'fixture.json').write_text(json.dumps({'sourceUrl':'https://example.org/notice',
                'title':'Fixture','sourceDate':'2026-11-28','tag':'notice','rawOfficialPageText':'Official evidence. '*10}))
            with self.assertRaisesRegex(SystemExit,'provider request failed'):
                knowledge.main()
            with sqlite3.connect(root/'knowledge/corpus.sqlite') as db:
                self.assertEqual(('retry',0),db.execute('SELECT state,attempts FROM corpus').fetchone())

    def test_review_feedback_is_bound_to_exact_record_and_bounded(self):
        with tempfile.TemporaryDirectory() as temp,patch.object(knowledge,'ROOT',Path(temp)):
            root=Path(temp);(root/'knowledge').mkdir();(root/'quality/corpus').mkdir(parents=True)
            path=root/'knowledge/key.json';review=root/'quality/corpus/key.json'
            doc={'evidenceHash':'hash','summary':'summary','facts':[],'questions':[],'repairAttempts':0}
            path.write_text(json.dumps(doc));review.write_text(json.dumps({'status':'flagged','recordHash':hashlib.sha256(path.read_bytes()).hexdigest(),'review':{'issues':[{'detail':'wrong date'}]}}))
            self.assertEqual(1,knowledge.repair_feedback('key','hash')['repairAttempts'])
            self.assertEqual({},knowledge.repair_feedback('key','newhash'))
            path.write_text(json.dumps(dict(doc,summary='corrected')))
            self.assertEqual({},knowledge.repair_feedback('key','hash'))
            path.write_text(json.dumps(dict(doc,repairAttempts=2)))
            review.write_text(json.dumps({'status':'flagged','recordHash':hashlib.sha256(path.read_bytes()).hexdigest(),'review':{'issues':[{}]}}))
            self.assertEqual({},knowledge.repair_feedback('key','hash'))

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
