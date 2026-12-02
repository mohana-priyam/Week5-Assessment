import json
import re
from pathlib import Path
from collections import Counter
import math


PROJECT_ROOT = Path(__file__).resolve().parents[2]

CHUNKS_FILE = (
    PROJECT_ROOT
    / "Task1_MultiFormat_Ingestion"
    / "outputs"
    / "chunks.json"
)


def tokenize(text):
    return re.findall(r"[a-zA-Z0-9]+", text.lower())


class BM25Search:

    def __init__(self, chunks):
        self.chunks = chunks
        self.documents = [
            tokenize(chunk["text"])
            for chunk in chunks
        ]

        self.document_count = len(self.documents)

        self.avg_length = (
            sum(len(doc) for doc in self.documents)
            / max(self.document_count, 1)
        )

        self.document_frequency = Counter()

        for document in self.documents:
            for word in set(document):
                self.document_frequency[word] += 1

        self.k1 = 1.5
        self.b = 0.75

    def score_document(self, query, document):
        query_words = tokenize(query)
        document_length = len(document)
        frequencies = Counter(document)

        score = 0.0

        for word in query_words:
            frequency = frequencies[word]

            if frequency == 0:
                continue

            df = self.document_frequency[word]

            idf = math.log(
                1 + (
                    self.document_count - df + 0.5
                ) / (df + 0.5)
            )

            numerator = frequency * (self.k1 + 1)

            denominator = frequency + self.k1 * (
                1 - self.b
                + self.b * document_length
                / max(self.avg_length, 1)
            )

            score += idf * numerator / denominator

        return score

    def search(self, query, top_k=5):
        results = []

        for index, document in enumerate(self.documents):
            score = self.score_document(query, document)

            if score > 0:
                result = self.chunks[index].copy()
                result["score"] = score
                results.append(result)

        results.sort(
            key=lambda item: item["score"],
            reverse=True
        )

        return results[:top_k]


def load_chunks():
    if not CHUNKS_FILE.exists():
        raise FileNotFoundError(
            f"Chunks file not found: {CHUNKS_FILE}"
        )

    with open(CHUNKS_FILE, "r", encoding="utf-8") as file:
        return json.load(file)


if __name__ == "__main__":

    chunks = load_chunks()

    search_engine = BM25Search(chunks)

    query = "What is the annual leave entitlement?"

    results = search_engine.search(query, top_k=5)

    print("\nBM25 SEARCH RESULTS")
    print("=" * 50)

    for rank, result in enumerate(results, start=1):
        print(f"\nRank: {rank}")
        print("Source:", result["source"])
        print("Score:", round(result["score"], 4))
        print("Text:", result["text"][:250])

