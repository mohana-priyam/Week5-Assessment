from sentence_transformers import CrossEncoder

from Task2_Hybrid_Search_Reranking.retrieval.bm25_search import load_chunks
from Task2_Hybrid_Search_Reranking.retrieval.hybrid_search import hybrid_search


MODEL_NAME = "cross-encoder/ms-marco-MiniLM-L-6-v2"


class DocumentReranker:

    def __init__(self):
        self.model = CrossEncoder(
            MODEL_NAME,
            local_files_only=True
        )

    def rerank(self, query, documents, top_k=5):

        if not documents:
            return []

        pairs = [
            (query, document["text"])
            for document in documents
        ]

        scores = self.model.predict(pairs)

        results = []

        for document, score in zip(documents, scores):
            result = document.copy()
            result["reranker_score"] = float(score)
            results.append(result)

        results.sort(
            key=lambda item: item["reranker_score"],
            reverse=True
        )

        return results[:top_k]


if __name__ == "__main__":

    chunks = load_chunks()

    query = "What is the annual leave entitlement?"

    candidates = hybrid_search(
        query,
        chunks,
        top_k=20
    )

    reranker = DocumentReranker()

    results = reranker.rerank(
        query,
        candidates,
        top_k=5
    )

    print("\nHYBRID SEARCH + CROSS-ENCODER RERANKING")
    print("=" * 60)

    print("Candidates retrieved:", len(candidates))
    print("Final documents:", len(results))

    for rank, result in enumerate(results, start=1):
        print(f"\nRank: {rank}")
        print("Source:", result["source"])
        print(
            "Reranker score:",
            round(result["reranker_score"], 4)
        )
        print("Text:", result["text"][:250])

