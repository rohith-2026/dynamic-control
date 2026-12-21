"""Typed, parent-owned stdio IPC to the native Windows execution engine."""
import os
import json
from pathlib import Path
import subprocess

from pydantic import BaseModel, ConfigDict, Field

from bridge.runtime import ROOT


class _Request(BaseModel):
    model_config = ConfigDict(extra='forbid', strict=True)
    op: str
    hwnd: int | None = None
    pid: int | None = None
    action: str | None = None


class ActiveWindow(BaseModel):
    model_config = ConfigDict(extra='forbid', strict=True)
    hwnd: int
    pid: int = Field(gt=0)
    process: str = Field(min_length=1, max_length=260)
    process_path: str = Field(min_length=1, max_length=32768)
    title: str = Field(max_length=1024)
    unresponsive: bool


class WindowActionResult(BaseModel):
    model_config = ConfigDict(extra='forbid', strict=True)
    hwnd: int
    pid: int = Field(gt=0)
    action: str
    verified: bool


class AccessibleControl(BaseModel):
    model_config = ConfigDict(extra='forbid', strict=True)
    name: str = Field(min_length=1, max_length=160)
    kind: str = Field(min_length=1, max_length=64)
    bounds: list[int] = Field(min_length=4, max_length=4)


class WindowControls(BaseModel):
    model_config = ConfigDict(extra='forbid', strict=True)
    controls: list[AccessibleControl] = Field(max_length=60)
    truncated: bool


def binary_path() -> Path:
    configured = os.getenv('ROHITH_JARVIS_RUST_ENGINE')
    if configured:
        return Path(configured)
    build_root = ROOT/'data'/'freefall-capture-target'
    release = build_root/'release'/'jarvis-freefall-capture.exe'
    return release if release.is_file() else build_root/'debug'/'jarvis-freefall-capture.exe'


def available() -> bool:
    return os.name == 'nt' and binary_path().is_file()


def _call(request: _Request, response_type):
    binary = binary_path()
    if os.name != 'nt' or not binary.is_file():
        raise RuntimeError('Rust Windows execution engine is unavailable')
    try:
        result = subprocess.run(
            [str(binary), '--rpc'],
            input=request.model_dump_json()+'\n',
            text=True,
            encoding='utf-8',
            capture_output=True,
            timeout=12 if request.op=='wallpaper' else 3,
            check=False,
            creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0),
        )
    except (OSError, subprocess.SubprocessError):
        raise RuntimeError('Rust Windows execution engine did not respond') from None
    if result.returncode or len(result.stdout)>32768:
        raise RuntimeError('Rust Windows execution engine failed')
    try:
        envelope = json.loads(result.stdout)
    except (ValueError, TypeError):
        raise RuntimeError('Rust Windows execution engine returned invalid IPC') from None
    if not isinstance(envelope, dict) or envelope.get('ok') is not True or 'data' not in envelope:
        error = envelope.get('error') if isinstance(envelope, dict) else None
        raise RuntimeError(str(error or 'Rust Windows operation failed')[:120])
    try:
        return response_type.model_validate(envelope['data'])
    except Exception:
        raise RuntimeError('Rust Windows execution engine returned invalid data') from None


class VolumeResult(BaseModel):
    before: int
    after: int
    muted: bool


class WallpaperResult(BaseModel):
    before: str
    after: str


def volume(level=None):
    if level is not None and (type(level) is not int or not 0<=level<=100):
        raise ValueError('Volume must be between 0 and 100')
    return _call(_Request(op='volume',action=None if level is None else str(level)),VolumeResult)


def wallpaper(path=None):
    return _call(_Request(op='wallpaper',action=str(path) if path else None),WallpaperResult)


def active_window() -> ActiveWindow:
    return _call(_Request(op='active_window'), ActiveWindow)


def window_action(hwnd: int, pid: int, action: str) -> WindowActionResult:
    if type(hwnd) is not int or type(pid) is not int or action not in ('focus', 'minimize', 'restore', 'close'):
        raise ValueError('Invalid native window action')
    return _call(_Request(op='window_action', hwnd=hwnd, pid=pid, action=action), WindowActionResult)


def window_controls(hwnd: int, pid: int) -> WindowControls:
    if type(hwnd) is not int or type(pid) is not int or pid <= 0:
        raise ValueError('Invalid native UI Automation target')
    return _call(_Request(op='window_controls', hwnd=hwnd, pid=pid), WindowControls)
