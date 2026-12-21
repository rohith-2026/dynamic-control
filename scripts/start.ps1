param([switch]$Background)
$ErrorActionPreference = 'Stop'
$JarvisRoot = Split-Path -Parent $PSScriptRoot
$JarvisPython = Join-Path $JarvisRoot '.venv\Scripts\python.exe'
if ($Background) {
    $JarvisProcess = Start-Process -FilePath $JarvisPython -ArgumentList '-m','bridge.cli','serve' -WorkingDirectory $JarvisRoot -WindowStyle Hidden -PassThru
    Write-Output "JARVIS backend launch requested (PID $($JarvisProcess.Id)). Run scripts/status.ps1 to verify readiness."
} else {
    Push-Location $JarvisRoot
    try { & $JarvisPython -m bridge.cli serve } finally { Pop-Location }
}
