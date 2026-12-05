# Contribuir y mantener el repositorio

## Fuente de verdad

- `main` es la rama principal y la fuente de verdad del proyecto.
- No trabajar directamente sobre `main`; utilizar ramas breves para cada mejora.
- No reescribir el historial compartido ni forzar actualizaciones de `main`.
- No eliminar `generador_catalogo.py` ni alterar su comportamiento histórico sin una tarea y aprobación específicas.

## Flujo de trabajo

1. Actualizar el repositorio local: `git checkout main` y `git pull --ff-only`.
2. Crear una rama descriptiva:
   - `feature/nombre-del-cambio` para nuevas funciones.
   - `fix/nombre-del-problema` para correcciones.
   - `docs/nombre-del-cambio` para documentación.
3. Realizar un cambio acotado y agregar pruebas cuando corresponda.
4. Ejecutar las verificaciones locales.
5. Abrir un Pull Request hacia `main`, explicar el motivo, el alcance, las pruebas y cualquier validación manual pendiente.
6. Integrar sólo cuando los checks sean satisfactorios. Se prefiere **Squash and merge** para mantener el historial principal legible.
7. Las ramas de PR fusionadas se eliminan automáticamente cuando no han avanzado desde el commit integrado y no tienen otra PR abierta.

## Pruebas de la aplicación

Requisitos: Python 3.11 o superior y Tcl/Tk disponible para ejecutar la interfaz.

```bash
cd desktop-app
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"
python -m ruff check catalogos_app tests
python -m pytest -q
python -m catalogos_app
```

En Windows, crear y activar el entorno con:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
python -m ruff check catalogos_app tests
python -m pytest -q
python -m catalogos_app
```

Los workflows de GitHub Actions validan Ubuntu, Windows y macOS. Los paquetes se compilan en runners nativos: macOS Apple Silicon, macOS Intel y Windows x64.

## Versiones y compilaciones

Al publicar una nueva versión de escritorio, mantener sincronizados:

- `desktop-app/catalogos_app/__init__.py`
- `desktop-app/pyproject.toml`
- `desktop-app/packaging/windows_version_info.txt`
- `desktop-app/CHANGELOG.md`
- `README.md` y `DESCARGAS.md`, cuando corresponda.

El workflow de compilación se ejecuta en cambios relevantes de `main` y mediante tags `desktop-v*`. Conserva sólo los tres paquetes más recientes de plataforma; los informes temporales de cobertura tienen retención breve.

## Datos y archivos

- No subir listas de precios reales, datos de comercios, fotos privadas, PDFs comerciales ni archivos de configuración locales.
- Utilizar `desktop-app/examples/lista_demo.csv` para reproducir problemas.
- Mantener las fotografías y datos reales fuera del repositorio.
- Los paquetes y los informes de validación se generan localmente o en GitHub Actions; revisar su contenido antes de publicarlos.
- Los archivos `releases/source-v0.3.x/` se conservan como respaldo de compatibilidad para las herramientas de restauración. No eliminarlos sin revisar sus pruebas.

## Revisión antes de integrar

- [ ] Ruff y pytest pasan.
- [ ] El generador histórico compila sin modificaciones accidentales.
- [ ] Se validaron los perfiles Interno, Público y Comercios afectados.
- [ ] Los PDFs vertical y horizontal conservan índice, marcadores y paginación.
- [ ] Las guías describen la interfaz y versión vigentes.
- [ ] No se incluyeron datos reales ni artefactos de compilación en el commit.
