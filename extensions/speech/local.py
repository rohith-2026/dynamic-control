"""Serialized, offline speech with idle release. No microphone recordings on disk."""
import base64
import io
import json
import os
import re
import subprocess
import sys
import threading
import wave

import psutil

from bridge.runtime import ROOT

_worker=None
_lock=threading.Lock()
_idle=None


def loaded():
    worker=_worker
    return worker is not None and worker.poll() is None


def close():
    global _worker
    with _lock:
        if _worker:
            _worker.stdin.close()
            try:_worker.wait(timeout=3)
            except subprocess.TimeoutExpired:_worker.kill()
            _worker=None


def run(kind,data):
    global _worker,_idle
    floor={'wake':400,'tts':950}.get(kind,650)
    if psutil.virtual_memory().available<floor*1024**2:raise RuntimeError('Low memory')
    if not _lock.acquire(timeout=0 if kind in ('partial','prepare') else 30):raise RuntimeError('Speech busy')
    try:
        if _idle:_idle.cancel()
        if not _worker or _worker.poll() is not None:
            _worker=subprocess.Popen([sys.executable,'-B','-u','-m','extensions.speech.local'],cwd=ROOT,
                env={k:v for k,v in os.environ.items() if not re.search('KEY|TOKEN|SECRET|PASS|CREDENTIAL',k,re.I)},
                stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,
                creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
        timer=threading.Timer(55 if kind=='prepare' else 28,_worker.kill)
        timer.start()
        try:
            _worker.stdin.write((json.dumps([kind,data])+'\n').encode())
            _worker.stdin.flush()
            result=json.loads(_worker.stdout.readline())
            if 'error' in result:raise RuntimeError(result['error'])
            return result['value']
        finally:
            timer.cancel()
            _idle=threading.Timer(240 if psutil.virtual_memory().available>2.5*1024**3 else 45,close)
            _idle.daemon=True
            _idle.start()
    finally:_lock.release()


def speech_size(available,installed):
    for size,minimum in [('small.en',2.6),('base.en',1.15),('tiny.en',.6)]:
        if available>=minimum and size in installed:return size
    raise RuntimeError('No speech model fits')


def wake_command(transcript):
    """Only send words following an explicit wake phrase in this utterance."""
    match=re.match(r'^\s*(?:hey|hi|okay|ok)[\s,]+jarvis\b[\s,.:!?\-–—]*(.*)$',transcript,re.I)
    return match.group(1).strip() if match else ''


def infer(models,kind,data):
    import numpy as np
    path=ROOT/'models'
    if kind=='prepare':
        # Load weights in the isolated worker without opening a microphone or speaker.
        silence=io.BytesIO()
        with wave.open(silence,'wb') as output:
            output.setparams((1,2,16000,0,'NONE','NONE'))
            output.writeframes(bytes(6400))
        try:infer(models,'wake',base64.b64encode(silence.getvalue()).decode())
        except Exception:pass
        prepare_recognizer(models,'command')
        if psutil.virtual_memory().available>2.8*1024**3:
            try:infer(models,'tts',None)
            except Exception:pass
        return sorted(models.keys())
    if kind=='tts':
        if kind not in models:
            from kokoro_onnx import Kokoro
            import onnxruntime as ort
            folder=path/'kokoro'
            opts=ort.SessionOptions()
            opts.intra_op_num_threads=2
            opts.inter_op_num_threads=1
            opts.enable_cpu_mem_arena=False
            session=ort.InferenceSession(str(folder/'kokoro-v1.0.int8.onnx'),sess_options=opts,providers=['CPUExecutionProvider'])
            models[kind]=Kokoro.from_session(session,str(folder/'voices-v1.0.bin'))
        if data is None:return True
        audio,rate=models[kind].create(data,voice='af_heart',speed=1.0,lang='en-us')
        stream=io.BytesIO()
        with wave.open(stream,'wb') as fp:
            fp.setparams((1,2,rate,0,'NONE','NONE'))
            fp.writeframes((np.clip(audio,-1,1)*32767).astype('<i2').tobytes())
        return base64.b64encode(stream.getvalue()).decode()
    with wave.open(io.BytesIO(base64.b64decode(data))) as fp:
        audio=np.frombuffer(fp.readframes(240000),dtype='<i2')
    if kind=='wake':
        if kind not in models:
            from openwakeword.model import Model
            folder=path/'wake'
            models[kind]=Model(wakeword_models=[str(folder/'hey_jarvis_v0.1.onnx')],inference_framework='onnx',
                melspec_model_path=str(folder/'melspectrogram.onnx'),embedding_model_path=str(folder/'embedding_model.onnx'))
        detector=models[kind]
        detector.reset()
        # Normalize quiet arrays before keyword detection, without boosting silence.
        peak=float(np.max(np.abs(audio.astype('float32')),initial=0))
        if 64<=peak<8000:
            audio=(audio.astype('float32')*min(16,8000/peak)).astype('<i2')
        audio=np.pad(audio,(6400,6400))
        for start in range(0,len(audio)-1279,1280):
            if max(detector.predict(audio[start:start+1280]).values())>.55:
                if len(audio)-start>12800:
                    try:
                        transcript=infer(models,'command',data)
                        if transcript:
                            return {'text':'hey jarvis','engine':'openWakeWord','command':wake_command(transcript['text'])}
                    except Exception:pass
                return 'hey jarvis'
        # A weak keyword hit can miss the threshold. Only an explicit opening
        # phrase may activate follow-up listening through this second path.
        if peak>=64 and 20800<=len(audio)<=140800 and np.count_nonzero(np.abs(audio.astype('int32'))>150)>1600:
            transcript=infer(models,'command',data)
            if transcript and re.fullmatch(r'\s*(?:activate|start|enable|deactivate|stop|disable) free[ -]?fall(?: mode)?[.!?]*\s*',transcript['text'],re.I):
                return {'text':'hey jarvis','engine':transcript['engine'],'command':transcript['text'].strip()}
            if transcript and re.match(r'^\s*(?:hey|hi|okay|ok)[\s,]+jarvis\b',transcript['text'],re.I):
                return {'text':'hey jarvis','engine':transcript['engine'],'command':wake_command(transcript['text'])}
        return ''
    if len(audio)<2400:return ''
    samples=audio.astype('float32')/32768
    samples-=samples.mean()
    peak=float(np.max(np.abs(samples)))
    if peak<.002:return ''
    samples*=min(24,.90/peak)
    size=prepare_recognizer(models,kind)
    partial=kind=='partial'
    segments,_=models['stt'].transcribe(samples,language='en',vad_filter=True,
        vad_parameters={'threshold':.38,'min_speech_duration_ms':120,'speech_pad_ms':340,'min_silence_duration_ms':550},
        beam_size=1 if partial or kind=='command' else 2 if len(samples)<64000 else 4,temperature=0,condition_on_previous_text=False,
        hotwords='Jarvis, Freefall, Gemini, NVIDIA, OpenRouter, VS Code, Windows, Ollama, Chrome, GitHub')
    return {'text':' '.join(s.text.strip() for s in segments if s.no_speech_prob<.65).strip(),
            'engine':'Whisper '+size}


def prepare_recognizer(models,kind):
    path=ROOT/'models'
    available=psutil.virtual_memory().available/1024**3
    installed={size for size in ('small.en','base.en','tiny.en') if (path/size/'model.bin').is_file()}
    current=models.get('size')
    if kind=='command' and not current and 'base.en' in installed:
        installed.discard('small.en')
    if current and available>{'small.en':1.7,'base.en':.8,'tiny.en':.5}[current]:
        size=current
    else:size=speech_size(available,installed)
    if current!=size:
        models.pop('stt',None)
        models.pop('size',None)
        from faster_whisper import WhisperModel
        models['stt']=WhisperModel(str(path/size),device='cpu',compute_type='int8',cpu_threads=2,local_files_only=True)
        models['size']=size
    return size


if __name__=='__main__':
    os.environ['OMP_NUM_THREADS']='2'
    os.environ['USE_TORCH']='0'
    os.environ['HF_HUB_OFFLINE']='1'
    cache={}
    for line in sys.stdin:
        try:print(json.dumps({'value':infer(cache,*json.loads(line))}))
        except Exception as exc:print(json.dumps({'error':type(exc).__name__}))
