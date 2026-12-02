#!/usr/bin/env python3
"""Apply the reviewed 0.3.3 compatibility migration to the restored desktop source."""
from __future__ import annotations

import argparse
from pathlib import Path


def replace_once(path: Path, old: str, new: str) -> None:
    source = path.read_text(encoding="utf-8")
    if old not in source:
        if new in source:
            return
        raise RuntimeError(f"Expected block not found in {path}")
    if source.count(old) != 1:
        raise RuntimeError(f"Expected exactly one block in {path}")
    path.write_text(source.replace(old, new, 1), encoding="utf-8")


def append_once(path: Path, block: str) -> None:
    source = path.read_text(encoding="utf-8")
    if block.strip() not in source:
        path.write_text(source.rstrip() + "\n\n" + block.strip() + "\n", encoding="utf-8")


def replace_function(path: Path, function_name: str, replacement: str, next_function: str) -> None:
    source = path.read_text(encoding="utf-8")
    start = source.find(f"def {function_name}(")
    end = source.find(f"def {next_function}(", start + 1)
    if start < 0 or end < 0:
        if replacement.strip() in source:
            return
        raise RuntimeError(f"Could not locate {function_name} boundaries in {path}")
    source = source[:start] + replacement.rstrip() + "\n\n" + source[end:]
    path.write_text(source, encoding="utf-8")


