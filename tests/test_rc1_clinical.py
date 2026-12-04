import unittest
from lab import clinical as c
from lab.server import conceive
class RC1Clinical(unittest.TestCase):
 def q(self,case,id,method):
  return c.exam(dict(caseId=case,subject={'kind':'reference','id':id},method=method,arg='read',requestId='a1',ruleVersion=c.RULE),conceive)
 def test_nina(self):
  e=self.q('dm2.prevention','ref:dm2:nina:v1','glucose.record');self.assertEqual(e['result'],{'status':'within_reference','test':'fasting_plasma_glucose','value':92,'unit':'mg/dL','hba1c':5.3});self.assertIn('no_diagnosis',e['limits']);self.assertIn('no_risk_score',e['limits']);self.assertTrue(self.q('dm2.prevention','ref:dm2:nina:v1','prevention.context')['result']['familyHistory'])
 def test_all_five_profiles(self):
  refs={'ana':'normal','leo':'intermediário','ivo':'intermediário','bia':'lento','rui':'rápido','luz':'ultrarrápido'}
  for name,profile in refs.items():
   with self.subTest(name=name):
    e=self.q('cyp.therapy',f'ref:cyp:{name}:v1','dna.CYP2C19');self.assertEqual(e['result']['phenotype'],profile);self.assertIn('effect_not_measured',e['limits']);self.assertIn('indication_required',e['limits']);self.assertEqual(self.q('cyp.therapy',f'ref:cyp:{name}:v1','therapy.context')['result']['context'],'no_indication' if name=='ivo' else 'acs_pci')
 def test_cross_case(self):
  with self.assertRaises(c.Invalid):self.q('dm2.prevention','ref:cyp:luz:v1','glucose.record')
  with self.assertRaises(c.Invalid):self.q('cyp.therapy','ref:dm2:nina:v1','dna.CYP2C19')
