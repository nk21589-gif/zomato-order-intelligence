\# Zomato Order Intelligence Platform



A capstone project that builds order-intelligence models for a food-delivery platform: a delivery-time (ETA) estimator, a cancellation-risk classifier, customer segmentation and anomaly detection, a support assistant, and a served, monitored API. Everything runs from this repository.



Status: Part A (data foundation and statistical audit) is complete; later parts are added as they are finished.



\## Repository layout



| Folder or file | Purpose |

| --- | --- |

| `data/` | The data generator, the generated CSV and JSON files, and the train and test files written by Part A |

| `src/` | Reusable code (`cleaning.py`: cleaning, assertions, outlier flag, imputation) |

| `scripts/` | One runnable script per part (`partA\_\*.py`) |

| `reports/` | Written reports (`partA\_data\_audit.md`) |

| `models/`, `experiments/`, `prompts/`, `app/`, `guardrails/`, `mlops/`, `tests/`, `docs/`, `logs/` | Reserved for later parts |



\## Data dictionary



| File | Columns and meaning |

| --- | --- |

| orders.csv (raw, deliberately dirty) | order\_id identifier; customer\_id joins to customers.csv; restaurant\_id joins to restaurants.csv; order\_ts order time, stored as text in two formats (YYYY-MM-DD HH:MM and DD/MM/YYYY HH:MM); city with inconsistent case, stray spaces and the spelling "Bangalore"; items number of items; order\_value\_inr basket value in Indian Rupees, some rows stored as text such as INR 1,240; distance\_km restaurant-to-customer distance; prep\_time\_min kitchen preparation time; rider\_load orders already assigned to the rider; weather (clear, rain, heavy\_rain, or the text NA); payment\_mode; promo\_used (0/1); delivery\_time\_min target of Part B, Stage 1 (ETA); cancelled (0/1) target of Part B, Stage 2 (cancellation risk); refund\_issued (0/1) recorded after the order outcome. |

| restaurants.csv | restaurant\_id, cuisine, rating, avg\_prep\_min, price\_tier (1 to 3). |

| customers.csv | customer\_id, city, monthly\_orders, avg\_order\_value\_inr, promo\_share, late\_night\_share (three hidden behavioural segments; used in Part C). |

| interactions.csv | user\_id, restaurant\_id, rating (1 to 5). A separate rating panel: user\_id is not the customer\_id of customers.csv. |

| tickets.csv | ticket\_id, text, category (delivery\_delay, refund, wrong\_item, payment\_failure, food\_quality, account). |

| help\_center.json, golden\_set.json | 18 policy documents (doc\_id, text) and 16 questions with the expected\_doc\_id that answers each. |

| anomaly\_truth.csv | order\_id of the 120 orders into which an abnormal basket was injected; used only to score anomaly detectors in Part C. |

| train.csv, test.csv | Part A output: 80/20 stratified split of the cleaned orders (9,568 and 2,392 rows) with an `is\_value\_outlier` flag. |

| train\_imputed.csv, test\_imputed.csv | The same split after imputation with training-set medians and mode. |



\## Reproduction (Part A)



Run every command from the repository root. On Linux or macOS use `PYTHONPATH=. python scripts/<name>.py`; in Windows PowerShell set the variable first with `$env:PYTHONPATH="."`.



1\. `python data/generate\_data.py` prints the dataset self-report: 12,400 order rows (12,000 unique order ids, 400 exact duplicates), cancellation rate 0.0653.

2\. `python scripts/partA\_clean\_and\_audit.py` prints the cleaned row count (11,960), the 9,568 / 2,392 split, the IQR fences and outlier counts (124 train, 30 test), and the imputation values.

3\. `python scripts/partA\_report.py` re-runs the pipeline and writes `reports/partA\_data\_audit.md`.

