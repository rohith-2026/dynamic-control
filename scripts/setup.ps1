$ErrorActionPreference = 'Stop'
$JarvisRoot = Split-Path -Parent $PSScriptRoot
Push-Location $JarvisRoot
try {
    if (-not (Test-Path -LiteralPath 'core/openjarvis/src/openjarvis/__init__.py')) {
        throw 'OpenJarvis checkout missing. Follow docs/BACKEND.md before setup.'
    }
    & (Join-Path $JarvisRoot '.venv\Scripts\python.exe') -m pip install -r requirements-backend.txt
    if ($LASTEXITCODE -ne 0) { throw 'Backend dependency installation failed' }
    & (Join-Path $JarvisRoot '.venv\Scripts\python.exe') -m bridge.cli diagnostics
} finally { Pop-Location }
