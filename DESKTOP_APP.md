# Aplicación de escritorio De La Buena

## Alcance

Aplicación local, sin web ni servidor, para uso operativo de De La Buena. macOS es el primer destino; Windows queda contemplado mediante scripts y CI. La configuración predeterminada conserva nombre, eslogan, contactos y colores de De La Buena.

## Descargar y extraer

El código fuente de la versión 0.3.0 está en releases/DeLaBuenaCatalogos-Desktop-src-0.3.0.tar.zst.

~~~bash
mkdir -p ~/DeLaBuenaCatalogos
tar --zstd -xf releases/DeLaBuenaCatalogos-Desktop-src-0.3.0.tar.zst -C ~/DeLaBuenaCatalogos
cd ~/DeLaBuenaCatalogos/de-la-buena-desktop
~~~

## macOS

~~~bash
chmod +x scripts/run_mac.sh
./scripts/run_mac.sh
~~~

El script crea un entorno virtual, instala dependencias y abre Tkinter. Requiere Python 3.11+ y Tk disponible en la distribución de Python.

Para construir una app local con PyInstaller:

~~~bash
chmod +x scripts/build_mac.sh
./scripts/build_mac.sh
~~~

La compilación debe ejecutarse en macOS. El artefacto generado aún no está firmado ni notarizado.

## Windows

En PowerShell:

~~~powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
python -m catalogos_app
~~~

Para compilar:

~~~powershell
.\scripts\build_windows.ps1
~~~

La compilación debe ejecutarse en Windows.

## Uso

1. Elegir una planilla Excel o CSV.
2. Seleccionar la carpeta de fotos; por defecto se usa assets/Fotos.
3. Revisar errores y advertencias de importación.
4. Elegir perfil Público o Comercios.
5. Configurar formatos vertical y/o horizontal.
6. Generar los archivos y revisar el PDF de previsualización.
7. Abrir la carpeta de salida desde la aplicación.

### Columnas

Obligatorias: PRODUCTOS, CATEGORIA, PRECIO VTA SUGERIDO.

Opcionales: SKU, MARCAS, PRECIO COMERCIO (o PRECIO MAYORISTA), PRECIO NEGOCIO, GANANCIA, TAMAÑO, PRESENTACION, IMAGEN, DESCRIPCION, ORGANICO, VEGANO, SIN TACC.

El perfil Comercios necesita precio comercial explícito para cada producto. Costos y márgenes se tratan como datos internos y no se exportan al catálogo público. Los atributos solo se imprimen cuando la planilla los declara afirmativamente; los campos vacíos quedan pendientes.

### Imágenes

La aplicación asocia imágenes por SKU o nombre de referencia. Se recomienda nombrar las fotos usando el SKU estable del producto. Si hay más de una imagen coincidente, la aplicación no elige arbitrariamente y lo informa.

### Configuración e historial

La configuración y el historial SQLite se guardan en el directorio estándar del usuario:
- macOS: ~/Library/Application Support/DeLaBuenaCatalogos/
- Windows: %APPDATA%/DeLaBuenaCatalogos/

Los PDFs, CSV e informes se guardan en una carpeta por generación. Las carpetas usan timestamp y no sobrescriben generaciones anteriores.

## Desarrollo

~~~bash
python -m pip install -e '.[dev]'
python -m pytest -q
~~~

La versión 0.3.0 incluye 18 pruebas automatizadas. Antes de producción se deben probar planillas reales, el aspecto final de los PDFs y los empaquetados nativos de macOS y Windows.