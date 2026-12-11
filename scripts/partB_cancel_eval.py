import joblib
import pandas as pd
from sklearn.metrics import confusion_matrix, f1_score, precision_score, recall_score

THRESHOLD = 0.12   # from models/cancel_threshold.json

model = joblib.load("models/cancel_pipeline.joblib")
test = pd.read_csv("data/test_imputed.csv")
y = test["cancelled"].to_numpy()
prob = model.predict_proba(test)[:, 1]
pred = (prob >= THRESHOLD).astype(int)

tn, fp, fn, tp = confusion_matrix(y, pred, labels=[0, 1]).ravel()
print("confusion matrix at threshold %.2f" % THRESHOLD)
print("                 pred 0   pred 1")
print("actual 0      %8d %8d" % (tn, fp))
print("actual 1      %8d %8d" % (fn, tp))

# hand check: compute precision, recall and F1 from the four cells
p_hand = tp / (tp + fp)
r_hand = tp / (tp + fn)
f1_hand = 2 * p_hand * r_hand / (p_hand + r_hand)
print("hand:    precision %.6f, recall %.6f, F1 %.6f" % (p_hand, r_hand, f1_hand))
print("library: precision %.6f, recall %.6f, F1 %.6f" % (
    precision_score(y, pred), recall_score(y, pred), f1_score(y, pred)))

five = test[["order_id", "cancelled"]].head(5).copy()
five["probability"] = prob[:5].round(4)
five["class_at_0.12"] = pred[:5]
print(five.to_string(index=False))