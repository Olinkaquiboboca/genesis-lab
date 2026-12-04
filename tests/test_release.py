import unittest,re,threading,json
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError
from lab.server import Handler,ThreadingHTTPServer, catalog, conceive
ROOT=Path(__file__).resolve().parents[1]
class Release(unittest.TestCase):
 def test_entrypoint(self):
  self.assertEqual([str(p.relative_to(ROOT)) for p in ROOT.rglob('*.sh')],['iniciar.sh'])
  self.assertEqual(len(list((ROOT/'plates').glob('P*.png'))),12)
 def test_route_contract(self):
  s=ThreadingHTTPServer(('127.0.0.1',0),Handler);t=threading.Thread(target=s.serve_forever,daemon=True);t.start()
  try:
   base=f'http://127.0.0.1:{s.server_port}';html=urlopen(base+'/').read().decode()
   for path in re.findall(r'(?:src|href)="(/[^\"]+)"',html):
    with urlopen(base+path) as r:self.assertGreater(len(r.read()),100)
   for path in ('/public-r21','/public-r22','/journey-r23','/ux24.js','/../data/catalog.json','/results/r24/browser.json'):
    with self.assertRaises(HTTPError) as e:urlopen(base+path)
    self.assertEqual(e.exception.code,404)
   with urlopen(base+'/api/catalog') as r:self.assertEqual(len(json.load(r)),12)
  finally:s.shutdown();s.server_close();t.join()
 def test_visual_assets(self):
  s=ThreadingHTTPServer(('127.0.0.1',0),Handler);t=threading.Thread(target=s.serve_forever,daemon=True);t.start()
  try:
   base=f'http://127.0.0.1:{s.server_port}'
   for name in ('parent','intermediate','active','platelet-rest','platelet-active','erythrocyte'):
    with urlopen(base+'/visual/'+name+'.png') as r:
     self.assertEqual(r.status,200);self.assertEqual(r.headers.get_content_type(),'image/png');data=r.read();self.assertTrue(data.startswith(b'\x89PNG\r\n\x1a\n'));self.assertGreater(len(data),1000);self.assertEqual(data,(ROOT/'lab/assets/visual'/f'{name}.png').read_bytes())
   with self.assertRaises(HTTPError) as e:urlopen(base+'/visual/missing.png')
   self.assertEqual(e.exception.code,404)
  finally:s.shutdown();s.server_close();t.join()
 def test_character_dependencies(self):
  s=(ROOT/'lab/web/motion.js').read_text();m=json.JSONDecoder().raw_decode(s[s.index('{'):])[0]
  self.assertEqual(len(m),14);self.assertTrue(all(p['avatar'] in m for p in catalog()))
  for p in [conceive('P02','P05',f'{i:032x}') for i in range(12)]:self.assertIn(p['avatar'],m)
