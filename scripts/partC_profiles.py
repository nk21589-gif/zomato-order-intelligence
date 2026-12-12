import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.preprocessing import StandardScaler

SEED = 42
cust = pd.read_csv("data/customers.csv")
cols = ["monthly_orders", "avg_order_value_inr", "promo_share", "late_night_share"]
Z = StandardScaler().fit_transform(cust[cols])
km = KMeans(n_clusters=3, n_init=10, random_state=SEED).fit(Z)
cust["segment"] = km.labels_

prof = cust.groupby("segment")[cols].mean().round(3)
prof.insert(0, "size", cust.groupby("segment").size())
print("segment profiles (unscaled means):")
print(prof.to_string())

pca = PCA(random_state=SEED).fit(Z)
ratio = pca.explained_variance_ratio_
print("explained variance ratio:", np.round(ratio, 4), "sum", round(ratio.sum(), 6))
print("components for 95%:", int(np.argmax(np.cumsum(ratio) >= 0.95) + 1))

pca2 = PCA(n_components=2, random_state=SEED).fit(Z)
cent = pca2.transform(km.cluster_centers_)
print("centroids in 2-D PCA:")
print(pd.DataFrame(cent, columns=["PC1", "PC2"]).round(3).to_string())