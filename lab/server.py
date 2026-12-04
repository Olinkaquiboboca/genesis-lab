"""Genesis Lab: one current public application, bound to localhost."""
import argparse,json,re,secrets,hashlib
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
from genesis_r4.engine import Engine
from lab import clinical
ROOT=Path(__file__).resolve().parent
ENGINE=Engine()
CARDS={c['profile_id']:c for c in ENGINE.heredity.cards()}
CODES={p.id:p.code for p in ENGINE.heredity.legacy.profiles()}

CAST=json.loads((ROOT/'assets'/'cast-r13.json').read_text())
POOLS={role:[a['id'] for a in CAST if a['role_artistic']==role] for role in ('XY','XX')}
# Stable and distinct catalog appearances; visual assignment is not a genotype prediction.
PARENT_MODELS={i:POOLS[role][k] for role in POOLS for k,i in enumerate(sorted(i for i,c in CARDS.items() if c['karyotype']==role))}
NAMES={'P01':'Miguel','P02':'Lucas','P03':'Rafael','P04':'Helena','P05':'Laura','P06':'André','P07':'Sofia','P08':'Pedro','P09':'Clara','P10':'Marina','P11':'Gabriel','P12':'Isabela'}
def parent_panel(c):
    return {g:list(v['technical']['diplotype' if g=='CYP2C19' else 'genotype']) for g,v in c['loci'].items()}

def catalog():
    return [{'id':i,'name':NAMES[i],'role':c['karyotype'],'hbb':c['loci']['HBB']['technical']['genotype'],'label':c['loci']['HBB']['accessible']['label'],'avatar':PARENT_MODELS[i], 'traits':{g:v['accessible']['label'] for g,v in c['loci'].items()},'panel':parent_panel(c)} for i,c in sorted(CARDS.items())]

def appearance(seed,role,p,m):
    pool=[a for a in POOLS[role] if a not in (PARENT_MODELS[p],PARENT_MODELS[m])]
    digest=hashlib.sha256(('genesis-visual-r13:'+seed).encode()).digest()
    return pool[int.from_bytes(digest[:4],'big')%len(pool)]

def family(p,m):
    if p not in CARDS or m not in CARDS or CARDS[p]['karyotype']!='XY' or CARDS[m]['karyotype']!='XX':raise ValueError('Escolha uma contribuição XY e uma XX do catálogo.')
    x,y=ENGINE.heredity.pair(CODES[p],CODES[m]); distributions=ENGINE.heredity.distributions(x,y); dist=distributions[0]
    from genesis_r3.engine import AUTO
    marginal={g:[{'state':list(k),'probability':str(v)} for k,v in sorted(d.items())] for g,d in zip(AUTO+('G6PD_XY',),distributions)}
    return {'father':p,'mother':m,'hbb_odds':{''.join(k):str(v) for k,v in dist.items()},'marginal':marginal}

def conceive(p,m,seed=None):
    f=family(p,m); seed=secrets.token_hex(16) if seed is None else seed
    if not isinstance(seed,str) or not re.fullmatch('[0-9a-f]{32}',seed):raise ValueError('Seed inválida.')
    r=ENGINE.conceive(CODES[p],CODES[m],seed); h=r['inheritance']; g=''.join(h['genotypes']['HBB'])
    return {'id':r['individual_id'],'family':f,'seed':seed,'genotype':g,'contributions':h['contributions']['HBB'],'chromosomes':h['karyotype'],'avatar':appearance(seed,h['karyotype'],p,m), 'appearance_options':[a for a in POOLS[h['karyotype']] if a not in (PARENT_MODELS[p],PARENT_MODELS[m])],'panel':h['genotypes'],'G6PD':h['G6PD'],'origins':{**h['contributions'],'G6PD': ([{'origin':'paterna','parent_id':p,'allele':h['X_trace']['paternal_allele']}] if h['karyotype']=='XX' else [])+[{'origin':'materna','parent_id':m,'allele':h['X_trace']['maternal_allele']}]}}

