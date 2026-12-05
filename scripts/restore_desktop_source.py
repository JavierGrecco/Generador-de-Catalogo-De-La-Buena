#!/usr/bin/env python3
"""Restore the verified local desktop-app source archive from GitHub text shards."""
from __future__ import annotations

import argparse
import base64
import binascii
import hashlib
import io
import lzma
import tarfile
from pathlib import Path, PurePosixPath

ARCHIVE_NAME = "DeLaBuenaCatalogos-Desktop-src-0.3.2.tar.xz"
ARCHIVE_PREFIX = "DeLaBuenaCatalogos-Desktop-src-0.3.2"
EXPECTED_SHA256 = "19fd5a039218c44613328f752a45100a7735722bcbe5414d5f9e757e86120a1a"
SHARD_IDS = tuple(f"{index:02d}" for index in range(8))
MAX_ARCHIVE_BYTES = 100 * 1024 * 1024
MAX_UNPACKED_BYTES = 100 * 1024 * 1024
MAX_MEMBERS = 2000


def _archive_bytes(source_dir: Path) -> bytes:
    chunks: list[str] = []
    for shard_id in SHARD_IDS:
        shard = source_dir / f"{ARCHIVE_PREFIX}.part-{shard_id}.b64"
        if not shard.is_file():
            raise FileNotFoundError(f"Falta el fragmento de origen: {shard}")
        chunks.append(shard.read_text(encoding="ascii").strip())

    try:
        archive_data = base64.b64decode("".join(chunks), validate=True)
    except (ValueError, binascii.Error) as exc:
        raise ValueError("Los fragmentos Base64 están dañados o fuera de orden.") from exc

    if len(archive_data) > MAX_ARCHIVE_BYTES:
        raise ValueError("El archivo comprimido supera el límite permitido de 100 MiB.")

    actual_sha256 = hashlib.sha256(archive_data).hexdigest()
    if actual_sha256 != EXPECTED_SHA256:
        raise ValueError(
            "La integridad del paquete no coincide. "
            f"SHA-256 esperado: {EXPECTED_SHA256}; recibido: {actual_sha256}."
        )
    return archive_data


def _safe_extract(archive_data: bytes, destination: Path) -> None:
    destination.mkdir(parents=True, exist_ok=True)
    root = destination.resolve()

    try:
        with tarfile.open(fileobj=io.BytesIO(archive_data), mode="r:xz") as archive:
            members = archive.getmembers()
            if len(members) > MAX_MEMBERS:
                raise ValueError("El paquete contiene demasiados archivos.")

            total_size = 0
            safe_members: list[tuple[tarfile.TarInfo, Path]] = []
            for member in members:
                relative = PurePosixPath(member.name)
                if relative.is_absolute() or ".." in relative.parts:
                    raise ValueError(f"Ruta insegura dentro del paquete: {member.name}")
                if member.issym() or member.islnk() or member.isdev() or not (member.isdir() or member.isfile()):
                    raise ValueError(f"Tipo de elemento no permitido: {member.name}")

                target = root.joinpath(*relative.parts).resolve()
                if target != root and root not in target.parents:
                    raise ValueError(f"Ruta fuera de la carpeta de destino: {member.name}")
                if member.isfile():
                    total_size += member.size
                    if total_size > MAX_UNPACKED_BYTES:
                        raise ValueError("El paquete descomprimido supera el límite de 100 MiB.")
                safe_members.append((member, target))

            # No usar extractall directamente: cada archivo se materializa después de
            # validar su ruta y tipo, sin seguir enlaces simbólicos del archivo TAR.
            for member, target in safe_members:
                if member.isdir():
                    target.mkdir(parents=True, exist_ok=True)
                    continue
                target.parent.mkdir(parents=True, exist_ok=True)
                source = archive.extractfile(member)
                if source is None:
                    raise ValueError(f"No se pudo leer el archivo del paquete: {member.name}")
                with source, target.open("wb") as output:
                    while chunk := source.read(1024 * 1024):
                        output.write(chunk)
                try:
                    target.chmod(member.mode & 0o755)
                except OSError:
                    # En sistemas que no admitan permisos POSIX, se conserva el archivo.
                    pass
    except (tarfile.TarError, lzma.LZMAError) as exc:
        raise ValueError("El archivo de origen no es un TAR.XZ válido.") from exc


def restore(source_dir: Path, destination: Path) -> Path:
    archive_data = _archive_bytes(source_dir)
    _safe_extract(archive_data, destination)
    if not (destination / "pyproject.toml").is_file():
        raise RuntimeError("El paquete se extrajo, pero no contiene pyproject.toml.")
    if not (destination / "catalogos_app" / "__main__.py").is_file():
        raise RuntimeError("El paquete se extrajo, pero no contiene la aplicación de escritorio.")
    return destination.resolve()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-dir", type=Path, default=Path("releases/source-v0.3.2"))
    parser.add_argument("--destination", type=Path, default=Path("desktop-app"))
    args = parser.parse_args()
    print(f"Fuente restaurada en: {restore(args.source_dir, args.destination)}")


if __name__ == "__main__":
    main()
