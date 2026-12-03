# Descargas · De La Buena Catálogos 0.3.6

Esta página contiene enlaces directos a los tres paquetes de escritorio de la versión piloto **0.3.6**. Los tres pertenecen a la misma compilación exitosa de GitHub Actions (**build #58**, commit de aplicación `d0edc5770f3c931404ff550805f96a2ece27762d`).

## Mac Apple Silicon (ARM64)

Compatible con Mac con procesadores Apple M1, M2, M3, M4 y posteriores.

[**Descargar De La Buena Catálogos 0.3.6 para Mac ARM64**](https://github.com/JavierGrecco/Generador-de-Catalogo-De-La-Buena/actions/runs/47002527795/artifacts/15670223492)

Artefacto: `DeLaBuenaCatalogos-macOS-ARM64`.

## Mac Intel (x86_64)

Compatible únicamente con Mac que tengan procesador Intel.

[**Descargar De La Buena Catálogos 0.3.6 para Mac Intel**](https://github.com/JavierGrecco/Generador-de-Catalogo-De-La-Buena/actions/runs/47002527795/artifacts/15669168840)

Artefacto: `DeLaBuenaCatalogos-macOS-Intel`.

## Windows 10/11 — 64 bits (x64)

Compatible con Windows de 64 bits.

[**Descargar De La Buena Catálogos 0.3.6 para Windows x64**](https://github.com/JavierGrecco/Generador-de-Catalogo-De-La-Buena/actions/runs/47002527795/artifacts/15670228753)

Artefacto: `DeLaBuenaCatalogos-Windows-x64`.

## Cómo extraer y abrir

GitHub Actions descarga cada artefacto como un ZIP contenedor. Dentro de ese ZIP está el ZIP real de la aplicación; por eso hay que extraer dos veces.

### Mac Apple Silicon o Intel

1. Descargá el artefacto correspondiente a la arquitectura de tu Mac.
2. Extraé el ZIP descargado de GitHub Actions.
3. Dentro encontrarás `DeLaBuenaCatalogos-macOS-arm64.zip` para Apple Silicon o `DeLaBuenaCatalogos-macOS-x86_64.zip` para Intel.
4. Extraé ese segundo ZIP. Aparecerá `DeLaBuenaCatalogos.app`.
5. Mové la aplicación a Aplicaciones o al Escritorio y abrila.

Para comprobar tu arquitectura, abrí Terminal y ejecutá `uname -m`: `arm64` corresponde a Apple Silicon y `x86_64` a Intel.

### Windows x64

1. Descargá el artefacto `DeLaBuenaCatalogos-Windows-x64`.
2. Extraé el ZIP descargado de GitHub Actions.
3. Dentro encontrarás `DeLaBuenaCatalogos-Windows-x64.zip`. Extraé ese segundo ZIP.
4. Conservá completa la carpeta `DeLaBuenaCatalogos`, incluidos `DeLaBuenaCatalogos.exe`, `LEEME.txt` y la carpeta `_internal`.
5. Abrí `DeLaBuenaCatalogos.exe` con doble clic.

**No copies el EXE de Windows por separado:** necesita los archivos de `_internal`.

## Requisitos y seguridad

Los paquetes incluyen Python, Tcl/Tk y las dependencias necesarias; no hace falta instalar Python para usar la aplicación empaquetada.

- La aplicación procesa planillas, fotos y catálogos localmente.
- El paquete macOS no está firmado ni notarizado para distribución amplia; macOS puede mostrar una advertencia de desarrollador no verificado.
- El paquete Windows no tiene firma digital; Microsoft Defender SmartScreen puede mostrar una advertencia.
- Descargá los ZIP únicamente desde el repositorio oficial. No desactives Gatekeeper, Microsoft Defender ni las protecciones globales del sistema.
- Si GitHub solicita iniciar sesión para descargar un artefacto, ingresá a tu cuenta de GitHub y volvé a abrir el enlace.

## Retención de descargas

Este conjunto inicial de artefactos 0.3.6 se conserva durante **14 días** desde su publicación. Ya actualicé el workflow del proyecto para que las próximas compilaciones se conserven durante **90 días**.

Los ZIP no se agregan al historial Git del código fuente para evitar que cada clon del proyecto tenga que descargar decenas de megabytes de binarios. Quedan adjuntos al proyecto como artefactos de GitHub Actions. La publicación de GitHub Releases permanentes se realizará después de la validación manual del piloto y la aprobación de distribución.

## Pruebas manuales del piloto

La compilación, las arquitecturas, los metadatos de versión y los smoke tests se verifican automáticamente. Todavía se debe completar:

- **MacBook Apple Silicon:** prueba de regresión 0.3.6 con la planilla y carpeta de fotos reales.
- **Windows 10/11:** primera prueba manual en un equipo Windows real.

Guías: [prueba en MacBook](MACBOOK_TESTING.md) · [prueba en Windows](WINDOWS_TESTING.md).
