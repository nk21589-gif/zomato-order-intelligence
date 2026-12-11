import pandas as pd
from imblearn.over_sampling import SMOTE
from imblearn.pipeline import Pipeline as ImbPipeline
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold, cross_val_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import FunctionTransformer, OneHotEncoder, StandardScaler

from src.features import CAT_FEATURES, NUM_FEATURES, build_features, get_freq_counts

SEED = 42
train = pd.read_csv("data/train_imputed.csv")
fc = get_freq_counts(train)
ytr = train["cancelled"]
cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=SEED)


def preprocess():
    return ColumnTransformer([
        ("num", StandardScaler(), NUM_FEATURES),
        ("cat", OneHotEncoder(drop="first", handle_unknown="ignore"), CAT_FEATURES),
    ])


features = ("features", FunctionTransformer(build_features, kw_args={"freq_counts": fc}))

options = {
    "no resampling": Pipeline([features, ("prep", preprocess()),
                               ("clf", LogisticRegression(max_iter=2000))]),
    "class_weight=balanced": Pipeline([features, ("prep", preprocess()),
                                       ("clf", LogisticRegression(max_iter=2000, class_weight="balanced"))]),
    "SMOTE": ImbPipeline([features, ("prep", preprocess()), ("smote", SMOTE(random_state=SEED)),
                          ("clf", LogisticRegression(max_iter=2000))]),
}

for name, pipe in options.items():
    scores = cross_val_score(pipe, train, ytr, cv=cv, scoring="average_precision")
    print("%-24s CV PR-AUC %.4f (sd %.4f)" % (name, scores.mean(), scores.std()))