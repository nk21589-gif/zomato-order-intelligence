import os

import numpy as np
import pandas as pd

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_REST = None

NUM_FEATURES = ["distance_km", "rider_load", "items", "order_value_inr", "promo_used",
                "rating", "avg_prep_min", "price_tier", "hour_sin", "hour_cos",
                "is_peak", "rest_freq", "dist_x_rain"]
CAT_FEATURES = ["city", "weather", "payment_mode", "cuisine", "dist_band"]


def _restaurants():
    """Read restaurants.csv once and keep it in memory."""
    global _REST
    if _REST is None:
        _REST = pd.read_csv(os.path.join(_ROOT, "data", "restaurants.csv"))
    return _REST


def get_freq_counts(train):
    """How many training orders each restaurant has (learned from TRAIN only)."""
    return train["restaurant_id"].value_counts().to_dict()


def build_features(df, freq_counts):
    """Raw order rows in, model-ready feature table out (no target, no leaky columns)."""
    d = df.copy()
    d = d.merge(_restaurants(), on="restaurant_id", how="left").set_index(df.index)

    ts = pd.to_datetime(d["order_ts"])
    hour = ts.dt.hour + ts.dt.minute / 60.0
    d["is_peak"] = ((ts.dt.hour >= 19) & (ts.dt.hour <= 21)).astype(int)
    d["hour_sin"] = np.sin(2 * np.pi * hour / 24.0)
    d["hour_cos"] = np.cos(2 * np.pi * hour / 24.0)

    d["rest_freq"] = d["restaurant_id"].map(lambda r: freq_counts.get(int(r), 0)).astype(float)

    is_rain = d["weather"].isin(["rain", "heavy_rain"]).astype(int)
    d["dist_x_rain"] = d["distance_km"] * is_rain

    band = pd.cut(d["distance_km"], bins=[0, 3, 6, np.inf],
                  labels=["short", "medium", "long"], right=False).astype(object)
    d["dist_band"] = band.where(band.notna(), "missing")

    out = d[NUM_FEATURES + CAT_FEATURES].copy()
    for c in CAT_FEATURES:
        out[c] = out[c].astype(object).where(out[c].notna(), np.nan)
    for c in NUM_FEATURES:
        out[c] = out[c].astype(float)
    return out