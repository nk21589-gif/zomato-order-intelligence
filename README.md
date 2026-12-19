# Zomato order intelligence platform

A capstone project: a delivery-time model, a cancellation-risk model, customer segmentation and anomaly detection, a grounded support assistant with guardrails and a judge, and a FastAPI service with logging, drift checks, fairness checks and release gates. All data are synthetic.

## Layout

| Path | Contents |
| --- | --- |
| `data/` | generator (`generate_data.py`), raw and derived CSV/JSON files |
| `src/` | cleaning, feature functions, the ETA and cancellation pipelines |
| `scripts/` | one runnable script per task, named by part (`partA_`, `partB_`, `partC_`, `partD_`, `partE_`) |
| `app/` | the FastAPI service (`main.py`), the support pipeline, retrieval, RAG answer and judge |
| `guardrails/` | input guard, output guard and harmful-content policy |
| `mlops/` | prediction logging and metrics, drift checks, release gates |
| `models/` | saved pipelines and the threshold file |
| `reports/` | written results for Parts A to E |
| `docs/` | model cards, decision records, verification log |
| `prompts/` | triage prompts, the grounded answer prompt, the judge rubric |

## Data dictionary

| File | Meaning |
| --- | --- |
| `orders.csv` | 12,400 raw order rows (400 exact duplicates); deliberately dirty |
| `customers.csv` | 1,800 customers with order habits, used for segmentation |
| `restaurants.csv` | 240 restaurants with cuisine, rating, average prep time |
| `interactions.csv` | 19,694 user-restaurant ratings (92 percent sparse) |
| `tickets.csv` | 600 support tickets in six categories |
| `help_center.json` | 18 policy documents |
| `golden_set.json` | 16 questions with the policy each should retrieve |
| `anomaly_truth.csv` | 120 injected anomalous order ids (for scoring only) |

|Environment |

Use Python 3.11 or 3.12. Create and activate a virtual environment, then install:

python - m venv .venv
python -m pip install -r requirements.txt

## Reproduction

Run every command from the project root, with the environment active.

    python data/generate_data.py                 # writes the synthetic data
    python scripts/partA_clean_and_audit.py      # cleaning, split, outliers, imputation
    python scripts/partA_report.py               # Part A report
    python scripts/partB_eta_compare.py          # six ETA models; saves models/eta_pipeline.joblib
    python scripts/partB_cancel_threshold.py     # cost-based threshold 0.12
    python scripts/partC_segments.py             # K selection
    python scripts/partD_retrieval_eval.py       # four retrievers, golden set
    python scripts/partD_judge_eval.py           # judge on the golden answers
    python scripts/partE_monitor_test.py         # 200 requests through the API test client
    python scripts/partE_drift.py                # KS and PSI

Start the API with `uvicorn app.main:app --port 8000`, then open `/docs`.

On Windows PowerShell, set the import path first with `$env:PYTHONPATH="."`.

Library versions are pinned in `requirements.txt`. Small differences in the last decimal can come from different library versions.

## Stand-ins and what they mean

The brief allows the following substitutions when a model cannot run on the available machine. Each one is disclosed where it is used.

- **Dense retrieval.** The sentence-embedding model could not be downloaded. TF-IDF with cosine similarity replaces it.
- **Cross-encoder re-ranker.** Replaced by a word-overlap re-ordering, which lowered two rankings. Reported as a stand-in, not a result.
- **Triage.** The language model could not run on 2 GB of free memory. A keyword stub replaces it, and its 100 percent score is optimistic, because the rules were written after reading the base complaints.
- **Answer generation.** The top policy text is returned verbatim, not generated.
- **Judge.** An overlap-based judge replaces a language-model judge. It cannot detect a missing conclusion (see the question 16 disagreement in `reports/partD_support_assistant.md`).
- **Input guard level 2.** Intent patterns stand in for a security classifier. Their score is optimistic, because the patterns were written after reading the attacks.
- **Docker.** The image is written in `Dockerfile` but was not built on the development machine.

## Limits

- All data are synthetic. No real customer is represented, and no real-world performance is claimed.
- The cancellation model catches about half of cancellations at its threshold (85 of 157 in the test set), with precision 0.246.
- Per-city fairness checks rest on 25 to 41 positives per city, so differences are partly noise.
- The support assistant refuses seven of sixteen golden questions at threshold 0.30, and answers "What is the capital of France?" with an unrelated policy.
- The pickled model files run code when loaded, so they must only be loaded from this repository.

## Results at a glance

| Part | Result |
| --- | --- |
| A | 11,960 clean orders; 9,568 / 2,392 split; four hypothesis tests |
| B | ETA test RMSE 5.584 min (baseline 14.750); cancel-risk test PR-AUC 0.330, threshold 0.12 |
| C | K = 3 segments; item-based recommender RMSE 1.016 against 1.194 for the global mean |
| D | triage stub accuracy 1.000 (optimistic); retrieval Hit@3 0.750; judge accuracy mean 2.75 |
| E | API with logging; drift flags distance_km under the shifted test; fairness selection ratio 0.70 |
