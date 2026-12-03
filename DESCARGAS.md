# Descargas · De La Buena Catálogos 0.3.7

Los tres paquetes de esta página pertenecen al mismo build exitoso **#71**. Fueron compilados, verificados y publicados correctamente.

- **Build:** [ver ejecución #71 en GitHub Actions](https://github.com/JavierGrecco/Generador-de-Catalogo-De-La-Buena/actions/runs/47006169768)
- **Versión:** 0.3.7
- **Vencimiento de los artefactos:** **3 de marzo de 2027**.

## Mac — Apple Silicon (ARM64)

Para Mac con procesadores Apple M1, M2, M3, M4 y posteriores.

[**DESCARGAR De La Buena Catálogos 0.3.7 para Mac ARM64**](https://github.com/JavierGrecco/Generador-de-Catalogo-De-La-Buena/actions/runs/47006169768/artifacts/15671946850)

Artefacto: `DeLaBuenaCatalogos-macOS-ARM64`.

## Mac — Intel (x86_64)

Para Mac con procesador Intel.

[**DESCARGAR De La Buena Catálogos 0.3.7 para Mac Intel**](https://github.com/JavierGrecco/Generador-de-Catalogo-De-La-Buena/actions/runs/47006169768/artifacts/15672053912)

Artefacto: `DeLaBuenaCatalogos-macOS-Intel`.

## Windows — 64 bits (x64)

Para Windows 10/11 de 64 bits.

[**DESCARGAR De La Buena Catálogos 0.3.7 para Windows x64**](https://github.com/JavierGrecco/Generador-de-Catalogo-De-La-Buena/actions/runs/47006169768/artifacts/15673285380)

Artefacto: `DeLaBuenaCatalogos-Windows-x64`.

## Cómo extraer y abrir

Los enlaces anteriores descargan el artefacto de GitHub Actions, que es un ZIP contenedor. Dentro está el ZIP de la aplicación; extraé ambos.

### Mac Apple Silicon o Intel

1. Descargá el artefacto de la arquitectura que corresponda a tu Mac.
2. Extraé el ZIP de GitHub Actions.
3. Extraé el ZIP interior que contiene `DeLaBuenaCatalogos.app`.
4. Mové la aplicación a Aplicaciones o al Escritorio y abrila.

Para comprobar la arquitectura, ejecutá `uname -m` en Terminal: `arm64` es Apple Silicon y `x86_64` es Intel.

**Firma y primera apertura:** las dos aplicaciones 0.3.7 tienen una firma ad-hoc verificada en el bundle original y nuevamente después de extraer el ZIP final. Esto corrige la firma inválida de los paquetes Mac 0.3.6, que ya no son una descarga válida. La firma ad-hoc no equivale a un certificado Developer ID ni a notarización, por lo que macOS aún puede mostrar una advertencia de desarrollador no verificado. Después de intentar abrir la app, revisá **Configuración del Sistema → Privacidad y seguridad** y, si macOS ofrece **Abrir igualmente**, usá esa autorización puntual. No desactives Gatekeeper ni cambies globalmente la seguridad del equipo. Consultá la [guía oficial de Apple](https://support.apple.com/en-us/102445).

### Windows 10/11 x64

1. Descargá el artefacto Windows x64 y extraé el ZIP de GitHub Actions.
2. Extraé el segundo archivo `DeLaBuenaCatalogos-Windows-x64.zip`.
3. Conservá completa la carpeta `DeLaBuenaCatalogos`, incluidos `DeLaBuenaCatalogos.exe`, `LEEME.txt` y `_internal`.
4. Abrí `DeLaBuenaCatalogos.exe` con doble clic.

**No copies solo el EXE:** necesita la carpeta `_internal`. El paquete 0.3.7 no tiene firma Authenticode y Microsoft Defender SmartScreen puede mostrar una advertencia. No desactives Microsoft Defender ni la protección global de Windows.

## Qué se verificó en el build #71

- macOS ARM64 e Intel: arquitectura correcta, versión 0.3.7, firma ad-hoc válida, verificación estricta después de extraer el ZIP final y `--self-test` exitoso.
- Windows x64: EXE PE32+ x86-64, carpeta `_internal` completa, campos FileVersion/ProductVersion 0.3.7 y `--self-test` exitoso.
- ZIP contenedor y ZIP interior comprobados sin errores de integridad.
- Pruebas del proyecto aprobadas en Ubuntu Python 3.11/3.12, Windows Python 3.11 y macOS Python 3.11.

Estas comprobaciones no sustituyen la prueba manual de la interfaz con la planilla y las fotografías reales del negocio.

## Retención

Los artefactos actuales se conservan durante **90 días**, hasta el **3 de marzo de 2027**. El workflow del proyecto mantiene esa retención para las próximas compilaciones. Los ZIP permanecen como artefactos de GitHub Actions y no se agregan al historial Git del código fuente.

## Estado de versiones anteriores

Los paquetes **0.3.6 fueron retirados de esta página**. No uses las aplicaciones Mac 0.3.6: macOS las identifica como dañadas porque su firma quedó invalidada al cambiar `Info.plist` después de firmar. La versión Windows 0.3.6 también se reemplazó para corregir los campos numéricos de versión. La descarga vigente para los tres sistemas es 0.3.7.

## Pruebas manuales pendientes

- **MacBook Apple Silicon:** regresión 0.3.7 con la planilla y carpeta de fotos reales.
- **Windows 10/11:** primera prueba manual en un equipo Windows real.

Guías: [prueba en MacBook](MACBOOK_TESTING.md) · [prueba en Windows](WINDOWS_TESTING.md).
