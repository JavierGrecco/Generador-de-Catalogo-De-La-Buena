# Descargas · De La Buena Catálogos 0.3.6

Esta página reúne los paquetes de escritorio generados y verificados por GitHub Actions para la versión piloto **0.3.6**.

## Elegí tu equipo

| Aplicación | Equipo compatible | Artefacto de GitHub Actions |
|---|---|---|
| **Mac — Apple Silicon (ARM64)** | Mac con Apple M1, M2, M3, M4 y posteriores | `DeLaBuenaCatalogos-macOS-ARM64` |
| **Mac — Intel (x86_64)** | Mac con procesador Intel | `DeLaBuenaCatalogos-macOS-Intel` |
| **Windows — 64 bits (x64)** | Windows 10/11 de 64 bits | `DeLaBuenaCatalogos-Windows-x64` |

**Abrir las descargas del proyecto:** [GitHub Actions · Build desktop packages](https://github.com/JavierGrecco/Generador-de-Catalogo-De-La-Buena/actions/workflows/build-desktop.yml)

En esa página, abrí la ejecución más reciente de la rama `feature/desktop-app-macos-windows` que haya terminado correctamente. En la sección **Artifacts** descargá solamente el paquete que corresponde a tu equipo, usando los nombres de la tabla.

## Cómo extraer y abrir

GitHub Actions descarga cada artefacto dentro de un ZIP contenedor. Dentro de ese ZIP está el ZIP real de la aplicación; por eso hay que extraer dos veces.

### Mac Apple Silicon o Intel

1. Descargá el artefacto correspondiente a tu arquitectura.
2. Extraé el ZIP de GitHub Actions.
3. Dentro encontrarás `DeLaBuenaCatalogos-macOS-arm64.zip` para Apple Silicon o `DeLaBuenaCatalogos-macOS-x86_64.zip` para Intel.
4. Extraé ese segundo ZIP. Aparecerá `DeLaBuenaCatalogos.app`.
5. Mové la aplicación a Aplicaciones o al Escritorio y abrila.

### Windows x64

1. Descargá el artefacto `DeLaBuenaCatalogos-Windows-x64`.
2. Extraé el ZIP de GitHub Actions.
3. Dentro encontrarás `DeLaBuenaCatalogos-Windows-x64.zip`. Extraé ese segundo ZIP.
4. Conservá completa la carpeta `DeLaBuenaCatalogos`, incluidos `DeLaBuenaCatalogos.exe`, `LEEME.txt` y la carpeta `_internal`.
5. Abrí `DeLaBuenaCatalogos.exe` con doble clic.

**No copies el EXE de Windows por separado:** necesita los archivos de `_internal`.

## Requisitos y seguridad

Los paquetes incluyen el runtime y las dependencias necesarias; no hace falta instalar Python para usar la aplicación empaquetada.

- La aplicación procesa planillas, fotos y catálogos localmente.
- El paquete macOS no está firmado ni notarizado para distribución amplia; macOS puede mostrar una advertencia de desarrollador no verificado.
- El paquete Windows no tiene firma digital; SmartScreen puede mostrar una advertencia.
- Descargá los ZIP únicamente desde el repositorio oficial y no desactives Gatekeeper, Microsoft Defender ni las protecciones globales del sistema.

## Retención de descargas

Los artefactos de compilación de GitHub Actions se conservan durante **90 días**. No se agregan los ZIP de gran tamaño al historial Git del código fuente: quedan como artefactos de descarga asociados al proyecto. La publicación de versiones permanentes como GitHub Releases se realizará cuando termine la validación manual del piloto y se apruebe la distribución.

## Pruebas manuales del piloto

La compilación, la arquitectura y el arranque técnico se verifican automáticamente. Todavía se debe completar:

- MacBook Apple Silicon: prueba de regresión 0.3.6 con la planilla y las fotografías reales.
- Windows 10/11: primera prueba manual en un equipo Windows real.

Seguí las guías: [MacBook](MACBOOK_TESTING.md) · [Windows](WINDOWS_TESTING.md).
