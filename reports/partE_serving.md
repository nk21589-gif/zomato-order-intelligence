# Part E - Serving, monitoring and responsible AI



## Drift





## 3. Fairness by city (cancel-risk model, threshold 0.12, test set)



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



The system fails the fairness check, because the selection ratio is 0.70, below the 0.80 line. This ratio is set by comparing Delhi, which has the lowest selection rate at 12.7 percent, against Mumbai, which has the highest at 18.1 percent of orders.



Across cities, the true-positive rate varies by 20.1 percentage points, ranging from 0.45 in Bengaluru to 0.66 in Hyderabad. This equal-opportunity gap should be read cautiously, because the positive counts are small (33 in Bengaluru, 25 in Delhi). A single correctly flagged order moves a city's true-positive rate by about 3 points, and a 95 percent confidence interval around a rate of 0.60 with 29 positives spans about ±18 points. Much of the observed spread may therefore be sampling noise rather than systematic disparity.



On the error side, Mumbai has the highest false-positive rate at 0.155, so customers there receive the largest share of unnecessary confirmation messages.



One mitigation is a separate probability threshold per city, so that each city reaches a comparable true-positive rate. It has three trade-offs: it breaks the single cost-based business rule, it raises false alarms in cities given lower cutoffs, and it overfits thresholds to small samples. The most serious is sample instability: fitting a separate boundary on 25 to 41 positives per city risks tuning to noise, which would degrade calibration once the system serves live traffic.





\## Privacy



The data are synthetic: no names, phone numbers, email addresses, street addresses or card numbers appear in any file. The table classifies each column as a real deployment would, and records how the models and logs handle it.



\*\*orders.csv\*\*



| Column | What it holds | Personal or sensitive? | Used by | Handling |

| --- | --- | --- | --- | --- |

| order\_id | order number | pseudonymous identifier | join key only | never logged |

| customer\_id | customer number | pseudonymous; personal when combined with other columns | Part C join only; not a model input | never logged; excluded from API inputs |

| restaurant\_id | restaurant number | business identifier | restaurant join (cuisine, rating, average prep time) | kept; not personal |

| order\_ts | time of order | quasi-identifier with city | hour features (hour, peak flag) | only the derived features are used; raw time is not logged |

| city | city name | quasi-identifier (city level only) | categorical feature | city level only; no addresses |

| items | basket size | not personal | feature | kept |

| order\_value\_inr | basket value | financial | feature | not logged raw |

| distance\_km | distance to customer | location-derived; quasi-identifier | feature | no addresses stored |

| prep\_time\_min | realised kitchen time | not personal | excluded (leakage) | not a model input |

| rider\_load | orders on the rider | operational; no rider identity | feature | rider identity never recorded |

| weather | weather category | not personal | feature | kept |

| payment\_mode | payment method | financial behaviour | cancel-risk feature | categories only; no account details |

| promo\_used | promo flag | behavioural | feature | kept |

| delivery\_time\_min | delivery duration | outcome | ETA target | not a feature; not logged |

| cancelled | cancellation flag | outcome | cancel-risk target | not a feature; not logged |

| refund\_issued | refund flag | outcome; financial | excluded (leakage) | not a feature |



\*\*customers.csv\*\* (used in Part C segmentation only, not by the API)



| Column | What it holds | Personal or sensitive? | Used by | Handling |

| --- | --- | --- | --- | --- |

| customer\_id | customer number | pseudonymous | Part C | not logged |

| city | city name | quasi-identifier | Part C | city level only |

| monthly\_orders | order frequency | behavioural | Part C segments | aggregated only |

| avg\_order\_value\_inr | average spend | financial behaviour | Part C segments | aggregated only |

| promo\_share | share of promo orders | behavioural | Part C segments | aggregated only |

| late\_night\_share | share of late orders | behavioural; reveals routine | Part C segments | aggregated only; never shown per customer |



\*\*Logging.\*\* Each line of `logs/predictions.jsonl` holds a timestamp, a model version, an endpoint, the prediction, a confidence value and a latency. The raw order is never written. The test `contains raw order keys: False` checks this on every run.



\*\*Outputs.\*\* The output guard masks email addresses, ten-digit phone numbers and sixteen-digit card numbers in support answers, and removes links to domains not on the allow-list.



\*\*Limits.\*\* The privacy analysis assumes the data are synthetic. A real deployment would also need consent, retention limits and access controls, which this project does not implement.