class Handler(BaseHTTPRequestHandler):
    def log_message(self,*args):pass
    def reply(self,status,data,mime='application/json; charset=utf-8'):
        if isinstance(data,dict) or isinstance(data,list):data=json.dumps(data,ensure_ascii=False).encode()
        self.send_response(status);self.send_header('Content-Type',mime);self.send_header('Content-Length',str(len(data)));self.send_header('Cache-Control','no-store');self.send_header('X-Content-Type-Options','nosniff');self.send_header('Content-Security-Policy',"default-src 'self'; style-src 'self'; script-src 'self'; img-src 'self' data:; object-src 'none'; frame-ancestors 'none'");self.end_headers();self.wfile.write(data)
    def valid_host(self):return self.headers.get('Host') in (f'127.0.0.1:{self.server.server_port}',f'localhost:{self.server.server_port}')
    def do_GET(self):
        if not self.valid_host():return self.reply(403,{'error':'Host inválido'})
        if self.path=='/api/clinical/v1/cases':return self.reply(200,[clinical.MANIFEST,*clinical.extra.MANIFESTS])
        if self.path=='/api/clinical/v1/sources':return self.reply(200,clinical.SOURCES)
        if self.path=='/api/clinical/v1/health':return self.reply(200,{'ruleVersion':clinical.RULE,'status':'preview','assets':'svg+cpu' })
        if self.path=='/api/clinical/v1/diagnostics':
            # Read-only snapshot: unlike /api/ux-hand, never changes the scan lease.
            feed=getattr(self.server,'camera_feed',None);f=feed.snapshot() if feed else {};v=f.get('vision',{})
            return self.reply(200,{'configured':bool(f.get('configured')),'camera':v.get('camera','disabled'),'hands':v.get('hands','disabled'),'plates':v.get('plates','disabled'),'seq':f.get('seq',0),'hand_present':bool(f.get('present')),'plate_ready':bool(f.get('plates_enabled'))})
        if self.path=='/api/catalog':return self.reply(200,catalog())
        if self.path in ('/api/ux-hand','/api/ux-hand?scan=1'):
            feed=getattr(self.server,'camera_feed',None)
            if feed and hasattr(feed,'request_scan'):feed.request_scan(self.path.endswith('?scan=1'))
            return self.reply(200,feed.snapshot() if feed else {'present':False,'seq':0,'status':'Câmera desativada. Use mouse ou teclado.'})
        files={'/':('index.html','text/html; charset=utf-8'),'/clinical':('clinical.html','text/html; charset=utf-8'),'/case.css':('case.css','text/css; charset=utf-8'),'/journey':('index.html','text/html; charset=utf-8'),'/credits':('credits.html','text/html; charset=utf-8'),'/style.css':('style.css','text/css; charset=utf-8')}
        files.update({f'/{n}':(n,'application/javascript; charset=utf-8') for n in ('clinical-portraits.js','clinical-shell.js','clinical-orbit.js','clinical-models.js','clinical-bench.js','clinical-optics.js','evidence-board.js','clinical-guard.js','clinical-input.js','clinical-stage.js','case-expansion.js','case-scenes/dm2.js','case-scenes/expansion.js','case-scenes/anemia-story.js','case-scenes/family-story.js','hbb-model.js','case-registry.js','clinical-ledger.js','case-session.js','case-storage.js','case-dialogue.js','case-scenes/hbb.js','case-view.js','motion.js','consult-r16.js','ledger-r18.js','public-model.js','ux23-model.js','molecules.js','illustrations.js','abo-surface.js','abo-inheritance.js','scale-journey.js','scale-visual.js','living-lab.js','spatial-lab.js','molecular-lab.js','liver-lab.js','hepatic-lab.js','lab-route.js','visitor-guide.js','interaction.js','discovery.js','doctor-guide.js','nexo-challenge.js','nexo-voice.js','bench-3d.js','mission.js','mission-audio.js','mission-dialogue.js','nexo-3d.js','shared-bench.js','app.js')})
        if self.path in {f'/visual/{n}.png' for n in ('parent','intermediate','active','platelet-rest','platelet-active','erythrocyte')}:
            return self.reply(200,(ROOT/'assets'/self.path.lstrip('/')).read_bytes(),'image/png')
        if self.path=='/nexo/doctor.glb':return self.reply(200,(ROOT/'assets'/'nexo'/'doctor.glb').read_bytes(),'model/gltf-binary')
        if re.fullmatch(r'/nexo-natural/[0-9a-f]{16}\.mp3', self.path):
            path=ROOT/'assets'/self.path.lstrip('/')
            if path.is_file():return self.reply(200,path.read_bytes(),'audio/mpeg')
        if re.fullmatch(r'/nexo/[0-9]{3}\.mp3', self.path):
            path=ROOT/'assets'/self.path.lstrip('/')
            if path.is_file():return self.reply(200,path.read_bytes(),'audio/mpeg')
        if re.fullmatch(r'/sfx/(pick|drop|scan|dose|read|discover|reply|clump|retry)\.wav',self.path):
            path=ROOT/'assets'/self.path.lstrip('/')
            if path.is_file():return self.reply(200,path.read_bytes(),'audio/wav')
        if self.path=='/journey-classic':
            html=(ROOT/'web'/'index.html').read_text()
            return self.reply(200,html.encode('utf-8'),'text/html; charset=utf-8')
        if self.path in files:
            f,m=files[self.path];return self.reply(200,(ROOT/'web'/f).read_bytes(),m)
        return self.reply(404,{'error':'Não encontrado'})
    def do_POST(self):
        if not self.valid_host() or self.headers.get('Origin') not in (None,'http://'+self.headers.get('Host','')):return self.reply(403,{'error':'Origem inválida'})
        if self.path not in ('/api/family','/api/conceive','/api/clinical/v1/exam'):return self.reply(404,{'error':'Não encontrado'})
        try:
            if self.headers.get_content_type()!='application/json':return self.reply(415,{'error':'JSON obrigatório'})
            n=int(self.headers.get('Content-Length','0'))
            if not 0<n<=(4096 if self.path=='/api/clinical/v1/exam' else 512):return self.reply(413,{'error':'Tamanho inválido'})
            self.connection.settimeout(2); d=json.loads(self.rfile.read(n))
            if self.path=='/api/clinical/v1/exam':return self.reply(200,clinical.exam(d,conceive))
            if not isinstance(d,dict) or set(d)!=({'father','mother'} if self.path=='/api/family' else {'father','mother','seed'}) or any(not isinstance(v,str) for v in d.values()):raise ValueError('Entrada inválida.')
            result=family(d['father'],d['mother']) if self.path=='/api/family' else conceive(d['father'],d['mother'],d['seed']);return self.reply(200,result)
        except clinical.Invalid as e:return self.reply(e.status,{'error':str(e)})
        except (ValueError,TypeError,TimeoutError,UnicodeError):return self.reply(400,{'error':'Dados inválidos ou perfis incompatíveis.'})

