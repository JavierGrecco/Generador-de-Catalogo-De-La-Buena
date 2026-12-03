from pathlib import Path

from catalogos_app.config import DEFAULT_SETTINGS
from catalogos_app.importer import import_products
from catalogos_app.pdf_generator import generate_pdf, write_public_csv
from catalogos_app.service import validate_profile


def test_generate_both_pdf_orientations_and_safe_csv(tmp_path: Path):
    source = tmp_path / "products.csv"
    source.write_text(
        "SKU;CATEGORIA;PRODUCTOS;MARCAS;PRECIO VTA SUGERIDO;PRECIO NEGOCIO;DESCRIPCION;ORGANICO\n"
        "A1;Jugos;Jugo & manzana;De La Buena;2500;1000;Natural & rico;Sí\n",
        encoding="utf-8",
    )
    result = import_products(source)
    assert result.can_generate
    assert validate_profile(result, "comercios")
    vertical = generate_pdf(result, DEFAULT_SETTINGS, tmp_path / "v.pdf", orientation="vertical")
    horizontal = generate_pdf(result, DEFAULT_SETTINGS, tmp_path / "h.pdf", orientation="horizontal")
    csv_path = write_public_csv(result, tmp_path / "public.csv")
    assert vertical.exists() and vertical.stat().st_size > 1000
    assert horizontal.exists() and horizontal.stat().st_size > 1000

    # El rótulo debe quedar separado visualmente del bloque de texto.
    from pypdf import PdfReader

    def record_description_positions(positions):
        def visitor(text, canvas_matrix, text_matrix, _font_dict, _font_size):
            # Suma las transformaciones local y de lienzo para medir coordenadas de página.
            page_y = canvas_matrix[5] + text_matrix[5]
            if "Descripción:" in text:
                positions["heading"] = page_y
            if "Natural & rico" in text:
                positions["body"] = page_y
        return visitor

    # La separación del rótulo debe mantenerse en las dos composiciones.
    for orientation, pdf_path in (("vertical", vertical), ("horizontal", horizontal)):
        positions: dict[str, float] = {}
        for page in PdfReader(pdf_path).pages:
            page.extract_text(visitor_text=record_description_positions(positions))
        assert "heading" in positions and "body" in positions, orientation
        assert positions["heading"] - positions["body"] >= 20, orientation

    csv_text = csv_path.read_text(encoding="utf-8-sig")
    assert "Jugo & manzana" in csv_text
    assert "PRECIO NEGOCIO" not in csv_text
    assert "1000" not in csv_text
    assert "PRECIO PUBLICO" in csv_text
    assert "Pendiente" in csv_text

def test_public_and_commerce_pdfs_never_expose_internal_prices(tmp_path: Path):
    from pypdf import PdfReader

    source = tmp_path / "separation.csv"
    source.write_text(
        "CATEGORIA;PRODUCTOS;PRECIO VTA SUGERIDO;PRECIO NEGOCIO;PRECIO COMERCIO\n"
        "Jugos;Jugo de manzana;9876;1234;5555\n",
        encoding="utf-8",
    )
    result = import_products(source)
    assert result.can_generate

    public_pdf = generate_pdf(
        result, DEFAULT_SETTINGS, tmp_path / "public.pdf",
        orientation="vertical", profile="publico",
    )
    commerce_pdf = generate_pdf(
        result, DEFAULT_SETTINGS, tmp_path / "commerce.pdf",
        orientation="vertical", profile="comercios",
    )
    public_text = "\n".join(page.extract_text() or "" for page in PdfReader(public_pdf).pages)
    commerce_text = "\n".join(page.extract_text() or "" for page in PdfReader(commerce_pdf).pages)

    assert "9.876" in public_text
    assert "1.234" not in public_text
    assert "5.555" not in public_text
    assert "Compra" not in public_text
    assert "5.555" in commerce_text
    assert "1.234" not in commerce_text
    assert "9.876" not in commerce_text
    assert "Venta sugerida" not in commerce_text


