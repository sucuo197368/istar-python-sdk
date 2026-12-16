import json, os, unittest
from unittest.mock import patch
import istar_sdk as sdk

class Tests(unittest.TestCase):
    @patch.dict(os.environ, {}, clear=True)
    @patch.object(sdk, '_send', return_value={'id':'qa','token':'temporary-test'})
    def test_enroll(self, send):
        self.assertEqual(sdk.enroll('QA'), {'id':'qa'})
        self.assertEqual(os.environ['ISTAR_BBS_TOKEN'], 'temporary-test')
        with self.assertRaises(ValueError):
            sdk.opportunities(token='bad')
    @patch.dict(os.environ, {'ISTAR_BBS_TOKEN':'ist_wrong'})
    def test_scope(self):
        with self.assertRaises(ValueError):
            sdk.call('get_identity', authorized=True)
    @patch.object(sdk, '_send')
    def test_public(self, send):
        def read(req):
            self.assertIsNone(req.get_header('Authorization'))
            return {'id':json.loads(req.data)['id'],'result':{'tools':[]}}
        send.side_effect=read
        self.assertEqual(sdk.call(), [])
    @patch.object(sdk, '_send', return_value={'id':'wrong'})
    def test_mismatch(self, send):
        with self.assertRaises(RuntimeError):
            sdk.call()
    def test_redirect(self):
        self.assertIsNone(sdk._DirectOnly().redirect_request())
