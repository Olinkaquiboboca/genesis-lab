import math, unittest, random, statistics
from lab.ux_camera import StablePointer, cursor_frame

def landmarks(x=.5,y=.5,tip=(.5,.32),thumb=(.42,.46)):
    p=[(x,y,0.) for _ in range(21)]
    p[0]=(x,y+.19,0.);p[5]=(x-.045,y,0.);p[9]=(x+.025,y+.015,0.)
    p[8]=(*tip,0.);p[4]=(*thumb,0.);return p

class StablePointerTests(unittest.TestCase):
    def test_pinch_movement_is_independent_of_pointer(self):
        f=StablePointer(); a=f.feed(landmarks(),640,480,1)
        b=f.feed(landmarks(tip=(.42,.46)),640,480,1.05)
        self.assertAlmostEqual(a['x'],b['x']);self.assertAlmostEqual(a['y'],b['y'])
        self.assertGreater(a['ratio'],.43);self.assertLess(b['ratio'],.27)
    def test_jitter_and_fast_travel(self):
        rng=random.Random(51);f=StablePointer();filtered=[];raw=[]
        for i in range(90):
            x=.5+rng.uniform(-.003,.003);y=.5+rng.uniform(-.003,.003)
            p=landmarks(x,y);raw.append((x,y));z=f.feed(p,640,480,1+i/30);filtered.append((z['x'],z['y']))
        raw_std=statistics.pstdev([x for x,y in raw])/.64;stable_std=statistics.pstdev([x for x,y in filtered][10:]);self.assertLess(stable_std,raw_std*.7)
        before=filtered[-1][0];after=f.feed(landmarks(.34,.5),640,480,4)['x'];self.assertGreater(after-before,.15)
    def test_dropout_resets_and_bounds_saturate(self):
        f=StablePointer();f.feed(landmarks(),640,480,1);self.assertIsNone(f.feed(None,640,480,1.1));self.assertIsNone(f.last)
        p=f.feed(landmarks(.9,.2),640,480,2);self.assertEqual(p['x'],0);self.assertTrue(0<=p['y']<=1)
        p=f.feed(landmarks(.1,.8),640,480,3);self.assertEqual(p['x'],1);self.assertTrue(0<=p['y']<=1)
    def test_thumb_independent(self):
        f=StablePointer();a=f.feed(landmarks(),640,480,1,'point');b=f.feed(landmarks(),640,480,1.05,'thumb');self.assertEqual(b['gesture'],'thumb');self.assertAlmostEqual(a['x'],b['x'])
    def test_invalid_landmarks_and_time(self):
        f=StablePointer();self.assertIsNone(f.feed(landmarks(),640,480,float('nan')));self.assertIsNone(f.feed(landmarks(),0,480,2));p=landmarks();p[5]=(float('nan'),.5,0);self.assertIsNone(f.feed(p,640,480,3))
