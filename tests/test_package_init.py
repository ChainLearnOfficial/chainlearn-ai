"""Tests verifying src is a regular Python package with __init__.py."""

from pathlib import Path

import src


def test_src_init_file_exists():
    """Verify src/__init__.py exists on disk."""
    init_file = Path(__file__).resolve().parent.parent / "src" / "__init__.py"
    assert init_file.is_file()


def test_src_is_regular_package():
    """Verify src resolves as a regular package rather than an implicit namespace package."""
    assert src.__file__ is not None
    assert src.__file__.endswith("__init__.py")
