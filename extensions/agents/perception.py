"""One bounded, transient history per live camera connection."""
from collections import deque
from io import BytesIO
import time
import os
import re
from functools import lru_cache
from threading import RLock

import psutil

from bridge.runtime import ROOT


@lru_cache(maxsize=1)
def coco_ids():
    path=ROOT/'references/ultralytics/ultralytics/cfg/datasets/coco.yaml'
    if not path.is_file():return {}
    return {name.strip():int(index) for index,name in re.findall(r'^  (\d+): (.+)$',path.read_text(encoding='utf-8'),re.M)}


class Camera:
    def __init__(self):
        self.model_lock=RLock()
        self.history=deque(maxlen=5)
        self.models={}
        self.failures=[]
        self.previous=None
        self.last=0
        self.wrist=None

    def load(self):
        with self.model_lock:self._load()

    def _load(self):
        if self.models or self.failures:return
        try:
            os.environ.setdefault('MPLCONFIGDIR',str(ROOT/'data/matplotlib'))
            import mediapipe as mp
            from mediapipe.tasks.python import vision, BaseOptions
        except ImportError:
            self.failures.append('MediaPipe runtime missing')
            return
        self.mp=mp
        for key,file,model,options in (
                ('objects','efficientdet_lite0.tflite',vision.ObjectDetector,vision.ObjectDetectorOptions),
                ('gesture','gesture_recognizer.task',vision.GestureRecognizer,vision.GestureRecognizerOptions),
                ('pose','pose_landmarker_lite.task',vision.PoseLandmarker,vision.PoseLandmarkerOptions)):
            path=ROOT/'models'/'perception'/file
            if not path.is_file():
                self.failures.append(file+' missing')
                continue
            try:
                opts={'base_options':BaseOptions(model_asset_path=str(path))}
                if key=='objects':opts.update(score_threshold=.55,max_results=8)
                self.models[key]=model.create_from_options(options(**opts))
            except Exception as exc:self.failures.append(key+' '+type(exc).__name__)

    def detect_objects(self,image,row):
        if 'objects' in self.models:
            detections=self.models['objects'].detect(image).detections
            row['objects']=[d.categories[0].category_name for d in detections]
            height,width=image.height,image.width
            row['boxes']=[{'name':d.categories[0].category_name,'score':round(d.categories[0].score,2),
                           'x':d.bounding_box.origin_x/width,'y':d.bounding_box.origin_y/height,
                           'width':d.bounding_box.width/width,'height':d.bounding_box.height/height}
                          for d in detections]
            row['coco_ids']=[coco_ids().get(name) for name in row['objects']]

    def still(self,data):
        """Share detector weights without touching live pose or motion history."""
        import numpy as np
        from PIL import Image
        try:
            with Image.open(BytesIO(data)) as source:
                if source.format not in ('JPEG','PNG') or max(source.size)>1600:
                    raise ValueError('Use a JPEG or PNG up to 1600 pixels per side.')
                frame=np.asarray(source.convert('RGB')).copy()
        except OSError:raise ValueError('Cannot decode this image.') from None
        row={}
        with self.model_lock:
            if psutil.virtual_memory().available>=1.2*1024**3:
                self._load()
                if 'objects' in self.models:
                    self.detect_objects(self.mp.Image(image_format=self.mp.ImageFormat.SRGB,data=frame),row)
        return row

    def recognize(self,frame,row):
        with self.model_lock:
            self._load()
            if not self.models:return
            image=self.mp.Image(image_format=self.mp.ImageFormat.SRGB,data=frame)
            self.detect_objects(image,row)
        if 'gesture' in self.models:
            hands=self.models['gesture'].recognize(image).gestures
            if hands and hands[0][0].score>=.8:row['gesture']=hands[0][0].category_name
        if 'pose' in self.models:
            bodies=self.models['pose'].detect(image).pose_landmarks
            row['body_detected']=bool(bodies)
            if bodies:
                p=bodies[0]
                row['pose']={str(i):[round(p[i].x,3),round(p[i].y,3)] for i in (11,12,13,14,15,16,23,24,25,26,27,28)
                             if (p[i].visibility or 0)>.6}
                if any(i in row['pose'] and str(int(i)-4) in row['pose'] and p[int(i)].y<p[int(i)-4].y for i in ('15','16')):
                    row['inference']='A hand appears raised'
                if '16' in row['pose']:
                    x=p[16].x
                    if self.wrist is not None and abs(self.wrist-x)>.14:row['inference']='Right arm moving sideways'
                    self.wrist=x
            else:self.wrist=None

    def analyze(self,data):
        import cv2
        import numpy as np
        from PIL import Image
        with Image.open(BytesIO(data)) as image:
            if image.format!='JPEG' or image.width>800 or image.height>600:raise ValueError('Camera frame dimensions')
            frame=np.asarray(image.convert('RGB')).copy()
        now=time.monotonic()
        if now-self.last>12:self.history.clear();self.previous=None;self.wrist=None
        self.last=now
        small=cv2.resize(frame,(96,72),interpolation=cv2.INTER_AREA)
        gray=cv2.cvtColor(small,cv2.COLOR_RGB2GRAY)
        motion=None if self.previous is None else round(float((cv2.absdiff(gray,self.previous)>25).mean()*100),1)
        self.previous=gray
        self.history.append(motion or 0)
        moving=sum(n>5 for n in self.history)
        ram=psutil.virtual_memory().available/1024**3
        row={'brightness':round(float(gray.mean())/255*100),'motion_percent':motion,
             'inference':'Repeated scene movement' if moving>=2 else 'Scene changed' if motion and motion>5 else
                         'Little visible change' if motion is not None else 'Collecting frames',
             'interval_ms':2500 if ram<1.5 or psutil.cpu_percent()>75 else 700}
        if ram>=1.2:self.recognize(frame,row)
        else:self.release_models()
        row['models']=list(self.models)
        row['limits']=self.failures if ram>=1.2 else ['Detection paused for low memory']
        return row

    def release_models(self):
        with self.model_lock:
            for model in self.models.values():model.close()
            self.models.clear()
            self.wrist=None

    def reset(self):
        self.previous=None
        self.history.clear()
        self.wrist=None
        self.last=0

    def close(self):
        with self.model_lock:
            self.release_models()
            self.reset()
            self.failures.clear()
