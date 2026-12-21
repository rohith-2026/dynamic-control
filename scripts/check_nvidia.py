"""Probe the NVIDIA catalog using generated inputs only. Run from the project root."""
import base64
import io
import json
import os
import time
from http.client import HTTPSConnection
from pathlib import Path

from dotenv import load_dotenv
from PIL import Image

ROOT=Path(__file__).resolve().parents[1]


def request(path,body=None):
    from extensions.engines.model_router import credential
    conn=HTTPSConnection('integrate.api.nvidia.com',timeout=18)
    try:
        conn.request('GET' if body is None else 'POST','/v1/'+path,
                     None if body is None else json.dumps(body).encode(),
                     {'Authorization':'Bearer '+credential('nvidia'),'Content-Type':'application/json'})
        response=conn.getresponse()
        if response.status!=200:raise RuntimeError('HTTP '+str(response.status))
        return json.load(response)
    finally:conn.close()


def check(model,vision):
    start=time.monotonic()
    content='What is 13 plus 29? Reply with only the number.'
    if vision:
        image=io.BytesIO()
        Image.new('RGB',(256,256),(0,0,255)).save(image,'PNG')
        content=[{'type':'text','text':'Name the dominant color of this image in one English word.'},
                 {'type':'image_url','image_url':{'url':'data:image/png;base64,'+base64.b64encode(image.getvalue()).decode()}}]
    try:
        response=request('chat/completions',{'model':model,'messages':[{'role':'user','content':content}],
             'temperature':0,'max_tokens':512,'chat_template_kwargs':{'enable_thinking':False},'stream':False})
        text=response['choices'][0]['message']['content'] or ''
        status='verified' if ('blue' if vision else '42') in text.lower() else 'inconclusive'
    except RuntimeError as exc:status=str(exc)
    except Exception as exc:status=type(exc).__name__
    return {'status':status,'seconds':round(time.monotonic()-start,2)}


if __name__=='__main__':
    load_dotenv(ROOT/'.env')
    names=sorted(row['id'] for row in request('models')['data'])
    report={'sampled_at':time.time(),'catalog':names,'probes':{}}
    print('NVIDIA catalog entries:',len(names),flush=True)
    for model in names:
        if not model.startswith('nvidia/nemotron-3') or any(t in model for t in ('embed','safety','guard')):continue
        row={'text':check(model,False)}
        if 'vl' in model or 'omni' in model:row['image']=check(model,True)
        report['probes'][model]=row
        print(model,row,flush=True)
    (ROOT/'data'/'nvidia-capabilities.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
