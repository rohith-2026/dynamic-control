"""Offline Windows dictation through the installed System.Speech recognizer."""
import json
import os
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]


def transcribe(wav_bytes, *, wake_only=False):
    if os.name != 'nt':
        raise RuntimeError('Offline Windows speech recognition is available only on Windows')
    with tempfile.TemporaryDirectory(prefix='jarvis-voice-') as folder:
        wav = Path(folder) / 'input.wav'
        wav.write_bytes(wav_bytes)
        result = subprocess.run(
            ['powershell.exe','-NoProfile','-NonInteractive','-ExecutionPolicy','Bypass',
             '-File',str(ROOT/'scripts'/'transcribe.ps1'),'-WavePath',str(wav)]+(['-WakeOnly'] if wake_only else []),
            cwd=ROOT,capture_output=True,text=True,encoding='utf-8',timeout=25,
            creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
        if result.returncode:
            raise RuntimeError('Windows offline recognizer failed')
        try: value = json.loads(result.stdout.strip().splitlines()[-1])
        except (ValueError,IndexError): raise RuntimeError('Windows offline recognizer returned invalid output') from None
        return value.get('text','').strip()
