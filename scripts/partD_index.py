import json

import chromadb
import numpy as np
from langchain_text_splitters import RecursiveCharacterTextSplitter
from sklearn.feature_extraction.text import TfidfVectorizer

docs = json.load(open("data/help_center.json"))
ids = [d["doc_id"] for d in docs]
policy_text = [d["text"] for d in docs]
indexed = [f"{d['doc_id']}: {d['text']}" for d in docs]

print("longest policy text (chars):", max(len(s) for s in policy_text))
print("longest indexed string (chars):", max(len(s) for s in indexed))

# one document should be one chunk: chunk size 300 is larger than every document
splitter = RecursiveCharacterTextSplitter(chunk_size=300, chunk_overlap=0)
chunks_policy = [len(splitter.split_text(s)) for s in policy_text]
chunks_indexed = [len(splitter.split_text(s)) for s in indexed]
print("documents split into >1 chunk (policy text):", sum(c > 1 for c in chunks_policy),
      "| (indexed string):", sum(c > 1 for c in chunks_indexed))

# stand-in dense vectors: TF-IDF over letter-digit tokens, L2-normalised
vec = TfidfVectorizer(lowercase=True, token_pattern=r"[a-z0-9]+")
X = vec.fit_transform(indexed).toarray()
X = X / np.linalg.norm(X, axis=1, keepdims=True)
assert X.shape[1] == len(vec.vocabulary_)
assert np.allclose(np.linalg.norm(X, axis=1), 1.0, atol=1e-6)
print("vector dimension:", X.shape[1], "| all unit length: True")

# persisted Chroma collection with cosine distance
client = chromadb.PersistentClient(path="chroma_store")
col = client.get_or_create_collection("policies", metadata={"hnsw:space": "cosine"})
col.add(ids=ids, documents=indexed, embeddings=X.tolist(),
        metadatas=[{"category": i.split("-")[1]} for i in ids])
print("collection count:", col.count(), "| space:", col.metadata.get("hnsw:space"))