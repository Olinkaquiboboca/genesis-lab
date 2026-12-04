"""R6 print format: 4 unique corner markers + twelve base markers. No OCR.
The board ID and sequence must both match the registry. Codes are identifiers.
"""
from dataclasses import dataclass
from pathlib import Path
import cv2
import numpy as np

W,H=1000,740
CORNERS=np.array([[90,90],[910,90],[910,650],[90,650]],np.float32)
BASES={4:'A',5:'C',6:'G',7:'T'}
CELLS=np.array([(x,y) for y in (230,370,510) for x in (230,410,590,770)],np.float32)
DICT=cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_5X5_100)

def corner_ids(profile):
    n=int(profile.removeprefix('P'))
    if not 1<=n<=12: raise ValueError('Perfil sem placa R6')
    return tuple(range(8+(n-1)*4,12+(n-1)*4))

def registry(cards):
    return {corner_ids(c['profile_id']):(c['profile_id'],c['plate_code']) for c in cards}

def draw_board(profile,code,karyotype):
    if len(code)!=12 or set(code)-set(BASES.values()): raise ValueError('Código inválido')
    board=np.full((H,W),255,np.uint8)
    def marker(i,xy,side):
        x,y=map(int,xy); s=side//2
        board[y-s:y+s,x-s:x+s]=cv2.aruco.generateImageMarker(DICT,i,side)
    for i,xy in zip(corner_ids(profile),CORNERS): marker(i,xy,104)
    for xy,b in zip(CELLS,code):
        marker(next(i for i,k in BASES.items() if k==b),xy,88)
        x,y=map(int,xy); cv2.putText(board,b,(x-11,y+69),cv2.FONT_HERSHEY_SIMPLEX,.8,0,2,cv2.LINE_AA)
    role='PATERNA (XY)' if karyotype=='XY' else 'MATERNA (XX)'
    cv2.putText(board,'GENESIS LAB   |   '+profile+'   |   '+role,(170,85),cv2.FONT_HERSHEY_SIMPLEX,.75,0,2,cv2.LINE_AA)
    cv2.putText(board,'Identificador virtual - nao e uma sequencia clinica',(170,645),cv2.FONT_HERSHEY_SIMPLEX,.66,0,1,cv2.LINE_AA)
    return board

@dataclass(frozen=True)
class Reading:
    code:str|None=None
    profile:str|None=None
    quality:float=0.
    reason:str='sem_placa'

class Reader:
    def __init__(self, cards):
        self.registry=registry(cards)
        params=cv2.aruco.DetectorParameters(); params.cornerRefinementMethod=cv2.aruco.CORNER_REFINE_SUBPIX
        self.detector=cv2.aruco.ArucoDetector(DICT,params)
    def read(self,img):
        gray=cv2.cvtColor(img,cv2.COLOR_BGR2GRAY) if img.ndim==3 else img
        cs,ids,_=self.detector.detectMarkers(gray)
        if ids is None: return Reading()
        markers=[(int(i),c.reshape(4,2)) for i,c in zip(ids.ravel(),cs)]
        corners=[i for i,_ in markers if i>=8]
        matches=[(ids,info) for ids,info in self.registry.items() if set(ids)<=set(corners)]
        if len(matches)!=1 or len(corners)!=4: return Reading(reason='cantos_ausentes_ou_multiplas_placas')
        ids,(profile,expected)=matches[0]
        points=np.array([next(c.mean(0) for i,c in markers if i==k) for k in ids],np.float32)
        if not cv2.isContourConvex(points) or cv2.contourArea(points,oriented=True)<=0: return Reading(reason='orientacao_invalida')
        if min(np.linalg.norm(points-np.roll(points,1,axis=0),axis=1))<110: return Reading(reason='aproxime_a_placa')
        matrix=cv2.getPerspectiveTransform(points,CORNERS)
        if not np.isfinite(matrix).all(): return Reading(reason='geometria_invalida')
        bases=[(i,c) for i,c in markers if i in BASES]
        if len(bases)!=12:return Reading(reason='bases_incompletas')
        projected=cv2.perspectiveTransform(np.array([c.mean(0) for _,c in bases],np.float32)[None],matrix)[0]
        assigned={}; errors=[]
        for (i,_),xy in zip(bases,projected):
            d=np.linalg.norm(CELLS-xy,axis=1); j=int(d.argmin())
            if d[j]>35 or j in assigned:return Reading(reason='posicoes_invalidas')
            assigned[j]=BASES[i]; errors.append(float(d[j]))
        code=''.join(assigned[i] for i in range(12))
        if code!=expected:return Reading(reason='codigo_nao_corresponde_a_placa')
        # Sharpness normalized by rectifying the board. Geometry score is not a probability.
        warped=cv2.warpPerspective(gray,matrix,(W,H)); sharp=float(cv2.Laplacian(warped,cv2.CV_64F).var())
        score=.6*max(0,1-max(errors)/35)+.4*min(1,sharp/1200)
        return Reading(code,profile,float(score),'valida')

def export(cards,directory):
    path=Path(directory);path.mkdir(parents=True,exist_ok=True)
    for c in cards:
        if not cv2.imwrite(str(path/(c['profile_id']+'.png')),draw_board(c['profile_id'],c['plate_code'],c['karyotype'])): raise OSError('Não foi possível exportar placa')

if __name__=='__main__':
    from genesis_r4.engine import Engine
    export(Engine().heredity.cards(),'plates')
