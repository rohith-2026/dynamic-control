"""Local-only provider credential replacement. Never accept keys in command arguments."""
import json
import re
from http.client import HTTPSConnection

from extensions.engines.model_router import credential, configured_model, VAULT_TARGETS, database
from scripts.configure_openrouter import save as save_openrouter

PORTALS={
    'openrouter':'https://openrouter.ai/settings/keys',
    'gemini':'https://aistudio.google.com/apikey',
    'nvidia':'https://build.nvidia.com/settings/api-keys',
}


def validate(provider,key):
    if provider not in PORTALS or not re.fullmatch(r'[A-Za-z0-9_.-]{20,512}',key):
        return False
    if provider=='openrouter' and not key.startswith('sk-or-v1-'):return False
    if provider=='nvidia' and not key.startswith('nvapi-'):return False
    if provider=='gemini' and not key.startswith(('AIza','AQ.')):return False
    headers={'Authorization':'Bearer '+key}
    body=None
    if provider=='openrouter':
        host,path='openrouter.ai','/api/v1/key'
    elif provider=='gemini':
        host,path='generativelanguage.googleapis.com','/v1beta/models?pageSize=1'
        headers={'x-goog-api-key':key}
    else:
        # The NVIDIA catalogue is public. Verify the new key with a minimal inference.
        host,path='integrate.api.nvidia.com','/v1/chat/completions'
        headers['Content-Type']='application/json'
        body=json.dumps(dict(model=configured_model(provider),messages=[{'role':'user','content':'Reply OK'}],max_tokens=1))
    connection=HTTPSConnection(host,timeout=25)
    try:
        connection.request('POST' if body else 'GET',path,body=body,headers=headers)
        response=connection.getresponse()
        if response.status!=200:return False
        result=json.loads(response.read(256000))
        return bool(result.get({'gemini':'models','openrouter':'data','nvidia':'choices'}[provider]))
    finally:connection.close()


def replace_key(provider,key):
    if not key or key==credential(provider):return 'Enter a new replacement key.'
    if not validate(provider,key):return 'Validation failed. The current credential is unchanged.'
    import win32cred
    if provider=='openrouter':
        save_openrouter(key)
    else:
        win32cred.CredWrite({'Type':win32cred.CRED_TYPE_GENERIC,'TargetName':VAULT_TARGETS[provider],
            'UserName':'JARVIS','CredentialBlob':key,'Persist':win32cred.CRED_PERSIST_LOCAL_MACHINE},0)
    if credential(provider)!=key:raise RuntimeError('Could not verify the Windows credential')
    with database() as db:
        db.execute('DELETE FROM provider_health WHERE provider=? OR provider LIKE ?',(provider,provider+'/%'))
    return 'Verified and saved. Revoke the old key in your provider account.'


def main():
    import tkinter as tk
    import threading
    import queue
    import webbrowser
    root=tk.Tk()
    root.title('JARVIS | Credential settings')
    root.configure(bg='#081321',padx=25,pady=22)
    root.resizable(False,False)
    def label(text,row,**style):
        item=tk.Label(root,text=text,bg='#081321',fg=style.pop('fg','#a7bed5'),justify='left',**style)
        item.grid(row=row,column=0,columnspan=3,sticky='w',pady=5)
        return item
    label('Provider keys',0,font=('Segoe UI',19,'bold'),fg='#edf7ff')
    label('Create each replacement in your provider account. Paste it here, never in chat.\n'
          'Windows Credential Manager takes priority over .env. This leaves .env unchanged.\n'
          'NVIDIA validation uses one short model call and may consume quota.',1,font=('Segoe UI',10))
    def add(provider,row):
        btn=tk.Button(root,text=provider.capitalize()+'  ↗',width=14,bg='#132b42',fg='white',relief='flat',
                      command=lambda:webbrowser.open(PORTALS[provider]))
        btn.grid(row=row,column=0,sticky='ew',pady=8)
        entry=tk.Entry(root,show='•',width=34,bg='#122039',fg='white',insertbackground='white',relief='flat',font=('Consolas',11))
        entry.grid(row=row,column=1,padx=10,ipady=6)
        msg=label('Waiting for replacement',row+1,font=('Segoe UI',9))
        def save():
            key=entry.get().strip()
            entry.delete(0,'end')
            if not key:return
            submit.config(state='disabled')
            msg.config(text='Validating…')
            result=queue.Queue()
            def work():
                try:result.put(replace_key(provider,key))
                except Exception:result.put('Connection or storage error. Retry before revoking your old key.')
            def poll():
                if result.empty():root.after(100,poll);return
                text=result.get()
                msg.config(text=text,fg='#62efbc' if text.startswith('Verified') else '#ffd493')
                submit.config(state='normal')
            threading.Thread(target=work,daemon=True).start()
            poll()
        submit=tk.Button(root,text='Verify & replace',bg='#60c9ff',fg='#081321',command=save,relief='flat',width=18)
        submit.grid(row=row,column=2,sticky='ew')
    for i,provider in enumerate(PORTALS):add(provider,3+i*2)
    label('Only the provider can revoke a key. Close this window when done.',10,font=('Segoe UI',9))
    root.mainloop()


if __name__=='__main__':main()
