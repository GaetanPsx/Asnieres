$ErrorActionPreference = 'Stop'
$repoRoot = Split-Path -Parent $PSScriptRoot
$previousPythonPath = $env:PYTHONPATH
try {
    $env:PYTHONPATH = "$repoRoot$([IO.Path]::PathSeparator)$previousPythonPath"
    & "$PSScriptRoot\venv\Scripts\python.exe" -m uvicorn app.main:app --app-dir $PSScriptRoot --reload --reload-dir $PSScriptRoot --reload-dir "$repoRoot\rag"
} finally {
    $env:PYTHONPATH = $previousPythonPath
}
