import json, tempfile, unittest
from collections import Counter
from fractions import Fraction as F
from itertools import product
from pathlib import Path
from genesis_r3.engine import Engine,AUTO,xdist,dist,xstate
from genesis_r3.science import cyp,g6pd
from genesis_r3.linkage import gametes
from genesis.engine import read_json

# Independent oracle: enumerates the 32 routes through each parent's gametes.
def oracle(e,p,m):
    counts=Counter(); pg=[e.auto_pair(p,g) for g in AUTO]; mg=[e.auto_pair(m,g) for g in AUTO]
    px=e.rows[p.id]['G6PD'][0]; mx=e.rows[m.id]['G6PD']
    for a in product(*pg,('X','Y')):
        for b in product(*mg,mx):
            auto=tuple(tuple(sorted((x,y))) for x,y in zip(a[:4],b[:4]))
            x=('XX',)+tuple(sorted((px,b[4]))) if a[4]=='X' else ('XY',b[4])
            counts[auto+(x,)]+=1
    return {k:F(v,1024) for k,v in counts.items()}

class R3(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.e=Engine(); cls.p,cls.m=cls.e.pair('ATAAACGGATGA','GGTCCACGATAG'); cls.pairs=[(p,m) for p,m in product(cls.e.legacy.profiles(),repeat=2) if cls.e.rows[p.id]['karyotype']=='XY' and cls.e.rows[m.id]['karyotype']=='XX']
    def test_cyp_table(self):
        for pair,phen in [(('*1','*1'),'normal'),(('*1','*2'),'intermediário'),(('*1','*17'),'rápido'),(('*2','*2'),'lento'),(('*2','*17'),'intermediário'),(('*17','*17'),'ultrarrápido')]:
            self.assertEqual(cyp(pair)['technical']['phenotype'],phen); self.assertEqual(cyp(pair),cyp(pair[::-1]))
    def test_g6pd(self):
        for sex,alleles,phen in [('XY',['N'],'função normal assumida no painel'),('XY',['D'],'deficiência prevista'),('XX',['N','N'],'função normal assumida no painel'),('XX',['N','D'],'variável'),('XX',['D','D'],'deficiência prevista')]:
            self.assertEqual(g6pd(sex,alleles)['technical']['phenotype'],phen)
        with self.assertRaises(ValueError):g6pd('XY',['D','N'])
    def test_x_all_crosses(self):
        for p,m in product(('N','D'),(('N','N'),('D','N'),('D','D'))):
            d=xdist(p,m); self.assertEqual(sum(d.values()),1); self.assertEqual(sum(v for k,v in d.items() if k[0]=='XY'),F(1,2))
            self.assertTrue(all(p in k[1:] for k in d if k[0]=='XX'))
            self.assertTrue(all(k[1] in m for k in d if k[0]=='XY'))
    def test_x_example(self):
        self.assertEqual(xdist('D',('D','N')),{('XX','D','D'):F(1,4),('XX','D','N'):F(1,4),('XY','D'):F(1,4),('XY','N'):F(1,4)})
    def test_all_catalog_crosses_oracle(self):
        self.assertEqual(len(self.pairs),36)
        for p,m in self.pairs:
            d=self.e.joint(p,m); self.assertEqual(d,oracle(self.e,p,m)); self.assertEqual(sum(d.values()),1)
    def test_coverage(self):
        s=set().union(*(self.e.joint(p,m) for p,m in self.pairs)); self.assertEqual(len({k[:3] for k in s}),54); self.assertEqual(len(s),1327); self.assertEqual(len({k[:4] for k in s}),290)
    def test_replay_and_order(self):
        a,b=self.p.code,self.m.code; r=self.e.conceive(a,b,'0'*32); self.assertEqual(r,self.e.conceive(b,a,'0'*32)); self.assertEqual(r,self.e.replay(r)); self.assertEqual(r['legacy_r2'],self.e.legacy.conceive(a,b,'0'*32)); self.assertEqual(r['joint_probability'],'1/512')
    def test_tamper(self):
        r=self.e.conceive(self.p.code,self.m.code,'0'*32); r['G6PD']=['N']; self.assertRaises(ValueError,self.e.replay,r)
    def test_same_role(self):
        for a,b in product(self.e.legacy.profiles(),repeat=2):
            if self.e.rows[a.id]['karyotype']==self.e.rows[b.id]['karyotype']: self.assertRaises(ValueError,self.e.pair,a.code,b.code)
    def test_seed(self):
        for bad in ('', 'G'*32,'0'*31,0): self.assertRaises(ValueError,self.e.conceive,self.p.code,self.m.code,bad)
    def test_cards(self):
        for c in self.e.cards(): self.assertEqual(set(c['loci']),set(AUTO)|{'G6PD'}); self.assertIn(c['karyotype'],('XX','XY'))
    def test_sample_support_and_legacy(self):
        for p,m in self.pairs:
            d=self.e.joint(p,m)
            for i in range(40):
                seed=f'{i:032x}'; state=self.e.sample(p,m,seed); self.assertIn(state,d)
                from genesis.engine import sample_genotype
                self.assertEqual(state[:3],sample_genotype(p,m,seed))
    def test_bad_extension(self):
        data=read_json(Path(__file__).resolve().parents[1]/'data/extension_r3.json')
        with tempfile.TemporaryDirectory() as td:
            f=Path(td)/'bad.json'; data['profiles'][0]['G6PD']=['D','N']; f.write_text(json.dumps(data)); self.assertRaises(ValueError,Engine,f)
    def test_linkage_edges(self):
        a,b=('A','B'),('a','b'); self.assertEqual(gametes(a,b,F(0)),{a:F(1,2),b:F(1,2)}); self.assertEqual(set(gametes(a,b,F(1,2)).values()),{F(1,4)})
    def test_linkage_phase(self):
        self.assertEqual(gametes(('A','B'),('a','b'),F(1,10))[('A','B')],F(9,20)); self.assertEqual(gametes(('A','b'),('a','B'),F(1,10))[('A','B')],F(1,20))
    def test_linkage_homozygous(self):
        self.assertEqual(gametes(('A','B'),('A','b'),F(1,3)),{('A','B'):F(1,2),('A','b'):F(1,2)})
    def test_linkage_invalid(self):
        for r in (F(-1,2),F(3,4),0.1): self.assertRaises(ValueError,gametes,('A','B'),('a','b'),r)
    def test_linkage_marginals(self):
        for i in range(51):
            d=gametes(('A','B'),('a','b'),F(i,100)); self.assertEqual(sum(d.values()),1); self.assertEqual(sum(v for k,v in d.items() if k[0]=='A'),F(1,2)); self.assertEqual(sum(v for k,v in d.items() if k[1]=='B'),F(1,2))
    def test_findings_contract(self):
        r=self.e.conceive(self.p.code,self.m.code,'0'*32)
        for f in r['findings']:
            self.assertTrue({'locus','id','label','accessible','technical','clinical','route','scope'}<=set(f)); self.assertIn('refs',f['technical']); self.assertTrue(f['accessible']['explanation'])
