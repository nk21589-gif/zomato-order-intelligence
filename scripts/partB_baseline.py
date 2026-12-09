import numpy as np
import pandas as pd

train = pd.read_csv("data/train.csv")
test = pd.read_csv("data/test.csv")

baseline_value = train["delivery_time_min"].mean()
errors = test["delivery_time_min"] - baseline_value
rmse = np.sqrt((errors ** 2).mean())

print("baseline prediction (training average): %.3f minutes" % baseline_value)
print("baseline test RMSE: %.3f minutes" % rmse)
print("target: model test RMSE must be at most %.3f minutes" % (0.7 * rmse))