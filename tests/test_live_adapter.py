import io,json,sys,unittest
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from live_adapter import LiveAdapter
from pipeline import Passage,Answer,run

class AdapterContract(unittest.TestCase):
    def setUp(self):
        self.a=LiveAdapter.__new__(LiveAdapter);self.a.model_name='mock-model';self.a.key='dummy-test-value'
        self.docs=[Passage('p1','en','A fictional office opens at 9.')]
    def mock_http(self,obj):
        return io.BytesIO(json.dumps({'candidates':[{'content':{'parts':[{'text':json.dumps(obj)}]}}]}).encode())
    def test_http_json_contract(self):
        with patch('urllib.request.urlopen',return_value=self.mock_http({'text':'9','citations':['p1'],'abstained':False})) as h:
            self.assertEqual(self.a.generate('When?','en',self.docs),Answer('9',('p1',),False))
            req=h.call_args.args[0];self.assertTrue(req.full_url.endswith('/mock-model:generateContent'));self.assertIn('p1',req.data.decode())
    def test_malformed_answer(self):
        with patch.object(self.a,'ask',return_value={'text':'9','citations':'p1','abstained':False}):
            with self.assertRaises(ValueError):self.a.generate('When?','en',self.docs)
    def test_invalid_assessment_ids(self):
        with patch.object(self.a,'ask',return_value={'relevant_ids':['unknown'],'sufficient':True,'conflicting':False}):
            with self.assertRaises(ValueError):self.a.assess('When?',self.docs)
    def test_verification_rejects_nonboolean(self):
        with patch.object(self.a,'ask',return_value={'supported':'true'}):
            self.assertFalse(self.a.verify('When?',Answer('9',('p1',)),self.docs))
    def test_evidence_pipeline_adapter_contract(self):
        responses=[{'relevant_ids':['p1'],'sufficient':True,'conflicting':False},{'text':'9','citations':['p1'],'abstained':False},{'supported':True}]
        with patch.object(self.a,'ask',side_effect=responses) as ask:
            ans=run('When?','en',self.docs,'evidence',lambda q,d,k:d,self.a.generate,self.a.assess,self.a.verify)
            self.assertEqual(ans,Answer('9',('p1',),False));self.assertEqual(ask.call_count,3)
