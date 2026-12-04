# Cambios

## 0.3.12 · Identidad De La Buena y rediseño de escritorio

- Se documenta una identidad visual propia basada en el sello original del negocio: verde bosque, crema, miel y terracota, con recursos gráficos botánicos y de producto.
- El README principal incorpora portada de marca, sello, paleta, flujo de trabajo, módulos y descargas con identidad consistente.
- La aplicación de escritorio recibe una nueva cabecera de marca, tarjetas de pasos, jerarquía tipográfica, superficies crema y controles verdes/miel.
- Se integra el logo original como icono de ventana; los builds generan iconos nativos ICNS para macOS e ICO para Windows.
- Se mantiene el flujo de trabajo y todas las operaciones existentes; el rediseño no modifica las reglas comerciales ni la generación de PDF.

# Cambios

## 0.3.11 · Títulos largos de categorías

- Las portadas de categoría miden el ancho real del título con la fuente activa y adaptan los saltos de línea para evitar recortes en bandas verticales y horizontales.
- Los títulos cortos conservan una línea y el tamaño original; los extensos pasan a dos o más líneas centradas y equilibradas, reduciendo la tipografía sólo cuando el espacio disponible lo requiere.
- La banda translúcida de las portadas con fotografía adapta su altura al título multilínea.
- Se agregan pruebas unitarias y de generación PDF vertical/horizontal para comprobar que un título largo conserva todas sus palabras y no excede el área disponible.

## 0.3.10 · Separación visual entre productos

- Se aumenta a 0,4 cm el espacio posterior a cada bloque de descripción para distinguir mejor las opciones de una misma categoría sin crear huecos excesivos.
- La tarjeta y su descripción conservan su agrupación; la separación se aplica después del bloque descriptivo.
- Se agrega una prueba de regresión que mide la distancia entre la descripción de un producto y la ficha siguiente en PDF vertical y horizontal.
- El espacio adicional queda integrado al flujo de cada producto, también cuando la composición continúa en otra página.

## 0.3.9 · Paginación compacta por categoría

- Se elimina el salto de página obligatorio entre categorías que usan una banda de color compacta; estas pueden comenzar en el espacio disponible de la página anterior.
- El bloque de inicio mantiene juntos el título de categoría, la descripción breve, la marca y el primer producto. Si no entra completo, pasa a la página siguiente evitando encabezados huérfanos.
- Las categorías con portada fotográfica de página completa conservan su página separadora.
- Los encabezados de marcas también se mantienen con el primer producto de cada marca.
- El bloque inicial de una categoría protege su primera ficha, no la descripción completa: el texto extenso puede continuar sin desplazar innecesariamente toda la sección.
- Se incorpora una prueba de regresión que confirma el uso del espacio y la página real de los marcadores/índice en PDF vertical y horizontal.

## 0.3.8 · Separación visual de las descripciones

- Se aumenta el espacio vertical antes del rótulo «Descripción:» y entre el rótulo y el bloque de texto, tanto en PDF vertical como horizontal.
- Se endurece la prueba geométrica: exige al menos 20 puntos entre el rótulo y la primera línea de descripción; antes aceptaba 14 puntos y no detectaba el solapamiento visible.
- Se conserva el flujo de descripciones extensas entre páginas.

## 0.3.7 · Integridad de paquetes y firma macOS

- Se corrige el orden de empaquetado macOS: los metadatos de versión se establecen antes de volver a firmar el bundle completo.
- Se verifica la firma ad-hoc de las apps ARM64 e Intel después de firmar y nuevamente después de extraer el ZIP final.
- Se ejecuta `--self-test` dentro del bundle empaquetado en ambos runners macOS, comprobando Tcl/Tk y los módulos de la aplicación sin abrir la interfaz.
- El pipeline rechaza cualquier app cuya firma no valide o cuyo ZIP final no conserve la firma.
- Se corrigen los campos numéricos FileVersion/ProductVersion de Windows para que coincidan con la versión textual.
- Se reconstruyen los tres paquetes como 0.3.7. Los paquetes Mac 0.3.6 quedan retirados por firma inválida.

## 0.3.6 · Maquetación, índice y optimización de PDF

- Se evitan saltos de página redundantes al terminar una categoría y después del índice, eliminando hojas vacías.
- El índice mantiene los títulos de categoría en el mismo formato que las portadas; sus páginas se recalculan y se comprueban contra el destino real de cada marcador.
- Las fichas, el rótulo «Descripción:» y el comienzo del texto se mantienen juntos cuando hay espacio, sin impedir que las descripciones extensas continúen en páginas posteriores.
- Se compacta moderadamente la composición horizontal: tipografías, interlineados, bandas, imágenes y espacios entre bloques.
- Las fotografías opacas se guardan como JPEG de alta calidad; los recursos con transparencia conservan PNG sin pérdida.
- Se agregan pruebas de índice, destinos, ausencia de hojas vacías y formatos de imagen en PDF vertical y horizontal.
- Se establece y verifica la versión 0.3.6 y un identificador estable en `Info.plist` para los paquetes macOS.

## 0.3.5 · Calidad visual, rendimiento y preparación Windows

