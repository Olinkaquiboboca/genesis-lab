#!/usr/bin/env python3
"""Deterministic synthetic diagnostic, NOT physical webcam test or acceptance suite."""
import json, math, random, statistics, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from lab.ux_camera import StablePointer
from tests.test_r51_pointer import landmarks

def percentile(values,q):
    a=sorted(values);i=(len(a)-1)*q;j=int(i);return a[j]+(a[min(j+1,len(a)-1)]-a[j])*(i-j)

def main():
    rows=[]
    for fps in (8,15,30):
        for noise in (.003,.01,.02):
            rng=random.Random(812);f=StablePointer();pts=[];raw=[]
            for i in range(5*fps):
                x=.5+rng.uniform(-noise,noise);y=.5+rng.uniform(-noise,noise)
                z=f.feed(landmarks(x,y),640,480,1+i/fps)
                if z and i>=fps:pts.append((1280*z['x'],720*z['y']));raw.append((1280*x/.64,720*y/.64))
            def measure(a):
                mx=statistics.median(p[0] for p in a);my=statistics.median(p[1] for p in a)
                return round(percentile([math.hypot(x-mx,y-my) for x,y in a],.95),2)
            rows.append({'fps':fps,'noise_per_axis':noise,'raw_p95_px':measure(raw),'filtered_p95_px':measure(pts),'x_span_px':round(max(x for x,y in pts)-min(x for x,y in pts),2)})
    steps=[]
    for fps in (8,15,30):
        f=StablePointer();a=None
        for i in range(fps):a=f.feed(landmarks(),640,480,1+i/fps)
        target=StablePointer().feed(landmarks(.36,.5),640,480,1)['x'];threshold=a['x']+.9*(target-a['x']);lat=None
        for i in range(fps):
            z=f.feed(landmarks(.36,.5),640,480,2+i/fps)
            if z['x']>=threshold:lat=round(1000*i/fps,1);break
        steps.append({'fps':fps,'sampled_ms_after_first_step_frame_to_90pct':lat,'note':'Excludes capture, recognition, polling and render; 0 means first frame crosses threshold.'})
    print(json.dumps({'mode':'synthetic only','seed':812,'viewport':[1280,720],'static':rows,'step':steps},indent=2))
if __name__=='__main__':main()
