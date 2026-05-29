from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any


@dataclass(frozen=True)
class Column:
    name: str
    type: str
    nullable: bool
    default: str | None
    primary_key_position: int


@dataclass(frozen=True)
class ForeignKey:
    id: int
    sequence: int
    table: str
    from_column: str
    to_column: str
    on_update: str
    on_delete: str
    match: str


@dataclass(frozen=True)
class IndexColumn:
    sequence: int
    name: str


@dataclass(frozen=True)
class Index:
    name: str
    unique: bool
    origin: str
    partial: bool
    columns: tuple[IndexColumn, ...] = ()


@dataclass(frozen=True)
class Table:
    name: str
    columns: tuple[Column, ...]
    foreign_keys: tuple[ForeignKey, ...] = ()
    indexes: tuple[Index, ...] = ()
    row_count: int | None = None
    sql: str | None = None


@dataclass(frozen=True)
class View:
    name: str
    sql: str


@dataclass(frozen=True)
class Trigger:
    name: str
    table: str
    sql: str


@dataclass(frozen=True)
class DatabaseSchema:
    database: str
    sqlite_version: str
    page_count: int
    page_size: int
    tables: tuple[Table, ...] = field(default_factory=tuple)
    views: tuple[View, ...] = field(default_factory=tuple)
    triggers: tuple[Trigger, ...] = field(default_factory=tuple)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

