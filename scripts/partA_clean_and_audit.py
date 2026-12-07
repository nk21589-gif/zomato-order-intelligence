import pandas as pd
from sklearn.model_selection import train_test_split
from src.cleaning import clean_orders, check_clean, flag_outliers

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

train, test, fences = flag_outliers(train, test)
print("fences from TRAIN:", {k: round(float(v), 1) for k, v in fences.items()})
print("flagged outliers  train:", int(train["is_value_outlier"].sum()),
      "| test:", int(test["is_value_outlier"].sum()))

train.to_csv("data/train.csv", index=False)
test.to_csv("data/test.csv", index=False)
print("saved data/train.csv and data/test.csv")