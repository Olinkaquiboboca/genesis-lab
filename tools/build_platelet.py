"""Build separate transparent illustrative platelet sprites; no micrograph or measured morphology."""
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy.ndimage import distance_transform_edt, gaussian_filter
N=440
out=Path(__file__).resolve().parents[1]/'lab/assets/visual';out.mkdir(exist_ok=True)
for activated in (False,True):
    rng=np.random.default_rng(82); y,x=np.mgrid[-1:1:complex(N),-1:1:complex(N)]
    th=np.arctan2(y/.70,x);r=np.hypot(x,y/.70)
    boundary=.62+.027*np.sin(5*th)+.016*np.cos(9*th)
    mask=Image.fromarray(np.uint8((r<boundary)*255),'L')
    if activated:
        d=ImageDraw.Draw(mask)
        for i,angle in enumerate([-.24,.72,1.66,2.63,3.52,4.49,5.45]):
            a=angle;start=np.array([N/2+N*.24*np.cos(a),N/2+N*.17*np.sin(a)])
            end=np.array([N/2+N*(.36+.04*np.sin(i*2))*np.cos(a+.16*np.sin(i)),N/2+N*(.31+.04*np.cos(i))*np.sin(a+.16*np.sin(i))]);mid=(start+end)/2+np.array([-np.sin(a),np.cos(a)])*13*np.cos(i)
            for t in np.linspace(0,1,40):
                q=(1-t)**2*start+2*t*(1-t)*mid+t*t*end;radius=10*(1-t)+2.4
                d.ellipse((q[0]-radius,q[1]-radius,q[0]+radius,q[1]+radius),fill=255)
    mask=mask.filter(ImageFilter.GaussianBlur(.9));inside=np.asarray(mask)>100
    dist=distance_transform_edt(inside);z=gaussian_filter(np.sqrt(dist.clip(0,100))*2.2,3)
    dy,dx=np.gradient(z);normal=np.stack([-dx*2.7,-dy*2.7,np.ones_like(z)],axis=-1);normal/=np.linalg.norm(normal,axis=-1,keepdims=True)
    light=np.clip(normal@np.array([-.42,-.52,.74]),0,1); shade=.48+.52*light
    gran=np.zeros_like(z)
    for _ in range(65):
        gx,gy=rng.uniform(-.5,.5),rng.uniform(-.33,.33);rr=rng.uniform(.013,.035);gran+=rng.uniform(.10,.42)*np.exp(-((x-gx)**2+(y-gy)**2)/(rr*rr))
    spec=np.clip(light,0,1)**10*.16;col=np.array([194,137,177])[None,None,:]*shade[:,:,None]+np.array([220,181,221])[None,None,:]*spec[:,:,None]-gran[:,:,None]*np.array([110,85,105])[None,None,:]
    Image.fromarray(np.uint8(np.dstack([np.clip(col,0,255),np.asarray(mask)])),'RGBA').save(out/('platelet-active.png' if activated else 'platelet-rest.png'),optimize=True)
