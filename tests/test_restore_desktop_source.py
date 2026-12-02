from __future__ import annotations

import base64
import hashlib
import io
import tarfile
from pathlib import Path

import pytest

from scripts import restore_desktop_source as restore_module


def _tar_xz(files: dict[str, bytes]) -> bytes:
    buffer = io.BytesIO()
    with tarfile.open(fileobj=buffer, mode="w:xz") as archive:
        for name, content in files.items():
            info = tarfile.TarInfo(name)
            info.size = len(content)
            info.mode = 0o644
            archive.addfile(info, io.BytesIO(content))
    return buffer.getvalue()


def _write_fixture_shards(tmp_path: Path, archive_data: bytes, monkeypatch) -> Path:
    source = tmp_path / "shards"
    source.mkdir()
    encoded = base64.b64encode(archive_data).decode("ascii")
    monkeypatch.setattr(restore_module, "SHARD_IDS", ("00",))
    monkeypatch.setattr(restore_module, "ARCHIVE_PREFIX", "fixture")
    monkeypatch.setattr(restore_module, "EXPECTED_SHA256", hashlib.sha256(archive_data).hexdigest())
    (source / "fixture.part-00.b64").write_text(encoded, encoding="ascii")
    return source


def test_restore_valid_archive_and_preserves_executable_content(tmp_path, monkeypatch):
    archive_data = _tar_xz({"pyproject.toml": b"[project]\n", "catalogos_app/__main__.py": b"main()\n"})
    source = _write_fixture_shards(tmp_path, archive_data, monkeypatch)

    destination = tmp_path / "restored"
    result = restore_module.restore(source, destination)

    assert result == destination.resolve()
    assert (destination / "pyproject.toml").read_bytes() == b"[project]\n"
    assert (destination / "catalogos_app" / "__main__.py").read_bytes() == b"main()\n"


def test_restore_rejects_missing_shard(tmp_path, monkeypatch):
    source = tmp_path / "empty"
    source.mkdir()
    monkeypatch.setattr(restore_module, "SHARD_IDS", ("00",))
    monkeypatch.setattr(restore_module, "ARCHIVE_PREFIX", "fixture")

    with pytest.raises(FileNotFoundError, match="Falta el fragmento"):
        restore_module.restore(source, tmp_path / "restored")


def test_restore_rejects_sha256_mismatch(tmp_path, monkeypatch):
    source = _write_fixture_shards(tmp_path, _tar_xz({"pyproject.toml": b"x"}), monkeypatch)
    monkeypatch.setattr(restore_module, "EXPECTED_SHA256", "0" * 64)

    with pytest.raises(ValueError, match="integridad"):
        restore_module.restore(source, tmp_path / "restored")


def test_restore_rejects_tar_path_traversal(tmp_path, monkeypatch):
    archive_data = _tar_xz({"../outside.txt": b"do not write", "pyproject.toml": b"x"})
    source = _write_fixture_shards(tmp_path, archive_data, monkeypatch)
    destination = tmp_path / "restored"

    with pytest.raises(ValueError, match="Ruta insegura"):
        restore_module.restore(source, destination)
    assert not (tmp_path / "outside.txt").exists()


def test_restore_rejects_symbolic_links(tmp_path, monkeypatch):
    buffer = io.BytesIO()
    with tarfile.open(fileobj=buffer, mode="w:xz") as archive:
        link = tarfile.TarInfo("link")
        link.type = tarfile.SYMTYPE
        link.linkname = "../outside"
        archive.addfile(link)
    source = _write_fixture_shards(tmp_path, buffer.getvalue(), monkeypatch)

    with pytest.raises(ValueError, match="Tipo de elemento no permitido"):
        restore_module.restore(source, tmp_path / "restored")
