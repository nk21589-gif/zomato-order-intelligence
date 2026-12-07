import pandas as pd
from src.cleaning import clean_orders

raw = pd.read_csv("data/orders.csv", keep_default_na=False, na_values=[""])
d, log = clean_orders(raw)
print(pd.DataFrame(log))
print(d[["order_value_inr", "order_ts"]].dtypes)
print(d["order_ts"].min(), d["order_ts"].max())
print(d["order_value_inr"].describe())