import numpy as np
import pandas as pd
from scipy import stats

train = pd.read_csv("data/train_imputed.csv")
rest = pd.read_csv("data/restaurants.csv")
cust = pd.read_csv("data/customers.csv")
m = (train.merge(rest, on="restaurant_id", how="left")
          .merge(cust.drop(columns=["city"]), on="customer_id", how="left"))

print("skewness before and after a natural-log transform")
for col in ["delivery_time_min", "order_value_inr"]:
    before = stats.skew(m[col])
    after = stats.skew(np.log(m[col]))
    print(f"  {col}: raw {before:.3f} -> log {after:.3f}")

skip = ["order_id", "customer_id", "restaurant_id", "delivery_time_min",
        "cancelled", "refund_issued"]
num = m.select_dtypes("number").drop(columns=[c for c in skip if c in m.columns])
corr = num.corrwith(m["delivery_time_min"])
top3 = corr.reindex(corr.abs().sort_values(ascending=False).index).head(3)
print("three features most correlated with delivery_time_min:")
print(top3.round(3))