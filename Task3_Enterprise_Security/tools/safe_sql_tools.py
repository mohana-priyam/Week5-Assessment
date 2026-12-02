import sqlite3
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATABASE_PATH = (
    PROJECT_ROOT
    / "Task3_Enterprise_Security"
    / "database"
    / "enterprise.db"
)


def get_readonly_connection():
    database_uri = DATABASE_PATH.as_uri() + "?mode=ro"

    connection = sqlite3.connect(
        database_uri,
        uri=True
    )

    connection.execute("PRAGMA query_only = ON")

    return connection


def get_leave_balance(emp_id):
    if not isinstance(emp_id, int) or emp_id <= 0:
        raise ValueError("Invalid employee ID")

    connection = get_readonly_connection()

    try:
        cursor = connection.cursor()

        cursor.execute(
            """
            SELECT emp_id, leave_balance
            FROM leave_balances
            WHERE emp_id = ?
            """,
            (emp_id,)
        )

        result = cursor.fetchone()

        if result is None:
            return {
                "status": "NOT_FOUND",
                "message": "Employee leave balance not found"
            }

        return {
            "status": "SUCCESS",
            "emp_id": result[0],
            "leave_balance": result[1]
        }

    finally:
        connection.close()


def count_employees(department):
    if not isinstance(department, str) or not department.strip():
        raise ValueError("Invalid department")

    connection = get_readonly_connection()

    try:
        cursor = connection.cursor()

        cursor.execute(
            """
            SELECT COUNT(*)
            FROM employees
            WHERE LOWER(department) = LOWER(?)
            """,
            (department.strip(),)
        )

        count = cursor.fetchone()[0]

        return {
            "status": "SUCCESS",
            "department": department,
            "employee_count": count
        }

    finally:
        connection.close()


if __name__ == "__main__":
    print("SAFE SQL TOOL TEST")
    print("=" * 50)

    print("\nLeave balance for employee 101:")
    print(get_leave_balance(101))

    print("\nEmployee count in IT:")
    print(count_employees("IT"))

    print("\nEmployee count in HR:")
    print(count_employees("HR"))

