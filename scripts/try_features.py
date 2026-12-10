import pandas as pd
from src.features import build_features, get_freq_counts

train = pd.read_csv("data/train_imputed.csv")
fc = get_freq_counts(train)
X = build_features(train, fc)

print("shape:", X.shape)
print(X.dtypes)
print("missing cells per column:")
print(X.isna().sum()[X.isna().sum() > 0])
print(X[["distance_km", "weather", "dist_x_rain", "dist_band", "is_peak", "hour_sin", "rest_freq"]].head(6))
print("dist_band counts:")
print(X["dist_band"].value_counts())
print("leaky columns present?", [c for c in ["prep_time_min", "delivery_time_min", "cancelled", "refund_issued"] if c in X.columns])