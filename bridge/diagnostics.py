import importlib.util

from bridge.runtime import ROOT, revision
from extensions.engines.model_registry import inventory
from extensions.telemetry.system import collect


def diagnostics():
    return {'openjarvis_revision':revision(),
            'inference_python_exists':(ROOT/'.venv/Scripts/python.exe').is_file(),
            'airllm_python_exists':(ROOT/'.venv-airllm/Scripts/python.exe').is_file(),
            'dependencies':{name:importlib.util.find_spec(name) is not None for name in ('fastapi','uvicorn','psutil','pydantic')},
            'models':inventory(),'resources':collect(),
            'limitations':['UI deferred','Token-level inference streaming unavailable',
                            'Only allowlisted read-only tools are enabled']}
