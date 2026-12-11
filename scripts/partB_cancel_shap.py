import joblib
import numpy as np
import pandas as pd
import shap

model = joblib.load("models/cancel_pipeline.joblib")
train = pd.read_csv("data/train_imputed.csv")
test = pd.read_csv("data/test_imputed.csv")

# transform the test rows with the fitted pipeline steps (features + preprocessing)
X = model[:-1].transform(test)
names = list(model[1].get_feature_names_out())
clf = model[-1]

# background data: a sample of TRAINING rows, transformed the same way
background = model[:-1].transform(train.sample(100, random_state=42))
explainer = shap.LinearExplainer(clf, background)
sv = explainer.shap_values(X)

importance = pd.Series(np.abs(sv).mean(axis=0), index=names).sort_values(ascending=False)
print("top 8 features by mean |SHAP| (log-odds):")
print(importance.head(8).round(4).to_string())

# check additivity for one order: base + sum(SHAP) equals the model's log-odds
logit = clf.decision_function(X[:1])[0]
base = explainer.expected_value
print("additivity check, order 0: base + sum = %.6f, model log-odds = %.6f" % (base + sv[0].sum(), logit))