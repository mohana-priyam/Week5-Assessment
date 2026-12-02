Task 3 – Enterprise Data and Security
1. Objective
Implement secure enterprise data access, SQL tools, role-based access control, query routing, and connector synchronization.

2. Enterprise Database
Database: SQLite

Database file: database/enterprise.db

Employee records: 8

Leave balance records: 8

Tables: employees, leave_balances

3. Secure SQL Tools
Implemented:

get_leave_balance(emp_id)

count_employees(department)

Security features:

Parameterized SQL queries

Read-only database connection

SQLite query_only protection

4. Role-Based Access Control (RBAC)
Supported roles:

Employee

HR

Admin

Access rules:

Employees can access general policy documents.

HR and Admin can access HR-restricted documents.

Employees are blocked from HR-only documents.

5. Query Routing
Question Type	Routing
Policy questions	RAG
Employee data questions	SQL
Mixed questions	RAG + SQL
The router uses the Task 2 hybrid retrieval implementation and Task 3 secure SQL tools.

6. SQL Security Validation
Operation	Expected Result	Actual Result
SELECT	Allowed	Passed
DROP TABLE	Blocked	Passed
UPDATE	Blocked	Passed
7. Connector Synchronization
Implemented a SharePoint connector synchronization simulation.

Features:

60-minute synchronization interval

Last synchronization timestamp

JSON metadata storage

Scheduled synchronization eligibility check

Limitation: This is a simulation, not a live SharePoint integration.

8. Evaluation Results
Test	Result
Employee leave balance	PASS
IT employee count	PASS
General policy access	PASS
HR-only document restriction	PASS
Policy question routing	PASS
Employee data routing	PASS
Mixed question routing	PASS
Total