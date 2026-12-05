"""Project-file version IO and next-version computation."""

from __future__ import annotations

import os
from typing import Optional

from . import version as V

VERSION_FILES = ("pyproject.toml", "package.json")


def detect_version_file(cwd: str = ".") -> Optional[str]:
    for name in VERSION_FILES:
        path = os.path.join(cwd, name)
        if os.path.exists(path):
            return path
    return None


def read_version_file(path: str) -> str:
    with open(path, "r", encoding="utf-8") as handle:
        text = handle.read()
    if path.endswith("pyproject.toml"):
        return V.read_pyproject_version(text)
    if path.endswith("package.json"):
        return V.read_package_json_version(text)
    raise ValueError("unsupported version file: {0}".format(path))


def write_version_file(path: str, new_version: str) -> None:
    with open(path, "r", encoding="utf-8") as handle:
        text = handle.read()
    if path.endswith("pyproject.toml"):
        updated = V.set_pyproject_version(text, new_version)
    elif path.endswith("package.json"):
        updated = V.set_package_json_version(text, new_version)
    else:
        raise ValueError("unsupported version file: {0}".format(path))
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(updated)


def compute_next(
    current: str, *, bump_part: Optional[str] = None, explicit: Optional[str] = None
) -> str:
    """Return the next version string from an explicit value or a bump part."""
    if explicit:
        return V.format_version(V.parse_release_version(explicit))
    if bump_part:
        return V.format_version(V.bump(V.parse_version(current), bump_part))
    raise ValueError("provide an explicit version or a --bump part")
