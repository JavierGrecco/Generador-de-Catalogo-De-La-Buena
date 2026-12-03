# De La Buena · Generador de Catálogos (escritorio)

**Versión de trabajo: 0.3.11**  
Aplicación local para macOS y Windows. No abre páginas web, no inicia servidores y procesa planillas e imágenes en el equipo.

**Descargas compiladas:** [Mac Apple Silicon (ARM64), Mac Intel y Windows x64](../DESCARGAS.md). Los paquetes se publican en los artefactos del proyecto y se conservan durante 90 días.

> Se conserva el generador original `generador_catalogo.py` en la raíz del repositorio mientras se valida la paridad de esta aplicación de escritorio.
>
> Para probar la versión en equipos reales, seguir los [protocolos de validación en MacBook](../MACBOOK_TESTING.md) y [Windows](../WINDOWS_TESTING.md).

## Qué incluye

- Interfaz de escritorio con Tkinter para seleccionar planilla, imágenes, perfil comercial y formatos PDF.
- De La Buena como identidad predeterminada: nombre, eslogan, WhatsApp, Instagram y paleta corporativa.
- Importación de Excel `.xlsx` / `.xlsm` y CSV, con detección de encabezados equivalentes y lectura de formatos numéricos argentinos.
- Validación previa de columnas, nombres, categorías, precios, SKU repetidos y atributos pendientes.
- Las filas sin nombre o precio válido y los SKU duplicados posteriores se excluyen; se conserva la primera aparición y no se bloquean los demás productos válidos.
- Antes de generar los PDFs, la aplicación muestra las filas excluidas y exige confirmación. El informe JSON conserva cada exclusión por fila y campo.
- Las categorías vacías recuperan el valor histórico «Sin categoría».
- Evaluación limitada y segura de fórmulas aritméticas constantes; no se ejecutan fórmulas arbitrarias ni se resuelven referencias a otras celdas.
- Ordenamiento por categoría, marca y producto, siguiendo el flujo original.
- **Portadas de categoría recuperadas:** fotografía con nombre normalizado de la categoría cuando existe; en su ausencia, banda con la paleta original de 14 colores.
- Presentación de marca y ficha de producto con fotografía, tamaño, presentación y descripción.
- **Sellos gráficos originales** `sello_organico`, `sello_vegano` y `sello_singluten`. Por defecto se preservan las reglas históricas del generador: detección por nombre/descripción y categorías veganas automáticas. Si se prefiere evitar inferencias, se puede cambiar `catalog.seal_detection` a `explicit` en `settings.json`. Sin imagen disponible se muestra una etiqueta textual.
- Portada general con fondo, logo e iconos de contacto opcionales; admite orientación vertical y horizontal.
- Compatibilidad con Montserrat opcional (Regular y variantes disponibles); usa Helvetica como respaldo cuando no se incluyen las fuentes.
- Índice paginado con títulos de categoría, números recalculados en cada generación, enlaces internos y marcadores que apuntan a la página real de inicio.
- Descripciones introductorias por categoría desde `descripciones_categorias.txt`, junto a la planilla, en la carpeta de datos de usuario o junto a la aplicación.
- **Perfil predeterminado Interno De La Buena:** muestra Compra, Venta sugerida y Margen declarado cuando cada dato está disponible. La ausencia de un dato opcional no impide generar el documento.
- Perfiles **Público** y **Comercios** con reglas de información separadas. Comercios exige un precio mayorista explícito; nunca reutiliza automáticamente el precio público.
- **CSV interno completo:** preserva los encabezados y valores originales de la planilla y agrega `RUTA_IMAGEN`, como hacía el generador anterior. Los CSV Público y Comercios son deliberadamente selectivos y excluyen costos y márgenes.
- Informe JSON de validación, historial SQLite local y carpeta nueva por generación para no sobrescribir catálogos previos.
- Previsualización temporal independiente, con nombres únicos y sin registrar como generación definitiva.

## Requisitos

- Python 3.11 o superior.
- macOS: distribución de Python que incluya Tkinter (instalador oficial de python.org recomendado).
- Windows: Python 3.11+ con Tcl/Tk habilitado.

