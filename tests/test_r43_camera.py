import unittest, errno, struct
from threading import Event
from unittest.mock import MagicMock, patch
from types import SimpleNamespace
from lab.camera_device import camera_spec, inspect_device, discover, open_capture, failure_message
from lab.ux24_camera import SharedCamera

class CameraR43(unittest.TestCase):
    def test_specs(self):
        for a,b in [('auto','auto'),(2,'/dev/video2'),('/dev/video7','/dev/video7'),('/dev/v4l/by-id/cam-video-index0','/dev/v4l/by-id/cam-video-index0')]:self.assertEqual(camera_spec(a),b)
        for bad in ['-1','http://example.org','/tmp/file','/dev/v4l/by-id/../../zero']:
            with self.assertRaises(ValueError):camera_spec(bad)
    def test_numeric_discovery(self):
        with patch('lab.camera_device.glob.glob',return_value=['/dev/video10','/dev/video2','/dev/videoX']),patch('lab.camera_device.inspect_device',side_effect=lambda p:{'path':p}):
            self.assertEqual([d['path'] for d in discover()],['/dev/video2','/dev/video10']);self.assertEqual(discover('7'),[{'path':'/dev/video7'}])
    def test_per_node_capabilities(self):
        def ioctl(fd,request,buf,mutate):buf[:]=struct.pack('=16s32s32s6I',b'uvc',b'Webcam',b'usb',1,0x80000001,0x00800000,0,0,0)
        with patch('os.open',return_value=10),patch('os.close') as close,patch('fcntl.ioctl',side_effect=ioctl):
            r=inspect_device('/dev/video1');self.assertEqual(r['status'],'not_capture');self.assertEqual(r['name'],'Webcam');close.assert_called_once_with(10)
    def test_permissions_busy_missing(self):
        for e,status in [(errno.EACCES,'permission'),(errno.EBUSY,'busy'),(errno.ENOENT,'missing')]:
            with patch('os.open',side_effect=OSError(e,'test')):self.assertEqual(inspect_device('/dev/video0')['status'],status)
    def test_fallback_and_first_frame(self):
        frame=SimpleNamespace(ndim=3,shape=(480,640,3));bad=MagicMock();bad.isOpened.return_value=False;empty=MagicMock();empty.isOpened.return_value=True;empty.read.return_value=(False,None);good=MagicMock();good.isOpened.return_value=True;good.read.return_value=(True,frame)
        cv=MagicMock();cv.VideoCapture.side_effect=[bad,empty,good];stop=MagicMock();stop.is_set.return_value=False
        rows=[{'path':f'/dev/video{i}','status':s} for i,s in enumerate(['not_capture','candidate','candidate','candidate'])]
        with patch('lab.camera_device.discover',return_value=rows):
            cap,img,device,report=open_capture(cv,'auto',stop)
        self.assertIs(cap,good);self.assertIs(img,frame);self.assertEqual(device['path'],'/dev/video3');self.assertEqual(device['resolution'],[640,480]);self.assertEqual([r['status'] for r in report],['not_capture','open_failed','no_frame','streaming']);bad.release.assert_called_once();empty.release.assert_called_once();good.release.assert_not_called();self.assertEqual(cv.VideoCapture.call_count,3)
    def test_no_device(self):
        cv=MagicMock()
        with patch('lab.camera_device.discover',return_value=[]):self.assertEqual(open_capture(cv,'auto',Event()),(None,None,None,[]))
        cv.VideoCapture.assert_not_called();self.assertIn('Nenhum /dev/videoN',failure_message([]))
    def test_reconnect_and_stale_state(self):
        import numpy as np
        frame=np.zeros((480,640,3),dtype=np.uint8);first=MagicMock();first.read.return_value=(False,None);second=MagicMock();c=SharedCamera(enabled=True);c.stop=MagicMock();c.stop.is_set.side_effect=[False,False,False,False,False,True]
        recognizer=MagicMock();recognizer.backend='hands';recognizer.return_value=(None,'',0.)
        attempts=[(first,frame,{'path':'/dev/video2','resolution':[640,480]},[]),(second,frame,{'path':'/dev/video4','resolution':[640,480]},[])]
        with patch('lab.ux24_camera.open_capture',side_effect=attempts) as op,patch('experience.vision.mediapipe_adapter.Recognizer',return_value=recognizer):c.run()
        self.assertEqual(op.call_count,2);first.release.assert_called_once();second.release.assert_called_once();self.assertEqual(c.snapshot()['vision']['device'],'/dev/video4');self.assertFalse(c.snapshot()['vision']['tracking'])
    def test_scan_lease(self):
        c=SharedCamera(enabled=True,plates=True);self.assertFalse(c.scanning());c.request_scan(True);self.assertTrue(c.scanning());c.request_scan(False);self.assertFalse(c.scanning());c.request_scan(True);c.scan_until=0;self.assertFalse(c.scanning())
    def test_stale_camera_is_not_operating(self):
        from time import monotonic
        c=SharedCamera(enabled=True,plates=True);c.status(camera='ready',hands='ready',plates='ready');c.publish('ok',{'x':.5,'y':.5,'ratio':.7});c.last_image_at=monotonic()-3
        s=c.snapshot();self.assertEqual(s['vision']['camera'],'no_frame');self.assertFalse(s['vision']['tracking']);self.assertFalse(s['present'])
