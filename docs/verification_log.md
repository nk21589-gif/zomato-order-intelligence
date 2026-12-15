# Verification log



## Latency and logging (200 simulated requests through the test client)



Test: `scripts/partE_monitor_test.py`, 200 requests alternating between `/predict/eta` and `/predict/cancel-risk`, plus one deliberate invalid request.



- Total predictions: 200. Errors: 1 (invalid city, returned 422).

- Share of the last 100 cancel-risk predictions flagged: 0.49.

- Latency: P50 37.75 ms, P95 50.17 ms, P99 85.31 ms.



**Why P99 matters more than the average.** The average can look healthy while the slowest one percent of requests still wait a long time, and those are the customers who notice a slow service. The first request after startup also appears in the tail, which is why warm-up matters for P99.



## Sample prediction log lines (first 20 lines of logs/predictions.jsonl)



```



{"timestamp": "2026-12-12T06:06:41+00:00", "model_version": "359e53249c77", "endpoint": "/predict/eta", "prediction": {"eta_minutes": 93.7}, "confidence": null, "latency_ms": 230.643}

{"timestamp": "2026-12-12T06:06:41+00:00", "model_version": "509e4efdcedf", "endpoint": "/predict/cancel-risk", "prediction": {"probability": 0.5636, "flag": true, "threshold": 0.12}, "confidence": 0.5636, "latency_ms": 29.918}

{"timestamp": "2026-12-12T06:06:41+00:00", "model_version": "359e53249c77", "endpoint": "/predict/eta", "prediction": {"eta_minutes": 71.4}, "confidence": null, "latency_ms": 56.34}

{"timestamp": "2026-12-12T06:06:41+00:00", "model_version": "509e4efdcedf", "endpoint": "/predict/cancel-risk", "prediction": {"probability": 0.0749, "flag": false, "threshold": 0.12}, "confidence": 0.0749, "latency_ms": 65.386}

{"timestamp": "2026-12-12T06:06:42+00:00", "model_version": "359e53249c77", "endpoint": "/predict/eta", "prediction": {"eta_minutes": 88.0}, "confidence": null, "latency_ms": 176.477}

{"timestamp": "2026-12-12T06:06:42+00:00", "model_version": "509e4efdcedf", "endpoint": "/predict/cancel-risk", "prediction": {"probability": 0.177, "flag": true, "threshold": 0.12}, "confidence": 0.177, "latency_ms": 42.386}

{"timestamp": "2026-12-12T06:06:42+00:00", "model_version": "359e53249c77", "endpoint": "/predict/eta", "prediction": {"eta_minutes": 61.2}, "confidence": null, "latency_ms": 38.909}

{"timestamp": "2026-12-12T06:06:42+00:00", "model_version": "509e4efdcedf", "endpoint": "/predict/cancel-risk", "prediction": {"probability": 0.087, "flag": false, "threshold": 0.12}, "confidence": 0.087, "latency_ms": 34.37}

{"timestamp": "2026-12-12T06:06:42+00:00", "model_version": "359e53249c77", "endpoint": "/predict/eta", "prediction": {"eta_minutes": 97.6}, "confidence": null, "latency_ms": 32.582}

{"timestamp": "2026-12-12T06:06:42+00:00", "model_version": "509e4efdcedf", "endpoint": "/predict/cancel-risk", "prediction": {"probability": 0.5548, "flag": true, "threshold": 0.12}, "confidence": 0.5548, "latency_ms": 31.872}

{"timestamp": "2026-12-12T06:06:42+00:00", "model_version": "359e53249c77", "endpoint": "/predict/eta", "prediction": {"eta_minutes": 53.9}, "confidence": null, "latency_ms": 39.334}

{"timestamp": "2026-12-12T06:06:42+00:00", "model_version": "509e4efdcedf", "endpoint": "/predict/cancel-risk", "prediction": {"probability": 0.1539, "flag": true, "threshold": 0.12}, "confidence": 0.1539, "latency_ms": 41.884}

{"timestamp": "2026-12-12T06:06:42+00:00", "model_version": "359e53249c77", "endpoint": "/predict/eta", "prediction": {"eta_minutes": 108.4}, "confidence": null, "latency_ms": 37.78}

{"timestamp": "2026-12-12T06:06:42+00:00", "model_version": "509e4efdcedf", "endpoint": "/predict/cancel-risk", "prediction": {"probability": 0.0614, "flag": false, "threshold": 0.12}, "confidence": 0.0614, "latency_ms": 44.792}

{"timestamp": "2026-12-12T06:06:42+00:00", "model_version": "359e53249c77", "endpoint": "/predict/eta", "prediction": {"eta_minutes": 48.4}, "confidence": null, "latency_ms": 48.683}

{"timestamp": "2026-12-12T06:06:42+00:00", "model_version": "509e4efdcedf", "endpoint": "/predict/cancel-risk", "prediction": {"probability": 0.0861, "flag": false, "threshold": 0.12}, "confidence": 0.0861, "latency_ms": 38.528}

{"timestamp": "2026-12-12T06:06:42+00:00", "model_version": "359e53249c77", "endpoint": "/predict/eta", "prediction": {"eta_minutes": 105.8}, "confidence": null, "latency_ms": 29.15}

{"timestamp": "2026-12-12T06:06:42+00:00", "model_version": "509e4efdcedf", "endpoint": "/predict/cancel-risk", "prediction": {"probability": 0.0141, "flag": false, "threshold": 0.12}, "confidence": 0.0141, "latency_ms": 29.198}

{"timestamp": "2026-12-12T06:06:42+00:00", "model_version": "359e53249c77", "endpoint": "/predict/eta", "prediction": {"eta_minutes": 50.3}, "confidence": null, "latency_ms": 30.407}

{"timestamp": "2026-12-12T06:06:42+00:00", "model_version": "509e4efdcedf", "endpoint": "/predict/cancel-risk", "prediction": {"probability": 0.0462, "flag": false, "threshold": 0.12}, "confidence": 0.0462, "latency_ms": 32.537}



```

## Final verification run

Date: 16 December 2026. Environment: Windows, Python 3.12, library versions as pinned in `requirements.txt`. Commands run from the project root with `PYTHONPATH` set to `.`.

- `scripts/partA_clean_and_audit.py`: cleaned rows 11,960; split 9,568 / 2,392; outliers flagged 124 (train) and 30 (test); imputed missing cells 0 in both files.
- `scripts/partB_cancel_threshold.py`: cheapest threshold 0.12; test cost INR 5,242.5 per 1,000 orders, against INR 7,268.0 at 0.50 and INR 7,876.3 flagging nothing.
- `scripts/partE_drift.py`: reference against test, all features no drift; reference against shifted test, `distance_km` significant drift (PSI 4.8945) and weather significant drift (PSI 0.2326); heavy_rain share 598 of 2,392.
- `mlops/pipeline_gates.py`: ETA test RMSE 5.584 (pass); cancel-risk test PR-AUC 0.3304 (pass); no leakage columns among inputs (pass); decision: approve.

Every number above matches the corresponding section of the reports.
