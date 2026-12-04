import json, math, struct, tempfile, unittest, wave
from pathlib import Path
from tools.import_lab_sound import replace, convert, RATE

class ImportSound(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.base = Path(self.tmp.name); self.root = self.base/'sfx'; self.root.mkdir()
        self.dest = self.root/'drop.wav'; self.dest.write_bytes(b'original')
    def wav(self, duration=.2, rate=44100, channels=2, silent=False):
        path=self.base/'recording.wav'; n=round(rate*duration)
        data=[0 if silent else round(6500*math.sin(i*2*math.pi*600/rate)) for i in range(n) for _ in range(channels)]
        with wave.open(str(path),'wb') as w:
            w.setparams((channels,2,rate,0,'NONE','')); w.writeframes(struct.pack('<'+'h'*len(data),*data))
        return path
    def test_stereo_resampling_and_backup(self):
        path=self.wav(); replace('drop',path,'Teste sintético, sem licença externa',self.root)
        with wave.open(str(self.dest),'rb') as w:
            self.assertEqual((w.getnchannels(),w.getsampwidth(),w.getframerate(),w.getnframes()),(1,2,RATE,4410))
            data=struct.unpack('<'+'h'*4410,w.readframes(4410)); self.assertEqual(data[0],0); self.assertEqual(data[-1],0); self.assertGreater(max(data),1000)
        self.assertEqual((self.base/'sfx-original/drop.wav').read_bytes(),b'original')
        replace('drop',self.wav(rate=16000,channels=1),'Outra origem',self.root)
        self.assertEqual((self.base/'sfx-original/drop.wav').read_bytes(),b'original')
        self.assertEqual(json.loads((self.root/'recordings.json').read_text())['drop']['credit_and_license'],'Outra origem')
    def test_bad_duration_and_silence_do_not_replace(self):
        for options in [{'duration':1.2},{'duration':.01},{'silent':True}]:
            with self.assertRaises(ValueError):replace('drop',self.wav(**options),'teste',self.root)
            self.assertEqual(self.dest.read_bytes(),b'original')
    def test_unknown_effect_and_missing_credit(self):
        for name,credit in [('../drop','test'),('drop','  ')]:
            with self.assertRaises(ValueError):replace(name,self.wav(),credit,self.root)
        self.assertEqual(self.dest.read_bytes(),b'original')
