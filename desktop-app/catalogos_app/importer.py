from __future__ import annotations

import ast
import csv
import io
import re
import unicodedata
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Any

from openpyxl import load_workbook

from .models import ImportResult, Issue, Product

ALIASES: dict[str, tuple[str, ...]] = {
    "sku": ("SKU", "CODIGO", "CODIGO PRODUCTO", "ID PRODUCTO", "ID"),
    "name": ("PRODUCTOS", "PRODUCTO", "NOMBRE", "NOMBRE PRODUCTO"),
    "category": ("CATEGORIA", "RUBRO", "FAMILIA", "CATEGORIA PRODUCTO"),
    "brand": ("MARCAS", "MARCA"),
    "sale_price": ("PRECIO VTA SUGERIDO", "PRECIO VENTA", "PRECIO DE VENTA", "PRECIO PUBLICO", "PRECIO"),
    "wholesale_price": ("PRECIO COMERCIO", "PRECIO MAYORISTA", "PRECIO DISTRIBUIDOR", "PRECIO REVENDEDOR"),
    "cost_price": ("PRECIO NEGOCIO", "PRECIO COSTO", "COSTO", "COSTO UNITARIO"),
    "margin": ("GANANCIA", "MARGEN", "MARGEN PORCENTUAL"),
    "size": ("TAMANO", "TAMAÑO", "MEDIDA", "CONTENIDO NETO"),
    "presentation": ("PRESENTACION", "PRESENTACIÓN", "PACK", "UNIDADES POR CAJA"),
    "description": ("DESCRIPCION", "DESCRIPCIÓN", "DETALLE"),
    "image_ref": ("IMAGEN", "FOTO", "ARCHIVO IMAGEN"),
    "organic": ("ORGANICO", "ORGÁNICO", "ECOLOGICO", "ECOLÓGICO"),
    "vegan": ("VEGANO", "VEGANA", "APTO VEGANO"),
    "gluten_free": ("SIN TACC", "SIN_TACC", "SIN GLUTEN", "APTO CELIACOS", "APTO CELÍACOS"),
}

REQUIRED = ("name", "category", "sale_price")
TRUE_VALUES = {"SI", "SÍ", "TRUE", "VERDADERO", "1", "X", "APTO", "YES"}
FALSE_VALUES = {"NO", "FALSE", "FALSO", "0", "NO APTO"}


def normalize_header(value: Any) -> str:
    if value is None:
        return ""
    text = unicodedata.normalize("NFKD", str(value))
    text = "".join(ch for ch in text if not unicodedata.combining(ch))
    text = re.sub(r"[^A-Z0-9]+", " ", text.upper()).strip()
    return text


def parse_bool(value: Any) -> bool | None:
    """Interpreta atributos explícitos; None significa sin dato/verificación."""
    if value is None:
        return None
    if isinstance(value, bool):
        return value
    if isinstance(value, (int, float, Decimal)):
        numeric = Decimal(str(value))
        if numeric == 1:
            return True
        if numeric == 0:
            return False
        return None
    text = normalize_header(value)
    if text in TRUE_VALUES:
        return True
    if text in FALSE_VALUES:
        return False
    # Los atributos no se deducen a partir de descripciones o nombres.
    return None


def parse_decimal(value: Any, *, allow_expression: bool = True) -> Decimal | None:
    if value is None or isinstance(value, str) and not value.strip():
        return None
    if isinstance(value, bool):
        return None
    if isinstance(value, (int, float, Decimal)):
        try:
            result = Decimal(str(value))
            return result if result.is_finite() else None
        except InvalidOperation:
            return None
    text = str(value).strip().replace("$", "").replace("ARS", "").replace(" ", "")
    if text.startswith("="):
        if not allow_expression:
            return None
        return _safe_arithmetic(text[1:])
    # Convención argentina: 1.234,56 -> 1234.56; 1234,56 -> 1234.56.
    # Si hay ambos separadores, el último se interpreta como decimal.
    if "," in text and "." in text:
        if text.rfind(",") > text.rfind("."):
            text = text.replace(".", "").replace(",", ".")
        else:
            text = text.replace(",", "")
    elif "," in text:
        text = text.replace(".", "").replace(",", ".")
    elif text.count(".") > 1:
        chunks = text.split(".")
        text = "".join(chunks[:-1]) + "." + chunks[-1]
    elif "." in text:
        # En la configuración regional argentina, un único punto seguido de
        # tres dígitos suele ser separador de miles (p. ej. 12.500).
        head, tail = text.split(".", 1)
        if len(tail) == 3 and head.lstrip("+-").isdigit() and len(head.lstrip("+-")) <= 3:
            text = head + tail
    try:
        result = Decimal(text)
        return result if result.is_finite() else None
    except InvalidOperation:
        if allow_expression:
            return _safe_arithmetic(text)
        return None


def _safe_arithmetic(expression: str) -> Decimal | None:
    """Evalúa solo operaciones aritméticas constantes; nunca ejecuta eval()."""
    try:
        expression = expression.replace(",", ".")
        node = ast.parse(expression.strip(), mode="eval").body
        value = _eval_node(node)
        return value if value.is_finite() else None
    except (SyntaxError, ValueError, ArithmeticError, InvalidOperation):
        return None


