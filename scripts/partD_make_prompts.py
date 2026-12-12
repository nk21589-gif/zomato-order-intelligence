import json
import os

import pandas as pd

LABELS = ["delivery_delay", "refund", "wrong_item", "payment_failure", "food_quality", "account"]
tickets = pd.read_csv("data/tickets.csv")
evaluation = tickets.sample(100, random_state=42)
eval_texts = set(evaluation["text"])

# six few-shot examples, one per label, with text NOT in the 100 evaluation tickets
examples = []
for label in LABELS:
    pool = sorted(set(tickets.loc[tickets["category"] == label, "text"]) - eval_texts)
    assert len(pool) >= 11, "fewer than 11 unused texts for " + label
    examples.append((pool[0], label))
used = {text for text, _ in examples}
assert used.isdisjoint(eval_texts), "few-shot example appears in the evaluation sample"
print("few-shot examples are text-disjoint from the 100 evaluation tickets")

ROLE = ("You are a support triage assistant for a food-delivery platform. "
        "You read one customer ticket and assign it to exactly one category.")
TASK = "Classify the ticket below into one of the allowed labels."
RULES = ("Allowed labels: " + ", ".join(LABELS) + ".\n"
         "Choose exactly one label. Do not invent new labels.\n"
         "Return only JSON with a single key \"category\", for example: {\"category\": \"refund\"}")

zero = f"{ROLE}\n\nTask: {TASK}\n\n{RULES}\n\nTicket: {{ticket}}\nAnswer:"

shots = "\n".join(
    f"Ticket: {text}\nAnswer: {json.dumps({'category': label})}\n" for text, label in examples)
few = f"{ROLE}\n\nTask: {TASK}\n\n{RULES}\n\nWorked examples:\n{shots}\nTicket: {{ticket}}\nAnswer:"

os.makedirs("prompts", exist_ok=True)
open("prompts/triage_zero_shot.txt", "w", encoding="utf-8").write(zero)
open("prompts/triage_few_shot.txt", "w", encoding="utf-8").write(few)
print("wrote prompts/triage_zero_shot.txt and prompts/triage_few_shot.txt")
print("examples used:", [label for _, label in examples])