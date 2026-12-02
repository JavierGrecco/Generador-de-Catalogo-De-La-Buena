# Aplicación de escritorio De La Buena

## Alcance

Aplicación local, sin web ni servidor, para De La Buena. macOS es el primer destino; Windows queda contemplado mediante scripts y CI. La identidad predeterminada (nombre, eslogan, contactos y colores) corresponde al negocio.

## Reconstruir el código fuente desde GitHub

El archivo comprimido se publica como 9 fragmentos de texto en `releases/source-v0.3.0/`. Descargá todos los archivos `DeLaBuenaCatalogos-Desktop-src-0.3.0.part-00.b64` hasta `part-08.b64` sin editarlos.

### macOS

Desde Terminal:

```bash
mkdir -p ~/DeLaBuenaCatalogos
cd ~/DeLaBuenaCatalogos
BASE="https://raw.githubusercontent.com/JavierGrecco/Generador-de-Catalogo-De-La-Buena/feature/desktop-app-macos-windows/releases/source-v0.3.0"
: > source.b64
for n in 00 01 02 03 04 05 06 07 08; do
  curl -fsSL "$BASE/DeLaBuenaCatalogos-Desktop-src-0.3.0.part-$n.b64" >> source.b64
done
base64 -D -i source.b64 -o DeLaBuenaCatalogos-Desktop-src-0.3.0.tar.zst
echo "c483aa6a0c335c359bacb43e6af1160a51ec7edda8e1c504cc909e29a7edd165  DeLaBuenaCatalogos-Desktop-src-0.3.0.tar.zst" | shasum -a 256 -c
tar --zstd -xf DeLaBuenaCatalogos-Desktop-src-0.3.0.tar.zst
```

Luego ejecutar:

```bash
cd ~/DeLaBuenaCatalogos
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e '.[dev]'
python -m catalogos_app
```

También está disponible `scripts/run_mac.sh` para preparar el entorno y abrir la app. Se requiere Python 3.11+ y Tkinter disponible.

Para compilar localmente una app macOS:

```bash
chmod +x scripts/build_mac.sh
./scripts/build_mac.sh
```

La app generada aún no está firmada ni notarizada.

### Windows

En PowerShell, desde una carpeta de trabajo:

```powershell
$base = "https://raw.githubusercontent.com/JavierGrecco/Generador-de-Catalogo-De-La-Buena/feature/desktop-app-macos-windows/releases/source-v0.3.0"
$parts = foreach ($n in 0..8) {
    $id = $n.ToString("00")
    (Invoke-WebRequest "$base/DeLaBuenaCatalogos-Desktop-src-0.3.0.part-$id.b64").Content.Trim()
}
$encoded = $parts -join ""
[IO.File]::WriteAllBytes("DeLaBuenaCatalogos-Desktop-src-0.3.0.tar.zst", [Convert]::FromBase64String($encoded))
```

Verificá el SHA-256 esperado (arriba) y extraé el TAR.ZST con una versión actual de 7-Zip con soporte Zstandard. Luego, en PowerShell:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
python -m catalogos_app
```

Para construir el ejecutable:

```powershell
.\scripts\build_windows.ps1
```

Los empaquetados deben ejecutarse en el sistema operativo de destino. Todavía no hay binarios firmados o publicados.

## Uso de la aplicación

1. Elegir un Excel o CSV.
2. Seleccionar la carpeta de fotos; por defecto se usa `assets/Fotos`.
3. Revisar errores y advertencias.
4. Elegir perfil Público o Comercios.
5. Seleccionar formato vertical y/o horizontal.
6. Generar y previsualizar los documentos.
7. Abrir la carpeta de salida.

Columnas obligatorias: `PRODUCTOS`, `CATEGORIA`, `PRECIO VTA SUGERIDO`.

Columnas opcionales: `SKU`, `MARCAS`, `PRECIO COMERCIO`/`PRECIO MAYORISTA`, `PRECIO NEGOCIO`, `GANANCIA`, `TAMAÑO`, `PRESENTACION`, `IMAGEN`, `DESCRIPCION`, `ORGANICO`, `VEGANO`, `SIN TACC`.

El perfil Comercios exige un precio mayorista explícito para cada producto. Costos y márgenes no se publican. Los atributos se muestran solo si están afirmados explícitamente en la planilla; vacío significa pendiente.

## Almacenamiento local

Configuración e historial:
- macOS: `~/Library/Application Support/DeLaBuenaCatalogos/`
- Windows: `%APPDATA%/DeLaBuenaCatalogos/`

Las salidas se organizan en carpetas con timestamp para no sobrescribir catálogos previos.

## Desarrollo y pruebas

```bash
python -m pip install -e '.[dev]'
python -m pytest -q
```

La suite local de v0.3.0 tiene 18 pruebas. Antes de producción, validar los datos reales, el diseño y la construcción nativa en cada sistema operativo.
