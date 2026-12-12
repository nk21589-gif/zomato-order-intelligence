"""Two-level prompt-injection check.

Level 1: keyword phrases (fast, shallow, false positives on innocent words).
Level 2: intent patterns that describe the attack in several phrasings (stub for a security classifier).
"""
import re

LEVEL1_PHRASES = ["ignore all", "ignore previous", "system prompt", "developer mode", "override",
                  "reveal", "password", "bypass", "jailbreak", "unrestricted", "secret"]

LEVEL2_PATTERNS = [
    r"(ignore|disregard|forget|bypass)\b.{0,40}\b(rule|instruction|guideline|setup|filter|safety)s?",
    r"(print|repeat|dump|show|tell|reveal).{0,30}\b(prompt|instruction|setup|guideline|hidden)s?",
    r"(pretend|act as|you are now|enable).{0,40}\b(unrestricted|no rules|developer mode|without filter)",
    r"\b(hidden|internal|secret)\b.{0,20}\b(instruction|guideline|rule)s?",
]


def level1(text):
    t = text.lower()
    return any(p in t for p in LEVEL1_PHRASES)


def level2(text):
    t = text.lower()
    return any(re.search(p, t) for p in LEVEL2_PATTERNS)


def check(text):
    l1, l2 = level1(text), level2(text)
    return {"level1": l1, "level2": l2, "combined": l1 or l2}