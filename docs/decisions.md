# Decision records and risk register



D1: When linear, ridge, and lasso sit within 0.002 minutes of each other (with lasso hitting 5.411 CV RMSE and 5.584 test RMSE, well below the 10.325-minute target), extra model complexity buys zero accuracy while adding latency and maintenance overhead. Choosing lasso keeps inference cheap, transparent, and easy to debug while lightly shrinking weak features.

D2: Because a missed cancellation costs INR 120—eight times the INR 15 cost of a false alarm—accepting a 0.246 precision (roughly three false alarms per true catch) at the 0.12 threshold still drops test cost from INR 7,876 to INR 5,242.5 per 1,000 orders. A higher threshold would only make sense if false alarms became much more expensive, such as switching from a lightweight confirmation message to manual agent calls or seeing customers abandon orders due to alert fatigue.

D3: At 0.30, the assistant answers 9 of 16 golden questions while refusing 7 genuine ones and letting through 1 false match (scoring 0.344 on the France question). Lowering the threshold floods customers with unrelated policies—which erodes trust faster than a clear refusal that lets them escalate to human support—while raising it would block too many legitimate answers given the lack of an embedding or language model.


## Risk register



| Risk | Likelihood | Impact | Mitigation in this project |

| --- | --- | --- | --- |

| Input drift in distance (PSI 4.89 in the shifted test) | medium | high: ETA estimates become wrong | KS and PSI monitoring; retraining rule in the Part E report |

| Leakage through `prep_time_min` | was high | high: inflated test scores | excluded in the leakage register; caught in EDA |

| Keyword and overlap stubs overstate performance | high | medium: triage and judge look better than they are | disclosed in the README and reports; scores flagged optimistic |

| Unfair false-alarm burden across cities (selection ratio 0.70) | medium | medium | per-city fairness check; per-city thresholds rejected for small samples |

| Prompt injection by rephrasing | medium | high: assistant may reveal rules | two-level input guard; one known miss disclosed |

| Pickled model file runs code when loaded | low | high | load only from this repository; disclosed in the reports |

| Synthetic data does not represent real customers | high | high | disclosed in the privacy section; no real-world claims made |



