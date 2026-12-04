#!/usr/bin/env python3
"""Read-only local soak monitor. Never starts a server, requests plate scanning or stores hand coordinates."""
import argparse, json, math, statistics, time
from pathlib import Path
from urllib.request import urlopen

def percentile(xs,q):
    return sorted(xs)[max(0,math.ceil(len(xs)*q)-1)] if xs else None

def collect(port, seconds, interval, expect_camera, out):
    base=f'http://127.0.0.1:{port}'
    started=time.monotonic(); rows=[]; interrupted=False
    def get(path):
        before=time.monotonic()
        with urlopen(base+path,timeout=3) as r: data=json.load(r)
        return data,round((time.monotonic()-before)*1000,2)
    try:
        while True:
            elapsed=round(time.monotonic()-started,2)
            row={'elapsed_s':elapsed}
            try:
                health,ms=get('/api/clinical/v1/health');row['health_ms']=ms;row['clinical_ok']=health.get('status')=='preview'
                f,ms=get('/api/clinical/v1/diagnostics');row.update(hand_ms=ms,camera=f['camera'],hands=f['hands'],plates=f['plates'],seq=f['seq'],hand_present=f['hand_present'],plate_ready=f['plate_ready'])
            except Exception as exc:row['error']=type(exc).__name__
            rows.append(row)
            if time.monotonic()-started>=seconds:break
            time.sleep(min(interval,max(0,seconds-(time.monotonic()-started))))
    except KeyboardInterrupt:interrupted=True
    duration=round(time.monotonic()-started,2);good=[r for r in rows if r.get('clinical_ok') and 'error' not in r];ready=[r for r in good if r['camera']=='ready' and r['hands']=='ready' and r['plate_ready']];seqs=[r['seq'] for r in ready if isinstance(r['seq'],int)]
    # A hand need not be present during every interval; operator verifies live hand and plate actions.
    result={'schema':1,'scope':'HTTP local; no frames or hand coordinates; not physical or visitor approval','requested_seconds':seconds,'elapsed_seconds':duration,'interval_seconds':interval,'interrupted':interrupted,'expected_camera':expect_camera,'samples':len(rows),'healthy_samples':len(good),'camera_ready_samples':len(ready),'distinct_ready_sequences':len(set(seqs)),'health_p90_ms':percentile([r['health_ms'] for r in good],.9),'hand_p90_ms':percentile([r['hand_ms'] for r in good],.9),'full_requested_duration':not interrupted and duration>=seconds,'http_all_ok':len(rows)>0 and len(good)==len(rows),'camera_status_all_ready':bool(rows) and len(ready)==len(rows) if expect_camera else None,'observations':rows}
    result['soak_candidate']=bool(expect_camera and seconds>=3600 and interval<=10 and result['full_requested_duration'] and result['http_all_ok'] and result['camera_status_all_ready'] and len(set(seqs))>1)
    out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(result,indent=2,ensure_ascii=False),encoding='utf-8');return result

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--port',type=int,default=8001);p.add_argument('--seconds',type=float,default=3600);p.add_argument('--interval',type=float,default=5);p.add_argument('--manual',action='store_true',help='Servidor sem câmera; não conta para homologação física');p.add_argument('--out',type=Path,default=Path('ensaio-m7.json'));a=p.parse_args()
    if not 1<=a.port<=65535 or not math.isfinite(a.seconds) or not math.isfinite(a.interval) or a.seconds<1 or not .2<=a.interval<=60:p.error('Parâmetros inválidos')
    if a.out.exists():p.error('O relatório já existe; escolha outro nome para não sobrescrever o ensaio.')
    r=collect(a.port,a.seconds,a.interval,not a.manual,a.out);print(json.dumps({k:v for k,v in r.items() if k!='observations'},ensure_ascii=False,indent=2));return 0 if r['full_requested_duration'] and r['http_all_ok'] and (a.manual or r['camera_status_all_ready']) else 1
if __name__=='__main__':raise SystemExit(main())
