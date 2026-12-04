$ErrorActionPreference = "Stop"
Set-Location (Join-Path $PSScriptRoot "..")

if (Test-Path ".venv\Scripts\Activate.ps1") {
    . .\.venv\Scripts\Activate.ps1
}

python -c "from PIL import Image; Image.open('assets/brand/delabuena-logo.jpg').save('assets/brand/delabuena.ico', format='ICO', sizes=[(16,16),(24,24),(32,32),(48,48),(64,64),(128,128),(256,256)])"

python -m PyInstaller --noconfirm --clean --windowed `
    --icon "assets\brand\delabuena.ico" `
    --name "DeLaBuenaCatalogos" `
    --version-file "packaging\windows_version_info.txt" `
    --add-data "assets;assets" `
    run_app.py

$OutputDir = "dist\DeLaBuenaCatalogos"
$Readme = "packaging\LEEME-Windows.txt"
$ZipPath = "dist\DeLaBuenaCatalogos-Windows-x64.zip"

if (-not (Test-Path (Join-Path $OutputDir "DeLaBuenaCatalogos.exe") -PathType Leaf)) {
    throw "PyInstaller no genero DeLaBuenaCatalogos.exe."
}
if (-not (Test-Path (Join-Path $OutputDir "_internal") -PathType Container)) {
    throw "Falta la carpeta _internal de dependencias de PyInstaller."
}

Copy-Item $Readme (Join-Path $OutputDir "LEEME.txt") -Force
if (Test-Path $ZipPath) {
    Remove-Item $ZipPath -Force
}
Compress-Archive -Path $OutputDir -DestinationPath $ZipPath -CompressionLevel Optimal -Force
if (-not (Test-Path $ZipPath -PathType Leaf)) {
    throw "No se pudo crear el paquete ZIP de Windows."
}