def main():
    p=argparse.ArgumentParser();p.add_argument('--port',type=int,default=8001);p.add_argument('--gesture-model',default=None,help='Modelo MediaPipe Gesture Recognizer .task local');p.add_argument('--camera',default='auto',help='auto (padrão), índice ou caminho /dev/videoN');p.add_argument('--camera-check',action='store_true',help='Lista dispositivos e verifica um quadro sem iniciar o servidor');p.add_argument('--plates',action='store_true',default=True,help='Ativa leitura ArUco (padrão)');p.add_argument('--no-plates',dest='plates',action='store_false');p.add_argument('--no-camera',action='store_true',help='Executa sem webcam');a=p.parse_args();from lab.camera_device import camera_spec
    try:a.camera=camera_spec(a.camera)
    except ValueError as e:p.error(str(e))
    if a.camera_check:
        from lab.camera_device import open_capture,failure_message
        from threading import Event
        try:import cv2
        except ImportError:p.error('Instale a visão com bash iniciar.sh --setup-vision')
        cap,img,device,rows=open_capture(cv2,a.camera,Event())
        if cap is not None:cap.release()
        print(json.dumps({'camera':device,'devices':rows,'message':'Quadro recebido.' if device else failure_message(rows)},ensure_ascii=False,indent=2))
        raise SystemExit(0 if device else 1)
    s=ThreadingHTTPServer(('127.0.0.1',a.port),Handler);from lab.ux24_camera import SharedCamera;s.camera_feed=SharedCamera(a.gesture_model,a.camera,a.plates and not a.no_camera,enabled=not a.no_camera);s.camera_feed.start();print(f'Genesis Lab: http://127.0.0.1:{s.server_port}',flush=True)
    try:s.serve_forever()
    except KeyboardInterrupt:pass
    finally:s.camera_feed.close();s.server_close()
if __name__=='__main__':main()
