#!/usr/bin/env python3
"""CLI and compatibility facade for the Semantic Knowledge Base MCP server."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from knowledge_build import KnowledgeError
from knowledge_mcp_server import KnowledgeIndex, KnowledgeMcpError, create_mcp_server

__all__ = [
    "KnowledgeIndex",
    "KnowledgeMcpError",
    "build_argument_parser",
    "create_mcp_server",
    "run",
]


def build_argument_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Serve the Semantic Knowledge Base over MCP."
    )
    parser.add_argument("knowledge", type=Path, help="Knowledge Base root directory")
    parser.add_argument(
        "--check",
        action="store_true",
        help="validate and summarize the Knowledge Base without starting MCP",
    )
    return parser


def run(args: argparse.Namespace) -> int:
    index = KnowledgeIndex.load(args.knowledge)
    if args.check:
        print(json.dumps(index.summary(), sort_keys=True))
        return 0
    create_mcp_server(index).run(transport="stdio")
    return 0


def main() -> int:
    parser = build_argument_parser()
    args = parser.parse_args()
    try:
        return run(args)
    except (KnowledgeError, KnowledgeMcpError, OSError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
