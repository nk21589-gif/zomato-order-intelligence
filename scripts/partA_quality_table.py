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

s = r["order_ts"].astype(str).str.strip()
iso = s.str.match(r"^\d{4}-\d{2}-\d{2} ")
ts = pd.Series(pd.NaT, index=s.index, dtype="datetime64[us]")
ts[iso] = pd.to_datetime(s[iso], format="%Y-%m-%d %H:%M")
ts[~iso] = pd.to_datetime(s[~iso], format="%d/%m/%Y %H:%M")
timeliness = int(((ts < "2026-01-01") | (ts > "2026-04-30 23:59")).sum())

table = pd.DataFrame({
    "dimension": ["accuracy", "completeness", "consistency", "timeliness"],
    "affected_rows": [accuracy, completeness, consistency, timeliness],
})
print(table.to_string(index=False))