"""Local API credential, protected by Windows DPAPI for the current user."""
import ctypes
from ctypes import wintypes
import os
from pathlib import Path
import secrets

from bridge.runtime import ROOT


def protect(data, decrypt=False):
    if os.name != 'nt':
        raise RuntimeError('This backend credential store requires Windows DPAPI')
    class Blob(ctypes.Structure):
        _fields_ = [('size',wintypes.DWORD),('data',ctypes.POINTER(ctypes.c_ubyte))]
    buffer = ctypes.create_string_buffer(data)
    source = Blob(len(data),ctypes.cast(buffer,ctypes.POINTER(ctypes.c_ubyte)))
    result = Blob()
    crypt = ctypes.WinDLL('crypt32',use_last_error=True)
    kernel = ctypes.WinDLL('kernel32',use_last_error=True)
    function = crypt.CryptUnprotectData if decrypt else crypt.CryptProtectData
    function.argtypes = [ctypes.POINTER(Blob),ctypes.c_void_p,ctypes.c_void_p,
                         ctypes.c_void_p,ctypes.c_void_p,wintypes.DWORD,ctypes.POINTER(Blob)]
    function.restype = wintypes.BOOL
    kernel.LocalFree.argtypes = [ctypes.c_void_p]
    kernel.LocalFree.restype = ctypes.c_void_p
    if not function(ctypes.byref(source),None,None,None,None,1,ctypes.byref(result)):
        raise ctypes.WinError(ctypes.get_last_error())
    try:
        return ctypes.string_at(result.data,result.size)
    finally:
        kernel.LocalFree(result.data)


def local_token(create=False, path=None):
    target = Path(path or ROOT/'data/backend-token.dpapi')
    if target.exists(): return protect(target.read_bytes(),decrypt=True).decode('ascii')
    if not create: raise RuntimeError('Backend has not been started for this Windows account')
    target.parent.mkdir(parents=True,exist_ok=True)
    token = secrets.token_urlsafe(32)
    with target.open('xb') as f: f.write(protect(token.encode('ascii')))
    return token
