"""Inspect and compare SQLite database schemas."""

from .diff import SchemaDiff, diff_schemas
from .inspector import inspect_database
from .models import DatabaseSchema

__all__ = ["DatabaseSchema", "SchemaDiff", "diff_schemas", "inspect_database"]
__version__ = "0.1.0"

