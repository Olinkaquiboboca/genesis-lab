#!/usr/bin/env python3
"""Local, read-only inventory. Never install, expose credentials, or invoke MCP actions."""
import argparse, hashlib, importlib.util, json, shutil, subprocess, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
EXPECTED=['atlas_chromium','blender','codex_apps','codex_tui','figcraft','firefox','playwright','playwright_firefox','roblox-studio']

def run(args,timeout=20):
    try:
        p=subprocess.run(args,cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,timeout=timeout)
        return p.returncode,p.stdout
    except (OSError,subprocess.TimeoutExpired):return None,''

def main():
    p=argparse.ArgumentParser();p.add_argument('--catalog',action='store_true',help='consult local Codex catalog and list MCP names (may use network)'); a=p.parse_args()
    manifest=json.loads((ROOT/'handoff/evidence/baseline/rc8-sha256.json').read_text())
    changed=[];missing=[]
    for name,digest in manifest['files'].items():
        f=ROOT/name
        if not f.is_file():missing.append(name)
        elif hashlib.sha256(f.read_bytes()).hexdigest()!=digest:changed.append(name)
    tools={n:bool(shutil.which(n)) for n in ['codex','graphify','git','python3','node','ffmpeg','blender','chromium','firefox']}
    mods={n:importlib.util.find_spec(n) is not None for n in ['cv2','mediapipe','numpy','playwright','onnxruntime','piper']}
    skills={}
    for base in [ROOT/'.agents/skills',Path.home()/'.agents/skills',Path.home()/'.codex/skills']:
        if base.is_dir():skills[str(base)]=sorted(d.name for d in base.iterdir() if d.is_dir() and (d/'SKILL.md').is_file())
    result={'python':sys.version.split()[0],'tools_on_path':tools,'python_modules_in_current_interpreter':mods,'skill_dirs':skills,'rc8_files':len(manifest['files']),'base_changed':changed,'base_missing':missing,'note':'Changes after G0 are expected; missing/changed at first run require review. No runtime, model or physical test inferred from this inventory.'}
    if tools['codex']:
        code,out=run(['codex','--version']);result['codex_version']=out.strip()[:120] if code==0 else 'unavailable'
        if a.catalog:
            code,out=run(['codex','debug','models'],60)
            # Do not echo catalog, raw output or credentials. Check exact JSON strings.
            result['model_catalog']={'exit':code,'ids_seen':{m:f'"{m}"' in out for m in ['gpt-6-sol','gpt-6.2-sol']},'note':'Presence is not entitlement or a successful model invocation.'}
            code,out=run(['codex','mcp','list'],30)
            result['mcp_list']={'exit':code,'names_seen':{n:any(n==tok for line in out.splitlines() for tok in line.split()) for n in EXPECTED},'note':'Names only; verify live status and tool schemas interactively. No raw config logged.'}
    print(json.dumps(result,ensure_ascii=False,indent=2))
    return 1 if missing else 0
if __name__=='__main__':raise SystemExit(main())
