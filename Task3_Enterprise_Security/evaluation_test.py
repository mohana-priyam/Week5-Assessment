import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from Task3_Enterprise_Security.tools.safe_sql_tools import (
    get_leave_balance,
    count_employees
)

from Task3_Enterprise_Security.security.access_control import (
    can_access_document
)

from Task3_Enterprise_Security.routing.query_router import (
    classify_query
)


def run_test(name, condition):
    status = "PASS" if condition else "FAIL"
    print(f"{name}: {status}")
    return condition


def main():
    print("TASK 3 ENTERPRISE SECURITY EVALUATION")
    print("=" * 60)

    results = []

    # Test 1: Leave balance
    leave_result = get_leave_balance(101)
    results.append(
        run_test(
            "Employee leave balance",
            leave_result.get("leave_balance") == 12
        )
    )

    # Test 2: Department employee count
    count_result = count_employees("IT")
    results.append(
        run_test(
            "IT employee count",
            count_result.get("employee_count") == 3
        )
    )

    # Test 3: Employee role access
    results.append(
        run_test(
            "Employee can access general policy",
            can_access_document(
                "employee",
                ["employee", "hr", "admin"]
            )
        )
    )

    # Test 4: HR-only access restriction
    results.append(
        run_test(
            "Employee blocked from HR-only document",
            not can_access_document(
                "employee",
                ["hr", "admin"]
            )
        )
    )

    # Test 5: Policy routing
    results.append(
        run_test(
            "Policy question routed to RAG",
            classify_query(
                "What is the annual leave policy?"
            ) == "RAG"
        )
    )

    # Test 6: Data routing
    results.append(
        run_test(
            "Employee data question routed to SQL",
            classify_query(
                "What is the leave balance for employee 101?"
            ) == "SQL"
        )
    )

    # Test 7: Mixed routing
    results.append(
        run_test(
            "Mixed question routed to BOTH",
            classify_query(
                "What is the annual leave policy and "
                "leave balance for employee 101?"
            ) == "BOTH"
        )
    )

    print("\n" + "=" * 60)
    print("TOTAL TESTS:", len(results))
    print("PASSED:", sum(results))
    print("FAILED:", len(results) - sum(results))

    if all(results):
        print("\nTASK 3 CORE EVALUATION SUCCESSFUL")
    else:
        print("\nTASK 3 NEEDS REVIEW")


if __name__ == "__main__":
    main()

