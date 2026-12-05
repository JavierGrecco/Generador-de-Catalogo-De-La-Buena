<div align="center">
  <img src="assets/brand/delabuena-logo.jpg" width="116" alt="Sello De La Buena">
  <h1>DE LA BUENA · CATÁLOGOS</h1>
  <p><strong>Sabores que hacen bien.</strong></p>
  <img src="../assets/brand/cover.svg" width="100%" alt="Identidad visual De La Buena">
  <p>Aplicación de escritorio · macOS y Windows · Versión 0.3.12</p>
  <p><a href="../DESCARGAS.md"><strong>Descargar la aplicación</strong></a> · <a href="../DESKTOP_APP.md">Guía de uso</a> · <a href="../assets/brand/BRAND.md">Identidad visual</a></p>
</div>

---

## Qué es

Una aplicación local para transformar una planilla de productos en catálogos PDF claros, organizados y preparados para cada público. No abre páginas web, no inicia servidores y procesa planillas e imágenes en el equipo.

Se conserva el generador original `generador_catalogo.py` en la raíz del repositorio. La aplicación de escritorio es una herramienta independiente y no lo reemplaza.

## Identidad visual

La interfaz utiliza el sello original de De La Buena, verde bosque, crema, miel y terracota. La cabecera de marca, las tarjetas de trabajo, las acciones y los estados de validación siguen un mismo lenguaje visual.

El recurso integrado `assets/brand/delabuena-logo.jpg` se incorpora al paquete de escritorio y también se usa como icono de ventana. Los scripts de build generan los iconos nativos de macOS y Windows desde el mismo sello.

La guía de paleta y aplicaciones está en [Identidad visual](../assets/brand/BRAND.md).

## Qué incluye

- Interfaz Tkinter para seleccionar planilla, imágenes, perfil comercial y formatos PDF.
- Importación de Excel `.xlsx` / `.xlsm` y CSV, con detección de encabezados equivalentes y lectura de formatos numéricos argentinos.
- Validación previa de columnas, nombres, categorías, precios, SKU repetidos y atributos pendientes.
- Exclusiones transparentes y confirmadas antes de generar; informe JSON por fila y campo.
- Portadas de categoría, paleta corporativa, fichas con fotografías, sellos gráficos y descripciones.
- Títulos de categoría que se adaptan al ancho disponible sin recortes.
- Paginación compacta, separación entre productos e índice real con enlaces y marcadores.
- Tres perfiles comerciales: Interno De La Buena, Público y Comercios.
- CSV interno completo, CSV público y CSV para comercios con reglas separadas.
- Previsualización, historial SQLite local y carpeta nueva por generación.

## Descargas

Los paquetes para [Mac Apple Silicon, Mac Intel y Windows x64](../DESCARGAS.md) se publican en GitHub Actions y se conservan durante 90 días.

- [Mac Apple Silicon (ARM64)](../DESCARGAS.md#mac--apple-silicon-arm64)
- [Mac Intel (x86_64)](../DESCARGAS.md#mac--intel-x86_64)
- [Windows 10/11 x64](../DESCARGAS.md#windows--64-bits-x64)

## Requisitos y desarrollo

Python 3.11 o superior y Tkinter/Tcl-Tk disponible. Dependencias de runtime: `openpyxl`, `Pillow` y `reportlab`.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"
python -m pytest -q
python -m catalogos_app
```

En Windows, crear el entorno con `py -3.11 -m venv .venv` y activar `.venv\Scripts\Activate.ps1`.

## Empaquetado

PyInstaller se ejecuta en el sistema operativo de destino. Los scripts generan el icono nativo a partir del logo de marca, incluyen los recursos gráficos y verifican la aplicación compilada.

macOS:

```bash
python -m pip install -e ".[dev,build]"
./scripts/build_mac.sh
```

Windows:

```powershell
python -m pip install -e ".[dev,build]"
.\scripts\build_windows.ps1
```

## Datos locales

La configuración y el historial permanecen en el directorio de datos del usuario. Los archivos de entrada y salida no se envían a servidores.

- macOS: `~/Library/Application Support/DeLaBuenaCatalogos/`
- Windows: `%APPDATA%\DeLaBuenaCatalogos\`
- Linux: `$XDG_CONFIG_HOME/DeLaBuenaCatalogos/` o `~/.config/DeLaBuenaCatalogos/`

La guía completa de uso y los protocolos de prueba están en el [repositorio principal](../README.md).
