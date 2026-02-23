from pathlib import Path
from database import get_connection

SCHEMA_FILE = Path(__file__).parent / "schema.sql"


def init_db():
    sql = SCHEMA_FILE.read_text()
    with get_connection() as conn:
        conn.executescript(sql)
    print("Database initialised.")


if __name__ == "__main__":
    init_db()
