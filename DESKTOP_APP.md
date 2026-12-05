# Aplicación de escritorio De La Buena

> **Antes de incorporar a main:** completar el [protocolo de prueba local en MacBook](MACBOOK_TESTING.md). Esta rama se mantiene separada y el merge queda pendiente de esa validación.

## Alcance y estado

De La Buena Catálogos Desktop es una aplicación local para macOS y Windows. No es una aplicación web, no inicia un servidor ni requiere servicios en la nube durante el uso normal.

Versión de trabajo: **0.3.12**. Los paquetes instalables para [Mac ARM64, Mac Intel y Windows x64 están en la guía de descargas](DESCARGAS.md).

La fuente de la aplicación está versionada directamente en la carpeta desktop-app/. Ese directorio es la fuente de verdad para las modificaciones. El generador original generador_catalogo.py de la raíz permanece intacto y puede seguir utilizándose por terminal mientras se valida la nueva interfaz. El archivo comprimido de releases/source-v0.3.2/ se conserva únicamente como respaldo; no debe restaurarse sobre la fuente actual.

## Identidad visual de la aplicación

La ventana utiliza el sello original de De La Buena en la cabecera y como icono. La interfaz aplica una paleta verde bosque, crema, miel y terracota, con tarjetas de flujo para planilla, fotografías, opciones y acciones. Los instaladores generan también los iconos nativos de macOS y Windows desde el mismo sello. La [guía de identidad](assets/brand/BRAND.md) documenta los colores y usos.

## Probar la aplicación empaquetada en una MacBook

Los paquetes nativos para Apple Silicon e Intel se descargan siguiendo [Descargas 0.3.12](DESCARGAS.md). Los artefactos de compilación quedan adjuntos al proyecto por 90 días. Después seguí el [procedimiento de prueba real en MacBook](MACBOOK_TESTING.md). La aplicación empaquetada incluye Python y sus dependencias: no hace falta instalar Python para generar catálogos desde la interfaz.

## Probar el paquete en Windows

El [paquete Windows x64](DESCARGAS.md) es un ZIP autocontenido con la carpeta completa de PyInstaller, un archivo `LEEME.txt`, metadatos de versión y un smoke test del ejecutable que comprueba Tcl y los módulos principales sin abrir la interfaz. Para probarlo en un equipo real, seguí la [guía de prueba en Windows](WINDOWS_TESTING.md). El paquete aún no está firmado digitalmente y puede mostrar una advertencia de SmartScreen.

## Ejecutar desde el código fuente en macOS

Requisitos: macOS, Python 3.11 o superior y una distribución de Python que incluya Tcl/Tk.

~~~bash
git clone -b feature/desktop-app-macos-windows https://github.com/JavierGrecco/Generador-de-Catalogo-De-La-Buena.git
cd Generador-de-Catalogo-De-La-Buena/desktop-app

python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
python -m catalogos_app
~~~

Para compilar una aplicación macOS:

~~~bash
python -m pip install -e '.[dev,build]'
./scripts/build_mac.sh
~~~

El paquete se genera en desktop-app/dist/DeLaBuenaCatalogos.app. La compilación debe hacerse en macOS. La app piloto ahora tiene firma ad-hoc verificada, pero la distribución normal fuera del entorno de prueba todavía requiere certificado Developer ID y notarización de Apple.

## Ejecutar en Windows

Requisitos: Windows 10/11, Python 3.11 o superior con Tcl/Tk y PowerShell.

~~~powershell
git clone -b feature/desktop-app-macos-windows https://github.com/JavierGrecco/Generador-de-Catalogo-De-La-Buena.git
cd Generador-de-Catalogo-De-La-Buena/desktop-app

py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
python -m catalogos_app
~~~

Para compilar el ejecutable:

~~~powershell
python -m pip install -e ".[dev,build]"
.\scripts\build_windows.ps1
~~~

La salida se genera en desktop-app\dist\DeLaBuenaCatalogos\. La compilación debe ejecutarse en Windows. Esta versión todavía no incluye instaladores firmados.

## Organización de los archivos del negocio

El flujo predeterminado sigue siendo el del generador original: la planilla y sus recursos pueden mantenerse juntos.

~~~text
Catalogo/
├── Lista de precios.xlsx
├── descripciones_categorias.txt      (opcional)
└── Fotos/
    ├── logo.png
    ├── portada.jpg                   (opcional)
    ├── sello_organico.png             (opcional)
    ├── sello_vegano.png               (opcional)
    ├── sello_singluten.png             (opcional)
    ├── JUGOS_CLASICOS.jpg             (opcional: portada de categoría)
    └── SKU-001.jpg                    (imagen de producto)
~~~

Al seleccionar una planilla, la aplicación busca automáticamente una carpeta Fotos/ junto a ella. Si no existe, utiliza la carpeta local de imágenes configurada. Cuando se elige manualmente otra carpeta, esa selección se conserva como preferencia y no se reemplaza al cambiar de planilla.

