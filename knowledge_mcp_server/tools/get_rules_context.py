"""MCP tool for loading one exact generated rule context."""

from __future__ import annotations

from typing import Any


def register(server: Any, index: Any, annotations: Any, call_index: Any) -> None:
    @server.tool(
        name="knowledge_get_rules_context",
        title="Get MCP Rules Context",
        annotations=annotations,
    )
    def knowledge_get_rules_context(scope_id: str) -> dict[str, Any]:
        """Return the curated operational context for one exact scope."""
        return call_index(index.get_rules_context, scope_id)
