"""Drift checks: two-sample KS test and Population Stability Index (PSI) against the training reference."""
import numpy as np
import pandas as pd
from scipy import stats

NUMERIC = ["items", "order_value_inr", "distance_km", "prep_time_min", "rider_load", "promo_used"]
NOT_A_MODEL_FEATURE = {"prep_time_min", "rider_load"}      # monitored as data inputs, not model features
WEATHER = ["clear", "rain", "heavy_rain", "missing"]
EPS = 1e-4


def bin_edges(reference):
    """Quantile edges of the reference (10 bins); duplicate edges dropped, outer edges open."""
    q = np.unique(np.quantile(reference, np.linspace(0, 1, 11)))
    edges = q.copy()
    edges[0], edges[-1] = -np.inf, np.inf
    return edges


def psi_numeric(reference, actual):
    ref = reference[~np.isnan(reference)]
    act = actual[~np.isnan(actual)]
    edges = bin_edges(ref)
    e_counts, _ = np.histogram(ref, bins=edges)
    a_counts, _ = np.histogram(act, bins=edges)
    e = e_counts / e_counts.sum()
    a = a_counts / a_counts.sum()
    e = np.where(e == 0, EPS, e)                  # 1e-4 added to empty bins
    a = np.where(a == 0, EPS, a)
    return float(np.sum((a - e) * np.log(a / e))), len(e)


def psi_categorical(ref_labels, act_labels, categories):
    e = np.array([(ref_labels == c).mean() for c in categories])
    a = np.array([(act_labels == c).mean() for c in categories])
    e = np.where(e == 0, EPS, e)
    a = np.where(a == 0, EPS, a)
    return float(np.sum((a - e) * np.log(a / e)))


def label(psi):
    return "no drift" if psi < 0.1 else ("monitor" if psi <= 0.2 else "significant drift")


def numeric_table(reference_df, actual_df):
    rows = []
    for col in NUMERIC:
        ref = reference_df[col].to_numpy(dtype=float)
        act = actual_df[col].to_numpy(dtype=float)
        ks = stats.ks_2samp(ref[~np.isnan(ref)], act[~np.isnan(act)])
        psi, bins = psi_numeric(ref, act)
        rows.append({"feature": col, "bins": bins, "KS stat": round(ks.statistic, 4),
                     "KS p": round(ks.pvalue, 4), "PSI": round(psi, 4), "flag": label(psi),
                     "model feature": "no" if col in NOT_A_MODEL_FEATURE else "yes"})
    return pd.DataFrame(rows)


def weather_psi(reference_df, actual_df):
    ref = reference_df["weather"].fillna("missing").to_numpy()
    act = actual_df["weather"].fillna("missing").to_numpy()
    psi = psi_categorical(ref, act, WEATHER)
    return round(psi, 4), label(psi)