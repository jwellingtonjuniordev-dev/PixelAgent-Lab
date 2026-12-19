$ErrorActionPreference = "Stop"
Set-Location (Resolve-Path (Join-Path $PSScriptRoot ".."))
if (-not (Test-Path ".venv\Scripts\python.exe")) {
    throw "Ambiente não encontrado. Executa primeiro scripts/INICIAR_API_WINDOWS.ps1"
}
& ".venv\Scripts\python.exe" -m services.worker.worker
