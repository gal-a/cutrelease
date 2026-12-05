"""Semantic version parsing/bumping and reading/writing project version files."""

from __future__ import annotations

import json
import re
from typing import Tuple

Version = Tuple[int, int, int]

_SEMVER = re.compile(r"^v?(\d+)\.(\d+)\.(\d+)")
# `version = "1.2.3"` as written in pyproject.toml.
_PYPROJECT_VERSION = re.compile(
    r'(?m)^(?P<prefix>version\s*=\s*["\'])(?P<value>[^"\']+)(?P<suffix>["\'])'
)


def parse_version(text: str) -> Version:
    match = _SEMVER.match(text.strip())
    if not match:
        raise ValueError("not a semantic version: {0!r}".format(text))
    return (int(match.group(1)), int(match.group(2)), int(match.group(3)))


def parse_release_version(text: str) -> Version:
    """Like parse_version, but reject anything after X.Y.Z instead of dropping it."""
    version = parse_version(text)
    if not _SEMVER.fullmatch(text.strip()):
        raise ValueError(
            "unsupported version: {0!r} (only X.Y.Z is supported, "
            "without pre-release, build or other suffixes)".format(text)
        )
    return version


def format_version(version: Version) -> str:
    return "{0}.{1}.{2}".format(*version)


def bump(version: Version, part: str) -> Version:
    major, minor, patch = version
    if part == "major":
        return (major + 1, 0, 0)
    if part == "minor":
        return (major, minor + 1, 0)
    if part == "patch":
        return (major, minor, patch + 1)
    raise ValueError("unknown bump part: {0!r}".format(part))


def read_pyproject_version(text: str) -> str:
    match = _PYPROJECT_VERSION.search(text)
    if not match:
        raise ValueError("no version field found in pyproject.toml")
    return match.group("value")


def set_pyproject_version(text: str, new_version: str) -> str:
    if not _PYPROJECT_VERSION.search(text):
        raise ValueError("no version field found in pyproject.toml")
    return _PYPROJECT_VERSION.sub(
        lambda m: m.group("prefix") + new_version + m.group("suffix"),
        text,
        count=1,
    )


def read_package_json_version(text: str) -> str:
    data = json.loads(text)
    if "version" not in data:
        raise ValueError("no version field found in package.json")
    return str(data["version"])


def set_package_json_version(text: str, new_version: str) -> str:
    data = json.loads(text)
    data["version"] = new_version
    return json.dumps(data, indent=2) + "\n"
