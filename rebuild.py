import sqlite3
from pathlib import Path

from migrate import migrate

if __name__ == "__main__":
    Path("database.db").unlink(missing_ok=True)
    conn = sqlite3.connect("database.db")
    migrate(conn)
    conn.close()
