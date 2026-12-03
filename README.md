<div align="center">
  <h1>🍃 De La Buena · Generador de Catálogos</h1>
  <p><strong>De una planilla de productos a un catálogo comercial listo para compartir.</strong></p>
  <p>Herramientas de De La Buena para importar datos, organizar fotografías y generar catálogos PDF claros, ordenados y adaptados a cada público.</p>
  <p>
    <img src="https://img.shields.io/badge/Python-3.11%2B-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python 3.11 o superior">
    <img src="https://img.shields.io/badge/macOS-Apple_Silicon_%26_Intel-000000?style=for-the-badge&logo=apple&logoColor=white" alt="macOS Apple Silicon e Intel">
    <img src="https://img.shields.io/badge/Windows-10%2F11_x64-0078D6?style=for-the-badge&logo=windows&logoColor=white" alt="Windows 10 y 11 x64">
    <img src="https://img.shields.io/badge/Excel-XLSX%20%2F%20XLSM-217346?style=for-the-badge&logo=microsoftexcel&logoColor=white" alt="Excel">
    <img src="https://img.shields.io/badge/CSV-Importaci%C3%B3n%20y%20exportaci%C3%B3n-217346?style=for-the-badge&logo=csv&logoColor=white" alt="CSV">
    <img src="https://img.shields.io/badge/PDF-Vertical%20%2F%20Horizontal-B30B00?style=for-the-badge&logo=adobeacrobatreader&logoColor=white" alt="PDF">
    <img src="https://img.shields.io/badge/Desktop-0.3.11-2D6A4F?style=for-the-badge" alt="Aplicación de escritorio 0.3.11">
  </p>
</div>

---

## 📋 Contenido