def test_product_photos_are_resampled_to_print_resolution_without_upscaling(tmp_path: Path):
    import io

    from PIL import Image as PILImage
    from reportlab.lib.units import cm

    from catalogos_app.pdf_generator import IMAGE_RENDER_DPI, _resize_image

    large = tmp_path / "large.png"
    PILImage.new("RGB", (4000, 3000), "green").save(large)
    flowable = _resize_image(large, 3.5 * cm, 3.5 * cm)

    image_buffer = flowable._catalog_image_buffer
    image_buffer.seek(0)
    with PILImage.open(io.BytesIO(image_buffer.getvalue())) as embedded:
        max_width = round(3.5 * cm / 72 * IMAGE_RENDER_DPI)
        max_height = round(3.5 * cm / 72 * IMAGE_RENDER_DPI)
        assert embedded.format == "JPEG"
        assert embedded.width <= max_width
        assert embedded.height <= max_height
        assert embedded.width > 100
        assert embedded.height > 100

    small = tmp_path / "small.png"
    PILImage.new("RGB", (80, 40), "blue").save(small)
    small_flowable = _resize_image(small, 3.5 * cm, 3.5 * cm)
    small_buffer = small_flowable._catalog_image_buffer
    small_buffer.seek(0)
    with PILImage.open(io.BytesIO(small_buffer.getvalue())) as embedded:
        assert embedded.format == "JPEG"
        assert embedded.size == (80, 40)

    transparent = tmp_path / "transparent.png"
    PILImage.new("RGBA", (80, 40), (0, 80, 20, 0)).save(transparent)
    transparent_flowable = _resize_image(transparent, 3.5 * cm, 3.5 * cm)
    transparent_buffer = transparent_flowable._catalog_image_buffer
    transparent_buffer.seek(0)
    with PILImage.open(io.BytesIO(transparent_buffer.getvalue())) as embedded:
        assert embedded.format == "PNG"
        assert embedded.getchannel("A").getextrema() == (0, 0)



def test_commerce_price_is_optional_until_profile_is_selected(tmp_path: Path):
    source = tmp_path / "products_b2b.csv"
    source.write_text(
        "SKU;CATEGORIA;PRODUCTOS;MARCAS;PRECIO VTA SUGERIDO;PRECIO COMERCIO\n"
        "A1;Jugos;Jugo A;De La Buena;2500;1800\n",
        encoding="utf-8",
    )
    result = import_products(source)
    assert result.can_generate
    assert validate_profile(result, "comercios") == []
    from catalogos_app.pdf_generator import write_public_csv
    output = write_public_csv(result, tmp_path / "commerce.csv", profile="comercios")
    text = output.read_text(encoding="utf-8-sig")
    assert "PRECIO COMERCIO" in text
    assert "1800.00" in text
    assert "2500.00" not in text


def test_image_lookup_uses_exact_reference_and_extension(tmp_path: Path):
    from PIL import Image

    from catalogos_app.images import attach_images
    source = tmp_path / "with_image.csv"
    source.write_text(
        "SKU;CATEGORIA;PRODUCTOS;MARCAS;PRECIO VTA SUGERIDO;Imagen\n"
        "DB01;Jugos;Jugo A;De La Buena;1000;DB01.png\n",
        encoding="utf-8",
    )
    image_dir = tmp_path / "Fotos"
    image_dir.mkdir()
    image_path = image_dir / "DB01.png"
    Image.new("RGB", (20, 20), "white").save(image_path)
    result = import_products(source)
    attach_images(result, image_dir)
    assert result.products[0].image_path == image_path


def test_explicit_false_and_unknown_attributes_export_differently(tmp_path: Path):
    source = tmp_path / "attributes.csv"
    source.write_text(
        "CATEGORIA;PRODUCTOS;PRECIO VTA SUGERIDO;ORGANICO;VEGANO\n"
        "Jugos;Jugo A;1000;No;Sí\n"
        "Jugos;Jugo B;1200;;\n",
        encoding="utf-8",
    )
    result = import_products(source)
    output = write_public_csv(result, tmp_path / "attributes_out.csv")
    lines = output.read_text(encoding="utf-8-sig").splitlines()
    assert ",No,Sí,Pendiente," in lines[1]
    assert ",Pendiente,Pendiente,Pendiente," in lines[2]


