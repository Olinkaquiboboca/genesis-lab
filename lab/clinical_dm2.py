"""Fixed educational adult vignettes. No calculator, genetic inference or diagnosis."""
import json
from pathlib import Path
DATA=json.loads(Path(__file__).with_name('dm2.json').read_text(encoding='utf-8'))
CASE='dm2.prevention'
RULE='r4+clinical-v1'
METHODS=['prevention.context','glucose.record']
SOURCES=['F8','F9']
SPEC=dict(title='Mesmo histórico, futuros diferentes?',pillar='Prevenção',methods=METHODS,sourceIds=SOURCES,refs=DATA['subjects'])
def exam(d,Invalid):
    s=d['subject'];m=d['method']
    if m not in METHODS:raise Invalid('Método indisponível.',404)
    if not isinstance(s,dict) or set(s)!={'kind','id'} or s['kind']!='reference' or not isinstance(s['id'],str) or s['id'] not in DATA['subjects']:raise Invalid('Use uma referência fictícia de prevenção, não a família genética.')
    p=DATA['subjects'][s['id']]
    history=m==METHODS[0];r={k:v for k,v in p.items() if k!='exam'} if history else dict(p['exam'])
    return dict(requestId=d['requestId'],eventId=d['requestId'],id=s['id']+'|'+m,subjectId=s['id'],caseId=CASE,kind='scripted_context' if history else 'scripted_exam',method=m,sampleId=s['id']+('::history' if history else '::blood'),claimIds=[m],result=r,limits=['not_measured','no_prescription','no_genetic_inference','no_diagnosis','no_risk_score'],sourceIds=SOURCES,ruleVersion=RULE)
