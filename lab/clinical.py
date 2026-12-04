"""Versioned educational clinical facade. No personal data or clinical diagnosis."""
import re
from lab import clinical_extra as extra
RULE='r4+clinical-v1'
CASE='hbb.investigate'
REF='ref:hbb:ss:v1'
# The catalog is data, not executable expressions or answer keys.
import json
from pathlib import Path
_CATALOG=json.loads(Path(__file__).with_name('clinical_cases.json').read_text(encoding='utf-8'))
assert _CATALOG['schemaVersion']==1 and _CATALOG['ruleVersion']==RULE
SOURCES=_CATALOG['sources']
MANIFEST=next(x for x in _CATALOG['cases'] if x['id']==CASE and x['status']=='preview')
DRAFTS=tuple(x['id'] for x in _CATALOG['cases'] if x['status']=='draft')
assert MANIFEST['methods']==['hemoglobin.pattern','dna.HBB'] and MANIFEST['ruleVersion']==RULE
class Invalid(ValueError):
    def __init__(self,message,status=400):super().__init__(message);self.status=status

def exam(d,conceive):
    if not isinstance(d,dict) or set(d)!={'caseId','subject','method','arg','requestId','ruleVersion'}:raise Invalid('Formato de exame inválido.')
    if d['ruleVersion']!=RULE:raise Invalid('Versão incompatível.',409)
    if not isinstance(d['caseId'],str) or not isinstance(d['method'],str):raise Invalid('Caso ou método inválido.')
    if d['caseId']!=CASE and d['caseId'] not in extra.DEFS:raise Invalid('Caso ou método indisponível.',404)
    if d['arg']!='read' or not isinstance(d['requestId'],str) or not re.fullmatch(r'a[1-9][0-9]{0,2}',d['requestId']):raise Invalid('Ação inválida.')
    if d['caseId'] in extra.DEFS:return extra.extra_exam(d,conceive,Invalid)
    if d['method'] not in MANIFEST['methods']:raise Invalid('Caso ou método indisponível.',404)
    s=d['subject']; origins=[]
    if not isinstance(s,dict):raise Invalid('Sujeito inválido.')
    if s.get('kind')=='family':
        if set(s)!={'kind','parents','seed','id'} or not isinstance(s['seed'],str) or not re.fullmatch('[0-9a-f]{32}',s['seed']) or not isinstance(s['id'],str) or not isinstance(s['parents'],list) or len(s['parents'])!=2 or any(not isinstance(x,str) for x in s['parents']):raise Invalid('Identidade familiar inválida.')
        p=conceive(*s['parents'],s['seed'])
        if p['id']!=s['id']:raise Invalid('Identidade não corresponde à família.')
        g=p['genotype']; origins=p['origins']['HBB']; kind='panel_inference' if d['method']=='hemoglobin.pattern' else 'panel_fact'
    elif s.get('kind')=='reference':
        if set(s)!={'kind','id'} or s['id']!=REF:raise Invalid('Referência inválida.')
        g='SS';kind='scripted_exam'
    else:raise Invalid('Origem inválida.')
    if g not in ('AA','AS','SS'):raise Invalid('Painel fora do modelo A/S.',409)
    m=d['method']; pattern={'AA':['HbA'],'AS':['HbA','HbS'],'SS':['HbS']}[g]
    result={'pattern':pattern} if m=='hemoglobin.pattern' else {'alleles':list(g),'origins':origins}
    return {'requestId':d['requestId'],'eventId':d['requestId'],'id':s['id']+'|'+m,'subjectId':s['id'],'caseId':CASE,'kind':kind,'method':m,'sampleId':s['id']+('::blood' if m=='hemoglobin.pattern' else '::dna'),'claimIds':['hbb.hemoglobin' if m=='hemoglobin.pattern' else 'hbb.genotype'],'result':result,'limits':['A_S_only','adult_reference_pattern','not_measured','severity_unknown'],'sourceIds':MANIFEST['sourceIds'],'ruleVersion':RULE}
