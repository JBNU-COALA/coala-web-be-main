import hashlib
import io
import unittest
from unittest.mock import Mock
from verify_archive import verify_object


class IntegrityTests(unittest.TestCase):
    def test_reads_bytes_instead_of_trusting_a_successful_upload_or_metadata(self):
        original=b'%PDF-1.7 verified bytes';sha=hashlib.sha256(original).hexdigest()
        asset={'objectKey':'objects/paper.pdf','sha256':sha,'size':len(original),'extension':'pdf','contentType':'application/pdf'}
        client=Mock();client.get_object.return_value={'Body':io.BytesIO(original),'ContentType':'application/pdf'}
        self.assertTrue(verify_object(client,asset,'archive')['passed'])
        client.get_object.return_value={'Body':io.BytesIO(b'%PDF-1.7 CORRUPTED bytes'),'ContentType':'application/pdf'}
        self.assertFalse(verify_object(client,asset,'archive')['passed'])
        client.get_object.return_value={'Body':io.BytesIO(original),'ContentType':'text/html'}
        self.assertFalse(verify_object(client,asset,'archive')['passed'])


if __name__=='__main__':unittest.main()
