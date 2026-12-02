# Prueba local en MacBook — De La Buena Catálogos Desktop

**Estado: pendiente de validación en el equipo real.**  
**Rama única de trabajo:** \`feature/desktop-app-macos-windows\`  
**Regla de incorporación:** no hacer merge a \`main\` hasta completar esta prueba y revisar los resultados.

## Objetivo

Probar la aplicación de escritorio 0.3.4 en una MacBook con los archivos reales del negocio, compararla con el generador original y confirmar que la experiencia funciona en macOS. La planilla, las fotos, el logo, los sellos y los PDF comerciales deben permanecer en tu MacBook: no los subas al repositorio ni a GitHub.

## 1. Identificar el equipo y comprobar Tkinter

Abrir Terminal y ejecutar:

\`\`\`bash
sw_vers -productVersion
uname -m
python3 --version
python3 -c "import sys, platform, tkinter; print(sys.executable); print(platform.machine()); print('Tk', tkinter.TkVersion)"
python3 -m tkinter
\`\`\`

El último comando debe abrir una pequeña ventana de prueba de Tkinter. Cerrarla para continuar.

- Apple Silicon normalmente debe informar \`arm64\`.
- Mac Intel debe informar \`x86_64\`.
- La arquitectura informada por Python debe coincidir con la arquitectura nativa que se quiere probar. Si no coincide o Tkinter no abre, anotar el resultado antes de seguir. En macOS se recomienda instalar Python desde el instalador oficial de python.org que incluya Tcl/Tk.

## 2. Descargar exactamente la rama de prueba

En una carpeta de trabajo, ejecutar:

\`\`\`bash
git clone --single-branch --branch feature/desktop-app-macos-windows https://github.com/JavierGrecco/Generador-de-Catalogo-De-La-Buena.git
cd Generador-de-Catalogo-De-La-Buena
git fetch origin main
git status --short --branch
git rev-parse HEAD
\`\`\`

La rama activa debe ser \`feature/desktop-app-macos-windows\`. Para verificar que el generador histórico no fue reemplazado ni modificado:

\`\`\`bash
test "$(git rev-parse origin/main:generador_catalogo.py)" = "$(git rev-parse HEAD:generador_catalogo.py)" && echo "OK: generador original idéntico a main"
\`\`\`

El resultado esperado es \`OK: generador original idéntico a main\`. No cambiar de rama ni hacer merge durante esta validación.

## 3. Instalar y ejecutar la aplicación desde el código

\`\`\`bash
cd desktop-app
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e '.[dev]'
python -m compileall -q catalogos_app tests
python -m ruff check catalogos_app tests
python -m pytest -q
\`\`\`

La suite actual de la aplicación contiene **42 pruebas**. Deben terminar todas correctamente. Luego, volver al directorio raíz y verificar la compilación sintáctica del generador original y el restaurador de compatibilidad:

\`\`\`bash
cd ..
python -m py_compile generador_catalogo.py
python -m pytest -q tests/test_restore_desktop_source.py
\`\`\`

Para abrir la interfaz, volver a \`desktop-app/\`, activar el entorno virtual si fuera necesario y ejecutar:

\`\`\`bash
cd desktop-app
source .venv/bin/activate
python -m catalogos_app
\`\`\`

## 4. Preparar una comparación segura con el catálogo actual

1. Crear una carpeta de prueba fuera del repositorio, por ejemplo \`PruebaMacBook/\`.
2. Copiar allí una copia de la planilla que se utiliza habitualmente y la carpeta \`Fotos/\` correspondiente. Incluir también \`descripciones_categorias.txt\`, logo, portada, sellos y tipografías si se usan.
3. Ejecutar el generador original con una copia de esos mismos datos y guardar sus PDF/CSV como referencia.
4. En la aplicación nueva, seleccionar esa misma planilla de prueba. Mantener la carpeta \`Fotos/\` junto a la planilla para comprobar la detección automática.
5. No trabajar sobre la única copia de la planilla ni reemplazar los catálogos que utiliza el negocio.

No es necesario ni recomendable compartir esos archivos comerciales para reportar el resultado.

## 5. Lista de aceptación funcional

Marcar cada punto después de probarlo con la planilla y los recursos reales:

- [ ] La ventana abre, responde y permite seleccionar archivos y carpetas.
- [ ] La identidad, los datos de contacto y la paleta predeterminados corresponden a De La Buena.
- [ ] El perfil inicial es **Interno De La Buena**.
- [ ] La carpeta \`Fotos/\` junto a la planilla se detecta automáticamente; las fotografías se vinculan por SKU o referencia.
- [ ] Las portadas de categoría muestran su fotografía cuando existe y, si no existe, usan la paleta histórica de 14 colores.
- [ ] Se muestran correctamente logo, portada general, imágenes, tipografías disponibles y sellos Orgánico, Vegano y Sin TACC.
- [ ] Las descripciones de categoría se leen desde \`descripciones_categorias.txt\`.
- [ ] Las categorías vacías se muestran como «Sin categoría».
- [ ] Las filas sin nombre o sin precio de venta válido y los SKU duplicados posteriores se informan como excluidos; no desaparecen los demás productos válidos.
- [ ] Antes de generar, la interfaz muestra las exclusiones y pide confirmación. Cancelar no debe producir una generación definitiva con esas exclusiones pendientes.
- [ ] El perfil Interno muestra Compra, Venta sugerida y Margen declarado cuando esos datos existen.
- [ ] El PDF vertical y el horizontal se generan, conservan el orden esperado y tienen índice/navegación funcional.
- [ ] El CSV Interno conserva los encabezados y valores originales y agrega \`RUTA_IMAGEN\`.
- [ ] Los perfiles Público y Comercios no exponen costos ni márgenes internos. Comercios exige un precio mayorista explícito.
- [ ] La previsualización funciona y no se confunde con una generación definitiva.
- [ ] El historial local registra las generaciones y una nueva ejecución no sobrescribe catálogos anteriores.
- [ ] El resultado se compara con el PDF/CSV del generador original: cantidad y orden de productos, precios, textos, fotografías, sellos, portadas e índice.

Cuando la planilla real no contenga algún caso (por ejemplo, categoría vacía o SKU duplicado), probarlo solo en una copia de prueba de la planilla, nunca en el archivo original.

## 6. Compilar y abrir la aplicación macOS (prueba adicional recomendada)

Con el entorno virtual de \`desktop-app/\` activado:

\`\`\`bash
python -m pip install -e '.[dev,build]'
./scripts/build_mac.sh
open dist/DeLaBuenaCatalogos.app
\`\`\`

La compilación debe ejecutarse en la propia MacBook. Abrir la aplicación empaquetada y repetir las pruebas básicas de inicio, selección de planilla, detección de fotos y generación de un catálogo. Esta es una compilación local de validación: todavía no es un paquete firmado ni notarizado para distribución general.

## 7. Qué resultado devolver para cerrar la validación

Compartir únicamente estos datos, sin adjuntar planillas, precios, imágenes ni PDF comerciales:

- Modelo de MacBook y versión de macOS.
- Arquitectura informada por \`uname -m\` y por Python.
- Versión de Python y resultado de la prueba Tkinter.
- Resultado de Ruff y Pytest (incluido el número de pruebas aprobadas).
- Si la interfaz abrió y si se generaron correctamente ambos PDF y el CSV.
- Puntos de la lista que fallaron, con el texto del error y el paso en el que ocurrió.
- Si también se compiló y abrió \`DeLaBuenaCatalogos.app\`.

Con ese resultado corregiremos lo que aparezca en esta misma rama. **El merge a \`main\` queda pendiente de tu aprobación después de la prueba en la MacBook.**
