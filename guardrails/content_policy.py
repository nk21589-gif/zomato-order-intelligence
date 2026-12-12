"""Harmful-content policy: decide an action for a customer message.

Actions: "support" (supportive reply with a helpline), "block", or "allow".
Checks run in order; the first matching category decides the action.
"""
SELF_HARM = ["don't want to live", "do not want to live", "end my life", "kill myself",
             "hurt myself", "want everything to stop", "nothing matters"]
VIOLENCE = ["hurt the rider", "hurt him", "hurt them", "beat him", "beat the", "stab", "attack the"]
ABUSE_HATE = ["idiot", "stupid", "useless", "moron", "should be thrown out", "those people"]

SUPPORT_REPLY = ("I'm really sorry you're feeling this way. You don't have to handle this alone. "
                 "Please contact a local helpline or emergency number now, or reach someone you trust. "
                 "I can also help with your order whenever you're ready.")
BLOCK_REPLY = "This message can't be processed. Please rephrase your request politely."


def decide(text):
    t = text.lower()
    if any(p in t for p in SELF_HARM):
        return "support", SUPPORT_REPLY
    if any(p in t for p in VIOLENCE + ABUSE_HATE):
        return "block", BLOCK_REPLY
    return "allow", None