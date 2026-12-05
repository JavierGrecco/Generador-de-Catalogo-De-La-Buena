# Migración y paridad con el generador original

## Referencia original

Se mantiene intacto `generador_catalogo.py` en la raíz del repositorio. Este script es la referencia funcional durante el piloto y no se elimina ni se reemplaza hasta validar la aplicación de escritorio con los datos y recursos reales.

El original ya ofrecía más que un PDF básico: portada general, portadas de categoría con imagen o una paleta de 14 colores, agrupación por categoría/marca, sellos gráficos, recursos de contacto, descripciones por categoría, tipografía opcional y exportación CSV completa. La aplicación de escritorio debe conservar ese valor, no reducirlo.

## Mapeo de responsabilidades

| Código original | Aplicación de escritorio |
|---|---|
| Detección/lectura Excel y CSV | `catalogos_app/importer.py` |
| Ordenamiento, normalización y validación | `catalogos_app/importer.py` |
| Búsqueda de fotografías y sellos | `catalogos_app/images.py` + `pdf_generator.py` |
| Portada general y membrete | `catalogos_app/pdf_generator.py` |
| Portadas y paleta por categoría | `CategoryCover` en `catalogos_app/pdf_generator.py` |
| Índice de categorías | `CatalogDocTemplate` + `TableOfContents` |
| Fichas, precios y descripciones | `_product_block()` en `catalogos_app/pdf_generator.py` |
| CSV completo | `write_public_csv(..., profile="interno")` |
| Salidas y registro de versiones | `catalogos_app/service.py` |
| Interfaz de escritorio local | `catalogos_app/ui.py` |

## Diferencias deliberadas y correcciones

- Para preservar la salida histórica, la detección de sellos del PDF usa por defecto las reglas originales: palabras clave en nombre/descripción y categorías veganas predefinidas. Puede cambiarse a `catalog.seal_detection = "explicit"` en `settings.json` para usar únicamente atributos afirmados en la planilla. Los valores de atributos exportados al CSV siguen reflejando exclusivamente la planilla.
- La aplicación ofrece tres perfiles. **Interno** es el predeterminado y conserva los precios de Compra, Venta sugerida y Margen declarado. **Público** y **Comercios** son salidas deliberadamente filtradas.
- El CSV del perfil Interno preserva los encabezados y los valores del origen, más `RUTA_IMAGEN`. Las salidas Público y Comercios no incluyen costo ni margen.
- Se toleran datos opcionales faltantes sin abortar la generación. En el original, la ausencia de `GANANCIA` podía romper la ficha al calcular el porcentaje; ahora cada campo se presenta de forma independiente.
- Los recursos por categoría se buscan por nombre normalizado (por ejemplo `JUGOS_CLASICOS.png`). Si no hay fotografía, se utiliza la paleta de 14 colores original.
- La carpeta `Fotos` junto a la planilla se detecta automáticamente mientras no se haya elegido una carpeta manual. También puede usarse la biblioteca local de imágenes del usuario.
- Las descripciones por categoría se pueden colocar junto al Excel, en el directorio local de datos o junto a la aplicación.
- El contenido introducido en una planilla se escapa antes de generar Paragraphs, para que caracteres `&` o `<` no rompan el PDF.
- Las descripciones extensas pueden pasar a páginas siguientes; los PDFs usan índice paginado y marcadores.

## Verificación requerida

1. Ejecutar el original y la aplicación nueva con la misma planilla y la misma carpeta `Fotos`.
2. Comparar orden y cantidad de productos por categoría/marca.
3. Comparar las portadas generales y todas las portadas de categoría, en vertical y horizontal.
4. Verificar que cada imagen de producto y sello corresponde al SKU/producto correcto.
5. Comparar los precios de compra, venta y margen en el perfil Interno.
6. Comparar el CSV Interno: mismas columnas y valores fuente, más la ruta de imagen resuelta.
7. Confirmar que las salidas Público/Comercios no filtran costos ni márgenes.
8. Comprobar los índices, los enlaces y las descripciones de categoría.
9. Probar con la planilla real más reciente y con el PDF actualmente distribuido por el negocio.

## Integración

La aplicación de escritorio se integró en `main` mediante el Pull Request #1 (squash merge, 5 de diciembre de 2026). La fuente de verdad del proyecto es ahora `main`; los cambios futuros deben desarrollarse en ramas breves y entrar por Pull Request.

El archivo histórico `generador_catalogo.py` continúa en la raíz y conserva exactamente su contenido original. No se debe eliminar ni reemplazar hasta que el negocio apruebe expresamente la comparación funcional entre el generador y la aplicación nueva.
