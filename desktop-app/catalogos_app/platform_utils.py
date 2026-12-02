from __future__ import annotations

import os


def enable_windows_dpi_awareness() -> bool:
    """Activa el escalado por monitor en Windows antes de crear ventanas Tk.

    Devuelve False en otros sistemas o cuando Windows ya fijó la política DPI.
    No debe impedir que la aplicación abra si una API no está disponible.
    """
    if os.name != "nt":
        return False

    try:
        import ctypes

        user32 = ctypes.windll.user32
        set_context = getattr(user32, "SetProcessDpiAwarenessContext", None)
        if set_context is not None:
            # DPI_AWARENESS_CONTEXT_PER_MONITOR_AWARE_V2 (Windows 10 1703+).
            if set_context(ctypes.c_void_p(-4)):
                return True
    except (AttributeError, OSError, TypeError):
        pass

    try:
        import ctypes

        result = ctypes.windll.shcore.SetProcessDpiAwareness(2)
        if result == 0:
            return True
    except (AttributeError, OSError, TypeError):
        pass

    try:
        import ctypes

        ctypes.windll.user32.SetProcessDPIAware()
        return True
    except (AttributeError, OSError, TypeError):
        return False
