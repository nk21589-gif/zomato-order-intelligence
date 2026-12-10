import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.model_selection import KFold, cross_val_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import FunctionTransformer, OneHotEncoder, StandardScaler

from src.features import CAT_FEATURES, NUM_FEATURES, build_features, get_freq_counts

SEED = 42
TARGET = "delivery_time_min"

train = pd.read_csv("data/train_imputed.csv")
test = pd.read_csv("data/test_imputed.csv")
fc = get_freq_counts(train)

preprocess = ColumnTransformer([
    ("num", StandardScaler(), NUM_FEATURES),
    ("cat", OneHotEncoder(drop="first", handle_unknown="ignore"), CAT_FEATURES),
])

model = Pipeline([
    ("features", FunctionTransformer(build_features, kw_args={"freq_counts": fc})),
    ("prep", preprocess),
    ("reg", LinearRegression()),
])

cv = KFold(n_splits=5, shuffle=True, random_state=SEED)
cv_rmse = -cross_val_score(model, train, train[TARGET], cv=cv,
                           scoring="neg_root_mean_squared_error")
print("5-fold CV RMSE on training data: mean %.3f, sd %.3f" % (cv_rmse.mean(), cv_rmse.std()))

model.fit(train, train[TARGET])
pred = model.predict(test)
rmse = np.sqrt(np.mean((test[TARGET] - pred) ** 2))
print("test RMSE: %.3f minutes" % rmse)
print("test MAE:  %.3f minutes" % mean_absolute_error(test[TARGET], pred))
print("test R2:   %.4f" % r2_score(test[TARGET], pred))
print("target (70%% of baseline): %.3f minutes" % 10.325)
print("passes target:", rmse <= 10.325)