"""Base repository contracts and exceptions for Ocean Platform.

Isolates business logic and capability tools from underlying persistence
implementations (Notion API, SQLite, Graph databases, Filesystems).
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class RepositoryError(Exception):
    """Base exception for all repository data access errors."""
    pass


class EntityNotFoundError(RepositoryError):
    """Raised when a requested entity cannot be found."""
    pass


class ValidationRepositoryError(RepositoryError):
    """Raised when repository input parameters fail data invariants."""
    pass
