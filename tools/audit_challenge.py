import sys,json,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from lab.server import catalog,conceive
p=catalog();people=[conceive(x['id'],y['id'],f'{i:032x}') for x in p if x['role']=='XY' for y in p if y['role']=='XX' for i in range(4)]
r=subprocess.run(['node',str(ROOT/'tools/test_nexo_challenge.js')],input=json.dumps(people),text=True,capture_output=True);print(r.stdout);print(r.stderr,file=sys.stderr);sys.exit(r.returncode)
