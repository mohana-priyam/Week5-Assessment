

Enterprise RAG System – Client Evaluation Summary
Project: Week 5 Assessment
Evaluation Dataset: 15 Golden Questions
Date: 2 December 2026

1. Executive Summary
The Enterprise RAG prototype was evaluated using 15 questions covering HR policies, employee handbook content, safety policies, and questions with no supporting information in the supplied documents.

The evaluation compared hybrid search with hybrid search followed by cross-encoder reranking.

2. Evaluation Results
Metric	Hybrid Search	Hybrid + Reranking
Faithfulness proxy	0.75	0.75
Answer relevancy proxy	0.75	0.75
Context precision proxy	0.3708	0.3708
Context recall proxy	0.75	0.75
Unanswerable rejection rate	0.00	0.00
Note: These are custom evaluation proxies, not official RAGAS measurements. RAGAS was unavailable in the restricted environment.

3. Key Findings
Both retrieval configurations produced identical measured results.

Cross-encoder reranking did not demonstrate an improvement on this dataset.

Three safety-policy questions failed because the scanned PDF text was not extracted.

Three unanswerable questions were not reliably rejected.

A Task 4 manual transcription fixture changed Q10 retrieval from FAIL to PASS.

4. Recommended Improvements
Enable actual OCR for scanned documents.

Add an abstention mechanism for questions without supporting evidence.

Improve source relevance and context precision.

Evaluate with official RAGAS metrics when an approved environment is available.

Run additional tests using a larger golden dataset.

5. Conclusion
The prototype demonstrates hybrid document retrieval and cross-encoder reranking. The evaluation identified OCR coverage and unsupported-question handling as important areas for improvement.

The current results are suitable for prototype assessment, but further validation is required before production deployment.