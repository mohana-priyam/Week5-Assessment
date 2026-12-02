

Task 4 – Evaluation and Client Report
1. Objective
Evaluate the Enterprise RAG prototype using a golden question dataset, compare retrieval configurations, investigate failures, apply one fix, and prepare a client-facing summary.

2. Golden Dataset
File: dataset/golden_dataset.json

Total questions: 15

Answerable questions: 12

Unanswerable questions: 3

JSON validation: PASS

3. Evaluation Configurations
Configuration 1: Hybrid Search (BM25 + TF-IDF + Reciprocal Rank Fusion)

Configuration 2: Hybrid Search + Cross-Encoder Reranking

4. Evaluation Results
Metric	Hybrid	Hybrid + Reranker
Faithfulness proxy	0.75	0.75
Answer relevancy proxy	0.75	0.75
Context precision proxy	0.3708	0.3708
Context recall proxy	0.75	0.75
Unanswerable rejection rate	0.00	0.00
Important: RAGAS was unavailable in the restricted environment. These are custom proxy metrics, not official RAGAS results.

5. Failure Analysis
Three worst questions:

Question	Failure Type	Root Cause
Q10	Retrieval	Scanned PDF text unavailable
Q11	Retrieval	Scanned PDF text unavailable
Q12	Retrieval	Scanned PDF text unavailable
No generation failure was measured because this evaluation does not use a generative LLM.

6. Fix Applied
Q10 was tested using a manually transcribed safety-policy fixture.

Result	Status
Before fix	FAIL
After fix	PASS
Actual OCR performed	No
The fixture is for Task 4 evaluation only. Task 1 ingestion remains unchanged.

7. Experiment Log
File: experiments/experiment_log.md

Records:

Baseline hybrid search

Cross-encoder reranking comparison

Q10 failure investigation and fix

Limitations and improvement decisions

8. Client Summary
File: reports/client_summary.md

Contains executive summary, evaluation results, findings, recommended improvements, and conclusion.

9. Output Files
reports/evaluation_report.json

reports/before_after_fix.json

reports/client_summary.md

10. Conclusion
Task 4 core evaluation and reporting activities were completed. The experiment identified scanned-document OCR coverage and unanswerable-question handling as key improvements. The measured results did not show a benefit from reranking on this dataset.

Further evaluation with actual OCR and official RAGAS metrics is recommended before production deployment.