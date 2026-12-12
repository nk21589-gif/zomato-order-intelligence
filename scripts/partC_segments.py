import numpy as np
import pandas as pd
from scipy.spatial.distance import cdist, pdist
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler

SEED = 42
cust = pd.read_csv("data/customers.csv")
cols = ["monthly_orders", "avg_order_value_inr", "promo_share", "late_night_share"]
Z = StandardScaler().fit_transform(cust[cols])

D = cdist(Z, Z)
rows = []
for k in range(2, 8):
    km = KMeans(n_clusters=k, n_init=10, random_state=SEED).fit(Z)
    lab = km.labels_
    inter = min(D[np.ix_(lab == a, lab == b)].min() for a in range(k) for b in range(a + 1, k))
    intra = max(pdist(Z[lab == c]).max() for c in range(k) if (lab == c).sum() > 1)
    rows.append({"K": k, "WCSS": round(km.inertia_, 1), "Dunn": round(inter / intra, 4)})
print(pd.DataFrame(rows).to_string(index=False))