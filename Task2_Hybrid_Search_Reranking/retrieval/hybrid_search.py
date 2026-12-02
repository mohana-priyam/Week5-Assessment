from Task2_Hybrid_Search_Reranking.retrieval.bm25_search import (
    BM25Search,
    load_chunks
)

from Task2_Hybrid_Search_Reranking.retrieval.vector_search import (
    VectorSearch
)


def hybrid_search(query, chunks, top_k=5, rrf_k=60):

    bm25 = BM25Search(chunks)
    vector = VectorSearch(chunks)

    bm25_results = bm25.search(query, top_k=len(chunks))
    vector_results = vector.search(query, top_k=len(chunks))

    combined_scores = {}
    documents = {}

    for rank, result in enumerate(bm25_results, start=1):
        key = result["chunk_id"]

        combined_scores[key] = (
            combined_scores.get(key, 0)
            + 1 / (rrf_k + rank)
        )

        documents[key] = result

    for rank, result in enumerate(vector_results, start=1):
        key = result["chunk_id"]

        combined_scores[key] = (
            combined_scores.get(key, 0)
            + 1 / (rrf_k + rank)
        )

        documents[key] = result

    ranked_keys = sorted(
        combined_scores,
        key=lambda key: combined_scores[key],
        reverse=True
    )

    results = []

    for key in ranked_keys[:top_k]:
        result = documents[key].copy()
        result["rrf_score"] = combined_scores[key]
        results.append(result)

    return results


if __name__ == "__main__":

    chunks = load_chunks()

    query = "What is the annual leave entitlement?"

    results = hybrid_search(
        query,
        chunks,
        top_k=5
    )

    print("\nHYBRID SEARCH RESULTS (RRF)")
    print("=" * 55)

    for rank, result in enumerate(results, start=1):
        print(f"\nRank: {rank}")
        print("Source:", result["source"])
        print("RRF Score:", round(result["rrf_score"], 6))
        print("Text:", result["text"][:250])

