# Security Policy

SQLite Schema Lens reads local database files and prints schema metadata. When `--include-row-counts` is used, it also counts rows per table. It does not export table data.

Database names, table names, column names, view SQL, trigger SQL, and index names may still reveal sensitive business information. Review generated reports before sharing them publicly.

## Reporting a Vulnerability

Please open a private security advisory or contact the maintainers directly if you find a way for the tool to expose table data unexpectedly.

