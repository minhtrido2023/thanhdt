"""MDE/power cho PREREG_TRIAGE_EVAL (Fisher một phía, mô phỏng). Chạy: $DNA_PYEXE mde_calc.py"""
import numpy as np
from scipy.stats import fisher_exact, norm
rng = np.random.default_rng(20261204)
P0 = 13 / 17  # base rate REFUTED|INCONCLUSIVE r1, 17 file research/dd_*/skeptic/r1.json (04/12)
def power(n1, n0, p1, p0=P0, sims=4000, alpha=0.05):
    k = 0
    for _ in range(sims):
        a = rng.binomial(n1, p1); b = rng.binomial(n0, p0)
        k += fisher_exact([[a, n1 - a], [b, n0 - b]], alternative="greater")[1] < alpha
    return k / sims
print("P0", round(P0, 4))
for n1, n0 in [(6, 24), (10, 40), (15, 45), (20, 60)]:
    print("verdict n1=%d n0=%d" % (n1, n0), [(p1, round(power(n1, n0, p1), 2)) for p1 in (0.90, 0.95, 1.0)])
for n1, n0 in [(10, 40), (20, 80), (40, 160)]:
    print("MDE_sd one-sided a=.05 pw=.8 n1=%d n0=%d" % (n1, n0), round((norm.ppf(.95) + norm.ppf(.8)) * np.sqrt(1 / n1 + 1 / n0), 2))
# Crash proxy: p0 ~ 0.10 (Q4 OOS 3.8-10.4%), p1 ~ 0.35 (Q1 OOS 31.5-40.8%) -> power
for n1, n0 in [(10, 40), (20, 80), (40, 160)]:
    print("crash n1=%d n0=%d" % (n1, n0), [(p1, round(power(n1, n0, p1, p0=0.10), 2)) for p1 in (0.25, 0.35)])