def test_cover_background_is_optional_and_orientation_safe(tmp_path: Path):
    from PIL import Image

    source = tmp_path / "products.csv"
    source.write_text(
        "CATEGORIA;PRODUCTOS;PRECIO VTA SUGERIDO\n"
        "Jugos;Jugo A;1000\n",
        encoding="utf-8",
    )
    result = import_products(source)
    assets = tmp_path / "Fotos"
    assets.mkdir()
    Image.new("RGB", (320, 120), "white").save(assets / "portada.webp")
    for orientation in ("vertical", "horizontal"):
        output = generate_pdf(result, DEFAULT_SETTINGS, tmp_path / f"{orientation}.pdf",
                              orientation=orientation, image_dir=assets)
        assert output.exists() and output.stat().st_size > 1000


def test_pdf_rejects_invalid_commerce_profile_price(tmp_path: Path):
    source = tmp_path / "products.csv"
    source.write_text(
        "CATEGORIA;PRODUCTOS;PRECIO VTA SUGERIDO\n"
        "Jugos;Jugo A;1000\n",
        encoding="utf-8",
    )
    result = import_products(source)
    import pytest
    with pytest.raises(ValueError, match="PRECIO COMERCIO"):
        generate_pdf(result, DEFAULT_SETTINGS, tmp_path / "invalid.pdf", orientation="vertical", profile="comercios")


def test_currency_rounding_uses_commercial_half_up_rule():
    from decimal import Decimal

    from catalogos_app.pdf_generator import _money

    assert _money(Decimal("1.005"), "$ ") == "$ 1,01"


def test_long_product_description_flows_across_multiple_pages(tmp_path: Path):
    source = tmp_path / "long_description.csv"
    description = "Descripción comercial extensa. " * 1800
    source.write_text(
        "CATEGORIA;PRODUCTOS;PRECIO VTA SUGERIDO;DESCRIPCION\n"
        f'Jugos;Jugo A;1000;"{description}"\n',
        encoding="utf-8",
    )
    result = import_products(source)
    output = generate_pdf(result, DEFAULT_SETTINGS, tmp_path / "long.pdf", orientation="vertical")
    assert output.exists() and output.stat().st_size > 2000
    from pypdf import PdfReader
    assert len(PdfReader(output).pages) > 3


def test_internal_profile_restores_purchase_sale_and_declared_margin(tmp_path: Path):
    from pypdf import PdfReader

    from catalogos_app.config import DEFAULT_SETTINGS

    source = tmp_path / "lista_comercios.csv"
    source.write_text(
        "CATEGORIA;PRODUCTOS;MARCAS;PRECIO NEGOCIO;PRECIO VTA SUGERIDO;GANANCIA\n"
        "JUGOS CLASICOS;Jugo de manzana;De La Buena;1000;2500;0.20\n",
        encoding="utf-8",
    )
    result = import_products(source)
    output = generate_pdf(result, DEFAULT_SETTINGS, tmp_path / "interno.pdf",
                          orientation="vertical", profile="interno")
    text = "\n".join(page.extract_text() or "" for page in PdfReader(output).pages)
    assert "Compra" in text
    assert "1.000" in text
    assert "Venta sugerida" in text
    assert "2.500" in text
    assert "Margen declarado" in text
    assert "20.0%" in text
    assert "USO INTERNO" not in text.upper()
    assert "INFORMACIÓN COMERCIAL" not in text.upper()


