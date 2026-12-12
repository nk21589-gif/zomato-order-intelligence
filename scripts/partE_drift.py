import numpy as np
import pandas as pd

from mlops.drift import numeric_table, weather_psi

SEED = 42
ref = pd.read_csv("data/train.csv")
test = pd.read_csv("data/test.csv")

# shifted copy: distance +4 km, then relabel other rows to heavy_rain until it is 25 percent
shifted = test.copy()
shifted["distance_km"] = shifted["distance_km"] + 4
rng = np.random.default_rng(SEED)
heavy_now = int((shifted["weather"] == "heavy_rain").sum())
target = round(0.25 * len(shifted))
candidates = shifted.index[shifted["weather"] != "heavy_rain"].to_numpy()
pick = rng.choice(candidates, size=target - heavy_now, replace=False)
shifted.loc[pick, "weather"] = "heavy_rain"
print("heavy_rain share in shifted copy: %d of %d = %.4f (target %d)" % (
    int((shifted.weather == "heavy_rain").sum()), len(shifted),
    (shifted.weather == "heavy_rain").mean(), target))
print("reference rows with missing weather: %d of %d" % (ref.weather.isna().sum(), len(ref)))

print("\n(a) reference (train) vs test")
print(numeric_table(ref, test).to_string(index=False))
print("weather PSI:", weather_psi(ref, test))

print("\n(b) reference (train) vs shifted test")
print(numeric_table(ref, shifted).to_string(index=False))
print("weather PSI:", weather_psi(ref, shifted))