# Descargas · De La Buena Catálogos 0.3.7

## Aviso sobre los paquetes anteriores

**No descargues ni abras las aplicaciones Mac 0.3.6.** La revisión de los binarios encontró que la firma se invalidaba al modificar `Info.plist` después de firmar el bundle. macOS las detecta como dañadas. Se retiraron sus enlaces de descarga de esta página.

El paquete Windows 0.3.6 tenía ZIP íntegro, EXE x64, carpeta `_internal` completa y superó el smoke test del runner Windows. Sin embargo, también se reconstruirá como 0.3.7 para entregar las tres plataformas con la misma versión y corregir los campos numéricos de versión del ejecutable.

## Nueva entrega 0.3.7

Los enlaces ARM64, Intel y Windows x64 se publicarán aquí cuando una misma ejecución de GitHub Actions haya completado correctamente:

- Firma y verificación del bundle macOS después de modificar `Info.plist`.
- Verificación de la firma después de extraer el ZIP final.
- Smoke test del ejecutable empaquetado en macOS y Windows.
- Comprobación de arquitectura y metadatos de versión en las tres plataformas.

[Ver compilaciones del proyecto](https://github.com/JavierGrecco/Generador-de-Catalogo-De-La-Buena/actions/workflows/build-desktop.yml).

## Qué cambiará en la instalación

GitHub Actions descarga cada artefacto como un ZIP contenedor. Dentro estará el ZIP real de la aplicación; habrá que extraer dos veces.

### Mac Apple Silicon (ARM64) e Intel (x86_64)

Una vez publicados los paquetes 0.3.7, descargá el correspondiente a la arquitectura de tu Mac, extraé ambos ZIP y abrí `DeLaBuenaCatalogos.app`. La arquitectura se puede comprobar con `uname -m`: `arm64` es Apple Silicon y `x86_64` es Intel.

La firma ad-hoc verificada evita que la aplicación aparezca dañada por una firma inconsistente, pero no equivale a una firma Developer ID ni a notarización. Puede seguir apareciendo una advertencia de desarrollador no verificado.

### Windows 10/11 x64

Una vez publicado el paquete 0.3.7, descargá y extraé ambos ZIP. Conservá completa la carpeta `DeLaBuenaCatalogos`, incluidos `DeLaBuenaCatalogos.exe`, `LEEME.txt` y `_internal`. No copies el EXE por separado.

Windows no tendrá firma Authenticode en esta entrega piloto y puede mostrar Microsoft Defender SmartScreen. No desactives las protecciones del sistema.

## Pruebas manuales pendientes

- **MacBook Apple Silicon:** regresión del nuevo paquete 0.3.7 con la planilla y las fotografías reales.
- **Windows 10/11:** primera prueba manual en un equipo Windows real.

Guías: [prueba en MacBook](MACBOOK_TESTING.md) · [prueba en Windows](WINDOWS_TESTING.md).
