"""MCP tool for finding manually curated business rules."""

from __future__ import annotations

from typing import Any


def register(server: Any, index: Any, annotations: Any, call_index: Any) -> None:
    @server.tool(
        name="knowledge_find_business_rules",
        title="Find Knowledge Business Rules",
        annotations=annotations,
    )
    def knowledge_find_business_rules(
        query: str,
        workbook: str | None = None,
        offset: int = 0,
        limit: int = 10,
    ) -> dict[str, Any]:
        """Search manually authored business rules and their human context."""
        return call_index(
            index.find_business_rules,
            query,
            workbook=workbook,
            offset=offset,
            limit=limit,
        )
