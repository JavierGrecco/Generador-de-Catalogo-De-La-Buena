# Generador de Catálogos De La Buena

Aplicación local para generar catálogos comerciales en PDF a partir de planillas Excel o CSV. Se conserva el generador original por terminal y se suma una aplicación de escritorio con prioridad macOS y compatibilidad prevista para Windows.

## Aplicación de escritorio

La primera entrega de escritorio está disponible en [releases/DeLaBuenaCatalogos-Desktop-src-0.3.0.tar.zst](releases/DeLaBuenaCatalogos-Desktop-src-0.3.0.tar.zst). Incluye código fuente, pruebas, scripts de ejecución y construcción, ejemplos y workflows de GitHub Actions.

Ver la [guía de instalación y uso](DESKTOP_APP.md).

### Funcionalidades

- Interfaz local con Tkinter: no inicia un servidor web ni requiere Internet durante el uso normal.
- De La Buena está precargado como negocio predeterminado.
- Importación de Excel (.xlsx/.xlsm) y CSV con detección de encabezados habituales del negocio.
- Validación de productos, SKU, precios y datos faltantes antes de generar.
- Asociación de imágenes por SKU o referencia, con advertencias para ausencias o coincidencias ambiguas.
- Perfiles Público y Comercios. El perfil Comercios exige precio mayorista explícito.
- Costos y márgenes internos no se publican en los PDF ni en el CSV público.
- Atributos Orgánico, Vegano y Sin TACC basados en columnas explícitas; un dato vacío queda pendiente.
- PDF vertical y horizontal, índice con páginas y enlaces, previsualización, CSV e informe de validación.
- Historial local y carpetas de salida con fecha/hora para no sobrescribir catálogos anteriores.

### Inicio rápido en macOS

Requiere Python 3.11 o superior.

~~~bash
mkdir -p ~/DeLaBuenaCatalogos
tar --zstd -xf releases/DeLaBuenaCatalogos-Desktop-src-0.3.0.tar.zst -C ~/DeLaBuenaCatalogos
cd ~/DeLaBuenaCatalogos/de-la-buena-desktop
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e '.[dev]'
python -m catalogos_app
~~~

También está disponible scripts/run_mac.sh, que prepara el entorno y ejecuta la aplicación.

### Inicio rápido en Windows

Requiere Python 3.11 o superior. En PowerShell:

~~~powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
python -m catalogos_app
~~~

Los scripts de compilación deben ejecutarse en el sistema operativo objetivo.

### Pruebas

~~~bash
python -m pytest -q
~~~

La suite de la versión 0.3.0 contiene 18 pruebas automatizadas. Los workflows de GitHub Actions están en .github/workflows/.

## Generador original por terminal

Se conserva generador_catalogo.py para no interrumpir el flujo existente.

~~~bash
pip install pandas openpyxl reportlab pillow
python generador_catalogo.py "Lista Productos.xlsx"
~~~

El script original busca la carpeta Fotos junto a la planilla y genera catálogo vertical, horizontal y CSV.

## Datos y recursos

No se incluyen listas comerciales reales ni fotografías privadas en el repositorio. Los ejemplos son ficticios. Colocá el logo, fotografías y sellos autorizados en assets/Fotos/ para la aplicación de escritorio, o en Fotos/ junto al Excel para el generador original.

## Próximos pasos

1. Probar con la planilla y los recursos reales de De La Buena.
2. Comparar el diseño generado con el catálogo comercial vigente.
3. Probar macOS Apple Silicon y, si sigue en uso, Intel.
4. Ejecutar suite y empaquetado en Windows.
5. Publicar instaladores firmados y notarizados luego de validar el flujo.

Esta entrega es código fuente de piloto, no un instalador de producción.

## Licencia

El README anterior mostraba un badge MPL-2.0, pero se debe confirmar y agregar el archivo de licencia correspondiente antes de redistribuir el proyecto.