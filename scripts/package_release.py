#!/usr/bin/env python3
"""Create a deterministic, single-root installable Skill archive."""
from __future__ import annotations

import argparse
import hashlib
import subprocess
import sys
import zipfile
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent.parent
SKILL_DIR = PROJECT_ROOT / "dbear-know-yourself"
DEFAULT_OUTPUT = (
    PROJECT_ROOT / "release" / "dbear-know-yourself-skill-package-v0.12.zip"
)
FIXED_TIME = (2026, 8, 5, 6, 0, 0)


def should_include(path: Path) -> bool:
    excluded_names = {".DS_Store", "__pycache__"}
    if any(part in excluded_names for part in path.parts):
        return False
    return path.suffix != ".pyc"


def create_archive(output: Path) -> None:
    output.parent.mkdir(parents=True, exist_ok=True)
    if output.exists():
        output.unlink()

    with zipfile.ZipFile(
        output,
        "w",
        compression=zipfile.ZIP_DEFLATED,
        compresslevel=9,
    ) as archive:
        for path in sorted(SKILL_DIR.rglob("*")):
            if not path.is_file() or not should_include(path):
                continue
            relative = path.relative_to(SKILL_DIR)
            archive_name = (Path(SKILL_DIR.name) / relative).as_posix()
            info = zipfile.ZipInfo(archive_name, FIXED_TIME)
            info.compress_type = zipfile.ZIP_DEFLATED
            mode = 0o755 if "scripts" in relative.parts and path.suffix == ".py" else 0o644
            info.external_attr = (mode & 0xFFFF) << 16
            archive.writestr(info, path.read_bytes())


def verify_archive(output: Path) -> None:
    with zipfile.ZipFile(output) as archive:
        names = archive.namelist()
    if not names:
        raise ValueError("archive is empty")
    prefix = f"{SKILL_DIR.name}/"
    if any(not name.startswith(prefix) for name in names):
        raise ValueError("archive has more than one top-level entry")
    required = f"{prefix}SKILL.md"
    if required not in names:
        raise ValueError(f"archive is missing {required}")
    forbidden = {".DS_Store", "__pycache__"}
    if any(any(part in forbidden for part in Path(name).parts) for name in names):
        raise ValueError("archive contains generated system files")


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()

    portable_builder = PROJECT_ROOT / "scripts" / "build_portable_prompt.py"
    subprocess.run([sys.executable, str(portable_builder)], check=True)

    try:
        create_archive(args.output)
        verify_archive(args.output)
    except (OSError, ValueError, zipfile.BadZipFile) as exc:
        print(f"ERROR: {exc}")
        return 2

    digest = sha256(args.output)
    checksum = args.output.with_suffix(args.output.suffix + ".sha256")
    checksum.write_text(f"{digest}  {args.output.name}\n", encoding="utf-8")
    print(f"created: {args.output}")
    print(f"sha256: {digest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
