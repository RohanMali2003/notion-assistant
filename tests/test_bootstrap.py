"""Unit tests for Ocean Composition Root (bootstrap.py)."""

from app.bootstrap import AppContainer, container


def test_bootstrap_container_properties():
    assert container.config is not None
    assert container.conversation_memory is not None
    assert container.event_bus is not None
    assert container.state_store is not None


def test_bootstrap_overrides():
    c = AppContainer()
    fake_service = {"name": "fake_notion_client"}
    c.override("notion_client", fake_service)
    assert c.notion_client == fake_service

    c.reset_overrides()
    assert c.notion_client != fake_service
