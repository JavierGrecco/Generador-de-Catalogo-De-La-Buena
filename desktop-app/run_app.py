from __future__ import annotations

import sys


def main() -> None:
    if "--self-test" in sys.argv:
        # Smoke test del ejecutable empaquetado: no abre una ventana.
        from catalogos_app.runtime import run_runtime_smoke_test

        try:
            run_runtime_smoke_test()
        except Exception:
            sys.exit(1)
        return

    from catalogos_app.ui import main as run_gui

    run_gui()


if __name__ == "__main__":
    main()
