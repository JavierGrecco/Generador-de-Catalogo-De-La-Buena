import sqlite3
from pathlib import Path

import pytest

import catalogos_app.service as service
from catalogos_app.config import DEFAULT_SETTINGS
from catalogos_app.service import generate_catalogs, recent_generations


def test_generation_creates_versioned_outputs_and_history(tmp_path: Path, monkeypatch):
    monkeypatch.setattr(service, "user_data_dir", lambda: tmp_path / "config" / "DeLaBuenaCatalogos")
    source = tmp_path / "lista_productos.csv"
    source.write_text(
        "SKU;CATEGORIA;PRODUCTOS;MARCAS;PRECIO VTA SUGERIDO;PRECIO NEGOCIO\n"
        "A1;Jugos;Jugo A;De La Buena;2500;1000\n",
        encoding="utf-8",
    )
    output = generate_catalogs(source, None, tmp_path / "out", DEFAULT_SETTINGS, "publico")
    assert output.is_dir()
    assert (output / "catalogo_vertical.pdf").exists()
    assert (output / "catalogo_horizontal.pdf").exists()
    csv_text = (output / "catalogo_productos.csv").read_text(encoding="utf-8-sig")
    assert ",2500.00," in csv_text
    assert "1000" not in csv_text
    assert not list((tmp_path / "out").glob(".*.tmp"))
    db = tmp_path / "config" / "DeLaBuenaCatalogos" / "history.sqlite3"
    with sqlite3.connect(db) as connection:
        count = connection.execute("SELECT COUNT(*) FROM generations").fetchone()[0]
    assert count == 1
    assert len(recent_generations()) == 1


def test_commerce_profile_blocks_missing_wholesale_price(tmp_path: Path, monkeypatch):
    monkeypatch.setattr(service, "user_data_dir", lambda: tmp_path / "config" / "DeLaBuenaCatalogos")
    source = tmp_path / "lista_productos.csv"
    source.write_text(
        "CATEGORIA;PRODUCTOS;MARCAS;PRECIO VTA SUGERIDO\n"
        "Jugos;Jugo A;De La Buena;2500\n",
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="PRECIO COMERCIO"):
        generate_catalogs(source, None, tmp_path / "out", DEFAULT_SETTINGS, "comercios")
    assert not (tmp_path / "out").exists()


def test_generation_requires_at_least_one_pdf_format(tmp_path: Path):
    source = tmp_path / "lista.csv"
    source.write_text(
        "CATEGORIA;PRODUCTOS;PRECIO VTA SUGERIDO\n"
        "Jugos;Jugo A;1000\n",
        encoding="utf-8",
    )
    settings = {**DEFAULT_SETTINGS, "catalog": {**DEFAULT_SETTINGS["catalog"], "portrait": False, "landscape": False}}
    with pytest.raises(ValueError, match="al menos un formato PDF"):
        generate_catalogs(source, None, tmp_path / "out", settings, "publico")
    assert not (tmp_path / "out").exists()


def test_internal_generation_preserves_full_legacy_csv_columns(tmp_path: Path, monkeypatch):
    monkeypatch.setattr(service, "user_data_dir", lambda: tmp_path / "config" / "DeLaBuenaCatalogos")
    source = tmp_path / "lista_original.csv"
    source.write_text(
        "SKU;CATEGORIA;PRODUCTOS;MARCAS;PRECIO NEGOCIO;PRECIO VTA SUGERIDO;GANANCIA;CODIGO EAN\n"
        "DB01;JUGOS;Jugo A;De La Buena;1000;2500;0.20;7791234567890\n",
        encoding="utf-8",
    )
    output = generate_catalogs(source, None, tmp_path / "out", DEFAULT_SETTINGS, "interno")
    csv_path = output / "catalogo_completo.csv"
    content = csv_path.read_text(encoding="utf-8-sig")
    assert "PRECIO NEGOCIO" in content
    assert "PRECIO VTA SUGERIDO" in content
    assert "GANANCIA" in content
    assert "CODIGO EAN" in content
    assert "7791234567890" in content
    assert "RUTA_IMAGEN" in content

def test_generation_requires_explicit_confirmation_for_excluded_rows(tmp_path: Path):
    source = tmp_path / "lista_mixta_sin_confirmar.csv"
    source.write_text(
        "CATEGORIA;PRODUCTOS;MARCAS;PRECIO VTA SUGERIDO\n"
        "Jugos;Jugo válido;De La Buena;1500\n"
        "Jugos;;De La Buena;1700\n",
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="confirmá explícitamente"):
        generate_catalogs(source, None, tmp_path / "out", DEFAULT_SETTINGS, "interno")
    assert not (tmp_path / "out").exists()


def test_generation_continues_with_valid_rows_and_reports_exclusions(tmp_path: Path, monkeypatch):
    import json

    monkeypatch.setattr(service, "user_data_dir", lambda: tmp_path / "config" / "DeLaBuenaCatalogos")
    source = tmp_path / "lista_mixta.csv"
    source.write_text(
        "CATEGORIA;PRODUCTOS;MARCAS;PRECIO VTA SUGERIDO\n"
        "Jugos;Jugo válido;De La Buena;1500\n"
        "Jugos;;De La Buena;1700\n"
        "Jugos;Jugo sin precio;De La Buena;\n",
        encoding="utf-8",
    )
    output = generate_catalogs(
        source, None, tmp_path / "out", DEFAULT_SETTINGS, "interno", confirm_exclusions=True
    )
    assert (output / "catalogo_vertical.pdf").is_file()
    csv_text = (output / "catalogo_completo.csv").read_text(encoding="utf-8-sig")
    assert "Jugo válido" in csv_text
    assert "Jugo sin precio" not in csv_text
    report = json.loads((output / "informe_validacion.json").read_text(encoding="utf-8"))
    assert report["products_ready"] == 1
    assert len(report["excluded_rows"]) == 2
    assert report["errors"] == []
