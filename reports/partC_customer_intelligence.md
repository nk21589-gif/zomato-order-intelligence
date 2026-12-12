\# Part C - Customer segmentation, anomaly detection and recommendation



\## 1. Choosing K (K-Means, standardised features, 10 initialisations, seed 42)



| K | WCSS | Dunn index |

| --- | --- | --- |

| 2 | 3587.0 | 0.1740 |

| 3 | 900.6 | 0.3342 |

| 4 | 811.8 | 0.0108 |

| 5 | 741.8 | 0.0138 |

| 6 | 702.1 | 0.0282 |

| 7 | 667.2 | 0.0282 |



WCSS falls steeply up to K = 3 and only gradually after it, so the elbow is at K = 3. The Dunn index is highest at K = 3 and collapses at K = 4, so a fourth cluster splits a group into parts that are not well separated. Both measures agree, and K = 3 is chosen.



\## 2. Segment profiles (unscaled means)



| Segment | Size | Monthly orders | Avg order value (INR) | Promo share | Late-night share | Name |

| --- | --- | --- | --- | --- | --- | --- |

| 0 | 338 | 5.08 | 647.27 | 0.150 | 0.402 | Late-night big spenders |

| 1 | 842 | 3.06 | 280.62 | 0.101 | 0.054 | Occasional light users |

| 2 | 620 | 9.01 | 421.31 | 0.451 | 0.097 | Frequent promo-driven users |



\*\*Actions\*\*

\- Late-night big spenders: offer premium late-night bundles, and confirm the address for late orders, since riders call after 11 pm under the safety rule.

\- Occasional light users: send a first-order reactivation offer with a modest discount after a period of inactivity.

\- Frequent promo-driven users: move them from discounts to a loyalty tier that rewards frequency, such as free delivery above a basket threshold.



\## 3. PCA on the four standardised features



| Component | Explained variance ratio |

| --- | --- |

| PC1 | 0.5341 |

| PC2 | 0.4046 |

| PC3 | 0.0337 |

| PC4 | 0.0276 |



The ratios sum to 1.000000. Three components are needed to keep 95 percent of the variance (cumulative 0.9724).



Two-dimensional centroid coordinates:



| Segment | PC1 | PC2 |

| --- | --- | --- |

| 0 | 1.434 | 2.230 |

| 1 | -1.511 | 0.040 |

| 2 | 1.270 | -1.270 |



\*\*Limitation:\*\* PCA is a linear method, so it can miss curved or cluster-shaped structure in the data. Each component also mixes all four original variables, which makes it harder to explain in business terms.

