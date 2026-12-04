import unittest
from lab.server import conceive,CARDS
from lab import clinical as c
from genesis_r3.science import CYP_MAP
class FamilyScenarios(unittest.TestCase):
 def get(self,p,case,m,**extra):
  sub=dict(kind='family',parents=[p['family']['father'],p['family']['mother']],id=p['id'],seed=p['seed']);sub.update(extra)
  return c.exam(dict(caseId=case,subject=sub,method=m,arg='read',requestId='a1',ruleVersion=c.RULE),conceive)
 def test_all_parent_pairs(self):
  seen=set();profiles=set();gly=set();contexts=set()
  for f in sorted(k for k,v in CARDS.items() if v['karyotype']=='XY'):
   for m in sorted(k for k,v in CARDS.items() if v['karyotype']=='XX'):
    for i in range(6):
     p=conceive(f,m,f'{i*0x010101:032x}');a=self.get(p,'anemia.differential','anemia.differential_record');r=a['result'];self.assertEqual(r['hbb_panel'],p['genotype']);seen.add((r['hbb_panel'],r['iron']));self.assertNotIn('confirmed_hbss',r);self.assertEqual(self.get(p,'anemia.differential','anemia.context')['result']['hemoglobin'],'low')
     b=self.get(p,'cyp.therapy','dna.CYP2C19');self.assertEqual(b['result']['alleles'],sorted(p['panel']['CYP2C19']));self.assertEqual(b['result']['phenotype'],CYP_MAP[tuple(b['result']['alleles'])]);profiles.add(b['result']['phenotype']);contexts.add(self.get(p,'cyp.therapy','therapy.context')['result']['context'])
     d=self.get(p,'dm2.prevention','glucose.record');gly.add(d['result']['status']);self.assertNotIn('hba1c',d['result']);self.assertIn('no_genetic_inference',d['limits']);self.assertEqual(d,self.get(p,'dm2.prevention','glucose.record'));self.assertTrue(self.get(p,'dm2.prevention','prevention.context')['result']['familyHistory'])
  self.assertEqual(len(seen),6);self.assertEqual(len(profiles),5);self.assertEqual(len(gly),3);self.assertEqual(len(contexts),2)
 def test_forgery(self):
  p=conceive('P01','P04','0'*32)
  for case in ['anemia.differential','cyp.therapy','dm2.prevention']:
   for m in c.extra.DEFS[case]['methods']:
    for kwargs in [{'id':'bad'},{'seed':'x'},{'iron':'low_ferritin'},{'parents':['P01','P01']}]:
     with self.assertRaises(c.Invalid):self.get(p,case,m,**kwargs)
