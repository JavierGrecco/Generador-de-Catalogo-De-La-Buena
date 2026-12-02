# Generador-de-Catalogo-De-La-Buena
Genera catálogos profesionales en PDF a partir de una lista de productos en Excel. Ordena por categoría y marca, incluye portada, índice, precios, sellos de atributos y dos formatos (vertical y apaisado).

# Generador-de-Catalogo-De-La-Buena

![](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white) ![](https://img.shields.io/badge/Windows-0078D6?style=for-the-badge&logo=windows&logoColor=white) ![](https://img.shields.io/badge/Linux-FCC624?style=for-the-badge&logo=linux&logoColor=white) ![](https://img.shields.io/badge/macOS-000000?style=for-the-badge&logo=apple&logoColor=white) ![](https://img.shields.io/badge/Excel-217346?style=for-the-badge&logo=microsoftexcel&logoColor=white) ![](https://img.shields.io/badge/CSV-217346?style=for-the-badge&logo=csv&logoColor=white) ![](https://img.shields.io/badge/PDF-FF0000?style=for-the-badge&logo=adobeacrobatreader&logoColor=white) ![](https://img.shields.io/badge/License-MPL%202.0-orange?style=for-the-badge)

## 📋 Tabla de Contenidos
- [:computer: Aplicación de escritorio](#aplicación-de-escritorio)
- [:sparkles: Características](#características)
- [:clipboard: Requisitos](#requisitos)
- [:computer: Instalación por sistema operativo](#instalación-por-sistema-operativo)
- [:computer: Windows](#windows)
- [:computer: Linux](#linux)
- [:computer: macOS](#macos)
- [:file_folder: Estructura de archivos](#estructura-de-archivos)
- [:bar_chart: Formato de los datos](#formato-de-los-datos)
- [:page_facing_up: Archivo de descripciones por categoría (opcional)](#archivo-de-descripciones-por-categoría-opcional)
- [:rocket: Uso](#uso)
- [:package: Resultados](#resultados)
- [:art: Personalización](#personalización)
- [:memo: Notas adicionales](#notas-adicionales)

Genera catálogos profesionales en PDF a partir de una lista de productos en Excel. Ordena por categoría y marca, incluye portada, índice, precios, sellos de atributos y dos formatos (vertical y apaisado).
## :computer: Aplicación de escritorio

> **De La Buena Catálogos Desktop — v0.3.4**
>
> Aplicación local para macOS, con compatibilidad prevista para Windows. No es una página web, no inicia un servidor y funciona sin conexión durante el uso normal, después de instalar sus dependencias.
>
> **✨ Conserva lo que ya hacía el generador original y suma herramientas de escritorio**
>
> - 🧾 Importación de Excel/CSV y validación de productos, categorías y precios; las filas incompletas y SKU duplicados posteriores se excluyen sin perder los productos válidos.
> - ✅ Antes de generar, la aplicación solicita confirmar las filas excluidas y registra cada caso en el informe de control. Las filas sin nombre o precio de venta válido se excluyen con advertencias, sin descartar el resto; las categorías vacías usan «Sin categoría».
> - 🖼️ Detección automática de la carpeta Fotos junto a la planilla y asociación por SKU o referencia.
> - 🗂️ Portadas por categoría: imagen específica o paleta corporativa histórica de 14 colores.
> - 🏷️ Sellos gráficos Orgánico, Vegano y Sin TACC, con las reglas históricas de De La Buena activas por defecto y modo explícito opcional.
> - 💰 **Interno De La Buena es el perfil predeterminado**: conserva Compra, Venta sugerida y Margen declarado cuando existen.
> - 🛍️ Público y Comercios son perfiles adicionales, no reemplazan el catálogo interno. Los datos internos no se publican en esos perfiles.
> - 📄 PDF vertical y horizontal, índice paginado, descripciones por categoría, previsualización y control de errores.
> - 📦 El CSV Interno conserva las columnas y valores de origen y agrega RUTA_IMAGEN; Público y Comercios exportan campos filtrados.
> - 🕘 Historial local de generaciones y carpetas de salida que no sobrescriben catálogos anteriores.
>
> **🍎 Instalación y uso**
>
> La [guía de escritorio](DESKTOP_APP.md) explica cómo iniciar la aplicación desde el código versionado y compilar los paquetes nativos en macOS y Windows.
>
> **🧪 Estado:** versión piloto 0.3.4. La suite contiene 42 pruebas automatizadas. En cada PR se prueban Ubuntu (Python 3.11/3.12), Windows (3.11) y macOS 15 Intel (3.11). Los jobs macOS solo se reintentan hasta 3 veces cuando GitHub los cancela sin asignar runner ni ejecutar pasos; los errores de código no se reintentan. La compatibilidad extendida cubre Windows 3.12. Cada actualización de la rama de prueba activa el empaquetado nativo para macOS ARM64, macOS Intel y Windows x64; los paquetes se descargan desde GitHub Actions cuando el workflow finaliza correctamente. La carpeta desktop-app/ es la fuente de trabajo; el paquete comprimido anterior se conserva como respaldo. Antes de producción hay que validar la planilla, el logo, las fotografías, los sellos y las tipografías reales de De La Buena.
>
> [➡️ Ver guía de instalación y uso](DESKTOP_APP.md)
>
> [🧪 Protocolo de prueba local en MacBook antes del merge](MACBOOK_TESTING.md)
## :sparkles: Características

- Detección automática del archivo de datos (`.xlsx` o `.csv`).

- Interpretación de fórmulas simples de Excel para precios de costo.

- Ordenamiento alfabético automático: **categoría → marca → producto**.

- Dos versiones de salida:

- `catalogo_vertical.pdf` optimizado para celulares.

- `catalogo_horizontal.pdf` optimizado para tablets y notebooks.

- Portada con logo, eslogan y datos de contacto (WhatsApp e Instagram).

- Paleta de colores rotativa por categoría.

- Sellos automáticos: orgánico, vegano, sin gluten / sin TACC.

- Texto de presentación por categoría desde archivo `.txt` externo.

- Exportación a `catalogo_completo.csv` lista para Google Sheets.
## :clipboard: Requisitos

| Componente       | Descripción                          |

|------------------|--------------------------------------|

| Python           | 3.9 o superior                       |

| Dependencias     | pandas, openpyxl, reportlab, Pillow  |

Instalación única:

```bash
pip install pandas openpyxl reportlab pillow
```
## :computer: Instalación por sistema operativo
## :computer: Windows

Instalar Python desde python.org. Marcar "Add Python to PATH" durante la instalación.

Abrir cmd y ejecutar:

```cmd
pip install pandas openpyxl reportlab pillow

Colocar el script, el archivo de datos y la carpeta Fotos en el mismo directorio.

Navegar a esa carpeta y ejecutar:

cmd

python generador_catalogo.py
```
## :computer: Linux

```bash
sudo apt update && sudo apt install python3 python3-pip   # Debian/Ubuntu

pip3 install pandas openpyxl reportlab pillow

cd /ruta/a/tu/carpeta

python3 generador_catalogo.py
```
## :computer: macOS

```bash
brew install python@3.10   # recomendado

pip3 install pandas openpyxl reportlab pillow

cd /Users/tu_usuario/Desktop/catalogo

python3 generador_catalogo.py
```
## :file_folder: Estructura de archivos

```text
catalogo/

├── generador_catalogo.py

├── LISTA PRECIOS COMERCIOS.xlsx   (o cualquier .xlsx / .csv)

├── descripciones_categorias.txt   (opcional)

├── Fotos/

│   ├── logo.png

│   ├── portada.jpg                (opcional)

│   ├── whatsapp.png               (opcional)

│   ├── instagram.png              (opcional)

│   ├── sello_organico.png

│   ├── sello_vegano.png

│   ├── sello_singluten.png

│   └── ... (imágenes de productos)

└── fonts/                         (opcional)

└── Montserrat-Regular.ttf
```
## :bar_chart: Formato de los datos

El archivo Excel o CSV debe incluir las siguientes columnas:

Columna Obligatoria Descripción

Categoria Sí Nombre de la categoría

Productos Sí Nombre del producto

Marcas Sí Marca

PRECIO VTA SUGERIDO Sí Precio de venta sugerido

PRECIO NEGOCIO No Precio de costo (puede contener fórmulas)

GANANCIA No Porcentaje decimal (ej. 0.2)

TAMAÑO No Presentación (1000 ML, 500 GR, etc.)

PRESENTACION No Cantidad por caja o pack

Imagen No Nombre del archivo en Fotos/ sin extensión

Descripcion No Texto libre con la descripción del producto

Si PRECIO NEGOCIO contiene una fórmula, el script intenta evaluarla. Si falla, muestra una advertencia y pide convertir la celda a valor.
## :page_facing_up: Archivo de descripciones por categoría (opcional)

Crear descripciones_categorias.txt con una línea por categoría:

```text
JUGO CLASICOS: Sabores clásicos, pureza patagónica. Jugos 100% exprimidos sin TACC.

YERBA MATE: La mejor selección de yerbas de Misiones.

Si el archivo no existe, las categorías no mostrarán texto adicional.
```
## :rocket: Uso

Ejecutar desde la terminal en la carpeta donde están los archivos. El script detecta automáticamente el archivo de datos. Si hay varios, elige el que contenga "lista" o "precios" en el nombre.

```bash
# macOS / Linux

python3 generador_catalogo.py

# Windows

python generador_catalogo.py

Especificar un archivo concreto:

bash

python3 generador_catalogo.py "Lista Productos.xlsx"
```
## :package: Resultados

catalogo_vertical.pdf

catalogo_horizontal.pdf

catalogo_completo.csv
## :art: Personalización

Elemento Dónde se cambia

Eslogan Variable ESLOGAN

Datos de contacto Función _dibujar_portada

Colores corporativos Variables VERDE_CORPORATIVO y DORADO

Paleta de categorías Tupla PALETA_CATEGORIAS

Categorías veganas fijas Tupla CATEGORIAS_VEGANAS_POR_DEFECTO

Tipografía Archivo en fonts/ o función _registrar_fuente_personalizada
## :memo: Notas adicionales

Las imágenes pueden ser .jpg, .png, .webp, .avif, etc.

Los sellos solo se muestran si el archivo correspondiente existe en Fotos/.

"Sin TACC" y "Sin gluten" se unifican en un único sello.

El script funciona sin conexión una vez instaladas las dependencias.

## ⭐ Créditos
Generado automáticamente por la herramienta de generación de README generar readmi de mi repositorio.
