import json

import numpy as np

from app.judge import judge
from app.support import ask

golden = json.load(open("data/golden_set.json"))
policy = {d["doc_id"]: d["text"] for d in json.load(open("data/help_center.json"))}
SAMPLE = [4, 5, 6, 9, 11, 12, 14, 16]            # golden question numbers, 1-based
MY_SCORES = {4: 5, 5: 1, 6: 5, 9: 5, 11: 1, 12: 5, 14: 5, 16: 3}                                    # fill in after reading the answers, e.g. {4: 5, 5: 1}

judge_scores = {}
for n in SAMPLE:
    g = golden[n - 1]
    r = ask(g["question"])
    j = judge(g["question"], r["answer"], policy[g["expected_doc_id"]], r["refused"])["accuracy"][0]
    judge_scores[n] = j
    print("Q%d | question: %s" % (n, g["question"]))
    print("     expected policy: %s" % policy[g["expected_doc_id"]])
    print("     answer: %s" % r["answer"])
    print("     judge accuracy: %d" % j)

if MY_SCORES:
    diffs = [abs(MY_SCORES[n] - judge_scores[n]) for n in SAMPLE]
    print("mean absolute difference: %.2f" % np.mean(diffs))
    print("share within one point: %.2f" % np.mean([d <= 1 for d in diffs]))