import json

import pandas as pd
from sklearn.metrics import accuracy_score, confusion_matrix, precision_recall_fscore_support

from app.triage import LABELS, classify_ticket

tickets = pd.read_csv("data/tickets.csv")
ev = tickets.sample(100, random_state=42)

raw = [classify_ticket(text) for text in ev["text"]]
invalid = 0
pred = []
for out in raw:
    try:
        label = json.loads(out)["category"]
        if label not in LABELS:
            invalid += 1
            label = "invalid"
    except (ValueError, KeyError):
        invalid += 1
        label = "invalid"
    pred.append(label)

y = ev["category"].tolist()
print("stub accuracy: %.3f" % accuracy_score(y, pred))
print("invalid-output rate: %.3f" % (invalid / len(y)))
p, r, _, n = precision_recall_fscore_support(y, pred, labels=LABELS, zero_division=0)
for i, label in enumerate(LABELS):
    print("%-16s precision %.3f recall %.3f n %d" % (label, p[i], r[i], n[i]))
print(pd.DataFrame(confusion_matrix(y, pred, labels=LABELS), index=LABELS, columns=LABELS).to_string())