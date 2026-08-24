"""MCP tool for describing one knowledge entity."""

from __future__ import annotations

from typing import Any


def register(server: Any, index: Any, annotations: Any, call_index: Any) -> None:
    @server.tool(
        name="knowledge_describe_entity",
        title="Describe Knowledge Entity",
        annotations=annotations,
    )
    def knowledge_describe_entity(entity_id: str) -> dict[str, Any]:
        """Describe an entity with automatic, manual, and relation context."""
        return call_index(index.describe_entity, entity_id)
