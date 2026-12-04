"""R88: original procedural Foley-like sounds (not field recordings), CC0.
No runtime dependency. Python standard library only. Mono PCM 22.05 kHz.
"""
import math, random, wave, struct
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]/'lab/assets/sfx'; ROOT.mkdir(exist_ok=True)
SR=22050
spec={
 'pick':(.14,[(0,950,0.024,.32),(.027,1820,.018,.12)],.15),
 'drop':(.32,[(0,640,.036,.48),(.025,360,.055,.23),(.065,980,.045,.12)],.08),
 'scan':(.38,[(0,1280,.055,.17),(.095,1670,.085,.22)],.035),
 'dose':(.55,[(0,270,.075,.33),(.05,580,.12,.15),(.16,760,.095,.14)],.13),
 'read':(.46,[(0,940,.038,.12),(.07,1250,.06,.15),(.14,1570,.09,.18)],.055),
 'discover':(.60,[(0,660,.12,.17),(.10,880,.17,.17),(.20,1100,.19,.16)],.015),
 'reply':(.18,[(0,840,.035,.13),(.04,1100,.04,.12)],.025),
}
for name,(length,tones,noise) in spec.items():
 rng=random.Random(88); data=[]; smooth=0
 for i in range(round(SR*length)):
  t=i/SR; smooth=.66*smooth+.34*rng.uniform(-1,1)
  value=noise*smooth*math.exp(-t/.035)*min(1,t/.003)
  for start,f,decay,amp in tones:
   u=t-start
   if u>=0:value+=amp*min(1,u/.005)*math.exp(-u/decay)*(math.sin(2*math.pi*(f*u-0.15*f*u*u))+.16*math.sin(2*math.pi*2.31*f*u))
  value*=min(1,max(0,(length-t)/.025));data.append(int(max(-1,min(1,value))*32767))
 with wave.open(str(ROOT/(name+'.wav')),'wb') as w:w.setparams((1,2,SR,0,'NONE','not compressed'));w.writeframes(struct.pack('<'+'h'*len(data),*data))

# R89: short, damped material resonances, rather than warning beeps.
# clump = a drop followed by a soft glass/water resonance; retry = gentle tap.
# These are original synthesized effects, not recordings of agglutination.
for name,length,modes in [('clump',.47,[(.0,470,.04,.26),(.013,800,.032,.14),(.083,1350,.085,.13),(.09,1990,.047,.07),(.12,360,.07,.09)]),('retry',.25,[(0,510,.035,.19),(.008,1130,.027,.09),(.10,405,.05,.10)])]:
 rng=random.Random(890 if name=='clump' else 891);data=[];smooth=0
 for i in range(round(SR*length)):
  t=i/SR;smooth=.72*smooth+.28*rng.uniform(-1,1)
  value=.12*smooth*math.exp(-t/.027)*min(1,t/.002)
  for start,f,decay,amp in modes:
   u=t-start
   if u>=0:value+=amp*min(1,u/.003)*math.exp(-u/decay)*math.sin(2*math.pi*(f*u-0.10*f*u*u))
  data.append(int(max(-1,min(1,value*min(1,(length-t)/.025)))*32767))
 with wave.open(str(ROOT/(name+'.wav')),'wb') as w:w.setparams((1,2,SR,0,'NONE','not compressed'));w.writeframes(struct.pack('<'+'h'*len(data),*data))
