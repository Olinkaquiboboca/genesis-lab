"""Shared camera: independent hand/plate initialization and observable failures."""
from time import monotonic
from threading import Thread
from lab.ux_camera import CameraFeed, StablePointer
from lab.camera_device import open_capture, failure_message, valid_frame

class PlateGate:
    def __init__(self): self.reset()
    def reset(self): self.profile=None; self.since=None; self.last=None; self.count=0
    def feed(self, reading, t):
        p=reading.profile if reading and reading.reason=='valida' and reading.quality>=.55 else None
        if not p or (self.last is not None and (t<=self.last or t-self.last>.45)):self.reset()
        if not p:return {'profile':None,'progress':0,'reason':getattr(reading,'reason','sem_placa')}
        if p!=self.profile:self.profile=p;self.since=t;self.count=0
        self.last=t;self.count+=1
        progress=min(1,(t-self.since)/.65,self.count/4)
        return {'profile':p if progress>=1 else None,'candidate':p,'progress':progress,'reason':'valida' if progress>=1 else 'estabilizando'}

class SharedCamera(CameraFeed):
    def __init__(self,model=None,index="auto",plates=False,enabled=None):
        super().__init__(model,index,enabled if enabled is not None else bool(plates or model));self.plates=plates;self.plate={'profile':None,'progress':0,'reason':'desativada'};self.plate_at=0;self.plate_seq=0;self.scan_until=0;self.last_image_at=None
    def status(self,**values):
        with self.lock:self.vision.update(values)
    def start(self):
        if not self.enabled or self.thread is not None:return
        self.status(camera='starting',hands='starting',plates='starting' if self.plates else 'off');self.publish('Inicializando câmera…');self.thread=Thread(target=self.run,daemon=True);self.thread.start()
    def request_scan(self,enabled):
        with self.lock:self.scan_until=monotonic()+2 if enabled else 0
    def scanning(self):
        with self.lock:return monotonic()<self.scan_until
    def publish_plate(self,v):
        with self.lock:self.plate=v;self.plate_at=monotonic();self.plate_seq+=1
    def snapshot(self):
        s=super().snapshot()
        with self.lock:
            p=dict(self.plate) if monotonic()-self.plate_at<=.6 else {'profile':None,'progress':0,'reason':'aguardando'}
            if s['vision']['camera']=='ready' and self.last_image_at is not None and monotonic()-self.last_image_at>2:
                s['vision']['camera']='no_frame';s['present']=False;s['status']='Aguardando novos quadros da câmera…'
            s['vision']['tracking']=bool(s.get('present')) and s['vision']['camera']=='ready'
            s.update(plates_enabled=self.plates and s['vision']['plates']=='ready' and s['vision']['camera']=='ready',plate={**p,'seq':self.plate_seq})
        return s
    def run(self):
        cap=recognizer=reader=None
        try:
            import cv2
            try:
                from experience.vision.mediapipe_adapter import Recognizer
                recognizer=Recognizer(self.model);self.status(hands='ready',backend=recognizer.backend)
            except Exception as e:
                self.status(hands='error',hand_error=type(e).__name__+': '+str(e)[:180])
            if self.plates:
                try:
                    from experience.vision.plates import Reader
                    from genesis_r4.engine import Engine
                    reader=Reader(Engine().heredity.cards());self.status(plates='ready')
                except Exception as e:self.status(plates='error',plate_error=type(e).__name__+': '+str(e)[:180])
            if not recognizer and not reader:
                self.status(camera='error');self.publish('Visão não instalada. Execute bash iniciar.sh --setup-vision.');return
            gate=PlateGate();pointer=StablePointer();failures=0;img=None
            def report(rows):
                self.status(devices=[dict(r) for r in rows])
            was_scanning=False
            while not self.stop.is_set():
                if cap is None:
                    self.status(camera='starting',device=None)
                    cap,img,device,rows=open_capture(cv2,self.index,self.stop,report)
                    if cap is None:
                        error=failure_message(rows)
                        self.status(camera='error',camera_error=error,device=None)
                        self.publish_plate({'profile':None,'progress':0,'reason':'erro'})
                        self.publish(error+' Nova tentativa automática em 3 s.')
                        self.stop.wait(3);continue
                    failures=0;gate.reset();pointer.reset()
                    self.status(camera='ready',camera_error=None,device=device['path'],resolution=device['resolution'])
                else:
                    try:ok,img=cap.read()
                    except Exception:ok,img=False,None
                    if not ok or not valid_frame(img):
                        failures+=1;gate.reset();pointer.reset()
                        self.publish_plate({'profile':None,'progress':0,'reason':'sem_imagem'})
                        self.status(camera='no_frame');self.publish('Sem imagem. Tentando recuperar a câmera…')
                        if failures>=3:
                            cap.release();cap=None;self.status(device=None);self.stop.wait(1)
                        else:self.stop.wait(.15)
                        continue
                t=monotonic();failures=0
                with self.lock:self.last_image_at=t;self.vision['camera']='ready'
                scanning=self.scanning()
                if was_scanning and not scanning:
                    gate.reset();self.publish_plate({'profile':None,'progress':0,'reason':'aguardando'})
                was_scanning=scanning
                if reader and scanning:
                    try:
                        r=reader.read(img);self.publish_plate(gate.feed(r,t))
                    except Exception as e:
                        self.status(plates='error',plate_error=type(e).__name__);reader=None;gate.reset();self.publish_plate({'profile':None,'progress':0,'reason':'erro'})
                        r=None
                    if r and r.reason!='sem_placa':
                        pointer.reset();self.publish('Leitura de placa · retire-a para usar gestos.');continue
                if recognizer is None:
                    self.publish('Gestos indisponíveis. Consulte o diagnóstico.');continue
                try:points,category,score=recognizer(img,t)
                except Exception as e:
                    pointer.reset();self.status(hands='error',hand_error=type(e).__name__+': '+str(e)[:180]);self.publish('Falha no rastreamento. Consulte o diagnóstico.');self.stop.wait(.2);continue
                self.status(hands='ready',hand_error=None);h,w=img.shape[:2];thumb=category=='Thumb_Up' and score>=.65;point=pointer.feed(points,w,h,t,'thumb' if thumb else 'point')
                if point is None or category in ('Closed_Fist','Thumb_Down'):
                    pointer.reset();self.publish('Mostre uma mão, com boa iluminação.');continue
                self.publish('Joinha · confirme' if point['gesture']=='thumb' else 'Aponte · faça a pinça · solte',point)
        except Exception as e:
            self.status(camera='error',camera_error=type(e).__name__+': '+str(e)[:180]);
            if self.vision['hands']=='starting':self.status(hands='error',hand_error='Falha na inicialização da visão')
            if self.vision['plates']=='starting':self.status(plates='error',plate_error='Falha na inicialização da visão')
            self.publish_plate({'profile':None,'progress':0,'reason':'erro'});self.publish('Câmera indisponível. Consulte o diagnóstico; use mouse ou teclado.')
        finally:
            if cap is not None:cap.release()
            if recognizer is not None:recognizer.close()
