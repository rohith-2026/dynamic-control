$ErrorActionPreference = 'Stop'
$JarvisRoot = Split-Path -Parent $PSScriptRoot
Push-Location $JarvisRoot
try { & (Join-Path $JarvisRoot '.venv\Scripts\python.exe') -m bridge.cli diagnostics } finally { Pop-Location }
