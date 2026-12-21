"""Run with python -m scripts.configure_openrouter to set or rotate the user credential."""
from getpass import getpass
from bridge.runtime import ROOT
from extensions.security.token import protect
import win32cred

def save(secret):
    if not secret.startswith('sk-or-v1-') or not secret.isascii() or any(ch.isspace() for ch in secret):
        raise ValueError('Invalid key format')
    win32cred.CredWrite({'Type':win32cred.CRED_TYPE_GENERIC,'TargetName':'ROHITH-JARVIS/OpenRouter',
                         'UserName':'JARVIS','CredentialBlob':secret,
                         'Persist':win32cred.CRED_PERSIST_LOCAL_MACHINE},0)
    path=ROOT/'data/openrouter.dpapi'
    path.write_bytes(protect(secret.encode('ascii')))

if __name__=='__main__':
    secret=getpass('OpenRouter key (hidden): ').strip()
    if not secret.startswith('sk-or-v1-') or not secret.isascii() or any(ch.isspace() for ch in secret):
        raise SystemExit('Invalid key format')
    save(secret)
    print('OpenRouter credential protected for current Windows user')
