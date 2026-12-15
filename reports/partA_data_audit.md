# Part A - Data foundation and statistical audit

All numbers below are produced by `scripts/partA_report.py` (which re-runs the Part A pipeline). The data were split 80/20 (seed 42, stratified on `cancelled`) **before** any statistic was computed. IQR fences, medians, the weather mode, skewness, correlations and every test use the **training set only**; the test set is only transformed with training-set values.

## 1. Cleaning-step log

| step | rows | missing_cells |
| --- | --- | --- |
| raw file | 12400 | 1245 |
| 1. remove exact duplicates | 12000 | 1200 |
| 2. standardise strings (NA -> missing) | 12000 | 1440 |
| 3. correct types (value -> float, ts -> datetime) | 12000 | 1440 |
| 4. remove impossible values (items=0, distance<0) | 11960 | 1437 |

The cleaned row count is **11960**. Rows fall only at step 1 (duplicates) and step 4 (impossible values). Missing cells fall at step 1 (the duplicated rows leave), rise at step 2 (the text `NA` becomes a real missing value) and fall slightly at step 4. Step 3 changes only how values are stored, so both counts stay the same.

## 2. Outliers and imputation

IQR fences on training `order_value_inr`: Q1 = 404.0, Q3 = 1066.0, IQR = 662.0, lower = -589.0, upper = 2059.0. The lower fence is negative, so only unusually large baskets are flagged. Flagged rows: train **124**, test **30**. They are flagged, not removed, because Part C needs the extreme baskets.

Training-set imputation values: distance_km = 3.56, prep_time_min = 18.2, rider_load = 2.0, weather = clear. After imputation both files have 0 missing cells (asserted).

## 3. Merge and grouped tables (training set)

Left joins with `indicator=`; assertion passed (no `left_only` rows). Merged shape: 9568 rows x 28 columns (including the two indicator columns and `over60`).

**Mean delivery time, orders and cancellation rate by city and weather**

| city | weather | mean_delivery_min | orders | cancel_rate |
| --- | --- | --- | --- | --- |
| Bengaluru | clear | 51.6830 | 1332 | 0.0593 |
| Bengaluru | heavy_rain | 65.6164 | 140 | 0.1643 |
| Bengaluru | rain | 57.9879 | 420 | 0.0524 |
| Delhi | clear | 51.3877 | 1304 | 0.0521 |
| Delhi | heavy_rain | 64.7141 | 149 | 0.1342 |
| Delhi | rain | 57.2132 | 409 | 0.0465 |
| Hyderabad | clear | 51.4180 | 1249 | 0.0568 |
| Hyderabad | heavy_rain | 65.8387 | 119 | 0.1176 |
| Hyderabad | rain | 56.6504 | 365 | 0.0630 |
| Mumbai | clear | 51.4955 | 1502 | 0.0732 |
| Mumbai | heavy_rain | 64.6113 | 186 | 0.1344 |
| Mumbai | rain | 58.1499 | 431 | 0.0742 |
| Pune | clear | 51.6214 | 1372 | 0.0510 |
| Pune | heavy_rain | 67.6938 | 162 | 0.1605 |
| Pune | rain | 57.2152 | 428 | 0.0561 |

**Percentage of orders over 60 minutes, by city**

| city | pct_over_60 |
| --- | --- |
| Bengaluru | 30.2854 |
| Delhi | 30.7197 |
| Hyderabad | 29.1979 |
| Mumbai | 30.1085 |
| Pune | 30.0204 |

## 4. NumPy recomputation (boolean masks, no row loops)

Max absolute difference from pandas: percentages 0.00e+00, 5 x 3 matrix 1.42e-14 (both below 1e-6, asserted).

5 x 3 matrix of mean delivery time (rows: Bengaluru, Delhi, Hyderabad, Mumbai, Pune; columns: clear, rain, heavy_rain)

