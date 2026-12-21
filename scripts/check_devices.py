"""Short, explicit hardware check. Never save, transcribe or upload samples."""
import json
import time


def microphone():
    import numpy as np
    import sounddevice as sd
    device = sd.query_devices(kind='input')
    rate = int(device['default_samplerate'])
    with sd.InputStream(channels=1, samplerate=rate, dtype='float32') as source:
        samples, overflow = source.read(rate*3)
    rms = float(np.sqrt(np.mean(samples**2)))
    return dict(device=device['name'], rate=rate, frames=len(samples), overflow=bool(overflow),
                peak=round(float(np.abs(samples).max()),6), rms=round(rms,6), signal=rms>0.00001)


def webcam():
    import cv2
    from extensions.agents.perception import Camera
    frames=[]
    fallback=[]
    for backend in (cv2.CAP_DSHOW,cv2.CAP_MSMF):
        camera=cv2.VideoCapture(0,backend)
        try:
            if not camera.isOpened():continue
            camera.set(cv2.CAP_PROP_FRAME_WIDTH,640)
            camera.set(cv2.CAP_PROP_FRAME_HEIGHT,480)
            started=time.monotonic()
            while time.monotonic()-started<5:
                ok,frame=camera.read()
                if not ok:break
                frames.append(cv2.resize(frame,(640,480),interpolation=cv2.INTER_AREA))
                frames=frames[-3:]
                if len(frames)==3 and time.monotonic()-started>1.5 and frame.mean()>5:break
            if len(frames)==3:
                fallback=frames.copy()
                if frames[-1].mean()>5:break
            frames.clear()
        finally:camera.release()
    frames=fallback
    if not frames:raise RuntimeError('No frames')
    if max(frame.mean() for frame in frames)<1:
        return dict(frames=len(frames),dimensions=[640,480],brightness=0,usable=False)
    started=time.monotonic()
    detector=Camera()
    try:
        records=[]
        for frame in frames:
            ok,jpeg=cv2.imencode('.jpg',frame)
            if not ok:raise ValueError('Camera encoding failed')
            records.append(detector.analyze(jpeg.tobytes()))
        return dict(frames=len(records),dimensions=[640,480],brightness=records[-1]['brightness'],
                    models=records[-1]['models'],boxes=len(records[-1].get('boxes',[])),
                    elapsed=round(time.monotonic()-started,2))
    finally:detector.close()


if __name__=='__main__':
    from bridge.control import request
    if request('desktop')['camera']:raise SystemExit('The camera is in use')
    for check in (microphone,webcam):
        try:print(check.__name__,json.dumps(check()),flush=True)
        except Exception as exc:print(check.__name__,'unavailable',type(exc).__name__,flush=True)
