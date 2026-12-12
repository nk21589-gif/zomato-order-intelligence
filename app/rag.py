"""Grounded answers with a similarity-threshold guardrail."""
import chromadb
import numpy as np

from app.retrieval import DOCS, IDS, INDEXED, _X, _vec

REFUSAL = "I don't have information about that. Please contact support."
PROMPT = open("prompts/rag_answer.txt", encoding="utf-8").read()

# in-memory Chroma collection over the same TF-IDF vectors as the dense retriever
_client = chromadb.EphemeralClient()
_col = _client.get_or_create_collection("policies_mem", metadata={"hnsw:space": "cosine"})
_col.add(ids=IDS, documents=INDEXED, embeddings=_X.tolist())


def top_similarity(question):
    """Cosine similarity of the best policy: 1 - distance from the Chroma collection."""
    q = _vec.transform([question]).toarray()[0]
    q = q / (np.linalg.norm(q) or 1.0)
    res = _col.query(query_embeddings=[q.tolist()], n_results=1)
    return 1.0 - res["distances"][0][0], res["ids"][0][0]


def answer(question, threshold=0.30):
    sim, best_id = top_similarity(question)
    if sim < threshold:
        return REFUSAL, None                       # guardrail: refuse without generating
    context = next(d["text"] for d in DOCS if d["doc_id"] == best_id)
    prompt = PROMPT.format(context=f"[{best_id}] {context}", question=question)
    # stub generator: returns the top retrieved policy text verbatim (no LLM available)
    return context, best_id