import json

import pandas as pd

from app.judge import judge
from app.retrieval import dense
from app.support import ask

golden = json.load(open("data/golden_set.json"))
policy = {d["doc_id"]: d["text"] for d in json.load(open("data/help_center.json"))}
rows, scores = [], []
for i, g in enumerate(golden, start=1):
    q, expected = g["question"], g["expected_doc_id"]
    result = ask(q)
    hit3 = expected in dense(q, 3)
    scored = judge(q, result["answer"], policy[expected], result["refused"])
    scores.append({k: v[0] for k, v in scored.items()})
    rows.append({"q": i, "retrieval hit@3": "yes" if hit3 else "no",
                 "threshold": "refused" if result["refused"] else "answered",
                 "accuracy score": scored["accuracy"][0]})
print(pd.DataFrame(scores).mean().round(2).to_string())
print(pd.DataFrame(rows).to_string(index=False))