"""Inventory backed by the existing router profiles, without loading any models."""
import os
import sqlite3

from .adaptive_ram import PROFILES, PROVIDERS, configured_model
from .local_model_catalog import models as catalog_models
from .model_router import ROOT, api, verified_nvidia, credential, KIMI_MODEL


def inventory():
    installed = {}
    ollama_health = 'unreachable'
    try:
        installed = {m['name']: m for m in api('/api/tags').get('models', [])}
        ollama_health = 'reachable'
    except (OSError, ValueError, KeyError):
        pass
    rows = []
    try:
        import psutil
        available_ram = psutil.virtual_memory().available / 1024**3
    except Exception:
        available_ram = None
    for engine, model, device, minimum_ram, context, threads, cap in PROFILES:
        details = installed.get(model, {}).get('details', {})
        present = model in installed if engine == 'ollama' else (
            (ROOT / 'models' / model / 'openvino_model.xml').is_file() if engine == 'openvino' else None
        )
        minimum_available = minimum_ram
        rows.append(dict(
            id=f'{engine}/{model}', engine=engine, model=model, device=device,
            installed=present, minimum_available_gib=minimum_available,
            memory_requirement_kind='router profile threshold, not measured model size',
            context_capacity=context or None, output_cap=cap,
            parameter_count=details.get('parameter_size'), quantization=details.get('quantization_level'),
            enabled=(bool(present and available_ram is not None and available_ram >= minimum_available)
                     if engine != 'airllm' else os.getenv('ENABLE_AIRLLM','false').lower() == 'true'
                     and available_ram is not None and available_ram>=minimum_available),
            catalog_entry=False,
            actual_size_bytes=installed.get(model, {}).get('size') if engine == 'ollama' else None,
            provider_health=ollama_health if engine == 'ollama' else 'not probed',
        ))
    existing = {row['id'] for row in rows}
    for row in catalog_models():
        if row['id'] in existing:
            next(item for item in rows if item['id'] == row['id'])['catalog_entry'] = True
            continue
        row['catalog_entry'] = True
        row['installed'] = row['model'] in installed
        row['enabled'] = bool(row['installed'] and available_ram is not None
                              and available_ram >= row['minimum_available_gib'])
        row['provider_health'] = ollama_health
        row['actual_size_bytes'] = installed.get(row['model'],{}).get('size')
        if row['actual_size_bytes']:
            # Use actual downloaded weight size plus 1.5 GiB runtime/context headroom.
            row['minimum_available_gib'] = round(row['actual_size_bytes']/1024**3+1.5,1)
            row['memory_requirement_kind'] = 'installed weight bytes + 1.5 GiB provisional runtime headroom'
            row['enabled'] = bool(available_ram is not None and available_ram >= row['minimum_available_gib'])
        rows.append(row)
    known={row['id'] for row in rows}
    for name,meta in installed.items():
        if 'ollama/'+name in known or name=='nomic-embed-text:latest':continue
        floor=round(meta.get('size',0)/1024**3+1.5,1)
        rows.append(dict(id='ollama/'+name,engine='ollama',model=name,device='CPU',installed=True,
                         minimum_available_gib=floor,enabled=available_ram is not None and available_ram>=floor,
                         actual_size_bytes=meta.get('size'),provider_health=ollama_health,context_capacity=None,
                         quantization=meta.get('details',{}).get('quantization_level')))
    embedding_model='nomic-embed-text:latest'
    embedding_meta=installed.get(embedding_model)
    if embedding_meta and f'ollama/{embedding_model}' not in existing:
        embedding_floor=round(embedding_meta.get('size',0)/1024**3+0.5,1)
        rows.append(dict(id=f'ollama/{embedding_model}',engine='ollama',model=embedding_model,
            device='CPU',installed=True,enabled=bool(available_ram is not None and available_ram>=embedding_floor),
            configured=True,role='embedding',minimum_available_gib=embedding_floor,
            memory_requirement_kind='installed embedding weights + 0.5 GiB provisional runtime headroom',
            actual_size_bytes=embedding_meta.get('size'),parameter_count=embedding_meta.get('details',{}).get('parameter_size'),
            quantization=embedding_meta.get('details',{}).get('quantization_level'),context_capacity=2048,
            provider_health=ollama_health))
    for provider in PROVIDERS:
        model = configured_model(provider)
        rows.append(dict(
            id=f'{provider}/{model}', engine=provider, model=model or None, device='cloud',
            configured=bool(model and credential(provider)),
            enabled=os.getenv('ENABLE_CLOUD','false').lower() == 'true',
            provider_health='not probed', context_capacity=None, parameter_count=None,
            quantization=None, quota=None,
        ))
    if not any(row['id']==KIMI_MODEL for row in rows):
        rows.append(dict(id=KIMI_MODEL,engine='nvidia',model=KIMI_MODEL.split('/',1)[1],device='cloud',
                         configured=bool(credential('nvidia')),enabled=os.getenv('ENABLE_CLOUD','').lower()=='true',
                         provider_health='not probed',modalities=['text'],context_capacity=None,
                         parameter_count=None,quantization=None,quota=None))
    images=verified_nvidia('image')
    for model in verified_nvidia('text'):
        existing=next((r for r in rows if r['id']=='nvidia/'+model),None)
        if not existing:
            existing=dict(id='nvidia/'+model, engine='nvidia', model=model, device='cloud',
                          configured=bool(credential('nvidia')), enabled=os.getenv('ENABLE_CLOUD','').lower()=='true',
                          context_capacity=None, parameter_count=None, quantization=None, quota=None)
            rows.append(existing)
        existing['provider_health']='probe passed'
        existing['modalities']=['text','image'] if model in images else ['text']
    return rows


def recent_runs(limit=25):
    """Read only recorded measurements; never manufacture unavailable token metrics."""
    limit = max(1, min(int(limit), 100))
    path = ROOT / 'data' / 'router.db'
    if not path.exists():
        return []
    db = sqlite3.connect(path.as_uri() + '?mode=ro', uri=True)
    db.row_factory = sqlite3.Row
    try:
        return [dict(r) for r in db.execute(
            'SELECT id,created_at,mode,engine,model,device,elapsed,tokens,tokens_per_second,status '
            'FROM inference_runs ORDER BY id DESC LIMIT ?', (limit,))]
    finally:
        db.close()
