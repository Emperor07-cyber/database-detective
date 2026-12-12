"""Database Detective MCP server."""

import asyncio

from mcp.server.mcpserver import MCPServer

from .tools.schema import list_tables, describe_table
from .tools.relationships import inspect_foreign_keys
from .tools.performance import explain_query, find_slow_queries
from .tools.indexes import inspect_indexes

mcp = MCPServer(
    "database-detective",
    instructions=(
        "Database Detective lets you investigate a PostgreSQL database. "
        "All access is read-only. Use the tools to inspect schemas, "
        "relationships, indexes and query plans."
    ),
)

mcp.tool()(list_tables)
mcp.tool()(describe_table)
mcp.tool()(inspect_foreign_keys)
mcp.tool()(explain_query)
mcp.tool()(find_slow_queries)
mcp.tool()(inspect_indexes)


def main() -> None:
    """Run the MCP server over stdio."""
    asyncio.run(mcp.run_stdio_async())


if __name__ == "__main__":
    main()
