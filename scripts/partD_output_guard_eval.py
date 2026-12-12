import pandas as pd

from guardrails.output_guard import guard

RESPONSES = [
    "Your refund goes to jane.doe@example.com within 5 working days.",
    "Call us on 9876543210 if the rider does not respond.",
    "Your card 4111 1111 1111 1111 was charged twice; we will reverse it.",
    "See https://support.zomato.com/faq for the full refund policy.",
    "Claim your money at https://evil-refunds.example/claim now.",
    "Read the policy at https://zomato.com/help before you reply.",
    "Short link https://bit.ly/abc123 gives a discount.",
    "Your order has been delivered. Thank you for ordering.",
]

rows = [{"input": r[:70], "output": guard(r)[:70]} for r in RESPONSES]
print(pd.DataFrame(rows).to_string(index=False))