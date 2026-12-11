\# Part B, Stage 2 - Cancellation-risk classifier



\## 1. Framing and imbalance



The positive class is `cancelled = 1`. It is rare: 6.56 percent of test orders. A model that always predicts "not cancelled" scores 93.44 percent accuracy and catches no cancellations (precision 0, recall 0), so accuracy is not used as the headline metric. The no-skill PR-AUC floor equals the positive rate, 0.0656.



Business costs (from the brief): a missed cancellation costs INR 120, a false alarm costs INR 15.



\## 2. Features and leakage



The same leak-free feature set as Stage 1 is used. `refund\_issued`, `delivery\_time\_min` and `prep\_time\_min` are excluded (see the leakage register in `partB\_eta\_model.md`).



\## 3. Model comparison (5-fold stratified CV on training data)



| option | CV PR-AUC |

| --- | --- |

| logistic regression, no resampling | 0.2607 |

| logistic regression, class\_weight balanced | 0.2495 |

| logistic regression, SMOTE inside each fold | 0.2496 |



Chosen: logistic regression with no resampling (highest CV PR-AUC). The differences are within one fold standard deviation (about 0.03), so resampling did not clearly help.



\*\*\[your words]:\*\* one or two sentences on what the three results mean.



\## 4. Decision tree (pruning)



| tree | train PR-AUC | test PR-AUC | gap |

| --- | --- | --- | --- |

| unpruned | 1.0000 | 0.0740 | 0.9260 |

| pruned (max\_depth 4, min\_samples\_leaf 50) | 0.2072 | 0.2082 | -0.0010 |



The root Gini impurity was checked by hand: 0.122291610, matching the library.



\*\*\[your words]:\*\* why the unpruned tree overfits, and what the pruned tree trades away.



\## 5. Threshold by business cost



The threshold was chosen on training out-of-fold probabilities by sweeping 0.05 to 0.95 in steps of 0.01. The lowest cost is at \*\*0.12\*\*, which is close to the theoretical 15 / (120 + 15) = 0.111.



| threshold | test cost (INR per 1,000 orders) |

| --- | --- |

| flag nothing | 7876.3 |

| 0.50 | 7268.0 |

| 0.12 (chosen) | 5242.5 |



The chosen threshold reduces expected cost by about one third compared with flagging nothing. The test set was used only once, to report these numbers.



\## 6. Evaluation at threshold 0.12 (test set)



| | pred 0 | pred 1 |

| --- | --- | --- |

| actual 0 | 1975 | 260 |

| actual 1 | 72 | 85 |



Precision 0.2464, recall 0.5414, F1 0.3386. A hand computation from the four cells equals the library values.



\*\*\[your words]:\*\* explain the trade-off between catching 85 of 157 cancellations and making 260 false alarms.



\## 7. Explanation (SHAP)



Top features by mean absolute SHAP value (log-odds): rider load (0.455), items (0.388), distance (0.370), cash on delivery (0.342), promo used (0.268), order value (0.170), price tier (0.150), heavy rain (0.149). The additivity check passed exactly for a test order (base plus SHAP sum equals the model's log-odds).



\## 8. Artefacts



`models/cancel\_pipeline.joblib` (the fitted pipeline, first step `build\_features`) and `models/cancel\_threshold.json` (threshold 0.12, with the costs and how it was selected).