def _eval_node(node: ast.AST) -> Decimal:
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return Decimal(str(node.value))
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.UAdd, ast.USub)):
        val = _eval_node(node.operand)
        return val if isinstance(node.op, ast.UAdd) else -val
    if isinstance(node, ast.BinOp) and isinstance(node.op, (ast.Add, ast.Sub, ast.Mult, ast.Div, ast.Pow, ast.Mod)):
        left, right = _eval_node(node.left), _eval_node(node.right)
        if isinstance(node.op, ast.Add):
            return left + right
        if isinstance(node.op, ast.Sub):
            return left - right
        if isinstance(node.op, ast.Mult):
            return left * right
        if isinstance(node.op, ast.Div):
            return left / right
        if isinstance(node.op, ast.Pow):
            if abs(right) > 8 or right != right.to_integral_value():
                raise ValueError("Exponente fuera de rango o no entero")
            return left ** int(right)
        if isinstance(node.op, ast.Mod):
            return left % right
    raise ValueError("Expresión no permitida")


def _read_rows(path: Path) -> tuple[list[str], list[tuple[int, dict[str, Any]]]]:
    suffix = path.suffix.lower()
    if suffix == ".csv":
        raw = path.read_bytes()
        text = None
        for encoding in ("utf-8-sig", "cp1252", "latin-1"):
            try:
                text = raw.decode(encoding)
                break
            except UnicodeDecodeError:
                continue
        if text is None:
            raise ValueError("No se pudo reconocer la codificación del CSV.")
        sample = text[:4096]
        try:
            dialect = csv.Sniffer().sniff(sample, delimiters=";,\t")
        except csv.Error:
            dialect = csv.excel()
            dialect.delimiter = ";" if sample.count(";") > sample.count(",") else ","
        reader = csv.DictReader(io.StringIO(text, newline=""), dialect=dialect)
        headers = [str(h or "") for h in (reader.fieldnames or [])]
        rows: list[tuple[int, dict[str, Any]]] = []
        for index, row in enumerate(reader):
            # csv conserva CRLF dentro de campos entrecomillados cuando newline="".
            # Normalizamos a LF para que el mismo contenido sea idéntico en Windows,
            # macOS y Linux sin perder saltos de línea internos de las descripciones.
            normalized_row = {
                key: value.replace("\r\n", "\n").replace("\r", "\n")
                if isinstance(value, str) else value
                for key, value in row.items()
            }
            rows.append((index + 2, normalized_row))
        return headers, rows
    if suffix in {".xlsx", ".xlsm"}:
        workbook_values = load_workbook(path, data_only=True, read_only=True)
        workbook_formulas = load_workbook(path, data_only=False, read_only=True)
        sheet_values = workbook_values.active
        sheet_formulas = workbook_formulas[sheet_values.title]
        iterator_values = sheet_values.iter_rows(values_only=True)
        iterator_formulas = sheet_formulas.iter_rows()
        headers_row = next(iterator_values, None)
        next(iterator_formulas, None)
        headers = [str(value or "") for value in (headers_row or [])]
        rows: list[tuple[int, dict[str, Any]]] = []
        for row_number, (values, formulas) in enumerate(zip(iterator_values, iterator_formulas, strict=True), start=2):
            record: dict[str, Any] = {}
            for index, header in enumerate(headers):
                value = values[index] if index < len(values) else None
                formula_cell = formulas[index] if index < len(formulas) else None
                if value is None and formula_cell is not None and formula_cell.data_type == "f":
                    value = parse_decimal(formula_cell.value)
                record[header] = value
            rows.append((row_number, record))
        workbook_values.close()
        workbook_formulas.close()
        return headers, rows
    raise ValueError("Formato no soportado. Seleccioná un archivo .xlsx, .xlsm o .csv.")


