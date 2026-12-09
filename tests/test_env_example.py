"""Tests verifying .env.example documents all Settings fields."""

import ast
from pathlib import Path


def _extract_settings_fields(config_path: Path) -> set[str]:
    tree = ast.parse(config_path.read_text(encoding="utf-8"))
    fields: set[str] = set()
    for node in tree.body:
        if isinstance(node, ast.ClassDef) and node.name == "Settings":
            for stmt in node.body:
                if isinstance(stmt, ast.AnnAssign) and isinstance(stmt.target, ast.Name):
                    if stmt.target.id != "model_config":
                        fields.add(stmt.target.id.upper())
    return fields


def test_env_example_exists_and_covers_all_settings():
    """Verify .env.example exists and defines every field declared in Settings."""
    root = Path(__file__).resolve().parent.parent
    env_example = root / ".env.example"
    assert env_example.is_file(), ".env.example must exist in repo root"

    defined_keys: set[str] = set()
    for raw_line in env_example.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key = line.split("=", 1)[0].strip()
        defined_keys.add(key)

    expected_keys = _extract_settings_fields(root / "src" / "config.py")
    assert expected_keys, "Expected Settings fields from src/config.py"
    missing = expected_keys - defined_keys
    assert not missing, f"Missing keys in .env.example: {sorted(missing)}"
    assert "COHERE_API_KEY" in defined_keys
