import pandas as pd
from sklearn.dummy import DummyClassifier
from sklearn.metrics import accuracy_score, precision_score, recall_score

train = pd.read_csv("data/train_imputed.csv")
test = pd.read_csv("data/test_imputed.csv")

# the dummy model ignores its features; it only learns the most common class
dummy = DummyClassifier(strategy="most_frequent")
dummy.fit(train.drop(columns=["cancelled"]), train["cancelled"])
pred = dummy.predict(test.drop(columns=["cancelled"]))
y = test["cancelled"]

print("test cancellation rate: %.4f" % y.mean())
print("baseline accuracy:  %.4f" % accuracy_score(y, pred))
print("baseline precision: %.4f" % precision_score(y, pred, zero_division=0))
print("baseline recall:    %.4f" % recall_score(y, pred, zero_division=0))