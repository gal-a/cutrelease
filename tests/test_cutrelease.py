"""Offline tests for cutrelease."""

import os
import tempfile

import pytest

from cutrelease import version as V
from cutrelease.cli import build_parser
from cutrelease.notes import group_subjects, render_notes
from cutrelease.release import compute_next, read_version_file, write_version_file


# --- version ------------------------------------------------------------------


def test_parse_and_format():
    assert V.parse_version("v1.2.3") == (1, 2, 3)
    assert V.format_version((1, 2, 3)) == "1.2.3"


def test_parse_invalid():
    with pytest.raises(ValueError):
        V.parse_version("not-a-version")


def test_bump():
    assert V.bump((1, 2, 3), "major") == (2, 0, 0)
    assert V.bump((1, 2, 3), "minor") == (1, 3, 0)
    assert V.bump((1, 2, 3), "patch") == (1, 2, 4)
    with pytest.raises(ValueError):
        V.bump((1, 2, 3), "nope")


def test_pyproject_read_write():
    text = '[project]\nname = "x"\nversion = "1.0.0"\n'
    assert V.read_pyproject_version(text) == "1.0.0"
    updated = V.set_pyproject_version(text, "1.1.0")
    assert 'version = "1.1.0"' in updated
    assert V.read_pyproject_version(updated) == "1.1.0"


def test_package_json_read_write():
    text = '{"name": "x", "version": "2.3.4"}'
    assert V.read_package_json_version(text) == "2.3.4"
    updated = V.set_package_json_version(text, "2.4.0")
    assert V.read_package_json_version(updated) == "2.4.0"


# --- compute next -------------------------------------------------------------


def test_compute_next_bump():
    assert compute_next("1.2.3", bump_part="minor") == "1.3.0"


def test_compute_next_explicit():
    assert compute_next("1.2.3", explicit="v2.0.0") == "2.0.0"


@pytest.mark.parametrize(
    "explicit",
    ["1.4.0-rc1", "v1.4.0-rc.1", "1.4.0+build.5", "1.4.0.1", "2.0.0beta", "1.4.0 rc1"],
)
def test_compute_next_explicit_rejects_suffix(explicit):
    with pytest.raises(ValueError, match="only X.Y.Z is supported"):
        compute_next("1.3.2", explicit=explicit)


@pytest.mark.parametrize("explicit", ["1.4.0", "v1.4.0", " 1.4.0\n"])
def test_compute_next_explicit_accepts_release(explicit):
    assert compute_next("1.3.2", explicit=explicit) == "1.4.0"


def test_compute_next_requires_input():
    with pytest.raises(ValueError):
        compute_next("1.2.3")


# --- release file IO ----------------------------------------------------------


def test_release_roundtrip_pyproject():
    with tempfile.TemporaryDirectory() as d:
        path = os.path.join(d, "pyproject.toml")
        with open(path, "w", encoding="utf-8") as f:
            f.write('[project]\nversion = "0.1.0"\n')
        assert read_version_file(path) == "0.1.0"
        write_version_file(path, "0.2.0")
        assert read_version_file(path) == "0.2.0"


# --- notes --------------------------------------------------------------------


def test_group_subjects():
    grouped = group_subjects(
        ["feat: a", "fix(core): b", "feat!: big", "weird message"]
    )
    assert grouped["Features"] == ["a"]
    assert grouped["Bug Fixes"] == ["**core:** b"]
    assert grouped["Breaking Changes"] == ["big"]
    assert grouped["Other"] == ["weird message"]


def test_render_notes_title_and_order():
    out = render_notes(["fix: x", "feat: y"], title="v1.0.0")
    assert out.startswith("## v1.0.0")
    assert out.index("### Features") < out.index("### Bug Fixes")


def test_render_notes_empty():
    assert "No notable changes" in render_notes([])


# --- cli ----------------------------------------------------------------------


def test_parser_explicit_version():
    args = build_parser().parse_args(["1.4.0"])
    assert args.target == "1.4.0"


def test_parser_bump_choice():
    args = build_parser().parse_args(["--bump", "minor"])
    assert args.bump == "minor"


def test_parser_rejects_bad_bump():
    with pytest.raises(SystemExit):
        build_parser().parse_args(["--bump", "huge"])
