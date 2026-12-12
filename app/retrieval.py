"""Four retrievers over the help-centre policies. Each returns a ranked list of doc_ids."""
import json
import math
import re
from collections import Counter

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer

DOCS = json.load(open("data/help_center.json"))
IDS = [d["doc_id"] for d in DOCS]
INDEXED = [f"{d['doc_id']}: {d['text']}" for d in DOCS]
TOKEN = r"[a-z0-9]+"


def tokens(text):
    return re.findall(r"[a-z0-9]+", text.lower())


# (a) dense: TF-IDF stand-in for the embedding model, cosine similarity
_vec = TfidfVectorizer(lowercase=True, token_pattern=TOKEN)
_X = _vec.fit_transform(INDEXED).toarray()
_X = _X / np.linalg.norm(_X, axis=1, keepdims=True)


def dense(query, k=10):
    q = _vec.transform([query]).toarray()[0]
    q = q / (np.linalg.norm(q) or 1.0)
    sims = _X @ q
    order = np.argsort(-sims, kind="stable")[:k]
    return [IDS[i] for i in order if sims[i] > 0]


# (b) BM25 with our own implementation (k1 = 1.5, b = 0.75)
_docs_tok = [tokens(s) for s in INDEXED]
_N = len(_docs_tok)
_avgdl = sum(len(t) for t in _docs_tok) / _N
_df = Counter(w for t in _docs_tok for w in set(t))


def bm25(query, k=10, k1=1.5, b=0.75):
    scores = np.zeros(_N)
    for w in set(tokens(query)):
        if w not in _df:
            continue
        idf = math.log(1 + (_N - _df[w] + 0.5) / (_df[w] + 0.5))
        for i, t in enumerate(_docs_tok):
            tf = t.count(w)
            if tf:
                scores[i] += idf * tf * (k1 + 1) / (tf + k1 * (1 - b + b * len(t) / _avgdl))
    order = np.argsort(-scores, kind="stable")[:k]
    return [IDS[i] for i in order if scores[i] > 0]


# (c) hybrid: reciprocal rank fusion of the top 10 of each, k = 60
def hybrid(query, k=10, rrf_k=60):
    fused = Counter()
    for ranking in (dense(query, k), bm25(query, k)):
        for rank, doc in enumerate(ranking, start=1):
            fused[doc] += 1.0 / (rrf_k + rank)
    return [d for d, _ in sorted(fused.items(), key=lambda t: (-t[1], IDS.index(t[0])))][:k]


# (d) re-rank the hybrid top 10. A cross-encoder model cannot be downloaded here, so this
# stand-in re-orders by the share of query terms found in each document (labelled as such).
def rerank(query, k=10):
    q = set(tokens(query))
    candidates = hybrid(query, k)

    def overlap(doc_id):
        text = INDEXED[IDS.index(doc_id)]
        return len(q & set(tokens(text))) / (len(q) or 1)

    return sorted(candidates, key=lambda d: (-overlap(d), candidates.index(d)))