from __future__ import annotations

import sqlite3
import sys
from pathlib import Path


def main() -> int:
    output = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).with_name("blog.sqlite")
    script_path = Path(__file__).with_name("blog.sql")

    if output.exists():
        output.unlink()

    connection = sqlite3.connect(output)
    try:
        connection.executescript(script_path.read_text(encoding="utf-8"))
        connection.commit()
    finally:
        connection.close()

    print(output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

