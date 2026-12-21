"""Fetch only model data for the opt-in local perception and speech adapters."""
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from pathlib import Path
import urllib.request
import shutil
import tempfile

ROOT=Path(__file__).resolve().parents[1]/'models'
VISION='https://storage.googleapis.com/mediapipe-models/'
WHISPER='https://huggingface.co/Systran/faster-whisper-tiny.en/resolve/main/'
WAKE='https://github.com/dscripka/openWakeWord/releases/download/v0.5.1/'
VOICE='https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/'
ASSETS={
    'perception/gesture_recognizer.task':VISION+'gesture_recognizer/gesture_recognizer/float16/1/gesture_recognizer.task',
    'perception/pose_landmarker_lite.task':VISION+'pose_landmarker/pose_landmarker_lite/float16/1/pose_landmarker_lite.task',
    'perception/efficientdet_lite0.tflite':VISION+'object_detector/efficientdet_lite0/int8/1/efficientdet_lite0.tflite',
    **{'tiny.en/'+file:WHISPER+file for file in ('config.json','tokenizer.json','model.bin','vocabulary.txt')},
    **{size+'/'+file:WHISPER.replace('tiny.en',size)+file for size in ('base.en','small.en')
       for file in ('config.json','tokenizer.json','model.bin','vocabulary.txt')},
    **{'wake/'+file:WAKE+file for file in ('embedding_model.onnx','melspectrogram.onnx','hey_jarvis_v0.1.onnx')},
    **{'kokoro/'+file:VOICE+file for file in ('kokoro-v1.0.int8.onnx','voices-v1.0.bin')}
}


def download(entry):
    name,url=entry
    path=ROOT/name
    path.parent.mkdir(exist_ok=True)
    try:
        if path.exists():return
        with urllib.request.urlopen(url,timeout=90) as response, tempfile.TemporaryFile(dir=path.parent) as staging:
            digest=sha256()
            while chunk:=response.read(1048576):
                if staging.tell()==0 and chunk.startswith(b'<'):raise ValueError('Unexpected HTML')
                staging.write(chunk)
                if staging.tell()>520000000:raise ValueError('Unexpected asset size')
                digest.update(chunk)
            size=staging.tell()
            if size<=100 or int(response.headers.get('Content-Length',size))!=size:raise ValueError('Invalid asset')
            staging.seek(0)
            with path.open('xb') as output:shutil.copyfileobj(staging,output)
        print(name,size,digest.hexdigest(),flush=True)
    except Exception as exc:print(name,type(exc).__name__,getattr(exc,'code',''),flush=True)


if __name__=='__main__':
    with ThreadPoolExecutor(3) as pool:list(pool.map(download,ASSETS.items()))
