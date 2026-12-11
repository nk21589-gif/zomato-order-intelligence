import json

import joblib
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import FunctionTransformer, OneHotEncoder, StandardScaler

from src.features import CAT_FEATURES, NUM_FEATURES, build_features, get_freq_counts

THRESHOLD = 0.12   # chosen by cost in partB_cancel_threshold.py

train = pd.read_csv("data/train_imputed.csv")
fc = get_freq_counts(train)

preprocess = ColumnTransformer([
    ("num", StandardScaler(), NUM_FEATURES),
    ("cat", OneHotEncoder(drop="first", handle_unknown="ignore"), CAT_FEATURES),
])
model = Pipeline([
    ("features", FunctionTransformer(build_features, kw_args={"freq_counts": fc})),
    ("prep", preprocess),
    ("clf", LogisticRegression(max_iter=2000)),
]).fit(train, train["cancelled"])

joblib.dump(model, "models/cancel_pipeline.joblib", compress=3)
with open("models/cancel_threshold.json", "w") as f:
    json.dump({"threshold": THRESHOLD, "cost_fn_inr": 120, "cost_fp_inr": 15,
               "selected_on": "training out-of-fold predictions"}, f, indent=2)
print("saved models/cancel_pipeline.joblib and models/cancel_threshold.json")