## Privacy

The data are synthetic: no names, phone numbers, email addresses, street addresses or card numbers appear in any file. The table classifies each column as a real deployment would, and records how the models and logs handle it.

**orders.csv**

| Column | What it holds | Personal or sensitive? | Used by | Handling |
| --- | --- | --- | --- | --- |
| order_id | order number | pseudonymous identifier | join key only | never logged |
| customer_id | customer number | pseudonymous; personal when combined with other columns | Part C join only; not a model input | never logged; excluded from API inputs |
| restaurant_id | restaurant number | business identifier | restaurant join (cuisine, rating, average prep time) | kept; not personal |
| order_ts | time of order | quasi-identifier with city | hour features (hour, peak flag) | only derived features are used; raw time is not logged |
| city | city name | quasi-identifier (city level only) | categorical feature | city level only; no addresses |
| items | basket size | not personal | feature | kept |
| order_value_inr | basket value | financial | feature | not logged raw |
| distance_km | distance to customer | location-derived; quasi-identifier | feature | no addresses stored |
| prep_time_min | realised kitchen time | not personal | excluded (leakage) | not a model input |
| rider_load | orders on the rider | operational; no rider identity | feature | rider identity never recorded |
| weather | weather category | not personal | feature | kept |
| payment_mode | payment method | financial behaviour | cancel-risk feature | categories only; no account details |
| promo_used | promo flag | behavioural | feature | kept |
| delivery_time_min | delivery duration | outcome | ETA target | not a feature; not logged |
| cancelled | cancellation flag | outcome | cancel-risk target | not a feature; not logged |
| refund_issued | refund flag | outcome; financial | excluded (leakage) | not a feature |

**customers.csv** (used in Part C segmentation only, not by the API)

| Column | What it holds | Personal or sensitive? | Used by | Handling |
| --- | --- | --- | --- | --- |
| customer_id | customer number | pseudonymous | Part C | not logged |
| city | city name | quasi-identifier | Part C | city level only |
| monthly_orders | order frequency | behavioural | Part C segments | aggregated only |
| avg_order_value_inr | average spend | financial behaviour | Part C segments | aggregated only |
| promo_share | share of promo orders | behavioural | Part C segments | aggregated only |
| late_night_share | share of late orders | behavioural; reveals routine | Part C segments | aggregated only; never shown per customer |

**Logging.** Each line of `logs/predictions.jsonl` holds a timestamp, a model version, an endpoint, the prediction, a confidence value and a latency. The raw order is never written. The test `contains raw order keys: False` checks this on every run.

**Outputs.** The output guard masks email addresses, ten-digit phone numbers and sixteen-digit card numbers in support answers, and removes links to domains not on the allow-list.

**Limits.** The privacy analysis assumes the data are synthetic. A real deployment would also need consent, retention limits and access controls, which this project does not implement.

## Human oversight for cancel-risk bands

The bands use the saved probability and the threshold file. Counts come from the 2,392 test orders, so the rates in the top bands rest on small numbers (20 orders in the highest band).

| Probability band | Test orders | Share of orders | Actual cancellations | Cancel rate in band | Action | Reviewer |
| --- | --- | --- | --- | --- | --- | --- |
| below 0.12 | 2,047 | 85.6% | 72 | 3.5% | no action; order proceeds | none |
| 0.12 to below 0.30 | 270 | 11.3% | 49 | 18.1% | confirmation message to the customer | automated; no person |
| 0.30 to below 0.50 | 55 | 2.3% | 23 | 41.8% | review by operations before the order is dispatched | operations analyst |
| 0.50 and above | 20 | 0.8% | 13 | 65.0% | priority review by operations within the same shift | operations lead |

**Rules that apply to every band.**
- A flag never leads to a refusal of service, a penalty or a change to a customer's account. Those decisions need a person and a separate policy.
- The confirmation message must not reveal the risk score.
- Any reviewer can override the flag, and every override is logged with a reason.

**What the table does not solve.** 72 of the 157 cancellations (46 percent) fall in the no-action band. The threshold accepts that trade-off because a missed cancellation costs more than a false alarm, but operations should know that the model will not catch nearly half of cancellations.

**Review.** Operations analysts review the 0.30 to 0.50 band daily. The operations lead reviews the priority band each shift and checks the band cancel rates monthly against the test figures above. If a band's observed cancel rate moves outside the range in this table for two consecutive months, the threshold is reviewed.
