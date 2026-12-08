import pandas as pd
from scipy import stats

train = pd.read_csv("data/train_imputed.csv")
ALPHA = 0.05

clear = train.loc[train["weather"] == "clear", "delivery_time_min"].sample(500, random_state=42)
rain = train.loc[train["weather"] == "rain", "delivery_time_min"].sample(500, random_state=42)

sw_clear = stats.shapiro(clear)
sw_rain = stats.shapiro(rain)
print("Shapiro clear: W=%.4f p=%.3e" % (sw_clear.statistic, sw_clear.pvalue))
print("Shapiro rain : W=%.4f p=%.3e" % (sw_rain.statistic, sw_rain.pvalue))

normal = (sw_clear.pvalue > ALPHA) and (sw_rain.pvalue > ALPHA)
if normal:
    result = stats.ttest_ind(clear, rain)
    name = "independent t-test"
else:
    result = stats.mannwhitneyu(clear, rain, alternative="two-sided")
    name = "Mann-Whitney U"

print("test used:", name)
print("statistic = %.4f, p-value = %.3e" % (result.statistic, result.pvalue))
print("decision:", "reject H0" if result.pvalue < ALPHA else "fail to reject H0")