def test_internal_profile_does_not_fail_when_optional_margin_is_missing(tmp_path: Path):
    from pypdf import PdfReader

    from catalogos_app.config import DEFAULT_SETTINGS

    source = tmp_path / "sin_margen.csv"
    source.write_text(
        "CATEGORIA;PRODUCTOS;PRECIO NEGOCIO;PRECIO VTA SUGERIDO;GANANCIA\n"
        "Jugos;Jugo A;1000;2500;\n",
        encoding="utf-8",
    )
    result = import_products(source)
    output = generate_pdf(result, DEFAULT_SETTINGS, tmp_path / "sin_margen.pdf",
                          orientation="vertical", profile="interno")
    text = "\n".join(page.extract_text() or "" for page in PdfReader(output).pages)
    assert "Compra" in text and "Venta sugerida" in text
    assert "Margen declarado" not in text


def test_category_cover_assets_and_category_sections_are_preserved(tmp_path: Path):
    from PIL import Image
    from pypdf import PdfReader

    from catalogos_app.config import DEFAULT_SETTINGS

    source = tmp_path / "products.csv"
    source.write_text(
        "CATEGORIA;PRODUCTOS;MARCAS;PRECIO VTA SUGERIDO\n"
        "JUGOS CLASICOS;Jugo A;Marca A;1000\n"
        "YERBA MATE;Yerba B;Marca B;2000\n",
        encoding="utf-8",
    )
    result = import_products(source)
    images = tmp_path / "Fotos"
    images.mkdir()
    Image.new("RGB", (500, 250), "white").save(images / "JUGOS_CLASICOS.png")
    Image.new("RGB", (300, 600), "white").save(images / "portada.png")
    Image.new("RGB", (64, 64), "white").save(images / "sello_organico.png")
    result.products[0].organic = True
    output = generate_pdf(result, DEFAULT_SETTINGS, tmp_path / "categories.pdf",
                          orientation="vertical", profile="interno", image_dir=images)
    reader = PdfReader(output)
    assert len(reader.pages) >= 4  # portada, índice y una página de inicio para cada categoría
    text = "\n".join(page.extract_text() or "" for page in reader.pages)
    assert "Jugos Clasicos" in text
    assert "Yerba Mate" in text
    # El título aparece una vez en el índice y una vez en la portada de categoría.
    # Una segunda portada duplicada (regresión detectada al revisar el flujo)
    # haría que apareciera una tercera vez.
    assert text.count("Jugos Clasicos") == 2
    assert len(reader.outline) == 2
    # Las imágenes de portada deben quedar embebidas, no caer silenciosamente
    # al color de respaldo por una incompatibilidad entre Pillow y ReportLab.
    assert len(reader.pages[0].images) >= 1  # portada general
    assert len(reader.pages[2].images) >= 1  # portada de categoría


def test_category_descriptions_are_found_next_to_the_source_file(tmp_path: Path):
    from catalogos_app.config import DEFAULT_SETTINGS
    from catalogos_app.pdf_generator import _category_intro_map

    source = tmp_path / "lista.csv"
    source.write_text(
        "CATEGORIA;PRODUCTOS;PRECIO VTA SUGERIDO\n"
        "JUGOS CLASICOS;Jugo A;1000\n", encoding="utf-8"
    )
    (tmp_path / "descripciones_categorias.txt").write_text(
        "JUGOS CLASICOS: Jugos 100% exprimidos.\n", encoding="utf-8"
    )
    result = import_products(source)
    descriptions = _category_intro_map(DEFAULT_SETTINGS, result)
    assert descriptions["jugos clasicos"] == "Jugos 100% exprimidos."


def test_title_case_and_category_asset_filename_match_original_convention():
    from catalogos_app.pdf_generator import _category_file_stem, _title_case

    assert _title_case("JUGO CLASICOS") == "Jugo Clasicos"
    assert _title_case("JUGO KID") == "Jugo Kid"
    assert _category_file_stem("Jugo Clásicos") == "JUGO_CLASICOS"


