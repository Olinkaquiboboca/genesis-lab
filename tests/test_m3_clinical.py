import unittest
from lab.server import conceive
from lab import clinical as c
class M3Clinical(unittest.TestCase):
 def setUp(self):
  p=conceive('P01','P04','0'*32);self.p=p;self.s=dict(kind='family',parents=['P01','P04'],seed=p['seed'],id=p['id'])
 def exam(self,case,method,s=None):return c.exam(dict(caseId=case,method=method,subject=s or self.s,arg='read',requestId='a1',ruleVersion=c.RULE),conceive)
 def test_abo(self):
  for reagent in ['A','B']:
   e=self.exam('abo.transfusion','abo.anti'+reagent);self.assertEqual(e['result']['agglutination'],reagent in self.p['panel']['ABO']);self.assertIn('compatibility_unknown',e['limits'])
 def test_g6pd(self):
  e=self.exam('g6pd.safety','dna.G6PD');self.assertEqual(e['result']['alleles'],sorted(self.p['G6PD']));self.assertIn('activity_not_measured',e['limits']);self.assertEqual(self.exam('g6pd.safety','collection.context')['result']['context'],'unknown')
  ref=dict(kind='reference',id='ref:g6:variable:v1');self.assertEqual(self.exam('g6pd.safety','dna.G6PD',ref)['result']['phenotype'],'variável');self.assertEqual(self.exam('g6pd.safety','collection.context',ref)['result']['context'],'recent_transfusion')
 def test_cyp(self):
  results=[]
  for n in ['leo','ivo']:
   s=dict(kind='reference',id=f'ref:cyp:{n}:v1');results.append((self.exam('cyp.therapy','therapy.context',s)['result'],self.exam('cyp.therapy','dna.CYP2C19',s)['result']))
  self.assertEqual(results[0][1],results[1][1]);self.assertNotEqual(results[0][0],results[1][0]);self.assertEqual(self.exam('cyp.therapy','dna.CYP2C19')['result']['alleles'],sorted(self.p['panel']['CYP2C19']))
 def test_cross_case(self):
  self.assertRaises(c.Invalid,self.exam,'abo.transfusion','dna.G6PD');self.assertRaises(c.Invalid,self.exam,'g6pd.safety','dna.G6PD',dict(kind='reference',id='ref:cyp:leo:v1'));self.assertRaises(c.Invalid,self.exam,'abo.transfusion','abo.antiA',{**self.s,'id':'bad'})
