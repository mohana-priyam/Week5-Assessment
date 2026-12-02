from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import os

from Task1_MultiFormat_Ingestion.ingestion.document_loader import load_document

ROOT = Path(__file__).resolve().parents[1]
DOCUMENTS = ROOT / "documents"
OUTPUT = ROOT / "outputs"

MANIFEST_FILE = OUTPUT / "document_manifest.json"
CHUNKS_FILE = OUTPUT / "chunks.json"

CHUNK_SIZE = 80
CHUNK_OVERLAP = 15

OUTPUT.mkdir(parents=True, exist_ok=True)


def current_time():
    return datetime.now(timezone.utc).isoformat()


def calculate_hash(path):
    sha256 = hashlib.sha256()

    with open(path, "rb") as file:
        for block in iter(lambda: file.read(4096), b""):
            sha256.update(block)

    return sha256.hexdigest()


def split_into_chunks(text):
    words = text.split()

    if not words:
        return []

    chunks = []
    start = 0

    while start < len(words):
        end = start + CHUNK_SIZE
        chunk_words = words[start:end]

        chunks.append(" ".join(chunk_words))

        if end >= len(words):
            break

        start = end - CHUNK_OVERLAP

    return chunks


def read_json(path, default):
    if not path.exists():
        return default

    with open(path, "r", encoding="utf-8") as file:
        return json.load(file)


def save_json(path, data):
    with open(path, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4, ensure_ascii=False)


def index_documents():
    manifest = read_json(MANIFEST_FILE, {})
    all_chunks = read_json(CHUNKS_FILE, [])

    indexed_files = 0
    skipped_files = 0
    pending_ocr = 0

    print("\nDOCUMENT INGESTION AND HASHING")
    print("=" * 55)

    for path in sorted(DOCUMENTS.iterdir()):
        if path.suffix.lower() not in [".pdf", ".docx", ".xlsx"]:
            continue

        source = path.name
        file_hash = calculate_hash(path)

        previous = manifest.get(source)

        # Skip only if the file is unchanged and has no pending OCR.
        if (
            previous
            and previous["hash"] == file_hash
            and previous.get("status") == "INDEXED"
        ):
            print(f"UNCHANGED -> SKIPPED: {source}")
            skipped_files += 1
            continue

        print(f"\nPROCESSING: {source}")

        # Remove previous chunks for this source before re-indexing.
        all_chunks = [
            chunk for chunk in all_chunks
            if chunk["source"] != source
        ]

        items = load_document(path)

        file_chunk_count = 0
        ocr_pending = False

        created_date = datetime.fromtimestamp(
            os.path.getctime(path),
            tz=timezone.utc
        ).isoformat()

        for item in items:

            if item.get("status") == "OCR_REQUIRED":
                ocr_pending = True
                pending_ocr += 1

                print(
                    f"OCR PENDING: {source} - "
                    f"{item['page_or_section']}"
                )
                continue

            pieces = split_into_chunks(item["text"])

            for chunk_number, chunk_text in enumerate(pieces, start=1):

                record = {
                    "chunk_id": (
                        f"{source}_{file_chunk_count + 1}"
                    ),
                    "text": chunk_text,
                    "source": item["source"],
                    "page_or_section": item["page_or_section"],
                    "created_date": created_date,
                    "last_synced_at": current_time(),
                    "allowed_roles": ["employee", "hr", "admin"],
                    "chunk_number": chunk_number
                }

                all_chunks.append(record)
                file_chunk_count += 1

        status = "OCR_PENDING" if ocr_pending else "INDEXED"

        manifest[source] = {
            "hash": file_hash,
            "status": status,
            "chunk_count": file_chunk_count,
            "last_synced_at": current_time()
        }

        indexed_files += 1

        print(f"Chunks created: {file_chunk_count}")
        print(f"Status: {status}")

    save_json(MANIFEST_FILE, manifest)
    save_json(CHUNKS_FILE, all_chunks)

    print("\nINGESTION SUMMARY")
    print("=" * 55)
    print(f"Files processed: {indexed_files}")
    print(f"Unchanged files skipped: {skipped_files}")
    print(f"Total indexed chunks: {len(all_chunks)}")
    print(f"OCR pages pending: {pending_ocr}")
    print(f"Manifest: {MANIFEST_FILE}")
    print(f"Chunks: {CHUNKS_FILE}")


if __name__ == "__main__":
    index_documents()

