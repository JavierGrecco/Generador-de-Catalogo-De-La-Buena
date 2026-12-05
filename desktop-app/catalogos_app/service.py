from __future__ import annotations

import re
import shutil
import sqlite3
from datetime import datetime
from pathlib import Path

from .config import user_data_dir
from .images import attach_images
from .importer import import_products
from .models import ImportResult, Issue
from .pdf_generator import generate_pdf, write_public_csv, write_validation_report


def history_db() -> Path:
    path = user_data_dir() / "history.sqlite3"
    path.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(path) as connection:
        connection.execute("""CREATE TABLE IF NOT EXISTS generations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            created_at TEXT NOT NULL,
            source_name TEXT NOT NULL,
            products INTEGER NOT NULL,
            profile TEXT NOT NULL,
            output_folder TEXT NOT NULL
        )""")
    return path


def recent_generations(limit: int = 30) -> list[tuple]:
    path = history_db()
    with sqlite3.connect(path) as connection:
        rows = connection.execute(
            "SELECT created_at, source_name, products, profile, output_folder FROM generations ORDER BY id DESC LIMIT ?",
            (max(1, min(int(limit), 200)),),
        ).fetchall()
    return rows


def load_and_validate(source: Path, images: Path | None = None) -> ImportResult:
    result = import_products(source)
    if images is not None:
        attach_images(result, images)
    return result


def validate_profile(result: ImportResult, profile: str) -> list[Issue]:
    if profile not in {"interno", "publico", "comercios"}:
        return [Issue(0, "perfil", "El perfil seleccionado no es válido.")]
    if profile in {"interno", "publico"}:
        return []
    missing = [product for product in result.products if product.wholesale_price is None or product.wholesale_price <= 0]
    return [Issue(product.row_number, "PRECIO COMERCIO", f"{product.name}: falta PRECIO COMERCIO / PRECIO MAYORISTA.") for product in missing]


def generate_catalogs(source: Path, images: Path | None, output_root: Path,
                      settings: dict, profile: str,
                      on_progress=None, confirm_exclusions: bool = False) -> Path:
    if profile not in {"interno", "publico", "comercios"}:
        raise ValueError("Seleccioná el perfil Interno, Público o Comercios.")
    result = load_and_validate(source, images)
    profile_errors = validate_profile(result, profile)
    if not result.can_generate or profile_errors:
        messages = "\n".join(
            [f"Fila {i.row_number} · {i.field}: {i.message}" for i in result.errors]
            + [f"Fila {i.row_number} · {i.field}: {i.message}" for i in profile_errors]
        )
        raise ValueError("La planilla tiene errores que deben corregirse:\n" + messages)

    if result.excluded and not confirm_exclusions:
        excluded_rows = sorted({issue.row_number for issue in result.excluded if issue.row_number > 0})
        details = "\n".join(
            f"Fila {issue.row_number} · {issue.field}: {issue.message}"
            for issue in result.excluded[:10]
        )
        remaining = max(0, len(result.excluded) - 10)
        if remaining:
            details += f"\n… y {remaining} observaciones de exclusión más."
        raise ValueError(
            f"Hay {len(excluded_rows)} fila(s) con datos excluidos. "
            "Revisá el informe y confirmá explícitamente antes de generar.\n" + details
        )

    catalog = settings["catalog"]
    if not catalog.get("portrait", True) and not catalog.get("landscape", True):
        raise ValueError("Seleccioná al menos un formato PDF (vertical u horizontal).")

    timestamp = datetime.now().astimezone().strftime("%Y%m%d_%H%M%S_%f")
    safe_name = re.sub(r"[^A-Za-z0-9._-]+", "_", source.stem).strip("._-")[:40] or "catalogo"
    output_folder = output_root / f"{timestamp}_{safe_name}"
    staging_folder = output_root / f".{timestamp}_{safe_name}.tmp"
    staging_folder.mkdir(parents=True, exist_ok=False)
    try:
        if on_progress:
            on_progress("Generando catálogos PDF…")
        if catalog.get("portrait", True):
            generate_pdf(result, settings, staging_folder / "catalogo_vertical.pdf", orientation="vertical", profile=profile, image_dir=images)
        if catalog.get("landscape", True):
            generate_pdf(result, settings, staging_folder / "catalogo_horizontal.pdf", orientation="horizontal", profile=profile, image_dir=images)
        if on_progress:
            on_progress("Exportando CSV e informe de control…")
        csv_name = {
            "interno": "catalogo_completo.csv",
            "publico": "catalogo_productos.csv",
            "comercios": "catalogo_comercios.csv",
        }[profile]
        write_public_csv(result, staging_folder / csv_name, profile)
        write_validation_report(result, staging_folder / "informe_validacion.json")
        staging_folder.replace(output_folder)
    except Exception:
        shutil.rmtree(staging_folder, ignore_errors=True)
        raise

    try:
        with sqlite3.connect(history_db()) as connection:
            connection.execute("INSERT INTO generations(created_at, source_name, products, profile, output_folder) VALUES (?, ?, ?, ?, ?)",
                               (datetime.now().astimezone().isoformat(timespec="seconds"), source.name,
                                len(result.products), profile, str(output_folder)))
    except sqlite3.Error:
        # Los archivos ya están terminados; no se descarta el catálogo por un fallo del historial.
        pass
    return output_folder
