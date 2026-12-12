import numpy as np
import pandas as pd

SEED = 42
inter = pd.read_csv("data/interactions.csv")
n_users, n_items = inter["user_id"].max(), inter["restaurant_id"].max()
print("sparsity: %.4f (%d ratings over %d users x %d restaurants)" % (
    1 - len(inter) / (inter.user_id.nunique() * inter.restaurant_id.nunique()),
    len(inter), inter.user_id.nunique(), inter.restaurant_id.nunique()))

# hold out 20 percent of ratings at random (seed 42)
train = inter.sample(frac=0.8, random_state=SEED)
test = inter.drop(train.index)
global_mean = train["rating"].mean()


def fit(ratings):
    """User-restaurant matrix, user means, mean-centred matrix and item-item cosine similarity."""
    M = ratings.pivot_table(index="user_id", columns="restaurant_id", values="rating")
    M = M.reindex(index=range(1, n_users + 1), columns=range(1, n_items + 1))
    user_mean = M.mean(axis=1)
    C = M.sub(user_mean, axis=0).fillna(0.0)          # mean-centred; unrated entries count as 0
    norms = np.sqrt((C ** 2).sum(axis=0)).replace(0, np.nan)
    S = (C.T @ C).div(norms, axis=0).div(norms, axis=1).fillna(0.0)
    return M, C, user_mean, S


def predict(u, i, M, C, user_mean, S):
    if u not in user_mean.index or np.isnan(user_mean.get(u, np.nan)):
        return global_mean                             # no training rating at all
    rated = M.loc[u].dropna().index
    sims = S.loc[i, rated] if i in S.index else pd.Series(dtype=float)
    sims = sims[sims > 0].sort_values(ascending=False, kind="mergesort").head(10)
    if sims.empty:
        return user_mean[u]                            # no positive-similarity neighbour
    num = sum(s * C.loc[u, j] for j, s in sims.items())
    return user_mean[u] + num / sims.abs().sum()


M, C, um, S = fit(train)
pred_item = np.array([predict(r.user_id, r.restaurant_id, M, C, um, S) for r in test.itertuples()])
rmse_global = np.sqrt(np.mean((test["rating"] - global_mean) ** 2))
rmse_item = np.sqrt(np.mean((test["rating"].to_numpy() - pred_item) ** 2))
print("test RMSE  global mean: %.4f | item-based: %.4f" % (rmse_global, rmse_item))

# final top-5 lists: refit on ALL ratings, exclude anything the user has already rated
M2, C2, um2, S2 = fit(inter)
global_mean = inter["rating"].mean()
rated_all = inter.groupby("user_id")["restaurant_id"].apply(set).to_dict()
for u in [1, 2, 3]:
    cand = [i for i in range(1, n_items + 1) if i not in rated_all.get(u, set())]
    scored = [(i, predict(u, i, M2, C2, um2, S2)) for i in cand]
    scored.sort(key=lambda t: (-t[1], t[0]))
    print("user %d top 5:" % u, [(i, round(float(p), 3)) for i, p in scored[:5]])