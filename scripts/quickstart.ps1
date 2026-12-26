# Run from a regular Windows PowerShell session with Git, Python 3.11 and npm.
[CmdletBinding()]
param([switch]$SkipLaunch)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$revision = '69f66a83fa9dd2b2bc5f6f417fe0ed50fa9a82c0'
$origin = 'https://github.com/open-jarvis/OpenJarvis.git'

function Invoke-JarvisStep {
    param([string]$Program, [string[]]$Arguments)
    & $Program @Arguments
    if ($LASTEXITCODE -ne 0) { throw "$Program failed with exit code $LASTEXITCODE. Review the output above." }
}

Push-Location (Split-Path -Parent $PSScriptRoot)
try {
    foreach ($tool in 'git.exe', 'node.exe', 'npm.cmd') {
        if (-not (Get-Command $tool -ErrorAction SilentlyContinue)) {
            throw "Missing $tool. See the Windows setup section of README.md."
        }
    }
    foreach ($file in 'requirements-backend.txt', 'frontend/package-lock.json', 'scripts/setup.ps1', 'scripts/open.ps1') {
        if (-not (Test-Path -LiteralPath $file -PathType Leaf)) { throw "Missing $file. Check this checkout." }
    }
    $python = '.\.venv\Scripts\python.exe'
    if (-not (Test-Path -LiteralPath $python -PathType Leaf)) {
        if (Test-Path -LiteralPath '.venv') { throw 'The existing .venv is incomplete. Inspect it before retrying.' }
        if (-not (Get-Command py.exe -ErrorAction SilentlyContinue)) { throw 'Install Python 3.11 with the Windows Python launcher.' }
        Invoke-JarvisStep 'py.exe' @('-3.11', '-m', 'venv', '.venv')
    }
    Invoke-JarvisStep $python @('-c', 'import sys; sys.exit(0 if sys.version_info[:2] == (3, 11) else "Use a Python 3.11 virtual environment.")')

    $core = 'core/openjarvis'
    if (-not (Test-Path -LiteralPath $core)) {
        Invoke-JarvisStep 'git.exe' @('clone', '--no-checkout', $origin, $core)
        Invoke-JarvisStep 'git.exe' @('-C', $core, 'checkout', '--detach', $revision)
    }
    if (-not (Test-Path -LiteralPath "$core/.git")) { throw 'Existing OpenJarvis directory is not a checkout. Inspect it before retrying.' }
    $actual = Invoke-JarvisStep 'git.exe' @('-C', $core, 'rev-parse', 'HEAD')
    if ($actual -ne $revision) { throw "Existing OpenJarvis revision differs from $revision. No checkout changes were made." }
    $dirty = Invoke-JarvisStep 'git.exe' @('-C', $core, 'status', '--porcelain')
    if ($dirty) { throw 'The OpenJarvis checkout contains local changes. Inspect them before running setup.' }

    & .\scripts\setup.ps1
    if ($LASTEXITCODE -ne 0) { throw 'Backend diagnostics failed. Review the output above.' }
    Invoke-JarvisStep 'npm.cmd' @('--prefix', 'frontend', 'ci')
    Invoke-JarvisStep 'npm.cmd' @('--prefix', 'frontend', 'run', 'build')
    if (-not $SkipLaunch) {
        & .\scripts\open.ps1
        if ($LASTEXITCODE -ne 0) { throw 'Launch failed. Review the output above.' }
    }
} finally {
    Pop-Location
}
