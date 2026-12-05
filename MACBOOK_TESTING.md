# Prueba real en MacBook — De La Buena Catálogos Desktop

**Contexto:** la versión 0.3.9 ya se probó en tu MacBook: abrió y generó el catálogo correctamente. Esta guía verifica la nueva identidad visual y la regresión del PDF en la versión 0.3.12, utilizando la misma planilla y carpeta de fotografías.

**Rama única:** `feature/desktop-app-macos-windows`  
**Versión piloto:** 0.3.12  
**Regla:** no hacer merge a `main` hasta terminar esta prueba y revisar los catálogos generados.

## 1. Identificar qué paquete corresponde a tu MacBook

En Terminal ejecutá:

```bash
uname -m
```

- Si devuelve `arm64`, tu MacBook es Apple Silicon (M1/M2/M3/M4 y posteriores): descargá **DeLaBuenaCatalogos-macOS-ARM64**.
- Si devuelve `x86_64`, tu MacBook es Intel: descargá **DeLaBuenaCatalogos-macOS-Intel**.

## 2. Descargar la aplicación ya compilada

1. Según el resultado de `uname -m` del paso anterior, abrí [Descargas 0.3.12](DESCARGAS.md) y elegí el enlace directo **Mac Apple Silicon (ARM64)** o **Mac Intel (x86_64)** del build #115.
2. Descargá el artefacto de la arquitectura correspondiente. No uses el paquete Intel en una Mac Apple Silicon ni viceversa.
3. macOS descargará un ZIP contenedor de GitHub Actions. Descomprimilo; dentro encontrarás el ZIP de la aplicación. Descomprimí también ese segundo ZIP.
4. Mové `DeLaBuenaCatalogos.app` a Aplicaciones o al Escritorio.

La aplicación empaquetada incluye su propio Python y dependencias; para usarla no necesitás instalar Python ni abrir Terminal.

