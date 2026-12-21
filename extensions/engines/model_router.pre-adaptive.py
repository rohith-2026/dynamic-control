import argparse, json, os, re, sqlite3, subprocess, sys, time, urllib.request
from pathlib import Path
from dotenv import load_dotenv
from resource_manager import snapshot
ROOT=Path(__file__).resolve().parents[2]
load_dotenv(ROOT/'.env')
URL='http://127.0.0.1:11434'

def api(path,body=None):
    req=urllib.request.Request(URL+path,data=None if body is None else json.dumps(body).encode(),headers={'Content-Type':'application/json'})
    with urllib.request.urlopen(req,timeout=120 if body else 5) as r: return json.load(r)

def cloud(provider,prompt,tokens):
    import litellm
    litellm.suppress_debug_info=True
    key=os.getenv(provider.upper()+'_API_KEY')
    if not key: raise RuntimeError('missing key')
    model=os.getenv(provider.upper()+'_MODEL')
    if not model: raise RuntimeError('missing model')
    kwargs=dict(model=('gemini/' if provider=='gemini' else 'openai/')+model,api_key=key,messages=[{'role':'user','content':prompt}],max_tokens=tokens,timeout=35,num_retries=0)
    if provider=='nvidia':
        kwargs['api_base']='https://integrate.api.nvidia.com/v1'
        kwargs['max_tokens']=max(tokens,1024)
        kwargs['extra_body']={
            'chat_template_kwargs':{
                'enable_thinking':False
            }
        }
    r=litellm.completion(**kwargs)
    answer=r.choices[0].message.content
    if not answer or not answer.strip(): raise RuntimeError('empty response')
    return answer,getattr(r.usage,'completion_tokens',0) or 0

def classify(p):
    if re.fullmatch(r'\s*(hi|hello|hey|thanks|good morning)[!.?\s]*',p,re.I): return 'fast'
    if re.search(r'\b(code|coding|debug|python|javascript|implement|function|program)\b',p,re.I): return 'coding'
    if re.search(r'\b(reason|design|architect|compare|solve|aws|analyze)\b',p,re.I) or len(p)>250: return 'smart'
    return 'balanced'

def candidates(mode,private):
    cloud_models=[('gemini',os.getenv('GEMINI_MODEL',''),'cloud',0),('nvidia',os.getenv('NVIDIA_MODEL',''),'cloud',0)]
    if mode in ('coding','smart'): cloud_models.reverse()
    local=[('openvino','qwen2-0.5b-fp16','GPU',3.5),('openvino','qwen2.5-1.5b-int4','GPU',3.5)]
    oll=[('ollama','jarvis-coder:latest' if mode=='coding' else 'jarvis-reasoning:latest','CPU',4),('ollama','qwen3.5:4b-q4_K_M','CPU',5.5)]
    if mode=='smart': oll.reverse()
    if mode=='balanced': local.reverse()
    cpu=[(e,n,'CPU',r) for e,n,d,r in local]
    air=[('airllm','Qwen/Qwen2.5-0.5B-Instruct','CPU',3.5)] if os.getenv('ENABLE_AIRLLM','false').lower()=='true' else []
    ordered=(local+cloud_models+oll+cpu+air if mode=='fast' else cloud_models+(oll+local if mode in ('coding','smart') else local+oll)+cpu+air)
    return [x for x in ordered if not(private and x[2]=='cloud') and (x[2]!='cloud' or os.getenv('ENABLE_CLOUD','false').lower()=='true')]

def local_run(e,n,d,p,t):
    if e=='ollama':
        r=api('/api/generate',{'model':n,'prompt':p,'stream':False,'think':False,'keep_alive':0,'options':{'num_thread':2,'num_gpu':0,'num_ctx':2048,'num_predict':t}})
        return r['response'],r.get('eval_count',0)
    exe=ROOT/'.venv-airllm/Scripts/python.exe' if e=='airllm' else Path(sys.executable)
    r=subprocess.run([str(exe),str(Path(__file__).with_name('local_worker.py'))],input=json.dumps(dict(engine=e,model=n,device=d,prompt=p,tokens=min(t,32) if e=='airllm' else t)),capture_output=True,text=True,encoding='utf-8',timeout=240)
    if r.returncode: raise RuntimeError('local worker failed')
    result=json.loads(r.stdout.splitlines()[-1]); return result['answer'],result['tokens']

