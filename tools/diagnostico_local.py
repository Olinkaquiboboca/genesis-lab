"""Portable Ubuntu baseline probe. Only --prepare-vision permits installation.
No frames, personal records, or serial numbers are persisted. Run with Python 3.
"""
import argparse, json, os, platform, socket, subprocess, time, hashlib, shutil, re
from pathlib import Path
from urllib.request import urlopen, Request
from urllib.error import HTTPError
p=argparse.ArgumentParser();p.add_argument('project',type=Path);p.add_argument('--out',type=Path,default=Path('diagnostico-m0.json'));p.add_argument('--prepare-vision',action='store_true');p.add_argument('--camera',action='store_true');p.add_argument('--benchmark',action='store_true');a=p.parse_args();root=a.project.resolve();assert (root/'iniciar.sh').is_file()
r={'scope':'Local equipment probe; not a visitor study; no automatic physical approval','platform':platform.system(),'kernel':platform.release(),'machine':platform.machine(),'python':platform.python_version(),'logical_cpu':os.cpu_count(),'camera_devices_count':len(list(Path('/dev').glob('video[0-9]*'))),'launcher_sha256':hashlib.sha256((root/'iniciar.sh').read_bytes()).hexdigest(),'commands':{}}
def cmd(name,args,timeout=30):
 if not shutil.which(args[0]) and not Path(root/args[0]).is_file():r['commands'][name]={'status':'unavailable'};return None
 start=time.monotonic()
 try:
  c=subprocess.run(args,cwd=root,capture_output=True,text=True,timeout=timeout);r['commands'][name]={'exit':c.returncode,'seconds':round(time.monotonic()-start,3),'stdout':c.stdout[-16000:],'stderr':c.stderr[-4000:]};return c.returncode
 except subprocess.TimeoutExpired:r['commands'][name]={'status':'timeout','seconds':timeout};return None
# Do not collect user names, exact file paths outside project, network addresses or hardware serials.
if Path('/proc/cpuinfo').exists():
 t=Path('/proc/cpuinfo').read_text();m=re.search(r'^model name\s*:\s*(.+)$',t,re.M);r['cpu_model']=m.group(1) if m else None
if Path('/proc/meminfo').exists():r['memory_kib']=int(re.search(r'MemTotal:\s*(\d+)',Path('/proc/meminfo').read_text())[1])
if shutil.which('lspci'):
 t=subprocess.run(['lspci'],capture_output=True,text=True).stdout;r['graphics']=[x for x in t.splitlines() if re.search('VGA|3D controller|Display controller',x,re.I)]
cmd('node',['node','--version']);cmd('browser',['chromium','--version']);cmd('launcher_syntax',['bash','-n','iniciar.sh'])
if a.prepare_vision:cmd('vision_setup',['bash','iniciar.sh','--setup-vision'],900)
if (root/'.venv/bin/python').is_file():cmd('vision_ready',['.venv/bin/python','-c','import cv2; from experience.vision.mediapipe_adapter import Recognizer; assert hasattr(cv2,"aruco"); r=Recognizer(); r.close(); print("ready")'],60)
else:r['commands']['vision_ready']={'status':'not_installed'}
if a.camera:
 if r['commands']['vision_ready'].get('exit')==0:cmd('camera_check',['bash','iniciar.sh','--camera-check'],90)
 else:r['commands']['camera_check']={'status':'blocked','reason':'vision not ready; use --prepare-vision explicitly'}
else:r['commands']['camera_check']={'status':'not_requested'}
if a.benchmark:cmd('cpu_raster',['node','tools/benchmark_r39.js'],60)
# Real shell startup and actual HTTP, no browser injection. Free port is ephemeral.
with socket.socket() as sock:sock.bind(('127.0.0.1',0));port=sock.getsockname()[1]
start=time.monotonic();proc=subprocess.Popen(['bash','iniciar.sh','--no-camera','--port',str(port)],cwd=root,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True);base=f'http://127.0.0.1:{port}'
def req(path,body=None,headers=None):
 try:f=urlopen(Request(base+path,data=body,headers=headers or {}),timeout=3)
 except HTTPError as e:f=e
 with f:return f.status,dict(f.headers),f.read()
try:
 for i in range(50):
  try:status,h,b=req('/api/catalog');break
  except OSError:
   if proc.poll() is not None:raise RuntimeError('launcher stopped')
   time.sleep(.1)
 else:raise RuntimeError('no server response')
 catalog=json.loads(b);r['server']={'startup_seconds':round(time.monotonic()-start,3),'catalog_count':len(catalog),'checks':[]};checks=r['server']['checks']
 def check(name,actual,expected):checks.append({'name':name,'actual':actual,'expected':expected,'pass':actual==expected})
 check('catalog status',status,200);check('catalog count',len(catalog),12)
 st,h,b=req('/journey-classic');check('classic status',st,200);r['server']['classic_inline_flag']=b'window.GENESIS_CLASSIC=true' in b;r['server']['csp']=h.get('Content-Security-Policy')
 st,h,b=req('/api/ux-hand');check('manual camera disabled',json.loads(b)['present'],False)
 x=next(x for x in catalog if x['role']=='XY');y=next(x for x in catalog if x['role']=='XX');payload=json.dumps({'father':x['id'],'mother':y['id'],'seed':'0'*32}).encode();head={'Content-Type':'application/json'}
 st,h,b=req('/api/conceive',payload,head);check('conceive',st,200);check('replay same response',req('/api/conceive',payload,head)[2]==b,True)
 check('duplicate parent rejected',req('/api/family',json.dumps({'father':x['id'],'mother':x['id']}).encode(),head)[0],400);check('invalid host rejected',req('/',headers={'Host':'example.invalid'})[0],403);check('external origin rejected',req('/api/conceive',payload,{**head,'Origin':'https://example.invalid'})[0],403);check('unknown endpoint',req('/api/clinical')[0],404)
 r['server']['all_checks_pass']=all(c['pass'] for c in checks)
except Exception as e:r['server']={'status':'failed','error':str(e)}
finally:
 proc.terminate()
 try:proc.communicate(timeout=5)
 except subprocess.TimeoutExpired:proc.kill();proc.communicate()
a.out.parent.mkdir(parents=True,exist_ok=True);a.out.write_text(json.dumps(r,indent=2,ensure_ascii=False));print('Relatório:',a.out)
raise SystemExit(0 if r.get('server',{}).get('all_checks_pass') else 1)