**Firma del paquete 0.3.12:** la app tiene una firma ad-hoc verificada para corregir el estado de firma dañada de 0.3.6, pero todavía no cuenta con certificado Developer ID ni notarización. macOS puede mostrar una advertencia de desarrollador no verificado. Después de intentar abrirla, revisá **Configuración del Sistema → Privacidad y seguridad** y, si aparece **Abrir igualmente**, usá esa autorización puntual. No desactives Gatekeeper ni cambies globalmente la seguridad. Consultá la [guía oficial de Apple](https://support.apple.com/en-us/102445).

## 3. Preparar los archivos del negocio en la MacBook

Creá una carpeta local de trabajo, por ejemplo `Catálogo prueba MacBook`, con esta estructura:

```text
Catálogo prueba MacBook/
├── Lista de precios.xlsx
├── descripciones_categorias.txt       (si se utiliza)
└── Fotos/
    ├── logo.png
    ├── portada.jpg                    (opcional)
    ├── whatsapp.png                   (opcional)
    ├── instagram.png                  (opcional)
    ├── sello_organico.png             (opcional)
    ├── sello_vegano.png               (opcional)
    ├── sello_singluten.png             (opcional)
    ├── JUGOS_CLASICOS.jpg             (portada de categoría, opcional)
    └── SKU-001.jpg                    (foto de producto)
```

Usá una copia de la planilla real y de sus recursos. No muevas ni sobrescribas los originales que usa el negocio. Mantené la carpeta `Fotos` al mismo nivel que la planilla para verificar la detección automática.

## 4. Abrir la app y generar el catálogo desde la MacBook

1. Abrí **De La Buena Catálogos** desde Aplicaciones o el Escritorio.
2. Revisá la nueva identidad visual: cabecera verde bosque, sello original De La Buena, frase «Sabores que hacen bien», versión y tarjetas de trabajo.
3. En **01 · PLANILLA DE PRODUCTOS**, pulsá **Elegir Excel o CSV** y seleccioná la copia de `Lista de precios.xlsx`.
4. En **02 · FOTOGRAFÍAS**, confirmá que la carpeta `Fotos` junto a la planilla esté seleccionada. Si no, pulsá **Elegir carpeta de fotos** y elegí la ubicación correcta.
5. En **03 · CONFIGURACIÓN DEL CATÁLOGO**, dejá **Interno De La Buena** como perfil comercial y mantené seleccionados los formatos **Vertical** y **Horizontal**.
6. En **CARPETA DE SALIDA**, comprobá el destino. Podés cambiarlo con **Cambiar carpeta** si querés usar otra ubicación para la prueba.
7. Pulsá **Validar planilla** y revisá el área **ESTADO DEL PROCESO**. Debe informar productos listos, filas excluidas, errores y advertencias.
8. Revisá las advertencias. Las filas sin nombre o sin precio de venta válido y los SKU duplicados posteriores deben figurar como excluidos; los demás productos válidos deben continuar.
9. Pulsá **Previsualizar PDF** y revisá ambas composiciones antes de generar los archivos definitivos.
10. Pulsá **Generar catálogo**. Si existen filas excluidas, la aplicación debe explicar cuáles quedarán afuera y pedir confirmación.
11. Al terminar, abrí la carpeta de salida desde el aviso de finalización o desde el destino configurado. **Historial** permite revisar generaciones anteriores.

La carpeta de salida predeterminada está en **Documentos / De La Buena / Catálogos**. Cada generación crea una carpeta nueva con fecha y hora para no sobrescribir un catálogo anterior.

En esa carpeta deben aparecer, según las opciones y perfil elegidos:

- `catalogo_vertical.pdf`
- `catalogo_horizontal.pdf`
- `catalogo_completo.csv` (perfil Interno)
- `informe_validacion.json`

El pie de la ventana debe indicar que el procesamiento es local y que las planillas, fotos y catálogos permanecen en esta computadora.

**Este es el punto central de la prueba:** confirmar que pudiste crear y abrir estos archivos desde la nueva aplicación en tu MacBook, usando la planilla y fotografías locales.

## 5. Qué revisar en el catálogo generado

Compará los PDF nuevos con el catálogo que produce hoy el generador original usando una copia de la misma planilla y recursos:

- Cantidad de productos y orden por categoría, marca y producto.
- Identidad de la aplicación: sello original en la cabecera y el icono de ventana, frase de marca, cabecera verde bosque, tarjetas, botones y legibilidad en el tamaño de pantalla del MacBook.
- Portada general del PDF, logo, contacto, portadas de categoría y paleta histórica de 14 colores.
- Fotografías correctas asociadas por SKU o referencia; revisar que el PDF no se vuelva innecesariamente pesado y que las fotos pequeñas mantengan nitidez.
- Sellos Orgánico, Vegano y Sin TACC según las reglas históricas de De La Buena.
- Tamaño, presentación, descripciones y textos introductorios de categoría.
- Rótulo «Descripción:» separado del recuadro de texto, sin solapamientos, en PDF vertical y horizontal.
- Precio de compra/costo, venta sugerida y margen declarado en el perfil Interno.
- Índice paginado, marcadores y enlaces internos.
- CSV Interno: encabezados y valores de origen conservados, más `RUTA_IMAGEN`.

También comprobá que el perfil Público no exponga costos ni márgenes y que Comercios no sustituya un precio mayorista faltante por el precio público.

Si la planilla real no incluye categorías vacías o SKU duplicados, probá esos casos solamente con una copia de prueba, nunca modificando el archivo original.

## 6. Comprobaciones técnicas opcionales

No son necesarias para crear un catálogo desde la app empaquetada. Si además querés verificar el código fuente, la guía [DESKTOP_APP.md](DESKTOP_APP.md) contiene las instrucciones de Ruff/Pytest y de ejecución desde Python.

El generador histórico permanece en la raíz del repositorio. Su archivo `generador_catalogo.py` conserva el mismo blob SHA que en `main`; no fue sustituido por esta aplicación nueva.

## 7. Cómo informar el resultado

No hace falta subir a GitHub ni compartir planillas comerciales, precios, fotos o PDF privados. Para revisar el resultado alcanza con informar:

- Modelo de MacBook y versión de macOS.
- Si es ARM64 o Intel.
- Si la app abrió correctamente.
- Si detectó la carpeta `Fotos`.
- Si la validación terminó y cuántos productos quedaron listos/excluidos.
- Si generó y abrió los dos PDF y el CSV.
- Cualquier diferencia visible o mensaje de error.

Corregiremos cualquier problema en esta misma rama. **El merge a `main` queda pendiente de revisar el catálogo que generaste en la MacBook y de tu aprobación.**
