import unittest
from pathlib import Path
from lab.ux24_camera import PlateGate, SharedCamera
from lab.server import Handler, ThreadingHTTPServer
from types import SimpleNamespace
from time import monotonic
import threading
from urllib.request import urlopen

class UX24(unittest.TestCase):
    def test_stability(self):
        g=PlateGate();r=SimpleNamespace(profile='P02',reason='valida',quality=.9)
        for t in [0,.2,.4]:self.assertIsNone(g.feed(r,t)['profile'])
        self.assertEqual(g.feed(r,.7)['profile'],'P02')
        self.assertIsNone(g.feed(r,1.5)['profile'])
        self.assertIsNone(g.feed(SimpleNamespace(profile='P02',reason='valida',quality=.1),1.7)['profile'])
        self.assertIsNone(g.feed(r,1.8)['profile'])
        s=SimpleNamespace(profile='P05',reason='valida',quality=.9)
        self.assertIsNone(g.feed(s,2.0)['profile']);self.assertIsNone(g.feed(r,2.2)['profile'])
    def test_reader_all_printed_plates(self):
        try:
            import cv2
            if not hasattr(cv2, 'aruco'): self.skipTest('OpenCV contrib ausente')
        except ImportError: self.skipTest('OpenCV contrib ausente')
        from experience.vision.plates import Reader
        from genesis_r4.engine import Engine
        reader=Reader(Engine().heredity.cards())
        for f in sorted((Path(__file__).resolve().parents[1]/'plates').glob('P*.png')):
            img=cv2.imread(str(f));r=reader.read(img);self.assertEqual(r.profile,f.stem)
            small=cv2.resize(img,(850,629),interpolation=cv2.INTER_AREA);self.assertEqual(reader.read(small).profile,f.stem)
            gate=PlateGate()
            for t in (0,.22,.44,.66):s=gate.feed(r,t)
            self.assertEqual(s['profile'],f.stem)
    def test_stale_plate(self):
        c=SharedCamera(plates=True);c.publish_plate({'profile':'P02','progress':1,'reason':'valida'});self.assertEqual(c.snapshot()['plate']['profile'],'P02');c.plate_at=monotonic()-2;self.assertIsNone(c.snapshot()['plate']['profile'])
    def test_new_routes(self):
        s=ThreadingHTTPServer(('127.0.0.1',0),Handler);t=threading.Thread(target=s.serve_forever,daemon=True);t.start()
        try:
            for path in ('/journey','/','/app.js','/style.css','/illustrations.js'):
                with urlopen(f'http://127.0.0.1:{s.server_port}'+path) as r:self.assertEqual(r.status,200);self.assertGreater(len(r.read()),100)
        finally:s.shutdown();s.server_close();t.join()
