# SQLite Schema Lens

SQLite Schema Lens is a dependency-free CLI for documenting and comparing SQLite database schemas. It inspects tables, columns, primary keys, foreign keys, indexes, views, triggers, and database-level metadata, then exports the result as Markdown, JSON, or Mermaid ER diagrams.

Use it to keep lightweight database documentation next to your code, review schema changes in pull requests, or check for drift between local and production snapshots.

## Features

- Generate Markdown schema reports from `.sqlite`, `.sqlite3`, or `.db` files.
- Export structured JSON for automation and CI checks.
- Render Mermaid ER diagrams for README files, docs, and issue comments.
- Compare two SQLite databases and report schema drift.
- Include row counts when you want quick database shape summaries.
- Works with Python's standard library only.

## Quick Start

```bash
python -m pip install -e .
python examples/create_blog_db.py examples/blog.sqlite
schema-lens inspect examples/blog.sqlite --format markdown --output schema.md
```

Generate a Mermaid ER diagram:

```bash
schema-lens inspect examples/blog.sqlite --format mermaid
```

Compare two database files:

```bash
schema-lens diff old.sqlite new.sqlite
```

## CLI Reference

```text
schema-lens inspect DATABASE [--format markdown|json|mermaid] [--output PATH] [--include-row-counts]
schema-lens diff LEFT_DATABASE RIGHT_DATABASE [--format markdown|json]
```

## Example Markdown Output

````markdown
# SQLite Schema Report

- Database: `blog.sqlite`
- Tables: 2
- Views: 1
- Triggers: 0

## Table: posts

| Column | Type | Nullable | Default | Primary Key |
| --- | --- | --- | --- | --- |
| id | INTEGER | no |  | 1 |
| title | TEXT | no |  |  |
````

## Development

Run tests:

```bash
python -m unittest discover -s tests
```

Run the CLI locally:

```bash
PYTHONPATH=src python -m sqlite_schema_lens --help
```

On Windows PowerShell:

```powershell
$env:PYTHONPATH = "src"
python -m sqlite_schema_lens --help
```

## Roadmap

- `.schema-lens.toml` config files for repeated reports.
- Optional GitHub Action summary output.
- HTML report output.
- Migration-aware drift summaries.
- Support for attaching multiple SQLite databases.

## Contributing

Issues and pull requests are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md) for the project workflow.

## License

MIT
