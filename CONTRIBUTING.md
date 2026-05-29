# Contributing

Thanks for helping improve SQLite Schema Lens.

## Local Setup

```bash
python -m pip install -e .
python -m unittest discover -s tests
```

## Pull Request Checklist

- Keep the core CLI dependency-free unless there is a strong reason to change that.
- Add tests for new schema inspection behavior.
- Update the README when command behavior changes.
- Avoid committing private database files.

## Good First Issues

- Add more Markdown formatting options.
- Improve Mermaid output for composite keys.
- Add config file support.
- Add more drift categories to `schema-lens diff`.

