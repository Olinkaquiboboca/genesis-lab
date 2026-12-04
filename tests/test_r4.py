import copy, itertools, unittest
from fractions import Fraction
from pathlib import Path
from genesis.engine import read_json, digest
from genesis_r4.engine import Engine
from genesis_r4.science import expression, comparisons, epistasis, epistasis_demo, penetrance_demo, SOURCES

P='ATAAACGGATGA'; M='GGTCCACGATAG'; SEED='0'*32
ROOT=Path(__file__).resolve().parent.parent

def states():
    pairs=lambda a:list(itertools.combinations_with_replacement(a,2))
    for h,a,o,c,x in itertools.product(pairs(('A','S')),pairs(('A','B','O')),pairs(('N','R136Ter')),pairs(('*1','*2','*17')),[('XX','N','N'),('XX','N','D'),('XX','D','D'),('XY','N'),('XY','D')]):
        yield dict(HBB=h,ABO=a,OCA2=o,CYP2C19=c),x[0],x[1:]

class R4(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.e=Engine(); cls.r=cls.e.conceive(P,M,SEED)
    def test_preserve_r3_exact(self):
        self.assertEqual(self.r['inheritance'], self.e.heredity.conceive(P,M,SEED))
        self.assertEqual(self.e.from_r3(read_json(ROOT/'tests/fixtures/r3-example.json')),self.r)
    def test_replay(self): self.assertEqual(self.e.replay(self.r),self.r)
    def test_swap(self): self.assertEqual(self.e.conceive(M,P,SEED),self.r)
    def test_tamper_inheritance_even_with_hash(self):
        r=copy.deepcopy(self.r['inheritance']); r['genotypes']['HBB']=['A','A']; r.pop('result_sha256'); r['result_sha256']=digest(r)
        with self.assertRaises(ValueError): self.e.from_r3(r)
    def test_tamper_expression(self):
        r=copy.deepcopy(self.r); r['interpretation']['visual_constraints']['cor_pele']='white'; r.pop('result_sha256'); r['result_sha256']=digest(r)
        with self.assertRaises(ValueError): self.e.replay(r)
    def test_wrong_version(self):
        r=copy.deepcopy(self.r); r['rules_sha256']='0'*64
        with self.assertRaises(ValueError): self.e.replay(r)
    def test_navigation_all_scenes(self):
        overview=self.e.overview(self.r); self.assertEqual(len(overview['routes']),5)
        for route in self.r['interpretation']['routes']:
            ids=[s['id'] for s in route['scenes']]
            for i,s in enumerate(ids):
                view=self.e.scene(self.r,route['id'],s)
                self.assertEqual(view['previous'],ids[i-1] if i else None)
                self.assertEqual(view['next'],ids[i+1] if i+1<len(ids) else None)
                self.assertEqual(view['individual_id'],self.r['individual_id'])
                self.assertEqual(bool(view['clinical_summary']),i+1==len(ids))
            self.assertEqual(self.e.scene(self.r,route['id'])['scene']['id'],ids[0])
    def test_navigation_rejects_wrong_route(self):
        for r,s in [('HBB','oca-gene'),('fake',None)]:
            with self.assertRaises(ValueError): self.e.scene(self.r,r,s)
    def test_exhaustive_expression(self):
        n=0
        for g,k,x in states():
            n+=1; r=expression(g,k,x); routes=r['routes']; self.assertEqual(len(routes),5)
            ids=set(); claims=set()
            for route in routes:
                self.assertEqual(route['entry_scene'],route['scenes'][0]['id'])
                for s in route['scenes']:
                    self.assertNotIn(s['id'],ids); ids.add(s['id']); self.assertEqual(s['asset_status'],'nao_produzido'); self.assertTrue(set(s['refs'])<=SOURCES.keys())
                for c in route['claims']:
                    self.assertNotIn(c['id'],claims); claims.add(c['id']); self.assertTrue(set(c['refs'])<=SOURCES.keys())
            v=r['visual_constraints']; self.assertTrue(all(v[key] is None for key in ('cor_pele','cor_olhos','cor_cabelo','altura','fisionomia','sintomas_visiveis')))
            self.assertEqual(v['pigmentacao']=='reducao_variavel',g['OCA2']==('R136Ter','R136Ter'))
            self.assertEqual(bool(r['coexistence']),g['HBB']==('S','S') and 'D' in x)
            c={c['id']:c for route in routes for c in route['claims']}
            self.assertEqual(c['hbb.severity']['kind'],'indeterminado'); self.assertEqual(c['cyp.outcome']['kind'],'indeterminado'); self.assertEqual(c['g6.hemolysis']['kind'],'indeterminado')
            self.assertEqual(c['g6.activity']['kind']=='indeterminado',k=='XX' and set(x)=={'N','D'})
            self.assertTrue(all(not v['applied_to_individual'] and v['probability'] is None for v in comparisons(routes)))
        self.assertEqual(n,1620)
    def test_epistasis_all(self):
        for a in itertools.combinations_with_replacement('ABO',2):
            for h in [('H','H'),('H','h'),('h','h')]:
                r=epistasis(a,h); self.assertEqual(r['AB_antigens'],sorted(set(a)-{'O'}) if 'H' in h else [])
        r=epistasis_demo(); self.assertEqual(sum(map(Fraction,r['probabilities'].values())),1); self.assertEqual(r['probabilities']['H_ausente'],'1/4'); self.assertEqual(r['probabilities']['AB'],'3/16')
    def test_epistasis_no_change(self):
        before=copy.deepcopy(self.r); epistasis_demo(); self.assertEqual(self.r,before)
    def test_penetrance_boundaries(self):
        for q in ('0','1/4','1/2','1'):
            self.assertEqual(Fraction(penetrance_demo(q)['joint_variant_and_manifestation']),Fraction(q)/2)
        for q in ('-1/4','5/4','nan'):
            with self.assertRaises(ValueError): penetrance_demo(q)
    def test_input_invalid(self):
        for h in [('A','Z'),('A',)]:
            with self.assertRaises(ValueError): epistasis(h,('H','h'))
        with self.assertRaises(ValueError): epistasis(('A','B'),('H','X'))
    def test_same_genotype_context_not_fact(self):
        cs=self.r['comparisons']; self.assertTrue(any(c['id']=='hbf' for c in cs)); self.assertTrue(all(c['kind']=='contexto_hipotetico' and c['probability'] is None for c in cs))
    def test_data_isolation(self):
        r=self.e.conceive(P,M,SEED); r['sources']['HBB']='alterado'; self.assertEqual(self.e.conceive(P,M,SEED),self.r)
