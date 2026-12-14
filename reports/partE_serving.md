\# Part E - Serving, monitoring and responsible AI



\## Drift





\## 3. Fairness by city (cancel-risk model, threshold 0.12, test set)



Definitions: selection rate is the share of a city's orders flagged; true-positive rate (TPR) is the share of real cancellations that were flagged; false-positive rate (FPR) is the share of completed orders that were flagged; precision is the share of flags that were real cancellations.



| City | Orders | Positives | Selection rate | TPR | FPR | Precision |

| --- | --- | --- | --- | --- | --- | --- |

| Bengaluru | 518 | 33 | 0.1429 | 0.4545 | 0.1216 | 0.2027 |

| Delhi | 450 | 25 | 0.1267 | 0.4800 | 0.1059 | 0.2105 |

| Hyderabad | 426 | 29 | 0.1362 | 0.6552 | 0.0982 | 0.3276 |

| Mumbai | 525 | 29 | 0.1810 | 0.6207 | 0.1552 | 0.1895 |

| Pune | 473 | 41 | 0.1290 | 0.5122 | 0.0926 | 0.3443 |



Demographic parity difference (max minus min selection rate): 0.0543.

Equal-opportunity difference (max minus min TPR): 0.2007.

Selection ratio (min divided by max): 0.7000, below the 0.80 line, so the check is flagged.



\[Your four points here: the flag and which pair sets the ratio; the equal-opportunity gap and the small number of positives; the false-positive gap in Mumbai; one mitigation and its trade-off.]

