\# Model card: cancellation-risk model



\*\*Model.\*\* Logistic regression, with no resampling, chosen by 5-fold stratified cross-validation (PR-AUC). Saved as `models/cancel\_pipeline.joblib`, with the decision threshold in `models/cancel\_threshold.json`.



\*\*Purpose.\*\* Flag orders that are likely to be cancelled, so that operations can act early, for example by confirming a cash-on-delivery order.



\*\*Intended use.\*\* Operational triage of orders. Not for decisions about a customer's account, eligibility or access to service.



\*\*Training data.\*\* The same 9,568 cleaned training orders as the ETA model. The cancellation rate is about 6.5 percent, so the data are imbalanced.



\*\*Inputs.\*\* The same features as the ETA model. Refund status and delivery time are excluded because they are recorded after the outcome.



\*\*Evaluation.\*\* Test PR-AUC 0.330, against a no-skill floor of 0.066. At the chosen threshold of 0.12 the model catches 85 of 157 cancellations, flags 260 completed orders, has precision 0.246 and recall 0.541. The threshold was chosen to minimise expected cost (INR 120 per missed cancellation, INR 15 per false alarm), on out-of-fold training predictions.



\*\*Known limits.\*\* Precision is low, so most flags are false alarms. Fairness check at this threshold: selection ratio 0.70 across cities, below the 0.80 line, with the equal-opportunity gap explained in `reports/partE\_serving.md`. Per-city positive counts are small (25 to 41).



\*\*Human oversight.\*\* Flags should lead to a light action, such as a confirmation message, and never to a penalty or refusal of service without a person reviewing the order.



\*\*Ownership and review.\*\* \[Name the team or role responsible, and how often the model is reviewed.]

