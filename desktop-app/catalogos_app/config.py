from __future__ import annotations

import json
import os
import sys
from copy import deepcopy
from pathlib import Path
from typing import Any

APP_NAME = "DeLaBuenaCatalogos"

DEFAULT_SETTINGS: dict[str, Any] = {
    "business": {
        "name": "De La Buena",
        "tagline": "Sabores que hacen bien.",
        "whatsapp": ["2227-610778", "2227-518289"],
        "instagram": "@delabuenaof",
        "website": "",
        "primary_color": "#1e4a2e",
        "secondary_color": "#d4a373",
    },
    "catalog": {
        "default_profile": "interno",
        "show_prices": True,
        "show_descriptions": True,
        # Compatibilidad con el generador original: sellos inferidos desde
        # nombre, descripción y categorías veganas históricas. Puede cambiarse
        # a "explicit" para mostrar solo atributos declarados en la planilla.
        "seal_detection": "legacy",
        "portrait": True,
        "landscape": True,
        "currency_symbol": "$",
        "locale": "es_AR",
        "page_size": "A4",
    },
    "paths": {
        "images": "assets/Fotos",
        "category_descriptions": "descripciones_categorias.txt",
    },
}


def user_data_dir() -> Path:
    """Directorio de datos del usuario respetando las convenciones de cada SO."""
    if sys.platform == "darwin":
        base = Path.home() / "Library" / "Application Support"
    elif os.name == "nt":
        base = Path(os.environ.get("APPDATA", Path.home() / "AppData" / "Roaming"))
    else:
        base = Path(os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config"))
    return base / APP_NAME


def settings_path() -> Path:
    return user_data_dir() / "settings.json"


def load_settings(path: Path | None = None) -> dict[str, Any]:
    target = path or settings_path()
    settings = deepcopy(DEFAULT_SETTINGS)
    if target.exists():
        try:
            stored = json.loads(target.read_text(encoding="utf-8"))
            _deep_merge(settings, stored)
        except (OSError, json.JSONDecodeError) as exc:
            raise RuntimeError(f"No se pudo leer la configuración {target}: {exc}") from exc
    return settings


def save_settings(settings: dict[str, Any], path: Path | None = None) -> Path:
    target = path or settings_path()
    target.parent.mkdir(parents=True, exist_ok=True)
    temp = target.with_suffix(".json.tmp")
    temp.write_text(json.dumps(settings, ensure_ascii=False, indent=2), encoding="utf-8")
    temp.replace(target)
    return target


def _deep_merge(base: dict[str, Any], override: dict[str, Any]) -> None:
    for key, value in override.items():
        if isinstance(value, dict) and isinstance(base.get(key), dict):
            _deep_merge(base[key], value)
        else:
            base[key] = value
