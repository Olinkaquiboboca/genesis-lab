import unittest, json, threading
from urllib.request import urlopen
from lab.server import Handler, ThreadingHTTPServer
from lab.ux_camera import cursor_frame, CameraFeed

class UX23(unittest.TestCase):
    def test_cursor(self):
        points=[(.5,.5,0.) for _ in range(21)]
        points[0]=(.5,.7,0);points[9]=(.5,.5,0);points[8]=(.3,.4,0);points[4]=(.32,.4,0)
        frame=cursor_frame(points,640,480)
        self.assertAlmostEqual(frame['x'],(.7-.14)/.72)
        self.assertAlmostEqual(frame['ratio'],12.8/96)
        self.assertIsNone(cursor_frame(points,1,1));self.assertIsNone(cursor_frame(None,640,480))
        points[8]=(.99,.99,0);self.assertIsNone(cursor_frame(points,640,480))
    def test_routes(self):
        s=ThreadingHTTPServer(('127.0.0.1',0),Handler);t=threading.Thread(target=s.serve_forever,daemon=True);t.start()
        try:
            root=f'http://127.0.0.1:{s.server_port}'
            for path in ['/journey','/style.css','/app.js','/illustrations.js','/ux23-model.js','/molecules.js','/credits','/']:
                with urlopen(root+path) as r:self.assertEqual(r.status,200);self.assertGreater(len(r.read()),100)
            with urlopen(root+'/api/ux-hand') as r:self.assertFalse(json.load(r)['present'])
        finally:s.shutdown();s.server_close();t.join()
    def test_stale(self):
        f=CameraFeed();f.publish('test',{'x':.5,'y':.5,'ratio':.1});self.assertTrue(f.snapshot()['present']);f.at-=1;self.assertFalse(f.snapshot()['present'])