Las descripciones de categorías se buscan junto a la planilla y en las ubicaciones locales documentadas por la configuración. No es necesario copiar fotografías ni planillas comerciales al repositorio: los recursos reales permanecen en el equipo del negocio.

## Compatibilidad con el generador original

La aplicación mantiene el perfil **Interno De La Buena** como predeterminado y conserva los elementos principales del generador existente:

- Compra/costo, venta sugerida y margen declarado cuando están presentes en la planilla.
- CSV interno con encabezados y valores de origen, más la ruta de imagen asociada.
- Portadas de categoría: fotografía específica cuando existe o paleta corporativa histórica de 14 colores.
- Sellos gráficos Orgánico, Vegano y Sin TACC y las reglas históricas por nombre, descripción y categorías veganas predeterminadas.
- Valores de atributos explícitos con prioridad sobre la inferencia histórica, incluidos los valores negativos expresamente declarados.
- Catálogos PDF vertical y horizontal, índice paginado con títulos y destinos reales, enlaces internos y marcadores por categoría; las categorías sin portada fotográfica aprovechan el espacio libre y mantienen su encabezado junto al primer producto; las descripciones extensas continúan sin dejar rótulos huérfanos. La versión 0.3.12 amplía el espacio entre «Descripción:» y el bloque descriptivo y exige al menos 20 puntos en la prueba geométrica vertical/horizontal.

Público y Comercios son perfiles adicionales. El perfil Público no exporta costos ni márgenes internos. Comercios requiere un precio mayorista explícito: no reutiliza el precio público como sustituto.

## Validación de datos

Columnas principales:

| Columna | Uso |
|---|---|
| PRODUCTOS | Obligatoria |
| CATEGORIA | Encabezado obligatorio; los valores vacíos se agrupan como «Sin categoría» |
| PRECIO VTA SUGERIDO | Obligatoria para incluir el producto |
| MARCAS | Opcional; si falta se muestra «Marca desconocida» |
| PRECIO NEGOCIO | Costo interno, opcional |
| GANANCIA | Margen declarado, opcional |
| SKU | Recomendado para asociar imágenes y detectar duplicados |
| IMAGEN / DESCRIPCION | Opcionales |
| ORGANICO / VEGANO / SIN TACC | Opcionales; cuando se informan explícitamente tienen prioridad |

Las filas sin nombre o sin precio de venta válido se clasifican como excluidas; los demás productos pueden continuar. Cuando un SKU aparece más de una vez, se conserva la primera aparición y las posteriores quedan excluidas. La interfaz muestra las filas afectadas y pide confirmación explícita antes de generar los catálogos definitivos. La capa de servicio también bloquea la generación cuando recibe exclusiones sin confirmación. Un encabezado obligatorio ausente sí es un error estructural que debe corregirse. Los campos opcionales se gestionan por separado.

## Datos locales y privacidad comercial

- Configuración e historial SQLite: ~/Library/Application Support/DeLaBuenaCatalogos/ en macOS y %APPDATA%\DeLaBuenaCatalogos\ en Windows.
- Las planillas, fotografías, costos y márgenes reales no se incorporan al repositorio.
- Los costos y márgenes solo se exponen en el perfil Interno. Los perfiles públicos no deben contener información comercial interna.

## Pruebas y calidad

Desde desktop-app/:

~~~bash
python -m pip install -e ".[dev]"
python -m compileall -q catalogos_app tests
python -m ruff check catalogos_app tests
python -m pytest -q
~~~

La versión 0.3.12 incluye pruebas automatizadas de importación, validación, generación de PDF, perfiles comerciales, recursos gráficos y runtime Tcl/Tk. En cada PR se valida Ubuntu con Python 3.11 y 3.12, Windows con Python 3.11 y macOS 15 Intel con Python 3.11. Los tres intentos macOS solo se encadenan cuando GitHub cancela el job antes de asignar runner y antes de ejecutar cualquier paso; si el job llega a iniciar y falla Ruff, instalación o pytest, no se reintenta. Una verificación Ubuntu evita reintentar commits que ya fueron reemplazados por una actualización más nueva. La compatibilidad extendida programada/manual comprueba Windows con Python 3.12. El workflow `.github/workflows/build-desktop.yml` vuelve a ejecutar Ruff y pytest antes de empaquetar macOS ARM64, macOS Intel y Windows x64; en Windows también comprueba los metadatos de versión y arranca el ejecutable con `--self-test`.

## Antes de producción

- Comparar el catálogo original y el nuevo usando la misma planilla y carpeta de fotos.
- Validar cantidad y orden de productos, portadas, imágenes, sellos, precios, márgenes e índice.
- Probar la aplicación en una MacBook Apple Silicon; validar Intel si el equipo del negocio lo requiere.
- Compilar y ejecutar el paquete en Windows 10/11 en un equipo limpio.
- Completar firma/notarización en macOS y firma del ejecutable de Windows si se va a distribuir a otros equipos.
- Confirmar la licencia aplicable. El README histórico muestra un badge MPL-2.0, pero debe verificarse el texto de licencia del repositorio antes de distribuir la aplicación.
