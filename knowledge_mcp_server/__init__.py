"""Modular Semantic Knowledge Base MCP server."""

from .index import KnowledgeIndex, KnowledgeMcpError
from .server import create_mcp_server

__all__ = ["KnowledgeIndex", "KnowledgeMcpError", "create_mcp_server"]
