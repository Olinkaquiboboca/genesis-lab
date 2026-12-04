"""R2: herança autossômica de loci independentes. Sem predição clínica."""
from dataclasses import dataclass
from collections import Counter
from fractions import Fraction
from itertools import combinations, combinations_with_replacement, product
from pathlib import Path
import hashlib, json, re, secrets

VERSION='genesis-multilocus-r2.0'
ROOT=Path(__file__).resolve().parent.parent
LOCI={'HBB':(11,('A','S')), 'ABO':(9,('A','B','O')), 'OCA2':(15,('N','R136Ter'))}
DISCLAIMER='Simulação educacional de perfis fictícios; não é diagnóstico, genoma completo, nem previsão individual de sintomas, tratamento ou risco clínico.'

def canonical_json(value):
    return json.dumps(value,ensure_ascii=True,sort_keys=True,separators=(',',':'),allow_nan=False)

def digest(value): return hashlib.sha256(canonical_json(value).encode()).hexdigest()
def read_json(path):
    def strict(items):
        result={}
        for k,v in items:
            if k in result: raise ValueError('Chave JSON duplicada: '+k)
            result[k]=v
        return result
    return json.loads(Path(path).read_text(encoding='utf-8'),object_pairs_hook=strict)

def distance(a,b):
    if len(a)!=len(b): raise ValueError('Comprimentos diferentes')
    return sum(x!=y for x,y in zip(a,b))

def canonical(locus,pair):
    if locus not in LOCI or not isinstance(pair,(tuple,list)) or len(pair)!=2: raise ValueError('Locus ou genótipo inválido')
    allowed=LOCI[locus][1]
    if any(not isinstance(x,str) or x not in allowed for x in pair): raise ValueError('Alelo não suportado: '+locus)
    return tuple(sorted(pair))

def key(pair): return '/'.join(pair)

def validate_knowledge(k):
    if k['version']!='r2.0' or set(k['loci'])!=set(LOCI): raise ValueError('Conhecimento incompatível com R2')
    for locus,(chrom,alleles) in LOCI.items():
        spec=k['loci'][locus]
        if type(spec['chromosome']) is not int or spec['chromosome']!=chrom or set(spec['alleles'])!=set(alleles): raise ValueError('Locus, cromossomo ou alelos incompatíveis')
        if set(spec['outcomes'])!={key(g) for g in combinations_with_replacement(sorted(alleles),2)}: raise ValueError('Tabela de interpretação incompleta')
        for result in spec['outcomes'].values():
            if not all(isinstance(result[f],str) and result[f] for f in ('id','label','plain','technical','clinical','route')): raise ValueError('Interpretação inválida')
            if not result['refs'] or not set(result['refs'])<=set(k['sources']): raise ValueError('Referência não cadastrada')
        if not spec['refs'] or not set(spec['refs'])<=set(k['sources']): raise ValueError('Referência não cadastrada')
    if len({s['chromosome'] for s in k['loci'].values()})!=len(LOCI): raise ValueError('Ligação genética não suportada')
    return k

@dataclass(frozen=True)
class Profile:
    id:str
    code:str
    genotypes:tuple
    def genotype(self,locus): return dict(self.genotypes)[locus]
    def record(self): return {'id':self.id,'code':self.code,'genotypes':{g:list(a) for g,a in self.genotypes}}

def validate_catalog(data):
    if data['version']!='r2.0' or not isinstance(data['profiles'],list) or len(data['profiles'])<2: raise ValueError('Catálogo inválido')
    profiles=[]; ids=set(); codes=set()
    for row in data['profiles']:
        pid,code,gs=row['id'],row['code'],row['genotypes']
        if not isinstance(pid,str) or not re.fullmatch(r'[A-Za-z0-9_-]{1,64}',pid) or pid in ids: raise ValueError('ID inválido/duplicado')
        if not isinstance(code,str) or not re.fullmatch(r'[ACGT]{12}',code) or code in codes: raise ValueError('Código inválido/duplicado')
        if not isinstance(gs,dict) or set(gs)!=set(LOCI): raise ValueError('Loci ausentes ou não suportados')
        profiles.append(Profile(pid,code,tuple((g,canonical(g,gs[g])) for g in LOCI)))
        ids.add(pid); codes.add(code)
    if any(distance(a,b)<5 for a,b in combinations(codes,2)): raise ValueError('Distância mínima 5 exigida')
    return {p.code:p for p in profiles}

def distribution(locus,a,b):
    a,b=canonical(locus,a),canonical(locus,b)
    counts=Counter(canonical(locus,(x,y)) for x,y in product(a,b))
    return {g:Fraction(n,4) for g,n in sorted(counts.items())}

def joint_distribution(p,m):
    ds=[distribution(g,p.genotype(g),m.genotype(g)) for g in LOCI]
    result={}
    for combo in product(*(d.items() for d in ds)):
        prob=Fraction(1)
        for _,v in combo: prob*=v
        result[tuple(g for g,_ in combo)]=prob
    return result

def draw_bit(seed, parent_id, locus):
    # HBB mantém exatamente o domínio R1 para os mesmos IDs/seeds.
    version='genesis-hbb-r1' if locus=='HBB' else VERSION
    msg=json.dumps([version,locus,seed,parent_id],ensure_ascii=True,separators=(',',':')).encode()
    return hashlib.sha256(msg).digest()[0]&1

