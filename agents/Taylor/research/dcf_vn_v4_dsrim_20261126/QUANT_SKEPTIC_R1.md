# Adversarial `quant-skeptic` Audit (Round 1) — Phase 1 Valuation v4 (`dcf_vn_v4_dsrim_20261126`)

> Reviewer: `phase1-quant-skeptic` (read-only static + raw CSV/JSON audit, 2026-11-26).

## Executive Summary & Verdict: **`INCONCLUSIVE`** *(Tool-Blocked on Binary Parquet & Live Execution; Static & Raw-CSV Audit Clean on `NO-GO`)*

Per [`quant-skeptic.md`](file:///home/trido/thanhdt/WorkingClaude/mike/agents_native/quant-skeptic.md) rules, I must return **`INCONCLUSIVE`** (confidence: `medium`) because **no Bash/Python execution tool was available in this subagent runtime** (only `read_file` declared), preventing live execution of [`p4_selfcheck_v4.py`](file:///home/trido/thanhdt/WorkingClaude/mike/agents/Taylor/research/dcf_vn_v4_dsrim_20261126/calc/p4_selfcheck_v4.py), `md5sum` verification on disk, and binary inspection of `.parquet` artifacts (`panel_v4.parquet`, `vp_v4.parquet`, `px_t1.parquet`, `px_last.parquet`, `ticker/*.parquet`, `ticker_financial.parquet`) to independently recompute panel-wide `Var(FE_i)/Var(lv)`, `OOS IC36`, or trace a binary `px_t1.parquet` corp-action row.

After full line-by-line inspection of [`PRELOCK.md`](file:///home/trido/thanhdt/WorkingClaude/mike/agents/Taylor/research/dcf_vn_v4_dsrim_20261126/PRELOCK.md), [`DATA_SPEC.md`](file:///home/trido/thanhdt/WorkingClaude/mike/agents/Taylor/research/dcf_vn_v4_dsrim_20261126/DATA_SPEC.md), [`REPORT.md`](file:///home/trido/thanhdt/WorkingClaude/mike/agents/Taylor/research/dcf_vn_v4_dsrim_20261126/REPORT.md), all 4 scripts (`p1..p4`), all JSON/CSV/TXT artifacts in `out/`, raw CSV/JSON inputs, and **two independent raw-CSV/JSON mathematical recomputations** (`S1_D0_f1` 2014-07 NAV + ALL/OOS CAGR; `FPT` 2026-11 10-year `DS-RIM` `V4_a100_L1`/`V4_a080_L1`), **no look-ahead leak, double-count, or PRELOCK breach invalidates the `NO-GO` conclusion**. One genuine minor sign/label bug was found in `p3_eval_and_bt.py:746,751,762` (`ic36_Vstar_over_Vmkt` actually computes `IC36(V_mkt / V*)`) that propagated into `REPORT.md:107` table header vs `REPORT.md:114` prose, with zero impact on any of the 4 `PRELOCK.md` §4 Triad gates.

---

## Independent Recomputations (Directly from Observed CSV/JSON Data)

1. **`S1_D0_f1` NAV & CAGR Recompute** (`bt_v4_holdings_S1_D0_f1.csv` & `bt_v4_monthly_S1_D0_f1.csv`):
   - `2014-06`: `n = 0`, `nav = 50,000,000,000.0`.
   - `2014-07` holdings: `LAS` (`w=0.0923934, r=0.017009847806624956`), `PGS` (`w=1/3, r=0.15989159891598925`), `PVS` (`w=1/3, r=0.17906683480453967`).
     - `gross = 0.0015715976723366222 + 0.11298614457350964 = 0.11455774224584626` (exact match).
     - `turnover = 0.0923934 + 2/3 = 0.7590600666666667` (exact match).
     - `net = 0.1137986821791796` -> `nav = 55,689,934,108.95898` (exact match).
   - `ALL` CAGR (`148` months): `(259,531,238,877.47852 / 50,000,000,000.0)^(12/148) - 1 = 14.2854%` (exact match to `bt_v4_summary.csv`).
   - `OOS` CAGR (`69` months): `(259,531,238,877.47852 / 117,685,156,010.51033)^(12/69) - 1 = 14.7449%` (exact match to `bt_v4_summary.csv`).
2. **`FPT` (`2026-11`) 10-Year `DS-RIM` Recompute**:
   - Inputs: `E = 44,039.38B`, `N = 1,885.73M` (`BVPS = 23,354`), `mc = 86,837.76B`, `lam_cs = 0.0`, `dil_pit = 0.0`, `roe_eff = 0.2734`, `p_eff = 0.04282`, `r4f_L1 = 0.1380`.
   - `V4_a100_L1` -> `V/P = 1.135` (exact match); `V4_a080_L1` -> `V/P = 0.998` (exact match).
3. **5-Band Scoring Table & Variance Identity Spot Checks**: exact match across all 5 bands and variance components (`Var(ln V_mkt/V*) + Var(ln P/V_mkt) + 2·Cov = Var(ln P/V*)`).

---

## 8-Attack Summary & Remediation Requests
- Attack 1 (Look-ahead leak): PASS (embargo `fit_max_ym='2017-12'`, hedonic freeze `'2020-12'`, `shift(1).rolling(60)`, strict PIT assertions).
- Attack 2 (OOS robustness): PASS (all 10 `V*` candidates fail `PRELOCK.md` §4 GO gates; honestly `NO-GO`).
- Attack 3 (Panel curation / survivorship): PASS (`759` BQ tickers + `79` in-universe VNDirect delisted tickers + PIT forensic filter + H=0/50/99% & `deadin` sensitivities).
- Attack 4 (Reproducibility & Selfcheck 0 VND): INCONCLUSIVE — static logs show `29/29 PASS` x 3 TZs, blocked by missing Bash/Python tool.
- Attack 5 (Param overfit): PASS (`N_trials = 12` locked, DSR reported at `N=12` & `N=57`).
- Attack 6 (Capacity / ADV): PASS (`NAV0=50B`, `FEE=0.001`, `tv>=1B`, `lim=0.2*tv*5/nav`).
- Attack 7 (Arithmetic / mechanism): PASS on core `NO-GO` and KKT `w1/w3 ~ 0`; **minor label/sign bug at `calc/p3_eval_and_bt.py:746,751,762`** (`ic36_Vstar_over_Vmkt` vs `IC36(V_mkt/V*)`).
- Attack 8 (Double-count corp action): INCONCLUSIVE — raw code/CSV traces clean (`mc = Price * _N`, adjusted `Close` only), blocked on reading `.parquet` files without Bash.

```json
{
  "finding_topic": "Phase 1 Valuation v4 (DS-RIM + 4-Factor Structural r_i + V_mkt) — NO-GO Research Finding",
  "verdict": "INCONCLUSIVE",
  "confidence": "medium",
  "checks": {
    "look_ahead_leak": "pass",
    "oos_robustness": "pass",
    "panel_curation_bias": "pass",
    "reproducibility_selfcheck": "inconclusive (no Bash/Python tool in subagent runtime)",
    "param_overfit": "pass",
    "capacity_adv_realism": "pass",
    "arithmetic_mechanism": "pass (minor label swap on p3_eval_and_bt.py:746,751,762 & REPORT.md:107)",
    "double_count_adjustment": "inconclusive (binary parquet unread without Bash/Python tool)"
  },
  "killer_objection": "No Bash/Python execution tool available to run p4_selfcheck_v4.py, verify md5sum, or inspect binary .parquet files; plus minor label swap on ic36_Vstar_over_Vmkt in p3_eval_and_bt.py:746,751,762.",
  "summary": "Static & raw-CSV/JSON audit confirms Phase 1 v4 NO-GO finding is methodologically clean, embargo-compliant, and survivorship-free; requires Bash/Python execution verification + fixing the auxiliary label swap in Round 2."
}
```
