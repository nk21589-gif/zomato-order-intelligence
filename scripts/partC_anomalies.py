import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest
from src.cleaning import clean_orders

SEED = 42
raw = pd.read_csv("data/orders.csv", keep_default_na=False, na_values=[""])
clean, _ = clean_orders(raw)
df = clean.copy()
for c in ["distance_km", "prep_time_min", "rider_load"]:
    df[c] = df[c].fillna(df[c].median())          # impute with the median, as the brief asks
truth = set(pd.read_csv("data/anomaly_truth.csv")["order_id"])
is_true = df["order_id"].isin(truth).to_numpy()
print("orders:", len(df), "| true anomalies present after cleaning:", int(is_true.sum()), "of", len(truth))


def score(flag, name):
    tp = int((flag & is_true).sum())
    n = int(flag.sum())
    p = tp / n if n else 0.0
    r = tp / is_true.sum()
    f1 = 2 * p * r / (p + r) if p + r else 0.0
    return {"method": name, "flagged": n, "TP": tp, "precision": round(p, 3),
            "recall": round(r, 3), "F1": round(f1, 3)}


v = df["order_value_inr"]
z = (v - v.mean()) / v.std()
rows = [score(np.abs(z) > 3, "z-score |z| > 3")]

q1, q3 = v.quantile([0.25, 0.75])
iqr = q3 - q1
rows.append(score(((v < q1 - 1.5 * iqr) | (v > q3 + 1.5 * iqr)).to_numpy(), "IQR 1.5 rule"))

feats = ["items", "order_value_inr", "distance_km", "prep_time_min", "rider_load"]
for cont in [0.005, 0.01, 0.02]:
    iso = IsolationForest(contamination=cont, random_state=SEED).fit(df[feats])
    flag = iso.predict(df[feats]) == -1
    rows.append(score(flag, f"isolation forest c={cont}"))

print(pd.DataFrame(rows).to_string(index=False))
print("skewness of order_value_inr (all cleaned orders):", round(float(v.skew()), 3))
print("z-score mean %.1f, sd %.1f" % (v.mean(), v.std()))