- [⬇️ Descargas de la aplicación](#️-descargas-de-la-aplicación)
- [🧭 Dos formas de trabajar](#-dos-formas-de-trabajar)
- [✨ Qué ofrece la aplicación de escritorio](#-qué-ofrece-la-aplicación-de-escritorio)
- [🚀 Cómo empezar](#-cómo-empezar)
- [📊 Formato de la planilla](#-formato-de-la-planilla)
- [🖼️ Fotografías y recursos gráficos](#️-fotografías-y-recursos-gráficos)
- [📦 Archivos generados](#-archivos-generados)
- [⌨️ Generador original por línea de comandos](#️-generador-original-por-línea-de-comandos)
- [🛠️ Ejecutar desde el código fuente](#️-ejecutar-desde-el-código-fuente)
- [🔒 Datos locales y privacidad](#-datos-locales-y-privacidad)
- [🧪 Calidad y estado del proyecto](#-calidad-y-estado-del-proyecto)
- [📚 Documentación](#-documentación)

---

## ⬇️ Descargas de la aplicación

<h3 align="center">De La Buena Catálogos · Versión 0.3.11</h3>
<p align="center"><strong>Elegí el paquete según el equipo donde vas a trabajar.</strong></p>

| Plataforma | Paquete | Descarga |
|:---:|---|:---:|
| 🍎 | **Mac Apple Silicon** · M1, M2, M3, M4 y posteriores | [Descargar](DESCARGAS.md#mac--apple-silicon-arm64) |
| 🍎 | **Mac Intel** · procesadores Intel | [Descargar](DESCARGAS.md#mac--intel-x86_64) |
| 🖥️ | **Windows 10/11** · 64 bits (x64) | [Descargar](DESCARGAS.md#windows--64-bits-x64) |

<p align="center"><a href="DESCARGAS.md"><strong>Ver instrucciones, verificación y todos los paquetes en DESCARGAS.md →</strong></a></p>

La presentación de cada producto incluye una separación posterior moderada de 0,4 cm entre bloques descriptivos. Los títulos largos de categorías se adaptan al ancho disponible y se centran en varias líneas sin recortarse. La paginación del catálogo aprovecha el espacio libre entre categorías sin dejar títulos aislados: mantiene cada encabezado junto a su marca y primer producto, y conserva las portadas fotográficas de página completa. La aplicación de escritorio funciona localmente y no requiere instalar Python. En Mac, los paquetes llevan firma ad-hoc verificada, pero no cuentan con Developer ID ni notarización de Apple; puede aparecer una advertencia de desarrollador no verificado. En Windows, el paquete no tiene firma Authenticode y SmartScreen puede mostrar una advertencia. **No desactives las protecciones del sistema.** Las instrucciones para cada plataforma están en [Descargas](DESCARGAS.md).

---

## 🧭 Dos formas de trabajar

Este repositorio mantiene dos herramientas separadas. Podés usar la que mejor se adapte a tu flujo:

<details open>
<summary><strong>🍃 Aplicación de escritorio — recomendada para el uso cotidiano</strong></summary>

Interfaz gráfica para macOS y Windows. Permite importar una planilla, revisar los datos, elegir un perfil comercial, previsualizar el resultado y generar los archivos sin usar la terminal.

- **Sistemas:** macOS Apple Silicon, macOS Intel y Windows 10/11 x64.
- **No requiere:** instalar Python, abrir una consola ni utilizar un navegador.
- **Incluye:** validación previa, perfiles, PDF vertical/horizontal, previsualización e historial local.

[Ver guía de uso](DESKTOP_APP.md) · [Descargar la aplicación](DESCARGAS.md)

</details>

<details>
<summary><strong>⌨️ Generador original — línea de comandos</strong></summary>

El archivo histórico `generador_catalogo.py` permanece en la raíz del repositorio. Es una herramienta independiente: se ejecuta con Python y conserva su ubicación y funcionamiento propios.

- **Entrada:** Excel o CSV junto con la carpeta `Fotos/`.
- **Salida:** PDF vertical, PDF horizontal y CSV completo.
- **Uso:** terminal, con detección automática de planilla o una ruta indicada como argumento.

La aplicación nueva no reemplaza ni sobrescribe este generador.

</details>

---

## ✨ Qué ofrece la aplicación de escritorio

### 📊 Importación y control de datos

- Importa Excel `.xlsx` y `.xlsm`, además de archivos CSV.
- Reconoce encabezados equivalentes aunque cambien las tildes, mayúsculas o separadores.
- Interpreta importes con formato regional argentino, por ejemplo `1.234,56`.
- Puede evaluar fórmulas aritméticas constantes sencillas cuando Excel no entrega un valor calculado. No ejecuta código, funciones arbitrarias ni referencias a otras celdas.
- Valida productos, categorías, precios, SKU, marcas y atributos.
- Distingue errores bloqueantes, advertencias y filas excluidas.
- Las filas sin nombre o precio de venta válido se excluyen sin descartar los demás productos correctos. Ante SKU duplicados, conserva la primera aparición.
- Si falta una categoría, utiliza «Sin categoría»; si falta la marca, muestra «Marca desconocida».
- Antes de generar, presenta las exclusiones y solicita confirmación. El informe JSON conserva el detalle por fila y campo.

### 📄 Catálogos PDF

- **Vertical:** pensado para celulares.
- **Horizontal:** pensado para tablets y computadoras.
- Portada con identidad De La Buena, logo, eslogan, colores y datos de contacto.
- Portadas y secciones por categoría, con imagen propia cuando existe o la paleta corporativa histórica de 14 colores.
- Productos ordenados por categoría, marca y nombre.
- Fichas con fotografía, nombre, marca, tamaño, presentación, precios habilitados, atributos y descripción.
- Descripciones introductorias por categoría desde `descripciones_categorias.txt`.
- Índice paginado, enlaces internos y marcadores que apuntan al inicio real de cada categoría.
- Paginación ajustada para evitar hojas vacías y mantener la ficha junto al comienzo de su descripción cuando hay espacio.
- Fotografías optimizadas para su tamaño impreso; las imágenes opacas se comprimen como JPEG de alta calidad y las que tienen transparencia conservan PNG.

### 🏷️ Perfiles comerciales y exportaciones

La aplicación dispone de tres perfiles con reglas de datos diferentes:

| Perfil | Contenido del PDF | Exportación CSV |
|---|---|---|
| **Interno De La Buena** · predeterminado | Compra/costo, venta sugerida y margen declarado cuando están disponibles | `catalogo_completo.csv`: conserva columnas y valores de origen y agrega `RUTA_IMAGEN` |
| **Público** | Información destinada al consumidor y precio público; no muestra costos ni márgenes internos | `catalogo_productos.csv`: campos públicos seleccionados |
| **Comercios** | Precio mayorista/comercio explícito | `catalogo_comercios.csv`: campos comerciales seleccionados |

El perfil Comercios exige un precio mayorista válido para cada producto. **Nunca reemplaza un precio mayorista faltante por el precio público.** Los perfiles Público y Comercios no deben exponer costos ni márgenes internos.

### 🖼️ Imágenes, sellos y recursos gráficos

- Busca automáticamente una carpeta `Fotos` junto a la planilla o permite seleccionar otra ubicación.
- Relaciona fotografías por la referencia indicada en la columna `Imagen` y, como alternativa, por SKU.
- Evita elegir automáticamente una imagen cuando hay varias coincidencias ambiguas.
- Admite JPG/JPEG, PNG, WEBP, TIFF, BMP, GIF y AVIF cuando el formato está disponible en Pillow.
- Reconoce recursos como `logo.png`, `portada.jpg`, `whatsapp.png`, `instagram.png`, `sello_organico.png`, `sello_vegano.png` y `sello_singluten.png`.
- Permite portadas de categoría con nombres normalizados, por ejemplo `JUGOS_CLASICOS.jpg`.
- Conserva por defecto el comportamiento histórico de detección de sellos. También ofrece el modo `explicit`, que muestra solamente atributos declarados expresamente en la planilla.

### 🖥️ Herramientas de escritorio

- Interfaz gráfica local con Tkinter; no necesita navegador ni servidor web.
- Selección de planilla, fotos, perfil, orientaciones y carpeta de salida.
- Validación, previsualización PDF y generación definitiva.
- Historial local de generaciones recientes.
- Cada ejecución crea una carpeta nueva con fecha y nombre de la planilla para no sobrescribir catálogos anteriores.
- Informe `informe_validacion.json` con errores, advertencias, exclusiones y cantidad de productos listos.

---

## 🚀 Cómo empezar

### 1. Descargar y abrir

1. Entrá a [Descargas](DESCARGAS.md) y elegí el paquete para tu equipo.
2. Extraé el ZIP de GitHub Actions. Dentro encontrarás el ZIP de la aplicación; extraé también ese segundo ZIP.
3. En Mac, abrí `DeLaBuenaCatalogos.app`.
4. En Windows, conservá completa la carpeta `DeLaBuenaCatalogos`, incluida `_internal`, y ejecutá `DeLaBuenaCatalogos.exe`.

### 2. Preparar la planilla y las fotos

Dejá la planilla y la carpeta `Fotos/` en una misma carpeta de trabajo. La aplicación detecta esa carpeta automáticamente o podés seleccionarla desde la interfaz.

### 3. Validar y generar

1. Seleccioná tu planilla Excel o CSV.
2. Elegí el perfil comercial y los formatos PDF.
3. Pulsá **Validar planilla** y revisá errores, advertencias y exclusiones.
4. Usá **Previsualizar PDF** para revisar el diseño.
5. Pulsá **Generar catálogo** y confirmá las exclusiones, si las hubiera.

La carpeta de salida predeterminada es `Documentos/De La Buena/Catálogos`. Cada generación se guarda en una carpeta independiente.

---

## 📊 Formato de la planilla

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

Los encabezados se normalizan para tolerar diferencias de tildes, mayúsculas y separadores. Si dos columnas representan el mismo dato, la validación lo informa para evitar tomar un valor equivocado.

Para Orgánico, Vegano y Sin TACC se reconocen valores afirmativos como `Sí`, `1`, `TRUE`, `X` y `Apto`, y negativos como `No`, `0` y `FALSE`. Un campo vacío queda como pendiente; no equivale a una confirmación negativa.

### 🧮 Fórmulas e importes

Se interpretan importes con convención argentina. Se admiten fórmulas aritméticas constantes sencillas, por ejemplo `=(2896*1.0911)+0.17`. Por seguridad no se ejecuta `eval`, no se aceptan funciones arbitrarias ni se resuelven referencias a otras celdas. Cuando el precio depende de otra celda, recalculá la planilla en Excel o LibreOffice y guardá los valores antes de importarla.

---

## 🖼️ Fotografías y recursos gráficos

Una estructura de trabajo recomendada:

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

La imagen del producto puede indicarse en la columna `Imagen` o vincularse por SKU. El nombre del archivo se compara sin exigir que la planilla incluya la extensión. Si no se encuentra o la coincidencia es ambigua, la validación lo advierte.

### ✍️ Descripciones por categoría

El archivo opcional `descripciones_categorias.txt` admite una línea por categoría:

```text
JUGO CLASICOS: Sabores clásicos, pureza patagónica.
YERBA MATE: Una selección de yerbas de Misiones.
```

La aplicación busca este archivo junto a la planilla y en las ubicaciones locales configuradas. Hay un [CSV de ejemplo](desktop-app/examples/lista_demo.csv) y un [archivo de descripciones de ejemplo](desktop-app/examples/descripciones_categorias.txt) para probar el formato sin usar datos comerciales.

---

## 📦 Archivos generados

Según el perfil y las opciones elegidas, la aplicación produce:

| Archivo | Contenido |
|---|---|
| `catalogo_vertical.pdf` | Catálogo PDF vertical para celulares |
| `catalogo_horizontal.pdf` | Catálogo PDF apaisado para pantallas grandes |
| `catalogo_completo.csv` | Exportación interna con columnas originales y ruta de imagen |
| `catalogo_productos.csv` | Exportación pública con campos seleccionados |
| `catalogo_comercios.csv` | Exportación para comercios con precio mayorista |
| `informe_validacion.json` | Errores, advertencias y filas excluidas |

Los nombres definitivos pueden incluir una carpeta de salida independiente por generación. El CSV del perfil Interno puede contener costos, márgenes y columnas completas de la planilla original: tratá ese archivo como información comercial confidencial.

---

## ⌨️ Generador original por línea de comandos

El archivo histórico `generador_catalogo.py` permanece en la raíz, separado de la aplicación Tkinter. Para este generador original, la planilla debe incluir `PRODUCTOS`, `CATEGORIA`, `MARCAS` y `PRECIO VTA SUGERIDO`.

### Requisitos

Python y las dependencias `pandas`, `openpyxl`, `Pillow` y `reportlab`.

```bash
python -m pip install pandas openpyxl Pillow reportlab
```

### Uso

Desde la carpeta del proyecto:

```bash
python generador_catalogo.py
```

También podés indicar una planilla concreta:

```bash
python generador_catalogo.py "Lista de precios.xlsx"
```

El generador busca automáticamente un archivo `.xlsx` o `.csv` en la carpeta del script (prioriza nombres que incluyan «lista» o «precios»), o recibe una ruta como argumento. Produce `catalogo_vertical.pdf`, `catalogo_horizontal.pdf` y `catalogo_completo.csv` en esa carpeta. Los recursos gráficos se organizan en `Fotos/`.

---

## 🛠️ Ejecutar desde el código fuente

Requisitos de desarrollo: Python **3.11 o superior** y Tkinter/Tcl-Tk disponible.

### 🍎 macOS

```bash
git clone -b feature/desktop-app-macos-windows https://github.com/JavierGrecco/Generador-de-Catalogo-De-La-Buena.git
cd Generador-de-Catalogo-De-La-Buena/desktop-app

python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
python -m catalogos_app
```

Para compilar en una Mac:

```bash
python -m pip install -e ".[dev,build]"
./scripts/build_mac.sh
```

### 🖥️ Windows 10/11 x64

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

Para compilar en Windows:

```powershell
python -m pip install -e ".[dev,build]"
.\scripts\build_windows.ps1
```

PyInstaller genera cada aplicación en su sistema de destino: macOS se compila en macOS y Windows se compila en Windows.

---

## 🔒 Datos locales y privacidad

El procesamiento de planillas, fotografías y generación de catálogos se realiza en el equipo del usuario. La aplicación no sube esos archivos a un servidor ni necesita conexión a internet para el uso normal, una vez instalada.

La configuración, el historial y la carpeta local de fotos se guardan en:

- **macOS:** `~/Library/Application Support/DeLaBuenaCatalogos/`
- **Windows:** `%APPDATA%\DeLaBuenaCatalogos\`
- **Linux al ejecutar desde el código:** `$XDG_CONFIG_HOME/DeLaBuenaCatalogos/` o `~/.config/DeLaBuenaCatalogos/`

La configuración está en `settings.json`, el historial en `history.sqlite3` y la carpeta local de fotos es `Fotos/`. La salida queda en la carpeta de documentos configurada por la aplicación.

---

## 🧪 Calidad y estado del proyecto

La suite automatizada cubre importación, normalización de encabezados, lectura regional de importes, fórmulas aritméticas seguras, exclusiones, perfiles comerciales, CSV, imágenes, sellos, descripciones extensas, paginación, índice, enlaces/marcadores y ejecución empaquetada.

Los workflows de GitHub Actions prueban el código en Ubuntu, Windows y macOS, y compilan paquetes específicos para:

- 🍎 macOS Apple Silicon (ARM64).
- 🍎 macOS Intel (x86_64).
- 🖥️ Windows x64.

La compilación verifica arquitectura, metadatos de versión, firma ad-hoc de los paquetes Mac, dependencias de Windows y el arranque de prueba `--self-test`. Estas comprobaciones automáticas no sustituyen una prueba visual y funcional en cada equipo.

### Validaciones manuales del piloto 0.3.11

- **MacBook Apple Silicon:** revisar la regresión visual con la planilla y carpeta `Fotos` reales, incluidos el espaciado de «Descripción:», índice, páginas, fotografías y peso final.
- **Windows 10/11:** primera prueba manual con una copia local de la planilla y la carpeta `Fotos`.
- Comparar los catálogos PDF/CSV con el generador original antes de aprobar la distribución.

El desarrollo se mantiene en la rama `feature/desktop-app-macos-windows`. La PR continúa en borrador; no se modifica `main` ni se hace merge hasta completar las validaciones manuales y recibir aprobación expresa.

---

## 📚 Documentación

- [⬇️ Descargas 0.3.11](DESCARGAS.md)
- [📘 Guía técnica de la aplicación](DESKTOP_APP.md)
- [🍎 Prueba de regresión en MacBook](MACBOOK_TESTING.md)
- [🖥️ Prueba manual en Windows](WINDOWS_TESTING.md)
- [✅ Checklist de validación del piloto](desktop-app/CHECKLIST_PILOTO.md)
- [🔄 Migración y paridad con el generador original](desktop-app/MIGRACION_DESDE_REPOSITORIO.md)
- [📝 Historial de cambios](desktop-app/CHANGELOG.md)

<p align="center"><strong>De La Buena · Herramientas para trabajar mejor con tus productos.</strong></p>
