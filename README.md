<div align="center">
  <img src="desktop-app/assets/brand/delabuena-logo.jpg" width="148" alt="Sello original De La Buena">
  <h1>DE LA BUENA · CATÁLOGOS</h1>
  <p><strong>Sabores que hacen bien.</strong></p>
  <img src="assets/brand/cover.svg" width="100%" alt="De La Buena — productos elegidos con cuidado">
  <p><strong>De una lista de productos a una presentación comercial cuidada.</strong></p>
  <p>Una herramienta propia de De La Buena para ordenar productos, vincular fotografías y crear catálogos PDF listos para revisar, compartir o trabajar con comercios.</p>
  <p>
    <img src="https://img.shields.io/badge/Aplicaci%C3%B3n-0.3.12-1E4A2E?style=for-the-badge" alt="Aplicación 0.3.12">
    <img src="https://img.shields.io/badge/macOS-Apple_Silicon_%26_Intel-1E4A2E?style=for-the-badge&logo=apple&logoColor=white" alt="macOS">
    <img src="https://img.shields.io/badge/Windows-10%2F11_x64-1E4A2E?style=for-the-badge&logo=windows&logoColor=white" alt="Windows">
    <img src="https://img.shields.io/badge/PDF-Vertical_%2F_Horizontal-DF5F14?style=for-the-badge&logo=adobeacrobatreader&logoColor=white" alt="PDF">
    <img src="https://img.shields.io/badge/Procesamiento-Local-6F8D55?style=for-the-badge" alt="Procesamiento local">
  </p>
  <p>
    <a href="DESCARGAS.md"><strong>⬇️ Descargar la aplicación</strong></a> ·
    <a href="DESKTOP_APP.md">Guía de uso</a> ·
    <a href="assets/brand/BRAND.md">Identidad visual</a> ·
    <a href="desktop-app/CHANGELOG.md">Cambios</a>
  </p>
</div>

---

## 📋 Contenido

