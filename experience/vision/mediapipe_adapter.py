"""Local inference; bundled Hands models or optional Tasks gesture model."""
from pathlib import Path
from math import hypot


def thumb_up(points, width, height):
    """Conservative, upright-thumb heuristic. Not a learned gesture classifier."""
    if not points or len(points)!=21:return False
    def d(a,b):return hypot((points[a][0]-points[b][0])*width,(points[a][1]-points[b][1])*height)
    palm=d(0,9)
    if palm<22:return False
    # Thumb points towards top of image and is extended, other fingers folded.
    if (points[3][1]-points[4][1])*height < .24*palm or d(4,2)<.65*palm:return False
    if abs(points[4][0]-points[3][0])*width > .85*(points[3][1]-points[4][1])*height:return False
    return all(d(t,0)<d(t-2,0)+.12*palm and d(t,t-3)<.85*palm for t in (8,12,16,20))

class Recognizer:
    def __init__(self,model=None):
        import mediapipe as mp
        self.mp=mp;self.last=-1;self.backend='hands' if model is None else 'tasks'
        if model is None:
            # The pinned 0.10.21 wheel includes palm/hand landmark models.
            self.model=mp.solutions.hands.Hands(static_image_mode=False,max_num_hands=2,model_complexity=0,min_detection_confidence=.6,min_tracking_confidence=.6)
        else:
            if not Path(model).is_file():raise FileNotFoundError('Arquivo .task não encontrado')
            from mediapipe.tasks import python
            from mediapipe.tasks.python import vision
            self.model=vision.GestureRecognizer.create_from_options(vision.GestureRecognizerOptions(base_options=python.BaseOptions(model_asset_path=str(model)),running_mode=vision.RunningMode.VIDEO,num_hands=2,min_hand_detection_confidence=.6,min_hand_presence_confidence=.6,min_tracking_confidence=.6))
    def __call__(self,img,t):
        import cv2
        rgb=cv2.cvtColor(img,cv2.COLOR_BGR2RGB)
        if self.backend=='hands':
            r=self.model.process(rgb)
            if not r.multi_hand_landmarks or len(r.multi_hand_landmarks)!=1:return None,'',0.
            points=[(p.x,p.y,p.z) for p in r.multi_hand_landmarks[0].landmark]
            h,w=img.shape[:2]
            return points,'Thumb_Up' if thumb_up(points,w,h) else '',1.
        ms=max(self.last+1,int(t*1000));self.last=ms
        r=self.model.recognize_for_video(self.mp.Image(image_format=self.mp.ImageFormat.SRGB,data=rgb),ms)
        if len(r.hand_landmarks)!=1:return None,'',0.
        points=[(p.x,p.y,p.z) for p in r.hand_landmarks[0]]
        c=r.gestures[0][0] if r.gestures and r.gestures[0] else None
        return points,c.category_name if c else '',float(c.score) if c else 0.
    def close(self):self.model.close()
