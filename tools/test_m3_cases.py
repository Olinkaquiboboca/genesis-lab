"""Exercise API against every real family, then replay all new cases in Node."""
import json,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from lab.server import conceive,CARDS
from lab import clinical as c
families=[];profiles=set();queries=0
for f in sorted(k for k,v in CARDS.items() if v['karyotype']=='XY'):
 for m in sorted(k for k,v in CARDS.items() if v['karyotype']=='XX'):
  ps=[conceive(f,m,f'{i:032x}') for i in range(2)];rows={}
  for case,spec in c.extra.DEFS.items():
   subjects=([dict(kind='family',parents=[f,m],seed=p['seed'],id=p['id']) for p in ps] if case not in ('cyp.therapy','dm2.prevention','anemia.differential') else [])+[dict(kind='reference',id=id) for id in spec['refs']]
   for sub in subjects:
    for method in spec['methods']:
     e=c.exam(dict(caseId=case,subject=sub,method=method,arg='read',requestId='a1',ruleVersion=c.RULE),conceive);rows[case+'|'+e['id']]=e;queries+=1
     if method=='dna.G6PD':profiles.add(e['result']['phenotype'])
  families.append({'people':ps,'rows':rows})
assert len(profiles)==3
print(json.dumps({'queries':queries,'families':len(families),'g6pd':sorted(profiles)},ensure_ascii=False),flush=True)
r=subprocess.run(['node',str(ROOT/'tools/test_m3_cases.js')],input=json.dumps(families),text=True,capture_output=True);print(r.stdout,end='');print(r.stderr,end='',file=sys.stderr);sys.exit(r.returncode)
