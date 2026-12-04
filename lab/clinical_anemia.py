"""Fixed adult educational records. Neither a diagnosis service nor a prescription."""
from copy import deepcopy
CASE='anemia.differential'
RULE='r4+clinical-v1'
METHODS=['anemia.context','anemia.differential_record']
SOURCES=['F10','F3']
REFS={
 'ref:anemia:iris:v1':{'context':{'age':32,'symptom':'fatigue','hemoglobin':'low'},'record':{'iron':'low_ferritin','inflammation':'not_reported','hemoglobins':'HbA_panel','confirmed_hbss':False}},
 'ref:anemia:teo:v1':{'context':{'age':34,'symptom':'fatigue','hemoglobin':'low'},'record':{'iron':'no_low_stores_evidence','inflammation':'not_reported','hemoglobins':'HbSS_confirmed','confirmed_hbss':True}}
}
SPEC=dict(title='O mesmo cansaço, causas diferentes',pillar='Diagnóstico',methods=METHODS,sourceIds=SOURCES,refs=REFS)
def exam(d,Invalid):
    s=d['subject'];m=d['method']
    if m not in METHODS:raise Invalid('Método indisponível.',404)
    if not isinstance(s,dict) or set(s)!={'kind','id'} or s['kind']!='reference' or not isinstance(s['id'],str) or s['id'] not in REFS:raise Invalid('Use uma referência fictícia de anemia.')
    history=m==METHODS[0];r=deepcopy(REFS[s['id']]['context' if history else 'record'])
    return dict(requestId=d['requestId'],eventId=d['requestId'],id=s['id']+'|'+m,subjectId=s['id'],caseId=CASE,kind='scripted_context' if history else 'scripted_exam',method=m,sampleId=s['id']+('::history' if history else '::blood'),claimIds=[m],result=r,limits=['not_measured','no_prescription','coexistence_possible','ferritin_context_matters'],sourceIds=SOURCES,ruleVersion=RULE)
