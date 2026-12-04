"""Prepare optional offline voice recordings. No runtime synthesis/dependencies.
Use only recordings/models with appropriate permission and verify pronunciation.
"""
import argparse,json,re,subprocess,tempfile,shutil,sys,hashlib
from pathlib import Path
from build_nexo_envelope import one
ROOT=Path(__file__).resolve().parents[1]
JS=ROOT/'lab/web/nexo-voice.js'
PILOT=['Os dois estão cansados. Será que a causa é a mesma?', 'O sangue guarda pistas. Compare os mecanismos e veja o que os exames mostram.', 'Agora é com você: o que as pistas de cada irmão sustentam?', 'Descobrimos que o cuidado começa pelas pistas de cada pessoa, mesmo quando elas coincidem.']
def catalog():
    phrases=list(json.loads((ROOT/'lab/assets/nexo/manifest.json').read_text()))
    # Capture additional static clinical dialogue; dynamic names/results remain local-voice or captions.
    for f in ['case-dialogue.js','case-expansion.js','case-view.js','clinical-stage.js']:
        s=(ROOT/'lab/web'/f).read_text()
        phrases.extend(re.findall(r"(?:return |intro:|nexo\()'([^'\n]{12,260})'",s))
    family=(ROOT/'lab/web/case-scenes/family-story.js').read_text()
    for block in re.findall(r"say:\[(.*?)\]",family):
        phrases.extend(re.findall(r"'([^'\n]+)'",block))
    return {hashlib.sha256(p.encode()).hexdigest()[:16]:p for p in dict.fromkeys(PILOT+phrases)}
def main():
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('--list',action='store_true');a.add_argument('--model',type=Path);a.add_argument('--recordings',type=Path);a.add_argument('--name');a.add_argument('--credit');a.add_argument('--pilot',action='store_true');o=a.parse_args();cat=catalog()
    if o.pilot:cat={k:v for k,v in cat.items() if v in PILOT}
    if o.list:print(json.dumps(cat,ensure_ascii=False,indent=2));return
    if bool(o.model)==bool(o.recordings) or not o.name or not o.credit:a.error('Informe --model OU --recordings e --name e --credit. Use --list para obter o roteiro.')
    if o.model and not o.model.is_file():a.error('Modelo não encontrado.')
    if o.recordings and not o.recordings.is_dir():a.error('Pasta de gravações não encontrada.')
    dest=ROOT/'lab/assets/nexo-natural'; clips={};envelopes={}
    with tempfile.TemporaryDirectory() as temp:
        temp=Path(temp);out=temp/'pack';out.mkdir()
        for k,phrase in cat.items():
            if o.model:
                inp=temp/'speech.wav';spoken=phrase
                for old,new in [('CYP2C19','C I P dois C dezenove'),('HbSS','hemoglobina S S'),('HbS','hemoglobina S'),('HBB','H B B'),('G6PD','G seis P D'),('P2Y12','P dois ípsilon doze')]:spoken=spoken.replace(old,new)
                spoken=re.sub(r'\b(ABO|DNA|ADP|NADPH)\b',lambda m:' '.join(m[0]),spoken)
                subprocess.run([sys.executable,'-m','piper','-m',str(o.model.resolve()),'-f',str(inp),'--',spoken],check=True,timeout=120)
            else:
                inp=next((o.recordings/(k+ext) for ext in ('.wav','.mp3','.ogg','.m4a') if (o.recordings/(k+ext)).is_file()),None)
                if inp is None:continue
            name=k+'.mp3';p=out/name
            subprocess.run(['ffmpeg','-v','error','-y','-i',str(inp),'-vn','-af','loudnorm=I=-18:TP=-2:LRA=7','-ar','22050','-ac','1','-b:a','48k',str(p)],check=True,timeout=60)
            _,env=one(p)
            if not env or not any(c!='0' for c in env):raise ValueError(f'Áudio vazio: {k}')
            clips[phrase]=name;envelopes[name]=env
        if not clips:raise ValueError('Nenhuma fala preparada; pacote anterior preservado.')
        pack={'name':o.name,'clips':clips,'envelopes':envelopes}
        src=JS.read_text();updated,n=re.subn(r'^ const natural=.*;$',lambda _: ' const natural='+json.dumps(pack,ensure_ascii=False,separators=(',',':'))+';',src,count=1,flags=re.M)
        if n!=1:raise ValueError('Marcador do pacote não encontrado.')
        (out/'CREDITOS.txt').write_text(o.name+'\n'+o.credit+'\n',encoding='utf-8')
        dest.mkdir(exist_ok=True)
        for p in out.iterdir():shutil.copy2(p,dest/p.name)
        JS.write_text(updated)
        for p in dest.glob('*.mp3'):
            if p.name not in envelopes:p.unlink()
    print(f'{len(clips)} gravações disponíveis de {len(cat)} falas selecionadas. Verifique a voz ouvindo as amostras.')
if __name__=='__main__':main()
