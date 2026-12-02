# Aplicación de escritorio De La Buena

## Alcance

Aplicación local, sin web ni servidor, para De La Buena. macOS es el primer destino; Windows está contemplado mediante scripts y compilación nativa. El nombre, eslogan, contactos y colores predeterminados corresponden al negocio.

La versión actual es **0.3.1**. Se conserva el generador original por terminal en la raíz del repositorio.

## Preparar el código fuente desde GitHub

La fuente de escritorio está versionada en 18 fragmentos Base64 dentro de `releases/source-v0.3.1/`. El script de restauración los une, verifica el SHA-256 y extrae el paquete de forma segura.

SHA-256 esperado del archivo original: `dac2da80939ed01e979f67549ae86958e103f21263088ad966f4704917f3f7a4`.

### macOS

Requisitos: Git, Python 3.11 o superior y una distribución de Python que incluya Tcl/Tk.

```bash
git clone -b feature/desktop-app-macos-windows https://github.com/JavierGrecco/Generador-de-Catalogo-De-La-Buena.git
cd Generador-de-Catalogo-De-La-Buena

# Entorno temporal para restaurar el paquete comprimido
python3 -m venv .restore-venv
source .restore-venv/bin/activate
python -m pip install --upgrade pip zstandard
python scripts/restore_desktop_source.py
deactivate

# Entorno de la aplicación
cd desktop-app
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
python -m catalogos_app
```

También está disponible `scripts/run_mac.sh`, que prepara el entorno de la aplicación y la inicia una vez restaurada la fuente.

### Windows

Requisitos: Git, Python 3.11 o superior con Tcl/Tk habilitado y PowerShell.

```powershell
git clone -b feature/desktop-app-macos-windows https://github.com/JavierGrecco/Generador-de-Catalogo-De-La-Buena.git
Set-Location Generador-de-Catalogo-De-La-Buena

# Entorno temporal para restaurar el paquete comprimido
py -3.11 -m venv .restore-venv
.\.restore-venv\Scripts\python.exe -m pip install --upgrade pip zstandard
.\.restore-venv\Scripts\python.exe scripts/restore_desktop_source.py

# Entorno de la aplicación
Set-Location desktop-app
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"
.\.venv\Scripts\python.exe -m catalogos_app
```

Cuando la PR se integre a `main`, se podrá clonar el repositorio sin especificar la rama.

## Construir la aplicación nativa

La compilación se debe realizar en el sistema operativo de destino.

### macOS

Desde `desktop-app`, con el entorno virtual activado:

```bash
chmod +x scripts/build_mac.sh
./scripts/build_mac.sh
```

El resultado es `dist/DeLaBuenaCatalogos.app`. Esta primera compilación no está firmada ni notarizada; macOS puede mostrar advertencias al abrirla.

### Windows

Desde `desktop-app`, en PowerShell:

```powershell
.\scripts\build_windows.ps1
```

El resultado es `dist\DeLaBuenaCatalogos\DeLaBuenaCatalogos.exe` y sus dependencias.

Los workflows de GitHub Actions prueban la aplicación con Python 3.11 y 3.12 en Ubuntu, macOS y Windows. La compilación nativa de paquetes se puede iniciar manualmente o mediante una etiqueta `desktop-v*`; los artefactos de CI no sustituyen la firma/notarización para distribución pública.

## Uso

1. Elegir una planilla Excel (.xlsx/.xlsm) o CSV.
2. Seleccionar la carpeta de fotos; por defecto se propone `assets/Fotos`.
3. Revisar los errores y advertencias antes de generar.
4. Elegir el perfil **Público** o **Comercios**.
5. Seleccionar el formato vertical, horizontal o ambos.
6. Generar, abrir la previsualización y revisar los documentos.
7. Abrir la carpeta de salida.

### Datos de productos

Columnas obligatorias: `PRODUCTOS`, `CATEGORIA`, `PRECIO VTA SUGERIDO`.

Columnas opcionales: `SKU`, `MARCAS`, `PRECIO COMERCIO` o `PRECIO MAYORISTA`, `PRECIO NEGOCIO`, `GANANCIA`, `TAMAÑO`, `PRESENTACION`, `IMAGEN`, `DESCRIPCION`, `ORGANICO`, `VEGANO`, `SIN TACC`.

El perfil Comercios exige un precio comercial explícito para cada producto. No reutiliza automáticamente el precio público como precio mayorista. Costos y márgenes son internos y no se publican en los PDF ni en el CSV público.

Los atributos se muestran solo cuando la planilla los declara afirmativamente. Los valores booleanos de Excel (Sí/No y TRUE/FALSE) se interpretan correctamente; un campo vacío queda pendiente y nunca se deduce por el texto del producto.

### Fotografías

Se recomienda nombrar las imágenes mediante el SKU estable del producto. También se admite la referencia declarada en la columna `IMAGEN`. Las coincidencias ambiguas se informan: no se selecciona una foto arbitrariamente.

### PDF, precios e historial

- Se generan versiones vertical y horizontal.
- El índice indica las páginas de inicio de cada categoría y permite navegación interna.
- Las descripciones largas pueden continuar en páginas siguientes.
- Los importes se redondean a dos decimales con regla comercial (`ROUND_HALF_UP`).
- Cada generación conserva su carpeta con fecha y hora; no sobrescribe catálogos anteriores.
- La previsualización usa nombres temporales únicos y no se registra como catálogo definitivo.

## Datos almacenados localmente

La configuración y el historial SQLite se guardan en el directorio de datos del usuario:

- macOS: `~/Library/Application Support/DeLaBuenaCatalogos/`
- Windows: `%APPDATA%\DeLaBuenaCatalogos\`

No se requiere un servidor ni una cuenta en la nube para el uso normal.

## Pruebas y desarrollo

Desde `desktop-app`:

```bash
python -m pip install -e ".[dev]"
python -m pytest -q
```

La versión 0.3.1 incluye 22 pruebas automatizadas. GitHub Actions restaura el paquete y verifica el SHA-256 antes de ejecutar la matriz multiplataforma.

## Estado antes de producción

La aplicación es un piloto funcional, no un instalador de producción ya validado. Antes de usarla comercialmente se debe probar con la planilla vigente, logo, tipografías y fotografías reales de De La Buena; revisar los PDFs finales y validar los empaquetados en los equipos macOS y Windows de destino. La aplicación macOS todavía requiere firma/notarización.
