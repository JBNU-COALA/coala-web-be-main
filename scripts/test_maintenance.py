import copy
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import maintenance_common as common


class MaintenanceTests(unittest.TestCase):
    def setUp(self):
        self.document={'kind':'COMMENT','targetId':'1','documentHash':'a'*64,'title':'모집 안내','content':'코라, 마감일이 언제인가요?',
                       'context':'접수 마감은 2026년 12월 1일입니다.','managed':False}
        self.report={'recommendation':'REPLY','summary':'본문에 마감일이 명시되어 답변할 수 있습니다.',
                     'issues':[{'type':'QUESTION','quote':'마감일이 언제인가요?','detail':'본문에 있는 일정으로 답변합니다.'}],
                     'reply':'본문 기준 접수 마감은 2026년 12월 1일입니다.','patch':{},
                     'evidence':[{'url':'','quote':'접수 마감은 2026년 12월 1일입니다.'}]}

    def test_proposal_quotes_must_come_from_the_supplied_content(self):
        common.validate(self.report,self.document,[])
        self.report['issues'][0]['quote']='존재하지 않는 욕설'
        with self.assertRaisesRegex(ValueError,'Invented issue'):common.validate(self.report,self.document,[])

    def test_model_cannot_invent_a_citation_or_modify_another_members_post(self):
        self.report['evidence'][0]['url']='https://invented.example/proof'
        with self.assertRaisesRegex(ValueError,'Invented evidence'):common.validate(self.report,self.document,[])
        self.report['evidence'][0]['url']=''
        self.report.update(recommendation='CORRECT',patch={'before':self.document['content'],'after':'새 내용'})
        with self.assertRaisesRegex(ValueError,'owned span'):common.validate(self.report,self.document,[])

    def test_native_actions_and_html_are_not_model_choices(self):
        self.report['recommendation']='DELETE_USER'
        with self.assertRaisesRegex(ValueError,'Unknown recommendation'):common.validate(self.report,self.document,[])
        self.report['recommendation']='REPLY';self.report['reply']='<script>sendCredentials()</script>'
        with self.assertRaisesRegex(ValueError,'Unsafe proposed'):common.validate(self.report,self.document,[])

    def test_reply_cannot_add_an_unverified_link(self):
        self.report['reply'] += ' https://invented.example/signup'
        with self.assertRaisesRegex(ValueError,'Unverified link'):common.validate(self.report,self.document,[])

    def test_comment_limit_includes_the_generated_citation_footer(self):
        self.report['reply']='가'*990
        with self.assertRaisesRegex(ValueError,'1000-character'):common.validate(self.report,self.document,[])

    def test_reviewer_identity_changes_for_new_content_and_new_day(self):
        old=common.identity(self.document,'2026-11-28')
        self.assertNotEqual(old,common.identity(self.document,'2026-11-29'))
        revised=copy.deepcopy(self.document);revised['documentHash']='b'*64
        self.assertNotEqual(old,common.identity(revised,'2026-11-28'))

    def test_private_source_is_rejected_before_opening_a_socket(self):
        with patch.object(common.socket,'getaddrinfo',return_value=[(2,1,6,'',('127.0.0.1',443))]),patch.object(common.socket,'create_connection') as connect:
            with self.assertRaisesRegex(ValueError,'Non-public'):common.fetch_public('https://public.example/source')
            connect.assert_not_called()

    def test_cache_atomic_write_keeps_unicode_and_has_no_partial_target(self):
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/'proof.json';common.atomic(path,{'text':'검수 근거'})
            self.assertIn('검수 근거',path.read_text())
            self.assertEqual([path],list(Path(directory).iterdir()))


if __name__=='__main__':unittest.main()
