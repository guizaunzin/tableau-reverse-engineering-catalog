"""MCP tool for downstream impact analysis."""

from __future__ import annotations

from typing import Any


def register(server: Any, index: Any, annotations: Any, call_index: Any) -> None:
    @server.tool(
        name="knowledge_analyze_impact",
        title="Analyze Knowledge Impact",
        annotations=annotations,
    )
    def knowledge_analyze_impact(
        entity_ids: list[str], max_depth: int = 3
    ) -> dict[str, Any]:
        """Trace downstream impact for one or more starting entity IDs."""
        return call_index(index.impact_analysis, entity_ids, max_depth=max_depth)
