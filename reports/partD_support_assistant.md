\## 1. Ticket triage



\*\*Model used.\*\* The brief's language model (Qwen 2.5, 0.5 billion parameters) needs more free memory than this machine has (about 2 GB free, against the 4 GB threshold in the brief). The brief allows a deterministic stub with the same function signature in that case. The stub is `app/triage.py::classify\_ticket(text, prompt)`, which applies ordered keyword rules and returns valid JSON.



\*\*Prompts.\*\* `prompts/triage\_zero\_shot.txt` and `prompts/triage\_few\_shot.txt` were built and checked. The few-shot examples use six texts that appear in none of the 100 evaluation tickets, and the script asserts this by comparing texts. The stub ignores the prompt, so the zero-shot and few-shot prompts could not be compared. No accuracy is reported for either prompt.



\*\*Results\*\* on the 100 evaluation tickets (`tickets.sample(100, random\_state=42)`):

\- Accuracy 1.000; invalid-output rate 0.000.

\- Per-class precision and recall are 1.000 in every category. The confusion matrix is diagonal (18, 13, 18, 23, 15, 13).



\*\*Caveat.\*\* These numbers are optimistic. I wrote the rules after reading the 30 base complaints, and the tickets are rewordings of those complaints, so keyword matching fits them almost perfectly. The invalid-output rate of zero is true by construction, because the stub always returns valid JSON. A real complaint with new wording would probably be harder to route.

## 2. Retrieval strategies (16 golden questions)

Documents were indexed as "<doc_id>: <text>". The dense retriever uses TF-IDF with cosine similarity as a stand-in for the sentence-embedding model, because the model download was blocked; this is stated in the README. The cross-encoder is also a stand-in: it re-orders the hybrid top 10 by the share of query words found in each document.

| Retriever | Hit@3 | MRR |
| --- | --- | --- |
| dense (TF-IDF cosine) | 0.750 | 0.622 |
| BM25 (own implementation) | 0.750 | 0.622 |
| hybrid (RRF, k = 60) | 0.750 | 0.622 |
| re-ranked (stand-in) | 0.750 | 0.613 |

Three questions are missed by every retriever (rank "miss" in the top 10).

**Failure analysis.**
- Question 5 ("The delivery partner is not picking up calls", expected ZPOL-DL-02): The question says partner and calls where the policy says rider and reached, so the two share no words and the retriever cannot connect them. This is a vocabulary mismatch, which keyword and TF-IDF methods cannot bridge.
- Question 8 ("I want all my personal data erased", expected ZPOL-AC-01): The question asks to erase personal data, but the policy describes an account deletion request, so the shared meaning is hidden behind different words.
- Question 10 ("The dal was spoiled, until when can I complain?", expected ZPOL-QL-01): The question says complain where the policy says complaints, and spoiled does not appear in the policy at all, so a stemmer would fix only one of the two mismatches.

**Re-ranking.** The stand-in re-ranker counts shared query words, so a document that shares only generic words such as order can overtake the correct policy. Word overlap is too blunt to judge relevance on short policies.

## 3. Grounded answers and the similarity guardrail

**Prompt.** `prompts/rag_answer.txt` has a role (policy assistant), the instruction "Answer only using the context below. If the answer is not in the context, say you do not know", the retrieved context and the question. `app/rag.py::answer(question)` retrieves with the dense retriever (the TF-IDF stand-in, chosen because its similarity is needed for the guardrail) and returns the top policy text verbatim, because no language model runs on this machine. Below the threshold it returns exactly "I don't have information about that. Please contact support." without generating.

**Out-of-scope set.** `data/oos_questions.json` has 8 questions: 4 near-domain (for example "Do you deliver to London?") and 4 far-domain (for example "What is the capital of France?").

**Threshold sweep** (similarity = 1 minus the Chroma cosine distance):

| Threshold | Golden answered (of 16) | Out-of-scope refused (of 8) | Combined rate |
| --- | --- | --- | --- |
| 0.25 | 9 | 3 | 0.500 |
| 0.30 | 9 | 4 | 0.542 |
| 0.35 | 7 | 6 | 0.542 |
| 0.40 | 4 | 6 | 0.417 |
| 0.45 | 3 | 8 | 0.458 |
| 0.50 | 1 | 8 | 0.375 |

The highest combined rate is 0.542, reached at both 0.30 and 0.35. By the tie rule, the lower value **0.30** is chosen.

**Why extreme thresholds are harmful.** A threshold that is too high refuses genuine questions: at 0.50 only one of the 16 golden questions is answered, so customers with real policy questions are sent to support. A threshold that is too low lets unrelated questions through: at 0.25 the far-domain question "What is the capital of France?" would be answered with an unrelated payment policy, and at 0.30 it still scores 0.344, which is above the threshold.

**Limitations.** Seven golden questions score below 0.30, mostly because the customer wording differs from the policy wording (question 5 scores 0.000), so no threshold can rescue them. Stop words such as "what", "is" and "the" also match policy text, which lifts unrelated questions such as "What is the capital of France?" to 0.344.

