$ErrorActionPreference = 'Stop'
$repoRoot = Split-Path -Parent $PSScriptRoot
& "$PSScriptRoot\venv\Scripts\python.exe" -m uvicorn backend.app.main:app --app-dir $repoRoot --reload --reload-dir "$PSScriptRoot\app" --reload-dir "$repoRoot\rag"