- [Identidad De La Buena](#-identidad-de-la-buena)
- [Qué es De La Buena Catálogos](#-qué-es-de-la-buena-catálogos)
- [Descargas](#-descargas)
- [Flujo de trabajo](#-flujo-de-trabajo)
- [Qué incluye](#-qué-incluye)
- [Perfiles comerciales](#-perfiles-comerciales)
- [Planilla y fotografías](#-planilla-y-fotografías)
- [Archivos generados](#-archivos-generados)
- [Privacidad y datos locales](#-privacidad-y-datos-locales)
- [Generador original](#-generador-original)
- [Desarrollo y validaciones](#-desarrollo-y-validaciones)
- [Contribuir y mantenimiento](#-contribuir-y-mantenimiento)
- [Documentación](#-documentación)

---

## 🌿 Identidad De La Buena

La identidad visual parte del sello original del negocio y del mensaje **«Sabores que hacen bien»**. El lenguaje gráfico combina verde bosque, crema, miel y terracota: una estética cálida, natural y ordenada que deja que los productos sean protagonistas.

- **Sello original:** mate, miel y alimentos como símbolo principal de la marca.
- **Verde bosque:** transmite confianza y aporta estructura.
- **Miel y terracota:** recuperan los acentos cálidos del logo.
- **Crema y blanco cálido:** mantienen una lectura tranquila y clara.
- **Hojas, frutos y frascos:** elementos secundarios para acompañar, nunca competir con las fotografías de producto.

La paleta y las reglas de aplicación están documentadas en la [guía de identidad visual](assets/brand/BRAND.md). El logo original no se redibuja ni se deforma: se utiliza como sello de producto.

## 🍃 Qué es De La Buena Catálogos

De La Buena Catálogos convierte una planilla Excel o CSV en una presentación comercial organizada. La aplicación permite controlar los datos antes de generar, asociar las fotografías disponibles, elegir el público al que se dirige el catálogo y revisar el resultado en PDF.

La herramienta funciona localmente en **macOS Apple Silicon, macOS Intel y Windows 10/11 x64**. No requiere instalar Python para usar los paquetes de escritorio.

## ⬇️ Descargas

**Versión de escritorio: 0.3.12**

| Plataforma | Equipo | Descarga |
|:---:|---|:---:|
| 🍎 | **Mac Apple Silicon** · M1, M2, M3, M4 y posteriores | [Descargar ARM64](DESCARGAS.md#mac--apple-silicon-arm64) |
| 🍎 | **Mac Intel** · procesadores Intel | [Descargar x86_64](DESCARGAS.md#mac--intel-x86_64) |
| 🖥️ | **Windows 10/11** · 64 bits | [Descargar x64](DESCARGAS.md#windows--64-bits-x64) |

[**Abrir la guía de descargas, apertura y verificación →**](DESCARGAS.md)

Los paquetes de macOS tienen firma ad-hoc verificada, pero no certificado Developer ID ni notarización de Apple. Windows todavía no tiene firma Authenticode. Los sistemas pueden mostrar advertencias para aplicaciones sin firma comercial; seguí las instrucciones de la guía y no desactives Gatekeeper ni Microsoft Defender.

## 🧭 Flujo de trabajo

La aplicación organiza las tareas en un recorrido sencillo y visible:

```mermaid
flowchart LR
    A["📊 Planilla Excel / CSV"] --> B["✓ Validar datos"]
    B --> C["🖼️ Asociar fotografías"]
    C --> D["⚙️ Elegir perfil y formato"]
    D --> E["👀 Previsualizar"]
    E --> F["📄 Generar catálogo"]
    classDef brand fill:#E7EEE3,stroke:#1E4A2E,color:#173723
    classDef warm fill:#FBE5C0,stroke:#DF5F14,color:#4A301C
    class A,B,C,D brand
    class E,F warm
```

La validación identifica errores, advertencias y filas excluidas antes de generar. Podés corregir la planilla, volver a validarla y revisar la previsualización antes de crear los archivos definitivos.

## ✨ Qué incluye

### 📊 Importación y validación

- Importa Excel `.xlsx`, `.xlsm` y CSV.
- Reconoce encabezados equivalentes aunque cambien tildes, mayúsculas o separadores.
- Interpreta importes con formato regional argentino, por ejemplo `1.234,56`.
- Revisa productos, categorías, precios, SKU, marcas e información de atributos.
- Distingue errores bloqueantes, advertencias y filas excluidas.
- Solicita confirmación antes de generar cuando hay filas excluidas; el informe JSON conserva el detalle.

### 📄 Catálogos PDF

- **Vertical:** cómodo para compartir y consultar en teléfonos.
- **Horizontal:** pensado para tablets y pantallas grandes.
- Portada con identidad De La Buena, logo, eslogan y datos de contacto.
- Portadas de categoría con fotografía propia cuando existe o con la paleta corporativa.
- Fichas con imagen, nombre, marca, tamaño, presentación, precios habilitados, atributos y descripción.
- Descripciones introductorias por categoría desde `descripciones_categorias.txt`.
- Índice paginado, enlaces internos y marcadores que apuntan a la página real de cada categoría.
- Paginación compacta para aprovechar el espacio libre sin dejar encabezados aislados.
- Títulos largos de categoría que se ajustan al ancho, con líneas centradas y sin recortes.
- Separación visual moderada entre las opciones de una misma categoría.

### 🖼️ Fotografía y sellos

- Detección de una carpeta `Fotos/` junto a la planilla o selección manual de otra carpeta.
- Asociación de imágenes por referencia en la columna `Imagen` y, como alternativa, por SKU.
- Portadas de categoría con nombres normalizados, por ejemplo `JUGOS_CLASICOS.jpg`.
- Sellos Orgánico, Vegano y Sin TACC con el comportamiento histórico del generador; puede configurarse el modo explícito para evitar inferencias.
- JPG/JPEG, PNG, WEBP, TIFF, BMP, GIF y AVIF cuando el formato está disponible en Pillow.

### 🧰 Herramientas de escritorio

- Interfaz gráfica local para elegir planilla, fotos, perfil, formatos y carpeta de salida.
- Validación previa, previsualización e historial local de generaciones.
- Una carpeta nueva por generación para no sobrescribir catálogos anteriores.
- Informe `informe_validacion.json` con errores, advertencias y exclusiones.

## 🏷️ Perfiles comerciales

La aplicación mantiene reglas de información separadas para cada destinatario:

| Perfil | Qué aparece en el PDF | CSV |
|---|---|---|
| **Interno De La Buena** · predeterminado | Compra, venta sugerida y margen declarado cuando están disponibles | `catalogo_completo.csv`: conserva columnas originales y agrega `RUTA_IMAGEN` |
| **Público** | Información destinada al consumidor y precio público; no muestra costos ni márgenes internos | `catalogo_productos.csv`: campos públicos seleccionados |
| **Comercios** | Precio mayorista explícito | `catalogo_comercios.csv`: campos comerciales seleccionados |

El perfil Comercios exige un precio mayorista válido para cada producto. Nunca reemplaza un precio mayorista faltante por el precio público. Los perfiles Público y Comercios no exponen costos ni márgenes internos.

## 📋 Planilla y fotografías

Columnas obligatorias habituales:

| Columna | Uso |
|---|---|
| `PRODUCTOS` | Nombre del producto |
| `CATEGORIA` | Categoría donde se agrupa |
| `PRECIO VTA SUGERIDO` | Precio público positivo |

Columnas recomendadas: `SKU`, `MARCAS`, `PRECIO NEGOCIO`, `GANANCIA`, `PRECIO COMERCIO`, `TAMAÑO`, `PRESENTACION`, `DESCRIPCION`, `Imagen`, `ORGANICO`, `VEGANO` y `SIN TACC`.

Estructura de trabajo sugerida:

```text
Catalogo/
├── Lista de precios.xlsx
├── descripciones_categorias.txt   (opcional)
└── Fotos/
    ├── logo.png                   (opcional para el PDF)
    ├── portada.jpg                (opcional)
    ├── whatsapp.png               (opcional)
    ├── instagram.png              (opcional)
    ├── sello_organico.png         (opcional)
    ├── sello_vegano.png           (opcional)
    ├── sello_singluten.png        (opcional)
    ├── JUGOS_CLASICOS.jpg         (portada de categoría)
    └── SKU-001.jpg                (foto de producto)
```

Hay una [planilla de ejemplo](desktop-app/examples/lista_demo.csv) y un [archivo de descripciones de ejemplo](desktop-app/examples/descripciones_categorias.txt) para probar sin usar información comercial real.

## 📦 Archivos generados

| Archivo | Contenido |
|---|---|
| `catalogo_vertical.pdf` | Catálogo PDF vertical |
| `catalogo_horizontal.pdf` | Catálogo PDF horizontal |
| `catalogo_completo.csv` | Exportación interna con columnas originales y ruta de imagen |
| `catalogo_productos.csv` | Exportación pública |
| `catalogo_comercios.csv` | Exportación para comercios |
| `informe_validacion.json` | Errores, advertencias y exclusiones |

El CSV del perfil Interno puede contener costos, márgenes y columnas completas de la planilla original: tratá ese archivo como información comercial confidencial.

## 🔒 Privacidad y datos locales

Las planillas, fotografías y catálogos se procesan en el equipo. La aplicación no sube esos archivos a un servidor ni necesita conexión a internet para el uso normal.

- **macOS:** `~/Library/Application Support/DeLaBuenaCatalogos/`
- **Windows:** `%APPDATA%\DeLaBuenaCatalogos\`
- **Linux al ejecutar desde el código:** `$XDG_CONFIG_HOME/DeLaBuenaCatalogos/` o `~/.config/DeLaBuenaCatalogos/`

La configuración se guarda en `settings.json`, el historial en `history.sqlite3` y las fotos locales en `Fotos/`.

## ⌨️ Generador original

El archivo histórico `generador_catalogo.py` permanece en la raíz del repositorio, separado de la aplicación Tkinter. Puede seguir utilizándose por línea de comandos con Python:

```bash
python -m pip install pandas openpyxl Pillow reportlab
python generador_catalogo.py "Lista de precios.xlsx"
```

La aplicación nueva no reemplaza ni sobrescribe el generador histórico. Se mantiene intacto mientras se termina de validar la paridad funcional.

## 🧪 Desarrollo y validaciones

Requisitos: Python 3.11 o superior y Tkinter/Tcl-Tk.

```bash
cd desktop-app
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"
python -m pytest -q
python -m catalogos_app
```

En cada PR, GitHub Actions prueba Ubuntu (Python 3.11 y 3.12), Windows (3.11) y macOS (3.11). Los paquetes se construyen en runners nativos para macOS ARM64, macOS Intel y Windows x64.

El desarrollo se centraliza en `main`. Para incorporar cambios, abrí una rama de trabajo y una PR; consultá el [proceso de contribución y mantenimiento](CONTRIBUTING.md).

## 📚 Documentación

- [⬇️ Descargas e instrucciones](DESCARGAS.md)
- [📘 Guía de uso de la aplicación](DESKTOP_APP.md)
- [🍎 Prueba de regresión en MacBook](MACBOOK_TESTING.md)
- [🖥️ Prueba manual en Windows](WINDOWS_TESTING.md)
- [🎨 Guía de identidad visual](assets/brand/BRAND.md)
- [📝 Historial de cambios](desktop-app/CHANGELOG.md)
- [🤝 Contribuir y mantenimiento](CONTRIBUTING.md)
- [✅ Checklist de validación](desktop-app/CHECKLIST_PILOTO.md)

<div align="center">
  <p><strong>De La Buena · Herramientas para presentar mejor lo que elegimos.</strong></p>
  <p><em>Sabores que hacen bien.</em></p>
</div>
