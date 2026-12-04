import json,unittest,threading
from urllib.request import Request,urlopen
from urllib.error import HTTPError
from lab.server import Handler,ThreadingHTTPServer,conceive,CARDS
from lab import clinical as c
class Clinical(unittest.TestCase):
    def setUp(self):
        self.p=conceive('P02','P05','0'*32)
        self.d=dict(caseId=c.CASE,subject=dict(kind='family',parents=['P02','P05'],seed=self.p['seed'],id=self.p['id']),method='hemoglobin.pattern',arg='read',requestId='a1',ruleVersion=c.RULE)
    def test_all_families(self):
        count=0; gs=set()
        for f in sorted(k for k,v in CARDS.items() if v['karyotype']=='XY'):
            for m in sorted(k for k,v in CARDS.items() if v['karyotype']=='XX'):
                for i in range(2):
                    p=conceive(f,m,f'{i:032x}');g=p['genotype'];gs.add(g)
                    for method in c.MANIFEST['methods']:
                        d={**self.d,'subject':dict(kind='family',parents=[f,m],seed=p['seed'],id=p['id']),'method':method}
                        e=c.exam(d,conceive);self.assertEqual(e['subjectId'],p['id']);self.assertEqual(e['result']['pattern'] if method=='hemoglobin.pattern' else e['result']['alleles'],{'AA':['HbA'],'AS':['HbA','HbS'],'SS':['HbS']}[g] if method=='hemoglobin.pattern' else list(g));count+=1
        self.assertEqual(count,144);self.assertEqual(gs,{'AA','AS','SS'})
    def test_invalid(self):
        for field,val,status in [('caseId','dm2.prevention',404),('method','dna.G6PD',404),('ruleVersion','old',409),('arg','x',400),('requestId','x',400),('result',{},400)]:
            with self.subTest(field=field),self.assertRaises(c.Invalid) as e:c.exam({**self.d,field:val},conceive)
            self.assertEqual(e.exception.status,status)
        for field,val in [('seed',None),('id','wrong'),('parents',['P05','P02']),('kind','reference')]:
            with self.subTest(field=field),self.assertRaises(ValueError):c.exam({**self.d,'subject':{**self.d['subject'],field:val}},conceive)
    def test_reference(self):
        d={**self.d,'subject':{'kind':'reference','id':c.REF},'method':'dna.HBB'};e=c.exam(d,conceive);self.assertEqual(e['result'],{'alleles':['S','S'],'origins':[]});self.assertEqual(e['kind'],'scripted_exam')
        with self.assertRaises(c.Invalid):c.exam({**d,'subject':{**d['subject'],'seed':'0'*32}},conceive)
    def test_http(self):
        s=ThreadingHTTPServer(('127.0.0.1',0),Handler);threading.Thread(target=s.serve_forever,daemon=True).start();base=f'http://127.0.0.1:{s.server_port}'
        try:
            with urlopen(base+'/journey-classic') as r:self.assertNotIn(b'<script>window.GENESIS_CLASSIC',r.read());self.assertIn("script-src 'self'",r.headers['Content-Security-Policy'])
            with urlopen(base+'/api/clinical/v1/cases') as r:self.assertEqual(json.load(r),[c.MANIFEST,*c.extra.MANIFESTS])
            with urlopen(base+'/clinical') as r:self.assertIn(b'/case-view.js',r.read())
            def req(data,headers):return urlopen(Request(base+'/api/clinical/v1/exam',data=data,headers=headers))
            with req(json.dumps(self.d).encode(),{'Content-Type':'application/json'}) as r:self.assertEqual(json.load(r)['subjectId'],self.p['id'])
            for data,headers,code in [(b'{}',{},415),(b'x'*4097,{'Content-Type':'application/json'},413),(b'{}',{'Content-Type':'application/json','Origin':'https://evil.invalid'},403),(b'{}',{'Content-Type':'application/json'},400)]:
                with self.assertRaises(HTTPError) as e:req(data,headers)
                self.assertEqual(e.exception.code,code)
        finally:s.shutdown();s.server_close()
