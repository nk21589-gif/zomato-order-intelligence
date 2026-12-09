"""Part A report: re-runs the whole Part A pipeline in memory and writes reports/partA_data_audit.md.

Run from the repository root:
    $env:PYTHONPATH="."      (PowerShell)
    python scripts/partA_report.py
It only READS data/*.csv and WRITES reports/partA_data_audit.md.
"""
import numpy as np
import pandas as pd
from scipy import stats
from sklearn.model_selection import train_test_split
from src.cleaning import (CITIES, check_clean, clean_orders, flag_outliers, impute_train_test)

SEED = 42
ALPHA = 0.05
np.random.seed(SEED)


def md_table(df, nd=4):
    """Turn a DataFrame into a Markdown table (no extra library needed)."""
    cols = [str(c) for c in df.columns]
    out = ["| " + " | ".join(cols) + " |", "| " + " | ".join("---" for _ in cols) + " |"]
    for row in df.itertuples(index=False):
        cells = [f"{v:.{nd}f}" if isinstance(v, (float, np.floating)) else str(v) for v in row]
        out.append("| " + " | ".join(cells) + " |")
    return "\n".join(out)


def pf(p):
    p = float(p)
    return "< 1e-300 (underflows to 0.0)" if p == 0 else f"{p:.3e}"


# ---------------- cleaning, split, flag, impute ----------------
raw = pd.read_csv("data/orders.csv", keep_default_na=False, na_values=[""])
clean, log = clean_orders(raw)
check_clean(clean)
train, test = train_test_split(clean, test_size=0.2, random_state=SEED, stratify=clean["cancelled"])
train = train.reset_index(drop=True)
test = test.reset_index(drop=True)
train_f, test_f, fences = flag_outliers(train, test)
iqr = fences["q3"] - fences["q1"]
train_i, test_i, fill = impute_train_test(train_f, test_f)
print("pipeline re-run: clean", len(clean), "| train", len(train_i), "| test", len(test_i))

# ---------------- merge and pandas tables (training set) ----------------
rest = pd.read_csv("data/restaurants.csv")
cust = pd.read_csv("data/customers.csv")
m = train_i.merge(rest, on="restaurant_id", how="left", indicator="_merge_restaurant")
m = m.merge(cust.drop(columns=["city"]), on="customer_id", how="left", indicator="_merge_customer")
assert (m["_merge_restaurant"] != "left_only").all() and (m["_merge_customer"] != "left_only").all()
table1 = (m.groupby(["city", "weather"])
          .agg(mean_delivery_min=("delivery_time_min", "mean"), orders=("delivery_time_min", "size"),
               cancel_rate=("cancelled", "mean")).reset_index())
m["over60"] = m["delivery_time_min"] > 60
table2 = (m.groupby("city")["over60"].mean() * 100).rename("pct_over_60").reset_index()

# ---------------- NumPy recomputation ----------------
dt = m["delivery_time_min"].to_numpy()
ct = m["city"].to_numpy()
wt = m["weather"].to_numpy()
cities = np.array(sorted(set(ct)))
weathers = np.array(["clear", "rain", "heavy_rain"])
city_mask = ct[None, :] == cities[:, None]
pct_np = ((dt[None, :] > 60) & city_mask).sum(axis=1) / city_mask.sum(axis=1) * 100
weather_mask = wt[None, :] == weathers[:, None]
cw_mask = city_mask[:, None, :] & weather_mask[None, :, :]
mat_np = (cw_mask * dt).sum(axis=2) / cw_mask.sum(axis=2)
pct_pd = table2.set_index("city").loc[cities, "pct_over_60"].to_numpy()
mat_pd = table1.pivot(index="city", columns="weather", values="mean_delivery_min").loc[cities, weathers].to_numpy()
d1, d2 = np.abs(pct_np - pct_pd).max(), np.abs(mat_np - mat_pd).max()
assert d1 < 1e-6 and d2 < 1e-6

# ---------------- EDA ----------------
skew = pd.DataFrame({"variable": ["delivery_time_min", "order_value_inr"],
                     "skew_raw": [stats.skew(m.delivery_time_min), stats.skew(m.order_value_inr)],
                     "skew_log": [stats.skew(np.log(m.delivery_time_min)), stats.skew(np.log(m.order_value_inr))]})
skip = ["order_id", "customer_id", "restaurant_id", "delivery_time_min", "cancelled", "refund_issued", "over60"]
num = m.select_dtypes("number").drop(columns=skip, errors="ignore")
corr = num.corrwith(m["delivery_time_min"])
top3 = corr.reindex(corr.abs().sort_values(ascending=False).index).head(3).rename("pearson_r").reset_index()
top3.columns = ["feature", "pearson_r"]

