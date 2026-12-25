import json, unittest
from unittest.mock import Mock
from server import answer, corpus, root
from pipeline import Answer, EvidenceAssessment

class AppTests(unittest.TestCase):
    def test_snapshot(self):
        rows=json.loads((root/'dist/rows.js').read_text(encoding='utf8').split('=',1)[1])
        self.assertEqual(len(rows),480)
        self.assertEqual(sum(bool(r['error']) for r in rows),3)
        for i in range(0,480,4):
            chunk=rows[i:i+4]
            self.assertEqual(len({r['mode'] for r in chunk}),4)
            self.assertEqual(len({(r['question'],r['condition'],r['lang']) for r in chunk}),1)

    def test_route(self):
        self.assertEqual(len(set(p.id for p in corpus)),480)
        m=Mock()
        p=corpus[-1]
        m.retrieve.return_value=[p]
        m.assess.return_value=EvidenceAssessment((p.id,),True,False)
        m.generate.return_value=Answer('test',(p.id,))
        m.verify.return_value=True
        self.assertEqual(answer('कौन','evidence',m)['evidence'],[p.text])
        m.verify.return_value=False
        self.assertTrue(answer('कौन','evidence',m)['abstained'])
