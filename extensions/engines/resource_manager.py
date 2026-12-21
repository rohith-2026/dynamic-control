import subprocess
import json
import psutil


def snapshot(*,gpu_needed=True):
    gpu = None
    if not gpu_needed:
        return {'ram_gib':round(psutil.virtual_memory().available/1024**3,2),
                'cpu_percent':psutil.cpu_percent(interval=.12),'gpu_percent':None}
    try:
        command = r"$s=(Get-Counter '\GPU Engine(*)\Utilization Percentage' -ErrorAction Stop).CounterSamples; $s | Where-Object {$_.InstanceName -match 'engtype_(3D|Compute|Compute_0|Compute_1)'} | Group-Object { $_.InstanceName -replace '^pid_\d+_', '' } | ForEach-Object { ($_.Group | Measure-Object CookedValue -Sum).Sum } | Measure-Object -Maximum | Select-Object -ExpandProperty Maximum"
        p = subprocess.run(['powershell.exe','-NoProfile','-NonInteractive','-Command',command],capture_output=True,text=True,timeout=5,check=True)
        gpu = min(100.0,max(0.0,float(p.stdout.strip())))
    except (OSError, ValueError, subprocess.SubprocessError):
        pass
    return {'ram_gib':round(psutil.virtual_memory().available/1024**3,2),'cpu_percent':psutil.cpu_percent(interval=.3),'gpu_percent':gpu}
