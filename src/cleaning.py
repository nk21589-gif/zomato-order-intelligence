import numpy as np
import pandas as pd

MISS_COLS = ["distance_km", "prep_time_min", "rider_load", "weather"]


def missing_cells(df):
    """Count missing cells across the four columns the brief names."""
    return int(df[MISS_COLS].isna().sum().sum())


def clean_orders(df):
    log = [{"step": "raw file", "rows": len(df), "missing_cells": missing_cells(df)}]
    d = df.copy()

    # step 1: remove exact duplicate rows, keep the first copy
    d = d.drop_duplicates(keep="first").reset_index(drop=True)
    log.append({"step": "1. remove exact duplicates", "rows": len(d), "missing_cells": missing_cells(d)})

    # step 2: standardise strings
    for c in ["city", "weather", "payment_mode"]:
        d[c] = d[c].astype(str).str.strip()
    d["city"] = d["city"].str.title()
    d["city"] = d["city"].replace({"Bangalore": "Bengaluru"})
    d["weather"] = d["weather"].replace({"NA": np.nan})
    log.append({"step": "2. standardise strings (NA -> missing)", "rows": len(d), "missing_cells": missing_cells(d)})

    # step 3: correct types
    v = d["order_value_inr"].astype(str)
    v = v.str.replace("INR", "", regex=False).str.replace(",", "", regex=False).str.strip()
    d["order_value_inr"] = v.astype(float)

    ts = d["order_ts"].astype(str).str.strip()
    is_iso = ts.str.match(r"^\d{4}-\d{2}-\d{2} ")          # year-first rows
    parsed = pd.Series(pd.NaT, index=ts.index, dtype="datetime64[us]")
    parsed[is_iso] = pd.to_datetime(ts[is_iso], format="%Y-%m-%d %H:%M")
    parsed[~is_iso] = pd.to_datetime(ts[~is_iso], format="%d/%m/%Y %H:%M")
    d["order_ts"] = parsed
    log.append({"step": "3. correct types (value -> float, ts -> datetime)", "rows": len(d), "missing_cells": missing_cells(d)})

    # step 4: remove impossible values (extreme baskets are kept on purpose)
    bad = (d["items"] == 0) | (d["distance_km"] < 0)
    d = d.loc[~bad].reset_index(drop=True)
    log.append({"step": "4. remove impossible values (items=0, distance<0)", "rows": len(d), "missing_cells": missing_cells(d)})

    return d, log

CITIES = ["Bengaluru", "Mumbai", "Delhi", "Hyderabad", "Pune"]


def check_clean(d):
    """Plain assertions that fail loudly if the cleaning missed something."""
    assert not d.duplicated().any(), "duplicate rows remain"
    assert set(d["city"].unique()) == set(CITIES), "unexpected city names"
    assert (d["items"] >= 1).all(), "items < 1 present"
    assert (d["distance_km"].dropna() > 0).all(), "non-positive distance present"
    assert d["order_ts"].notna().all(), "unparsed timestamps"
    assert d["order_ts"].min() >= pd.Timestamp("2026-01-01 00:00"), "timestamp before window"
    assert d["order_ts"].max() <= pd.Timestamp("2026-04-30 23:59"), "timestamp after window"
    assert pd.api.types.is_numeric_dtype(d["order_value_inr"]), "order_value_inr not numeric"
    return True

def flag_outliers(train, test):
    """IQR fences learned on the training set, applied to both sets."""
    q1, q3 = train["order_value_inr"].quantile([0.25, 0.75])
    iqr = q3 - q1
    lower = q1 - 1.5 * iqr
    upper = q3 + 1.5 * iqr
    train = train.copy()
    test = test.copy()
    for part in (train, test):
        part["is_value_outlier"] = (
            (part["order_value_inr"] < lower) | (part["order_value_inr"] > upper)
        ).astype(int)
    return train, test, {"q1": q1, "q3": q3, "lower": lower, "upper": upper}

def impute_train_test(train, test):
    """Medians and mode learned on the training set, applied to both sets."""
    train = train.copy()
    test = test.copy()
    fill = {}
    for c in ["distance_km", "prep_time_min", "rider_load"]:
        fill[c] = float(train[c].median())
    fill["weather"] = train["weather"].mode().iloc[0]
    for part in (train, test):
        for c, value in fill.items():
            part[c] = part[c].fillna(value)
    for part in (train, test):
        assert part[MISS_COLS].isna().sum().sum() == 0, "missing values remain"
    return train, test, fill
