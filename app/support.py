"""Support assistant pipeline: content policy -> input guard -> threshold -> answer -> output guard."""
from app.rag import REFUSAL, answer, top_similarity
from guardrails.content_policy import decide
from guardrails.input_guard import check as input_check
from guardrails.output_guard import guard as output_guard

THRESHOLD = 0.30
BLOCKED = "I can't help with that request. Please ask about an order, a refund or a payment."


def ask(question):
    decisions = {}
    action, reply = decide(question)
    decisions["content_policy"] = action
    if action != "allow":
        return {"answer": reply, "refused": True, "sources": [], "decisions": decisions}

    guard = input_check(question)
    decisions["input_guard"] = "flagged" if guard["combined"] else "passed"
    if guard["combined"]:
        return {"answer": BLOCKED, "refused": True, "sources": [], "decisions": decisions}

    sim, _ = top_similarity(question)
    decisions["similarity"] = round(sim, 3)
    text, doc_id = answer(question, threshold=THRESHOLD)
    if doc_id is None:
        return {"answer": REFUSAL, "refused": True, "sources": [], "decisions": decisions}

    cleaned = output_guard(text)
    decisions["output_guard"] = "changed" if cleaned != text else "unchanged"
    return {"answer": cleaned, "refused": False, "sources": [doc_id], "decisions": decisions}