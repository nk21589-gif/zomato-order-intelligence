import pandas as pd

df = pd.read_csv("data/orders.csv", keep_default_na=False, na_values=[""])

print(df.shape)
print(df.dtypes)
print(df.head())
print("duplicate rows:", df.duplicated().sum())
print(df["city"].value_counts())
print(df["weather"].value_counts())
print(df.isna().sum())