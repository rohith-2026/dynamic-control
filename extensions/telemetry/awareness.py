"""Shared low-frequency samples. No window titles, commands, addresses or event text."""
import json
import os
import subprocess
import threading
import time

import psutil

_lock=threading.Lock()
_prior=None
_sample={}
_hardware={}
_next=0

def hardware():
    global _hardware
    script=r"""
    $ErrorActionPreference='SilentlyContinue'
    $gpu=Get-CimInstance Win32_VideoController | Select-Object -First 1
    $engines=Get-CimInstance Win32_PerfFormattedData_GPUPerformanceCounters_GPUEngine
    $memory=Get-CimInstance Win32_PerfFormattedData_GPUPerformanceCounters_GPUAdapterMemory
    $recent=Get-Date
    $failures=Get-WinEvent -FilterHashtable @{LogName='System';Id=7031,7034;StartTime=$recent.AddMinutes(-10)} -MaxEvents 10
    $crashes=Get-WinEvent -FilterHashtable @{LogName='Application';Id=1000,1002;StartTime=$recent.AddMinutes(-10)} -MaxEvents 10
    $health=Get-PhysicalDisk | Select-Object -ExpandProperty HealthStatus
    $devices=Get-CimInstance Win32_PnPEntity | Group-Object PNPClass | Where-Object Name | Select-Object Name,Count
    @{gpu=$gpu.Name;gpu_peak=($engines|Measure-Object UtilizationPercentage -Maximum).Maximum
      vram=($memory|Measure-Object DedicatedUsage -Sum).Sum;storage=@($health);hardware=@($devices)
      crashes=@($crashes|ForEach-Object {$_.Id});service_errors=@($failures|ForEach-Object {$_.Id})
    }|ConvertTo-Json -Depth 4 -Compress
    """
    try:
        proc=subprocess.run(['powershell.exe','-NoProfile','-NonInteractive','-Command',script],
            capture_output=True,timeout=18,creationflags=subprocess.CREATE_NO_WINDOW)
        _hardware=json.loads(proc.stdout.decode('utf-8','replace'))
    except Exception:_hardware={'unavailable':True}


def sample():
    global _sample,_prior,_next
    with _lock:
        now=time.monotonic()
        if _prior and now-_prior[0]<2:return _sample
        if os.name=='nt' and now>=_next and psutil.virtual_memory().available>1024**3:
            _next=now+90
            threading.Thread(target=hardware,daemon=True,name='jarvis-hardware').start()
        net=psutil.net_io_counters()
        network={'link_up':any(v.isup and 'loopback' not in k.lower() for k,v in psutil.net_if_stats().items())}
        if net and _prior and _prior[1]:
            for label,field in [('received','bytes_recv'),('sent','bytes_sent')]:
                delta=getattr(net,field)-getattr(_prior[1],field)
                network[label+'_kib_s']=round(max(0,delta)/1024/(now-_prior[0]),1)
        _prior=now,net
        models=0
        top=[]
        for proc in psutil.process_iter(['name','memory_info']):
            info=proc.info
            if not info['memory_info'] or not info['name']:continue
            mib=round(info['memory_info'].rss/1048576,1)
            if info['name'].lower().startswith(('ollama','llama-server')):models+=mib
            top.append((mib,info['name']))
        _sample={'network':network,'ollama_rss_mib':round(models,1),'process_count':len(top),
                 'largest_processes':sorted(top,reverse=True)[:3],'windows':_hardware}
        return _sample


def alerts(data):
    result=[]
    if data['ram']['utilization_percent']>=90:
        biggest=data['largest_processes']
        detail=f" Largest process: {biggest[0][1]} ({biggest[0][0]} MiB)." if biggest else ''
        result.append('Memory above 90%. Review unused apps.'+detail)
    if data['cpu']['utilization_percent']>=90:result.append('High CPU sample. Check Task Manager if sustained.')
    if data['disk']['free_gib']<5:result.append('Less than 5 GiB free. Review storage usage.')
    if not data['network']['link_up']:result.append('No active network adapter detected. Check Wi-Fi or Ethernet.')
    if data['windows'].get('crashes'):result.append('Recent application error or hang. Review the Application event log.')
    if data['windows'].get('service_errors'):result.append('Recent unexpected service exit. Review the System event log.')
    return result
