import unittest
from validate import assess
class LabTests(unittest.TestCase):
    def setUp(self):
        self.claim=dict(id='X',workload='W',scope='enterprise',dimension='territorial',owner='P',criterion='C',control='K',test='T',evidence={'status':'missing'})
    def test_missing_evidence_is_unverified(self):
        self.assertEqual(assess(self.claim)['status'],'UNVERIFIED')
    def test_missing_owner_is_invalid(self):
        self.claim['owner']=''
        self.assertEqual(assess(self.claim)['status'],'INVALID')
    def test_bad_scope_is_invalid(self):
        self.claim['scope']='universal'
        self.assertEqual(assess(self.claim)['status'],'INVALID')
    def test_test_record_is_not_compliance(self):
        self.claim['evidence']={'status':'tested','source':'mock','observed_at':'2026-11-17','outcome':'pass'}
        self.assertEqual(assess(self.claim)['status'],'REVIEW_REQUIRED')
    def test_adverse_observation_blocks_even_without_provenance(self):
        self.claim['evidence']={'status':'missing','outcome':'fail'}
        self.assertEqual(assess(self.claim)['status'],'BLOCKED')
    def test_dated_record_without_outcome_is_unverified(self):
        self.claim['evidence']={'status':'tested','source':'mock','observed_at':'2026-11-17'}
        self.assertEqual(assess(self.claim)['status'],'UNVERIFIED')
    def test_unknown_outcome_is_unverified(self):
        self.claim['evidence']={'status':'tested','source':'mock','observed_at':'2026-11-17','outcome':'unknown'}
        self.assertEqual(assess(self.claim)['status'],'UNVERIFIED')
    def test_invalid_outcome_is_invalid(self):
        self.claim['evidence']={'outcome':'approved'}
        self.assertEqual(assess(self.claim)['status'],'INVALID')
if __name__=='__main__':unittest.main()