def test_default_seal_detection_matches_original_heuristics(tmp_path: Path):
    from pypdf import PdfReader

    from catalogos_app.config import DEFAULT_SETTINGS

    source = tmp_path / "legacy_badges.csv"
    source.write_text(
        "CATEGORIA;PRODUCTOS;PRECIO VTA SUGERIDO;DESCRIPCION\n"
        "JUGOS CLASICOS;Jugo de manzana;1000;Orgánico y sin TACC\n"
        "YERBA MATE;Yerba tradicional;2000;Producto clásico\n",
        encoding="utf-8",
    )
    result = import_products(source)
    # Las columnas explícitas de atributos están ausentes; el original infería
    # Orgánico/Sin TACC por texto y Vegano para estas categorías.
    output = generate_pdf(result, DEFAULT_SETTINGS, tmp_path / "legacy_badges.pdf",
                          orientation="vertical", profile="interno")
    text = " ".join(" ".join((page.extract_text() or "").split()) for page in PdfReader(output).pages)
    normalized_text = "".join(text.split())
    assert "Orgánico" in text
    assert "SinTACC" in normalized_text
    assert "Vegano" in normalized_text


def test_explicit_seal_mode_does_not_infer_from_legacy_text_or_category(tmp_path: Path):
    from catalogos_app.models import Product
    from catalogos_app.pdf_generator import _seal_flags

    product = Product(
        row_number=2,
        name="Jugo orgánico",
        category="JUGOS CLASICOS",
        description="Sin TACC y vegano",
    )
    assert _seal_flags(product, "legacy") == {
        "organic": True, "vegan": True, "gluten_free": True,
    }
    assert _seal_flags(product, "explicit") == {
        "organic": False, "vegan": False, "gluten_free": False,
    }


def test_internal_pages_keep_clean_masthead_and_original_footer(tmp_path: Path):
    from PIL import Image
    from pypdf import PdfReader

    from catalogos_app.config import DEFAULT_SETTINGS

    source = tmp_path / "products.csv"
    source.write_text(
        "CATEGORIA;PRODUCTOS;MARCAS;PRECIO VTA SUGERIDO\n"
        "Jugos;Jugo A;Marca A;1000\n"
        "Yerba;Yerba B;Marca B;2000\n",
        encoding="utf-8",
    )
    result = import_products(source)
    images = tmp_path / "Fotos"
    images.mkdir()
    Image.new("RGBA", (120, 120), (30, 74, 46, 255)).save(images / "logo.png")

    output = generate_pdf(
        result, DEFAULT_SETTINGS, tmp_path / "membrete.pdf",
        orientation="vertical", profile="interno", image_dir=images,
    )
    reader = PdfReader(output)
    assert len(reader.pages) >= 3
    # Portada, índice y páginas de categoría deben conservar el logo donde corresponde.
    assert len(reader.pages[0].images) >= 1
    assert len(reader.pages[1].images) >= 1
    second_page_text = reader.pages[1].extract_text() or ""
    assert "DE LA BUENA" in second_page_text
    assert "USO INTERNO" not in second_page_text
    assert "INFORMACIÓN COMERCIAL" not in second_page_text
    assert "Catálogo de productos" in second_page_text


def test_missing_brand_uses_original_fallback_label(tmp_path: Path):
    source = tmp_path / "missing_brand.csv"
    source.write_text(
        "CATEGORIA;PRODUCTOS;MARCAS;PRECIO VTA SUGERIDO\n"
        "Jugos;Jugo A;;1000\n",
        encoding="utf-8",
    )
    result = import_products(source)
    assert result.products[0].brand == "Marca desconocida"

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



