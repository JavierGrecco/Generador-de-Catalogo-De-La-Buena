from __future__ import annotations

import sys


if __name__ == "__main__" and "--self-test" in sys.argv:
    # Modo de comprobación del ejecutable empaquetado; no crea una ventana.
    from catalogos_app.runtime import run_runtime_smoke_test

    try:
        run_runtime_smoke_test()
    except Exception:
        sys.exit(1)
    sys.exit(0)


from catalogos_app.ui import main


if __name__ == "__main__":
    main()
