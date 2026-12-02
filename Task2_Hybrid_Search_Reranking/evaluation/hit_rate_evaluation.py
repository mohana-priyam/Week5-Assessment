import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))

from Task2_Hybrid_Search_Reranking.retrieval.bm25_search import (
    BM25Search,
    load_chunks
)
from Task2_Hybrid_Search_Reranking.retrieval.vector_search import VectorSearch
from Task2_Hybrid_Search_Reranking.retrieval.hybrid_search import hybrid_search
from Task2_Hybrid_Search_Reranking.reranking.reranker import DocumentReranker


QUESTIONS_FILE = (
    PROJECT_ROOT
    / "Task2_Hybrid_Search_Reranking"
    / "evaluation"
    / "questions.json"
)

OUTPUT_DIR = (
    PROJECT_ROOT
    / "Task2_Hybrid_Search_Reranking"
    / "outputs"
)

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def hit_at_3(results, expected_source, expected_keyword):
    for result in results[:3]:
        text = result.get("text", "")
        source = result.get("source", "")

        if (
            source == expected_source
            and expected_keyword.lower() in text.lower()
        ):
            return 1

    return 0


def main():
    with open(QUESTIONS_FILE, "r", encoding="utf-8") as file:
        questions = json.load(file)

    chunks = load_chunks()

    bm25 = BM25Search(chunks)
    vector = VectorSearch(chunks)
    reranker = DocumentReranker()

    methods = {
        "BM25": [],
        "TF-IDF Vector": [],
        "Hybrid": [],
        "Hybrid + Reranker": []
    }

    details = []

    for question in questions:
        query = question["question"]
        expected_source = question["expected_source"]
        expected_keyword = question["expected_keyword"]

        bm25_results = bm25.search(query, top_k=3)
        vector_results = vector.search(query, top_k=3)

        hybrid_candidates = hybrid_search(
            query,
            chunks,
            top_k=20
        )

        hybrid_results = hybrid_candidates[:3]

        reranked_results = reranker.rerank(
            query,
            hybrid_candidates,
            top_k=3
        )

        result_sets = {
            "BM25": bm25_results,
            "TF-IDF Vector": vector_results,
            "Hybrid": hybrid_results,
            "Hybrid + Reranker": reranked_results
        }

        question_detail = {
            "question_id": question["id"],
            "question": query,
            "expected_source": expected_source,
            "expected_keyword": expected_keyword,
            "methods": {}
        }

        for method, results in result_sets.items():
            hit = hit_at_3(
                results,
                expected_source,
                expected_keyword
            )

            methods[method].append(hit)

            question_detail["methods"][method] = {
                "hit_at_3": hit,
                "retrieved_sources": [
                    result.get("source", "")
                    for result in results
                ]
            }

        details.append(question_detail)

        print("\n" + "=" * 65)
        print(question["id"], "-", query)

        for method, results in result_sets.items():
            hit = question_detail["methods"][method]["hit_at_3"]
            print(f"{method}: {'HIT' if hit else 'MISS'}")

    total = len(questions)
    summary = {}

    print("\n\nRETRIEVAL EVALUATION SUMMARY")
    print("=" * 65)
    print("Total questions:", total)

    for method, scores in methods.items():
        hits = sum(scores)
        hit_rate = hits / total if total else 0

        summary[method] = {
            "hits": hits,
            "total": total,
            "hit_rate_at_3": round(hit_rate, 4)
        }

        print(
            f"{method}: {hits}/{total} "
            f"({hit_rate * 100:.2f}%)"
        )

    report = {
        "metric": "Hit Rate@3",
        "definition": (
            "A hit requires the expected source and expected keyword "
            "to appear together in at least one of the top 3 results."
        ),
        "summary": summary,
        "question_details": details
    }

    report_path = OUTPUT_DIR / "hit_rate_report.json"

    with open(report_path, "w", encoding="utf-8") as file:
        json.dump(report, file, indent=4)

    print("\nReport saved to:", report_path)


if __name__ == "__main__":
    main()

