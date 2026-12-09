"""Tests for CohereClient.generate_json code-fence handling."""

from unittest.mock import AsyncMock, patch

import pytest

from src.services.cohere_client import CohereClient


@pytest.mark.asyncio
async def test_generate_json_plain():
    """Parses plain JSON responses without code fences."""
    client = CohereClient(api_key="test-key")
    with patch.object(client, "generate", new=AsyncMock(return_value='{"ok": true}')):
        result = await client.generate_json("prompt")
        assert result == {"ok": True}


@pytest.mark.asyncio
async def test_generate_json_multiline_fence():
    """Parses multiline markdown-fenced JSON responses."""
    client = CohereClient(api_key="test-key")
    fenced = '```json\n{"ok": true, "count": 2}\n```'
    with patch.object(client, "generate", new=AsyncMock(return_value=fenced)):
        result = await client.generate_json("prompt")
        assert result == {"ok": True, "count": 2}


@pytest.mark.asyncio
async def test_generate_json_single_line_fence_without_newline():
    """Parses single-line code-fenced JSON without raising ValueError on index('\\n')."""
    client = CohereClient(api_key="test-key")
    fenced = '```{"ok": true}```'
    with patch.object(client, "generate", new=AsyncMock(return_value=fenced)):
        result = await client.generate_json("prompt")
        assert result == {"ok": True}


@pytest.mark.asyncio
async def test_generate_json_single_line_json_tag_fence():
    """Parses single-line ```json {...}``` responses without a newline."""
    client = CohereClient(api_key="test-key")
    fenced = '```json {"ok": true}```'
    with patch.object(client, "generate", new=AsyncMock(return_value=fenced)):
        result = await client.generate_json("prompt")
        assert result == {"ok": True}


@pytest.mark.asyncio
async def test_generate_json_invalid_fenced_raises_json_value_error():
    """Raises ValueError with JSON parse context for malformed single-line fenced content."""
    client = CohereClient(api_key="test-key")
    with patch.object(client, "generate", new=AsyncMock(return_value="```not-json```")):
        with pytest.raises(ValueError, match="Invalid JSON response from Cohere"):
            await client.generate_json("prompt")
