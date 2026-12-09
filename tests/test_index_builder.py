"""Tests for build_index_sync in both sync and async contexts."""

import asyncio
from unittest.mock import AsyncMock, MagicMock, patch

from src.knowledge.index_builder import build_index_sync


def test_build_index_sync_without_running_loop():
    """build_index_sync executes build_index when no event loop is running."""
    mock_store = MagicMock()
    with patch(
        "src.knowledge.index_builder.build_index",
        new=AsyncMock(return_value=mock_store),
    ) as mock_build:
        result = build_index_sync(source_dir="kb", output_path="out.json")
        assert result is mock_store
        mock_build.assert_awaited_once_with("kb", "out.json")


def test_build_index_sync_inside_running_event_loop():
    """build_index_sync succeeds when called from an active async event loop."""
    mock_store = MagicMock()

    async def call_from_async():
        with patch(
            "src.knowledge.index_builder.build_index",
            new=AsyncMock(return_value=mock_store),
        ) as mock_build:
            result = build_index_sync(source_dir="kb", output_path="out.json")
            assert result is mock_store
            mock_build.assert_awaited_once_with("kb", "out.json")

    asyncio.run(call_from_async())
