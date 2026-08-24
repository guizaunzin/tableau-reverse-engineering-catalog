"""MCP tool for tracing upstream dependencies."""

from __future__ import annotations

from typing import Any


def register(server: Any, index: Any, annotations: Any, call_index: Any) -> None:
    @server.tool(
        name="knowledge_show_dependencies",
        title="Show Knowledge Dependencies",
        annotations=annotations,
    )
    def knowledge_show_dependencies(
        entity_id: str, max_depth: int = 3
    ) -> dict[str, Any]:
        """Trace bounded upstream dependencies for an entity."""
        return call_index(index.show_dependencies, entity_id, max_depth=max_depth)
