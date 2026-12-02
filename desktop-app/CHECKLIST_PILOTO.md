# Checklist para el piloto real

## Paridad con el generador original
- [ ] Ejecutar la misma planilla en el original y en la app de escritorio.
- [ ] Confirmar cantidad y orden de productos por categoría, marca y producto.
- [ ] Comparar portada general, logos, eslogan e iconos de WhatsApp/Instagram.
- [ ] Revisar todas las portadas de categoría: imagen específica o fallback de color.
- [ ] Confirmar que la paleta de 14 categorías se aplica con el orden esperado.
- [ ] Comprobar que los sellos Orgánico, Vegano y Sin TACC reproducen las reglas históricas; confirmar si se mantiene `legacy` o se configura `explicit`.
- [ ] Verificar tamaños, presentaciones, descripciones y textos introductorios por categoría.
- [ ] Confirmar índice, páginas, enlaces internos y marcadores.
- [ ] Comparar los campos de precios de Compra, Venta sugerida y Margen declarado.
- [ ] Comparar el CSV Interno con `catalogo_completo.csv` del generador original: encabezados, datos y `RUTA_IMAGEN`.

## Datos
- [ ] Probar con la lista de precios real más reciente.
- [ ] Confirmar formato regional de moneda y fórmulas.
- [ ] Revisar productos con SKU vacío o repetido.
- [ ] Confirmar que filas sin nombre/precio se excluyan con advertencia sin bloquear productos válidos.
- [ ] Confirmar el fallback de categoría Sin categoría.
- [ ] Cambiar entre planillas de carpetas distintas y verificar que no se reutilicen fotos anteriores.
- [ ] Verificar el mapeo de `Imagen` y/o SKU contra las fotografías reales.
- [ ] Verificar atributos explícitos y documentar cualquier diferencia entre la detección histórica `legacy` y la alternativa `explicit`.
- [ ] Confirmar precio público y precio mayorista con el responsable comercial.
- [ ] Verificar que el perfil Público no muestre costos/márgenes y el CSV Interno quede protegido.

## Recursos gráficos
- [ ] Incorporar el logo oficial en `Fotos/logo.png`.
- [ ] Incorporar `Fotos/portada.*` y probar en vertical y horizontal.
- [ ] Incorporar los iconos originales `whatsapp.*` e `instagram.*`.
- [ ] Incorporar fondos de categoría con nombre normalizado, por ejemplo `JUGOS_CLASICOS.jpg`.
- [ ] Incorporar `sello_organico.*`, `sello_vegano.*` y `sello_singluten.*`.
- [ ] Incorporar Montserrat y sus variantes solo si su licencia permite distribuirlas.

## Diseño e instalación
- [ ] Revisar fichas con y sin fotografía y descripciones extensas.
- [ ] Revisar PDF vertical en celular y horizontal en tablet/notebook.
- [ ] Ejecutar en una MacBook Apple Silicon.
- [ ] Ejecutar en una Mac Intel si todavía está en uso.
- [ ] Construir la app en macOS y probar en una cuenta estándar sin Python.
- [ ] Construir el ejecutable Windows en un equipo Windows 10/11 limpio.
- [ ] Probar lectura de archivos en Escritorio, Documentos y unidades externas.
- [ ] Probar permisos de salida, nombres de carpetas y recuperación de errores.
- [ ] Completar firma/notarización antes de distribución masiva.

## Aprobación comercial
- [ ] Revisar todos los precios con el responsable comercial.
- [ ] Revisar todos los sellos con evidencia del producto.
- [ ] Comparar los PDFs finales con el catálogo vigente.
- [ ] Aprobar el catálogo antes de distribuirlo.
