
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from Task2_Hybrid_Search_Reranking.retrieval.bm25_search import load_chunks


class VectorSearch:

    def __init__(self, chunks):
        self.chunks = chunks

        self.texts = [
            chunk["text"]
            for chunk in chunks
        ]

        self.vectorizer = TfidfVectorizer(
            lowercase=True,
            ngram_range=(1, 2)
        )

        self.document_vectors = self.vectorizer.fit_transform(
            self.texts
        )

    def search(self, query, top_k=5):
        query_vector = self.vectorizer.transform([query])

        scores = cosine_similarity(
            query_vector,
            self.document_vectors
        )[0]

        results = []

        for index, score in enumerate(scores):
            if score > 0:
                result = self.chunks[index].copy()
                result["score"] = float(score)
                results.append(result)

        results.sort(
            key=lambda item: item["score"],
            reverse=True
        )

        return results[:top_k]


if __name__ == "__main__":
    chunks = load_chunks()
    search_engine = VectorSearch(chunks)

    query = "What is the annual leave entitlement?"
    results = search_engine.search(query, top_k=5)

    print("\nVECTOR SEARCH RESULTS")
    print("=" * 50)

    for rank, result in enumerate(results, start=1):
        print(f"\nRank: {rank}")
        print("Source:", result["source"])
        print("Similarity:", round(result["score"], 4))
        print("Text:", result["text"][:250])