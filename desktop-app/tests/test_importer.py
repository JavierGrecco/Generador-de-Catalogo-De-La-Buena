from decimal import Decimal
from pathlib import Path

from catalogos_app.importer import import_products, parse_bool, parse_decimal


def test_parse_argentine_prices():
    assert parse_decimal("$ 1.234,56") == Decimal("1234.56")
    assert parse_decimal("1234,50") == Decimal("1234.50")
    assert parse_decimal("1.234") == Decimal("1234")
    assert parse_decimal("12.500") == Decimal("12500")
    assert parse_decimal("=(100*1,10)+5") == Decimal("115.00")


def test_arithmetic_expression_is_safe():
    assert parse_decimal("=(2896*1.0911)+0.17") == Decimal("3159.9956")
    assert parse_decimal("=__import__('os').system('echo nope')") is None


def test_attributes_are_explicit(tmp_path: Path):
    path = tmp_path / "products.csv"
    path.write_text(
        "CATEGORIA;PRODUCTOS;MARCAS;PRECIO VTA SUGERIDO;DESCRIPCION;VEGANO\n"
        "Jugos;Jugo manzana;De La Buena;2500;No apto para veganos;No\n",
        encoding="utf-8",
    )
    result = import_products(path)
    assert result.can_generate
    assert result.products[0].vegan is False


def test_required_columns_report_error(tmp_path: Path):
    path = tmp_path / "bad.csv"
    path.write_text("PRODUCTOS;MARCAS\nJugo;De La Buena\n", encoding="utf-8")
    result = import_products(path)
    assert result.errors
    assert not result.can_generate


def test_duplicate_sku_excludes_later_row_and_keeps_first(tmp_path: Path):
    path = tmp_path / "duplicate.csv"
    path.write_text(
        "SKU;CATEGORIA;PRODUCTOS;MARCAS;PRECIO VTA SUGERIDO\n"
        "A1;Jugos;Jugo A;De La Buena;100\n"
        "A1;Jugos;Jugo B;De La Buena;200\n",
        encoding="utf-8",
    )
    result = import_products(path)
    assert len(result.products) == 1
    assert result.products[0].name == "Jugo A"
    assert any("SKU duplicado" in issue.message for issue in result.excluded)
    assert not result.errors


def test_bool_values():
    assert parse_bool("Sí") is True
    assert parse_bool("No") is False
    assert parse_bool("contiene vegano") is None
    assert parse_bool("") is None
    assert parse_bool(None) is None


def test_xlsx_arithmetic_formula_without_cell_references(tmp_path: Path):
    from openpyxl import Workbook
    path = tmp_path / "formula.xlsx"
    workbook = Workbook()
    sheet = workbook.active
    sheet.append(["CATEGORIA", "PRODUCTOS", "MARCAS", "PRECIO VTA SUGERIDO"])
    sheet.append(["Jugos", "Jugo A", "De La Buena", "=(100*1.10)+5"])
    workbook.save(path)
    result = import_products(path)
    assert result.can_generate
    assert result.products[0].sale_price == Decimal("115.00")


def test_csv_keeps_quoted_multiline_descriptions_and_skips_blank_rows(tmp_path: Path):
    path = tmp_path / "multiline.csv"
    path.write_text(
        'CATEGORIA;PRODUCTOS;MARCAS;PRECIO VTA SUGERIDO;DESCRIPCION\n'
        'Jugos;Jugo A;De La Buena;1000;"Primera línea\nSegunda línea"\n'
        ';;;;\n',
        encoding="utf-8",
    )
    result = import_products(path)
    assert result.can_generate
    assert len(result.products) == 1
    assert result.products[0].description == "Primera línea\nSegunda línea"


def test_duplicate_normalized_headers_are_rejected(tmp_path: Path):
    path = tmp_path / "duplicate_headers.csv"
    path.write_text(
        "CATEGORIA;PRODUCTOS;PRODUCTO;PRECIO VTA SUGERIDO\n"
        "Jugos;Jugo A;Jugo alternativo;1000\n",
        encoding="utf-8",
    )
    result = import_products(path)
    assert result.errors
    assert any("más de una columna" in issue.message for issue in result.errors)


def test_parse_native_boolean_and_numeric_values():
    assert parse_bool(True) is True
    assert parse_bool(False) is False
    assert parse_bool(1) is True
    assert parse_bool(0) is False
    assert parse_bool(0.0) is False
    assert parse_bool(2) is None


def test_xlsx_native_boolean_attributes_are_not_reported_as_unknown(tmp_path: Path):
    from openpyxl import Workbook

    path = tmp_path / "native_boolean.xlsx"
    workbook = Workbook()
    sheet = workbook.active
    sheet.append(["CATEGORIA", "PRODUCTOS", "PRECIO VTA SUGERIDO", "ORGANICO", "VEGANO"])
    sheet.append(["Jugos", "Jugo A", 1000, False, True])
    workbook.save(path)

    result = import_products(path)
    assert result.can_generate
    assert result.products[0].organic is False
    assert result.products[0].vegan is True
    assert not any("Valor 'False' no reconocido" in issue.message for issue in result.warnings)


def test_csv_normalizes_embedded_crlf_to_lf_on_all_platforms(tmp_path: Path):
    path = tmp_path / "crlf_multiline.csv"
    # Escribimos bytes explícitamente para reproducir exactamente lo que Windows
    # produce al guardar un CSV entrecomillado con saltos de línea CRLF.
    path.write_bytes(
        b"CATEGORIA;PRODUCTOS;PRECIO VTA SUGERIDO;DESCRIPCION\r\n"
        b'Jugos;Jugo A;1000;"Primera l\xc3\xadnea\r\nSegunda l\xc3\xadnea"\r\n'
    )
    result = import_products(path)
    assert result.can_generate
    assert result.products[0].description == "Primera línea\nSegunda línea"

def test_empty_category_uses_original_fallback(tmp_path: Path):
    path = tmp_path / "empty_category.csv"
    path.write_text(
        "CATEGORIA;PRODUCTOS;MARCAS;PRECIO VTA SUGERIDO\n"
        ";Jugo A;De La Buena;1500\n",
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
        "CATEGORIA;PRODUCTOS;MARCAS;PRECIO VTA SUGERIDO\n"
        "Jugos;Jugo válido;De La Buena;1500\n"
        "Jugos;;De La Buena;1700\n"
        "Jugos;Jugo sin precio;De La Buena;\n",
        encoding="utf-8",
    )
    result = import_products(path)
    assert result.can_generate
    assert [product.name for product in result.products] == ["Jugo válido"]
    assert len(result.excluded) == 2
    assert not result.errors
