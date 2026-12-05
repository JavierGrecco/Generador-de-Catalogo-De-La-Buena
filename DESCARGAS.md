<div align="center">
  <h1>⬇️ Descargas · De La Buena Catálogos</h1>
  <p><strong>Aplicación de escritorio · Versión 0.3.12</strong></p>
  <p>
    <img src="https://img.shields.io/badge/Build-122%20verificado-2D6A4F?style=for-the-badge" alt="Build 122 verificado">
    <img src="https://img.shields.io/badge/macOS-ARM64%20%7C%20Intel-000000?style=for-the-badge&logo=apple&logoColor=white" alt="macOS Apple Silicon e Intel">
    <img src="https://img.shields.io/badge/Windows-x64-0078D6?style=for-the-badge&logo=windows&logoColor=white" alt="Windows x64">
  </p>
</div>

Los tres paquetes pertenecen a la misma ejecución exitosa **[build #122 en GitHub Actions](https://github.com/JavierGrecco/Generador-de-Catalogo-De-La-Buena/actions/runs/47419318114)**. Cada paquete fue compilado y verificado para su plataforma.

- **Versión:** 0.3.12
- **Vencimiento de los artefactos:** **4 de marzo de 2027 (UTC)**.
- **Tipo de publicación:** artefactos temporales de GitHub Actions; se conservan durante 90 días.

---

## 🍎 Mac — Apple Silicon (ARM64)

Para Mac con procesadores Apple M1, M2, M3, M4 y posteriores.

<p align="center"><a href="https://github.com/JavierGrecco/Generador-de-Catalogo-De-La-Buena/actions/runs/47419318114/artifacts/15884573906"><strong>🍎 DESCARGAR De La Buena Catálogos 0.3.12 · Mac Apple Silicon</strong></a></p>

Artefacto: `DeLaBuenaCatalogos-macOS-ARM64`.

## 🍎 Mac — Intel (x86_64)

Para Mac con procesador Intel.

<p align="center"><a href="https://github.com/JavierGrecco/Generador-de-Catalogo-De-La-Buena/actions/runs/47419318114/artifacts/15885847487"><strong>🍎 DESCARGAR De La Buena Catálogos 0.3.12 · Mac Intel</strong></a></p>

Artefacto: `DeLaBuenaCatalogos-macOS-Intel`.

## 🖥️ Windows — 64 bits (x64)

Para Windows 10/11 de 64 bits.

<p align="center"><a href="https://github.com/JavierGrecco/Generador-de-Catalogo-De-La-Buena/actions/runs/47419318114/artifacts/15884684005"><strong>🖥️ DESCARGAR De La Buena Catálogos 0.3.12 · Windows x64</strong></a></p>

Artefacto: `DeLaBuenaCatalogos-Windows-x64`.

---

## 📂 Cómo extraer y abrir

Los enlaces descargan el artefacto de GitHub Actions, que es un ZIP contenedor. Dentro está el ZIP de la aplicación; **extraé los dos archivos ZIP**.

### 🍎 Mac Apple Silicon o Intel

1. Descargá el paquete de la arquitectura que corresponda a tu Mac.
2. Extraé el ZIP de GitHub Actions.
3. Extraé el ZIP interior que contiene `DeLaBuenaCatalogos.app`.
4. Mové la aplicación a Aplicaciones o al Escritorio y abrila.

Para comprobar la arquitectura, ejecutá `uname -m` en Terminal: `arm64` es Apple Silicon y `x86_64` es Intel.

**Firma y primera apertura:** las aplicaciones 0.3.12 tienen firma ad-hoc verificada, también después de extraer el ZIP final. Esto evita el problema de firma inválida detectado en Mac 0.3.6. La firma ad-hoc no equivale a un certificado Developer ID ni a notarización de Apple, por lo que macOS todavía puede mostrar una advertencia de desarrollador no verificado. Después de intentar abrir la app, revisá **Configuración del Sistema → Privacidad y seguridad** y, si macOS ofrece **Abrir igualmente**, usá esa autorización puntual. No desactives Gatekeeper ni cambies globalmente la seguridad del equipo. Consultá la [guía oficial de Apple](https://support.apple.com/en-us/102445).

### 🖥️ Windows 10/11 x64

1. Descargá el artefacto Windows x64 y extraé el ZIP de GitHub Actions.
2. Extraé el segundo archivo `DeLaBuenaCatalogos-Windows-x64.zip`.
3. Conservá completa la carpeta `DeLaBuenaCatalogos`, incluidos `DeLaBuenaCatalogos.exe`, `LEEME.txt` y `_internal`.
4. Abrí `DeLaBuenaCatalogos.exe` con doble clic.

**No copies solo el EXE:** necesita la carpeta `_internal`. El paquete 0.3.12 no tiene firma Authenticode y Microsoft Defender SmartScreen puede mostrar una advertencia. Descargá únicamente desde este repositorio y no desactives Microsoft Defender ni la protección global de Windows.

---

## ✅ Qué se verificó en el build #122

- **🍎 Mac ARM64 e Intel:** arquitectura correcta, versión 0.3.12, firma ad-hoc válida, verificación estricta de la app después de extraer el ZIP final y `--self-test` exitoso.
- **🖥️ Windows x64:** ejecutable PE32+ x86-64, carpeta `_internal` presente, FileVersion y ProductVersion 0.3.12, y `--self-test` exitoso desde la carpeta empaquetada.
- **Títulos largos de categoría:** prueba PDF vertical y horizontal; el título mantiene todas sus palabras y las líneas respetan el ancho disponible.
- **Identidad De La Buena:** el sello original está integrado en la cabecera de la aplicación y como icono de ventana; los paquetes incluyen iconos nativos ICNS/ICO generados en carpetas temporales durante el build.
- En los tres runners pasaron la compilación, Ruff y la suite de pruebas de la aplicación.
- La suite de integración de la PR pasó en Ubuntu Python 3.11/3.12, Windows Python 3.11 y macOS Python 3.11.
- El job de mantenimiento del build #122 terminó correctamente y retiró los artefactos históricos 0.3.5 y 0.3.6.

Estas comprobaciones automáticas no sustituyen la prueba visual y funcional con la planilla y las fotografías reales del negocio.

---

## 🧪 Validaciones manuales pendientes

- **🍎 MacBook Apple Silicon:** prueba de regresión 0.3.12 con la planilla y carpeta de fotos reales. Revisar especialmente el nuevo aspecto de la aplicación (sello, cabecera verde, tarjetas y paleta crema/miel), el icono de la ventana y la nueva identidad, además de la regresión del catálogo con los títulos largos de categoría, las descripciones y la separación entre productos en PDF vertical y horizontal.
- **🖥️ Windows 10/11:** primera prueba manual en un equipo Windows real, con una copia local de la planilla y carpeta `Fotos`.

No hace falta subir a GitHub planillas, fotografías, precios ni PDF comerciales.

[Guía de prueba en MacBook](MACBOOK_TESTING.md) · [Guía de prueba en Windows](WINDOWS_TESTING.md)