- Las fotos grandes se remuestrean a un máximo de 300 DPI según su tamaño impreso; las fotos pequeñas no se amplían.
- Se agregan pruebas del espacio de `Descripción:` en PDF vertical y horizontal, de separación de precios entre perfiles y de resolución de imágenes.
- Windows: escalado DPI por monitor, fuente monoespaciada portable y metadatos de versión en el ejecutable.
- El paquete Windows se distribuye como ZIP autocontenido con instrucciones; el pipeline comprueba dependencias, versión del EXE y arranque empaquetado con un smoke test sin ventana.
- Se incorpora una guía para probar el paquete en un equipo Windows real.


## 0.3.4 · Revisión explícita de filas excluidas

- Se distinguen errores estructurales, advertencias y filas excluidas.
- Se conservan los productos válidos cuando otras filas no tienen nombre o precio de venta utilizable.
- En caso de SKU duplicado se conserva la primera aparición y las posteriores quedan excluidas.
- La interfaz muestra las filas excluidas y solicita confirmación antes de generar los catálogos definitivos.
- La capa de servicio bloquea la generación si existen exclusiones y no se confirmó expresamente.
- El informe JSON registra las exclusiones por fila y campo, separadas de errores y advertencias.
- Se agregan pruebas para la confirmación obligatoria y la trazabilidad de exclusiones.

## 0.3.3 · Compatibilidad de datos y robustez de imágenes

- Filas sin nombre o precio válido se excluyen con advertencias y no bloquean los productos restantes.
- Categorías vacías recuperan el fallback histórico Sin categoría.
- Cambiar de planilla restablece la carpeta de imágenes predeterminada si la nueva ubicación no contiene Fotos/.
- Los atributos explícitos, incluso los valores negativos, prevalecen sobre inferencias históricas. Se evitan sellos ante negaciones directas y se conserva Org.
- Se agregan pruebas de integración para generación parcial, exclusiones, categorías e imágenes.

## 0.3.2 · Recuperación de paridad y correcciones de integración

- Se ajustan tipografías, tamaños de título, proporciones de imagen y membrete interior para recuperar el diseño del generador original.
- Se restaura el logo en las páginas interiores, la banda superior verde, la línea dorada y el pie institucional.
- Se recupera la barra inferior oscura de contacto en la portada, los iconos y el formato original de teléfonos.
- Se recupera el fallback histórico `Marca desconocida` para productos sin marca y el orden original por categoría, marca y nombre.

- Se restablece **Interno De La Buena** como perfil predeterminado y se recupera la presentación de Compra, Venta sugerida y Margen declarado, sin fallar cuando alguno de esos campos opcionales está vacío.
- Se restaura el CSV interno completo del generador anterior: mantiene todas las columnas y valores originales de la planilla y agrega `RUTA_IMAGEN`. Los perfiles Público y Comercios continúan exportando únicamente los campos permitidos.
- Se recuperan las portadas por categoría: imagen con nombre normalizado si existe y, si no, la paleta corporativa rotativa original de 14 colores.
- Se recuperan sellos gráficos al lado del nombre del producto y, por defecto, las reglas históricas del generador (detección por nombre/descripción y categorías veganas automáticas). Se ofrece el modo `explicit` como alternativa conservadora configurable.
- Se recuperan iconos de contacto y tipografía Montserrat opcional, con variantes disponibles y respaldo tipográfico seguro.
- Se mantiene el índice con páginas, enlaces internos y marcadores de categoría; se mejora la búsqueda de descripciones por categoría para admitir el Excel, la carpeta local de datos o la carpeta de la aplicación.
- Se recupera la detección automática de una carpeta `Fotos` junto a la planilla cuando el usuario no eligió otra carpeta manualmente.
- Se elimina una portada de categoría duplicada que se había introducido en la revisión anterior.
- El restaurador del paquete usa descompresión Zstandard por streaming, compatible con frames sin tamaño declarado, verifica integridad y valida el contenido antes de extraer.
- Se amplía la suite a 33 pruebas automatizadas con casos de paridad del comportamiento original y normalización de saltos de línea CRLF/LF entre sistemas operativos.

## 0.3.1 · Revisión de calidad

- Corregida la interpretación de booleanos nativos de Excel y valores numéricos 1/0 para atributos verificables.
- Aplicado redondeo comercial `ROUND_HALF_UP` a importes PDF y CSV.
- Descripciones largas separadas de la tabla de ficha para permitir paginación real sin `LayoutError`.
- Interfaz bloquea controles de entrada/opciones durante trabajos en segundo plano y evita que se cambie el contexto de una generación activa.
- Previsualizaciones con nombres únicos y apertura del visor protegida ante errores del sistema.

## 0.3.0 · Aplicación de escritorio local

- Interfaz gráfica con Tkinter; no requiere navegador ni servidor web.
- De La Buena configurado como negocio predeterminado.
- Importación Excel/CSV, normalización de encabezados y validación previa.
- Importes interpretados con criterio regional argentino y evaluación limitada de fórmulas aritméticas constantes.
- Atributos comerciales explícitos; los datos vacíos se representan como pendientes.
- Asociación de imágenes por referencia exacta o SKU, evitando coincidencias ambiguas.
- Generación PDF vertical/horizontal con índice paginado, enlaces internos y marcadores por categoría.
- Informe de validación, historial local e integración con pruebas automatizadas.
