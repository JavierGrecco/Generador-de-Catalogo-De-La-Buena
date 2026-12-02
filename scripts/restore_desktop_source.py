#!/usr/bin/env python3
"""Reconstruct and safely extract the pinned De La Buena desktop source archive."""
from __future__ import annotations

import argparse
import base64
import binascii
import hashlib
import io
import tarfile
from pathlib import Path, PurePosixPath

import zstandard

EXPECTED_SHA256 = "dac2da80939ed01e979f67549ae86958e103f21263088ad966f4704917f3f7a4"
SHARD_IDS = tuple(f"{index:02d}" for index in range(18))
ARCHIVE_PREFIX = "DeLaBuenaCatalogos-Desktop-src-0.3.1"
MAX_UNPACKED_BYTES = 100 * 1024 * 1024


def _safe_extract_tar(archive_bytes: bytes, destination: Path) -> None:
    if destination.exists() and any(destination.iterdir()):
        raise FileExistsError(
            f"El destino ya existe y no está vacío: {destination}. "
            "Elegí otra carpeta o mové su contenido antes de restaurar."
        )
    destination.mkdir(parents=True, exist_ok=True)
    root = destination.resolve()
    total_size = 0

    with tarfile.open(fileobj=io.BytesIO(archive_bytes), mode="r:") as archive:
        members = archive.getmembers()
        seen: set[str] = set()

        # Validate the full archive before writing any files.
        for member in members:
            if "\\" in member.name or "\x00" in member.name:
                raise ValueError(f"Nombre de archivo no portable o inválido: {member.name!r}")
            relative = PurePosixPath(member.name)
            if relative.is_absolute() or any(part == ".." for part in relative.parts):
                if member.name not in (".", "./"):
                    raise ValueError(f"Ruta insegura dentro del TAR: {member.name}")
            if relative.parts and ":" in relative.parts[0]:
                raise ValueError(f"Ruta con unidad no permitida: {member.name}")
            normalized = relative.as_posix()
            if normalized in seen and normalized not in (".", ""):
                raise ValueError(f"Ruta duplicada dentro del TAR: {member.name}")
            seen.add(normalized)

            target = (root / Path(*relative.parts)).resolve()
            if target != root and root not in target.parents:
                raise ValueError(f"Ruta fuera del destino: {member.name}")
            if not (member.isdir() or member.isfile()):
                raise ValueError(f"Tipo de archivo no permitido dentro del TAR: {member.name}")
            total_size += member.size if member.isfile() else 0
            if total_size > MAX_UNPACKED_BYTES:
                raise ValueError("El paquete supera el límite de extracción de 100 MiB.")

        for member in members:
            relative = PurePosixPath(member.name)
            if member.name in (".", "./"):
                continue
            target = (root / Path(*relative.parts)).resolve()
            if member.isdir():
                target.mkdir(parents=True, exist_ok=True)
                continue

            target.parent.mkdir(parents=True, exist_ok=True)
            source = archive.extractfile(member)
            if source is None:
                raise ValueError(f"No se pudo leer el archivo del TAR: {member.name}")
            written = 0
            with source, target.open("wb") as output:
                while chunk := source.read(1024 * 1024):
                    output.write(chunk)
                    written += len(chunk)
            if written != member.size:
                raise ValueError(f"Tamaño incorrecto al extraer: {member.name}")
            target.chmod(member.mode & 0o755)


def restore(source_dir: Path, destination: Path) -> Path:
    encoded_parts: list[str] = []
    for shard_id in SHARD_IDS:
        shard = source_dir / f"{ARCHIVE_PREFIX}.part-{shard_id}.b64"
        if not shard.is_file():
            raise FileNotFoundError(f"Falta el fragmento requerido: {shard}")
        part = shard.read_text(encoding="ascii").strip()
        if not part:
            raise ValueError(f"El fragmento está vacío: {shard}")
        encoded_parts.append(part)

    try:
        compressed = base64.b64decode("".join(encoded_parts), validate=True)
    except (ValueError, binascii.Error) as exc:
        raise ValueError("Los fragmentos Base64 están dañados o en un orden incorrecto.") from exc

    actual_sha256 = hashlib.sha256(compressed).hexdigest()
    if actual_sha256 != EXPECTED_SHA256:
        raise ValueError(
            "El SHA-256 del TAR.ZST no coincide. "
            f"Esperado: {EXPECTED_SHA256}; obtenido: {actual_sha256}."
        )

    try:
        # El archivo se genera sin content-size en el encabezado Zstandard.
        # decompress() falla en ese caso; stream_reader procesa el frame incrementalmente.
        chunks: list[bytes] = []
        total_size = 0
        with zstandard.ZstdDecompressor().stream_reader(io.BytesIO(compressed)) as reader:
            while chunk := reader.read(1024 * 1024):
                total_size += len(chunk)
                if total_size > MAX_UNPACKED_BYTES:
                    raise ValueError("El contenido descomprimido supera el límite de 100 MiB.")
                chunks.append(chunk)
        decompressed = b"".join(chunks)
    except zstandard.ZstdError as exc:
        raise ValueError("El contenido comprimido no es un TAR.ZST válido.") from exc

    _safe_extract_tar(decompressed, destination)
    required = ("pyproject.toml", "catalogos_app/__init__.py", "tests/test_pdf.py")
    missing = [name for name in required if not (destination / name).is_file()]
    if missing:
        raise RuntimeError(f"El paquete se extrajo, pero faltan archivos requeridos: {missing}")
    return destination.resolve()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-dir", type=Path, default=Path("releases/source-v0.3.1"))
    parser.add_argument("--destination", type=Path, default=Path("desktop-app"))
    args = parser.parse_args()
    restored = restore(args.source_dir, args.destination)
    print(f"Código fuente restaurado en: {restored}")


if __name__ == "__main__":
    main()
