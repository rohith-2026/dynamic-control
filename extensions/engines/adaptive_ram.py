"""Installed-model selection; thresholds include provisional system headroom."""
import os

PROVIDERS=('gemini','nvidia','openrouter')
OPENROUTER_ENDPOINT='https://openrouter.ai/api/v1'
OPENROUTER_PRICES={'prompt':0,'completion':0,'request':0,'image':0}


def openrouter_base_url():
    """Fail closed on a conflicting billing policy or an untrusted credential destination."""
    url=os.getenv('OPENROUTER_BASE_URL',OPENROUTER_ENDPOINT).strip().rstrip('/')
    if (url!=OPENROUTER_ENDPOINT or os.getenv('OPENROUTER_FREE_ONLY','true').strip().lower()!='true'
        or os.getenv('OPENROUTER_ALLOW_PAID','false').strip().lower()!='false'):
        return None
    return url


def configured_model(provider):
    if provider=='openrouter':
        if not openrouter_base_url():return ''
        name=os.getenv('OPENROUTER_MODEL','openrouter/free')
        return name if name.endswith(':free') or name=='openrouter/free' else 'openrouter/free'
    return os.getenv(provider.upper()+'_MODEL','')

# engine, model, device, minimum available GiB, context, threads, output cap
PROFILES = [
 ('ollama','qwen3.5:4b-q4_K_M','CPU',5.5,2048,2,512),
 ('ollama','jarvis-reasoning:latest','CPU',4.0,2048,2,512),
 ('ollama','qwen3.5:2b','CPU',4.0,2048,2,512),
 ('ollama','jarvis-coder:latest','CPU',3.0,2048,2,512),
 ('openvino','qwen2.5-1.5b-int4','GPU',3.0,0,0,256),
 ('openvino','qwen2-0.5b-fp16','GPU',3.0,0,0,128),
 ('openvino','qwen2-0.5b-fp16','CPU',3.5,0,0,128),
 ('ollama','qwen2.5:0.5b','CPU',1.75,512,1,128),
 ('ollama','smollm2:360m','CPU',1.5,512,1,96),
 ('ollama','jarvis-nano:latest','CPU',1.0,512,1,64),
 ('ollama','smollm2:135m','CPU',1.0,512,1,64),
 ('airllm','Qwen/Qwen2.5-0.5B-Instruct','CPU',3.5,0,1,32),
]

def candidates(mode, private):
    rows = list(PROFILES)
    if mode == 'coding':
        rows.sort(key=lambda p: p[1] != 'jarvis-coder:latest')
    elif mode == 'fast':
        rows.sort(key=lambda p: 0 if p[0]=='openvino' and p[2]=='GPU' else 1 if 'nano' in p[1] or '135m' in p[1] else 2)
    if private and mode in ('fast','balanced'):
        # Avoid a GPU counter probe and large model startup for short local turns.
        order_local=('qwen2.5:0.5b','jarvis-nano:latest') if mode=='fast' else ('qwen3.5:2b','qwen2.5:0.5b','jarvis-nano:latest')
        rows.sort(key=lambda p:order_local.index(p[1]) if p[1] in order_local else len(order_local))
    local = [p[:4] for p in rows if p[0]!='airllm' or os.getenv('ENABLE_AIRLLM','false').lower()=='true']
    # Keep limited OpenRouter requests for coding and advanced reasoning.
    order=('nvidia','gemini','openrouter') if mode in ('coding','smart') else ('gemini','nvidia')
    cloud = [(e,configured_model(e),'cloud',0) for e in order]
    if private or os.getenv('ENABLE_CLOUD','false').lower()!='true': cloud=[]
    return cloud+local

def options(model, tokens):
    p=next(p for p in PROFILES if p[0]=='ollama' and p[1]==model)
    return dict(num_thread=p[5],num_gpu=0,num_ctx=p[4],num_predict=min(tokens,p[6]))
