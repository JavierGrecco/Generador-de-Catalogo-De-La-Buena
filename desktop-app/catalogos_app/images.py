from __future__ import annotations

import re
import unicodedata
from pathlib import Path

from .models import ImportResult, Issue

SUPPORTED_IMAGES = {".jpg", ".jpeg", ".png", ".webp", ".tif", ".tiff", ".bmp", ".gif", ".avif"}


def resolve_images_folder(source_file: str | Path, fallback: str | Path) -> Path:
    # Prefer Fotos beside the selected sheet, otherwise use the local fallback.
    source_dir = Path(source_file).expanduser().resolve().parent
    adjacent = source_dir / "Fotos"
    return adjacent if adjacent.is_dir() else Path(fallback).expanduser()


def _key(value: str) -> str:
    value = unicodedata.normalize("NFKD", value)
    value = "".join(ch for ch in value if not unicodedata.combining(ch))
    return re.sub(r"[^a-zA-Z0-9]+", "", value).casefold()


def attach_images(result: ImportResult, folder: str | Path) -> None:
    image_dir = Path(folder).expanduser()
    if not image_dir.exists() or not image_dir.is_dir():
        result.issues.append(Issue(0, "imágenes", f"No se encontró la carpeta de imágenes: {image_dir}", "warning"))
        return
    by_stem: dict[str, list[Path]] = {}
    for path in image_dir.iterdir():
        if path.is_file() and path.suffix.lower() in SUPPORTED_IMAGES:
            by_stem.setdefault(_key(path.stem), []).append(path)
    for product in result.products:
        candidates: list[Path] = []
        refs = [product.image_ref, product.sku]
        for ref in refs:
            if ref:
                ref_path = Path(ref)
                lookup_ref = ref_path.stem if ref_path.suffix.lower() in SUPPORTED_IMAGES else ref
                candidates = by_stem.get(_key(lookup_ref), [])
                if candidates:
                    break
        if len(candidates) == 1:
            product.image_path = candidates[0]
        elif len(candidates) > 1:
            result.issues.append(Issue(product.row_number, "imagen", f"Hay varias imágenes que coinciden con {product.image_ref or product.sku}; no se eligió ninguna.", "warning"))
        elif product.image_ref or product.sku:
            result.issues.append(Issue(product.row_number, "imagen", f"No se encontró una imagen para {product.image_ref or product.sku}.", "warning"))
        else:
            result.issues.append(Issue(product.row_number, "imagen", "Producto sin referencia de imagen.", "warning"))
