# De La Buena · Generador de Catálogos

Herramienta de De La Buena para convertir listas de productos en catálogos comerciales: importa planillas, valida los datos, vincula fotografías y genera documentos PDF y archivos CSV para distintos públicos.

El repositorio contiene **dos formas de uso**:

1. **Generador original por línea de comandos**: el archivo histórico `generador_catalogo.py`, conservado en la raíz.
2. **Aplicación de escritorio De La Buena Catálogos 0.3.6**: interfaz gráfica local para macOS (Apple Silicon e Intel) y Windows x64, desarrollada en `desktop-app/`.

La aplicación de escritorio recupera el flujo y la presentación del generador original, y suma validación previa, perfiles comerciales, previsualización, historial y paquetes nativos.

---

## Descargas de la aplicación 0.3.6

Los tres paquetes 0.3.6 tienen enlaces directos desde la página [**Descargas 0.3.6**](DESCARGAS.md):

- **[Descargar Mac — Apple Silicon (ARM64)](https://github.com/JavierGrecco/Generador-de-Catalogo-De-La-Buena/actions/runs/47004115052/artifacts/15670853367)**: M1, M2, M3, M4 y posteriores.
- **[Descargar Mac — Intel (x86_64)](https://github.com/JavierGrecco/Generador-de-Catalogo-De-La-Buena/actions/runs/47004115052/artifacts/15671965937)**: únicamente equipos Mac con procesador Intel.
- **[Descargar Windows — 64 bits (x64)](https://github.com/JavierGrecco/Generador-de-Catalogo-De-La-Buena/actions/runs/47004115052/artifacts/15670938514)**: Windows 10/11.

[Ver instrucciones de descarga, extracción e instalación](DESCARGAS.md).

**Estado del piloto:** la aplicación abrió y generó catálogos en la primera prueba 0.3.4 en una MacBook Apple Silicon. La revisión 0.3.6 incluye cambios de paginación, índice y optimización; queda pendiente confirmar esa regresión con los archivos reales del negocio. También está pendiente la primera prueba manual en un equipo Windows real. La compilación y el smoke test automatizados no reemplazan esas pruebas manuales.

---

## Qué hace la aplicación de escritorio

### Importación y control de datos

- Importa Excel `.xlsx` y `.xlsm`, además de archivos CSV.
- Reconoce nombres de columnas equivalentes, aunque cambien tildes, mayúsculas o separadores habituales.
- Interpreta importes con formato regional argentino, incluidos valores como `1.234,56`.
- Puede evaluar fórmulas aritméticas constantes sencillas cuando Excel no entrega un valor calculado. No ejecuta código ni fórmulas arbitrarias y no resuelve referencias a otras celdas.
- Comprueba encabezados obligatorios, nombres, categorías, precios, SKU, marcas y atributos.
- Distingue errores que bloquean la generación, advertencias y filas excluidas.
- Las filas sin nombre o sin precio de venta válido se excluyen sin descartar los demás productos correctos. Si un SKU está duplicado, conserva la primera aparición y excluye las siguientes.
- Si una categoría está vacía, utiliza «Sin categoría». Si falta la marca, muestra «Marca desconocida».
- Antes de generar, muestra las exclusiones y solicita confirmación. El informe JSON registra los detalles por fila y campo.

### Catálogos PDF

- Genera PDF **vertical**, pensado para celular, y **horizontal**, pensado para tablet y computadora. Se puede seleccionar uno o ambos.
- Portada con identidad De La Buena, logo, eslogan, colores y datos de contacto configurados.
- Secciones y portadas por categoría, con imagen específica cuando existe o la paleta corporativa histórica de 14 colores.
- Productos ordenados por categoría, marca y nombre.
- Fichas con fotografía, nombre, marca, tamaño, presentación, precios habilitados, atributos y descripción.
- Descripciones introductorias por categoría desde `descripciones_categorias.txt`.
- Índice paginado con títulos, enlaces internos y marcadores de navegación que apuntan al inicio real de cada categoría.
- Paginación ajustada para evitar hojas vacías y separar lo menos posible una ficha del comienzo de su descripción.
- Las fotografías se adaptan a su tamaño impreso. Las fotos opacas se comprimen como JPEG de alta calidad; los recursos con transparencia conservan PNG.

### Perfiles comerciales y exportaciones

La aplicación tiene tres perfiles, con reglas de datos diferentes:

| Perfil | PDF | CSV |
|---|---|---|
| **Interno De La Buena** (predeterminado) | Compra/costo, venta sugerida y margen declarado cuando están disponibles | `catalogo_completo.csv`: conserva columnas y valores de origen y agrega `RUTA_IMAGEN` |
| **Público** | Información destinada al consumidor y precio público; no muestra costos ni márgenes internos | `catalogo_productos.csv`: campos públicos seleccionados |
| **Comercios** | Precio mayorista/comercio explícito | `catalogo_comercios.csv`: campos comerciales seleccionados |

El perfil Comercios exige un precio mayorista válido para cada producto. **Nunca reemplaza un precio mayorista faltante por el precio público.** Los perfiles Público y Comercios no deben exponer costos ni márgenes internos.

### Imágenes, sellos y recursos gráficos

- Busca automáticamente una carpeta `Fotos` junto a la planilla. También permite seleccionar otra carpeta.
- Relaciona fotos por la referencia indicada en `Imagen` y, como alternativa, por SKU.
- Evita elegir automáticamente una imagen cuando hay varias coincidencias ambiguas.
- Admite JPG/JPEG, PNG, WEBP, TIFF, BMP, GIF y AVIF cuando el formato está disponible en Pillow.
- Reconoce recursos de marca como `logo.png`, `portada.jpg`, `whatsapp.png`, `instagram.png`, `sello_organico.png`, `sello_vegano.png` y `sello_singluten.png`.
- Permite portadas de categoría con nombres normalizados, por ejemplo `JUGOS_CLASICOS.jpg`.
- Conserva por defecto el comportamiento histórico de detección de sellos. Se puede elegir el modo `explicit` para mostrar solamente atributos declarados expresamente en la planilla.

### Herramientas de escritorio

- Interfaz gráfica local con Tkinter: no necesita navegador ni servidor web.
- Selección de planilla, imágenes, perfil, orientaciones y carpeta de salida.
- Validación, previsualización PDF y generación definitiva.
- Historial local de las generaciones recientes.
- Cada generación crea una carpeta nueva con fecha y nombre de la planilla para no sobrescribir catálogos anteriores.
- Informe `informe_validacion.json` con errores, advertencias, exclusiones y cantidad de productos listos.
- Configuración y datos del historial guardados localmente en el equipo.

---

## Cómo usar la aplicación descargada

1. Descargá el paquete correspondiente a tu sistema desde [**Descargas 0.3.6**](DESCARGAS.md).
2. Extraé el ZIP descargado de GitHub Actions. Dentro encontrarás el ZIP de la aplicación; extraé también ese segundo ZIP.
3. En Mac, abrí `DeLaBuenaCatalogos.app`. En Windows, conservá completa la carpeta `DeLaBuenaCatalogos`, incluida `_internal`, y ejecutá `DeLaBuenaCatalogos.exe`.
4. Seleccioná tu planilla Excel o CSV. Dejá que la aplicación detecte `Fotos` junto a ella o seleccioná la carpeta manualmente.
5. Elegí el perfil comercial y los formatos PDF.
6. Pulsá **Validar planilla**, revisá errores, advertencias y exclusiones.
7. Usá **Previsualizar PDF** para revisar el diseño.
8. Pulsá **Generar catálogo** y confirmá las exclusiones, si las hubiera.

La carpeta de salida predeterminada es `Documentos/De La Buena/Catálogos`. Cada ejecución genera una carpeta independiente.

**Advertencias de seguridad del piloto:** las aplicaciones macOS todavía no están firmadas ni notarizadas para distribución amplia; Windows no tiene firma digital. macOS puede mostrar una advertencia de desarrollador no verificado y Windows puede mostrar Microsoft Defender SmartScreen. Descargá solamente los paquetes publicados por este repositorio y no desactives las protecciones del sistema.

Guías paso a paso: [prueba en MacBook](MACBOOK_TESTING.md) · [prueba en Windows](WINDOWS_TESTING.md).

---

## Formato de la planilla

La primera hoja activa del Excel debe contener los encabezados en una fila y los productos debajo.

### Columnas obligatorias

| Dato | Encabezado habitual | Uso |
|---|---|---|
| Producto | `PRODUCTOS` | Nombre del producto |
| Categoría | `CATEGORIA` | Grupo donde aparece en el catálogo |
| Precio de venta | `PRECIO VTA SUGERIDO` | Precio público mayor que cero |

### Columnas opcionales o recomendadas

| Dato | Encabezados reconocidos |
|---|---|
| SKU / código | `SKU`, `CODIGO`, `CODIGO PRODUCTO`, `ID PRODUCTO`, `ID` |
| Marca | `MARCAS`, `MARCA` |
| Precio mayorista | `PRECIO COMERCIO`, `PRECIO MAYORISTA`, `PRECIO DISTRIBUIDOR`, `PRECIO REVENDEDOR` |
| Costo | `PRECIO NEGOCIO`, `PRECIO COSTO`, `COSTO`, `COSTO UNITARIO` |
| Margen | `GANANCIA`, `MARGEN`, `MARGEN PORCENTUAL` |
| Tamaño | `TAMANO`, `TAMAÑO`, `MEDIDA`, `CONTENIDO NETO` |
| Presentación | `PRESENTACION`, `PACK`, `UNIDADES POR CAJA` |
| Descripción | `DESCRIPCION`, `DESCRIPCIÓN`, `DETALLE` |
| Imagen | `IMAGEN`, `FOTO`, `ARCHIVO IMAGEN` |
| Orgánico | `ORGANICO`, `ORGÁNICO`, `ECOLOGICO`, `ECOLÓGICO` |
| Vegano | `VEGANO`, `VEGANA`, `APTO VEGANO` |
| Sin TACC | `SIN TACC`, `SIN GLUTEN`, `APTO CELÍACOS` |

Los encabezados se normalizan para tolerar diferencias de tildes, mayúsculas y separadores. Si hay dos columnas que representan el mismo dato, la validación lo informa para evitar tomar un valor equivocado.

Para los atributos Orgánico, Vegano y Sin TACC se reconocen valores afirmativos como `Sí`, `1`, `TRUE`, `X` y `Apto`, y negativos como `No`, `0` y `FALSE`. Un campo vacío queda como pendiente; no equivale a una confirmación negativa.

### Fórmulas e importes

Se interpretan importes con convención argentina. Se admiten fórmulas aritméticas constantes sencillas, por ejemplo `=(2896*1.0911)+0.17`. Por seguridad no se ejecuta `eval`, no se aceptan funciones arbitrarias ni se resuelven referencias a otras celdas. Cuando el precio depende de otra celda, recalculá la planilla en Excel o LibreOffice y guardá los valores antes de importarla.

---

## Organización de las fotos y recursos

Una estructura sencilla para el trabajo diario es:

```text
Catalogo/
├── Lista de precios.xlsx
├── descripciones_categorias.txt   (opcional)
└── Fotos/
    ├── logo.png
    ├── portada.jpg                (opcional)
    ├── whatsapp.png               (opcional)
    ├── instagram.png              (opcional)
    ├── sello_organico.png         (opcional)
    ├── sello_vegano.png            (opcional)
    ├── sello_singluten.png          (opcional)
    ├── JUGOS_CLASICOS.jpg          (portada de categoría, opcional)
    └── SKU-001.jpg                 (foto de producto)
```

La imagen de producto puede indicarse en la columna `Imagen` o vincularse por SKU. El nombre del archivo se compara sin exigir que la planilla incluya la extensión. Si no se encuentra o la coincidencia es ambigua, la validación lo advierte.

### Descripciones por categoría

El archivo opcional `descripciones_categorias.txt` admite una línea por categoría:

```text
JUGO CLASICOS: Sabores clásicos, pureza patagónica.
YERBA MATE: Una selección de yerbas de Misiones.
```

La aplicación busca este archivo junto a la planilla y en las ubicaciones locales configuradas. Hay un [CSV de ejemplo](desktop-app/examples/lista_demo.csv) y un [archivo de descripciones de ejemplo](desktop-app/examples/descripciones_categorias.txt) en el repositorio para probar el formato sin usar datos comerciales.

---

## Generador original por línea de comandos

El archivo `generador_catalogo.py` permanece en la raíz como herramienta histórica, separada de la interfaz de escritorio. Se puede seguir utilizando sin abrir la aplicación Tkinter. Para este generador original, la planilla debe incluir `PRODUCTOS`, `CATEGORIA`, `MARCAS` y `PRECIO VTA SUGERIDO`; la app nueva es más flexible y permite dejar la marca vacía.

Requiere Python y las dependencias `pandas`, `openpyxl`, `Pillow` y `reportlab`:

```bash
python -m pip install pandas openpyxl Pillow reportlab
python generador_catalogo.py
```

También se puede indicar una planilla concreta:

```bash
python generador_catalogo.py "Lista de precios.xlsx"
```

El generador original busca automáticamente un `.xlsx` o `.csv` en la carpeta donde está el script (prioriza nombres que incluyan «lista» o «precios»), o recibe una ruta como argumento. Produce `catalogo_vertical.pdf`, `catalogo_horizontal.pdf` y `catalogo_completo.csv` en esa carpeta. Los recursos gráficos se organizan en `Fotos/`. La aplicación nueva se desarrolla en `desktop-app/`; no reemplaza ni sobrescribe ese archivo.

---

## Ejecutar la aplicación desde el código fuente

Requisitos de desarrollo: Python **3.11 o superior** y Tkinter/Tcl-Tk disponible.

### macOS

```bash
git clone -b feature/desktop-app-macos-windows https://github.com/JavierGrecco/Generador-de-Catalogo-De-La-Buena.git
cd Generador-de-Catalogo-De-La-Buena/desktop-app

python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
python -m catalogos_app
```

Para compilar la aplicación macOS en un Mac:

```bash
python -m pip install -e ".[dev,build]"
./scripts/build_mac.sh
```

### Windows 10/11 x64

En PowerShell:

```powershell
git clone -b feature/desktop-app-macos-windows https://github.com/JavierGrecco/Generador-de-Catalogo-De-La-Buena.git
cd Generador-de-Catalogo-De-La-Buena/desktop-app

py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
python -m catalogos_app
```

Para compilar el paquete Windows en Windows:

```powershell
python -m pip install -e ".[dev,build]"
.\scripts\build_windows.ps1
```

PyInstaller genera cada aplicación en su sistema de destino: macOS se compila en macOS y Windows se compila en Windows.

---

## Datos locales y privacidad

El procesamiento de planillas, fotografías y generación de catálogos se realiza en el equipo del usuario. La aplicación no sube esos archivos a un servidor ni necesita conexión a internet para el uso normal, una vez instalada.

La configuración, el historial y la carpeta local de fotos se guardan en:

- **macOS:** `~/Library/Application Support/DeLaBuenaCatalogos/`
- **Windows:** `%APPDATA%\DeLaBuenaCatalogos\`
- **Linux al ejecutar desde el código:** `$XDG_CONFIG_HOME/DeLaBuenaCatalogos/` o `~/.config/DeLaBuenaCatalogos/`

La configuración está en `settings.json`, el historial en `history.sqlite3` y la carpeta local de fotos es `Fotos/`. La salida queda en la carpeta de documentos configurada por la aplicación.

El CSV del perfil Interno puede contener costos, márgenes y columnas completas de la planilla original: tratá ese archivo como información comercial confidencial.

---

## Calidad, pruebas y estado

La suite automatizada cubre importación, normalización de encabezados, lectura regional de importes, fórmulas aritméticas seguras, exclusiones, perfiles comerciales, CSV, imágenes, sellos, descripciones extensas, paginación, índice, enlaces/marcadores y ejecución empaquetada.

Los workflows de GitHub Actions prueban el código en Ubuntu, Windows y macOS, y compilan paquetes específicos para:

- macOS Apple Silicon (ARM64).
- macOS Intel (x86_64).
- Windows x64.

La compilación valida la arquitectura de cada app Mac y los metadatos de versión; Windows comprueba la carpeta de dependencias, la versión del EXE y el arranque de prueba `--self-test`. Estas verificaciones automáticas no sustituyen una prueba de uso real en cada equipo.

### Validaciones manuales pendientes del piloto 0.3.6

- **MacBook Apple Silicon:** regresión con la planilla y carpeta de fotos reales, revisando índice, número de páginas, fotografías, descripciones y peso final.
- **Windows 10/11:** primera prueba manual con una copia local de la planilla y carpeta `Fotos`.
- Comparación comercial de los catálogos contra el generador original antes de aprobar su distribución.

El desarrollo de escritorio se mantiene en la rama `feature/desktop-app-macos-windows`. La PR correspondiente sigue en borrador; `main` y el generador original se mantienen sin modificar hasta completar las validaciones y recibir aprobación.

---

## Estructura del repositorio

```text
.
├── generador_catalogo.py          # Generador histórico por línea de comandos
├── releases/source-v0.3.x/        # Respaldos versionados de código fuente
├── scripts/                       # Restauración y migración de esos respaldos
├── tests/                         # Pruebas del proceso de restauración
├── desktop-app/
│   ├── catalogos_app/             # Interfaz, importación, validación y PDF
│   ├── assets/                    # Recursos empaquetados de la aplicación
│   ├── packaging/                 # Metadatos e instrucciones de distribución
│   ├── scripts/                   # Ejecución y compilación por plataforma
│   ├── tests/                     # Pruebas automatizadas
│   ├── examples/                  # CSV y descripciones de demostración
│   ├── run_app.py
│   └── pyproject.toml
├── .github/workflows/             # Pruebas y compilación multiplataforma
├── DESKTOP_APP.md                 # Guía técnica de la aplicación
├── DESCARGAS.md                   # Descargas compiladas de la versión piloto
├── MACBOOK_TESTING.md             # Prueba de regresión en MacBook
└── WINDOWS_TESTING.md             # Primera prueba manual en Windows
```

## Documentación del proyecto

- [Descargas 0.3.6](DESCARGAS.md)
- [Guía técnica de la aplicación de escritorio](DESKTOP_APP.md)
- [Prueba de regresión en MacBook](MACBOOK_TESTING.md)
- [Prueba manual en Windows](WINDOWS_TESTING.md)
- [Checklist de validación del piloto](desktop-app/CHECKLIST_PILOTO.md)
- [Migración y paridad con el generador original](desktop-app/MIGRACION_DESDE_REPOSITORIO.md)
- [Historial de cambios](desktop-app/CHANGELOG.md)
