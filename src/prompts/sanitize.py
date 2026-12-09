"""Utilities for sanitizing user-controlled inputs before prompt interpolation."""

import re

_CONTROL_CHARS_RE = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")


def sanitize_prompt_input(
    value: str,
    max_length: int = 500,
    allow_newlines: bool = False,
) -> str:
    """Sanitize user-supplied text before embedding it in an LLM prompt.

    - Strips ASCII control characters
    - Normalizes newlines/tabs for single-line fields
    - Escapes angle brackets so callers cannot break out of XML delimiter tags
    - Truncates to `max_length`
    """
    if not value:
        return ""
    cleaned = _CONTROL_CHARS_RE.sub("", str(value))
    if not allow_newlines:
        cleaned = re.sub(r"[\r\n\t]+", " ", cleaned)
    else:
        cleaned = cleaned.replace("\r\n", "\n").replace("\r", "\n")
    cleaned = cleaned.replace("<", "&lt;").replace(">", "&gt;").strip()
    if len(cleaned) > max_length:
        cleaned = cleaned[:max_length].rstrip()
    return cleaned
