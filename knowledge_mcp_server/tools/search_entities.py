"""MCP tool for searching knowledge entities."""

from __future__ import annotations

from typing import Any


def register(server: Any, index: Any, annotations: Any, call_index: Any) -> None:
    @server.tool(
        name="knowledge_search_entities",
        title="Search Knowledge Entities",
        annotations=annotations,
    )
    def knowledge_search_entities(
        query: str,
        entity_type: str = "all",
        workbook: str | None = None,
        offset: int = 0,
        limit: int = 10,
    ) -> dict[str, Any]:
        """Search entities by text, type, and workbook.

        Do not choose arbitrarily when ambiguous is true.
        """
        return call_index(
            index.search_entities,
            query,
            entity_type=entity_type,
            workbook=workbook,
            offset=offset,
            limit=limit,
        )
