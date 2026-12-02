# Generador de Catálogos De La Buena

Herramienta local para generar catálogos comerciales en PDF desde planillas Excel o CSV. Se conserva el generador original por terminal y se incorpora una aplicación de escritorio local, sin servidor web, con De La Buena como configuración predeterminada.

## Aplicación de escritorio (v0.3.0)

El código fuente está en `releases/source-v0.3.0/` dividido en 9 fragmentos Base64 para evitar truncamientos de archivos binarios al publicarlo. **Descargar los 9 fragmentos completos** y reconstruir el archivo con las instrucciones de [DESKTOP_APP.md](DESKTOP_APP.md). El SHA-256 esperado del archivo reconstruido es:

`c483aa6a0c335c359bacb43e6af1160a51ec7edda8e1c504cc909e29a7edd165`

### Qué incluye

- Interfaz local Tkinter: no abre una página ni inicia un servidor.
- Datos e identidad de De La Buena precargados.
- Importación Excel (.xlsx/.xlsm) y CSV.
- Validación de productos, SKU y precios.
- Asociación de imágenes por SKU o referencia.
- Perfiles Público y Comercios; el perfil Comercios requiere precio comercial explícito.
- Costos y márgenes internos excluidos de PDF y CSV de salida.
- Atributos Orgánico, Vegano y Sin TACC basados en columnas explícitas; los campos vacíos quedan pendientes, sin inferencias.
- Catálogos PDF vertical y horizontal, índice con páginas, previsualización, CSV e informe de validación.
- Historial local SQLite y carpetas de salida con fecha/hora.
- Pruebas automatizadas y workflows de GitHub Actions para macOS, Windows y Ubuntu.

### Inicio rápido en macOS

Requiere Python 3.11 o superior. Los comandos de reconstrucción y ejecución están en [DESKTOP_APP.md](DESKTOP_APP.md).

### Inicio rápido en Windows

Se prevé ejecución y compilación nativas con Python 3.11+ y PyInstaller. Ver [DESKTOP_APP.md](DESKTOP_APP.md).

### Pruebas

```bash
python -m pip install -e ".[dev]"
python -m pytest -q
```

La versión 0.3.0 contiene 18 pruebas que pasan en el entorno de desarrollo utilizado para esta entrega. La CI remota deberá confirmar el comportamiento en sus runners macOS y Windows.

## Generador original por terminal

Se conserva `generador_catalogo.py` para no interrumpir el flujo previo:

```bash
pip install pandas openpyxl reportlab pillow
python generador_catalogo.py "Lista Productos.xlsx"
```

El generador original busca `Fotos/` junto a la planilla y produce PDF vertical, PDF horizontal y CSV.

## Datos y recursos

No se suben listas comerciales reales ni fotos privadas. Los ejemplos son ficticios. Colocá logo, fotografías y sellos autorizados en `assets/Fotos/` para la app de escritorio o en `Fotos/` junto al Excel para el generador original.

## Próximos pasos antes de producción

1. Validar con la planilla, el logo y las fotografías reales de De La Buena.
2. Comparar el diseño de salida con el catálogo vigente.
3. Probar en macOS Apple Silicon y Windows.
4. Corregir diferencias visuales y confirmar los instaladores nativos.
5. Confirmar y agregar la licencia: el README histórico mostraba un badge MPL-2.0, pero no hay un archivo LICENSE en la rama original.
