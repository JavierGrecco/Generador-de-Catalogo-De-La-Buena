from pathlib import Path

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
