import pandas as pd
from scipy import stats

train = pd.read_csv("data/train_imputed.csv")
ALPHA = 0.05

# Test 2: delivery time across five cities (Kruskal-Wallis, because Test 1 showed non-normal data)
groups = [g["delivery_time_min"].to_numpy() for _, g in train.groupby("city")]
kw = stats.kruskal(*groups)
print("Test 2 Kruskal-Wallis: statistic = %.4f, p-value = %.3e" % (kw.statistic, kw.pvalue))
print("  decision:", "reject H0" if kw.pvalue < ALPHA else "fail to reject H0")

# Test 3: payment mode vs cancelled (chi-square test of independence)
observed = pd.crosstab(train["payment_mode"], train["cancelled"])
chi2, p, dof, expected = stats.chi2_contingency(observed)
print("Test 3 chi-square: chi2 = %.4f, dof = %d, p-value = %.3e" % (chi2, dof, p))
print("  decision:", "reject H0" if p < ALPHA else "fail to reject H0")
print("observed counts:")
print(observed)
print("expected counts under independence:")
print(pd.DataFrame(expected, index=observed.index, columns=observed.columns).round(1))