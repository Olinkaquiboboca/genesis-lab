"""Exercise the shell's control flow with a fake Python, no network/camera."""
import os, shutil, subprocess, sys, tempfile, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
FAKE='''import os,sys, pathlib, shutil
p=pathlib.Path.cwd(); a=sys.argv[1:]; log=p/'trace'; ready=p/'ready'
with log.open('a') as f:f.write(('probe' if a[:1]==['-c'] and 'import cv2' in a[1] else ' '.join(a[:3]))+'\\n')
if a[:1]==['-c'] and 'import cv2' in a[1]:sys.exit(0 if ready.exists() else 1)
if a[:2]==['-m','venv']:
 t=p/'.venv/bin/python';t.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(sys.argv[0],t)
elif a[:3]==['-m','pip','install']:
 if os.environ.get('FAKE_FAIL'):sys.exit(9)
 ready.touch()
sys.exit(0)
'''
class Launcher(unittest.TestCase):
 def run_case(self,args,existing=False,ready=False,fail=False):
  with tempfile.TemporaryDirectory() as tmp:
   p=Path(tmp);shutil.copy2(ROOT/'iniciar.sh',p/'iniciar.sh');fake=p/'fake-python';fake.write_text('#!'+sys.executable+'\n'+FAKE);fake.chmod(0o755)
   if existing:
    t=p/'.venv/bin/python';t.parent.mkdir(parents=True);shutil.copy2(fake,t)
   if ready:(p/'ready').touch()
   env=dict(os.environ,GENESIS_PYTHON=str(fake));env.pop('FAKE_FAIL',None)
   if fail:env['FAKE_FAIL']='1'
   proc=subprocess.run(['bash',str(p/'iniciar.sh'),*args],cwd='/',env=env,capture_output=True,text=True,timeout=10)
   return proc,(p/'trace').read_text().splitlines() if (p/'trace').exists() else []
 def test_fresh_install_precedes_server(self):
  r,t=self.run_case([]);self.assertEqual(r.returncode,0,r.stderr);self.assertEqual(t[-4:],['-m venv .venv','-m pip install','probe','-m lab.server']);self.assertIn('antes de abrir',r.stdout)
 def test_ready_no_download(self):
  r,t=self.run_case([],True,True);self.assertEqual(r.returncode,0);self.assertEqual(t,['probe','-m lab.server'])
 def test_incomplete_install_repairs(self):
  r,t=self.run_case([],True);self.assertEqual(r.returncode,0);self.assertIn('-m pip install',t);self.assertNotIn('-m venv .venv',t);self.assertEqual(t[-2:],['probe','-m lab.server'])
 def test_install_failure_blocks_server(self):
  r,t=self.run_case([],fail=True);self.assertNotEqual(r.returncode,0);self.assertFalse(any('lab.server' in a for a in t));self.assertIn('--no-camera',r.stderr)
 def test_explicit_setup_does_not_start_server(self):
  r,t=self.run_case(['--setup-vision']);self.assertEqual(r.returncode,0);self.assertEqual(t[-1],'probe');self.assertFalse(any('lab.server' in a for a in t))
 def test_manual_and_test_skip_setup(self):
  for args,expected in [(['--no-camera'],'-m lab.server --no-camera'),(['--help'],'-m lab.server --help'),(['--test'],'-m unittest discover')]:
   with self.subTest(args=args):
    r,t=self.run_case(args);self.assertEqual(r.returncode,0);self.assertEqual(t,[expected])
 def test_camera_check_prepares_first(self):
  r,t=self.run_case(['--camera-check'],True,True);self.assertEqual(r.returncode,0);self.assertEqual(t,['probe','-m lab.server --camera-check'])
