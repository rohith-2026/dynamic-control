"""Read-only resource baseline. Does not invoke inference or change router history."""
import json
import sys
import time
from pathlib import Path

import psutil

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from extensions.engines.resource_manager import snapshot


def main():
    process = psutil.Process()
    start = time.perf_counter()
    resources = snapshot()
    print(json.dumps({
        'sampled_at_unix': time.time(),
        'collector_seconds': round(time.perf_counter() - start, 3),
        'collector_rss_mib': round(process.memory_info().rss / 1024**2, 2),
        'physical_cores': psutil.cpu_count(logical=False),
        'logical_cores': psutil.cpu_count(),
        'total_ram_gib': round(psutil.virtual_memory().total / 1024**3, 2),
        'resources': resources,
        'scope': 'One collector sample only; not an inference or complete-application benchmark',
    }, indent=2))


if __name__ == '__main__':
    main()
