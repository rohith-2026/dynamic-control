"""Low-cost current measurements. Unsupported hardware metrics remain None."""
import os
import platform
import time

import psutil
from .awareness import sample, alerts


def collect():
    memory = psutil.virtual_memory()
    process = psutil.Process()
    tree_rss = process.memory_info().rss
    children = process.children(recursive=True)
    for child in children:
        try: tree_rss += child.memory_info().rss
        except (psutil.NoSuchProcess, psutil.AccessDenied): pass
    frequency = psutil.cpu_freq()
    disk = psutil.disk_usage(os.path.abspath(os.sep))
    battery = psutil.sensors_battery()
    gib = 1024**3
    available = memory.available / gib
    profile = 'critical' if available < 1 else 'low' if available < 3 else 'balanced' if available < 6 else 'high'
    extra=sample()
    hw=extra['windows']
    data={
        **extra,
        'sampled_at':time.time(),
        'cpu': {'name':platform.processor() or None, 'logical_cores':psutil.cpu_count(),
                'physical_cores':psutil.cpu_count(logical=False),'utilization_percent':psutil.cpu_percent(interval=.1),
                'frequency_mhz':frequency.current if frequency else None,'temperature_c':None},
        'ram': {'total_gib':memory.total/gib,'available_gib':available,'used_gib':memory.used/gib,
                'utilization_percent':memory.percent,'jarvis_tree_mib':tree_rss/1024**2},
        'gpu': {'name':hw.get('gpu'),'utilization_percent':hw.get('gpu_peak'),'temperature_c':None,'dedicated_memory_gib':hw['vram']/gib if hw.get('vram') is not None else None},
        'disk': {'total_gib':disk.total/gib,'free_gib':disk.free/gib},
        'battery': {'percent':battery.percent,'charging':battery.power_plugged} if battery else None,
        'uptime_seconds':time.time()-psutil.boot_time(), 'profile':profile,
        'managed_child_processes':len(children),
    }
    data['alerts']=alerts(data)
    return data
