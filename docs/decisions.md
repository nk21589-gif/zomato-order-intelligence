\# Decision records and risk register



\## D1. Lasso regression for the delivery-time model



\- \*\*Context.\*\* The ETA model must estimate delivery time to within the 30 percent improvement target (test RMSE at most 10.325 minutes).

\- \*\*Options considered.\*\* Linear, ridge, lasso, kNN, random forest and XGBoost, each tuned by 5-fold cross-validation on training data only.

\- \*\*Decision.\*\* Lasso, with CV RMSE 5.411 and test RMSE 5.584. Linear and ridge were within 0.002 minutes.

\- \*\*Consequences.\*\* A linear model is simple to explain and cheap to serve. It may miss patterns that a tree model would catch, though none of the tree models did better here.

\- \*\*Your reasoning.\*\* \[why a simple model is the right choice when three models tie]



\## D2. Cost-based threshold 0.12 for cancellation risk



\- \*\*Context.\*\* Only 6.6 percent of orders are cancelled, so accuracy is misleading and the default threshold of 0.5 is not justified.

\- \*\*Options considered.\*\* The default 0.5 threshold, class-weighted training, SMOTE, and a threshold chosen by expected cost.

\- \*\*Decision.\*\* Threshold 0.12, chosen on out-of-fold training predictions to minimise cost (INR 120 per missed cancellation, INR 15 per false alarm). Test cost INR 5,242.5 per 1,000 orders, against INR 7,876 for flagging nothing.

\- \*\*Consequences.\*\* Precision is 0.246, so about three of four flags are false alarms. Each false alarm must be handled with a light action, such as a confirmation message.

\- \*\*Your reasoning.\*\* \[why accepting many false alarms is correct given the cost ratio, and what would change the decision]



\## D3. Stand-in retrieval and a 0.30 similarity threshold for support answers



\- \*\*Context.\*\* The assistant must answer only from the help-centre policies and refuse questions it cannot support. No language model or embedding model can run on this machine.

\- \*\*Options considered.\*\* Sentence embeddings (blocked by the download), BM25, a hybrid, and a language-model answer step (not runnable here).

\- \*\*Decision.\*\* TF-IDF with cosine similarity as the dense stand-in, with the answer returned verbatim from the top policy and a threshold of 0.30, chosen by the tie rule over the threshold sweep.

\- \*\*Consequences.\*\* Nine of 16 golden questions are answered. Seven genuine questions are refused, and "What is the capital of France?" scores 0.344, so it is answered with an unrelated policy at this threshold.

\- \*\*Your reasoning.\*\* \[why 0.30 is preferable to the alternatives, given what each error costs a customer]



\## Risk register



| Risk | Likelihood | Impact | Mitigation in this project |

| --- | --- | --- | --- |

| Input drift in distance (PSI 4.89 in the shifted test) | medium | high: ETA estimates become wrong | KS and PSI monitoring; retraining rule in the Part E report |

| Leakage through `prep\_time\_min` | was high | high: inflated test scores | excluded in the leakage register; caught in EDA |

| Keyword and overlap stubs overstate performance | high | medium: triage and judge look better than they are | disclosed in the README and reports; scores flagged optimistic |

| Unfair false-alarm burden across cities (selection ratio 0.70) | medium | medium | per-city fairness check; per-city thresholds rejected for small samples |

| Prompt injection by rephrasing | medium | high: assistant may reveal rules | two-level input guard; one known miss disclosed |

| Pickled model file runs code when loaded | low | high | load only from this repository; disclosed in the reports |

| Synthetic data does not represent real customers | high | high | disclosed in the privacy section; no real-world claims made |

