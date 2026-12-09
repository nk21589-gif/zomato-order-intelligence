import numpy as np
import pandas as pd

train = pd.read_csv("data/train_imputed.csv")
x = train["delivery_time_min"].to_numpy()

n = len(x)
mean = x.mean()
s = x.std(ddof=1)
half = 1.96 * s / np.sqrt(n)
low, high = mean - half, mean + half

print("n = %d, mean = %.3f, s = %.3f" % (n, mean, s))
print("95%% CI for the mean delivery time: [%.3f, %.3f] minutes" % (low, high))