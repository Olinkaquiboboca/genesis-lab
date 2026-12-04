"""Generate one independent seeded sibling pair for each of the 36 catalog crosses."""
import json, subprocess, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from lab.server import catalog,conceive
p=[x['id'] for x in catalog() if x['role']=='XY'];m=[x['id'] for x in catalog() if x['role']=='XX']
pairs=[[conceive(a,b,f'{k:032x}'),conceive(a,b,f'{k+10000:032x}')] for k,(a,b) in enumerate(((a,b) for a in p for b in m),1)]
subprocess.run(['node',str(ROOT/'tools/test_mission.js')],input=json.dumps(pairs),text=True,check=True)
