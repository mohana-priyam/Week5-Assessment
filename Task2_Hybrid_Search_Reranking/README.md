
# Task 2 - Hybrid Search and Reranking

## Objective
Implement and evaluate BM25, TF-IDF vector search,
hybrid retrieval using Reciprocal Rank Fusion (RRF),
and Cross-Encoder reranking.

## Components

1. BM25 keyword retrieval
2. TF-IDF vector retrieval
3. Hybrid search using RRF
4. Cross-Encoder reranking
5. Hit Rate@3 evaluation

## Evaluation Dataset

Total questions: 10

## Actual Evaluation Results

| Method | Hits | Hit Rate@3 |
|---|---:|---:|
| BM25 | 8/10 | 80% |
| TF-IDF Vector | 9/10 | 90% |
| Hybrid | 9/10 | 90% |
| Hybrid + Reranker | 9/10 | 90% |

## Failure Analysis

### Q9
BM25 did not retrieve the expected employee leave-balance
answer in the top three results. Vector and hybrid retrieval
successfully retrieved it.

### Q10
All methods failed to retrieve the scanned safety PDF
because OCR extraction is pending in Task 1.

## Technical Notes

- Vector retrieval uses TF-IDF and cosine similarity.
- Hybrid retrieval combines BM25 and TF-IDF rankings using RRF.
- Cross-Encoder reranking uses the locally cached
  ms-marco-MiniLM-L-6-v2 model.
- Reranking retrieves up to 20 hybrid candidates and
  returns the top 3 for this evaluation.
- No external model download is required.

## Conclusion

The best measured Hit Rate@3 was 90%, achieved by
TF-IDF, Hybrid, and Hybrid + Cross-Encoder Reranking.

The scanned PDF OCR limitation remains a known issue.

