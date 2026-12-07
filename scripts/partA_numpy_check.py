import numpy as np
import pandas as pd

train = pd.read_csv("data/train_imputed.csv")
dt = train["delivery_time_min"].to_numpy()
ct = train["city"].to_numpy()
wt = train["weather"].to_numpy()

cities = np.array(sorted(set(ct)))
weathers = np.array(["clear", "rain", "heavy_rain"])

# percentage of orders over 60 minutes, per city
city_mask = ct[None, :] == cities[:, None]
pct_np = ((dt[None, :] > 60) & city_mask).sum(axis=1) / city_mask.sum(axis=1) * 100

# 5 x 3 matrix of mean delivery time (rows = cities, columns = weathers)
weather_mask = wt[None, :] == weathers[:, None]
cw_mask = city_mask[:, None, :] & weather_mask[None, :, :]
mat_np = (cw_mask * dt).sum(axis=2) / cw_mask.sum(axis=2)

# the same two results from pandas
over = train.assign(over60=train["delivery_time_min"] > 60)
pct_pd = (over.groupby("city")["over60"].mean() * 100).loc[cities].to_numpy()
mat_pd = (train.pivot_table(index="city", columns="weather",
                            values="delivery_time_min", aggfunc="mean")
          .loc[cities, weathers].to_numpy())

d1 = np.abs(pct_np - pct_pd).max()
d2 = np.abs(mat_np - mat_pd).max()
print("cities:", list(cities))
print("percent over 60 (NumPy):", pct_np.round(2))
print("5x3 mean matrix (NumPy):")
print(mat_np.round(3))
print("max abs difference vs pandas:", d1, d2)
assert d1 < 1e-6 and d2 < 1e-6
print("NumPy and pandas agree")