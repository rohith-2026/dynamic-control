"""Patch the user's existing router, preserving their working NVIDIA adapter."""
from pathlib import Path
import ast, shutil
root=Path(__file__).resolve().parent
p=root/'extensions/engines/model_router.py'
s=p.read_text(encoding='utf-8-sig')
if 'from adaptive_ram import' in s:
    raise SystemExit('Adaptive patch already installed')
start=s.index('def candidates('); end=s.index('def local_run(',start)
s=s[:start]+'from adaptive_ram import candidates, options\n\n'+s[end:]
old="'options':{'num_thread':2,'num_gpu':0,'num_ctx':2048,'num_predict':t}"
assert old in s, 'Unexpected Ollama adapter; no changes made'
s=s.replace(old,"'options':options(n,t)",1)
old="if resources['ram_gib']<ram: continue"
assert old in s
s=s.replace(old,"if resources['ram_gib']<ram:\n                    print(f'{e}/{n}: skipped (RAM {resources[\"ram_gib\"]:.2f} GiB; needs {ram:.2f})',file=sys.stderr)\n                    continue",1)
old="if d=='CPU' and resources['cpu_percent']>=50: continue"
assert old in s
s=s.replace(old,"if d=='CPU' and resources['cpu_percent']>=50:\n                    print(f'{e}/{n}: skipped (CPU busy)',file=sys.stderr)\n                    continue",1)
old="if e=='ollama' and n not in {m['name'] for m in api('/api/tags')['models']}: continue"
assert old in s
s=s.replace(old,"if e=='ollama' and n not in {m['name'] for m in api('/api/tags')['models']}:\n                        print(f'{e}/{n}: skipped (not installed)',file=sys.stderr)\n                        continue",1)
ast.parse(s)
backup=p.with_name('model_router.pre-adaptive.py')
if backup.exists(): raise SystemExit('Backup already exists; inspect before retrying')
shutil.copy2(p,backup)
tmp=p.with_suffix('.tmp'); tmp.write_text(s,encoding='utf-8'); tmp.replace(p)
print('Adaptive router installed. Backup:',backup)
