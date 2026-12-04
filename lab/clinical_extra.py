"""M3: educational evidence, never a measured clinical result or prescription."""
from genesis_r3.science import g6pd, CYP_MAP
from lab import clinical_dm2 as dm2
from lab import clinical_anemia as anemia
from lab import clinical_family as family
RULE='r4+clinical-v1'
DEFS={
 'g6pd.safety':dict(title='Uma defesa invisível',pillar='Segurança terapêutica',methods=['collection.context','dna.G6PD'],sourceIds=['F5'],refs={'ref:g6:variable:v1':{'context':'recent_transfusion','alleles':['D','N'],'chromosomes':'XX'}}),
 'cyp.therapy':dict(title='O mesmo remédio, a mesma decisão?',pillar='Tratamento',methods=['therapy.context','dna.CYP2C19'],sourceIds=['F6'],refs={'ref:cyp:ana:v1':{'context':'acs_pci','alleles':['*1','*1']},'ref:cyp:leo:v1':{'context':'acs_pci','alleles':['*1','*2']},'ref:cyp:ivo:v1':{'context':'no_indication','alleles':['*1','*2']},'ref:cyp:bia:v1':{'context':'acs_pci','alleles':['*2','*2']},'ref:cyp:rui:v1':{'context':'acs_pci','alleles':['*1','*17']},'ref:cyp:luz:v1':{'context':'acs_pci','alleles':['*17','*17']}}),
 'abo.transfusion':dict(title='Uma gota antes da transfusão',pillar='Segurança transfusional',methods=['abo.antiA','abo.antiB'],sourceIds=['F7'],refs={}),
}
DEFS[dm2.CASE]=dm2.SPEC
DEFS[anemia.CASE]=anemia.SPEC
MANIFESTS=[dict(id=k,status='preview',ruleVersion=RULE,review='human_review_pending',modes=['quick','clinical','free'],**{a:v[a] for a in ('title','pillar','methods','sourceIds')}) for k,v in DEFS.items()]

def extra_exam(d,conceive,Invalid):
    case=d['caseId']
    if case in family.CASES and isinstance(d['subject'],dict) and d['subject'].get('kind')=='family':
        if d['method'] not in DEFS[case]['methods']:raise Invalid('Método indisponível.',404)
        return family.exam(d,conceive,Invalid,DEFS[case])
    if case==dm2.CASE:return dm2.exam(d,Invalid)
    if case==anemia.CASE:return anemia.exam(d,Invalid)
    spec=DEFS[case]; m=d['method']; s=d['subject']
    if m not in spec['methods']:raise Invalid('Método indisponível.',404)
    if not isinstance(s,dict):raise Invalid('Pessoa inválida.')
    ref=s.get('kind')=='reference'; origins=[]
    if ref:
        if set(s)!={'kind','id'} or not isinstance(s['id'],str) or s['id'] not in spec['refs']:raise Invalid('Referência incompatível.')
        p=spec['refs'][s['id']]
    else:
        if case=='cyp.therapy':raise Invalid('Este caso usa contextos clínicos independentes.')
        if s.get('kind')!='family' or set(s)!={'kind','parents','seed','id'} or not isinstance(s['parents'],list) or len(s['parents'])!=2 or any(not isinstance(x,str) for x in s['parents']) or not isinstance(s['seed'],str) or not isinstance(s['id'],str):raise Invalid('Identidade inválida.')
        p=conceive(*s['parents'],s['seed'])
        if p['id']!=s['id']:raise Invalid('Identidade incompatível.')
    kind='scripted_exam' if ref else 'panel_inference'; sample='blood'; limits=['not_measured','no_prescription']
    if m=='collection.context':
        result={'context':p['context'] if ref else 'unknown'};kind='scripted_context' if ref else 'context_unknown';sample='history'
    elif m=='therapy.context':result={'context':p['context']};kind='scripted_context';sample='history'
    elif m=='dna.G6PD':
        alleles=p['alleles'] if ref else p['G6PD'];chrom=p['chromosomes'];result={'alleles':sorted(alleles),'chromosomes':chrom,'phenotype':g6pd(chrom,alleles)['technical']['phenotype'],'origins':[] if ref else p['origins']['G6PD']};sample='dna';limits+=['activity_not_measured','collection_matters']
    elif m=='dna.CYP2C19':
        a=sorted(p['alleles']);result={'alleles':a,'phenotype':CYP_MAP[tuple(a)]};sample='dna';limits+=['effect_not_measured','indication_required']
    else:
        reagent=m[-1];result={'reagent':reagent,'agglutination':reagent in p['panel']['ABO']};limits+=['H_precursor_assumed','compatibility_unknown']
    return {'requestId':d['requestId'],'eventId':d['requestId'],'id':s['id']+'|'+m,'subjectId':s['id'],'caseId':case,'kind':kind,'method':m,'sampleId':s['id']+'::'+sample,'claimIds':[m],'result':result,'limits':limits,'sourceIds':spec['sourceIds'],'ruleVersion':RULE}