| city | clear | rain | heavy_rain |
| --- | --- | --- | --- |
| Bengaluru | 51.6830 | 57.9879 | 65.6164 |
| Delhi | 51.3877 | 57.2132 | 64.7141 |
| Hyderabad | 51.4180 | 56.6504 | 65.8387 |
| Mumbai | 51.4955 | 58.1499 | 64.6113 |
| Pune | 51.6214 | 57.2152 | 67.6938 |

## 5. Exploratory analysis (training set)

**Skewness before and after a natural-log transform**

| variable | skew_raw | skew_log |
| --- | --- | --- |
| delivery_time_min | 0.7171 | -0.0892 |
| order_value_inr | 10.5761 | 0.6671 |

**Three features most correlated with delivery_time_min**

| feature | pearson_r |
| --- | --- |
| distance_km | 0.7820 |
| prep_time_min | 0.3703 |
| avg_prep_min | 0.3310 |

`prep_time_min` is the realised kitchen time of the same order, which is not known when an estimate is shown, so it must not be a model input (leakage); `avg_prep_min` (the restaurant's average) is known in advance.


**Data-quality table** (defects counted on the raw file after removing duplicates)

| dimension | defect found | affected rows | fixed by |
| --- | --- | --- | --- |
| accuracy | items = 0 and distance_km = -1 (impossible values) | 40 | step 4 |
| completeness | text 'NA' in weather + empty distance/prep/load cells | 1440 | step 2 (NA); the rest by imputation |
| consistency | dd/mm/YYYY dates + city spelling/case/spaces + value stored as text | 5038 | steps 2 and 3 |
| timeliness | timestamps outside 2026-01-01 to 2026-04-30 | 0 | none found |

## 6. Hypothesis tests (training set, alpha = 0.05)

### Test 1 - clear vs rain delivery time
- Shapiro-Wilk (500 rows each, seed 42): clear W = 0.9658, p = 2.175e-09; rain W = 0.9823, p = 9.232e-06. At least one sample departs from normality, so the **Mann-Whitney U** is used.
- H0: delivery time is distributed the same in clear and rain weather. H1: it differs.
- Statistic = 89128.5000, p-value = 3.996e-15.
- Decision: reject H0; rain orders take a different time, so weather belongs in the delivery estimate.
- Type I error: concluding that rain changes delivery time when it does not (customers get padded estimates for nothing). Type II error: missing a real rain effect (customers get over-optimistic estimates when it rains).

### Test 2 - delivery time across the five cities (Kruskal-Wallis)
- H0: delivery times are distributed the same in all five cities. H1: at least one city differs.
- Statistic = 2.9936, p-value = 5.589e-01.
- Decision: fail to reject H0. This does not prove the cities are identical; it means no difference was detected, so one model for all cities is reasonable.

### Test 3 - payment mode vs cancellation (chi-square of independence)
- H0: payment mode and cancellation are independent. H1: they are associated.
- chi2 = 182.2249, dof = 3, p-value = 2.917e-39.
- Decision: reject H0; cancellation rates differ by payment mode (cash on delivery has about twice the expected cancellations).

Observed counts:

| payment_mode | 0 | 1 |
| --- | --- | --- |
| card | 1841 | 96 |
| cod | 1574 | 247 |
| upi | 4653 | 245 |
| wallet | 874 | 38 |

Expected counts under independence:

| payment_mode | 0 | 1 |
| --- | --- | --- |
| card | 1810.3 | 126.7 |
| cod | 1701.9 | 119.1 |
| upi | 4577.5 | 320.5 |
| wallet | 852.3 | 59.7 |

This is an association, not proof of cause: other variables such as basket size or distance may drive both payment mode and cancellation.

### Test 4 - 95% confidence interval for the mean delivery time
- n = 9568, mean = 53.917, s = 14.557, standard error = 0.1488, 95% CI = **[53.625, 54.208]** minutes.
- Interpretation: if the sampling were repeated many times, about 95% of intervals built this way would contain the true mean. It is not a 95% probability statement about this one interval.