def database():
    (ROOT/'data').mkdir(exist_ok=True)
    db=sqlite3.connect(ROOT/'data/router.db')
    db.execute('CREATE TABLE IF NOT EXISTS inference_runs (id INTEGER PRIMARY KEY, created_at TEXT DEFAULT CURRENT_TIMESTAMP, mode TEXT, engine TEXT, model TEXT, device TEXT, resources TEXT, elapsed REAL, tokens INTEGER, tokens_per_second REAL, status TEXT)')
    db.execute('CREATE TABLE IF NOT EXISTS provider_health (provider TEXT PRIMARY KEY, retry_after REAL NOT NULL)'); db.commit(); return db

def route(prompt,mode='auto',tokens=256,private=False):
    mode=classify(prompt) if mode=='auto' else mode
    with database() as db:
        for e,n,d,ram in candidates(mode,private):
            resources=snapshot() if d!='cloud' else {}
            if d=='cloud':
                if not n or not os.getenv(e.upper()+'_API_KEY'): continue
                row=db.execute('SELECT retry_after FROM provider_health WHERE provider=?',(e,)).fetchone()
                if row and row[0]>time.time(): continue
            else:
                if resources['ram_gib']<ram: continue
                if d=='CPU' and resources['cpu_percent']>=50: continue
                if d=='GPU' and (resources['gpu_percent'] is None or resources['gpu_percent']>=50): continue
                if e=='openvino' and not (ROOT/'models'/n/'openvino_model.xml').exists(): continue
                try:
                    if api('/api/ps').get('models'): continue
                    if e=='ollama' and n not in {m['name'] for m in api('/api/tags')['models']}: continue
                except Exception:
                    if e=='ollama': continue
            start=time.monotonic(); count=0; status='ok'; answer=''
            try:
                answer,count=cloud(e,prompt,tokens) if d=='cloud' else local_run(e,n,d,prompt,tokens)
                if not answer.strip(): raise RuntimeError('empty response')
                if d=='cloud': db.execute('DELETE FROM provider_health WHERE provider=?',(e,))
            except Exception as exc:
                status=type(exc).__name__
                if isinstance(exc, RuntimeError): print('Runtime failure:', str(exc), file=sys.stderr)
                if d=='cloud':
                    code=getattr(exc,'status_code',None); delay=900 if code in (401,403) else 60
                    db.execute('INSERT OR REPLACE INTO provider_health VALUES (?,?)',(e,time.time()+delay))
            elapsed=time.monotonic()-start
            db.execute('INSERT INTO inference_runs(mode,engine,model,device,resources,elapsed,tokens,tokens_per_second,status) VALUES (?,?,?,?,?,?,?,?,?)',(mode,e,n,d,json.dumps(resources),elapsed,count,count/elapsed if elapsed else None,status)); db.commit()
            print(f'{e}/{n}: {status}',file=sys.stderr)
            if status=='ok': return answer
            # Ollama may still be running after a client-side failure; do not overlap local jobs.
            if e=='ollama': raise RuntimeError('Ollama failed; check ollama ps before retrying')
    raise RuntimeError('No eligible engine; check credentials, cooldowns and available resources')

def main():
    p=argparse.ArgumentParser(); p.add_argument('prompt',nargs='?'); p.add_argument('--mode',choices=['auto','fast','balanced','smart','coding'],default='auto'); p.add_argument('--tokens',type=int,default=256); p.add_argument('--private',action='store_true'); p.add_argument('--verify',action='store_true'); a=p.parse_args()
    if a.verify:
        import importlib.metadata as md
        print('LiteLLM:',md.version('litellm'))
        for e in ('gemini','nvidia'):
            try: print(e,': OK',cloud(e,'Reply with OK.',64)[0])
            except Exception as exc: print(e,': FAILED',type(exc).__name__,getattr(exc,'status_code',''))
        return
    if not 1<=a.tokens<=512: p.error('tokens must be 1â€“512')
    # Windows OS lock prevents concurrent router processes; released on exit.
    import msvcrt
    (ROOT/'data').mkdir(exist_ok=True)
    with open(ROOT/'data/router.lock','a+b') as lock:
        lock.seek(0)
        try: msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
        except OSError: p.error('Another router request is active')
        try: print(route(a.prompt or input('You: '),a.mode,a.tokens,a.private))
        except RuntimeError as exc: p.exit(1,str(exc)+'\n')
if __name__=='__main__': main()

