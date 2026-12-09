"""Tests for Settings path resolution."""

import os
from pathlib import Path

from src.config import DEFAULT_INDEX_PATH, PROJECT_ROOT


def test_default_index_path_is_absolute_and_cwd_independent(tmp_path):
    """Verify DEFAULT_INDEX_PATH is absolute and independent of current working directory."""
    expected = PROJECT_ROOT / "src" / "knowledge" / "data" / "index.json"
    orig_cwd = os.getcwd()
    try:
        os.chdir(tmp_path)
        resolved = Path(DEFAULT_INDEX_PATH)
        assert resolved.is_absolute()
        assert resolved == expected
    finally:
        os.chdir(orig_cwd)
