import re
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))

from Task3_Enterprise_Security.tools.safe_sql_tools import (
    get_leave_balance,
    count_employees
)

from Task3_Enterprise_Security.security.access_control import (
    filter_documents
)

from Task2_Hybrid_Search_Reranking.retrieval.bm25_search import load_chunks

from Task2_Hybrid_Search_Reranking.retrieval.hybrid_search import hybrid_search


POLICY_KEYWORDS = [
    "policy",
    "attendance",
    "leave entitlement",
    "annual leave",
    "work from home",
    "payslip",
    "safety",
    "hazard",
    "approval"
]

DATA_KEYWORDS = [
    "leave balance",
    "employee count",
    "count employees",
    "how many employees",
    "salary",
    "employee id"
]


def classify_query(query):
    query_lower = query.lower()

    has_policy_intent = any(
        keyword in query_lower
        for keyword in POLICY_KEYWORDS
    )

    has_data_intent = any(
        keyword in query_lower
        for keyword in DATA_KEYWORDS
    )

    if has_policy_intent and has_data_intent:
        return "BOTH"

    if has_data_intent:
        return "SQL"

    return "RAG"


def run_sql_query(query):
    query_lower = query.lower()

    employee_match = re.search(
        r"\bemployee\s*(?:id)?\s*#?\s*(\d+)\b",
        query_lower
    )

    if "leave balance" in query_lower:
        if employee_match:
            emp_id = int(employee_match.group(1))
            return get_leave_balance(emp_id)

        return {
            "status": "NEEDS_INFORMATION",
            "message": "Please provide an employee ID."
        }

    if (
        "employee count" in query_lower
        or "count employees" in query_lower
        or "how many employees" in query_lower
    ):
        department_match = re.search(
            r"\bin\s+([a-zA-Z]+)\b",
            query,
            re.IGNORECASE
        )

        if department_match:
            department = department_match.group(1)
            return count_employees(department)

        return {
            "status": "NEEDS_INFORMATION",
            "message": "Please provide a department."
        }

    return {
        "status": "UNSUPPORTED",
        "message": "No matching safe SQL operation."
    }


def run_rag_query(query, user_role):
    chunks = load_chunks()

    accessible_chunks = filter_documents(
        user_role,
        chunks
    )

    results = hybrid_search(
        query,
        accessible_chunks,
        top_k=5
    )

    return [
        {
            "source": result.get("source"),
            "text": result.get("text"),
            "score": result.get("rrf_score")
        }
        for result in results
    ]


def route_query(query, user_role="employee"):
    route = classify_query(query)

    response = {
        "question": query,
        "user_role": user_role,
        "route": route
    }

    if route in ["RAG", "BOTH"]:
        response["rag_results"] = run_rag_query(
            query,
            user_role
        )

    if route in ["SQL", "BOTH"]:
        response["sql_result"] = run_sql_query(query)

    return response


if __name__ == "__main__":

    test_questions = [
        "What is the annual leave policy?",
        "Explain the attendance policy.",
        "What is the leave balance for employee 101?",
        "How many employees are in IT?",
        "What is the annual leave policy and leave balance for employee 101?",
        "Explain the attendance policy and how many employees are in HR?"
    ]

    print("ENTERPRISE QUERY ROUTING TEST")
    print("=" * 65)

    for number, question in enumerate(test_questions, start=1):

        result = route_query(
            question,
            user_role="employee"
        )

        print(f"\nQ{number}: {question}")
        print("Selected route:", result["route"])

        if "rag_results" in result:
            print("RAG documents retrieved:", len(result["rag_results"]))

        if "sql_result" in result:
            print("SQL result:", result["sql_result"])

