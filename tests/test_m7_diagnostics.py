import json, threading, unittest
from urllib.request import urlopen
from lab.server import Handler,ThreadingHTTPServer
class Diagnostics(unittest.TestCase):
    def test_read_only_no_coordinates_or_scan_change(self):
        class Feed:
            def snapshot(self):return {'configured':True,'present':True,'seq':7,'x':.7,'y':.5,'plate':{'profile':'P01'},'plates_enabled':True,'vision':{'camera':'ready','hands':'ready','plates':'ready','device':'/dev/video0'}}
            def request_scan(self,enabled):raise AssertionError('Monitor must not change scanner state')
        srv=ThreadingHTTPServer(('127.0.0.1',0),Handler);srv.camera_feed=Feed();threading.Thread(target=srv.serve_forever,daemon=True).start()
        try:
            with urlopen(f'http://127.0.0.1:{srv.server_port}/api/clinical/v1/diagnostics',timeout=3) as f:d=json.load(f)
            self.assertEqual(d,{'configured':True,'camera':'ready','hands':'ready','plates':'ready','seq':7,'hand_present':True,'plate_ready':True})
            del srv.camera_feed
            with urlopen(f'http://127.0.0.1:{srv.server_port}/api/clinical/v1/diagnostics',timeout=3) as f:d=json.load(f)
            self.assertEqual(d['camera'],'disabled');self.assertFalse(d['configured']);self.assertFalse(d['plate_ready'])
        finally:srv.shutdown();srv.server_close()
