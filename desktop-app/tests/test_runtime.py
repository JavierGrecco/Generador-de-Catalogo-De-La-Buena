from __future__ import annotations

import os

import pytest


def test_packaged_runtime_smoke_test_loads_core_modules():
    pytest.importorskip("tkinter")

    from catalogos_app.runtime import run_runtime_smoke_test

    run_runtime_smoke_test()


def test_windows_dpi_bootstrap_is_safe_and_optional():
    from catalogos_app.platform_utils import enable_windows_dpi_awareness

    result = enable_windows_dpi_awareness()
    assert isinstance(result, bool)
    if os.name != "nt":
        assert result is False



def test_de_la_buena_brand_logo_is_bundled_and_readable():
    from PIL import Image

    from catalogos_app.ui import _brand_asset_path

    logo = _brand_asset_path("delabuena-logo.jpg")
    assert logo.is_file()
    with Image.open(logo) as image:
        assert image.size == (192, 192)
        assert image.format == "JPEG"
