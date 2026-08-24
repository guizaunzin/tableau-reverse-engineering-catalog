"""MCP tool for listing generated rule-context scopes."""

from __future__ import annotations

from typing import Any


def register(server: Any, index: Any, annotations: Any, call_index: Any) -> None:
    @server.tool(
        name="knowledge_list_rule_scopes",
        title="List MCP Rule Scopes",
        annotations=annotations,
    )
    def knowledge_list_rule_scopes(
        workbook: str | None = None,
    ) -> dict[str, Any]:
        """List generated dashboard and workbook rule contexts."""
        return call_index(index.list_rule_scopes, workbook=workbook)
