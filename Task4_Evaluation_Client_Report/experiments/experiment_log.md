

Task 4 – Experiment Log
Experiment 1: Baseline Hybrid Search
Configuration: BM25 + TF-IDF vector search with Reciprocal Rank Fusion.

Observation:
Faithfulness proxy: 0.75
Answer relevancy proxy: 0.75
Context precision proxy: 0.3708
Context recall proxy: 0.75
Unanswerable rejection rate: 0.00

Decision: Retain hybrid search as the baseline configuration.

Experiment 2: Hybrid Search with Cross-Encoder Reranking
Configuration: Hybrid retrieval followed by the cached cross-encoder reranker.

Observation:
Faithfulness proxy: 0.75
Answer relevancy proxy: 0.75
Context precision proxy: 0.3708
Context recall proxy: 0.75
Unanswerable rejection rate: 0.00

Decision: Reranking did not improve the measured metrics on this dataset. Retain it as an evaluated option, but do not claim a performance improvement.

Experiment 3: Q10 Failure Investigation and Fix
Question: How should employees report workplace hazards?

Failure type: Retrieval failure.

Root cause: The scanned safety PDF was not text-extracted because OCR was unavailable.

Fix: Added a manually transcribed safety-policy fixture inside the Task 4 dataset and tested retrieval with it.

Measurement	Result
Before fix	FAIL
After fix	PASS
OCR performed	No
Decision: The manual transcription demonstrates that the missing text was the retrieval blocker. It is an evaluation-only fixture, not an OCR implementation or a permanent Task 1 ingestion fix.

Evaluation Limitations
RAGAS is not installed; all reported metrics are custom proxies, not official RAGAS scores.

No generative LLM was used in this evaluation.

The three unanswerable questions were not reliably rejected.

The scanned PDF still requires actual OCR processing.

The manual transcription fix applies only to the Task 4 evaluation test.

Overall Decision
Keep the hybrid retrieval implementation as the baseline. The current experiment does not show a measurable benefit from reranking. Improve OCR coverage and add a reliable abstention mechanism before production use.