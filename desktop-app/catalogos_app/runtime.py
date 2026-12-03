from __future__ import annotations

import importlib


def run_runtime_smoke_test() -> None:
    """Comprueba dependencias gráficas y módulos clave en el entorno empaquetado.

    Se ejecuta con --self-test en los runners Windows y macOS sin abrir la ventana principal.
    """
    import tkinter

    # Tcl se inicializa sin requerir una pantalla ni crear una ventana visible.
    interpreter = tkinter.Tcl()
    if not interpreter.eval("info patchlevel"):
        raise RuntimeError("No se pudo inicializar el runtime Tcl incluido.")

    for module_name in (
        "openpyxl",
        "PIL",
        "reportlab",
        "catalogos_app.config",
        "catalogos_app.images",
        "catalogos_app.importer",
        "catalogos_app.models",
        "catalogos_app.pdf_generator",
        "catalogos_app.service",
        "catalogos_app.platform_utils",
        "catalogos_app.ui",
    ):
        importlib.import_module(module_name)
