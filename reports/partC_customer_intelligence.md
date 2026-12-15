# Part C - Customer segmentation, anomaly detection and recommendation



## 1. Choosing K (K-Means, standardised features, 10 initialisations, seed 42)



| K | WCSS | Dunn index |

| --- | --- | --- |

| 2 | 3587.0 | 0.1740 |

| 3 | 900.6 | 0.3342 |

| 4 | 811.8 | 0.0108 |

| 5 | 741.8 | 0.0138 |

| 6 | 702.1 | 0.0282 |

| 7 | 667.2 | 0.0282 |



WCSS falls steeply up to K = 3 and only gradually after it, so the elbow is at K = 3. The Dunn index is highest at K = 3 and collapses at K = 4, so a fourth cluster splits a group into parts that are not well separated. Both measures agree, and K = 3 is chosen.



## 2. Segment profiles (unscaled means)



| Segment | Size | Monthly orders | Avg order value (INR) | Promo share | Late-night share | Name |

| --- | --- | --- | --- | --- | --- | --- |

| 0 | 338 | 5.08 | 647.27 | 0.150 | 0.402 | Late-night big spenders |

| 1 | 842 | 3.06 | 280.62 | 0.101 | 0.054 | Occasional light users |

| 2 | 620 | 9.01 | 421.31 | 0.451 | 0.097 | Frequent promo-driven users |



**Actions**

- Late-night big spenders: offer premium late-night bundles, and confirm the address for late orders, since riders call after 11 pm under the safety rule.

- Occasional light users: send a first-order reactivation offer with a modest discount after a period of inactivity.

- Frequent promo-driven users: move them from discounts to a loyalty tier that rewards frequency, such as free delivery above a basket threshold.



## 3. PCA on the four standardised features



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



**Limitation:** PCA is a linear method, so it can miss curved or cluster-shaped structure in the data. Each component also mixes all four original variables, which makes it harder to explain in business terms.



## 4. Anomaly detection



On the cleaned orders (11,960 rows, training and test together, median imputation), 120 of the 120 true anomalies from `anomaly_truth.csv` are present after cleaning.



| Method | Flagged | True positives | Precision | Recall | F1 |

| --- | --- | --- | --- | --- | --- |

| z-score, abs(z) > 3 | 120 | 120 | 1.000 | 1.000 | 1.000 |

| IQR 1.5 rule | 156 | 120 | 0.769 | 1.000 | 0.870 |

| Isolation forest, contamination 0.005 | 60 | 60 | 1.000 | 0.500 | 0.667 |

| Isolation forest, contamination 0.01 | 120 | 117 | 0.975 | 0.975 | 0.975 |

| Isolation forest, contamination 0.02 | 240 | 120 | 0.500 | 1.000 | 0.667 |



**Deployment recommendation.** We should deploy the isolation forest at contamination 0.01 for anomaly detection. In the evaluation table, it achieves an F1 score of 0.975 with only 3 false alarms and 3 missed anomalies, the most balanced trade-off across methods. Both z-score failure conditions are present here. Strong skew is clear from a skewness of 10.46, and the anomalies themselves inflate the mean to 1,019 (versus a median near 710) and the standard deviation to 2,722, which is masking. The injected baskets still exceed the cutoff of about 9,180, but moderate anomalies could slip past in production. Using five features together, without assuming a distribution shape, makes the isolation forest the safer choice, and choosing its contamination setting controls how many orders are flagged.

## 5. Item-based restaurant recommender

**Sparsity.** The rating matrix has 19,694 ratings over 2,996 users and 80 restaurants, so 91.8 percent of user-restaurant pairs are empty.

**Method.** Ratings were split 80/20 at random (seed 42). The user-restaurant matrix and each user's mean were fitted on the 80 percent training part, the ratings were mean-centred per user (unrated entries count as 0), and item-item cosine similarity was computed between restaurant columns. To predict a rating, the predictor takes the (at most) 10 rated restaurants with the highest positive similarity to the target restaurant, and returns the user's mean plus the similarity-weighted sum of their centred ratings, divided by the sum of absolute similarities. If no positive neighbour exists, it returns the user's mean; if the user has no training rating, it returns the global training mean.

**Test RMSE.** The global-mean predictor gives 1.1938 and the item-based predictor gives 1.0162, so the item-based predictor is lower.

**Why.** The item-based predictor uses each user's own ratings and the ratings of similar restaurants, while the global mean ignores taste entirely. Because 91.8 percent of user-restaurant pairs are empty, each prediction can draw on only a few overlapping ratings, so the improvement is real but moderate.

**Top-5 recommendations** (refitted on all ratings; restaurants the user has already rated are excluded):

| User | Rank 1 | Rank 2 | Rank 3 | Rank 4 | Rank 5 |
| --- | --- | --- | --- | --- | --- |
| 1 | 71 (2.469) | 58 (2.344) | 56 (2.289) | 46 (2.282) | 6 (2.279) |
| 2 | 42 (4.782) | 68 (4.724) | 10 (4.699) | 8 (4.680) | 59 (4.645) |
| 3 | 1 (4.000) | 11 (4.000) | 12 (4.000) | 13 (4.000) | 14 (4.000) |

Each cell shows the restaurant id and its predicted rating. User 3's five predictions are all 4.000 because none of the restaurants they rated has a positive-similarity neighbour, so the predictor falls back to the user's own mean, and ties are ordered by restaurant id. For user 3, none of the restaurants they rated is similar to the candidates, so the list is only the user's average and gives no real ranking; in production this case would fall back to popularity or a content-based suggestion.





