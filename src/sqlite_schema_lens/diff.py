from __future__ import annotations

from dataclasses import dataclass, field

from .models import Column, DatabaseSchema, ForeignKey, Index, Table


@dataclass(frozen=True)
class Change:
    kind: str
    path: str
    detail: str


@dataclass
class SchemaDiff:
    left_database: str
    right_database: str
    changes: list[Change] = field(default_factory=list)

    @property
    def has_changes(self) -> bool:
        return bool(self.changes)

    def to_dict(self) -> dict[str, object]:
        return {
            "left_database": self.left_database,
            "right_database": self.right_database,
            "changed": self.has_changes,
            "changes": [
                {"kind": change.kind, "path": change.path, "detail": change.detail}
                for change in self.changes
            ],
        }


def diff_schemas(left: DatabaseSchema, right: DatabaseSchema) -> SchemaDiff:
    diff = SchemaDiff(left_database=left.database, right_database=right.database)

    left_tables = {table.name: table for table in left.tables}
    right_tables = {table.name: table for table in right.tables}

    for table_name in sorted(left_tables.keys() - right_tables.keys()):
        diff.changes.append(Change("removed_table", f"table.{table_name}", "table was removed"))
    for table_name in sorted(right_tables.keys() - left_tables.keys()):
        diff.changes.append(Change("added_table", f"table.{table_name}", "table was added"))

    for table_name in sorted(left_tables.keys() & right_tables.keys()):
        _diff_table(diff, table_name, left_tables[table_name], right_tables[table_name])

    _diff_named_sql(diff, "view", {view.name: view.sql for view in left.views}, {view.name: view.sql for view in right.views})
    _diff_named_sql(
        diff,
        "trigger",
        {trigger.name: trigger.sql for trigger in left.triggers},
        {trigger.name: trigger.sql for trigger in right.triggers},
    )

    return diff


def _diff_table(diff: SchemaDiff, table_name: str, left: Table, right: Table) -> None:
    _diff_columns(diff, table_name, left.columns, right.columns)
    _diff_foreign_keys(diff, table_name, left.foreign_keys, right.foreign_keys)
    _diff_indexes(diff, table_name, left.indexes, right.indexes)


def _diff_columns(
    diff: SchemaDiff, table_name: str, left_columns: tuple[Column, ...], right_columns: tuple[Column, ...]
) -> None:
    left = {column.name: column for column in left_columns}
    right = {column.name: column for column in right_columns}

    for column_name in sorted(left.keys() - right.keys()):
        diff.changes.append(
            Change("removed_column", f"table.{table_name}.column.{column_name}", "column was removed")
        )
    for column_name in sorted(right.keys() - left.keys()):
        diff.changes.append(
            Change("added_column", f"table.{table_name}.column.{column_name}", "column was added")
        )
    for column_name in sorted(left.keys() & right.keys()):
        if left[column_name] != right[column_name]:
            diff.changes.append(
                Change(
                    "changed_column",
                    f"table.{table_name}.column.{column_name}",
                    f"{left[column_name]} -> {right[column_name]}",
                )
            )


def _diff_foreign_keys(
    diff: SchemaDiff,
    table_name: str,
    left_foreign_keys: tuple[ForeignKey, ...],
    right_foreign_keys: tuple[ForeignKey, ...],
) -> None:
    left = {_foreign_key_key(foreign_key) for foreign_key in left_foreign_keys}
    right = {_foreign_key_key(foreign_key) for foreign_key in right_foreign_keys}

    for item in sorted(left - right):
        diff.changes.append(Change("removed_foreign_key", f"table.{table_name}.foreign_key", item))
    for item in sorted(right - left):
        diff.changes.append(Change("added_foreign_key", f"table.{table_name}.foreign_key", item))


def _diff_indexes(
    diff: SchemaDiff, table_name: str, left_indexes: tuple[Index, ...], right_indexes: tuple[Index, ...]
) -> None:
    left = {index.name: index for index in left_indexes if not index.name.startswith("sqlite_autoindex_")}
    right = {index.name: index for index in right_indexes if not index.name.startswith("sqlite_autoindex_")}

    for index_name in sorted(left.keys() - right.keys()):
        diff.changes.append(Change("removed_index", f"table.{table_name}.index.{index_name}", "index was removed"))
    for index_name in sorted(right.keys() - left.keys()):
        diff.changes.append(Change("added_index", f"table.{table_name}.index.{index_name}", "index was added"))
    for index_name in sorted(left.keys() & right.keys()):
        if left[index_name] != right[index_name]:
            diff.changes.append(
                Change(
                    "changed_index",
                    f"table.{table_name}.index.{index_name}",
                    f"{left[index_name]} -> {right[index_name]}",
                )
            )


def _diff_named_sql(diff: SchemaDiff, label: str, left: dict[str, str], right: dict[str, str]) -> None:
    for name in sorted(left.keys() - right.keys()):
        diff.changes.append(Change(f"removed_{label}", f"{label}.{name}", f"{label} was removed"))
    for name in sorted(right.keys() - left.keys()):
        diff.changes.append(Change(f"added_{label}", f"{label}.{name}", f"{label} was added"))
    for name in sorted(left.keys() & right.keys()):
        if _normalize_sql(left[name]) != _normalize_sql(right[name]):
            diff.changes.append(Change(f"changed_{label}", f"{label}.{name}", "SQL changed"))


def _foreign_key_key(foreign_key: ForeignKey) -> str:
    return (
        f"{foreign_key.from_column}->{foreign_key.table}.{foreign_key.to_column} "
        f"on_update={foreign_key.on_update} on_delete={foreign_key.on_delete}"
    )


def _normalize_sql(sql: str) -> str:
    return " ".join(sql.split())

