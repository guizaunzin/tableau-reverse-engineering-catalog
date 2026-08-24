"""Deterministic registration for the Knowledge MCP tools."""

from __future__ import annotations

from typing import Any

from . import (
    analyze_impact,
    describe_entity,
    find_business_rules,
    get_rules_context,
    list_rule_scopes,
    search_entities,
    show_dependencies,
    where_is_used,
)

TOOL_MODULES = (
    search_entities,
    describe_entity,
    where_is_used,
    show_dependencies,
    analyze_impact,
    find_business_rules,
    list_rule_scopes,
    get_rules_context,
)


def register_tools(
    server: Any, index: Any, annotations: Any, call_index: Any
) -> None:
    for module in TOOL_MODULES:
        module.register(server, index, annotations, call_index)
