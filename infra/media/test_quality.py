import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from unittest.mock import Mock
from PIL import Image
import quality
import ocr


class QualityTests(unittest.TestCase):
    def test_ocr_parts_resume_without_billing_again_but_repairs_get_fresh_reads(self):
        with tempfile.TemporaryDirectory() as temp,patch.object(ocr,'ROOT',Path(temp)),patch.object(ocr.ENCODER,'submit') as encode,patch.object(ocr.urllib.request,'urlopen') as request,patch.dict(ocr.os.environ,{'HERMES_API_SERVER_KEY':'test'}):
            encode.return_value.result.return_value=['encoded']
            response={'status':'completed','model':'gpt-6.2-sol','output':[{'content':[{'type':'output_text','text':'신청 마감 12월 1일'}]}]}
            request.side_effect=lambda *a,**kw:io.BytesIO(json.dumps(response).encode())
            path=Path(temp)/('a'*64+'.jpg')
            self.assertIn('12월 1일',ocr.transcribe(path)['text'])
            ocr.transcribe(path);self.assertEqual(1,request.call_count)
            ocr.transcribe(path,attempt=1);self.assertEqual(2,request.call_count)

    def test_only_current_critical_visual_findings_trigger_one_repair(self):
        import hashlib
        with tempfile.TemporaryDirectory() as temp,patch.object(ocr,'ROOT',Path(temp)/'media'):
            root=Path(temp);(root/'media/ocr').mkdir(parents=True);(root/'quality/poster').mkdir(parents=True)
            path=root/'media/ocr/key.json';path.write_text(json.dumps({'text':'deadline 12/1','repairAttempts':0}))
            report={'recordHash':hashlib.sha256(path.read_bytes()).hexdigest(),'status':'flagged','review':{'issues':[{'field':'dates','observed':'12/2'}]}}
            review=root/'quality/poster/key.json';review.write_text(json.dumps(report))
            self.assertTrue(ocr.repair_required(path))
            report['review']['issues'][0]['observed']='unknown';review.write_text(json.dumps(report))
            self.assertFalse(ocr.repair_required(path))
            report['review']['issues'][0]['observed']='12/2';path.write_text(json.dumps({'text':'deadline 12/2','repairAttempts':1}))
            report['recordHash']=hashlib.sha256(path.read_bytes()).hexdigest();review.write_text(json.dumps(report))
            self.assertFalse(ocr.repair_required(path))

    def test_invented_judge_evidence_cannot_quarantine_a_record(self):
        review={'supported':False,'issues':[{'field':'facts.0','kind':'contradiction','detail':'Date differs','evidenceQuote':'invented date'}]}
        with self.assertRaisesRegex(ValueError,'invented evidence'):
            quality.validate_review(review,'corpus','The deadline is 2026-12-01.')
        review['issues'][0]['evidenceQuote']='2026-12-01'
        self.assertIs(review,quality.validate_review(review,'corpus','The deadline is 2026-12-01.'))

    def test_verdict_and_issues_must_agree(self):
        with self.assertRaises(ValueError):quality.validate_review({'supported':False,'issues':[]},'corpus')
        with self.assertRaises(ValueError):quality.validate_review({'verdict':'review','issues':[]},'poster')
        self.assertEqual('unknown',quality.validate_review({'verdict':'unknown','issues':[]},'poster')['verdict'])

    def test_changed_ocr_invalidates_the_old_corpus_audit_input(self):
        with tempfile.TemporaryDirectory() as temp,patch.object(quality,'ROOT',Path(temp)):
            root=Path(temp);key='a'*64;sha='b'*64
            for folder in ('knowledge','media/evidence','media/ocr'):(root/folder).mkdir(parents=True,exist_ok=True)
            (root/'media/evidence'/(key+'.json')).write_text(json.dumps({'rawOfficialPageText':'body','images':[{'sha256':sha}]}))
            (root/'media/ocr'/(sha+'.json')).write_text(json.dumps({'text':'new text'}))
            path=root/'knowledge'/(key+'.json')
            path.write_text(json.dumps({'sourceKey':key,'evidenceHash':quality.digest(b'body\nold text')}))
            self.assertIsNone(quality.prepare('corpus',path))

    def test_long_poster_uses_bounded_overlapping_detail_views(self):
        import base64
        with tempfile.TemporaryDirectory() as temp:
            path=Path(temp)/'poster.jpg';Image.new('RGB',(900,4500),'white').save(path)
            views=ocr.encode_views(path)
            self.assertEqual(4,len(views))
            for view in views:
                with Image.open(io.BytesIO(base64.b64decode(view))) as image:
                    self.assertLessEqual(max(image.size),2048)


if __name__=='__main__':unittest.main()
