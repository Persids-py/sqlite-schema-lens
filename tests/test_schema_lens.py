from __future__ import annotations

import json
import sqlite3
import tempfile
import unittest
from pathlib import Path

from sqlite_schema_lens.diff import diff_schemas
from sqlite_schema_lens.inspector import inspect_database
from sqlite_schema_lens.renderers import render_diff, render_schema


class SchemaLensTests(unittest.TestCase):
    def test_inspect_database_reads_tables_columns_indexes_and_foreign_keys(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            database = Path(directory) / "blog.sqlite"
            _create_blog_database(database)

            schema = inspect_database(database, include_row_counts=True)

            self.assertEqual(len(schema.tables), 2)
            posts = next(table for table in schema.tables if table.name == "posts")
            self.assertEqual(posts.row_count, 1)
            self.assertIn("author_id", [column.name for column in posts.columns])
            self.assertEqual(posts.foreign_keys[0].table, "authors")
            self.assertEqual(posts.indexes[0].name, "idx_posts_author_id")
            self.assertEqual(schema.views[0].name, "published_posts")
            self.assertEqual(schema.triggers[0].name, "posts_title_not_empty")

    def test_render_schema_as_json_is_machine_readable(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            database = Path(directory) / "blog.sqlite"
            _create_blog_database(database)
            schema = inspect_database(database)

            payload = json.loads(render_schema(schema, "json"))

            self.assertEqual(payload["tables"][0]["name"], "authors")

    def test_render_schema_as_markdown_contains_table_details(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            database = Path(directory) / "blog.sqlite"
            _create_blog_database(database)
            schema = inspect_database(database)

            markdown = render_schema(schema, "markdown")

            self.assertIn("# SQLite Schema Report", markdown)
            self.assertIn("## Table: posts", markdown)
            self.assertIn("### Foreign Keys", markdown)

    def test_render_schema_as_mermaid_contains_relationship(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            database = Path(directory) / "blog.sqlite"
            _create_blog_database(database)
            schema = inspect_database(database)

            mermaid = render_schema(schema, "mermaid")

            self.assertIn("erDiagram", mermaid)
            self.assertIn("authors ||--o{ posts", mermaid)

    def test_diff_schemas_reports_added_column(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            left = Path(directory) / "left.sqlite"
            right = Path(directory) / "right.sqlite"
            _create_blog_database(left)
            _create_blog_database(right)
            _execute(right, "alter table posts add column slug text")

            schema_diff = diff_schemas(inspect_database(left), inspect_database(right))

            self.assertTrue(schema_diff.has_changes)
            self.assertEqual(schema_diff.changes[0].kind, "added_column")
            self.assertIn("slug", render_diff(schema_diff, "markdown"))

    def test_diff_json_is_machine_readable(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            left = Path(directory) / "left.sqlite"
            right = Path(directory) / "right.sqlite"
            _create_blog_database(left)
            _create_blog_database(right)
            _execute(right, "create table tags (id integer primary key, name text not null)")

            payload = json.loads(render_diff(diff_schemas(inspect_database(left), inspect_database(right)), "json"))

            self.assertTrue(payload["changed"])
            self.assertEqual(payload["changes"][0]["kind"], "added_table")


def _create_blog_database(path: Path) -> None:
    script = """
    create table authors (
      id integer primary key,
      name text not null,
      email text not null unique
    );

    create table posts (
      id integer primary key,
      author_id integer not null references authors(id) on delete cascade,
      title text not null,
      body text not null,
      published_at text
    );

    create index idx_posts_author_id on posts(author_id);

    create view published_posts as
    select posts.id, posts.title, authors.name as author_name
    from posts
    join authors on authors.id = posts.author_id
    where posts.published_at is not null;

    create trigger posts_title_not_empty
    before insert on posts
    for each row
    when length(trim(new.title)) = 0
    begin
      select raise(abort, 'post title cannot be empty');
    end;

    insert into authors (name, email) values ('Ada Lovelace', 'ada@example.com');
    insert into posts (author_id, title, body, published_at)
    values (1, 'Notes', 'Body', '1843-01-01');
    """
    connection = sqlite3.connect(path)
    try:
        connection.executescript(script)
        connection.commit()
    finally:
        connection.close()


def _execute(path: Path, sql: str) -> None:
    connection = sqlite3.connect(path)
    try:
        connection.execute(sql)
        connection.commit()
    finally:
        connection.close()


if __name__ == "__main__":
    unittest.main()

