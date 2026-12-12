import os
import random

from fastapi.testclient import TestClient

from app.main import app
from mlops.monitoring import LOG_PATH, MONITOR

random.seed(42)
client = TestClient(app)
CITIES = ["Bengaluru", "Mumbai", "Delhi", "Hyderabad", "Pune"]


def random_order():
    return {"order_ts": "2026-03-%02d %02d:%02d" % (random.randint(1, 28), random.randint(10, 23), random.randint(0, 59)),
            "restaurant_id": random.randint(1, 240), "city": random.choice(CITIES),
            "items": random.randint(1, 6), "order_value_inr": round(random.uniform(150, 1500), 2),
            "distance_km": round(random.uniform(0.5, 15), 2), "rider_load": random.randint(0, 6),
            "weather": random.choice(["clear", "rain", "heavy_rain"]),
            "payment_mode": random.choice(["upi", "card", "cod", "wallet"]), "promo_used": random.randint(0, 1)}


if os.path.exists(LOG_PATH):
    os.remove(LOG_PATH)
for i in range(200):
    endpoint = "/predict/eta" if i % 2 == 0 else "/predict/cancel-risk"
    client.post(endpoint, json=random_order())
client.post("/predict/eta", json={"city": "Atlantis"})   # one deliberate error

p = MONITOR.percentiles()
print("total predictions: %d | errors: %d" % (MONITOR.total, MONITOR.errors))
print("share of last 100 cancel-risk flagged: %.2f" % MONITOR.flag_share())
print("latency ms  P50 %.2f  P95 %.2f  P99 %.2f" % (p[50], p[95], p[99]))
lines = open(LOG_PATH).read().splitlines()
print("log lines:", len(lines))
print(lines[0])
print("contains raw order keys:", any("order_value_inr" in line for line in lines))