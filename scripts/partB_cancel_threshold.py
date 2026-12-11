import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold, cross_val_predict
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import FunctionTransformer, OneHotEncoder, StandardScaler

from src.features import CAT_FEATURES, NUM_FEATURES, build_features, get_freq_counts

SEED = 42
COST_FN = 120   # a cancellation we did not flag: a wasted rider dispatch
COST_FP = 15    # a flag on an order that would have completed: a confirmation call

train = pd.read_csv("data/train_imputed.csv")
test = pd.read_csv("data/test_imputed.csv")
fc = get_freq_counts(train)


def make_model():
    preprocess = ColumnTransformer([
        ("num", StandardScaler(), NUM_FEATURES),
        ("cat", OneHotEncoder(drop="first", handle_unknown="ignore"), CAT_FEATURES),
    ])
    return Pipeline([
        ("features", FunctionTransformer(build_features, kw_args={"freq_counts": fc})),
        ("prep", preprocess),
        ("clf", LogisticRegression(max_iter=2000)),
    ])


def cost_per_1000(y, flag):
    fn = np.sum((y == 1) & (flag == 0))
    fp = np.sum((y == 0) & (flag == 1))
    return (COST_FN * fn + COST_FP * fp) / len(y) * 1000


ytr = train["cancelled"].to_numpy()
yte = test["cancelled"].to_numpy()

# out-of-fold probabilities on TRAINING data only
cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=SEED)
oof = cross_val_predict(make_model(), train, ytr, cv=cv, method="predict_proba")[:, 1]

thresholds = np.round(np.arange(0.05, 0.951, 0.01), 2)
costs = np.array([cost_per_1000(ytr, (oof >= t).astype(int)) for t in thresholds])
best = thresholds[costs.argmin()]
print("cheapest threshold on training out-of-fold: %.2f (INR %.1f per 1000 orders)" % (best, costs.min()))
print("cost at 0.50 on training out-of-fold: INR %.1f per 1000" % cost_per_1000(ytr, (oof >= 0.5).astype(int)))

# fit once on all training data, apply the chosen threshold to the test set ONCE
final = make_model().fit(train, ytr)
prob = final.predict_proba(test)[:, 1]
print("test cost at chosen %.2f: INR %.1f per 1000" % (best, cost_per_1000(yte, (prob >= best).astype(int))))
print("test cost at 0.50:       INR %.1f per 1000" % cost_per_1000(yte, (prob >= 0.5).astype(int)))
print("test cost flagging nothing: INR %.1f per 1000" % cost_per_1000(yte, np.zeros_like(yte)))