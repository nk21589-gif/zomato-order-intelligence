import joblib
import pandas as pd

from src.mlp import CancelMLP

train = pd.read_csv("data/train_imputed.csv")
model_pipe = joblib.load("models/cancel_pipeline.joblib")
X = model_pipe[:-1].transform(train)
n_in = X.shape[1]
print("preprocessed input width:", n_in)

net = CancelMLP(n_in)
# parameter count by formula
linear = (n_in * 64 + 64) + (64 * 32 + 32) + (32 * 1 + 1)
bn = 2 * 64 + 2 * 32            # scale (gamma) and shift (beta) per unit
by_formula = linear + bn
by_sum = sum(p.numel() for p in net.parameters())
print("parameters by formula:", by_formula)
print("parameters by sum(numel):", by_sum)
assert by_formula == by_sum
print("counts agree")