# ---------------- data-quality table (raw file after duplicate removal) ----------------
r = raw.drop_duplicates()
s = r["order_ts"].astype(str).str.strip()
iso = s.str.match(r"^\d{4}-\d{2}-\d{2} ")
ts = pd.Series(pd.NaT, index=s.index, dtype="datetime64[us]")
ts[iso] = pd.to_datetime(s[iso], format="%Y-%m-%d %H:%M")
ts[~iso] = pd.to_datetime(s[~iso], format="%d/%m/%Y %H:%M")
dq = pd.DataFrame([
    ["accuracy", "items = 0 and distance_km = -1 (impossible values)",
     int((r["items"] == 0).sum() + (r["distance_km"] < 0).sum()), "step 4"],
    ["completeness", "text 'NA' in weather + empty distance/prep/load cells",
     int((r["weather"].astype(str).str.strip() == "NA").sum() + r[["distance_km", "prep_time_min", "rider_load"]].isna().sum().sum()),
     "step 2 (NA); the rest by imputation"],
    ["consistency", "dd/mm/YYYY dates + city spelling/case/spaces + value stored as text",
     int(r["order_ts"].astype(str).str.contains("/").sum() + (~r["city"].isin(CITIES)).sum()
         + r["order_value_inr"].astype(str).str.startswith("INR").sum()), "steps 2 and 3"],
    ["timeliness", "timestamps outside 2026-01-01 to 2026-04-30",
     int(((ts < "2026-01-01") | (ts > "2026-04-30 23:59")).sum()), "none found"],
], columns=["dimension", "defect found", "affected rows", "fixed by"])

# ---------------- hypothesis tests (training set) ----------------
clear = m.loc[m.weather == "clear", "delivery_time_min"].sample(500, random_state=SEED)
rain = m.loc[m.weather == "rain", "delivery_time_min"].sample(500, random_state=SEED)
sw_c, sw_r = stats.shapiro(clear), stats.shapiro(rain)
normal = (sw_c.pvalue > ALPHA) and (sw_r.pvalue > ALPHA)
t1 = stats.ttest_ind(clear, rain) if normal else stats.mannwhitneyu(clear, rain, alternative="two-sided")
t1name = "independent t-test" if normal else "Mann-Whitney U"
groups = [g["delivery_time_min"].to_numpy() for _, g in m.groupby("city")]
t2 = stats.f_oneway(*groups) if normal else stats.kruskal(*groups)
t2name = "one-way ANOVA" if normal else "Kruskal-Wallis"
ctab = pd.crosstab(m.payment_mode, m.cancelled)
chi2, p3, dof, exp = stats.chi2_contingency(ctab)
expdf = pd.DataFrame(exp, index=ctab.index, columns=ctab.columns)
x = m.delivery_time_min.to_numpy()
n, xb, sd = len(x), x.mean(), x.std(ddof=1)
half = 1.96 * sd / np.sqrt(n)
ci = (xb - half, xb + half)


def decide(p, yes, no):
    return yes if p < ALPHA else no


