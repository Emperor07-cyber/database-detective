# Database Detective

An MCP (Model Context Protocol) server that lets AI assistants investigate a
PostgreSQL database through structured, read-only tools.

## Tools

| Tool | Description |
|------|-------------|
| `list_tables` | List tables in a schema with estimated row counts |
| `describe_table` | Columns, primary key, foreign keys and indexes for a table |
| `inspect_foreign_keys` | Inspect foreign-key relationships |
| `inspect_indexes` | List indexes in a schema or for a table |
| `explain_query` | PostgreSQL execution plan for a SQL query |
| `find_slow_queries` | Slow-query statistics from `pg_stat_statements` |

## Security

- All connections are opened with `default_transaction_read_only=on`.
- User-supplied SQL is validated: only single, read-only statements are allowed.
- Destructive keywords (`DROP`, `DELETE`, `UPDATE`, ...) are rejected.

## Setup

```bash
cp .env.example .env
# edit .env with your database credentials
uv sync
```

Run the server (stdio transport):

```bash
uv run database-detective
```

## MCP client configuration

```json
{
  "mcpServers": {
    "database-detective": {
      "command": "uv",
      "args": ["--directory", "/path/to/database-detective", "run", "database-detective"],
      "env": {
        "DATABASE_URL": "postgresql://user:pass@localhost:5432/db"
      }
    }
  }
}
```

## Docker

```bash
docker compose up -d db
docker compose run --rm detective
```

## Development

```bash
uv sync --group dev
uv run pytest
```

## License

MIT
