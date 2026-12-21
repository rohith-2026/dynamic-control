"""Load the reviewed OpenJarvis checkout without changing inference environments."""
import os
import hashlib
from functools import lru_cache
from types import ModuleType
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ADDONS = ROOT / 'data' / 'perception-runtime'
if ADDONS.is_dir() and str(ADDONS) not in sys.path:
    sys.path.append(str(ADDONS))
UPSTREAM = ROOT / 'core' / 'openjarvis'


PINS={
    'mem0/mem0/memory/storage.py':'D0F8E65F817A591684C27F0C63C4456CD03BF658380D242F1F7A24EABE46ADBD',
    'UFO/ufo/automator/ui_control/control_filter.py':'5B42EB5276E733376944F513756D6CC1617FD7BB04639FED6174CB03D6A24DAC',
    'Windows-MCP/src/windows_mcp/tree/budget.py':'4BFEC47E9D0EDC38CFF01C54F296DAF320B3C7E931574712AE75784257A0D8AE',
    'open-interpreter/codex-rs/skills/src/assets/samples/review-agent/SKILL.md':'BB46315F6BC4B7051C05F807D19B1689B20418AC6C42590406D805C10FA2FD1A'
}


@lru_cache(maxsize=4)
def component(path):
    source=(ROOT/'references'/path).read_bytes()
    if hashlib.sha256(source).hexdigest().upper()!=PINS[path]:
        raise ValueError('Reference revision changed')
    if path.endswith('.md'):return source.decode('utf-8').replace('\r','')
    module=ModuleType('jarvis_'+path.split('/')[0])
    exec(compile(source,path,'exec'),vars(module))
    return module


def bootstrap():
    source = UPSTREAM / 'src'
    if not (source / 'openjarvis' / '__init__.py').is_file():
        raise RuntimeError('OpenJarvis checkout missing; see docs/BACKEND.md')
    if str(source) not in sys.path:
        sys.path.insert(0, str(source))
    # Keep framework state in this project, separate from the upstream checkout.
    os.environ['OPENJARVIS_HOME'] = str(ROOT / 'config' / 'openjarvis')
    os.environ['DO_NOT_TRACK'] = '1'
    os.environ['ANONYMIZED_TELEMETRY'] = 'false'


def revision():
    import subprocess
    result = subprocess.run(['git', '-C', str(UPSTREAM), 'rev-parse', 'HEAD'],
                            capture_output=True, text=True, timeout=5)
    return result.stdout.strip() if result.returncode == 0 else None