def import_products(path: str | Path) -> ImportResult:
    source = Path(path).expanduser().resolve()
    result = ImportResult(source_path=source)
    if not source.exists() or not source.is_file():
        result.issues.append(Issue(0, "archivo", "El archivo seleccionado no existe."))
        return result
    try:
        headers, rows = _read_rows(source)
    except Exception as exc:
        result.issues.append(Issue(0, "archivo", f"No se pudo leer el archivo: {exc}"))
        return result

    result.source_headers = list(headers)
    normalized_headers = [normalize_header(header) for header in headers]
    duplicate_headers = sorted({name for name in normalized_headers if name and normalized_headers.count(name) > 1})
    if duplicate_headers:
        labels = ", ".join(duplicate_headers)
        result.issues.append(Issue(1, "encabezados", f"Hay columnas duplicadas o equivalentes después de normalizar: {labels}. Renombrá las columnas para que sean únicas."))
        return result
    header_lookup = {normalize_header(header): header for header in headers}
    mapping: dict[str, str | None] = {}
    for field, aliases in ALIASES.items():
        matches = [header_lookup[normalize_header(alias)] for alias in aliases if normalize_header(alias) in header_lookup]
        unique_matches = list(dict.fromkeys(matches))
        if len(unique_matches) > 1:
            labels = ", ".join(unique_matches)
            result.issues.append(Issue(1, "encabezados", f"Hay más de una columna para el mismo dato ({field}): {labels}. Dejá solo una."))
            continue
        mapping[field] = unique_matches[0] if unique_matches else None

    if result.errors:
        return result

    for field in REQUIRED:
        if not mapping[field]:
            label = {"name": "PRODUCTOS", "category": "CATEGORIA", "sale_price": "PRECIO VTA SUGERIDO"}[field]
            result.issues.append(Issue(1, label, f"Falta la columna obligatoria {label}."))
    if result.errors:
        return result

    for field_name, label in (("organic", "ORGANICO"), ("vegan", "VEGANO"), ("gluten_free", "SIN TACC")):
        if not mapping[field_name]:
            result.issues.append(Issue(1, label, f"No existe la columna {label}; el atributo quedará como pendiente para todos los productos.", "warning"))

    seen_skus: set[str] = set()
    for row_number, row in rows:
        if not any(value is not None and str(value).strip() for value in row.values()):
            continue
        normalized_row = {normalize_header(key): value for key, value in row.items()}
        values = {field: normalized_row.get(normalize_header(header)) if header else None for field, header in mapping.items()}
        name = str(values["name"] or "").strip()
        category = str(values["category"] or "").strip()
        sale_price = parse_decimal(values["sale_price"])
        row_should_be_excluded = False
        if not name:
            result.issues.append(Issue(
                row_number, "PRODUCTOS",
                "Fila excluida: el producto no tiene nombre.", "excluded",
            ))
            row_should_be_excluded = True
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
                "excluded",
            ))
            row_should_be_excluded = True
        if row_should_be_excluded:
            continue

        sku = str(values["sku"] or "").strip()
        if sku:
            sku_key = sku.casefold()
            if sku_key in seen_skus:
                result.issues.append(Issue(row_number, "SKU", f"SKU duplicado: {sku}. Se conserva la primera aparición.", "excluded"))
                continue
            seen_skus.add(sku_key)

        brand = str(values["brand"] or "").strip() or "Marca desconocida"
        wholesale_price = parse_decimal(values["wholesale_price"])
        cost_price = parse_decimal(values["cost_price"])
        margin = parse_decimal(values["margin"])
        if values["wholesale_price"] not in (None, "") and (wholesale_price is None or wholesale_price <= 0):
            result.issues.append(Issue(row_number, "PRECIO COMERCIO", "No se pudo interpretar el precio para comercios o no es mayor que cero; se omitirá.", "warning"))
            wholesale_price = None
        if cost_price is not None and cost_price < 0:
            result.issues.append(Issue(row_number, "PRECIO NEGOCIO", "El costo no puede ser negativo; se omitirá.", "warning"))
            cost_price = None
        if cost_price is not None and sale_price is not None and cost_price > sale_price:
            result.issues.append(Issue(row_number, "PRECIO NEGOCIO", "El costo supera el precio público; revisar la rentabilidad.", "warning"))
        if values["cost_price"] not in (None, "") and cost_price is None:
            result.issues.append(Issue(row_number, "PRECIO NEGOCIO", "No se pudo interpretar el costo; se omitirá.", "warning"))
        if not values["brand"]:
            result.issues.append(Issue(row_number, "MARCAS", "No se informó marca; se mostrará 'Marca desconocida'.", "warning"))
        if not sku:
            result.issues.append(Issue(row_number, "SKU", "No hay SKU. La asociación de imágenes será menos precisa.", "warning"))
        for field_name, label in (("organic", "ORGANICO"), ("vegan", "VEGANO"), ("gluten_free", "SIN TACC")):
            raw_value = values[field_name]
            if raw_value is not None and str(raw_value).strip() and normalize_header(raw_value) not in TRUE_VALUES | FALSE_VALUES:
                result.issues.append(Issue(row_number, label, f"Valor '{raw_value}' no reconocido; no se mostrará el sello.", "warning"))
        if values["margin"] not in (None, "") and margin is None:
            result.issues.append(Issue(row_number, "GANANCIA", "No se pudo interpretar el margen; se omitirá.", "warning"))

        result.products.append(Product(
            row_number=row_number,
            name=name,
            category=category,
            brand=brand,
            sku=sku,
            sale_price=sale_price,
            wholesale_price=wholesale_price,
            cost_price=cost_price,
            margin=margin,
            size=str(values["size"] or "").strip(),
            presentation=str(values["presentation"] or "").strip(),
            description=str(values["description"] or "").strip(),
            image_ref=str(values["image_ref"] or "").strip(),
            organic=parse_bool(values["organic"]),
            vegan=parse_bool(values["vegan"]),
            gluten_free=parse_bool(values["gluten_free"]),
            source_values=dict(row),
        ))
    if not result.products and not result.errors:
        result.issues.append(Issue(0, "productos", "No se encontraron productos válidos."))
    return result
