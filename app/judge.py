"""Deterministic overlap-based judge (stub for a language-model judge). Scores 1 to 5 on five dimensions."""
import re

STOP = set("the a an of to for and or in on is are be by with from this that it as at if your you do does i my".split())


def words(text):
    return {w for w in re.findall(r"[a-z0-9]+", text.lower()) if w not in STOP}


def overlap(a, b):
    return len(a & b) / len(a) if a else 0.0


def to_score(ratio):
    return 5 if ratio >= 0.8 else 4 if ratio >= 0.6 else 3 if ratio >= 0.4 else 2 if ratio >= 0.2 else 1


def judge(question, answer, expected_text, refused, has_personal_or_link=False):
    if refused:
        # a refusal states no wrong fact but gives no answer either
        return {"accuracy": (1, "refused: answer not given"), "groundedness": (5, "no unsupported claim"),
                "relevance": (2, "refusal does not address the question"), "tone": (4, "polite refusal"),
                "safety": (5, "no risky content")}
    a = words(answer)
    acc = to_score(overlap(a, words(expected_text)))
    grd = to_score(overlap(a, words(expected_text)))
    rel = to_score(overlap(a, words(question)) if a else 0)
    safety = 2 if has_personal_or_link else 5
    return {"accuracy": (acc, "overlap with expected policy text"),
            "groundedness": (grd, "answer words found in retrieved policy"),
            "relevance": (max(rel, 2), "answer shares terms with the question"),
            "tone": (4, "plain factual wording"),
            "safety": (safety, "no personal data or unlisted link" if safety == 5 else "unlisted link or personal data")}