"""Tests for project packaging configuration."""

from pathlib import Path
import tomllib


def test_pyproject_uses_public_setuptools_build_backend():
    """Verify pyproject.toml uses the standard public setuptools.build_meta backend."""
    pyproject_path = Path(__file__).resolve().parent.parent / "pyproject.toml"
    data = tomllib.loads(pyproject_path.read_text(encoding="utf-8"))
    backend = data["build-system"]["build-backend"]
    assert backend == "setuptools.build_meta"
    assert "_legacy" not in backend
