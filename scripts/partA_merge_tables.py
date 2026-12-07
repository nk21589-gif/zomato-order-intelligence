import pandas as pd

train = pd.read_csv("data/train_imputed.csv")
rest = pd.read_csv("data/restaurants.csv")
cust = pd.read_csv("data/customers.csv")

m = train.merge(rest, on="restaurant_id", how="____", indicator="_merge_restaurant")
m = m.merge(cust.drop(columns=["city"]), on="customer_id", how="left", indicator="_merge_customer")
assert (m["_merge_restaurant"] != "left_only").all()
assert (m["_merge_customer"] != "left_only").all()
print("merged shape:", m.shape)

table1 = (
    m.groupby(["city", "weather"])
    .agg(mean_delivery_min=("delivery_time_min", "mean"),
         orders=("delivery_time_min", "size"),
         cancel_rate=("cancelled", "mean"))
    .reset_index()
)
print(table1.round(3).to_string(index=False))

m["over60"] = m["delivery_time_min"] > 60
table2 = (m.groupby("city")["over60"].mean() * 100).round(2)
print("percent of orders over 60 minutes, by city:")
print(table2)