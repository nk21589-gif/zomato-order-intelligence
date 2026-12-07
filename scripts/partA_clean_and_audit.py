import pandas as pd
from sklearn.model_selection import train_test_split
from src.cleaning import clean_orders, check_clean

raw = pd.read_csv("data/orders.csv", keep_default_na=False, na_values=[""])
clean, log = clean_orders(raw)
check_clean(clean)
print("cleaned row count:", len(clean))

train, test = train_test_split(
    clean, test_size=0.2, random_state=42, stratify=clean["cancelled"]
)
train = train.reset_index(drop=True)
test = test.reset_index(drop=True)

print("train rows:", len(train), "| test rows:", len(test))
print("cancel rate  all:", round(clean["cancelled"].mean(), 4),
      "| train:", round(train["cancelled"].mean(), 4),
      "| test:", round(test["cancelled"].mean(), 4))