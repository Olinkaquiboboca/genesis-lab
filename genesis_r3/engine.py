"""R3: extensão isolada da R2. Quatro loci autossômicos e G6PD ligado ao X."""
from collections import Counter
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import hashlib, json, secrets
from genesis import engine as old
from .science import cyp, g6pd, SCIENCE
VERSION='genesis-r3.0'
ROOT=Path(__file__).resolve().parent.parent
AUTO=tuple(old.LOCI)+('CYP2C19',)
CYP=('*1','*2','*17')
G6=('N','D')
DISCLAIMER='Simulação educacional de indivíduos fictícios; painel parcial, não diagnóstico, prescrição, prognóstico ou previsão de resposta individual. XX/XY é uma simplificação cromossômica, não determina identidade de gênero.'

def canon(pair): return tuple(sorted(pair))
def dist(p,m):
    return {k:F(v,4) for k,v in Counter(canon(x) for x in product(p,m)).items()}
def bit(seed,pid,domain):
    if domain in old.LOCI: return old.draw_bit(seed,pid,domain)
    return hashlib.sha256(old.canonical_json([VERSION,seed,pid,domain]).encode()).digest()[0]&1

def normalized_finding(item):
    return {'locus':item['locus'],'id':item['id'],'label':item['label'],'accessible':{'label':item['label'],'explanation':item['plain']},'technical':{'explanation':item['technical'],'refs':item['refs']},'clinical':item['clinical'],'route':item['route'],'scope':item['scope']}

def xdist(p,m):
    return {k:F(v,4) for k,v in Counter(('XX',)+canon((p,ma)) if pa==0 else ('XY',ma) for pa,ma in product((0,1),m)).items()}

def xstate(p,m,seed):
    ix=bit(seed,p['id'],'sex_chromosome'); im=bit(seed,m['id'],'maternal_X')
    a=m['G6PD'][im]; b=p['G6PD'][0] if ix==0 else None
    return (('XX',)+canon((a,b)) if b is not None else ('XY',a)), {'paternal_chromosome':'X' if ix==0 else 'Y','paternal_allele':b,'maternal_chromosome':'X','maternal_copy_index':im,'maternal_allele':a}