Dependencias de runtime: `openpyxl`, `Pillow` y `reportlab`. Para desarrollo: `pytest`, `ruff`, `pyinstaller` y `pypdf`.

## Probar la aplicación en una MacBook

Para probar la aplicación sin instalar Python ni usar Terminal, descargá el artefacto **DeLaBuenaCatalogos-macOS-ARM64** o **DeLaBuenaCatalogos-macOS-Intel** desde los enlaces directos de [Descargas 0.3.11](../DESCARGAS.md), según la arquitectura de tu Mac. La rama de prueba construye ambos paquetes en las compilaciones de distribución. Luego seguí el [paso a paso para abrir la aplicación y generar un catálogo local](../MACBOOK_TESTING.md).

## Ejecutar desde el código fuente en macOS

Desde la carpeta extraída del proyecto:

```bash
chmod +x scripts/run_mac.sh
./scripts/run_mac.sh
```

O manualmente:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e '.[dev]'
python -m catalogos_app
```

## Probar el paquete Windows

Descargá el artefacto `DeLaBuenaCatalogos-Windows-x64` desde los enlaces directos de [Descargas 0.3.11](../DESCARGAS.md). Extraé el artefacto y luego el ZIP de la aplicación que contiene. Conservá completa la carpeta `DeLaBuenaCatalogos`, incluida `_internal`, y abrí `DeLaBuenaCatalogos.exe`. La [guía de prueba en Windows](../WINDOWS_TESTING.md) explica la comprobación con una copia de la planilla y sus fotografías.

## Ejecutar en Windows

En PowerShell:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
python -m catalogos_app
```

## Imágenes y recursos de marca

La aplicación crea una carpeta de trabajo local:

- macOS: `~/Library/Application Support/DeLaBuenaCatalogos/Fotos`
- Windows: `%APPDATA%\DeLaBuenaCatalogos\Fotos`

También reconoce automáticamente una carpeta `Fotos` ubicada junto a la planilla cuando se usa la carpeta de imágenes predeterminada. Una carpeta seleccionada manualmente siempre tiene prioridad.

Recursos reconocidos:

| Archivo | Uso |
|---|---|
| `logo.png` | Logo de la portada |
| `portada.jpg` | Fondo de portada general |
| `whatsapp.png` | Icono de WhatsApp |
| `instagram.png` | Icono de Instagram |
| `JUGOS_CLASICOS.jpg` | Fondo de portada de esa categoría (usar el nombre normalizado) |
| `sello_organico.png` | Sello Orgánico |
| `sello_vegano.png` | Sello Vegano |
| `sello_singluten.png` | Sello Sin TACC |
| `SKU.jpg` o nombre de `Imagen` | Fotografía de producto |

Se admiten JPG, JPEG, PNG, WEBP, TIFF, BMP, GIF y AVIF cuando el soporte del formato esté disponible en Pillow. Los sellos siguen el modo `catalog.seal_detection`: `legacy` por defecto (comportamiento original de De La Buena) o `explicit` para mostrar solo atributos afirmados en la planilla.

Para usar Montserrat, colocar `Montserrat-Regular.ttf` y las variantes disponibles en `fonts/`. Se deben respetar las licencias de distribución de las tipografías.

## Formato recomendado de planilla

Obligatorias:

| Columna | Descripción |
|---|---|
| `CATEGORIA` | Categoría del producto |
| `PRODUCTOS` | Nombre del producto |
| `PRECIO VTA SUGERIDO` | Precio público positivo |

Recomendadas:

| Columna | Descripción |
|---|---|
| `SKU` | Identificador estable para vincular imágenes |
| `MARCAS` | Marca (si falta, se muestra “Marca desconocida”) |
| `Imagen` | Nombre de archivo o referencia, sin extensión opcional |
| `Descripcion` | Descripción comercial |
| `TAMAÑO` / `PRESENTACION` | Tamaño y unidades por pack/caja |
| `PRECIO NEGOCIO` | Compra/costo interno |
| `GANANCIA` | Margen declarado, expresado como decimal (ejemplo `0.20`) |
| `PRECIO COMERCIO` o `PRECIO MAYORISTA` | Precio específico para Comercios |
| `ORGANICO` | Sí/No explícito |
| `VEGANO` | Sí/No explícito |
| `SIN TACC` o `SIN GLUTEN` | Sí/No explícito |

