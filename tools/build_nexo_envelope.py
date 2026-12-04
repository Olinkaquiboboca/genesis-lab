"""Generate a 25 Hz mouth-opening envelope from the packaged MP3 audio.
Development only: requires ffmpeg; runtime uses the embedded table offline.
Not phoneme or viseme recognition. Quantization: 0..15.
"""
from pathlib import Path
import subprocess, math, array, json, concurrent.futures, re
ROOT=Path(__file__).resolve().parents[1]

def one(path):
    b=subprocess.check_output(['ffmpeg','-v','error','-i',str(path),'-f','s16le','-ac','1','-ar','8000','-'],timeout=15)
    samples=array.array('h',b)
    rms=[math.sqrt(sum(v*v for v in samples[i:i+320])/max(1,len(samples[i:i+320]))) for i in range(0,len(samples),320)]
    peak=max(rms,default=0) or 1
    return path.name,''.join(format(max(0,min(15,round(15*(max(0,v/peak-.045)/.955)**.65))),'x') for v in rms)
if __name__=='__main__':
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        envelopes=dict(pool.map(one,sorted((ROOT/'lab/assets/nexo').glob('*.mp3'))))
    p=ROOT/'lab/web/nexo-voice.js';s=p.read_text();line=' const envelopes='+json.dumps(envelopes,separators=(',',':'))+'; // 25 Hz RMS envelope\n'
    if ' const envelopes=' in s:s=re.sub(r'^ const envelopes=.*\n',line,s,count=1,flags=re.M)
    else:s=s.replace(' function create(audio,report=()=>{}){',line+' function create(audio,report=()=>{}){')
    p.write_text(s);print('Envelopes:',len(envelopes))
