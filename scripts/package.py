#!/usr/bin/env python3
"""Build a deterministic, allowlisted Agensi skill pack after validation."""
import hashlib
import io
from pathlib import Path
import sys
import zipfile

if __package__:
    from . import install, validate_skills
else:
    import install
    import validate_skills

TARGET = install.ROOT / "dist" / "bca-agent-skills-v1.4.0-agensi.zip"


def manifest():
    files = {}
    for name, source in (("README.md", "docs/AGENSI.md"), ("LICENSE", "LICENSE")):
        path = install.ROOT / source
        install.check_path(path.parent)
        install.check_path(path)
        files[name] = path.read_bytes()
    for skill in install.SKILLS:
        for filename, content in install.payload(skill):
            files[f"{skill}/{filename}"] = content
    for name, data in files.items():
        text = data.decode("utf-8")
        if not text.strip() or "\0" in text:
            raise ValueError(f"Invalid text in {name}")
        for label, pattern in validate_skills.SECRET_PATTERNS:
            if pattern.search(text):
                raise ValueError(f"{label} in {name}")
    return files


def verify(path, files):
    with zipfile.ZipFile(path) as archive:
        if archive.namelist() != sorted(files) or archive.testzip() is not None:
            raise ValueError("Wrong ZIP contents or checksum")
        for name, data in files.items():
            if archive.read(name) != data:
                raise ValueError(f"Content mismatch in {name}")
        if len(files) >= 1000 or path.stat().st_size >= 50_000_000:
            raise ValueError("Agensi package limits exceeded")


def build(path):
    files = manifest()
    install.check_path(path.parent)
    install.check_path(path)
    path.parent.mkdir(exist_ok=True)
    canonical = io.BytesIO()
    with zipfile.ZipFile(canonical, "w") as archive:
        for name, data in sorted(files.items()):
            entry = zipfile.ZipInfo(name)
            entry.create_system = 3
            entry.external_attr = 0o100644 << 16
            archive.writestr(entry, data, compress_type=zipfile.ZIP_STORED)
    expected = canonical.getvalue()
    if not path.exists():
        with path.open("xb") as out:
            out.write(expected)
    # Compare the complete file, including comments, permissions and extra fields.
    if path.stat().st_size != len(expected) or path.read_bytes() != expected:
        raise ValueError("Archive differs from the reproducible build")
    verify(path, files)
    return hashlib.sha256(path.read_bytes()).hexdigest()


if __name__ == "__main__":
    if validate_skills.main():
        sys.exit(1)
    try:
        digest = build(TARGET)
        print(f"Verified {TARGET}\nSHA-256 {digest}")
    except (OSError, ValueError, zipfile.BadZipFile) as exc:
        sys.exit(f"Packaging failed. {exc}. Move any stale ZIP out of dist before rebuilding.")
