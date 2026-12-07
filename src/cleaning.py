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

    return d, log