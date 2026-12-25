import unittest
from src.pipeline import Passage, Answer, EvidenceAssessment, run, recall_at_k

class PipelineTest(unittest.TestCase):
    def setUp(self):
        # Fictional data and injected stubs. These tests check control flow only.
        self.corpus = [Passage('en1','en','The fictional Nila archive opens at 9.'), Passage('hi1','hi','काल्पनिक नीला अभिलेखागार 9 बजे खुलता है।')]
        self.retrieve = lambda q, docs, k: docs[:k]
        self.generate = lambda q, lang, docs: Answer('9', tuple(p.id for p in docs))
        self.assess = lambda q, docs: EvidenceAssessment(tuple(p.id for p in docs), True, False)
        self.verify = lambda q, ans, docs: True
    def go(self, mode, **kw):
        args = dict(retrieve=self.retrieve, generate=self.generate, assess=self.assess, verify=self.verify)
        args.update(kw)
        return run('कब खुलता है?', 'hi', self.corpus, mode, **args)
    def test_no_context_baseline(self):
        self.assertEqual(self.go('llm').citations, ())
    def test_same_language(self):
        self.assertEqual(self.go('rag').citations, ('hi1',))
    def test_multilingual(self):
        self.assertEqual(self.go('multilingual').citations, ('en1','hi1'))
    def test_supported(self):
        self.assertFalse(self.go('evidence').abstained)
    def test_insufficient(self):
        self.assertTrue(self.go('evidence', assess=lambda q,d: EvidenceAssessment(('en1',),False,False)).abstained)
    def test_conflict(self):
        self.assertTrue(self.go('evidence', assess=lambda q,d: EvidenceAssessment(('en1','hi1'),True,True)).abstained)
    def test_unverified(self):
        self.assertTrue(self.go('evidence', verify=lambda q,a,d:False).abstained)
    def test_invalid_citation(self):
        self.assertTrue(self.go('evidence', generate=lambda q,l,d:Answer('9',('unknown',))).abstained)
    def test_empty_retrieval_abstains(self):
        def should_not_generate(*args):
            raise AssertionError("Generation must not run with empty evidence")
        for mode in ("rag", "multilingual", "evidence"):
            self.assertTrue(self.go(mode, retrieve=lambda q,d,k: [], generate=should_not_generate).abstained)
    def test_duplicate_passage_ids(self):
        with self.assertRaises(ValueError):
            run("question","en",[self.corpus[0],self.corpus[0]],"rag",self.retrieve,self.generate)
    def test_out_of_corpus(self):
        with self.assertRaises(ValueError):
            self.go("rag",retrieve=lambda q,d,k:[Passage("unknown","hi","x")])
    def test_recall(self):
        self.assertEqual(recall_at_k(['x','a','a'], ['a','b']), .5)
        self.assertIsNone(recall_at_k(['x'], []))

if __name__ == '__main__': unittest.main()
