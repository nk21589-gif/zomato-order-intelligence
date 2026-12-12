from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)
order = {"order_ts": "2026-03-05 20:15", "restaurant_id": 15, "city": "Pune", "items": 2,
         "order_value_inr": 650, "distance_km": 7.4, "rider_load": 3, "weather": "rain",
         "payment_mode": "cod", "promo_used": 0}

print("health:", client.get("/health").json())
print("eta:", client.post("/predict/eta", json=order).json())
print("cancel:", client.post("/predict/cancel-risk", json=order).json())
bad = dict(order, city="Atlantis")
print("invalid city status:", client.post("/predict/eta", json=bad).status_code)