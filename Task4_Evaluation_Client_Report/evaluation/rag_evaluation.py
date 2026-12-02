


import json
import sys
from pathlib import Path
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[2]

sys.path.insert(0, str(ROOT))

from Task2_Hybrid_Search_Reranking.retrieval.hybrid_search import hybrid_search
from Task2_Hybrid_Search_Reranking.reranking.reranker import DocumentReranker

DATASET_PATH = (
    ROOT / "Task4_Evaluation_Client_Report"
    / "dataset" / "golden_dataset.json"
)

OUTPUT_DIR = ROOT / "Task4_Evaluation_Client_Report" / "reports"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

CHUNKS_PATH = (
    ROOT / "Task1_MultiFormat_Ingestion"
    / "outputs" / "chunks.json"
)


def load_data():
    with open(DATASET_PATH, encoding="utf-8") as file:
        questions = json.load(file)

    with open(CHUNKS_PATH, encoding="utf-8") as file:
        chunks = json.load(file)

    return questions, chunks


def retrieve_context(question, chunks, reranker=None):
    candidates = hybrid_search(
        question["question"],
        chunks,
        top_k=20
    )

    if reranker is not None:
        results = reranker.rerank(
            question["question"],
            candidates,
            top_k=5
        )
    else:
        results = candidates[:5]

    return results


def calculate_metrics(question, contexts):
    answerable = question["answerable"]

    if not answerable:
        # For an unanswerable question, a successful result
        # means the system found no supporting context.
        found_context = bool(contexts)

        return {
            "faithfulness_proxy": None,
            "answer_relevancy_proxy": None,
            "context_precision_proxy": 0.0 if found_context else 1.0,
            "context_recall_proxy": None,
            "unanswerable_rejected": not found_context
        }

    expected_source = question["expected_source"]
    keywords = [
        word.lower()
        for word in question["expected_keywords"]
    ]

    relevant_count = 0
    keyword_found = False

    for chunk in contexts:
        source = str(chunk.get("source", "")).lower()
        content = str(chunk.get("text", "")).lower()

        source_match = expected_source.lower() in source
        keyword_match = any(
            keyword in content for keyword in keywords
        )

        if source_match:
            relevant_count += 1

        if source_match and keyword_match:
            keyword_found = True

    precision = (
        relevant_count / len(contexts)
        if contexts else 0.0
    )

    recall = 1.0 if keyword_found else 0.0

    # Extractive evaluation proxy: no generative LLM is used.
    faithfulness = 1.0 if keyword_found else 0.0
    answer_relevancy = 1.0 if keyword_found else 0.0

    return {
        "faithfulness_proxy": faithfulness,
        "answer_relevancy_proxy": answer_relevancy,
        "context_precision_proxy": precision,
        "context_recall_proxy": recall,
        "unanswerable_rejected": None
    }


def evaluate_configuration(name, questions, chunks, reranker=None):
    results = []

    for question in questions:
        contexts = retrieve_context(
            question,
            chunks,
            reranker
        )

        metrics = calculate_metrics(question, contexts)

        results.append({
            "question_id": question["id"],
            "question": question["question"],
            "answerable": question["answerable"],
            "retrieved_sources": [
                chunk.get("source", "unknown")
                for chunk in contexts
            ],
            **metrics
        })

    answerable_results = [
        result for result in results
        if result["answerable"]
    ]

    unanswerable_results = [
        result for result in results
        if not result["answerable"]
    ]

    def average(metric):
        values = [
            result[metric]
            for result in answerable_results
            if result[metric] is not None
        ]

        return round(sum(values) / len(values), 4) if values else 0.0

    rejection_rate = (
        sum(
            result["unanswerable_rejected"]
            for result in unanswerable_results
        ) / len(unanswerable_results)
        if unanswerable_results else 0.0
    )

    return {
        "configuration": name,
        "metrics": {
            "faithfulness_proxy": average("faithfulness_proxy"),
            "answer_relevancy_proxy": average("answer_relevancy_proxy"),
            "context_precision_proxy": average("context_precision_proxy"),
            "context_recall_proxy": average("context_recall_proxy"),
            "unanswerable_rejection_rate": round(rejection_rate, 4)
        },
        "question_results": results
    }


def main():
    questions, chunks = load_data()

    print("TASK 4 - CUSTOM RAG EVALUATION")
    print("=" * 55)
    print("Golden questions:", len(questions))
    print("Source chunks:", len(chunks))
    print("RAGAS installed: No")
    print("Evaluation type: Custom proxy metrics")

    print("\nRunning Configuration 1: Hybrid Search")

    config1 = evaluate_configuration(
        "Hybrid Search",
        questions,
        chunks
    )

    print("\nRunning Configuration 2: Hybrid + Reranker")

    reranker = DocumentReranker()

    config2 = evaluate_configuration(
        "Hybrid + Cross-Encoder Reranking",
        questions,
        chunks,
        reranker
    )

    report = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "evaluation_type": "Custom proxy metrics - not official RAGAS",
        "dataset_questions": len(questions),
        "answerable_questions": sum(
            question["answerable"] for question in questions
        ),
        "unanswerable_questions": sum(
            not question["answerable"] for question in questions
        ),
        "configurations": [config1, config2]
    }

    output_path = OUTPUT_DIR / "evaluation_report.json"

    with open(output_path, "w", encoding="utf-8") as file:
        json.dump(report, file, indent=4)

    print("\nEVALUATION SUMMARY")
    print("=" * 55)

    for config in report["configurations"]:
        print("\n", config["configuration"])

        for metric, value in config["metrics"].items():
            print(f"{metric}: {value}")

    print("\nReport saved:", output_path)
    print("\nTASK 4 EVALUATION COMPLETED")


if __name__ == "__main__":
    main()

