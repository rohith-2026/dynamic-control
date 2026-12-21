import argparse
import json
import re
import sqlite3
import time
import urllib.request
from pathlib import Path
from resource_manager import snapshot

ROOT = Path(__file__).resolve().parents[2]
URL = 'http://127.0.0.1:11434'
MODELS = [
 ('smart','ollama','qwen3.5:4b-q4_K_M',5.5),
 ('balanced','ollama','qwen3.5:2b',4.0),
 ('balanced','openvino','qwen2.5-1.5b-int4',3.5),
 ('fast','openvino','qwen2-0.5b-fp16',3.0),
]

def api(path, body=None):
    req=urllib.request.Request(URL+path, data=None if body is None else json.dumps(body).encode(), headers={'Content-Type':'application/json'})
    with urllib.request.urlopen(req,timeout=180) as r:
        return json.load(r)

def installed():
    try:
        return {m['name'] for m in api('/api/tags')['models']}
    except (OSError, ValueError, KeyError):
        return set()

def choose(mode, resources, tags):
    ram=resources['ram_gib']; cpu=resources['cpu_percent']; gpu=resources['gpu_percent']
    order={'fast':['fast','balanced','smart'],'balanced':['balanced','smart','fast'],'smart':['smart','balanced','fast']}[mode]
    for tier in order:
        candidates=[m for m in MODELS if m[0]==tier]
        # Prefer GPU for balanced tasks when its utilization is known to be low.
        if gpu is not None and gpu<75:
            candidates.sort(key=lambda m:m[1]!='openvino')
        for _,engine,name,minimum in candidates:
            if ram<minimum: continue
            if engine=='ollama' and name in tags and cpu<85:
                yield engine,name,'CPU'
            elif engine=='openvino' and (ROOT/'models'/name/'openvino_model.xml').exists():
                if gpu is None or gpu<75: yield engine,name,'GPU'
                if cpu<85: yield engine,name,'CPU'

def classify(prompt):
    if re.fullmatch(r'\s*(hi|hello|hey|thanks|thank you|good morning|good night)[!.?\s]*',prompt,re.I): return 'fast'
    if re.search(r'\b(code|debug|architect|design|reason|analy[sz]e|security|implement|solve|compare|python|aws)\b',prompt,re.I) or len(prompt)>250: return 'smart'
    return 'balanced'

def generate(engine,name,device,prompt,tokens):
    if engine=='ollama':
        result=api('/api/generate',{'model':name,'prompt':prompt,'stream':False,'think':False,'keep_alive':0,'options':{'num_ctx':2048,'num_predict':tokens,'temperature':0.2}})
        return result['response'],result.get('eval_count',0),result.get('eval_duration',0)/1e9
    import openvino_genai as genai
    pipe=genai.LLMPipeline(str(ROOT/'models'/name),device,PERFORMANCE_HINT='LATENCY',INFERENCE_PRECISION_HINT='f16' if device=='GPU' else 'f32')
    result=pipe.generate([prompt],max_new_tokens=tokens,do_sample=False)
    metrics=result.perf_metrics
    count=metrics.get_num_generated_tokens(); speed=metrics.get_throughput().mean
    return result.texts[0],count,count/speed if speed else 0

def log(mode,engine,name,device,resources,elapsed,count,duration,status):
    folder=ROOT/'data'; folder.mkdir(exist_ok=True)
    with sqlite3.connect(folder/'router.db') as db:
        db.execute('CREATE TABLE IF NOT EXISTS inference_runs (id INTEGER PRIMARY KEY, created_at TEXT DEFAULT CURRENT_TIMESTAMP, mode TEXT, engine TEXT, model TEXT, device TEXT, resources TEXT, elapsed REAL, tokens INTEGER, tokens_per_second REAL, status TEXT)')
        db.execute('INSERT INTO inference_runs(mode,engine,model,device,resources,elapsed,tokens,tokens_per_second,status) VALUES (?,?,?,?,?,?,?,?,?)',(mode,engine,name,device,json.dumps(resources),elapsed,count,count/duration if duration else None,status))

def main():
    p=argparse.ArgumentParser(); p.add_argument('prompt',nargs='?'); p.add_argument('--mode',choices=['auto','fast','balanced','smart'],default='auto'); p.add_argument('--tokens',type=int,default=256); a=p.parse_args()
    if not 1<=a.tokens<=512: p.error('--tokens must be 1–512')
    prompt=a.prompt or input('You: ')
    if not prompt.strip() or len(prompt)>4000: p.error('Prompt must contain 1–4000 characters')
    mode=classify(prompt) if a.mode=='auto' else a.mode
    tags=installed(); resources=snapshot(); print('Resources:',json.dumps(resources),flush=True)
    for engine,name,device in choose(mode,resources,tags):
        start=time.monotonic()
        print(f'Routing: {mode} -> {engine}/{name} ({device})',flush=True)
        try:
            answer,count,duration=generate(engine,name,device,prompt,a.tokens)
        except Exception as exc:
            print(f'Inference failed: {exc}',flush=True)
            log(mode,engine,name,device,resources,time.monotonic()-start,0,0,'failed')
            # Do not load another model after an ambiguous Ollama timeout.
            if engine=='ollama': return 1
            continue
        elapsed=time.monotonic()-start
        log(mode,engine,name,device,resources,elapsed,count,duration,'ok')
        print(f'\nJARVIS: {answer}\n\nTokens: {count} | Speed: {count/duration if duration else 0:.2f} tok/s | Total: {elapsed:.2f}s')
        return 0
    print('No eligible model. Free RAM or reduce CPU/GPU load, then retry.'); return 1

if __name__=='__main__':
    raise SystemExit(main())
