"""Ocean Platform Composition Root (Bootstrap).

Single source of truth for instantiating, configuring, and wiring core application
services, clients, repositories, and state stores.
"""

import logging
from typing import Any, Dict, Optional

from app.config import settings
from app.core.logging import get_logger

logger = get_logger("ocean.bootstrap")


class AppContainer:
    """Composition Root holding singleton service instances."""

    def __init__(self):
        self._notion_client = None
        self._conversation_memory = None
        self._whatsapp_client = None
        self._telegram_client = None
        self._graph_memory = None
        self._finance_ledger = None
        self._overrides: Dict[str, Any] = {}

    @property
    def config(self):
        return settings

    @property
    def notion_client(self):
        if "notion_client" in self._overrides:
            return self._overrides["notion_client"]
        if self._notion_client is None:
            from app.notion_client import NotionAssistantClient
            self._notion_client = NotionAssistantClient()
        return self._notion_client

    @property
    def conversation_memory(self):
        if "conversation_memory" in self._overrides:
            return self._overrides["conversation_memory"]
        if self._conversation_memory is None:
            from app.memory import ConversationMemory
            self._conversation_memory = ConversationMemory()
        return self._conversation_memory

    @property
    def whatsapp_client(self):
        if "whatsapp_client" in self._overrides:
            return self._overrides["whatsapp_client"]
        if self._whatsapp_client is None:
            from app.whatsapp_client import WhatsAppAssistantClient
            self._whatsapp_client = WhatsAppAssistantClient()
        return self._whatsapp_client

    @property
    def telegram_client(self):
        if "telegram_client" in self._overrides:
            return self._overrides["telegram_client"]
        if self._telegram_client is None:
            from app.telegram_client import TelegramAssistantClient
            self._telegram_client = TelegramAssistantClient()
        return self._telegram_client

    @property
    def graph_memory(self):
        if "graph_memory" in self._overrides:
            return self._overrides["graph_memory"]
        if self._graph_memory is None:
            from app.graph_memory_service import GraphMemoryService
            self._graph_memory = GraphMemoryService()
        return self._graph_memory

    @property
    def finance_ledger(self):
        if "finance_ledger" in self._overrides:
            return self._overrides["finance_ledger"]
        if self._finance_ledger is None:
            from app.finance.ledger import FinanceLedger
            self._finance_ledger = FinanceLedger()
        return self._finance_ledger

    @property
    def event_bus(self):
        if "event_bus" in self._overrides:
            return self._overrides["event_bus"]
        from app.core.event_bus import event_bus
        return event_bus

    @property
    def state_store(self):
        if "state_store" in self._overrides:
            return self._overrides["state_store"]
        return self.conversation_memory._store

    @property
    def task_store(self):
        if "task_store" in self._overrides:
            return self._overrides["task_store"]
        from app.notion_task_store import NotionTaskStore
        return NotionTaskStore(notion_client=self.notion_client)

    def override(self, service_name: str, instance: Any) -> None:
        """Inject a mock/fake service for testing."""
        self._overrides[service_name] = instance

    def reset_overrides(self) -> None:
        """Clear all test overrides."""
        self._overrides.clear()


# Global bootstrap container instance
container = AppContainer()
