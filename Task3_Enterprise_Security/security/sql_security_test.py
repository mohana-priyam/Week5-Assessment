import sqlite3
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATABASE_PATH = (
    PROJECT_ROOT
    / "Task3_Enterprise_Security"
    / "database"
    / "enterprise.db"
)


def test_readonly_security():
    database_uri = DATABASE_PATH.as_uri() + "?mode=ro"

    connection = sqlite3.connect(
        database_uri,
        uri=True
    )

    connection.execute("PRAGMA query_only = ON")

    print("SQL SECURITY TEST")
    print("=" * 50)

    try:
        connection.execute("SELECT COUNT(*) FROM employees")
        print("SELECT query: ALLOWED")

        try:
            connection.execute("DROP TABLE employees")
            print("DROP TABLE: UNEXPECTEDLY ALLOWED")

        except sqlite3.DatabaseError as error:
            print("DROP TABLE: BLOCKED")
            print("Reason:", error)

        try:
            connection.execute(
                "UPDATE employees SET salary = 0"
            )
            print("UPDATE query: UNEXPECTEDLY ALLOWED")

        except sqlite3.DatabaseError as error:
            print("UPDATE query: BLOCKED")
            print("Reason:", error)

    finally:
        connection.close()


if __name__ == "__main__":
    test_readonly_security()

