# Adversarial `quant-skeptic` Audit (Round 2) — Phase 1 Valuation v4 (`dcf_vn_v4_dsrim_20261126`)

> Reviewer: `phase1-quant-skeptic` (`Bash, Read, Grep, Glob` live verification on binary `.parquet`, `.csv`, `.json`, and scripts, 2026-11-26).

## Executive Summary & Verdict: **`REFUTED`** *(Self-Check, Remediation & Math Reproduce Cleanly, BUT Attacks #1 & #8 FAIL on `calc/p1_build_panel.py` Binary Panel Assembly)*

Per [`quant-skeptic.md`](file:///home/trido/thanhdt/WorkingClaude/mike/agents_native/quant-skeptic.md), this round returns **`REFUTED`** (`confidence: high`):

While Round 1's auxiliary label/sign fix (`ic36_Vmkt_over_Vstar` in `p3_eval_and_bt.py:745-764`, `triad_summary.json`, `REPORT.md:107`), `p4_selfcheck_v4.py` (**29/29 PASS** across 3 TZs with bitwise identical MD5s), and independent binary `.parquet` recomputations (`Var_FE`, `OOS IC36`, `FLC`/`HAI`, `px_t1`, `S1` NAVs) match to `<= 2.22e-16` / `0.001 VND`, live binary `.parquet` inspection uncovered **two genuine, material bugs in `calc/p1_build_panel.py`** failing Attacks #1 and #8:

1. **Attack #1 FAIL (`p1_build_panel.py:616, 654-660`, plus `:557-563`)**: `F["N_next"] = F.groupby("ticker", sort=False).N.shift(-1)` pulls future-filing share counts (`known_next > time`) into `mc = Price * _N` on `2,962` `u2014` rows (`897` in embargo IS `2014-01..2017-12`). Because `_sevent` fires on cash dividends and `<5%` price-factor blips, `197` rows / `114` tickers multiply pre-event `Price` by future `N_next`, printing `+14%..+180%` phantom `mc` spikes (`ABW 2026-01`, `ABI 2025-07`, `ACG 2022-03`, `BMS 2025-07`, `BHS 2015-12`). `corp_actions.json` was not used.
2. **Attack #8 FAIL (`p1_build_panel.py:434-438`, `:252-254`)**: On 100% of banks (`has_liab = False`, `2,621` `u2014` rows / `28` banks), `E = BVPS * OShares` uses retroactively split-adjusted `BVPS` against unadjusted lagging `OShares` without an `osh_pit` cross-check or split guard, creating `67` bank-quarter V-shaped `-11%..-41%` equity crashes (`200` `u2014` rows across `23` banks: e.g., `VPB 2021Q2` `-41%`, `KLB 2025Q2` `-41%`, `MBB 2026Q2` `-20%` before its `2026-08-11` ex-date — falsely ejecting `MBB` from `S1_V4_a080_L1_f1` in `2026-08`) and polluting `lam_cs` (`NAB`, `VBB`, `MBB`, `VPB`, `TPB`, `VCB`).

*(Substantive note: fixing both bugs leaves the overall `NO-GO` verdict unchanged—`Var_FE ~51.8%–52.2%`, `tr_band_hit36 < D0`—but shifts `S1` CAGRs by `-0.97pp` to `+0.65pp`, reverses `V4_a080_L1 - D0` OOS spread from `+0.16pp` to `-0.50pp`, and cleans polluted `lam_cs` / `MBB` metrics.)*

---

## 8-Attack Scorecard
- Attack 1 (Look-ahead leak): **FAIL** (`N_next = shift(-1)` & VND `N_nxt = shift(-1)`)
- Attack 2 (OOS robustness): **PASS** (`NO-GO` holds even after `mc_old + E_fix`)
- Attack 3 (Panel curation / survivorship): **PASS**
- Attack 4 (Reproducibility & Selfcheck 0 VND): **PASS** (`p4_selfcheck_v4.py` 29/29 + binary `.parquet` recomputations `<= 2.22e-16`)
- Attack 5 (Param overfit): **PASS**
- Attack 6 (Capacity / ADV): **PASS**
- Attack 7 (Arithmetic / mechanism): **PASS** (R1 `ic36_Vmkt_over_Vstar` fix verified)
- Attack 8 (Double-count corp action): **FAIL** (`px_t1`/`bt_v4_holdings` clean, but bank `E = BVPS_adj * OShares_unadj` & pre-event `Price * N_next` fail)

## Required Remediations
1. Remove `N_next` / `N_nxt` `shift(-1)` look-ahead in `p1_build_panel.py`; compute strictly backward/PIT `N` & `mc` using backward-known ratios + PIT `corp_actions` (`ex_date <= time`, `osh_pit date <= time`) + clean fallback `mc = Price * N_pit` with split-adjusted factor when ex-date is PIT-confirmed (`ex_date <= time`) — NEVER reading future filings `known_next > time`.
2. Fix `E` & `pick_n` for banks (and any `has_liab == False` row) in `p1_build_panel.py` using PIT price-factor continuity (`E_pit` unadjusted for future `BVPS` splits before `ex_date`, or `osh_pit` cross-check + backward equity-continuity guard + excluding split-lag outliers from `lam_cs` / `dil_pit`).
3. Re-run `p1 -> p2 -> p3 -> p4` across 3 timezones, update `REPORT.md`, and verify in Round 3.

```json
{
  "finding_topic": "Phase 1 Valuation v4 (DS-RIM + 4-Factor Structural r_i + V_mkt) — NO-GO Research Finding",
  "verdict": "REFUTED",
  "confidence": "high",
  "checks": {
    "look_ahead_leak": "fail",
    "oos_robustness": "pass",
    "panel_curation_bias": "pass",
    "reproducibility_selfcheck": "pass",
    "param_overfit": "pass",
    "capacity_adv_realism": "pass",
    "arithmetic_mechanism": "pass",
    "double_count_adjustment": "fail"
  },
  "killer_objection": "p1_build_panel.py uses N_next=shift(-1) look-ahead in mc (2,962 u2014 rows; 197 +14%..+180% cash-div spikes) and unguarded E=BVPS_adj*OShares_unadj on 100% of banks (67 -11%..-41% E crashes across 23 banks polluting lam_cs and falsely ejecting MBB across 2026-08-11).",
  "recommended_reruns": [
    "Remove N_next/N_nxt shift(-1) look-ahead; use strictly PIT mc/N & bank E guard + osh_pit cross-check",
    "Re-run p1->p2->p3->p4 across 3 TZs, update REPORT.md, and verify in Round 3"
  ]
}
<<<END_VERDICT>>>
