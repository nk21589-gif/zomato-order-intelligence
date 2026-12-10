\# Part B, Stage 1 - Delivery-time (ETA) regression



\## 1. Problem framing



Business brief: show customers a delivery-time estimate they can trust. Machine-learning problem: supervised regression of `delivery\_time\_min` (minutes). Success metric: RMSE in minutes. Baseline: predict the training-set mean (53.917 minutes) for every order; its test RMSE is 14.750 minutes. Success criterion: the final model must reduce the test RMSE by at least 30 percent, that is, reach a test RMSE of at most 10.325 minutes.



\## 2. Leakage register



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

