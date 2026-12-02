Task 1 – Multi-Format Document Ingestion
1. Project Overview
This project implements a multi-format document ingestion pipeline. It extracts content from PDF, DOCX and Excel files, creates text chunks, stores metadata, and tracks document changes using SHA-256 hashing.

It also provides a FastAPI endpoint to trigger document ingestion as a background task.

2. Supported Document Formats
Format	Supported extraction
PDF	Text extraction using PyMuPDF
DOCX	Text extraction using python-docx
XLSX	Sheet and row extraction using ZIP/XML
Scanned PDF	OCR pending; OCR engine unavailable in the current environment
3. Project Structure
Task1_MultiFormat_Ingestion/
│
├── documents/
│   ├── hr_policy.pdf
│   ├── safety_policy_scanned.pdf
│   ├── employee_handbook.docx
│   └── employee_data.xlsx
│
├── ingestion/
│   ├── create_sample_documents.py
│   ├── document_loader.py
│   └── modify_sample_document.py
│
├── index/
│   └── index_documents.py
│
├── queue/
│   └── ingestion_api.py
│
├── ocr/
│
├── outputs/
│   ├── document_manifest.json
│   └── chunks.json
│
└── README.md
4. Technologies Used
Python 3.15

FastAPI

Uvicorn

PyMuPDF

python-docx

ZIP and XML processing

SHA-256 document hashing

JSON metadata storage

FastAPI BackgroundTasks

5. Document Loading
A common function named load_document(path) is implemented to process different document formats.

It returns document items containing:

text

source

page_or_section

status

6. Chunking and Metadata
Extracted content is divided into smaller text chunks.

Each chunk stores metadata including:

Chunk ID

Source filename

Page or section

Created date

Last synchronized timestamp

Allowed roles

Chunk number

The generated chunks are stored in:

outputs/chunks.json

7. Document Hashing and Change Detection
SHA-256 hashing is used to identify document changes.

The ingestion process:

Calculates the document hash.

Compares it with the previously stored hash.

Skips unchanged documents.

Re-indexes modified documents.

Updates the document manifest.

The manifest is stored in:

outputs/document_manifest.json

Hashing Test Results
First Run

Files processed: 4

Indexed chunks: 10

OCR pages pending: 1

Second Run

Unchanged files skipped: 3

Indexed chunks retained: 10

OCR pages pending: 1

Third Run – Modified Document

Modified file: hr_policy.pdf

Unchanged files skipped: 2

Modified file re-indexed successfully

Indexed chunks retained: 10

OCR pages pending: 1

8. Background Ingestion API
FastAPI is used to trigger document ingestion in the background.

Start the API
Run from the project root:

python -m uvicorn Task1_MultiFormat_Ingestion.queue.ingestion_api:app --reload
API URL:

http://127.0.0.1:8000

Swagger documentation:

http://127.0.0.1:8000/docs

Available Endpoints
Method	Endpoint	Description
GET	/	API health check
POST	/ingest	Submit an ingestion task
GET	/ingest/{task_id}	Check task status
API Testing
Open Swagger documentation.

Execute POST /ingest.

Copy the returned task ID.

Execute GET /ingest/{task_id}.

Verify the task status.

Observed result: HTTP 200 successful response and task status COMPLETED.

9. Queue Implementation
FastAPI BackgroundTasks is used as a lightweight alternative to Celery and Redis.

The API immediately returns a task ID, and ingestion runs as a background task.

Limitation: Task information is stored in memory and is not persistent across server restarts. This implementation is suitable for the current assessment demonstration, not a production distributed queue.

10. OCR Limitation
The scanned PDF is detected successfully, but actual OCR extraction is not completed.

The loader identifies the scanned page as OCR_REQUIRED, and the indexing process records it as OCR_PENDING.

An OCR engine was not available in the restricted development environment. Therefore, scanned PDF text has not been indexed.

11. Conclusion
The core Task 1 implementation demonstrates:

Multi-format document loading

Text extraction

Chunk creation and metadata storage

SHA-256 document hashing

Unchanged document detection

Modified document re-indexing

FastAPI background ingestion

Task ID generation and status checking

OCR extraction remains pending and the background queue uses an in-memory implementation.