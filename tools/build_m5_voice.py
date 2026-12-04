"""Generate only M5's new local speech assets; existing recordings stay intact."""
import json,re,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; web=ROOT/'lab/web';folder=ROOT/'lab/assets/nexo'
manifest=json.loads((folder/'manifest.json').read_text())
phrases=re.findall(r"return '([^']+)'",(web/'case-dialogue.js').read_text())
phrases+=re.findall(r"intro:'([^']+)'",(web/'case-expansion.js').read_text())
phrases+=['Vamos além do tipo sanguíneo. O que existe dentro das hemácias e por que isso importa?','Envie o mesmo sinal de insulina aos dois modelos. O que muda na entrada de glicose?','Observe por que essa pista importa.','Consulte os perfis já registrados nesses casos fictícios. Não estamos solicitando exames sem indicação.','Agora consulte os registros de exames: ausência de resultado não é um resultado normal.','Agora investigue a segunda pista de cada pessoa.','Associe a decisão às duas evidências da pessoa certa.','Você relacionou evidências ao cuidado, sem confundir previsão com diagnóstico.']
phrases+=re.findall(r"\['[^']+','([^']+)'\]", (web/'clinical-stage.js').read_text().split('const hints=',1)[1].split('return {mount',1)[0])
added=0
for phrase in dict.fromkeys(phrases):
 if phrase in manifest:continue
 name=f'{max(int(x.split(".")[0]) for x in manifest.values())+1:03}.mp3';manifest[phrase]=name
 spoken=phrase.replace('HbS','hemoglobina S').replace('HBB','H B B').replace('G6PD','G seis P D').replace('DNA','D N A').replace('AA','A A').replace('CYP2C19','C I P dois C dezenove').replace('ABO','A B O')
 wav=subprocess.check_output(['espeak','-v','pt-br+f3','-s','153','-p','48','--stdout',spoken])
 subprocess.run(['ffmpeg','-v','error','-y','-i','pipe:0','-ar','22050','-ac','1','-b:a','32k',str(folder/name)],input=wav,check=True);added+=1
(folder/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
p=web/'nexo-voice.js';s=p.read_text();s=re.sub(r'^ const clips=.*$',lambda _: ' const clips='+json.dumps(manifest,ensure_ascii=False)+';',s,count=1,flags=re.M);p.write_text(s);print('New clips:',added)
