"""Export genuine motor data and facade responses, then run JS state tests."""
import json,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from lab.server import conceive,CARDS
from lab import clinical as c
families=[]
for f in sorted(k for k,v in CARDS.items() if v['karyotype']=='XY'):
 for m in sorted(k for k,v in CARDS.items() if v['karyotype']=='XX'):
  ps=[conceive(f,m,f'{i:032x}') for i in range(2)];rows={}
  for p in ps:
   for method in c.MANIFEST['methods']:
    e=c.exam(dict(caseId=c.CASE,subject=dict(kind='family',parents=[f,m],seed=p['seed'],id=p['id']),method=method,arg='read',requestId='a1',ruleVersion=c.RULE),conceive);rows[e['id']]=e
  for method in c.MANIFEST['methods']:
   e=c.exam(dict(caseId=c.CASE,subject=dict(kind='reference',id=c.REF),method=method,arg='read',requestId='a1',ruleVersion=c.RULE),conceive);rows[e['id']]=e
  families.append({'people':ps,'rows':rows})
r=subprocess.run(['node',str(ROOT/'tools/test_m2_cases.js')],input=json.dumps(families),text=True,capture_output=True);print(r.stdout,end='');print(r.stderr,end='',file=sys.stderr);sys.exit(r.returncode)
