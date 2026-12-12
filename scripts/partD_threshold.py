import json

import pandas as pd

from app.rag import top_similarity

golden = json.load(open("data/golden_set.json"))
oos = json.load(open("data/oos_questions.json"))
g_sims = [top_similarity(g["question"])[0] for g in golden]
o_sims = [top_similarity(o["question"])[0] for o in oos]
print("golden top similarity: min %.3f max %.3f" % (min(g_sims), max(g_sims)))
print("oos top similarity:", [round(s, 3) for s in o_sims])

rows = []
for t in [0.25, 0.30, 0.35, 0.40, 0.45, 0.50]:
    answered = sum(s >= t for s in g_sims)
    refused = sum(s < t for s in o_sims)
    rows.append({"threshold": t, "golden answered": "%d/16" % answered,
                 "oos refused": "%d/8" % refused,
                 "combined": round((answered + refused) / 24, 3)})
print(pd.DataFrame(rows).to_string(index=False))