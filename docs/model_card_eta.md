\# Model card: delivery-time (ETA) model



\*\*Model.\*\* Lasso regression, chosen by 5-fold cross-validation over linear, ridge, lasso, kNN, random forest and XGBoost. Saved as `models/eta\_pipeline.joblib`, version shown by `GET /info`.



\*\*Purpose.\*\* Estimate the delivery time, in minutes, shown to a customer when an order is placed.



\*\*Intended use.\*\* Customer-facing estimates. Not for rider pay, performance review or any decision about an individual worker or customer.



\*\*Training data.\*\* 9,568 cleaned training orders from the synthetic order file, with the 80/20 split, stratified on cancellation, and imputation learned from the training set.



\*\*Inputs.\*\* Items, order value, distance, rider load, weather, payment mode, promo use, city, restaurant attributes and time-of-day features. The realised kitchen time (`prep\_time\_min`) is excluded because it is not known when the estimate is shown.



\*\*Evaluation.\*\* Test RMSE 5.584 minutes, against a baseline of 14.750 minutes and a target of at most 10.325 minutes (a reduction of about 62 percent). Test MAE and R-squared are in `reports/partB\_eta\_model.md`.



\*\*Known limits.\*\* Errors are largest for medium-distance orders (RMSE 6.42) and in Pune (RMSE 6.25). The model cannot see live traffic or kitchen delays. It has not been tested on orders outside the synthetic data.



\*\*Monitoring.\*\* Input drift is checked with the KS test and PSI (`reports/partE\_serving.md`). A significant drift on any input triggers the retraining rule in that report.



\*\*Ownership and review.\*\* \[Name the team or role responsible, and how often the model is reviewed.]

