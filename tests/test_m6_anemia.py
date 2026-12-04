import unittest
from lab import clinical as c
from lab.server import conceive
class M6Anemia(unittest.TestCase):
 def exam(self,id,method,subject=None):
  return c.exam(dict(caseId='anemia.differential',subject=subject or {'kind':'reference','id':id},method=method,arg='read',requestId='a1',ruleVersion=c.RULE),conceive)
 def test_same_manifestation_distinct_records(self):
  a,b=('ref:anemia:iris:v1','ref:anemia:teo:v1')
  for id in (a,b):self.assertEqual(self.exam(id,'anemia.context')['result']['hemoglobin'],'low')
  x,y=[self.exam(id,'anemia.differential_record') for id in (a,b)]
  self.assertEqual(x['result']['iron'],'low_ferritin');self.assertFalse(x['result']['confirmed_hbss']);self.assertTrue(y['result']['confirmed_hbss']);self.assertEqual(y['result']['iron'],'no_low_stores_evidence')
  for e in (x,y):self.assertIn('coexistence_possible',e['limits']);self.assertIn('ferritin_context_matters',e['limits']);self.assertEqual(e['kind'],'scripted_exam')
 def test_reject_wrong_subject_or_injected_record(self):
  for s in ({'kind':'family','id':'fake'},{'kind':'reference','id':'ref:hbb:ss:v1'},{'kind':'reference','id':'ref:anemia:iris:v1','iron':'normal'},{'kind':'reference','id':[]}):
   with self.assertRaises(c.Invalid):self.exam('', 'anemia.differential_record',s)
  with self.assertRaises(c.Invalid):self.exam('ref:anemia:iris:v1','dna.HBB')
 def test_catalog(self):
  m=next(x for x in c.extra.MANIFESTS if x['id']=='anemia.differential');self.assertTrue(set(m['sourceIds'])<={x['id'] for x in c.SOURCES});self.assertEqual(m['review'],'human_review_pending')
