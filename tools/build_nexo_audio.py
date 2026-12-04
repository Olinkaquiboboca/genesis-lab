"""Optional reproducible generation of the R52 local narration; not needed at runtime.
Requires espeak and ffmpeg. The manifest is the finite exact-text inventory.
"""
import json, subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
folder=ROOT/'lab/assets/nexo'
manifest=json.loads((folder/'manifest.json').read_text())
for phrase,name in manifest.items():
    spoken=phrase.replace('CYP2C19','C I P dois C dezenove').replace('P2Y12','P dois ípsilon doze').replace('ADP','A D P').replace('ABO','A B O').replace('DNA','D N A').replace('AB;','A B;').replace('deram AB','deram A B').replace('deu AB','deu A B').replace('outro AB','outro A B')
    wav=subprocess.check_output(['espeak','-v','pt-br+f3','-s','153','-p','48','--stdout',spoken])
    subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-i','pipe:0','-ar','22050','-ac','1','-b:a','32k',str(folder/name)],input=wav,check=True)
(ROOT/'lab/web/nexo-voice.js').write_text((ROOT/'lab/web/nexo-voice.js').read_text().replace((ROOT/'lab/web/nexo-voice.js').read_text().split(' const clips=',1)[1].split(';\n function create',1)[0],json.dumps(manifest,ensure_ascii=False),1))
