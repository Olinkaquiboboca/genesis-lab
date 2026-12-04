"""Offline smoke on real HTTP, no camera and no external resources requested."""
import json,sys,threading,re,hashlib
from pathlib import Path
from urllib.request import Request,urlopen
from urllib.error import HTTPError
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from lab.server import Handler,ThreadingHTTPServer,clinical
srv=ThreadingHTTPServer(('127.0.0.1',0),Handler);threading.Thread(target=srv.serve_forever,daemon=True).start();base=f'http://127.0.0.1:{srv.server_port}'
checks=[]
def call(path,body=None,headers=None):
 req=Request(base+path,data=body,headers=headers or {},method='POST' if body is not None else 'GET')
 try:
  with urlopen(req,timeout=5) as f:return f.status,f.headers,f.read()
 except HTTPError as e:return e.code,e.headers,e.read()
def check(label,condition):
 assert condition,label;checks.append(label)
try:
 for path in ('/','/journey','/journey-classic','/clinical'):
  status,h,b=call(path);check(path+' HTTP 200',status==200);check(path+' CSP',"script-src 'self'" in h['Content-Security-Policy'] and 'unsafe-inline' not in h['Content-Security-Policy']);html=b.decode();check(path+' no inline script',not re.search(r'<script(?![^>]*\bsrc=)[^>]*>',html,re.I));
  for u in re.findall(r'(?:src|href)="(/[^"?# ]+)"',html):
   if u.endswith(('.css','.js')):st,headers,_=call(u);check(path+' resource '+u,st==200 and headers['X-Content-Type-Options']=='nosniff')
 st,_,body=call('/api/clinical/v1/cases');cases=json.loads(body);check('six previews',st==200 and len(cases)==6 and len({x['id'] for x in cases})==6 and all(x['review']=='human_review_pending' for x in cases));sources=json.loads(call('/api/clinical/v1/sources')[2]);check('all manifest sources resolved',all(set(x['sourceIds'])<={y['id'] for y in sources} for x in cases));
 for f in sorted((ROOT/'lab/assets/nexo').glob('*.mp3')):
  st,h,b=call('/nexo/'+f.name);check(f.name+' local audio byte identity',st==200 and h['Content-Type']=='audio/mpeg' and hashlib.sha256(b).digest()==hashlib.sha256(f.read_bytes()).digest())
 for f in sorted((ROOT/'lab/assets/sfx').glob('*.wav')):
  st,h,b=call('/sfx/'+f.name);check(f.name+' local sound byte identity',st==200 and b==f.read_bytes())
 st,h,b=call('/nexo/doctor.glb');check('GLB byte identity',st==200 and b==(ROOT/'lab/assets/nexo/doctor.glb').read_bytes());check('invalid Host',call('/clinical',headers={'Host':'evil.invalid'})[0]==403);check('foreign Origin',call('/api/clinical/v1/exam',b'{}',{'Origin':'http://evil.invalid','Content-Type':'application/json'})[0]==403);check('invalid MIME',call('/api/clinical/v1/exam',b'{}',{'Content-Type':'text/plain'})[0]==415);check('oversized body',call('/api/clinical/v1/exam',b'x'*4097,{'Content-Type':'application/json'})[0]==413);check('path traversal',call('/nexo/../server.py')[0]==404);check('malformed JSON',call('/api/clinical/v1/exam',b'{',{'Content-Type':'application/json'})[0]==400)
 print(json.dumps({'status':'pass','scope':'real localhost HTTP without webcam or outbound request; no browser policy execution','checks':len(checks),'details':checks},ensure_ascii=False,indent=2))
finally:srv.shutdown();srv.server_close()
