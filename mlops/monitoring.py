"""Prediction logging and in-memory metrics. Never logs the raw request body or personal data."""
import hashlib
import json
import os
from collections import deque
from datetime import datetime, timezone

import numpy as np

LOG_PATH = os.path.join("logs", "predictions.jsonl")


def model_version(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()[:12]


class Monitor:
    def __init__(self):
        self.total = 0
        self.errors = 0
        self.recent_flags = deque(maxlen=100)     # gauge: share of the last 100 cancel-risk flags
        self.latencies = []                        # latency distribution, milliseconds

    def record(self, endpoint, version, prediction, confidence, latency_ms):
        self.total += 1
        self.latencies.append(latency_ms)
        if endpoint == "/predict/cancel-risk":
            self.recent_flags.append(bool(prediction["flag"]))
        line = {"timestamp": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                "model_version": version, "endpoint": endpoint,
                "prediction": prediction, "confidence": confidence,
                "latency_ms": round(latency_ms, 3)}
        os.makedirs("logs", exist_ok=True)
        with open(LOG_PATH, "a", encoding="utf-8") as f:
            f.write(json.dumps(line) + "\n")

    def error(self):
        self.errors += 1

    def flag_share(self):
        return sum(self.recent_flags) / len(self.recent_flags) if self.recent_flags else None

    def percentiles(self):
        a = np.array(self.latencies)
        return {p: float(np.percentile(a, p)) for p in (50, 95, 99)}


MONITOR = Monitor()