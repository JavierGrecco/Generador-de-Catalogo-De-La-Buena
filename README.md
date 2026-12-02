# Generador de Catálogos De La Buena

Herramienta local para generar catálogos comerciales en PDF desde Excel o CSV. Se conserva el generador original por terminal y se incorpora una aplicación de escritorio local, sin servidor web, con De La Buena como configuración predeterminada.

## Aplicación de escritorio (v0.3.0)

El código fuente está en `releases/source-v0.3.0/` dividido en 11 fragmentos Base64 para que GitHub conserve todos los bytes. Descargá los 11 archivos en el orden indicado en [DESKTOP_APP.md](DESKTOP_APP.md), reconstruí el TAR.ZST y verificá el SHA-256:

`c483aa6a0c335c359bacb43e6af1160a51ec7edda8e1c504cc909e29a7edd165`

### Incluye

- Interfaz local Tkinter: no abre una página ni inicia un servidor web.
- Identidad y datos de De La Buena precargados.
- Importación Excel (.xlsx/.xlsm) y CSV.
- Validación de productos, SKU y precios.
- Asociación de imágenes por SKU o referencia.
- Perfiles Público y Comercios; Comercios requiere precio comercial explícito.
- Costos y márgenes internos excluidos del PDF y CSV público.
- Atributos Orgánico, Vegano y Sin TACC basados en columnas explícitas; los campos vacíos quedan pendientes, sin inferencias.
- Catálogos PDF vertical y horizontal, índice con páginas/enlaces, previsualización, CSV e informe de validación.
- Historial local SQLite, salidas con fecha/hora, pruebas automatizadas y workflows de CI/build para macOS y Windows.

## Instalación

- [Guía de reconstrucción, instalación y uso en macOS y Windows](DESKTOP_APP.md)
- macOS: Python 3.11+, Tkinter y los comandos incluidos en la guía.
- Windows: Python 3.11+, PowerShell y los comandos incluidos en la guía.

## Pruebas

```bash
python -m pip install -e ".[dev]"
python -m pytest -q
```

La suite local de v0.3.0 tiene 18 pruebas aprobadas. GitHub Actions ejecutará la matriz macOS/Windows/Ubuntu al actualizar esta rama y al abrir el PR.

## Generador original por terminal

Se conserva `generador_catalogo.py`:

```bash
pip install pandas openpyxl reportlab pillow
python generador_catalogo.py "Lista Productos.xlsx"
```

El script original busca `Fotos/` junto a la planilla y produce PDF vertical, PDF horizontal y CSV.

## Datos y próximos pasos

No se suben listas comerciales reales ni fotografías privadas. Antes de producción hay que validar con la planilla, logo y fotos reales de De La Buena, comparar el diseño final y probar los binarios nativos. La app macOS todavía no está firmada/notarizada y el ejecutable Windows debe probarse en un equipo real.

El README histórico muestra un badge MPL-2.0, pero no hay un archivo LICENSE en la rama original. Confirmar la licencia antes de redistribuir.
