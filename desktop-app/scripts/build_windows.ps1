$ErrorActionPreference = "Stop"
Set-Location (Join-Path $PSScriptRoot "..")
if (Test-Path ".venv\Scripts\Activate.ps1") {
    . .\.venv\Scripts\Activate.ps1
}
python -m PyInstaller --noconfirm --clean --windowed `
    --name "DeLaBuenaCatalogos" `
    --add-data "assets;assets" `
    run_app.py
