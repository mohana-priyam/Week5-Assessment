import sqlite3
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATABASE_DIR = PROJECT_ROOT / "Task3_Enterprise_Security" / "database"
DATABASE_PATH = DATABASE_DIR / "enterprise.db"

DATABASE_DIR.mkdir(parents=True, exist_ok=True)


def create_database():
    connection = sqlite3.connect(DATABASE_PATH)
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS employees (
            emp_id INTEGER PRIMARY KEY,
            employee_name TEXT NOT NULL,
            department TEXT NOT NULL,
            designation TEXT NOT NULL,
            salary INTEGER NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS leave_balances (
            emp_id INTEGER PRIMARY KEY,
            leave_balance INTEGER NOT NULL,
            FOREIGN KEY (emp_id) REFERENCES employees(emp_id)
        )
    """)

    employees = [
        (101, "Arun", "IT", "Developer", 45000),
        (102, "Priya", "HR", "HR Executive", 40000),
        (103, "Karthik", "Finance", "Accountant", 38000),
        (104, "Divya", "IT", "Tester", 42000),
        (105, "Rahul", "Sales", "Sales Executive", 35000),
        (106, "Meena", "HR", "HR Manager", 60000),
        (107, "Vijay", "IT", "Senior Developer", 55000),
        (108, "Nisha", "Finance", "Analyst", 47000)
    ]

    leave_balances = [
        (101, 12),
        (102, 15),
        (103, 8),
        (104, 10),
        (105, 6),
        (106, 18),
        (107, 14),
        (108, 9)
    ]

    cursor.executemany("""
        INSERT OR REPLACE INTO employees
        (emp_id, employee_name, department, designation, salary)
        VALUES (?, ?, ?, ?, ?)
    """, employees)

    cursor.executemany("""
        INSERT OR REPLACE INTO leave_balances
        (emp_id, leave_balance)
        VALUES (?, ?)
    """, leave_balances)

    connection.commit()

    print("ENTERPRISE DATABASE CREATED SUCCESSFULLY")
    print("=" * 50)

    cursor.execute("SELECT COUNT(*) FROM employees")
    print("Employee records:", cursor.fetchone()[0])

    cursor.execute("SELECT COUNT(*) FROM leave_balances")
    print("Leave balance records:", cursor.fetchone()[0])

    connection.close()


if __name__ == "__main__":
    create_database()

