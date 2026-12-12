"""Deterministic keyword stub for ticket triage (same signature as the LLM classifier).

classify_ticket(text, prompt) ignores the prompt; it exists so the rest of the app
can call the same function whether the language model or the stub is in use.
"""
import json

LABELS = ["delivery_delay", "refund", "wrong_item", "payment_failure", "food_quality", "account"]

# checks run in order: the first rule that matches decides the label
RULES = [
    ("payment_failure", ["deducted", "charged", "debited", "payment", "declined"]),
    ("refund", ["refund", "money back", "reimburse"]),
    ("account", ["log in", "delete my account", "phone number", "otp", "address", "account"]),
    ("wrong_item", ["wrong", "missing", "different", "someone else", "half of the items"]),
    ("food_quality", ["cold", "stale", "tasted", "hair", "soggy", "oily", "smelled", "undercooked", "poor quality"]),
    ("delivery_delay", ["late", "reached", "arrived", "time", "waiting", "hour"]),
]


def classify_ticket(text, prompt=None):
    t = text.lower()
    for label, words in RULES:
        if any(w in t for w in words):
            return json.dumps({"category": label})
    return json.dumps({"category": "delivery_delay"})   # default when no rule matches