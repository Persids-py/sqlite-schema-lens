from __future__ import annotations

import json

from .diff import SchemaDiff
from .models import DatabaseSchema, Table


def render_schema(schema: DatabaseSchema, output_format: str) -> str:
    if output_format == "json":
        return json.dumps(schema.to_dict(), indent=2, ensure_ascii=False) + "\n"
    if output_format == "mermaid":
        return render_mermaid(schema)
    return render_markdown(schema)


def render_diff(diff: SchemaDiff, output_format: str) -> str:
    if output_format == "json":
        return json.dumps(diff.to_dict(), indent=2, ensure_ascii=False) + "\n"
    return render_diff_markdown(diff)


def render_markdown(schema: DatabaseSchema) -> str:
    lines = [
        "# SQLite Schema Report",
        "",
        f"- Database: `{schema.database}`",
        f"- SQLite version: `{schema.sqlite_version}`",
        f"- Page count: {schema.page_count}",
        f"- Page size: {schema.page_size}",
        f"- Tables: {len(schema.tables)}",
        f"- Views: {len(schema.views)}",
        f"- Triggers: {len(schema.triggers)}",
        "",
    ]

    for table in schema.tables:
        lines.extend(_render_table(table))

    if schema.views:
        lines.extend(["## Views", ""])
        for view in schema.views:
            lines.extend([f"### View: {view.name}", "", "```sql", view.sql.strip(), "```", ""])

    if schema.triggers:
        lines.extend(["## Triggers", ""])
        for trigger in schema.triggers:
            lines.extend(
                [
                    f"### Trigger: {trigger.name}",
                    "",
                    f"- Table: `{trigger.table}`",
                    "",
                    "```sql",
                    trigger.sql.strip(),
                    "```",
                    "",
                ]
            )

    return "\n".join(lines).rstrip() + "\n"


def render_mermaid(schema: DatabaseSchema) -> str:
    lines = ["erDiagram"]
    for table in schema.tables:
        lines.append(f"  {table.name} {{")
        for column in table.columns:
            column_type = _mermaid_type(column.type)
            pk = " PK" if column.primary_key_position else ""
            nullable = "" if column.nullable else " NOT_NULL"
            lines.append(f"    {column_type} {column.name}{pk}{nullable}")
        lines.append("  }")

    for table in schema.tables:
        for foreign_key in table.foreign_keys:
            lines.append(
                f"  {foreign_key.table} ||--o{{ {table.name} : "
                f"\"{foreign_key.to_column} to {foreign_key.from_column}\""
            )

    return "\n".join(lines) + "\n"


def render_diff_markdown(diff: SchemaDiff) -> str:
    lines = [
        "# SQLite Schema Diff",
        "",
        f"- Left: `{diff.left_database}`",
        f"- Right: `{diff.right_database}`",
        f"- Changed: {'yes' if diff.has_changes else 'no'}",
        "",
    ]
    if not diff.has_changes:
        lines.append("No schema changes detected.")
        return "\n".join(lines).rstrip() + "\n"

    lines.extend(["| Kind | Path | Detail |", "| --- | --- | --- |"])
    for change in diff.changes:
        lines.append(
            f"| `{_escape_table(change.kind)}` | `{_escape_table(change.path)}` | "
            f"{_escape_table(change.detail)} |"
        )
    return "\n".join(lines).rstrip() + "\n"


def _render_table(table: Table) -> list[str]:
    lines = [f"## Table: {table.name}", ""]
    if table.row_count is not None:
        lines.extend([f"- Rows: {table.row_count}", ""])

    lines.extend(
        [
            "| Column | Type | Nullable | Default | Primary Key |",
            "| --- | --- | --- | --- | --- |",
        ]
    )
    for column in table.columns:
        lines.append(
            f"| `{_escape_table(column.name)}` | `{_escape_table(column.type)}` | "
            f"{'yes' if column.nullable else 'no'} | "
            f"{_format_default(column.default)} | "
            f"{column.primary_key_position or ''} |"
        )
    lines.append("")

    if table.foreign_keys:
        lines.extend(["### Foreign Keys", "", "| From | To | On Update | On Delete |", "| --- | --- | --- | --- |"])
        for foreign_key in table.foreign_keys:
            lines.append(
                f"| `{foreign_key.from_column}` | `{foreign_key.table}.{foreign_key.to_column}` | "
                f"{foreign_key.on_update} | {foreign_key.on_delete} |"
            )
        lines.append("")

    if table.indexes:
        lines.extend(["### Indexes", "", "| Name | Unique | Columns | Origin | Partial |", "| --- | --- | --- | --- | --- |"])
        for index in table.indexes:
            columns = ", ".join(column.name for column in index.columns)
            lines.append(
                f"| `{index.name}` | {'yes' if index.unique else 'no'} | "
                f"`{_escape_table(columns)}` | {index.origin} | {'yes' if index.partial else 'no'} |"
            )
        lines.append("")

    return lines


def _format_default(value: str | None) -> str:
    return "" if value is None else f"`{_escape_table(value)}`"


def _escape_table(value: str) -> str:
    return value.replace("|", "\\|")


def _mermaid_type(sqlite_type: str) -> str:
    normalized = sqlite_type.strip().upper() or "TEXT"
    if "INT" in normalized:
        return "int"
    if any(token in normalized for token in ("REAL", "FLOA", "DOUB")):
        return "float"
    if "BLOB" in normalized:
        return "blob"
    if any(token in normalized for token in ("BOOL", "DATE", "TIME")):
        return "string"
    return "string"

