import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, precision_score, recall_score, roc_auc_score
from sklearn.model_selection import StratifiedKFold, cross_val_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import FunctionTransformer, OneHotEncoder, StandardScaler

from src.features import CAT_FEATURES, NUM_FEATURES, build_features, get_freq_counts

SEED = 42
train = pd.read_csv("data/train_imputed.csv")
test = pd.read_csv("data/test_imputed.csv")
fc = get_freq_counts(train)
cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=SEED)


def make_model(weight):
    preprocess = ColumnTransformer([
        ("num", StandardScaler(), NUM_FEATURES),
        ("cat", OneHotEncoder(drop="first", handle_unknown="ignore"), CAT_FEATURES),
    ])
    return Pipeline([
        ("features", FunctionTransformer(build_features, kw_args={"freq_counts": fc})),
        ("prep", preprocess),
        ("clf", LogisticRegression(max_iter=2000, class_weight=weight)),
    ])


ytr = train["cancelled"]
yte = test["cancelled"]
print("positive rate (no-skill PR-AUC floor): %.4f" % yte.mean())

for weight in [None, "balanced"]:
    pipe = make_model(weight)
    cv_pr = cross_val_score(pipe, train, ytr, cv=cv, scoring="average_precision").mean()
    pipe.fit(train, ytr)
    prob = pipe.predict_proba(test)[:, 1]
    pred = (prob >= 0.5).astype(int)
    print("class_weight=%s" % weight)
    print("  CV PR-AUC: %.4f" % cv_pr)
    print("  test PR-AUC: %.4f, ROC-AUC: %.4f" % (
        average_precision_score(yte, prob), roc_auc_score(yte, prob)))
    print("  at threshold 0.5 -> precision %.3f, recall %.3f" % (
        precision_score(yte, pred, zero_division=0), recall_score(yte, pred)))