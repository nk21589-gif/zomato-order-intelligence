import pandas as pd
from src.cleaning import clean_orders, check_clean

raw = pd.read_csv("data/orders.csv", keep_default_na=False, na_values=[""])
d, log = clean_orders(raw)
print(pd.DataFrame(log))
check_clean(d)
print("cleaned row count:", len(d))
print("all assertions passed")