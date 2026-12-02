# Aplicación de escritorio De La Buena

## Alcance

Aplicación local, sin web ni servidor, para De La Buena. macOS es el primer destino; Windows está contemplado mediante scripts y CI. Nombre, eslogan, contactos y colores predeterminados corresponden al negocio.

## Reconstruir el código fuente desde GitHub

El TAR.ZST está dividido en 11 fragmentos Base64 en `releases/source-v0.3.0/`. Descargá todos, en este orden, sin editarlos:

`part-00.b64, part-01a.b64, part-01b.b64, part-02.b64, part-03.b64, part-04.b64, part-05.b64, part-06a.b64, part-06b.b64, part-07.b64, part-08.b64`

### macOS

Desde Terminal:

```bash
mkdir -p ~/DeLaBuenaCatalogos
cd ~/DeLaBuenaCatalogos
BASE="https://raw.githubusercontent.com/JavierGrecco/Generador-de-Catalogo-De-La-Buena/feature/desktop-app-macos-windows/releases/source-v0.3.0"
: > source.b64
for n in 00 01a 01b 02 03 04 05 06a 06b 07 08; do
  curl -fsSL "$BASE/DeLaBuenaCatalogos-Desktop-src-0.3.0.part-$n.b64" >> source.b64
done
base64 -D -i source.b64 -o DeLaBuenaCatalogos-Desktop-src-0.3.0.tar.zst
echo "c483aa6a0c335c359bacb43e6af1160a51ec7edda8e1c504cc909e29a7edd165  DeLaBuenaCatalogos-Desktop-src-0.3.0.tar.zst" | shasum -a 256 -c
tar --zstd -xf DeLaBuenaCatalogos-Desktop-src-0.3.0.tar.zst
```

Luego, en la misma carpeta:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e '.[dev]'
python -m catalogos_app
```

También está disponible `scripts/run_mac.sh`. Requiere Python 3.11+ y Tkinter. Para compilar:

```bash
chmod +x scripts/build_mac.sh
./scripts/build_mac.sh
```

La app aún no está firmada ni notarizada.

### Windows

En PowerShell:

```powershell
$base = "https://raw.githubusercontent.com/JavierGrecco/Generador-de-Catalogo-De-La-Buena/feature/desktop-app-macos-windows/releases/source-v0.3.0"
$ids = @("00","01a","01b","02","03","04","05","06a","06b","07","08")
$parts = foreach ($id in $ids) {
    (Invoke-WebRequest "$base/DeLaBuenaCatalogos-Desktop-src-0.3.0.part-$id.b64").Content.Trim()
}
$encoded = $parts -join ""
[IO.File]::WriteAllBytes("DeLaBuenaCatalogos-Desktop-src-0.3.0.tar.zst", [Convert]::FromBase64String($encoded))
(Get-FileHash .\DeLaBuenaCatalogos-Desktop-src-0.3.0.tar.zst -Algorithm SHA256).Hash.ToLower()
```

El hash debe ser `c483aa6a0c335c359bacb43e6af1160a51ec7edda8e1c504cc909e29a7edd165`. Extraé el TAR.ZST con 7-Zip actualizado con soporte Zstandard. Luego:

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

La compilación debe realizarse en el sistema operativo de destino. No hay todavía binarios firmados o publicados.

## Uso

1. Elegir un Excel o CSV.
2. Seleccionar la carpeta de fotos (por defecto `assets/Fotos`).
3. Revisar errores y advertencias.
4. Elegir perfil Público o Comercios.
5. Seleccionar formato vertical y/o horizontal.
6. Generar y previsualizar los documentos.
7. Abrir la carpeta de salida.

Columnas obligatorias: `PRODUCTOS`, `CATEGORIA`, `PRECIO VTA SUGERIDO`.

Opcionales: `SKU`, `MARCAS`, `PRECIO COMERCIO`/`PRECIO MAYORISTA`, `PRECIO NEGOCIO`, `GANANCIA`, `TAMAÑO`, `PRESENTACION`, `IMAGEN`, `DESCRIPCION`, `ORGANICO`, `VEGANO`, `SIN TACC`.

Comercios exige un precio comercial explícito para cada producto. Costos y márgenes no se publican. Atributos sin valor quedan pendientes.

## Datos locales

Configuración e historial SQLite:
- macOS: `~/Library/Application Support/DeLaBuenaCatalogos/`
- Windows: `%APPDATA%/DeLaBuenaCatalogos/`

Las salidas se organizan por fecha/hora para no sobrescribir catálogos anteriores.

## Desarrollo

```bash
python -m pip install -e '.[dev]'
python -m pytest -q
```

La suite v0.3.0 contiene 18 pruebas. Validar datos reales, diseño y compilaciones nativas antes de producción.
