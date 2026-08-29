"""Ocean Platform Composition Root (Bootstrap).

Single source of truth for instantiating, configuring, and wiring core application
services, clients, repositories, and state stores.
"""

import logging
from typing import Any, Dict, Optional

from app.config import settings
from app.core.event_bus import event_bus
from app.core.logging import get_logger

logger = get_logger("ocean.bootstrap")


class AppContainer:
    """Composition Root holding singleton service instances."""

    def __init__(self):
        self._notion_client = None
        self._conversation_memory = None
        self._whatsapp_client = None
        self._telegram_client = None
        self._task_repo = None
        self._workspace_repo = None
        self._finance_repo = None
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
    def task_repo(self):
        if "task_repo" in self._overrides:
            return self._overrides["task_repo"]
        if self._task_repo is None:
            from app.repositories.task_repository import NotionTaskRepository
            self._task_repo = NotionTaskRepository(self.notion_client)
        return self._task_repo

    @property
    def workspace_repo(self):
        if "workspace_repo" in self._overrides:
            return self._overrides["workspace_repo"]
        if self._workspace_repo is None:
            from app.repositories.workspace_repository import NotionWorkspaceRepository
            self._workspace_repo = NotionWorkspaceRepository(self.notion_client)
        return self._workspace_repo

    @property
    def finance_repo(self):
        if "finance_repo" in self._overrides:
            return self._overrides["finance_repo"]
        if self._finance_repo is None:
            from app.repositories.finance_repository import SQLiteFinanceRepository
            self._finance_repo = SQLiteFinanceRepository()
        return self._finance_repo

    @property
    def event_bus(self):
        if "event_bus" in self._overrides:
            return self._overrides["event_bus"]
        return event_bus

    @property
    def state_store(self):
        if "state_store" in self._overrides:
            return self._overrides["state_store"]
        return self.conversation_memory._store

    def override(self, service_name: str, instance: Any) -> None:
        """Inject a mock/fake service for testing."""
        self._overrides[service_name] = instance

    def reset_overrides(self) -> None:
        """Clear all testing overrides."""
        self._overrides.clear()


# Global Singleton Container instance
container = AppContainer()