def apply(root: Path) -> None:
    app = root / "catalogos_app"
    replace_once(
        app / "importer.py",
        """        row_has_error = False
        if not name:
            result.issues.append(Issue(row_number, "PRODUCTOS", "El producto no tiene nombre."))
            row_has_error = True
        if not category:
            result.issues.append(Issue(row_number, "CATEGORIA", "El producto no tiene categoría."))
            row_has_error = True
        if sale_price is None or sale_price <= 0:
            result.issues.append(Issue(row_number, "PRECIO VTA SUGERIDO", "El precio de venta falta, no es numérico o no es mayor que cero."))
            row_has_error = True
""",
        """        row_has_error = False
        if not name:
            result.issues.append(Issue(
                row_number, "PRODUCTOS",
                "Fila excluida: el producto no tiene nombre.", "warning",
            ))
            row_has_error = True
        if not category:
            category = "Sin categoría"
            result.issues.append(Issue(
                row_number, "CATEGORIA",
                "No se informó categoría; se utilizará 'Sin categoría'.", "warning",
            ))
        if sale_price is None or sale_price <= 0:
            result.issues.append(Issue(
                row_number, "PRECIO VTA SUGERIDO",
                "Fila excluida: el precio de venta falta, no es numérico o no es mayor que cero.",
                "warning",
            ))
            row_has_error = True
""",
    )
    replace_once(
        app / "images.py",
        "\ndef _key(value: str) -> str:\n",
        """
def resolve_images_folder(source_file: str | Path, fallback: str | Path) -> Path:
    # Prefer Fotos beside the selected sheet, otherwise use the local fallback.
    source_dir = Path(source_file).expanduser().resolve().parent
    adjacent = source_dir / "Fotos"
    return adjacent if adjacent.is_dir() else Path(fallback).expanduser()


def _key(value: str) -> str:
""",
    )
    replace_once(
        app / "ui.py",
        "from .config import load_settings, save_settings, settings_path, user_data_dir\n",
        "from .config import load_settings, save_settings, settings_path, user_data_dir\nfrom .images import resolve_images_folder\n",
    )
    replace_once(
        app / "ui.py",
        """            adjacent_photos = self.source_path.parent / "Fotos"
            if self.images_path_auto and adjacent_photos.is_dir():
                self.images_path = adjacent_photos
                self.images_label.configure(text=str(self.images_path))
""",
        """            if self.images_path_auto:
                self.images_path = resolve_images_folder(
                    self.source_path, user_data_dir() / "Fotos"
                )
                self.images_label.configure(text=str(self.images_path))
""",
    )
    seal_function = """def _has_non_negated_claim(text: str, phrase: str) -> bool:
    # Busca una mención completa y descarta negaciones directas como "no es orgánico".
    start = 0
    while True:
        index = text.find(phrase, start)
        if index < 0:
            return False
        end = index + len(phrase)
        left_ok = index == 0 or not (phrase[0].isalpha() and text[index - 1].isalpha())
        right_ok = end == len(text) or not (phrase[-1].isalpha() and text[end].isalpha())
        prefix = text[max(0, index - 48):index]
        negated = re.search(r"\\bNO(?:\\s+\\w+){0,5}\\s*$", prefix) is not None
        if left_ok and right_ok and not negated:
            return True
        start = index + 1


def _legacy_seal_flags(product: Product) -> dict[str, bool]:
    # Mantiene las reglas del generador original y respeta un valor explícito,
    # incluido False, cuando la planilla realmente informa esa columna.
    text = unicodedata.normalize(
        "NFKD", f"{product.name} {product.description}"
    )
    text = "".join(char for char in text if not unicodedata.combining(char)).upper()
    organic = any(
        _has_non_negated_claim(text, phrase)
        for phrase in ("ORGANICO", "ORGANICA", "ORGANICOS", "ORGANICAS", "ORG.")
    )
    vegan = any(
        _has_non_negated_claim(text, phrase)
        for phrase in ("VEGANO", "VEGANA", "VEGANOS", "VEGANAS")
    )
    gluten_free = any(
        _has_non_negated_claim(text, phrase)
        for phrase in ("SIN GLUTEN", "SIN TACC", "APTO CELIACOS")
    )
    # Compatibilidad histórica: estas categorías eran veganas por defecto.
    vegan = vegan or product.category.upper() in LEGACY_VEGAN_CATEGORIES
    flags = {
        "organic": organic,
        "vegan": vegan,
        "gluten_free": gluten_free,
    }
    for field_name in flags:
        explicit_value = getattr(product, field_name)
        if explicit_value is not None:
            flags[field_name] = explicit_value is True
    return flags
"""
    replace_function(app / "pdf_generator.py", "_legacy_seal_flags", seal_function, "_seal_flags")
    replace_once(app / "models.py", '    brand: str = "Marca no informada"\n', '    brand: str = "Marca desconocida"\n')
    importer_path = app / "importer.py"
    importer_text = importer_path.read_text(encoding="utf-8")
    importer_text = importer_text.replace("Marca no informada", "Marca desconocida")
    importer_path.write_text(importer_text, encoding="utf-8")
    replace_once(app / "__init__.py", '__version__ = "0.3.2"', '__version__ = "0.3.3"')
    replace_once(root / "pyproject.toml", 'version = "0.3.2"', 'version = "0.3.3"')

    append_once(root / "tests" / "test_importer.py", """
def test_empty_category_uses_original_fallback(tmp_path: Path):
    path = tmp_path / "empty_category.csv"
    path.write_text(
        "CATEGORIA;PRODUCTOS;MARCAS;PRECIO VTA SUGERIDO\\n"
        ";Jugo A;De La Buena;1500\\n",
        encoding="utf-8",
    )
    result = import_products(path)
    assert result.can_generate
    assert len(result.products) == 1
    assert result.products[0].category == "Sin categoría"
    assert any(issue.field == "CATEGORIA" for issue in result.warnings)


def test_invalid_product_rows_are_excluded_without_blocking_valid_rows(tmp_path: Path):
    path = tmp_path / "mixed_validity.csv"
    path.write_text(
        "CATEGORIA;PRODUCTOS;MARCAS;PRECIO VTA SUGERIDO\\n"
        "Jugos;Jugo válido;De La Buena;1500\\n"
        "Jugos;;De La Buena;1700\\n"
        "Jugos;Jugo sin precio;De La Buena;\\n",
        encoding="utf-8",
    )
    result = import_products(path)
    assert result.can_generate
    assert [product.name for product in result.products] == ["Jugo válido"]
    assert len(result.warnings) >= 2
    assert not result.errors
""")
    append_once(root / "tests" / "test_service.py", """
def test_generation_continues_with_valid_rows_and_reports_exclusions(tmp_path: Path, monkeypatch):
    import json

    monkeypatch.setattr(service, "user_data_dir", lambda: tmp_path / "config" / "DeLaBuenaCatalogos")
    source = tmp_path / "lista_mixta.csv"
    source.write_text(
        "CATEGORIA;PRODUCTOS;MARCAS;PRECIO VTA SUGERIDO\\n"
        "Jugos;Jugo válido;De La Buena;1500\\n"
        "Jugos;;De La Buena;1700\\n"
        "Jugos;Jugo sin precio;De La Buena;\\n",
        encoding="utf-8",
    )
    output = generate_catalogs(source, None, tmp_path / "out", DEFAULT_SETTINGS, "interno")
    assert (output / "catalogo_vertical.pdf").is_file()
    csv_text = (output / "catalogo_completo.csv").read_text(encoding="utf-8-sig")
    assert "Jugo válido" in csv_text
    assert "Jugo sin precio" not in csv_text
    report = json.loads((output / "informe_validacion.json").read_text(encoding="utf-8"))
    assert report["products_ready"] == 1
    assert len(report["warnings"]) >= 2
    assert report["errors"] == []
""")
    append_once(root / "tests" / "test_pdf.py", """
def test_legacy_seals_prioritize_explicit_true_and_false_values():
    from catalogos_app.models import Product
    from catalogos_app.pdf_generator import _seal_flags

    product = Product(
        row_number=2, name="Jugo orgánico y vegano sin TACC",
        category="JUGO CLASICOS", organic=False, vegan=False, gluten_free=True,
    )
    assert _seal_flags(product, "legacy") == {
        "organic": False, "vegan": False, "gluten_free": True,
    }


def test_legacy_seals_do_not_treat_obvious_negations_as_claims():
    from catalogos_app.models import Product
    from catalogos_app.pdf_generator import _seal_flags

    product = Product(
        row_number=2, name="Producto de prueba", category="OTRA CATEGORIA",
        description="No es orgánico, no apto para veganos y no es sin TACC.",
    )
    assert _seal_flags(product, "legacy") == {
        "organic": False, "vegan": False, "gluten_free": False,
    }


def test_legacy_seal_detection_keeps_original_org_abbreviation():
    from catalogos_app.models import Product
    from catalogos_app.pdf_generator import _seal_flags

    product = Product(
        row_number=2, name="Producto de prueba", category="OTRA CATEGORIA",
        description="El proveedor indica Org.",
    )
    assert _seal_flags(product, "legacy")["organic"] is True
""")

    image_tests = root / "tests" / "test_images.py"
    if not image_tests.exists():
        image_tests.write_text("""from pathlib import Path

from catalogos_app.images import resolve_images_folder


def test_resolve_images_folder_prefers_fotos_next_to_selected_source(tmp_path: Path):
    source_dir = tmp_path / "first"
    source_dir.mkdir()
    source = source_dir / "lista.xlsx"
    source.touch()
    adjacent = source_dir / "Fotos"
    adjacent.mkdir()
    fallback = tmp_path / "user-data" / "Fotos"
    fallback.mkdir(parents=True)
    assert resolve_images_folder(source, fallback) == adjacent


def test_resolve_images_folder_resets_to_fallback_when_new_source_has_no_fotos(tmp_path: Path):
    first_dir = tmp_path / "first"
    first_dir.mkdir()
    (first_dir / "Fotos").mkdir()
    second_dir = tmp_path / "second"
    second_dir.mkdir()
    second_source = second_dir / "lista.xlsx"
    second_source.touch()
    fallback = tmp_path / "user-data" / "Fotos"
    fallback.mkdir(parents=True)
    assert resolve_images_folder(second_source, fallback) == fallback
""", encoding="utf-8")
    else:
        raise RuntimeError("tests/test_images.py already exists; review before applying migration")

    replace_once(root / "README.md", "Versión de trabajo: 0.3.2", "Versión de trabajo: 0.3.3")
    replace_once(
        root / "README.md",
        "- Validación previa de columnas, nombres, categorías, precios, SKU repetidos y atributos pendientes.\n",
        "- Validación previa de columnas, nombres, categorías, precios, SKU repetidos y atributos pendientes.\n"
        "- Las filas sin nombre o precio válido se excluyen con una advertencia, sin bloquear los demás productos. Las categorías vacías recuperan el valor histórico «Sin categoría».\n",
    )
    replace_once(root / "README.md", "Marca (si falta, se muestra “Marca no informada”)", "Marca (si falta, se muestra “Marca desconocida”)")
    replace_once(root / "README.md", "33 pruebas automatizadas", "41 pruebas automatizadas")
    replace_once(root / "README.md", "La versión 0.3.2 recupera", "La versión 0.3.3 recupera")
    replace_once(
        root / "README.md",
        "además de corregir errores de datos y de integración detectados durante la revisión.",
        "y corrige la validación de filas para que un producto incompleto no impida generar los demás.",
    )

    changelog = root / "CHANGELOG.md"
    marker = "## 0.3.2 · Recuperación de paridad y correcciones de integración\n"
    addition = (
        "## 0.3.3 · Compatibilidad de datos y robustez de imágenes\n\n"
        "- Filas sin nombre o precio válido se excluyen con advertencias y no bloquean los productos restantes.\n"
        "- Categorías vacías recuperan el fallback histórico Sin categoría.\n"
        "- Cambiar de planilla restablece la carpeta de imágenes predeterminada si la nueva ubicación no contiene Fotos/.\n"
        "- Los atributos explícitos, incluso los valores negativos, prevalecen sobre inferencias históricas. Se evitan sellos ante negaciones directas y se conserva Org.\n"
        "- Se agregan pruebas de integración para generación parcial, exclusiones, categorías e imágenes.\n\n"
    )
    current = changelog.read_text(encoding="utf-8")
    if addition.strip() not in current:
        if marker not in current:
            raise RuntimeError("Changelog 0.3.2 marker not found")
        changelog.write_text(current.replace(marker, addition + marker, 1), encoding="utf-8")

    checklist = root / "CHECKLIST_PILOTO.md"
    needle = "- [ ] Revisar productos con SKU vacío o repetido.\n"
    extra = (
        "- [ ] Confirmar que filas sin nombre/precio se excluyan con advertencia sin bloquear productos válidos.\n"
        "- [ ] Confirmar el fallback de categoría Sin categoría.\n"
        "- [ ] Cambiar entre planillas de carpetas distintas y verificar que no se reutilicen fotos anteriores.\n"
    )
    current = checklist.read_text(encoding="utf-8")
    if extra.strip() not in current:
        if needle not in current:
            raise RuntimeError("Pilot checklist insertion point not found")
        checklist.write_text(current.replace(needle, needle + extra, 1), encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path("desktop-app"))
    args = parser.parse_args()
    apply(args.root)
    print(f"Desktop compatibility migration applied to {args.root.resolve()}")


if __name__ == "__main__":
    main()