def test_category_index_matches_real_start_pages_and_no_empty_category_pages(tmp_path: Path):
    import re

    from pypdf import PdfReader

    from catalogos_app.config import DEFAULT_SETTINGS

    source = tmp_path / "catalog_with_multiple_categories.csv"
    long_description = "Descripción comercial extensa para comprobar la continuidad de la paginación. " * 300
    source.write_text(
        "CATEGORIA;PRODUCTOS;MARCAS;PRECIO VTA SUGERIDO;DESCRIPCION\n"
        f'JUGO BLEND;Blend especial;Pura Frutta;2500;"{long_description}"\n'
        "YERBA MATE;Yerba tradicional;De La Buena;3000;Producto natural de calidad.\n",
        encoding="utf-8",
    )
    result = import_products(source)
    assert result.can_generate

    for orientation in ("vertical", "horizontal"):
        output = generate_pdf(
            result, DEFAULT_SETTINGS, tmp_path / f"toc_{orientation}.pdf",
            orientation=orientation, profile="interno",
        )
        reader = PdfReader(output)
        assert len(reader.pages) > 4

        # Ninguna página de contenido debe quedar reducida al membrete y al pie.
        for page_number, page in enumerate(reader.pages[2:], start=3):
            page_text = page.extract_text() or ""
            body = page_text.replace("DE LA BUENA", "")
            body = body.replace("De La Buena — Catálogo de productos", "")
            body = re.sub(r"[0-9\s]+", "", body)
            assert body, f"Página vacía inesperada: {orientation}, página {page_number}"

        index_page = reader.pages[1]
        index_text = index_page.extract_text() or ""
        assert "Índice de categorías" in index_text

        # pypdf puede devolver los números antes o después del texto en el orden
        # de extracción. La comparación visual correcta usa la coordenada Y.
        index_runs: list[tuple[str, float]] = []

        def collect_index_runs(
            text, canvas_matrix, text_matrix, _font_dict, _font_size, runs=index_runs
        ):
            if text.strip():
                page_y = canvas_matrix[5] + text_matrix[5]
                runs.append((text, page_y))

        index_page.extract_text(visitor_text=collect_index_runs)

        # Los marcadores guardan los títulos que ve el lector y apuntan al inicio
        # real de cada categoría, no a una página anterior o a una hoja vacía.
        destinations = reader.outline
        assert [item.title for item in destinations] == ["Jugo Blend", "Yerba Mate"]
        for destination in destinations:
            title = destination.title
            actual_page = reader.get_destination_page_number(destination) + 1
            title_runs = [(text, y) for text, y in index_runs if title in text]
            assert title_runs, f"No aparece el título {title!r} en el índice"
            title_y = title_runs[0][1]

            page_numbers_on_same_line = []
            for text, y in index_runs:
                if abs(y - title_y) <= 1:
                    match = re.search(r"(\d+)\s*$", text.strip())
                    if match:
                        page_numbers_on_same_line.append(int(match.group(1)))
            assert actual_page in page_numbers_on_same_line, (
                f"Índice desactualizado para {title}: números de su renglón "
                f"{page_numbers_on_same_line}; página real {actual_page}"
            )
            target_text = reader.pages[actual_page - 1].extract_text() or ""
            assert title in target_text, f"El marcador de {title} no apunta a su título"

def test_short_categories_share_available_page_in_both_orientations(tmp_path: Path):
    from pypdf import PdfReader

    from catalogos_app.config import DEFAULT_SETTINGS

    source = tmp_path / "short_categories.csv"
    source.write_text(
        "CATEGORIA;PRODUCTOS;MARCAS;PRECIO VTA SUGERIDO;DESCRIPCION\n"
        "BEBIDAS;Jugo de manzana;De La Buena;2500;Jugo natural.\n"
        "INFUSIONES;Yerba mate;De La Buena;3200;Yerba seleccionada.\n",
        encoding="utf-8",
    )
    result = import_products(source)
    assert result.can_generate

    for orientation in ("vertical", "horizontal"):
        output = generate_pdf(
            result, DEFAULT_SETTINGS, tmp_path / f"compact_{orientation}.pdf",
            orientation=orientation, profile="interno",
        )
        reader = PdfReader(output)
        assert [item.title for item in reader.outline] == ["Bebidas", "Infusiones"]
        category_pages = [
            reader.get_destination_page_number(item) + 1 for item in reader.outline
        ]
        assert category_pages == [3, 3], (
            f"Las categorías breves deberían compartir la página disponible "
            f"en orientación {orientation}; páginas obtenidas: {category_pages}"
        )
        page_text = reader.pages[2].extract_text() or ""
        assert "Bebidas" in page_text and "Infusiones" in page_text

