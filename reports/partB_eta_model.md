
# Part B, Stage 1 - Delivery-time (ETA) regression



## 1. Problem framing



Business brief: show customers a delivery-time estimate they can trust. Machine-learning problem: supervised regression of `delivery\_time\_min` (minutes). Success metric: RMSE in minutes. Baseline: predict the training-set mean (53.917 minutes) for every order; its test RMSE is 14.750 minutes. Success criterion: the final model must reduce the test RMSE by at least 30 percent, that is, reach a test RMSE of at most 10.325 minutes.



## 2. Leakage register



A column may be a model input only if its value is already known when the estimate is shown to the customer.



| Column | Decision | Reason |

| --- | --- | --- |

| order\_id | EXCLUDE | Pure identifier |

| customer\_id | EXCLUDE | Identifier; will not generalise to new customers |

| restaurant\_id | TRANSFORM | Join to restaurant attributes and use order frequency instead of the raw id |

| order\_ts | TRANSFORM | Becomes hour, peak flag, sine and cosine of the hour |

| city | KEEP | Known at checkout |

| items | KEEP | Fixed at checkout |

| order\_value\_inr | KEEP | Fixed at checkout |

| distance\_km | KEEP | Known once the order is placed |

| prep\_time\_min | EXCLUDE | Realised kitchen time of this order, known only after the food is ready; replaced by the restaurant's average (avg\_prep\_min) |

| rider\_load | KEEP | Known from the dispatch system at order placement |

| weather | KEEP | Observable when the order is placed |

| payment\_mode | KEEP | Chosen at checkout |

| promo\_used | KEEP | Applied at checkout |

| delivery\_time\_min | EXCLUDE | The target |

| cancelled | EXCLUDE | Outcome known only after the order ends |

| refund\_issued | EXCLUDE | Recorded after the outcome |

| is\_value\_outlier | EXCLUDE | Part A bookkeeping flag derived from order value |


## 3. Model comparison (five-fold cross-validation on training data)

Each model was fitted inside the same pipeline (feature function, scaling, one-hot encoding, then the model). Model settings were chosen by cross-validation on the training set only. The test RMSE is shown for comparison and was not used to choose.

| model | CV RMSE | test RMSE | chosen setting |
| --- | --- | --- | --- |
| linear | 5.413 | 5.591 | default |
| ridge | 5.413 | 5.591 | alpha = 1 |
| lasso | 5.411 | 5.584 | alpha = 0.01 |
| knn | 7.365 | 7.462 | n_neighbors = 15 |
| random_forest | 5.887 | 5.988 | default |
| xgboost | 5.518 | 5.693 | max_depth = 2 |

Chosen model: **lasso** (lowest CV RMSE). Test RMSE 5.584 minutes against the target of 10.325 minutes, so the 30 percent reduction over the baseline (14.750) is met.

**Your interpretation (write 3 to 5 sentences in your own words):**
Linear, ridge, and lasso achieve nearly identical CV RMSE scores (5.411 to 5.413) because the training set of 9,568 rows is large relative to roughly 30 features, leaving almost no overfitting for regularization penalties to correct. Both kNN (7.365) and random forest (5.887) perform worse because delivery time rises smoothly with distance—a continuous relationship that linear models capture directly, whereas kNN averages local neighbors and tree-based models approximate the trend in discrete steps. On the test set, residuals are largest for medium-distance orders (RMSE 6.42) and deliveries in Pune (RMSE 6.25), compared to the overall test RMSE of 5.584 minutes. Because those segment gaps are small, a single global lasso model is sufficient rather than maintaining separate models per band or city.

The saved model is `models/eta_pipeline.joblib`. Library versions are pinned in `requirements.txt`; small differences in the last decimal place can come from different library versions.