class Engine:
    def __init__(self, extension=None):
        self.legacy=old.Engine()
        data=old.read_json(extension or ROOT/'data/extension_r3.json')
        if data.get('version')!='r3.0' or not isinstance(data.get('profiles'),list): raise ValueError('Extensão inválida')
        self.rows={}
        expected={p.id for p in self.legacy.profiles()}
        for r in data['profiles']:
            if set(r)!= {'id','karyotype','CYP2C19','G6PD'} or r['id'] not in expected or r['id'] in self.rows: raise ValueError('Perfil inválido/duplicado')
            sex=r['karyotype']
            if sex not in ('XX','XY'): raise ValueError('Cariótipo fora do escopo')
            for g,allowed,n in [('CYP2C19',CYP,2),('G6PD',G6,2 if sex=='XX' else 1)]:
                if not isinstance(r[g],list) or len(r[g])!=n or any(a not in allowed for a in r[g]): raise ValueError('Alelo/ploidia inválidos: '+g)
            self.rows[r['id']]=dict(r,CYP2C19=list(canon(r['CYP2C19'])),G6PD=list(canon(r['G6PD'])))
        if set(self.rows)!=expected or {r['karyotype'] for r in self.rows.values()}!={'XX','XY'}: raise ValueError('Catálogo incompleto')
        self.data_hash=old.digest({'legacy':self.legacy.catalog_hash,'knowledge':self.legacy.knowledge_hash,'extension':self.rows,'science':SCIENCE})
    def pair(self,a,b):
        p,m=self.legacy.pair(a,b)
        if self.rows[p.id]['karyotype']==self.rows[m.id]['karyotype']: raise ValueError('Este modelo requer um perfil XY e um XX; escolha outra placa.')
        if self.rows[p.id]['karyotype']=='XX': p,m=m,p
        return p,m
    def auto_pair(self,p,g):
        return p.genotype(g) if g in old.LOCI else tuple(self.rows[p.id][g])
    def card(self,code):
        r=self.legacy.parent_card(code); row=self.rows[r['profile_id']]
        r['karyotype']=row['karyotype']; r['loci']['CYP2C19']=cyp(row['CYP2C19']); r['loci']['G6PD']=g6pd(row['karyotype'],row['G6PD']); r['disclaimer']=DISCLAIMER
        return r
    def cards(self): return [self.card(p.code) for p in self.legacy.profiles()]
    def distributions(self,p,m):
        return [dist(self.auto_pair(p,g),self.auto_pair(m,g)) for g in AUTO]+[xdist(self.rows[p.id]['G6PD'][0],self.rows[m.id]['G6PD'])]
    def joint(self,p,m):
        out={}
        for combo in product(*(d.items() for d in self.distributions(p,m))):
            prob=F(1)
            for _,v in combo: prob*=v
            out[tuple(k for k,_ in combo)]=prob
        return out
    def sample(self,p,m,seed):
        return tuple(canon((self.auto_pair(p,g)[bit(seed,p.id,g)],self.auto_pair(m,g)[bit(seed,m.id,g)])) for g in AUTO)+(xstate(self.rows[p.id],self.rows[m.id],seed)[0],)
    def odds(self,a,b):
        p,m=self.pair(a,b); ds=self.distributions(p,m); joint=self.joint(p,m)
        return {'parents':[p.id,m.id],'marginal':{g:[{'state':list(k),'probability':str(v)} for k,v in sorted(d.items())] for g,d in zip(AUTO+('G6PD_XY',),ds)},'joint':[{'states':dict(zip(AUTO+('G6PD_XY',),k)),'probability':str(v)} for k,v in sorted(joint.items())], 'scope':DISCLAIMER}
    def conceive(self,a,b,seed=None):
        seed=old.valid_seed(secrets.token_hex(16) if seed is None else seed); p,m=self.pair(a,b)
        base=self.legacy.conceive(p.code,m.code,seed); state=self.sample(p,m,seed); x,trace=xstate(self.rows[p.id],self.rows[m.id],seed)
        contributions={}
        for g in AUTO:
            contributions[g]=[{ 'parent_id':parent.id,'origin':role,'copy_index':bit(seed,parent.id,g),'allele':self.auto_pair(parent,g)[bit(seed,parent.id,g)]} for parent,role in ((p,'paterna'),(m,'materna'))]
        result={'engine_version':VERSION,'data_sha256':self.data_hash,'seed':seed,'parents':[{'code':v.code,**self.rows[v.id]} for v in (p,m)],'legacy_r2':base,'genotypes':dict(zip(AUTO,state[:-1])),'karyotype':x[0],'G6PD':x[1:],'contributions':contributions,'X_trace':trace,'joint_probability':str(self.joint(p,m)[state]),'findings':[normalized_finding(f) for f in base['findings']]+[cyp(state[3]),g6pd(x[0],x[1:])], 'clinical_summary':'O painel ilustra herança e diferenças biológicas que podem orientar investigação. Na prática, exames, indicação clínica e contexto também importam.', 'disclaimer':DISCLAIMER}
        result=json.loads(old.canonical_json(result)); result['result_sha256']=old.digest(result); return result
    def replay(self,r):
        if not isinstance(r,dict) or r.get('engine_version')!=VERSION or r.get('data_sha256')!=self.data_hash: raise ValueError('Versão/dados incompatíveis')
        new=self.conceive(r['parents'][0]['code'],r['parents'][1]['code'],r['seed'])
        if old.canonical_json(new)!=old.canonical_json(r): raise ValueError('Registro divergente')
        return new
