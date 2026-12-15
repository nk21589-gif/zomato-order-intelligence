"""Release gates: simple pass/fail checks a model must pass before it is deployed."""
import json

import joblib
import pandas as pd
from sklearn.metrics import average_precision_score

GATES = {
    "eta_test_rmse_max_minutes": 10.325,
    "cancel_test_pr_auc_min": 0.066,
}


def check_eta(test_rmse):
    return {"gate": "ETA test RMSE at most 10.325 min", "value": round(test_rmse, 3),
            "pass": test_rmse <= GATES["eta_test_rmse_max_minutes"]}


def check_cancel(test_pr_auc):
    return {"gate": "cancel-risk test PR-AUC above no-skill floor 0.066", "value": round(test_pr_auc, 4),
            "pass": test_pr_auc > GATES["cancel_test_pr_auc_min"]}


def check_privacy_inputs(feature_names):
    banned = {"order_id", "customer_id", "prep_time_min", "refund_issued", "delivery_time_min", "cancelled"}
    leaked = sorted(banned & set(feature_names))
    return {"gate": "no identifier, outcome or leakage column among model inputs", "value": leaked,
            "pass": len(leaked) == 0}


if __name__ == "__main__":
    test = pd.read_csv("data/test_imputed.csv")
    eta = joblib.load("models/eta_pipeline.joblib")
    cancel = joblib.load("models/cancel_pipeline.joblib")
    eta_rmse = float(((test["delivery_time_min"] - eta.predict(test)) ** 2).mean() ** 0.5)
    pr_auc = float(average_precision_score(test["cancelled"], cancel.predict_proba(test)[:, 1]))
    results = [check_eta(eta_rmse), check_cancel(pr_auc),
               check_privacy_inputs(["distance_km", "rider_load", "items", "city", "weather"])]
    for r in results:
        print("PASS" if r["pass"] else "FAIL", "|", r["gate"], "|", r["value"])
    print("release decision:", "approve" if all(r["pass"] for r in results) else "block")