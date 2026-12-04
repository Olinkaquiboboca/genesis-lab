"""Run the R95 regression suite using the correct Python-generated fixtures."""
import subprocess,json,time,sys
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'validation/clinical';OUT.mkdir(parents=True,exist_ok=True)
# This mapping was established in M0; all other suites run with Node directly.
M={'test_abo.js':'audit_abo.py','test_inheritance.js':'audit_inheritance.py','test_living.js':'audit_living.py','test_mission.js':'audit_mission.py','test_nexo_challenge.js':'audit_challenge.py','test_scales.js':'audit_scales.py','test_ux23.js':'audit_ux23.py','test_visitor.js':'audit_visitor.py','test_m2_cases.js':'test_m2_cases.py','test_m3_cases.js':'test_m3_cases.py'}
def run(f):
 t=time.monotonic();e=M.get(f.name,f.name);cmd=['python' if e.endswith('.py') else 'node',str(ROOT/'tools'/e)];r=subprocess.run(cmd,cwd=ROOT,capture_output=True,text=True,timeout=60);return {'script':f.name,'entrypoint':e,'exit':r.returncode,'seconds':round(time.monotonic()-t,2),'output':(r.stdout+'\n'+r.stderr)[-2000:]}
with ThreadPoolExecutor(max_workers=3) as ex:rows=list(ex.map(run,sorted((ROOT/'tools').glob('test*.js'))))
(OUT/'js-regression.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2));print(json.dumps({'passed':sum(x['exit']==0 for x in rows),'total':len(rows),'failed':[x['script'] for x in rows if x['exit']]}));sys.exit(any(x['exit'] for x in rows))
