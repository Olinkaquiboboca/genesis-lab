import unittest
from lab import clinical as c
from lab.server import conceive
class M4Clinical(unittest.TestCase):
 def query(self,id,method,subject=None):
  return c.exam(dict(caseId='dm2.prevention',subject=subject or {'kind':'reference','id':id},method=method,arg='read',requestId='a1',ruleVersion=c.RULE),conceive)
 def test_context(self):
  for n in ('lia','caio'):
   e=self.query('ref:dm2:'+n+':v1','prevention.context');self.assertTrue(e['result']['familyHistory']);self.assertEqual(e['result']['symptoms'],'none_reported');self.assertIn('no_genetic_inference',e['limits']);self.assertEqual(e['kind'],'scripted_context')
 def test_records(self):
  a=self.query('ref:dm2:lia:v1','glucose.record');b=self.query('ref:dm2:caio:v1','glucose.record');self.assertEqual(a['result'],{'status':'not_available'});self.assertFalse(b['result']['confirmed']);self.assertEqual(b['result']['value'],132);self.assertIn('no_diagnosis',b['limits'])
 def test_invalid(self):
  for s in [{'kind':'reference','id':'ref:cyp:leo:v1'},{'kind':'reference','id':'ref:dm2:lia:v1','value':999},{'kind':'family','id':'fake'},{'kind':'reference','id':[]}]:
   with self.assertRaises(c.Invalid):self.query('', 'glucose.record',s)
  with self.assertRaises(c.Invalid):self.query('ref:dm2:lia:v1','dna.HBB')
 def test_catalog(self):
  x=next(x for x in c.extra.MANIFESTS if x['id']=='dm2.prevention');self.assertEqual(x['sourceIds'],['F8','F9']);self.assertTrue(set(x['sourceIds'])<={s['id'] for s in c.SOURCES})
