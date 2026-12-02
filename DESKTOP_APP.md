# Aplicación de escritorio De La Buena

## Alcance y compatibilidad

Aplicación local de escritorio, sin navegador, servidor web ni servicios en la nube. De La Buena está configurado como negocio predeterminado. macOS es el primer destino; Windows está contemplado con scripts de ejecución y compilación nativa.

Versión de esta entrega: **0.3.2**. El archivo generador_catalogo.py de la raíz se conserva intacto como referencia funcional y como alternativa por terminal.

## Restaurar la fuente desde GitHub

La fuente de escritorio se publica en ocho fragmentos de texto bajo releases/source-v0.3.2/. El restaurador los concatena en orden, verifica el SHA-256 y extrae el TAR.XZ dentro de desktop-app/.

SHA-256 esperado:

19fd5a039218c44613328f752a45100a7735722bcbe5414d5f9e757e86120a1a

No se requieren utilidades externas para descomprimirlo: la restauración usa la biblioteca estándar de Python.

### macOS

Requisitos: Git, Python 3.11 o superior y una distribución de Python con Tcl/Tk.

~~~bash
git clone -b feature/desktop-app-macos-windows https://github.com/JavierGrecco/Generador-de-Catalogo-De-La-Buena.git
cd Generador-de-Catalogo-De-La-Buena

python3 -m venv .restore-venv
source .restore-venv/bin/activate
python -m pip install --upgrade pip
python scripts/restore_desktop_source.py
deactivate

cd desktop-app
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
python -m catalogos_app
~~~

También se puede utilizar desktop-app/scripts/run_mac.sh después de restaurar la fuente.

Para compilar la aplicación:

~~~bash
./scripts/build_mac.sh
~~~

El resultado es desktop-app/dist/DeLaBuenaCatalogos.app. Todavía requiere firma y notarización antes de distribuirla fuera del entorno de prueba.

### Windows

Requisitos: Git, Python 3.11 o superior con Tcl/Tk habilitado y PowerShell.

~~~powershell
git clone -b feature/desktop-app-macos-windows https://github.com/JavierGrecco/Generador-de-Catalogo-De-La-Buena.git
cd Generador-de-Catalogo-De-La-Buena

py -3.11 -m venv .restore-venv
.\.restore-venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python scripts/restore_desktop_source.py
deactivate

cd desktop-app
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
python -m catalogos_app
~~~

Para compilar el ejecutable:

~~~powershell
.\scripts\build_windows.ps1
~~~

La salida es desktop-app\dist\DeLaBuenaCatalogos\. La compilación debe ejecutarse en Windows. Esta entrega no incluye instaladores firmados.

## Qué conserva del generador original

La aplicación de escritorio recupera y mantiene:

- Perfil Interno De La Buena como selección predeterminada, con Compra, Venta sugerida y Margen declarado cuando el dato existe.
- CSV Interno con todos los encabezados y valores originales, más RUTA_IMAGEN.
- Portadas por categoría: fotografía específica si existe o la paleta de 14 colores original.
- Sellos gráficos y reglas históricas de detección de Orgánico, Vegano y Sin TACC.
- Detección automática de Fotos/ junto a la planilla seleccionada.
- Lectura de descripciones_categorias.txt junto al Excel y en ubicaciones locales de configuración.
- Catálogos vertical y horizontal.

Público y Comercios son perfiles adicionales. En Público no se exportan costos ni margen. Comercios exige un precio mayorista explícito; no reutiliza el precio público como sustituto. La configuración puede cambiar la detección histórica de sellos (legacy) al modo de atributos explícitos (explicit).

## Uso

1. Seleccionar una planilla Excel o CSV.
2. Revisar la detección de imágenes y las observaciones de validación.
3. Elegir perfil Interno, Público o Comercios.
4. Seleccionar salida vertical y/o horizontal.
5. Generar, previsualizar y revisar los PDFs/CSV.
6. Abrir la carpeta de salida.

La aplicación busca primero una carpeta Fotos junto a la planilla, salvo que se haya seleccionado manualmente otra carpeta. La biblioteca de imágenes local también se puede configurar.

Columnas habituales:
- Obligatorias: PRODUCTOS, CATEGORIA, PRECIO VTA SUGERIDO.
- Internas: PRECIO NEGOCIO, GANANCIA.
- Comerciales: PRECIO COMERCIO o PRECIO MAYORISTA.
- Opcionales: SKU, MARCAS, TAMAÑO, PRESENTACION, IMAGEN, DESCRIPCION, ORGANICO, VEGANO, SIN TACC.

Una fila inválida se informa y se excluye de la generación cuando no contiene datos mínimos; la exclusión queda registrada en el informe de validación. Los campos opcionales faltantes se manejan por separado.

## Datos y recursos locales

- Configuración e historial SQLite: ~/Library/Application Support/DeLaBuenaCatalogos/ en macOS y %APPDATA%\DeLaBuenaCatalogos\ en Windows.
- Las imágenes reales no se incluyen en el repositorio. Se copian en una carpeta local Fotos/ o se seleccionan desde la interfaz.
- No se incorporan planillas comerciales reales ni documentación privada.
- Los costos y márgenes del perfil Interno se consideran confidenciales.

## Pruebas y desarrollo

~~~bash
python -m pip install -e ".[dev]"
python -m pytest -q
~~~

La versión 0.3.2 contiene 33 pruebas automatizadas. En el repositorio, GitHub Actions verifica la reconstrucción del paquete y ejecuta las pruebas en Python 3.11/3.12 sobre Ubuntu, macOS y Windows.

## Antes de producción

- Comparar el original y la aplicación nueva con la misma planilla y la misma carpeta de fotos.
- Validar orden y cantidad de productos, portadas de categoría, imágenes, sellos, precios e índice.
- Ejecutar la aplicación en una MacBook Apple Silicon y, si corresponde, una Mac Intel.
- Construir y probar el ejecutable en Windows 10/11 en una máquina limpia.
- Completar firma/notarización de macOS y firma de Windows si corresponde.
- Confirmar la licencia del repositorio. El README histórico muestra un badge MPL-2.0, pero no hay un archivo LICENSE en main.
