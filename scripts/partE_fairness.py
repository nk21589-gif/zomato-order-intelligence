import joblib
import numpy as np
import pandas as pd

THRESHOLD = 0.12
model = joblib.load("models/cancel_pipeline.joblib")
test = pd.read_csv("data/test_imputed.csv")
prob = model.predict_proba(test)[:, 1]
test = test.assign(pred=(prob >= THRESHOLD).astype(int))

rows = []
for city, g in test.groupby("city"):
    y, p = g["cancelled"].to_numpy(), g["pred"].to_numpy()
    tp = int(((y == 1) & (p == 1)).sum())
    fp = int(((y == 0) & (p == 1)).sum())
    fn = int(((y == 1) & (p == 0)).sum())
    tn = int(((y == 0) & (p == 0)).sum())
    rows.append({"city": city, "n": len(g), "positives": tp + fn,
                 "selection_rate": round(p.mean(), 4),
                 "TPR": round(tp / (tp + fn), 4) if tp + fn else np.nan,
                 "FPR": round(fp / (fp + tn), 4) if fp + tn else np.nan,
                 "precision": round(tp / (tp + fp), 4) if tp + fp else np.nan})
t = pd.DataFrame(rows)
print(t.to_string(index=False))

sel = t["selection_rate"]
print("demographic parity difference (max - min selection rate): %.4f" % (sel.max() - sel.min()))
print("equal-opportunity difference (max - min TPR): %.4f" % (t["TPR"].max() - t["TPR"].min()))
print("selection ratio (min / max): %.4f  flagged: %s" % (sel.min() / sel.max(), sel.min() / sel.max() < 0.80))