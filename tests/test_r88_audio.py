import json,re,threading,unittest,wave,io
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError
from lab.server import Handler,ThreadingHTTPServer
ROOT=Path(__file__).resolve().parents[1]
class R88Audio(unittest.TestCase):
    def test_audio_served_and_decodable(self):
        s=ThreadingHTTPServer(('127.0.0.1',0),Handler); t=threading.Thread(target=s.serve_forever,daemon=True);t.start();base=f'http://127.0.0.1:{s.server_port}'
        try:
            for name in ('pick','drop','scan','dose','read','discover','reply','clump','retry'):
                with self.subTest(name=name),urlopen(base+'/sfx/'+name+'.wav') as response:
                    self.assertEqual(response.headers.get_content_type(),'audio/wav')
                    with wave.open(io.BytesIO(response.read())) as audio:
                        self.assertEqual((audio.getnchannels(),audio.getsampwidth(),audio.getframerate()),(1,2,22050));self.assertGreater(audio.getnframes(),1000);self.assertLess(audio.getnframes(),22050);self.assertGreater(len(set(audio.readframes(audio.getnframes()))),20)
            for file in ('mission-audio.js','mission-dialogue.js'):
                with urlopen(base+'/'+file) as r:self.assertEqual(r.status,200)
            with self.assertRaises(HTTPError) as e:urlopen(base+'/sfx/unlisted.wav')
            self.assertEqual(e.exception.code,404)
        finally:s.shutdown();s.server_close();t.join()
    def test_conversation_voice_inventory(self):
        manifest=json.loads((ROOT/'lab/assets/nexo/manifest.json').read_text());js=(ROOT/'lab/web/mission-dialogue.js').read_text();lines=re.findall(r"\['[^']+','([^']+)'\]",js)+['Ótimo! Agora é com você.'];self.assertEqual(len(lines),9)
        for line in lines:self.assertIn(line,manifest)
