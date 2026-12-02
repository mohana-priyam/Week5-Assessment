import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from Task2_Hybrid_Search_Reranking.retrieval.hybrid_search import hybrid_search

CHUNKS_PATH = (
    ROOT / "Task1_MultiFormat_Ingestion"
    / "outputs" / "chunks.json"
)

TRANSCRIPTION_PATH = (
    ROOT / "Task4_Evaluation_Client_Report"
    / "dataset" / "manual_transcriptions.json"
)

QUESTION = "How should employees report workplace hazards?"
EXPECTED_KEYWORDS = ["hazards", "immediately"]
EXPECTED_SOURCE = "safety_policy_scanned.pdf"


def check_retrieval(chunks):
    results = hybrid_search(QUESTION, chunks, top_k=5)

    for chunk in results:
        source = str(chunk.get("source", "")).lower()
        content = str(chunk.get("text", "")).lower()

        if (
            EXPECTED_SOURCE.lower() in source
            and all(word in content for word in EXPECTED_KEYWORDS)
        ):
            return True

    return False


def main():
    with open(CHUNKS_PATH, encoding="utf-8") as file:
        original_chunks = json.load(file)

    with open(TRANSCRIPTION_PATH, encoding="utf-8") as file:
        transcriptions = json.load(file)

    print("TASK 4 - Q10 FAILURE FIX VALIDATION")
    print("=" * 50)

    before = check_retrieval(original_chunks)

    print("Before fix:", "PASS" if before else "FAIL")

    fixed_chunks = list(original_chunks)

    for item in transcriptions:
        fixed_chunks.append({
            "chunk_id": "TASK4-MANUAL-SAFETY-001",
            "text": item["text"],
            "source": item["source"],
            "page_or_section": item["page_or_section"],
            "created_date": "2026-12-02",
            "last_synced_at": "2026-12-02",
            "allowed_roles": item["allowed_roles"],
            "extraction_method": item["extraction_method"]
        })

    after = check_retrieval(fixed_chunks)

    print("After fix:", "PASS" if after else "FAIL")
    print("Fix method: Task 4 manual transcription fixture")
    print("Actual OCR performed: No")

    report = {
        "question": QUESTION,
        "failure_type": "Retrieval Failure",
        "before_fix": "PASS" if before else "FAIL",
        "after_fix": "PASS" if after else "FAIL",
        "fix_applied": "Task 4 manual transcription fixture",
        "ocr_performed": False
    }

    output_path = (
        ROOT / "Task4_Evaluation_Client_Report"
        / "reports" / "before_after_fix.json"
    )

    with open(output_path, "w", encoding="utf-8") as file:
        json.dump(report, file, indent=4)

    print("Report saved:", output_path)


if __name__ == "__main__":
    main()

