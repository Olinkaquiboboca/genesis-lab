"""RC7.2: reproducible fictional adult scenarios, NOT disease predictions.

The seed selects a narrative independently of inherited loci. No measured data.
Existing reference records and their replay contract stay unchanged.
"""
from genesis_r3.science import CYP_MAP
from lab import clinical_dm2 as dm2
from lab import clinical_anemia as anemia

CASES = {dm2.CASE, anemia.CASE, 'cyp.therapy'}

def exam(d, conceive, Invalid, spec):
    s=d['subject']; m=d['method']; case=d['caseId']
    if set(s)!={'kind','parents','seed','id'} or not isinstance(s['parents'],list) or len(s['parents'])!=2 or not all(isinstance(x,str) for x in s['parents']) or not isinstance(s['seed'],str) or not isinstance(s['id'],str):
        raise Invalid('Identidade familiar inválida.')
    try: p=conceive(*s['parents'],s['seed'])
    except (ValueError,KeyError,TypeError): raise Invalid('Identidade familiar inválida.')
    if p['id']!=s['id']: raise Invalid('Identidade não corresponde à família.')
    seed=s['seed']; history=m==spec['methods'][0]; sample='history' if history else 'blood'; kind='scripted_context' if history else 'scripted_exam'
    limits=['not_measured','no_prescription','fictional_adult_scenario','no_disease_prediction']
    if case==dm2.CASE:
        n=int(seed[-2:],16)%3
        result=({'age':46,'familyHistory':True,'symptoms':'none_reported','context':['no_recent_tests','single_abnormal_test','recent_screening'][n],'support':'shift_work' if n==0 else 'access_to_followup'} if history else [{'status':'not_available'},{'status':'single_abnormal','test':'fasting_plasma_glucose','value':132,'unit':'mg/dL','confirmed':False},{'status':'within_reference','test':'fasting_plasma_glucose','value':92,'unit':'mg/dL'}][n])
        limits+=['no_genetic_inference','no_diagnosis','no_risk_score']
    elif case==anemia.CASE:
        result={'age':32,'symptom':'fatigue','hemoglobin':'low'} if history else {'iron':'low_ferritin' if int(seed[-4:-2],16)%2==0 else 'no_low_stores_evidence','inflammation':'not_reported','hbb_panel':p['genotype']}
        limits+=['coexistence_possible','ferritin_context_matters','panel_not_confirmatory']
    else:
        if history: result={'context':'no_indication' if int(seed[-6:-4],16)%3==0 else 'acs_pci'}
        else:
            a=sorted(p['panel']['CYP2C19']);result={'alleles':a,'phenotype':CYP_MAP[tuple(a)]};kind='panel_inference';sample='dna';limits+=['effect_not_measured','indication_required']
    return dict(requestId=d['requestId'],eventId=d['requestId'],id=s['id']+'|'+m,subjectId=s['id'],caseId=case,kind=kind,method=m,sampleId=s['id']+'::'+sample,claimIds=[m],result=result,limits=limits,sourceIds=spec['sourceIds'],ruleVersion=d['ruleVersion'])
