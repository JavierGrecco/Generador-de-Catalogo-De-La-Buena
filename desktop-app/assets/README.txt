Colocá aquí los recursos gráficos de De La Buena.

Carpeta de recursos esperada: Fotos/ (por defecto, dentro del directorio de datos del usuario). También se detecta una carpeta Fotos junto a la planilla cuando no se eligió otra manualmente.

Portada y contacto:
- logo.png / logo.jpg / logo.webp: logotipo en la portada.
- portada.jpg / portada.png / portada.webp: fondo opcional de la portada, adaptable a ambas orientaciones.
- whatsapp.png / whatsapp.jpg / whatsapp.webp: icono de WhatsApp.
- instagram.png / instagram.jpg / instagram.webp: icono de Instagram.

Portadas por categoría:
- Guardar el recurso con el nombre normalizado de la categoría (sin tildes, espacios convertidos a guion bajo y mayúsculas). Ejemplo: JUGOS_CLASICOS.jpg.
- Cuando no exista una imagen, el motor utiliza la paleta corporativa original de 14 colores.

Sellos gráficos:
- sello_organico.png
- sello_vegano.png
- sello_singluten.png
Por defecto, el PDF preserva la detección histórica del generador original (palabras clave en nombre/descripción y categorías veganas predefinidas). Se puede configurar catalog.seal_detection = "explicit" en settings.json para no inferir. Los valores exportados al CSV siempre reflejan los datos declarados en la planilla.

Fotografías de producto:
- SKU.jpg / SKU.png o el nombre de archivo declarado en la columna Imagen.
- Se admite JPG, JPEG, PNG, WEBP, TIFF, BMP, GIF y AVIF según el soporte de Pillow.
- Si hay varias coincidencias posibles, no se elige una automáticamente.


Identidad visual incorporada en la aplicación:
- brand/delabuena-logo.jpg: sello original utilizado en la cabecera y el icono de ventana.
- Los scripts de compilación generan el recurso ICNS (macOS) y el ICO (Windows) temporalmente desde el sello original; no hace falta mantener variantes generadas en el repositorio.
