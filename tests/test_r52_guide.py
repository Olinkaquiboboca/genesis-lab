import json, threading, unittest, re
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError
from lab.server import Handler, ThreadingHTTPServer
from lab.ux_camera import StablePointer
from tests.test_r51_pointer import landmarks
ROOT=Path(__file__).resolve().parents[1]
class R52(unittest.TestCase):
    def test_flickering_classification_does_not_reset_position(self):
        a,b=StablePointer(),StablePointer()
        for i in range(80):
            x=.5+(-1)**i*.0025
            p=landmarks(x,.5)
            f=a.feed(p,640,480,1+i*.04,'point')
            g=b.feed(p,640,480,1+i*.04,'thumb' if i%2 else 'point')
            self.assertEqual((f['x'],f['y'],f['palm']),(g['x'],g['y'],g['palm']))
    def test_voice_manifest_and_http(self):
        folder=ROOT/'lab/assets/nexo';manifest=json.loads((folder/'manifest.json').read_text())
        self.assertEqual(len(manifest),139)  # catálogo RC1
        self.assertEqual(set(manifest.values()),{p.name for p in folder.glob('*.mp3')})
        js=(ROOT/'lab/web/nexo-voice.js').read_text();embedded=json.JSONDecoder().raw_decode(js[js.index('const clips=')+12:])[0]
        self.assertEqual(manifest,embedded)
        s=ThreadingHTTPServer(('127.0.0.1',0),Handler);t=threading.Thread(target=s.serve_forever,daemon=True);t.start()
        try:
            base=f'http://127.0.0.1:{s.server_port}'
            for name in manifest.values():
                self.assertRegex(name,r'^\d{3}\.mp3$')
                with urlopen(base+'/nexo/'+name) as r:
                    self.assertEqual(r.headers.get_content_type(),'audio/mpeg');self.assertEqual(r.read(),(folder/name).read_bytes())
            for path in ('/nexo/999.mp3','/nexo/manifest.json','/nexo/../data/catalog.json'):
                with self.assertRaises(HTTPError) as ctx:urlopen(base+path)
                self.assertEqual(ctx.exception.code,404)
        finally:s.shutdown();s.server_close();t.join()
