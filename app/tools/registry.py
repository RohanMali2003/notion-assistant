"""Capability Tool Registry and Execution Engine for Ocean Platform.

Provides a unified registry for atomic capabilities, automatic Gemini function
declaration schema generation, and safe execution boundaries.
"""

import inspect
import logging
from typing import Any, Callable, Dict, List, Optional
from pydantic import BaseModel

from app.core.event_bus import EventBus
from app.core.logging import get_logger

logger = get_logger("ocean.tools.registry")


class CapabilityResult(BaseModel):
    """Standardized result returned by capability executions."""
    success: bool
    data: Any = None
    error: Optional[str] = None
    event_emitted: Optional[str] = None


class CapabilityMetadata:
    """Descriptor for a registered atomic capability."""
    def __init__(
        self,
        name: str,
        group: str,
        description: str,
        fn: Callable[..., Any],
        parameters_schema: Dict[str, Any],
    ):
        self.name = name
        self.group = group
        self.description = description
        self.fn = fn
        self.parameters_schema = parameters_schema


class CapabilityRegistry:
    """Registry managing capability tools and their schema declarations."""

    def __init__(self, event_bus: Optional[EventBus] = None):
        self._capabilities: Dict[str, CapabilityMetadata] = {}
        self._groups: Dict[str, List[str]] = {}
        self.event_bus = event_bus

    def register(
        self,
        name: str,
        group: str,
        description: str,
        parameters_schema: Optional[Dict[str, Any]] = None,
    ):
        """Decorator to register a function as an atomic capability."""
        def decorator(func: Callable[..., Any]):
            schema = parameters_schema or self._generate_schema_from_func(func)
            meta = CapabilityMetadata(
                name=name,
                group=group,
                description=description,
                fn=func,
                parameters_schema=schema,
            )
            self._capabilities[name] = meta
            if group not in self._groups:
                self._groups[group] = []
            if name not in self._groups[group]:
                self._groups[group].append(name)
            return func
        return decorator

    def _generate_schema_from_func(self, func: Callable[..., Any]) -> Dict[str, Any]:
        """Generate JSON schema parameters from python type annotations."""
        sig = inspect.signature(func)
        properties: Dict[str, Any] = {}
        required: List[str] = []

        type_map = {
            str: "string",
            int: "integer",
            float: "number",
            bool: "boolean",
            list: "array",
            dict: "object",
        }

        for param_name, param in sig.parameters.items():
            if param_name in ("self", "repository", "event_bus", "context"):
                continue
            
            p_type = param.annotation
            type_str = "string"
            if p_type in type_map:
                type_str = type_map[p_type]
            
            properties[param_name] = {
                "type": type_str,
                "description": f"Parameter {param_name}",
            }
            if param.default == inspect.Parameter.empty:
                required.append(param_name)

        return {
            "type": "OBJECT",
            "properties": properties,
            "required": required,
        }

    def get_capability(self, name: str) -> Optional[CapabilityMetadata]:
        """Retrieve capability metadata by name."""
        return self._capabilities.get(name)

    def list_groups(self) -> List[str]:
        """List all registered capability groups."""
        return list(self._groups.keys())

    def get_group_capabilities(self, group: str) -> List[CapabilityMetadata]:
        """List all capabilities in a group."""
        names = self._groups.get(group, [])
        return [self._capabilities[n] for n in names if n in self._capabilities]

    def export_gemini_tool_declarations(self, groups: Optional[List[str]] = None) -> List[Dict[str, Any]]:
        """Export function declarations formatted for Google Gemini API."""
        declarations = []
        target_names = []
        if groups:
            for g in groups:
                target_names.extend(self._groups.get(g, []))
        else:
            target_names = list(self._capabilities.keys())

        for name in target_names:
            meta = self._capabilities.get(name)
            if not meta:
                continue
            declarations.append({
                "name": meta.name,
                "description": meta.description,
                "parameters": meta.parameters_schema,
            })
        return declarations

    def execute(self, name: str, **kwargs: Any) -> CapabilityResult:
        """Execute a capability with validation and error containment."""
        meta = self.get_capability(name)
        if not meta:
            return CapabilityResult(success=False, error=f"Unknown capability: {name}")

        try:
            result_data = meta.fn(**kwargs)
            return CapabilityResult(success=True, data=result_data)
        except Exception as exc:
            logger.error("Error executing capability %s: %s", name, exc, exc_info=True)
            return CapabilityResult(success=False, error=str(exc))


capability_registry = CapabilityRegistry()