def test_product_options_have_balanced_spacing_after_description(tmp_path: Path):
    from pypdf import PdfReader

    source = tmp_path / "same_category_options.csv"
    source.write_text(
        "CATEGORIA;PRODUCTOS;MARCAS;PRECIO VTA SUGERIDO;DESCRIPCION\n"
        "JUGOS;A Manzana Frutal;Pura Frutta;2500;"
        "Primera descripción de referencia para medir el espacio.\n"
        "JUGOS;Z Blend Verde;Pura Frutta;2700;"
        "Segunda descripción de referencia para medir el espacio.\n",
        encoding="utf-8",
    )
    result = import_products(source)
    assert result.can_generate

    def collect_positions(
        positions: dict[str, tuple[int, float]], page_number: int
    ):
        def visitor(text, canvas_matrix, text_matrix, _font_dict, _font_size):
            if not text.strip():
                return
            page_y = canvas_matrix[5] + text_matrix[5]
            if "Primera descripción de referencia" in text:
                positions["description"] = (page_number, page_y)
            if "Z Blend Verde" in text:
                positions["next_product"] = (page_number, page_y)
        return visitor

    for orientation in ("vertical", "horizontal"):
        output = generate_pdf(
            result, DEFAULT_SETTINGS, tmp_path / f"spacing_{orientation}.pdf",
            orientation=orientation, profile="interno",
        )
        reader = PdfReader(output)
        positions: dict[str, tuple[int, float]] = {}

        for page_number, page in enumerate(reader.pages):
            page.extract_text(visitor_text=collect_positions(positions, page_number))

        assert "description" in positions and "next_product" in positions, orientation
        description_page, description_y = positions["description"]
        product_page, product_y = positions["next_product"]
        assert description_page == product_page, (
            f"El caso compacto debería entrar en una sola página de contenido ({orientation})."
        )
        gap = description_y - product_y
        assert gap >= 26, (
            f"Separación insuficiente entre descripción y siguiente opción: "
            f"{gap:.1f} pt en orientación {orientation}; se esperaban al menos 26 pt."
        )

def test_long_category_title_wraps_without_clipping_in_both_orientations(tmp_path: Path):
    from pypdf import PdfReader
    from reportlab.lib.units import cm
    from reportlab.pdfbase import pdfmetrics

    from catalogos_app.pdf_generator import _FONT_BOLD, _fit_category_title

    title = "Mermeladas Naturales Orgánicos Sin Gluten"
    cover_width = 526.0
    cover_height = 3.5 * cm
    lines, font_size, text_height = _fit_category_title(
        title, cover_width, cover_height, 28, _FONT_BOLD
    )
    usable_width = cover_width - 1.6 * cm
    assert len(lines) == 2
    assert " ".join(lines) == title
    assert all(
        pdfmetrics.stringWidth(line, _FONT_BOLD, font_size) <= usable_width
        for line in lines
    )
    assert text_height <= cover_height - 0.9 * cm

    short_lines, short_size, _ = _fit_category_title(
        "Jugos", cover_width, cover_height, 28, _FONT_BOLD
    )
    assert short_lines == ["Jugos"]
    assert short_size == 28

    source = tmp_path / "long_category_title.csv"
    source.write_text(
        "CATEGORIA;PRODUCTOS;MARCAS;PRECIO VTA SUGERIDO\n"
        f"{title};Mermelada de frutos rojos;De La Buena;3500\n",
        encoding="utf-8",
    )
    result = import_products(source)
    assert result.can_generate

    for orientation in ("vertical", "horizontal"):
        output = generate_pdf(
            result, DEFAULT_SETTINGS, tmp_path / f"long_title_{orientation}.pdf",
            orientation=orientation, profile="interno",
        )
        reader = PdfReader(output)
        destination = reader.outline[0]
        page_number = reader.get_destination_page_number(destination)
        rendered_text = " ".join(
            (reader.pages[page_number].extract_text() or "").split()
        )
        assert title in rendered_text, (
            f"El título largo debe conservar todas sus palabras en {orientation}."
        )

