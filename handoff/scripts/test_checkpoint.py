"""Offline local Git fixtures: no real remote push."""
import json
import subprocess
import tempfile
import unittest
from pathlib import Path
from checkpoint import POLICY, Refused, inspect, push_command

class CheckpointTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.p = json.loads(POLICY.read_text())
        self.git('init', '-b', self.p['checkpoint_branch'])
        self.git('config', 'user.email', 'test@example.invalid')
        self.git('config', 'user.name', 'Fixture')
        self.git('config', 'commit.gpgsign', 'false')
        (self.root/'fixture.txt').write_text('fixture')
        self.git('add','fixture.txt')
        self.git('commit','-m','fixture')
        self.git('remote','add','origin',self.p['repository'])
    def git(self,*args):
        return subprocess.run(['git','-C',str(self.root),*args],check=True,capture_output=True,text=True).stdout.strip()
    def test_allowed(self):
        snap=inspect(self.root,self.p)
        self.assertEqual(snap['commit'],self.git('rev-parse','HEAD'))
        cmd=push_command(self.root,self.p,snap)
        self.assertEqual(cmd[-1],snap['commit']+':refs/heads/codex/rc8-rebuild')
        self.assertNotIn('--force',cmd)
    def test_wrong_branch(self):
        self.git('switch','-c','main')
        with self.assertRaises(Refused):inspect(self.root,self.p)
    def test_wrong_pushurl(self):
        self.git('remote','set-url','--push','origin','https://github.com/example/other.git')
        with self.assertRaises(Refused):inspect(self.root,self.p)
    def test_multiple_pushurls(self):
        self.git('remote','set-url','--add','--push','origin',self.p['repository'])
        self.git('remote','set-url','--add','--push','origin','https://github.com/example/other.git')
        with self.assertRaises(Refused):inspect(self.root,self.p)
    def test_dirty(self):
        (self.root/'fixture.txt').write_text('uncommitted')
        with self.assertRaises(Refused):inspect(self.root,self.p)
    def test_nested_root(self):
        d=self.root/'nested';d.mkdir()
        with self.assertRaises(Refused):inspect(d,self.p)

if __name__=='__main__':unittest.main(verbosity=2)
