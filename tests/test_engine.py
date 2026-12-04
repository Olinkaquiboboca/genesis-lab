import copy, itertools, json, tempfile, unittest
from collections import Counter
from fractions import Fraction as F
from pathlib import Path
from genesis.engine import Engine, Profile, LOCI, ROOT, canonical, distribution, joint_distribution, distance, validate_catalog, validate_knowledge, read_json, draw_bit, sample_genotype

# Oráculo independente: enumera as 64 combinações de gametas, sem produto de distribuições marginais.
def oracle(p,m):
    c=Counter()
    for left,right in itertools.product(itertools.product(*[p.genotype(g) for g in LOCI]),itertools.product(*[m.genotype(g) for g in LOCI])):
        c[tuple(tuple(sorted((x,y))) for x,y in zip(left,right))]+=1
    return {g:F(n,64) for g,n in c.items()}

def theoretical_profiles():
    options=[list(itertools.combinations_with_replacement(sorted(a),2)) for _,a in LOCI.values()]
    return [Profile(str(i),'',tuple(zip(LOCI,gs))) for i,gs in enumerate(itertools.product(*options))]

class EngineTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.e=Engine(); cls.rows=cls.e.profiles(); cls.p,cls.m=cls.rows[1],cls.rows[4]
    def test_hbb_nine_crosses(self):
        gs=['AA','AS','SS']; exp=[(1,0,0),(F(1,2),F(1,2),0),(0,1,0),(F(1,2),F(1,2),0),(F(1,4),F(1,2),F(1,4)),(0,F(1,2),F(1,2)),(0,1,0),(0,F(1,2),F(1,2)),(0,0,1)]
        for (a,b),want in zip(itertools.product(gs,repeat=2),exp):
            d=distribution('HBB',list(a),list(b)); self.assertEqual(tuple(d.get(tuple(g),0) for g in gs),want)
    def test_abo_crosses(self):
        self.assertEqual(distribution('ABO',list('AO'),list('BO')),{tuple(g):F(1,4) for g in ['AB','AO','BO','OO']})
        self.assertEqual(distribution('ABO',list('AB'),list('OO')),{tuple('AO'):F(1,2),tuple('BO'):F(1,2)})
        self.assertEqual(distribution('ABO',list('AB'),list('AB')),{tuple('AA'):F(1,4),tuple('AB'):F(1,2),tuple('BB'):F(1,4)})
    def test_abo_all_phenotypes(self):
        for g,w in {'AA':'A','AO':'A','AB':'AB','BB':'B','BO':'B','OO':'O'}.items():
            self.assertEqual(self.e.interpretation('ABO',list(g))['id'],'ABO_'+w)
    def test_oca2_crosses(self):
        n,r='N','R136Ter'
        self.assertEqual(distribution('OCA2',[n,r],[n,r]),{(n,n):F(1,4),(n,r):F(1,2),(r,r):F(1,4)})
        self.assertEqual(distribution('OCA2',[r,r],[n,n]),{(n,r):F(1)})
    def test_oca2_visual_limits(self):
        for g in [('N','N'),('N','R136Ter')]: self.assertEqual(self.e.interpretation('OCA2',g)['visual']['pigmentacao'],'nao_determinada')
        self.assertIsNone(self.e.interpretation('OCA2',('R136Ter','R136Ter'))['visual']['cor_exata'])
    def test_all_2916_theoretical_crosses(self):
        ps=theoretical_profiles(); self.assertEqual(len(ps),54)
        for p,m in itertools.product(ps,repeat=2):
            actual=joint_distribution(p,m); self.assertEqual(actual,oracle(p,m)); self.assertEqual(sum(actual.values()),1)
    def test_joint_example(self):
        d=joint_distribution(self.p,self.m); self.assertEqual(len(d),36)
        self.assertEqual(d[(('S','S'),('A','B'),('R136Ter','R136Ter'))],F(1,64))
        self.assertEqual(sum(v for g,v in d.items() if g[0]==('S','S') and g[2]==('R136Ter','R136Ter')),F(1,16))
    def test_all_catalog_pairs(self):
        covered=set()
        for p,m in itertools.combinations(self.rows,2):
            d=joint_distribution(p,m); self.assertEqual(d,oracle(p,m)); covered.update(d)
        self.assertEqual(len(covered),54)
    def test_inheritance_and_swap(self):
        for p,m in itertools.combinations(self.rows,2):
            for i in range(16):
                seed=f'{i:032x}'; r=self.e.conceive(p.code,m.code,seed)
                g=tuple(tuple(r['inheritance'][l]['genotype']) for l in LOCI)
                self.assertEqual(g,sample_genotype(p,m,seed)); self.assertIn(g,joint_distribution(p,m))
                self.assertEqual(g,sample_genotype(m,p,seed))
                for l in LOCI:
                    for c,parent in zip(r['inheritance'][l]['contributions'],(p,m)):
                        self.assertEqual(c['parent_id'],parent.id); self.assertEqual(c['allele'],parent.genotype(l)[c['copy_index']])
    def test_replay_and_tamper(self):
        r=self.e.conceive(self.p.code,self.m.code,'0'*32); self.assertEqual(r,self.e.replay(r)); self.assertEqual(r,Engine().replay(r))
        for field in ['seed','catalog_sha256','knowledge_sha256','engine_version','joint_probability','result_sha256']:
            bad=copy.deepcopy(r); bad[field]='f'*32
            with self.assertRaises(ValueError): self.e.replay(bad)
    def test_replay_catalog_change(self):
        r=self.e.conceive(self.p.code,self.m.code,'0'*32); data=read_json(ROOT/'data/catalog.json'); data['profiles'][0]['genotypes']['ABO']=['B','B']
        with tempfile.TemporaryDirectory() as td:
            path=Path(td)/'catalog.json'; path.write_text(json.dumps(data)); changed=Engine(catalog_path=path)
            with self.assertRaises(ValueError): changed.replay(r)
    def test_no_mutable_leak(self):
        card=self.e.parent_card(self.p.code); card['loci']['HBB']['technical']['genotype'][0]='Z'
        self.assertEqual(self.e.parent_card(self.p.code)['loci']['HBB']['technical']['genotype'],['A','S'])
        r=self.e.conceive(self.p.code,self.m.code,'0'*32); r['findings'][0]['label']='changed'
        self.assertNotEqual(self.e.conceive(self.p.code,self.m.code,'0'*32)['findings'][0]['label'],'changed')
    def test_r1_hbb_compatibility(self):
        import hashlib
        for p in self.rows[:6]:
            for i in range(128):
                seed=f'{i:032x}'; old=hashlib.sha256(json.dumps(['genesis-hbb-r1','HBB',seed,p.id],ensure_ascii=True,separators=(',',':')).encode()).digest()[0]&1
                self.assertEqual(draw_bit(seed,p.id,'HBB'),old)
    def test_bad_codes_seeds(self):
        for code in [None,'A'*11,'A'*13,'N'*12,'a'*12,'A'*12]:
            with self.assertRaises(ValueError): self.e.lookup(code)
        with self.assertRaises(ValueError): self.e.pair(self.p.code,self.p.code)
        for seed in ['',0,'F'*32,'g'*32]:
            with self.assertRaises(ValueError): self.e.conceive(self.p.code,self.m.code,seed)
    def test_hamming_all_one_two_changes(self):
        codes=[p.code for p in self.rows]; self.assertGreaterEqual(min(distance(a,b) for a,b in itertools.combinations(codes,2)),5)
        total=0
        for code in codes:
            for n in (1,2):
                for positions in itertools.combinations(range(12),n):
                    for bases in itertools.product(*(sorted(set('ACGT')-{code[i]}) for i in positions)):
                        arr=list(code)
                        for i,b in zip(positions,bases): arr[i]=b
                        with self.assertRaises(ValueError): self.e.lookup(''.join(arr))
                        total+=1
        self.assertEqual(total,7560)
    def test_catalog_validation(self):
        d=read_json(ROOT/'data/catalog.json')
        for mutate in [lambda d:d['profiles'][1].update(id=d['profiles'][0]['id']),lambda d:d['profiles'][1].update(code=d['profiles'][0]['code']),lambda d:d['profiles'][0]['genotypes'].pop('ABO'),lambda d:d['profiles'][0]['genotypes'].update(HBB=['A','C'])]:
            bad=copy.deepcopy(d); mutate(bad)
            with self.assertRaises(ValueError): validate_catalog(bad)
    def test_knowledge_fails_closed(self):
        d=read_json(ROOT/'data/knowledge.json')
        for mutate in [lambda d:d['loci']['OCA2'].update(chromosome=11),lambda d:d['loci']['ABO']['outcomes'].pop('A/B'),lambda d:d['loci']['HBB']['outcomes']['A/S'].update(refs=['missing'])]:
            bad=copy.deepcopy(d); mutate(bad)
            with self.assertRaises(ValueError): validate_knowledge(bad)
    def test_duplicate_json_key(self):
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/'x.json'; p.write_text('{"a":1,"a":2}')
            with self.assertRaises(ValueError): read_json(p)
    def test_distinct_siblings(self):
        gs={sample_genotype(self.p,self.m,f'{i:032x}') for i in range(1024)}
        self.assertEqual(gs,set(joint_distribution(self.p,self.m)))
    def test_scope_and_routes(self):
        r=self.e.conceive(self.p.code,self.m.code,'0'*32)
        self.assertEqual(len(r['findings']),3); self.assertEqual(len({f['route'] for f in r['findings']}),3)
        self.assertTrue(all(f['refs'] and f['scope'] and f['clinical'] for f in r['findings']))
        self.assertIn('Não simulamos resposta',r['clinical_summary'])

if __name__=='__main__': unittest.main()
