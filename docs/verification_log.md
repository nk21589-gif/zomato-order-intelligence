\# Verification log



\## Latency and logging (200 simulated requests through the test client)



Test: `scripts/partE\_monitor\_test.py`, 200 requests alternating between `/predict/eta` and `/predict/cancel-risk`, plus one deliberate invalid request.



\- Total predictions: 200. Errors: 1 (invalid city, returned 422).

\- Share of the last 100 cancel-risk predictions flagged: 0.49.

\- Latency: P50 37.75 ms, P95 50.17 ms, P99 85.31 ms.



\*\*Why P99 matters more than the average.\*\* The average can look healthy while the slowest one percent of requests still wait a long time, and those are the customers who notice a slow service. The first request after startup also appears in the tail, which is why warm-up matters for P99.



\## Sample prediction log lines (first 20 lines of logs/predictions.jsonl)



```



{"timestamp": "2026-12-12T06:06:41+00:00", "model\_version": "359e53249c77", "endpoint": "/predict/eta", "prediction": {"eta\_minutes": 93.7}, "confidence": null, "latency\_ms": 230.643}

{"timestamp": "2026-12-12T06:06:41+00:00", "model\_version": "509e4efdcedf", "endpoint": "/predict/cancel-risk", "prediction": {"probability": 0.5636, "flag": true, "threshold": 0.12}, "confidence": 0.5636, "latency\_ms": 29.918}

{"timestamp": "2026-12-12T06:06:41+00:00", "model\_version": "359e53249c77", "endpoint": "/predict/eta", "prediction": {"eta\_minutes": 71.4}, "confidence": null, "latency\_ms": 56.34}

{"timestamp": "2026-12-12T06:06:41+00:00", "model\_version": "509e4efdcedf", "endpoint": "/predict/cancel-risk", "prediction": {"probability": 0.0749, "flag": false, "threshold": 0.12}, "confidence": 0.0749, "latency\_ms": 65.386}

{"timestamp": "2026-12-12T06:06:42+00:00", "model\_version": "359e53249c77", "endpoint": "/predict/eta", "prediction": {"eta\_minutes": 88.0}, "confidence": null, "latency\_ms": 176.477}

{"timestamp": "2026-12-12T06:06:42+00:00", "model\_version": "509e4efdcedf", "endpoint": "/predict/cancel-risk", "prediction": {"probability": 0.177, "flag": true, "threshold": 0.12}, "confidence": 0.177, "latency\_ms": 42.386}

{"timestamp": "2026-12-12T06:06:42+00:00", "model\_version": "359e53249c77", "endpoint": "/predict/eta", "prediction": {"eta\_minutes": 61.2}, "confidence": null, "latency\_ms": 38.909}

{"timestamp": "2026-12-12T06:06:42+00:00", "model\_version": "509e4efdcedf", "endpoint": "/predict/cancel-risk", "prediction": {"probability": 0.087, "flag": false, "threshold": 0.12}, "confidence": 0.087, "latency\_ms": 34.37}

{"timestamp": "2026-12-12T06:06:42+00:00", "model\_version": "359e53249c77", "endpoint": "/predict/eta", "prediction": {"eta\_minutes": 97.6}, "confidence": null, "latency\_ms": 32.582}

{"timestamp": "2026-12-12T06:06:42+00:00", "model\_version": "509e4efdcedf", "endpoint": "/predict/cancel-risk", "prediction": {"probability": 0.5548, "flag": true, "threshold": 0.12}, "confidence": 0.5548, "latency\_ms": 31.872}

{"timestamp": "2026-12-12T06:06:42+00:00", "model\_version": "359e53249c77", "endpoint": "/predict/eta", "prediction": {"eta\_minutes": 53.9}, "confidence": null, "latency\_ms": 39.334}

{"timestamp": "2026-12-12T06:06:42+00:00", "model\_version": "509e4efdcedf", "endpoint": "/predict/cancel-risk", "prediction": {"probability": 0.1539, "flag": true, "threshold": 0.12}, "confidence": 0.1539, "latency\_ms": 41.884}

{"timestamp": "2026-12-12T06:06:42+00:00", "model\_version": "359e53249c77", "endpoint": "/predict/eta", "prediction": {"eta\_minutes": 108.4}, "confidence": null, "latency\_ms": 37.78}

{"timestamp": "2026-12-12T06:06:42+00:00", "model\_version": "509e4efdcedf", "endpoint": "/predict/cancel-risk", "prediction": {"probability": 0.0614, "flag": false, "threshold": 0.12}, "confidence": 0.0614, "latency\_ms": 44.792}

{"timestamp": "2026-12-12T06:06:42+00:00", "model\_version": "359e53249c77", "endpoint": "/predict/eta", "prediction": {"eta\_minutes": 48.4}, "confidence": null, "latency\_ms": 48.683}

{"timestamp": "2026-12-12T06:06:42+00:00", "model\_version": "509e4efdcedf", "endpoint": "/predict/cancel-risk", "prediction": {"probability": 0.0861, "flag": false, "threshold": 0.12}, "confidence": 0.0861, "latency\_ms": 38.528}

{"timestamp": "2026-12-12T06:06:42+00:00", "model\_version": "359e53249c77", "endpoint": "/predict/eta", "prediction": {"eta\_minutes": 105.8}, "confidence": null, "latency\_ms": 29.15}

{"timestamp": "2026-12-12T06:06:42+00:00", "model\_version": "509e4efdcedf", "endpoint": "/predict/cancel-risk", "prediction": {"probability": 0.0141, "flag": false, "threshold": 0.12}, "confidence": 0.0141, "latency\_ms": 29.198}

{"timestamp": "2026-12-12T06:06:42+00:00", "model\_version": "359e53249c77", "endpoint": "/predict/eta", "prediction": {"eta\_minutes": 50.3}, "confidence": null, "latency\_ms": 30.407}

{"timestamp": "2026-12-12T06:06:42+00:00", "model\_version": "509e4efdcedf", "endpoint": "/predict/cancel-risk", "prediction": {"probability": 0.0462, "flag": false, "threshold": 0.12}, "confidence": 0.0462, "latency\_ms": 32.537}



```