def valid_seed(seed):
    if not isinstance(seed,str) or not re.fullmatch(r'[0-9a-f]{32}',seed): raise ValueError('Seed: 32 caracteres hexadecimais minúsculos')
    return seed

def sample_genotype(p,m,seed):
    return tuple(canonical(g,(p.genotype(g)[draw_bit(seed,p.id,g)],m.genotype(g)[draw_bit(seed,m.id,g)])) for g in LOCI)

class Engine:
    def __init__(self,catalog_path=None,knowledge_path=None):
        self._knowledge=validate_knowledge(read_json(knowledge_path or ROOT/'data/knowledge.json'))
        self._catalog=validate_catalog(read_json(catalog_path or ROOT/'data/catalog.json'))
        self.catalog_hash=digest(sorted((p.record() for p in self._catalog.values()),key=lambda p:p['id']))
        self.knowledge_hash=digest(self._knowledge)
    def lookup(self,code):
        if not isinstance(code,str) or not re.fullmatch(r'[ACGT]{12}',code): raise ValueError('Leitura inválida; 12 bases canônicas exigidas')
        if code not in self._catalog: raise ValueError('Código desconhecido; releia a placa')
        return self._catalog[code]
    def pair(self,a,b):
        p,m=self.lookup(a),self.lookup(b)
        if p.id==m.id: raise ValueError('A mesma identidade parental não pode ocupar os dois lugares')
        return p,m
    def profiles(self): return tuple(sorted(self._catalog.values(),key=lambda p:p.id))
    def interpretation(self,locus,genotype):
        return json.loads(canonical_json(self._knowledge['loci'][locus]['outcomes'][key(canonical(locus,genotype))]))
    def parent_card(self,code):
        p=self.lookup(code); cards={}
        for g,(chrom,_) in LOCI.items():
            a=p.genotype(g); spec=self._knowledge['loci'][g]; result=self.interpretation(g,a)
            cards[g]={'accessible':{'label':result['label'],'explanation':result['plain']},'technical':{'chromosome':chrom,'genotype':list(a),'alleles':[spec['alleles'][x] for x in a],'explanation':result['technical'],'scope':spec['scope'],'refs':result['refs']}}
        return json.loads(canonical_json({'profile_id':p.id,'plate_code':p.code,'loci':cards,'disclaimer':DISCLAIMER}))
    def odds(self,a,b):
        p,m=self.pair(a,b); ds={g:distribution(g,p.genotype(g),m.genotype(g)) for g in LOCI}; joint=joint_distribution(p,m)
        return {'parents':[p.id,m.id],'loci':{g:{key(k):str(v) for k,v in d.items()} for g,d in ds.items()},'joint':[{'genotypes':{g:key(k) for g,k in zip(LOCI,combo)},'probability':str(prob)} for combo,prob in sorted(joint.items())], 'assumption':'Segregação independente dos três loci em cromossomos distintos; probabilidades por concepção, não prevalência ou risco clínico.'}
    def conceive(self,a,b,seed=None):
        seed=valid_seed(secrets.token_hex(16) if seed is None else seed); p,m=self.pair(a,b)
        inherited={}; findings=[]
        for g,(chrom,_) in LOCI.items():
            spec=self._knowledge['loci'][g]; contrib=[]
            for role,parent in zip(('paterna','materna'),(p,m)):
                i=draw_bit(seed,parent.id,g); pair=parent.genotype(g); allele=pair[i]
                contrib.append({'origin':role,'parent_id':parent.id,'parent_genotype':list(pair),'copy_index':i,'allele':allele,'allele_metadata':spec['alleles'][allele]})
            genotype=canonical(g,[c['allele'] for c in contrib]); interp=self.interpretation(g,genotype)
            inherited[g]={'chromosome':chrom,'genotype':list(genotype),'contributions':contrib,'probability':str(distribution(g,p.genotype(g),m.genotype(g))[genotype]),'finding_id':interp['id']}
            findings.append({'locus':g,**interp,'scope':spec['scope']})
        genotype_tuple=tuple(tuple(inherited[g]['genotype']) for g in LOCI)
        result={'engine_version':VERSION,'catalog_sha256':self.catalog_hash,'knowledge_sha256':self.knowledge_hash,'seed':seed,'parents':[p.record(),m.record()], 'inheritance':inherited,'joint_probability':str(joint_distribution(p,m)[genotype_tuple]),'findings':findings,'clinical_summary':'Genes ajudam a explicar características e orientar investigações; histórico, ambiente e exames também importam. Não simulamos resposta a tratamento.', 'disclaimer':DISCLAIMER}
        result=json.loads(canonical_json(result))
        result['result_sha256']=digest(result)
        return result
    def replay(self,record):
        if not isinstance(record,dict): raise ValueError('Registro inválido')
        if (record.get('engine_version'),record.get('catalog_sha256'),record.get('knowledge_sha256'))!=(VERSION,self.catalog_hash,self.knowledge_hash): raise ValueError('Versão ou dados incompatíveis; use o pacote original')
        try: parents=record['parents']; new=self.conceive(parents[0]['code'],parents[1]['code'],record['seed'])
        except (KeyError,IndexError,TypeError) as e: raise ValueError('Registro incompleto') from e
        if canonical_json(new)!=canonical_json(record): raise ValueError('Registro divergente da reprodução')
        return new
