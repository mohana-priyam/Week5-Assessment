def can_access_document(user_role, allowed_roles):
    if not isinstance(user_role, str):
        return False

    if not isinstance(allowed_roles, list):
        return False

    return user_role.lower() in [
        role.lower() for role in allowed_roles
    ]


def filter_documents(user_role, documents):
    accessible_documents = []

    for document in documents:
        allowed_roles = document.get("allowed_roles", [])

        if can_access_document(user_role, allowed_roles):
            accessible_documents.append(document)

    return accessible_documents


if __name__ == "__main__":

    sample_documents = [
        {
            "text": "Attendance policy",
            "allowed_roles": ["employee", "hr", "admin"]
        },
        {
            "text": "Employee leave policy",
            "allowed_roles": ["employee", "hr", "admin"]
        },
        {
            "text": "Confidential HR salary records",
            "allowed_roles": ["hr", "admin"]
        }
    ]

    print("ROLE-BASED ACCESS CONTROL TEST")
    print("=" * 50)

    employee_documents = filter_documents(
        "employee",
        sample_documents
    )

    hr_documents = filter_documents(
        "hr",
        sample_documents
    )

    print("\nEmployee accessible documents:")
    for document in employee_documents:
        print("-", document["text"])

    print("\nHR accessible documents:")
    for document in hr_documents:
        print("-", document["text"])

    print("\nEmployee can access HR-only document:")

    result = can_access_document(
        "employee",
        ["hr", "admin"]
    )

    print(result)

