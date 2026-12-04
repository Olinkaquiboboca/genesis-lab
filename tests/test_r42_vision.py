import unittest
from unittest.mock import patch, MagicMock
from types import SimpleNamespace
from lab.ux24_camera import SharedCamera
from experience.vision.mediapipe_adapter import thumb_up

class VisionR42(unittest.TestCase):
    def test_default_does_not_require_task(self):
        c=SharedCamera(enabled=True);self.assertTrue(c.snapshot()['configured']);self.assertIsNone(c.model)
    def test_disabled(self):
        c=SharedCamera(enabled=False);c.start();self.assertIsNone(c.thread);self.assertFalse(c.snapshot()['configured'])
    def test_missing_dependencies_is_explicit(self):
        c=SharedCamera(enabled=True)
        with patch('experience.vision.mediapipe_adapter.Recognizer',side_effect=ImportError('mediapipe')):c.run()
        f=c.snapshot();self.assertEqual(f['vision']['hands'],'error');self.assertEqual(f['vision']['camera'],'error');self.assertIn('--setup-vision',f['status'])
    def test_camera_frame_to_snapshot(self):
        import numpy as np
        pts=[(.5,.5,0)]*21;pts[0]=(.5,.8,0);pts[9]=(.5,.55,0);pts[8]=(.5,.45,0);pts[4]=(.5,.3,0)
        c=SharedCamera(enabled=True)
        fake=MagicMock();fake.backend='hands';fake.return_value=(pts,'Thumb_Up',1.)
        cap=MagicMock();cap.isOpened.return_value=True
        def read():c.stop.set();return True,np.zeros((480,640,3),dtype=np.uint8)
        cap.read.side_effect=read
        with patch('experience.vision.mediapipe_adapter.Recognizer',return_value=fake) as factory,patch('cv2.VideoCapture',return_value=cap),patch('lab.camera_device.discover',return_value=[{'path':'/dev/video2','status':'candidate'}]):c.run()
        factory.assert_called_once_with(None);f=c.snapshot();self.assertTrue(f['present']);self.assertEqual(f['gesture'],'thumb');self.assertEqual(f['vision']['hands'],'ready');cap.release.assert_called_once();fake.close.assert_called_once()
    def test_thumb_heuristic(self):
        p=[(.5,.65,0)]*21;p[0]=(.5,.8,0);p[9]=(.5,.55,0);p[2]=(.45,.66,0);p[3]=(.45,.53,0);p[4]=(.45,.40,0)
        for i in (8,12,16,20):p[i-3]=(.5,.55,0);p[i-2]=(.5,.56,0);p[i]=(.5,.63,0)
        self.assertTrue(thumb_up(p,640,480));p[8]=(.5,.25,0);self.assertFalse(thumb_up(p,640,480));self.assertFalse(thumb_up(None,640,480))
