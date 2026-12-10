import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import Lasso, LinearRegression, Ridge
from sklearn.model_selection import GridSearchCV, KFold
from sklearn.neighbors import KNeighborsRegressor
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import FunctionTransformer, OneHotEncoder, StandardScaler
from xgboost import XGBRegressor

from src.features import CAT_FEATURES, NUM_FEATURES, build_features, get_freq_counts

SEED = 42
TARGET = "delivery_time_min"
TARGET_RMSE = 10.325

train = pd.read_csv("data/train_imputed.csv")
test = pd.read_csv("data/test_imputed.csv")
fc = get_freq_counts(train)
cv = KFold(n_splits=5, shuffle=True, random_state=SEED)


def make_model(estimator):
    preprocess = ColumnTransformer([
        ("num", StandardScaler(), NUM_FEATURES),
        ("cat", OneHotEncoder(drop="first", handle_unknown="ignore"), CAT_FEATURES),
    ])
    return Pipeline([
        ("features", FunctionTransformer(build_features, kw_args={"freq_counts": fc})),
        ("prep", preprocess),
        ("reg", estimator),
    ])


candidates = {
    "linear": (LinearRegression(), {}),
    "ridge": (Ridge(), {"reg__alpha": [0.01, 0.1, 1, 10, 100]}),
    "lasso": (Lasso(max_iter=20000), {"reg__alpha": [0.001, 0.01, 0.1, 1]}),
    "knn": (KNeighborsRegressor(), {"reg__n_neighbors": [5, 15, 25, 35]}),
    "random_forest": (RandomForestRegressor(n_estimators=200, min_samples_leaf=10,
                                            max_features=0.5, random_state=SEED, n_jobs=1),
                      {}),
    "xgboost": (XGBRegressor(n_estimators=300, learning_rate=0.05, max_depth=3,
                             subsample=0.8, colsample_bytree=0.8, random_state=SEED, n_jobs=1),
                {"reg__max_depth": [2, 3, 4]}),
}

rows, fitted = [], {}
for name, (est, grid) in candidates.items():
    pipe = make_model(est)
    search = GridSearchCV(pipe, grid, cv=cv, scoring="neg_root_mean_squared_error")
    search.fit(train, train[TARGET])
    best = search.best_estimator_
    cv_rmse = -search.best_score_
    pred = best.predict(test)
    test_rmse = float(np.sqrt(np.mean((test[TARGET] - pred) ** 2)))
    rows.append({"model": name, "cv_rmse": round(cv_rmse, 3), "test_rmse": round(test_rmse, 3),
                 "setting": str(search.best_params_)})
    fitted[name] = best

table = pd.DataFrame(rows)
print(table.to_string(index=False))

# choose by cross-validation on TRAINING data only, never by test score
chosen = table.loc[table["cv_rmse"].idxmin(), "model"]
final = fitted[chosen]
pred = final.predict(test)
print("chosen model (lowest CV RMSE):", chosen)
print("passes target %.3f:" % TARGET_RMSE, float(np.sqrt(np.mean((test[TARGET] - pred) ** 2))) <= TARGET_RMSE)

# residual analysis on test
res = test[TARGET] - pred
t = test.assign(pred=pred, residual=res)
t["band"] = pd.cut(t["distance_km"], [0, 3, 6, np.inf], labels=["short", "medium", "long"],
                   right=False).astype(object).fillna("missing")
print("residual mean %.3f, residual sd %.3f" % (res.mean(), res.std()))
for col in ["city", "band"]:
    g = t.groupby(col).apply(lambda d: pd.Series({
        "n": len(d),
        "rmse": np.sqrt(np.mean(d["residual"] ** 2)),
        "mean_residual": d["residual"].mean()}), include_groups=False)
    print(g.round(3).to_string())

joblib.dump(final, "models/eta_pipeline.joblib", compress=3)
print("saved models/eta_pipeline.joblib")