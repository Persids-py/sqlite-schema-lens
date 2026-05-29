from __future__ import annotations

import sqlite3
from pathlib import Path

from .models import Column, DatabaseSchema, ForeignKey, Index, IndexColumn, Table, Trigger, View


def inspect_database(path: str | Path, *, include_row_counts: bool = False) -> DatabaseSchema:
    db_path = Path(path)
    if not db_path.exists():
        raise FileNotFoundError(f"database does not exist: {db_path}")
    if not db_path.is_file():
        raise ValueError(f"database path is not a file: {db_path}")

    connection = sqlite3.connect(f"file:{db_path.resolve().as_posix()}?mode=ro", uri=True)
    connection.row_factory = sqlite3.Row
    try:
        return DatabaseSchema(
            database=str(db_path),
            sqlite_version=_scalar(connection, "select sqlite_version()"),
            page_count=int(_scalar(connection, "pragma page_count")),
            page_size=int(_scalar(connection, "pragma page_size")),
            tables=tuple(_inspect_tables(connection, include_row_counts=include_row_counts)),
            views=tuple(_inspect_views(connection)),
            triggers=tuple(_inspect_triggers(connection)),
        )
    finally:
        connection.close()


def _inspect_tables(connection: sqlite3.Connection, *, include_row_counts: bool) -> list[Table]:
    rows = connection.execute(
        """
        select name, sql
        from sqlite_schema
        where type = 'table'
          and name not like 'sqlite_%'
        order by name
        """
    ).fetchall()

    tables: list[Table] = []
    for row in rows:
        name = row["name"]
        tables.append(
            Table(
                name=name,
                columns=tuple(_inspect_columns(connection, name)),
                foreign_keys=tuple(_inspect_foreign_keys(connection, name)),
                indexes=tuple(_inspect_indexes(connection, name)),
                row_count=_row_count(connection, name) if include_row_counts else None,
                sql=row["sql"],
            )
        )
    return tables


def _inspect_columns(connection: sqlite3.Connection, table: str) -> list[Column]:
    rows = connection.execute(f"pragma table_info({_quote_identifier(table)})").fetchall()
    return [
        Column(
            name=row["name"],
            type=row["type"] or "",
            nullable=not bool(row["notnull"]),
            default=row["dflt_value"],
            primary_key_position=int(row["pk"]),
        )
        for row in rows
    ]


def _inspect_foreign_keys(connection: sqlite3.Connection, table: str) -> list[ForeignKey]:
    rows = connection.execute(f"pragma foreign_key_list({_quote_identifier(table)})").fetchall()
    return [
        ForeignKey(
            id=int(row["id"]),
            sequence=int(row["seq"]),
            table=row["table"],
            from_column=row["from"],
            to_column=row["to"],
            on_update=row["on_update"],
            on_delete=row["on_delete"],
            match=row["match"],
        )
        for row in rows
    ]


def _inspect_indexes(connection: sqlite3.Connection, table: str) -> list[Index]:
    rows = connection.execute(f"pragma index_list({_quote_identifier(table)})").fetchall()
    indexes: list[Index] = []
    for row in rows:
        index_name = row["name"]
        index_columns = connection.execute(
            f"pragma index_info({_quote_identifier(index_name)})"
        ).fetchall()
        indexes.append(
            Index(
                name=index_name,
                unique=bool(row["unique"]),
                origin=row["origin"],
                partial=bool(row["partial"]),
                columns=tuple(
                    IndexColumn(sequence=int(column["seqno"]), name=column["name"])
                    for column in index_columns
                    if column["name"] is not None
                ),
            )
        )
    return sorted(indexes, key=lambda index: index.name)


def _inspect_views(connection: sqlite3.Connection) -> list[View]:
    rows = connection.execute(
        """
        select name, sql
        from sqlite_schema
        where type = 'view'
        order by name
        """
    ).fetchall()
    return [View(name=row["name"], sql=row["sql"] or "") for row in rows]


def _inspect_triggers(connection: sqlite3.Connection) -> list[Trigger]:
    rows = connection.execute(
        """
        select name, tbl_name, sql
        from sqlite_schema
        where type = 'trigger'
        order by name
        """
    ).fetchall()
    return [Trigger(name=row["name"], table=row["tbl_name"], sql=row["sql"] or "") for row in rows]


def _row_count(connection: sqlite3.Connection, table: str) -> int:
    return int(_scalar(connection, f"select count(*) from {_quote_identifier(table)}"))


def _scalar(connection: sqlite3.Connection, sql: str) -> object:
    return connection.execute(sql).fetchone()[0]


def _quote_identifier(identifier: str) -> str:
    return '"' + identifier.replace('"', '""') + '"'
