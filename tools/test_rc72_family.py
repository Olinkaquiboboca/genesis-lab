"""Exercise family variants through the real Python facade and JS replay."""
import json,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from lab.server import conceive,CARDS
from lab import clinical as c
families=[]
for f in sorted(k for k,v in CARDS.items() if v['karyotype']=='XY'):
 for m in sorted(k for k,v in CARDS.items() if v['karyotype']=='XX'):
  for n in range(3):
   ps=[conceive(f,m,f'{i*0x010101:032x}') for i in (2*n,2*n+1)];rows={}
   for case in ['anemia.differential','dm2.prevention','cyp.therapy']:
    for p in ps:
     sub=dict(kind='family',parents=[f,m],seed=p['seed'],id=p['id'])
     for method in c.extra.DEFS[case]['methods']:
      e=c.exam(dict(caseId=case,subject=sub,method=method,arg='read',requestId='a1',ruleVersion=c.RULE),conceive);rows[case+'|'+e['id']]=e
   families.append({'people':ps,'rows':rows})
r=subprocess.run(['node',str(ROOT/'tools/test_rc72_family.js')],input=json.dumps(families),text=True,capture_output=True);print(r.stdout,end='');print(r.stderr,end='',file=sys.stderr);sys.exit(r.returncode)
