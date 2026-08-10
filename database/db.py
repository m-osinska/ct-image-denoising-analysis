from pathlib import Path
import sqlite3

# ==========================================================
# Database configuration

DATABASE_DIR = Path(__file__).resolve().parent

DATABASE_FILE = DATABASE_DIR / "ct_image_denoising.db"
SCHEMA_FILE = DATABASE_DIR / "schema.sql"

# ==========================================================
# Create database and connection

def create_database() -> None:
    """
    Creates a new SQLite database from the schema file.
    Existing database is replaced.
    """

    if not SCHEMA_FILE.exists():
        raise FileNotFoundError(
            f"Schema file not found: {SCHEMA_FILE}"
        )

    if DATABASE_FILE.exists():
        DATABASE_FILE.unlink()

    schema = SCHEMA_FILE.read_text(encoding="utf-8")

    with sqlite3.connect(DATABASE_FILE) as connection:
        connection.executescript(schema)

    print(
        f"Database created successfully:\n{DATABASE_FILE}"
    )


def get_connection() -> sqlite3.Connection:
    """
    Returns a connection to the SQLite database.
    """

    connection = sqlite3.connect(DATABASE_FILE)
    connection.row_factory = sqlite3.Row

    return connection


if __name__ == "__main__":
    create_database()


