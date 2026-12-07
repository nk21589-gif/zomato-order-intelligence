import pandas as pd

raw = pd.read_csv("data/orders.csv", keep_default_na=False, na_values=[""])
r = raw.drop_duplicates()
CITIES = ["Bengaluru", "Mumbai", "Delhi", "Hyderabad", "Pune"]

accuracy = int((r["items"] == 0).sum() + (r["distance_km"] < 0).sum())

completeness = int(
    (r["weather"].astype(str).str.strip() == "NA").sum()
    + r[["distance_km", "prep_time_min", "rider_load"]].isna().sum().sum()
)

consistency = int(
    r["order_ts"].astype(str).str.contains("/").sum()
    + (~r["city"].isin(CITIES)).sum()
    + r["order_value_inr"].astype(str).str.startswith("INR").sum()
)

ts = pd.to_datetime(r["order_ts"].astype(str).str.strip(), format="mixed", dayfirst=False)
timeliness = int(((ts < "2026-01-01") | (ts > "2026-04-30 23:59")).sum())

table = pd.DataFrame({
    "dimension": ["accuracy", "completeness", "consistency", "timeliness"],
    "affected_rows": [accuracy, completeness, consistency, timeliness],
})
print(table.to_string(index=False))