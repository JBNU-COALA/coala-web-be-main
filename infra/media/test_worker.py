import io
import json
import sqlite3
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch
from PIL import Image
import worker


class MediaTests(unittest.TestCase):
    def test_private_dns_and_credentials_are_rejected(self):
        with patch.object(worker.socket,'getaddrinfo',return_value=[(2,1,6,'',('127.0.0.1',443))]):
            with self.assertRaises(ValueError):worker.public_target('https://public.example/image.png')
        for url in ['http://example.org/file','https://user:pass@example.org/file','https://example.org:8443/file']:
            with self.assertRaises(ValueError):worker.public_target(url)

    def test_bad_content_types_and_decorative_images_are_not_archived(self):
        with self.assertRaises(ValueError):worker.normalize(b'<html>error page</html>',True)
        with self.assertRaises(Exception):worker.normalize(b'<script>alert(1)</script>')
        buffer=io.BytesIO();Image.new('RGB',(16,16)).save(buffer,'PNG')
        with self.assertRaises(ValueError):worker.normalize(buffer.getvalue())

    def test_retries_deduplicate_identical_bytes_and_enforce_storage_budget(self):
        with tempfile.TemporaryDirectory() as temp, patch.object(worker,'STATE',Path(temp)):
            db=worker.initialize();client=Mock()
            buffer=io.BytesIO();Image.new('RGB',(400,600),'blue').save(buffer,'PNG')
            a=worker.save_object(db,client,'https://example.org/a.png',buffer.getvalue())
            b=worker.save_object(db,client,'https://example.org/b.png',buffer.getvalue())
            self.assertEqual(a['objectKey'],b['objectKey'])
            self.assertEqual(1,client.put_object.call_count)
            self.assertEqual('image/jpeg',a['contentType'])
            self.assertTrue((Path(temp)/'ocr-input'/(a['sha256']+'.jpg')).exists())
            with patch.object(worker,'MAX_TOTAL',1), self.assertRaisesRegex(ValueError,'byte budget'):
                worker.save_object(db,client,'https://example.org/paper.pdf',b'%PDF-1.7\nvalidated test',True,'https://creativecommons.org/licenses/by/4.0/')
            db.close()



class PaperIdentityTests(unittest.TestCase):
    def test_registry_requires_matching_title_version_and_active_license(self):
        item={'title':'Verified research paper','doi':'10.1234/example'}
        record={'title':[item['title']], 'link':[{'URL':'https://example.org/paper.pdf','content-type':'application/pdf','content-version':'vor'}],
                'license':[{'URL':'https://creativecommons.org/licenses/by/4.0/','content-version':'am'}]}
        with patch.object(worker,'fetch') as fetch, patch.object(worker,'save_object') as save:
            def metadata():fetch.return_value=('https://api.crossref.org/works/10.1234/example','application/json',json.dumps({'message':record}).encode())
            metadata()
            self.assertIsNone(worker.registered_pdf(Mock(),Mock(),item))
            self.assertEqual(1,fetch.call_count);save.assert_not_called()
            record['license'][0].update({'content-version':'vor','start':{'timestamp':(worker.time.time()+3600)*1000}})
            metadata();self.assertIsNone(worker.registered_pdf(Mock(),Mock(),item));save.assert_not_called()
            record['license'][0]['start']['timestamp']=0
            record['title']=['A different research paper']
            metadata();self.assertIsNone(worker.registered_pdf(Mock(),Mock(),item));save.assert_not_called()
            record['title']=[item['title']]
            fetch.side_effect=[('registry','application/json',json.dumps({'message':record}).encode()),('https://example.org/paper.pdf','application/pdf',b'%PDF-1.7')]
            save.return_value={'objectKey':'objects/paper.pdf'}
            asset=worker.registered_pdf(Mock(),Mock(),item)
            self.assertEqual('https://api.crossref.org/works/10.1234/example',asset['licenseEvidenceUrl'])
            self.assertEqual('https://creativecommons.org/licenses/by/4.0/',save.call_args.args[-1])

    def test_registry_search_rejects_ambiguous_title_and_author_matches(self):
        item={'title':'A sufficiently long scientific research title','year':2024,'authors':['Jane Smith']}
        record={'title':[item['title']],'DOI':'10.1234/example','issued':{'date-parts':[[2024]]},'author':[{'family':'Smith','given':'Jane'}]}
        raw=json.dumps({'message':{'items':[record,dict(record,DOI='10.1234/other')]}}).encode()
        with patch.object(worker,'fetch',return_value=('registry','application/json',raw)) as fetch,patch.object(worker,'save_object') as save:
            self.assertIsNone(worker.registered_pdf(Mock(),Mock(),item))
            self.assertEqual(1,fetch.call_count);save.assert_not_called()

    def test_license_on_a_different_paper_does_not_authorize_download(self):
        page=b'<meta name="citation_title" content="Different research paper"><meta name="citation_pdf_url" content="https://example.org/paper.pdf"><a href="https://creativecommons.org/licenses/by/4.0/">license</a>'
        item={'kind':'paper','title':'Requested research paper','year':2024,'labName':'Lab','sourceUrl':'https://example.org/record'}
        with patch.object(worker,'paper_page',return_value=(item['sourceUrl'],'text/html',page)),patch.object(worker,'save_object') as save:
            result=worker.collect(Mock(),Mock(),'key',item)
            self.assertEqual([],result['assets']);save.assert_not_called()

    def test_transient_failure_is_retried_instead_of_marking_a_pdf_unavailable(self):
        item={'kind':'paper','title':'Requested research paper','year':2024,'labName':'Lab','sourceUrl':'https://example.org/record'}
        with patch.object(worker,'paper_page',side_effect=TimeoutError('timeout')):
            with self.assertRaises(TimeoutError):worker.collect(Mock(),Mock(),'key',item)

class NoticeQueueTests(unittest.TestCase):
    def test_new_automated_notices_are_archived_and_inventory_metadata_wins(self):
        with tempfile.TemporaryDirectory() as temp,patch.object(worker,'ROOT',Path(temp)),patch.object(worker,'STATE',Path(temp)/'media'):
            root=Path(temp);db=worker.initialize()
            url='https://csai.jbnu.ac.kr/bbs/csai/4928/123456/artclView.do'
            article={'id':1,'title':'Official title','tag':'학부','sourceDate':'2026-11-28','category':'news','automated':True,'urls':[url]}
            (root/'published-index.json').write_text(json.dumps({'articles':[article,dict(article,id=2,automated=False,urls=[url.replace('123456','123457')])]}))
            worker.enqueue(db)
            self.assertEqual(1,db.execute('SELECT COUNT(*) FROM jobs').fetchone()[0])
            self.assertEqual('notice',json.loads(db.execute('SELECT payload FROM jobs').fetchone()[0])['kind'])
            official={'title':'Inventory title','tag':'학부','sourceDate':'2026-11-28','sourceUrl':url}
            (root/'notice-inventory.json').write_text(json.dumps({'notices':[official]}))
            worker.enqueue(db)
            db.execute("UPDATE jobs SET state='complete'");db.commit()
            worker.enqueue(db)
            payload,state=db.execute('SELECT payload,state FROM jobs').fetchone()
            self.assertEqual('Inventory title',json.loads(payload)['title'])
            self.assertEqual('complete',state)
            db.close()

if __name__=='__main__':unittest.main()