Se aceptan equivalencias habituales como `PRODUCTO`, `MARCA`, `PRECIO VENTA`, `PRECIO COSTO`, `MARGEN`, `FOTO` y `DETALLE`. Los encabezados equivalentes duplicados se reportan para evitar ambigüedades.

### Fórmulas en Excel

Se evalúan expresiones aritméticas constantes sencillas, por ejemplo `=(2896*1.0911)+0.17`. No se ejecutan expresiones arbitrarias ni se calculan referencias a otras celdas. Cuando una celda usa referencias, recalcular la planilla en Excel/LibreOffice y guardar los valores antes de importar.

## Perfiles comerciales

| Perfil | Información del PDF | CSV |
|---|---|---|
| Interno De La Buena (predeterminado) | Compra, venta sugerida y margen, cada uno si está disponible | Conserva todas las columnas originales y agrega `RUTA_IMAGEN` |
| Público | Precio público, descripción y atributos confirmados | Campos públicos seleccionados; nunca costo ni margen |
| Comercios | Precio mayorista explícito | Campos comerciales; nunca costo ni margen |

La separación evita que información interna se publique accidentalmente. El CSV interno se considera confidencial y debe guardarse en una ubicación protegida.

## Generar aplicaciones nativas

PyInstaller debe ejecutarse en el sistema operativo de destino.

macOS:

```bash
python -m pip install -e '.[dev,build]'
./scripts/build_mac.sh
```

Windows:

```powershell
python -m pip install -e ".[dev,build]"
.\scripts\build_windows.ps1
```

La aplicación macOS aún requiere firma y notarización para distribución amplia. El ZIP Windows incluye metadatos de versión e instrucciones, pero el ejecutable no tiene firma digital ni instalador MSI; debe probarse en un equipo limpio antes de entregarlo a usuarios finales.

## Configuración y almacenamiento local

La configuración predeterminada contiene la identidad de De La Buena. Se puede personalizar en `settings.json` sin editar código:

- macOS: `~/Library/Application Support/DeLaBuenaCatalogos/settings.json`
- Windows: `%APPDATA%\DeLaBuenaCatalogos\settings.json`

El historial se almacena en `history.sqlite3` dentro del mismo directorio. Los archivos de salida permanecen en la carpeta elegida para los catálogos.

Para cambiar la detección de sellos, editar `settings.json` y establecer `"catalog": {"seal_detection": "explicit"}`. El valor predeterminado `legacy` mantiene las inferencias originales por texto/categoría.

## Pruebas

```bash
python -m pytest -q
```

La suite automatizada cubre importación, validación, generación de PDF, perfiles comerciales, recursos gráficos y runtime Tcl/Tk. Incluye importación, fórmulas, atributos booleanos, precios, CSV interno/público, categorías, sellos, imágenes, descripciones extensas, historial y generación vertical/horizontal. En cada PR se prueba Ubuntu (Python 3.11/3.12), Windows (3.11) y macOS 15 Intel (3.11). La compatibilidad extendida cubre Windows 3.12. El empaquetado vuelve a ejecutar la suite en runners nativos para macOS ARM64, macOS Intel y Windows x64.

## Estado del piloto

La versión 0.3.11 incorpora títulos de categoría multilínea, centrados y ajustados al ancho real de cada portada. También recupera funcionalidades de presentación y exportación del generador original, y corrige la validación de filas para que un producto incompleto no impida generar los demás. Sigue siendo necesario probarla con la planilla, el logo, las fotografías, portadas de categoría, sellos y tipografías reales de De La Buena; comparar ambos catálogos con el PDF que utiliza hoy el negocio; y validar los binarios en una MacBook y en Windows.
