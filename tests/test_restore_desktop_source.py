from __future__ import annotations

import io

import pytest
import zstandard

from scripts import restore_desktop_source


def test_decompresses_zstd_frame_without_declared_content_size():
    payload = b"desktop-source-payload\n" * 1000
    compressed = zstandard.ZstdCompressor(write_content_size=False).compress(payload)

    assert zstandard.frame_content_size(compressed) == zstandard.CONTENTSIZE_UNKNOWN
    chunks = []
    with zstandard.ZstdDecompressor().stream_reader(io.BytesIO(compressed)) as reader:
        while chunk := reader.read(257):
            chunks.append(chunk)

    assert b"".join(chunks) == payload


def test_restore_rejects_archive_larger_than_configured_limit(tmp_path, monkeypatch):
    payload = b"0123456789"
    compressed = zstandard.ZstdCompressor(write_content_size=False).compress(payload)
    source = tmp_path / "source"
    source.mkdir()
    monkeypatch.setattr(restore_desktop_source, "SHARD_IDS", ("00",))
    monkeypatch.setattr(restore_desktop_source, "ARCHIVE_PREFIX", "fixture")
    monkeypatch.setattr(restore_desktop_source, "EXPECTED_SHA256", __import__("hashlib").sha256(compressed).hexdigest())
    monkeypatch.setattr(restore_desktop_source, "MAX_UNPACKED_BYTES", 5)
    (source / "fixture.part-00.b64").write_text(
        __import__("base64").b64encode(compressed).decode("ascii"), encoding="ascii"
    )

    # The streaming decoder must stop before attempting TAR extraction.
    with pytest.raises(ValueError, match="100 MiB"):
        restore_desktop_source.restore(source, tmp_path / "destination")