# ---------------- write the report ----------------
R = []
R.append("# Part A - Data foundation and statistical audit\n")
R.append("All numbers below are produced by `scripts/partA_report.py` (which re-runs the Part A pipeline). The data were split 80/20 (seed 42, stratified on `cancelled`) **before** any statistic was computed. IQR fences, medians, the weather mode, skewness, correlations and every test use the **training set only**; the test set is only transformed with training-set values.\n")
R.append("## 1. Cleaning-step log\n")
R.append(md_table(pd.DataFrame(log)))
R.append(f"\nThe cleaned row count is **{len(clean)}**. Rows fall only at step 1 (duplicates) and step 4 (impossible values). Missing cells fall at step 1 (the duplicated rows leave), rise at step 2 (the text `NA` becomes a real missing value) and fall slightly at step 4. Step 3 changes only how values are stored, so both counts stay the same.\n")
R.append("## 2. Outliers and imputation\n")
R.append(f"IQR fences on training `order_value_inr`: Q1 = {fences['q1']:.1f}, Q3 = {fences['q3']:.1f}, IQR = {iqr:.1f}, lower = {fences['lower']:.1f}, upper = {fences['upper']:.1f}. The lower fence is negative, so only unusually large baskets are flagged. Flagged rows: train **{int(train_f.is_value_outlier.sum())}**, test **{int(test_f.is_value_outlier.sum())}**. They are flagged, not removed, because Part C needs the extreme baskets.\n")
R.append("Training-set imputation values: " + ", ".join(f"{k} = {v}" for k, v in fill.items()) + ". After imputation both files have 0 missing cells (asserted).\n")
R.append("## 3. Merge and grouped tables (training set)\n")
R.append(f"Left joins with `indicator=`; assertion passed (no `left_only` rows). Merged shape: {m.shape[0]} rows x {m.shape[1]} columns (including the two indicator columns and `over60`).\n")
R.append("**Mean delivery time, orders and cancellation rate by city and weather**\n")
R.append(md_table(table1))
R.append("\n**Percentage of orders over 60 minutes, by city**\n")
R.append(md_table(table2))
R.append(f"\n## 4. NumPy recomputation (boolean masks, no row loops)\n\nMax absolute difference from pandas: percentages {d1:.2e}, 5 x 3 matrix {d2:.2e} (both below 1e-6, asserted).\n")
R.append("5 x 3 matrix of mean delivery time (rows: " + ", ".join(cities) + "; columns: clear, rain, heavy_rain)\n")
R.append(md_table(pd.DataFrame(mat_np, index=cities, columns=weathers).reset_index().rename(columns={"index": "city"})))
R.append("\n## 5. Exploratory analysis (training set)\n")
R.append("**Skewness before and after a natural-log transform**\n")
R.append(md_table(skew))
R.append("\n**Three features most correlated with delivery_time_min**\n")
R.append(md_table(top3))
R.append("\n`prep_time_min` is the realised kitchen time of the same order, which is not known when an estimate is shown, so it must not be a model input (leakage); `avg_prep_min` (the restaurant's average) is known in advance.\n")
R.append("\n**Data-quality table** (defects counted on the raw file after removing duplicates)\n")
R.append(md_table(dq))
R.append(f"\n## 6. Hypothesis tests (training set, alpha = {ALPHA})\n")
R.append(f"### Test 1 - clear vs rain delivery time\n- Shapiro-Wilk (500 rows each, seed 42): clear W = {sw_c.statistic:.4f}, p = {pf(sw_c.pvalue)}; rain W = {sw_r.statistic:.4f}, p = {pf(sw_r.pvalue)}. {'Both look normal' if normal else 'At least one sample departs from normality'}, so the **{t1name}** is used.\n- H0: delivery time is distributed the same in clear and rain weather. H1: it differs.\n- Statistic = {t1.statistic:.4f}, p-value = {pf(t1.pvalue)}.\n- Decision: {decide(t1.pvalue, 'reject H0; rain orders take a different time, so weather belongs in the delivery estimate.', 'fail to reject H0; no evidence that rain changes delivery time.')}\n- Type I error: concluding that rain changes delivery time when it does not (customers get padded estimates for nothing). Type II error: missing a real rain effect (customers get over-optimistic estimates when it rains).\n")
R.append(f"### Test 2 - delivery time across the five cities ({t2name})\n- H0: delivery times are distributed the same in all five cities. H1: at least one city differs.\n- Statistic = {t2.statistic:.4f}, p-value = {pf(t2.pvalue)}.\n- Decision: {decide(t2.pvalue, 'reject H0; cities differ.', 'fail to reject H0. This does not prove the cities are identical; it means no difference was detected, so one model for all cities is reasonable.')}\n")
R.append(f"### Test 3 - payment mode vs cancellation (chi-square of independence)\n- H0: payment mode and cancellation are independent. H1: they are associated.\n- chi2 = {chi2:.4f}, dof = {dof}, p-value = {pf(p3)}.\n- Decision: {decide(p3, 'reject H0; cancellation rates differ by payment mode (cash on delivery has about twice the expected cancellations).', 'fail to reject H0.')}\n\nObserved counts:\n")
R.append(md_table(ctab.reset_index()))
R.append("\nExpected counts under independence:\n")
R.append(md_table(expdf.reset_index(), nd=1))
R.append("\nThis is an association, not proof of cause: other variables such as basket size or distance may drive both payment mode and cancellation.\n")
R.append(f"### Test 4 - 95% confidence interval for the mean delivery time\n- n = {n}, mean = {xb:.3f}, s = {sd:.3f}, standard error = {sd/np.sqrt(n):.4f}, 95% CI = **[{ci[0]:.3f}, {ci[1]:.3f}]** minutes.\n- Interpretation: if the sampling were repeated many times, about 95% of intervals built this way would contain the true mean. It is not a 95% probability statement about this one interval.\n")
with open("reports/partA_data_audit.md", "w", encoding="utf-8") as f:
    f.write("\n".join(R))
print("report written: reports/partA_data_audit.md")
