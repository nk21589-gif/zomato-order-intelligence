import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.metrics import average_precision_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import FunctionTransformer, OneHotEncoder
from sklearn.tree import DecisionTreeClassifier, export_text

from src.features import CAT_FEATURES, NUM_FEATURES, build_features, get_freq_counts

SEED = 42
train = pd.read_csv("data/train_imputed.csv")
test = pd.read_csv("data/test_imputed.csv")
fc = get_freq_counts(train)
ytr, yte = train["cancelled"], test["cancelled"]


def make_tree(**params):
    # trees don't need scaling; categories are one-hot encoded with every column kept
    prep = ColumnTransformer([
        ("num", "passthrough", NUM_FEATURES),
        ("cat", OneHotEncoder(handle_unknown="ignore"), CAT_FEATURES),
    ])
    return Pipeline([
        ("features", FunctionTransformer(build_features, kw_args={"freq_counts": fc})),
        ("prep", prep),
        ("clf", DecisionTreeClassifier(criterion="gini", random_state=SEED, **params)),
    ]).fit(train, ytr)


full = make_tree()
pruned = make_tree(max_depth=4, min_samples_leaf=50)

for name, m in [("unpruned", full), ("pruned", pruned)]:
    tr_pr = average_precision_score(ytr, m.predict_proba(train)[:, 1])
    te_pr = average_precision_score(yte, m.predict_proba(test)[:, 1])
    print("%-9s train PR-AUC %.4f | test PR-AUC %.4f | gap %.4f" % (name, tr_pr, te_pr, tr_pr - te_pr))

# hand check of the root Gini impurity
p = ytr.mean()
gini_hand = 1 - (p ** 2 + (1 - p) ** 2)
gini_lib = full[-1].tree_.impurity[0]
print("root Gini hand: %.9f | library: %.9f" % (gini_hand, gini_lib))

names = list(pruned[1].get_feature_names_out())
print(export_text(pruned[-1], feature_names=names, max_depth=2))