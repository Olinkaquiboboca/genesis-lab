"""Illustrative transmitted-light sprite, not a micrograph or quantitative model.
Shape follows a smooth symmetric biconcave thickness profile; color is stylized.
Requires NumPy and Pillow only at development time. Runtime uses the PNG.
"""
from pathlib import Path
import numpy as np
from PIL import Image
N=720
Y,X=np.mgrid[:N,:N]
x=(X-(N-1)/2)/(N*.45); y=(Y-(N-1)/2)/(N*.45)
r=np.sqrt(x*x+y*y); z=np.minimum(r,1)**2
# Evans-Fung-like radial profile; relative thickness only, no measured optical data.
t=np.sqrt(np.maximum(1-z,0))*(.81+7.83*z-4.39*z*z)
t=t/np.max(t)
# Optical attenuation evokes central pallor, not surface illumination.
light=np.array([249,188,168.]); dark=np.array([152,40,51.]); tone=np.clip(t**.85,0,1)
color=light+(dark-light)*tone[...,None]
# Soft asymmetric light and rim shading to distinguish the disc from a flat ring.
shade=(.055*(-x-y)-.15*np.exp(-((r-.96)/.047)**2))[...,None]
color=np.clip(color*(1+shade),0,255)
a=np.clip((1-r)*N*.45,0,1)*255
rgba=np.dstack((color,a)).astype(np.uint8)
img=Image.fromarray(rgba,'RGBA').resize((360,360),Image.Resampling.LANCZOS)
img.save(Path(__file__).resolve().parents[1]/'lab/assets/visual/erythrocyte.png',optimize=True)
