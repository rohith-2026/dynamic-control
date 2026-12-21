"""Connect OpenJarvis voice tools to the installed offline speech worker."""
import base64
import io
from pathlib import Path
import wave

from openjarvis.core.registry import TTSRegistry
from openjarvis.core.types import ToolResult
from openjarvis.security.file_policy import is_sensitive_file
from openjarvis.speech.tts import TTSBackend, TTSResult

from bridge.runtime import ROOT
from extensions.speech import local


@TTSRegistry.register('jarvis_local')
class LocalSpeech(TTSBackend):
    backend_id='jarvis_local'

    def health(self):
        return all((ROOT/'models/kokoro'/file).is_file()
                   for file in ('kokoro-v1.0.int8.onnx','voices-v1.0.bin'))

    def available_voices(self):
        return ['af_heart']

    def synthesize(self,text,*,voice_id='',speed=1.0,output_format='wav'):
        if voice_id not in ('','af_heart') or speed!=1.0 or output_format!='wav':
            raise ValueError('Local voice requires af_heart, normal speed and WAV')
        if not text.strip() or len(text)>2000:raise ValueError('Invalid speech length')
        audio=base64.b64decode(local.run('tts',text),validate=True)
        with wave.open(io.BytesIO(audio)) as stream:
            rate=stream.getframerate()
            return TTSResult(audio=audio,format='wav',duration_seconds=stream.getnframes()/rate,
                             voice_id='af_heart',sample_rate=rate)


def transcribe_file(file_path,provider='local',language='en'):
    import numpy as np
    path=Path(file_path).resolve()
    if not path.is_relative_to(ROOT) or is_sensitive_file(path):
        raise PermissionError('Choose a non-sensitive workspace recording')
    if language not in ('en','en-US','') or path.suffix.lower()!='.wav':
        raise ValueError('Local transcription requires English WAV')
    with wave.open(str(path)) as stream:
        rate=stream.getframerate()
        frames=stream.getnframes()
        if (stream.getnchannels()!=1 or stream.getsampwidth()!=2 or
                not 8000<=rate<=48000 or not 0<frames<=15*rate):
            raise ValueError('Choose up to 15 seconds of mono PCM16 audio')
        pcm=stream.readframes(frames)
    if rate!=16000:
        samples=np.frombuffer(pcm,dtype='<i2')
        pcm=np.interp(np.arange(round(len(samples)*16000/rate))*rate/16000,
                      np.arange(len(samples)),samples).astype('<i2').tobytes()
    audio=io.BytesIO()
    with wave.open(audio,'wb') as stream:
        stream.setparams((1,2,16000,0,'NONE','NONE'))
        stream.writeframes(pcm)
    result=local.run('command',base64.b64encode(audio.getvalue()).decode())
    text=result.get('text','') if isinstance(result,dict) else ''
    return ToolResult(tool_name='audio_transcribe',content=text,success=bool(text.strip()))
