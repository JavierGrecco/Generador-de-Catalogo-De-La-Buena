# Prueba real en Windows — De La Buena Catálogos Desktop

**Objetivo:** verificar la aplicación empaquetada en Windows 10/11 de 64 bits, usando una copia local de la planilla y de la carpeta `Fotos`.

La aplicación de Windows se distribuye como un ZIP que contiene la carpeta completa de PyInstaller. **No se debe copiar solamente el archivo EXE:** las dependencias están en la carpeta `_internal`.

## 1. Descargar el paquete correcto

1. Abrí [GitHub Actions — Build desktop packages](https://github.com/JavierGrecco/Generador-de-Catalogo-De-La-Buena/actions/workflows/build-desktop.yml).
2. Buscá la ejecución más reciente de `feature/desktop-app-macos-windows` y confirmá que corresponde al commit actual.
3. Esperá a que finalice correctamente **Build - Windows x64**.
4. Descargá el artefacto `DeLaBuenaCatalogos-Windows-x64` y extraé el ZIP descargado de GitHub. Dentro está `DeLaBuenaCatalogos-Windows-x64.zip`, el paquete de la aplicación.
5. Extraé ese segundo ZIP en una carpeta local, por ejemplo el Escritorio. Debe quedar la carpeta `DeLaBuenaCatalogos` completa.

## 2. Abrir la aplicación

1. Entrá en `DeLaBuenaCatalogos`.
2. Confirmá que estén `DeLaBuenaCatalogos.exe`, la carpeta `_internal` y `LEEME.txt`.
3. Abrí `DeLaBuenaCatalogos.exe) con doble clic.

El paquete incluye Python, Tcl/Tk y las dependencias de la aplicación. No es necesario instalar Python para usar la versión empaquetada.

**SmartScreen:** el piloto todavía no está firmado digitalmente. Windows puede mostrar una advertencia de Microsoft Defender SmartScreen. Verificá que el artefacto provenga de la ejecución oficial del repositorio antes de decidir si lo ejecutás. No desactives Microsoft Defender ni la protección global de Windows.

## 3. Preparar una copia de los archivos del negocio

Usá una copia de la planilla y de sus fotografías. No muevas ni sobrescribas los archivos originales.

```text
Catalogo prueba Windows/
├── Lista de precios.xlsx
├── descripciones_categorias.txt   (opcional)
└── Fotos/
    ├── logo.png
    ├── portada.jpg                (opcional)
    ├── sello_organico.png         (opcional)
    ├── sello_vegano.png           (opcional)
    ├── sello_singluten.png         (opcional)
    └── SKU-001.jpg                 (fotografía de producto)
```

Mantené `Fotos` junto a la planilla para verificar la detección automática.

## 4. Validar y generar

1. Abrí **De La Buena Catálogos**.
2. Seleccioná la copia de la planilla Excel o CSV.
3. Confirmá que la aplicación detecte la carpeta `Fotos`; si no, seleccioná la carpeta manualmente.
4. Dejá **Interno De La Buena** como perfil.
5. Dejá activados PDF vertical y PDF horizontal.
6. Pulsá **Validar planilla** y revisá productos listos, exclusiones, errores y advertencias.
7. Pulsá **Previsualizar PDF** y revisá ambas composiciones.
8. Pulsá **Generar catálogo**. Si hay filas excluidas, confirmá cuáles quedarán afuera.
9. Abrí la carpeta de salida y verificá los PDF, el CSV interno y el informe JSON.

La salida predeterminada está en **Documentos / De La Buena / Catálogos**. Cada ejecución crea una carpeta nueva para no sobrescribir un catálogo anterior.

## 5. Qué revisar

- Que la ventana se vea correctamente con la escala de pantalla de Windows (incluido 125 % o 150 %).
- Que la aplicación abra y que los selectores permitan acceder a archivos locales y carpetas.
- Que detecte `Fotos` junto a la planilla.
- Que las fotos queden asociadas al producto correcto.
- Que el rótulo **Descripción:** no quede superpuesto y mantenga la separación en ambos PDF.
- Que no aparezca **USO INTERNO · INFORMACIÓN COMERCIAL** en el membrete.
- Que precios, índice, sellos, portadas y orden de productos coincidan con el generador original.
- Que el perfil Público no exponga costos ni márgenes.

## 6. Qué informar

No hace falta subir a GitHub planillas, fotos, precios ni PDF comerciales. Para revisar la prueba alcanza con informar:

- Versión de Windows y resolución/escala de pantalla.
- Si abrió la aplicación.
- Si detectó `Fotos`.
- Cantidad de productos listos y excluidos.
- Si generó y abrió PDF vertical, PDF horizontal y CSV.
- Cualquier mensaje de error o diferencia visual.

La compilación automatizada y el smoke test del ejecutable no sustituyen esta prueba en un equipo Windows real.
