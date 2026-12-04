"""Optional local camera input. No images or landmarks persisted or transmitted.
Uses the existing MediaPipe recognizer; only normalized cursor + pinch ratio reach UI.
"""
from math import hypot, isfinite, exp
from pathlib import Path
from threading import Thread, Event, Lock
from time import monotonic


def cursor_frame(points, width, height, *, mirror=True, anchor=8, clip=False):
    if points is None or len(points) != 21 or width <= 0 or height <= 0:
        return None
    if any(len(p) < 2 or not all(isfinite(v) for v in p[:2]) for p in points):
        return None
    def dist(a,b):
        return hypot((points[a][0]-points[b][0])*width,(points[a][1]-points[b][1])*height)
    palm=dist(0,9)
    if palm<22:return None
    x,y=points[anchor][:2]
    if mirror:x=1-x
    if not clip and not (.14<=x<=.86 and .14<=y<=.86):return None
    if clip and not (-.1<=x<=1.1 and -.1<=y<=1.1):return None
    ratio=dist(4,8)/palm
    if not isfinite(ratio):return None
    return {'x':(x-.14)/.72,'y':(y-.14)/.72,'ratio':ratio,'palm':palm/width}


class StablePointer:
    """Stable hand-base cursor, adaptive time-based smoothing. No OS input.

    The finger tip changes position during a pinch. Use the index MCP and
    palm centre instead; moving the whole hand controls the pointer.
    Keep pinch geometry independent of the filtered cursor.
    """
    def __init__(self): self.reset()
    def reset(self): self.last=None; self.xy=None; self.palm=None; self.gesture=None
    def feed(self, points, width, height, t, gesture='point'):
        if not isfinite(t): self.reset(); return None
        raw=cursor_frame(points,width,height,anchor=5,clip=True)
        if raw is None:
            self.reset(); return None
        # Wider comfortable mapping; boundary saturation instead of hand loss.
        x=.65*points[5][0]+.35*points[9][0]
        y=.65*points[5][1]+.35*points[9][1]
        x=max(0.,min(1.,(1-x-.18)/.64));y=max(0.,min(1.,(y-.18)/.64))
        # thumb and pointer use the same stable anchor; preserve ratio.
        if self.last is None or not 0<t-self.last<=.45:
            self.xy=(x,y);self.palm=raw['palm']
        else:
            dt=t-self.last; delta=hypot(x-self.xy[0],y-self.xy[1]);speed=delta/max(dt,.008)
            # Small movements: strong damping; fast intentional travel: low lag.
            cutoff=1.7+min(18.,7.5*speed)
            a=1-exp(-2*3.141592653589793*cutoff*dt)
            if delta<.004:a*=.25
            self.xy=(self.xy[0]+a*(x-self.xy[0]),self.xy[1]+a*(y-self.xy[1]))
            self.palm+= (1-exp(-2*3.141592653589793*3*dt))*(raw['palm']-self.palm)
        self.last=t;self.gesture=gesture
        return {**raw,'x':self.xy[0],'y':self.xy[1],'palm':self.palm,'gesture':gesture}

class CameraFeed:
    def __init__(self,model=None,index=0,enabled=None):
        self.model=model;self.index=index;self.enabled=(model is not None) if enabled is None else enabled;self.vision={"camera":"off","hands":"off","plates":"off","backend":None};self.lock=Lock();self.stop=Event();self.thread=None;self.seq=0;self.at=monotonic();self.frame={'present':False,'status':'Câmera desativada. Use mouse ou teclado.','seq':0}
    def publish(self,status,point=None):
        with self.lock:
            self.seq+=1;self.at=monotonic();self.frame={'present':point is not None,'status':status,'seq':self.seq,**(point or {})}
    def snapshot(self):
        with self.lock:
            f={**self.frame,'configured':self.enabled, 'vision':dict(self.vision)}
            if f['present'] and monotonic()-self.at>.5:
                return {'present':False,'status':'Rastreamento interrompido. Abra a mão para retomar.','seq':f['seq'],'configured':self.enabled, 'vision':dict(self.vision)}
            return f
    def start(self):
        if not self.enabled:return
        if self.thread is not None:return
        self.publish('Inicializando câmera…');self.thread=Thread(target=self.run,daemon=True);self.thread.start()
    def run(self):
        cap=None;recognizer=None;smoothed=None
        try:
            import cv2
            from experience.vision.mediapipe_adapter import Recognizer
            recognizer=Recognizer(self.model);cap=cv2.VideoCapture(self.index)
            if not cap.isOpened():raise RuntimeError('Câmera indisponível')
            cap.set(cv2.CAP_PROP_FRAME_WIDTH,640);cap.set(cv2.CAP_PROP_FRAME_HEIGHT,480);cap.set(cv2.CAP_PROP_BUFFERSIZE,1)
            while not self.stop.is_set():
                ok,img=cap.read();t=monotonic()
                if not ok:self.publish('Sem imagem da câmera');self.stop.wait(.15);continue
                points,category,score=recognizer(img,t);h,w=img.shape[:2]
                point=cursor_frame(points,w,h)
                if point is None or category in ('Closed_Fist','Thumb_Down'):
                    smoothed=None;self.publish('Mostre uma única mão dentro da área.');continue
                if smoothed:
                    for k in ('x','y','palm'):point[k]=.65*point[k]+.35*smoothed[k]
                point['gesture']='thumb' if category=='Thumb_Up' and score>=.65 else 'point';smoothed=point;self.publish('Aponte · faça a pinça · solte',point)
        except Exception as e:
            self.publish('Câmera indisponível: '+type(e).__name__+'. Use mouse ou teclado.')
        finally:
            if cap is not None:cap.release()
            if recognizer is not None:recognizer.close()
    def close(self):
        self.stop.set()
        if self.thread:self.thread.join(timeout=2)
