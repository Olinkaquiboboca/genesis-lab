"""Structural runner tests only; no Codex invocation or state changes."""
import tempfile, unittest
from pathlib import Path
from cycle import ROOT, H, evaluate
class CycleTests(unittest.TestCase):
 def test_gates(self):
  with tempfile.TemporaryDirectory(dir=H/'evidence') as tmp:
   d=Path(tmp); review=d/'review.md';review.write_text('test fixture only'); ev=d/'test.log';ev.write_text('fixture only')
   report={'gate':'G1','decision':'PASS_GATE','summary':'fixture','next_task':'none','reviewer':'gpt-6.2-sol','review_path':str(review.relative_to(ROOT)),'evidence_paths':[str(ev.relative_to(ROOT))],'open_blockers':[]}
   gate={'id':'G1','human_required':True}
   self.assertEqual(evaluate(report,gate,d,False)[0],'WAIT_HUMAN')
   self.assertEqual(evaluate(report,gate,d,True)[0],'PASS_GATE') # structural, not real human validation
   self.assertEqual(evaluate(dict(report,open_blockers=['bug']),gate,d,True)[0],'REWORK')
   self.assertEqual(evaluate(dict(report,reviewer='gpt-6-sol'),gate,d,True)[0],'BLOCKED')
   self.assertEqual(evaluate(dict(report,evidence_paths=['README.md']),gate,d,True)[0],'BLOCKED')
   self.assertEqual(evaluate(dict(report,gate='G2'),gate,d,True)[0],'BLOCKED')
   self.assertEqual(evaluate(dict(report,decision='REWORK'),gate,d,False)[0],'REWORK')
if __name__=='__main__':unittest.main(verbosity=2)
