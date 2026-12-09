"""Tests for thread-safe singleton initialization."""

from concurrent.futures import ThreadPoolExecutor
from unittest.mock import MagicMock, patch


def test_concurrent_cohere_client_singleton():
    import src.services.cohere_client as mod
    mod._client = None
    with patch.object(mod, "CohereClient", side_effect=lambda: MagicMock()):
        with ThreadPoolExecutor(max_workers=16) as pool:
            instances = list(pool.map(lambda _: mod.get_cohere_client(), range(32)))
    assert len({id(x) for x in instances}) == 1


def test_concurrent_feedback_engine_singleton():
    import src.services.feedback_engine as mod
    mod._engine = None
    with patch.object(mod, "FeedbackEngine", side_effect=lambda: MagicMock()):
        with ThreadPoolExecutor(max_workers=16) as pool:
            instances = list(pool.map(lambda _: mod.get_feedback_engine(), range(32)))
    assert len({id(x) for x in instances}) == 1


def test_concurrent_vectorstore_singleton():
    import src.knowledge.vectorstore as mod
    mod._store = None
    fake_store = MagicMock()
    with patch.object(mod, "VectorStore", return_value=fake_store) as cls_mock:
        with ThreadPoolExecutor(max_workers=16) as pool:
            instances = list(pool.map(lambda _: mod.get_vectorstore(), range(32)))
    assert len({id(x) for x in instances}) == 1
    assert cls_mock.call_count == 1
    fake_store.load.assert_called_once()
