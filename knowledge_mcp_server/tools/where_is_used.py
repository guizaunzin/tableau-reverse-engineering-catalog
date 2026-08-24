"""MCP tool for finding direct knowledge consumers."""

from __future__ import annotations

from typing import Any


def register(server: Any, index: Any, annotations: Any, call_index: Any) -> None:
    @server.tool(
        name="knowledge_where_is_used",
        title="Find Direct Knowledge Consumers",
        annotations=annotations,
    )
    def knowledge_where_is_used(entity_id: str) -> dict[str, Any]:
        """List direct entities and relation types that use an entity."""
        return call_index(index.where_is_used, entity_id)
