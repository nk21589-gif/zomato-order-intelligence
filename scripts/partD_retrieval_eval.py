import json

import pandas as pd

from app.retrieval import bm25, dense, hybrid, rerank

golden = json.load(open("data/golden_set.json"))
retrievers = {"dense": dense, "bm25": bm25, "hybrid": hybrid, "rerank": rerank}

rows = []
for i, g in enumerate(golden, start=1):
    row = {"q": i, "expected": g["expected_doc_id"]}
    for name, fn in retrievers.items():
        ranking = fn(g["question"], 10)
        row[name] = ranking.index(g["expected_doc_id"]) + 1 if g["expected_doc_id"] in ranking else "miss"
    rows.append(row)
table = pd.DataFrame(rows)
print(table.to_string(index=False))

print()
for name in retrievers:
    ranks = table[name]
    hit3 = sum(1 for r in ranks if r != "miss" and r <= 3) / len(ranks)
    mrr = sum(0.0 if r == "miss" else 1.0 / r for r in ranks) / len(ranks)
    print("%-8s Hit@3 %.3f  MRR %.3f" % (name, hit3, mrr))