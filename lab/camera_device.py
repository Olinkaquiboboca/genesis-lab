"""Local Linux camera discovery, capability inspection and frame-verified opening."""
import errno
import glob
import os
import re
import struct
from pathlib import Path


def camera_spec(value):
    value=str(value)
    if value=='auto': return value
    if re.fullmatch(r'\d+',value): return '/dev/video'+str(int(value))
    if re.fullmatch(r'/dev/video\d+',value) or (value.startswith(('/dev/v4l/by-id/','/dev/v4l/by-path/')) and '..' not in Path(value).parts): return value
    raise ValueError('Use auto, um índice (ex.: 2), /dev/videoN ou /dev/v4l/by-id/...')


def inspect_device(path):
    result={'path':path,'name':path,'status':'candidate'}
    try:
        import fcntl
        fd=os.open(path,os.O_RDWR|os.O_NONBLOCK)
        try:
            # struct v4l2_capability, Linux x86_64/aarch64 ioctl encoding.
            buf=bytearray(104)
            fcntl.ioctl(fd,0x80685600,buf,True)
            _,name,_,_,caps,device_caps,*_=struct.unpack('=16s32s32s6I',buf)
            result['name']=name.split(b'\0')[0].decode(errors='replace') or path
            effective=device_caps if caps&0x80000000 else caps
            if not effective&0x1001:result['status']='not_capture'
        finally:os.close(fd)
    except OSError as e:
        result['status']={errno.EACCES:'permission',errno.EPERM:'permission',errno.EBUSY:'busy',errno.ENOENT:'missing',errno.ENODEV:'missing'}.get(e.errno,'inspect_failed')
        result['detail']=str(e)[:160]
    return result


def discover(spec='auto'):
    spec=camera_spec(spec)
    if spec!='auto':return [inspect_device(spec)]
    nodes=sorted((p for p in glob.glob('/dev/video*') if re.fullmatch(r'/dev/video\d+',p)),key=lambda p:int(p[10:]))
    return [inspect_device(p) for p in nodes]


def valid_frame(frame):
    return frame is not None and getattr(frame,'ndim',0)==3 and frame.shape[2]==3 and frame.shape[0]>0 and frame.shape[1]>0


def open_capture(cv2,spec,stop,report=lambda rows:None):
    rows=discover(spec);report(rows)
    for row in rows:
        if stop.is_set():break
        if row['status'] not in ('candidate','inspect_failed'):continue
        cap=None; success=False
        try:
            # Explicit V4L2 avoids unrelated backends (e.g. OBSENSOR).
            cap=cv2.VideoCapture(row['path'],cv2.CAP_V4L2)
            if not cap.isOpened():row['status']='open_failed';continue
            cap.set(cv2.CAP_PROP_FRAME_WIDTH,640);cap.set(cv2.CAP_PROP_FRAME_HEIGHT,480);cap.set(cv2.CAP_PROP_BUFFERSIZE,1)
            for _ in range(3):
                if stop.is_set():break
                ok,img=cap.read()
                if ok and valid_frame(img):
                    row['status']='streaming';row['resolution']=[int(img.shape[1]),int(img.shape[0])];success=True
                    return cap,img,row,rows
                stop.wait(.08)
            row['status']='no_frame'
        except Exception as e:
            row['status']='open_failed';row['detail']=str(e)[:160]
        finally:
            if cap is not None and not success:cap.release()
            report(rows)
    return None,None,None,rows


def failure_message(rows):
    if not rows:return 'Nenhum /dev/videoN encontrado. Confira a tampa/tecla de privacidade, conexão USB e reconhecimento pelo Ubuntu.'
    states={r['status'] for r in rows}
    if 'permission' in states:return 'Acesso negado a dispositivo de vídeo. Confira permissões da sessão e grupos do usuário.'
    if 'busy' in states:return 'Dispositivo ocupado. Feche outras aplicações que usam a webcam.'
    if states=={'not_capture'}:return 'Os dispositivos encontrados não fornecem quadros de imagem.'
    if states=={'missing'}:return 'O dispositivo solicitado não existe. Execute --camera-check sem indicar um índice.'
    return 'Nenhuma câmera selecionada forneceu imagens. Confira dispositivo, permissões, aplicações concorrentes e driver.'
