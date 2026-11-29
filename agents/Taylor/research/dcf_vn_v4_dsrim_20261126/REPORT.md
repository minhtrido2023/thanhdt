# Phase 1 Quantitative Research Report — Valuation v4 (`DS-RIM + 4-Factor Structural r_i + V_mkt`)

**Date:** 2026-11-26 · **Author:** `phase1-quant-modeler` · **Scope:** Phase 1 Research Only (No live wiring; `PRELOCK.md` & `DATA_SPEC.md` unmodified)

> ## Explicit Verdict: **`NO-GO`**
>
> Evaluated strictly against all 4 acceptance & stop criteria in [`PRELOCK.md`](PRELOCK.md) §4 within the locked trial budget (`N_trials = 12`, `T01..T12`), **none of the `V*` candidates (`T01..T10`) passes all 4 Economic Convergence Triad gates**. Specifically:
> 1. **Criterion 1 (Total-Return Convergence 3–5Y) — FAIL / NO-GO:** All `V*` candidates have OOS `tr_band_hit36` (`4.13%–8.42%`) **below baseline `D0` (`8.51%`)**, with 95% bootstrap CIs vs `D0` strictly negative for every `DS-RIM` and `V4` variant (`-1.62pp` to `-4.38pp`).
> 2. **Criterion 2 (Price-Led Convergence & Anti-Drift) — PARTIAL / FAIL:** Anti-drift correlation passes cleanly (`Corr(Δln V*, Δln P)` = `0.049–0.092` at 3M, `0.129–0.205` at 12M, all `< 0.25`), **but** OOS price-led gap-closure share (`46.1%–53.8%`, and `59.8%–69.7%` relative to `V*_0`) falls short of the `≥ 70%` GO requirement.
> 3. **Criterion 3 (Between-Ticker Persistent Variance Share) — HARD NO-GO TRIGGERED:** `Var(ticker_mean(lv)) / Var(lv)` stays at **`51.40%–52.87%`** across 2014–2026 (`66.45%–69.21%` in OOS) vs baseline `D0`'s **`51.60%`**, triggering the explicit **NO-GO rule (`> 35%`)** across every `DS-RIM`, `4F r_i`, and combined `V4` trial.
> 4. **Criterion 4 (Portfolio Alpha Preservation) — FAIL / NO-GO FOR `V4_a080_L1` / `V4_BAND` / `seccap10`:** While `V4_a100_L1` (`15.56%`) and `R4F_only_L1` (`14.82%`) match or slightly exceed `S1_D0_f1` (`14.72%`) in OOS CAGR, **target `V4_a080_L1` (`13.38%`, `-1.34pp`) and `V4_BAND` (`13.58%`, `-1.14pp`) trail `S1_D0_f1` by `> 1.0%/yr`**, ALL-period CAGR drops `-0.41pp` to `-4.91pp` (`-2.34pp` on `V4_a100_L1`, `-4.08pp` on `V4_a080_L1`) due to cash drag (`n = 10.8–27.6` vs `36.7`), ICB4 10% sector-capped OOS CAGR drops to `8.22%–11.91%`, and every `V*` vs matched-N `S3f` E/P 95% bootstrap CI straddles 0.
>
> **Notable Genuine Improvements Observed (for Phase 2 / DD Reference Only, Not Sufficient to Override NO-GO):**
> - **Dirty-Surplus & Dilution Screen (`lam_cs`, `dil_pit`)**: Caught corporate governance traps `FLC` (`D0` cheap `57.1%` of months → `V4_a080_L1` cheap `1.0%`, warning `86.7%`) and `HAI` (`D0` cheap `55.2%` → `V4_a080_L1` cheap `9.4%`, warning `62.5%`), and lifted `V4_a100_L1` OOS `IC36` from `0.201` (`D0`) to **`0.231`** (`ic36_resid`: `0.121 → 0.136`, `ic36_resid2`: `0.099 → 0.114`).
> - **Hierarchical `V_mkt` (`ICB4 → ICB3 → ICB2`)**: `VMKT_MULT_ICB` strictly beat V3.1's broken `MULT_ROUTE` in cross-sectional `R²(ln P/B)` (`IS 0.150 → 0.197`; `OOS -0.141 → -0.101`), `RMSE(ln P)` (`0.730 → 0.710` IS; `0.786 → 0.772` OOS), and `IC36` (`0.125 → 0.148` IS; `0.075 → 0.087` OOS).
> - **Catalyst Paper Overlay**: OOS `ACTIVE_3pct` (`P ≤ 0.85·V*` & Catalyst ON) outperformed `PROBE_1pct` (`ex36 = +0.280` vs `+0.218` log on `V4_a080_L1`) while `TRUE_EXPENSIVE` (`P > V* & P ≥ V_mkt`) had `-0.50%` 12M return; however, a fixed `1%/3%` slot allocation left `64.4%` cash on `V4_a080_L1` (`13.38% → 8.09%` CAGR).

---

## 1. PRELOCK §4 Acceptance Scorecard

| Criterion (`PRELOCK.md` §4) | GO Threshold | NO-GO Rule | Baseline `D0` | Best `V*` (`V4_a100_L1`) | Target `V*` (`V4_a080_L1`) | Status |
|---|---|---|---|---|---|---|
| **1. Total-Return Convergence 3–5Y** (`tr_band_hit36` / `tr_band_hit60` OOS) | Lower 95% CI vs `D0` `> 0` | Does not beat `D0` | `8.51%` / `6.37%` | `6.84%` (`-1.67pp [-2.70, -1.04]`) / `6.17%` | `5.50%` (`-3.01pp [-3.58, -2.06]`) / `4.50%` | **NO-GO** |
| **2. Price-Led & Anti-Drift** (`price_led_share_gap` / `Corr(Δln V*, Δln P)` OOS 3M & 12M) | `Price-led ≥ 70%` AND `Corr < 0.25` | `Corr ≥ 0.30` | `54.5%` (`67.0%` vs `V*_0`); `0.052` / `0.115` | `52.2%` (`59.8%`); `0.089` / `0.205` | `50.2%` (`64.7%`); `0.074` / `0.181` | **FAIL** (`<70%` price-led; Anti-drift PASS) |
| **3. Between-Ticker Fixed Effect Share** (`Var(FE_i)/Var(lv)`) | Reduce `~51% → < 30%` | Remains **`> 35%`** | `51.60%` (`OOS 68.56%`) | `52.87%` (`OOS 68.86%`) | `52.19%` (`OOS 67.90%`) | **HARD NO-GO** (`>35%`) |
| **4. Portfolio OOS Alpha** (`S1` CAGR, sector cap, matched `S3f` CI) | `OOS CAGR ≥ S1-D0`, lower 95% CI vs `E/P` `≥ 0` | Trails `S1-D0` by `> 1.0%/yr` or loses to `E/P` | `14.72%` (`ALL 14.65%`, `seccap10 OOS 11.25%`) | `15.56%` (`+0.84pp` vs D0; vs S3f `+3.73pp [-0.20, +6.60]`; `seccap10 11.91%`) | `13.38%` (`-1.34pp` vs D0; vs S3f `+5.47pp [-2.66, +12.35]`; `seccap10 8.93%`) | **FAIL / NO-GO** (`V4_a080_L1 -1.34pp`, `V4_BAND -1.14pp`, `seccap10` cash drag, CIs straddle 0) |

---

## 2. Data Contract, PIT Audit & Baseline `D0` Sanity Check

- **Panel (`out/panel_v4.parquet`, `out/panel_build.json`)**: `188,933` rows × `125` columns (`1,556` tickers across `2008-01..2026-11`; `56,880` in-universe 2014+ rows: `54,025` BQ + `2,855` VNDirect delisted across `79` delisted tickers in-universe).
- **Strict PIT, Bank `E`, 3-Tier `N_pit` & Embargo Discipline**:
  - `known <= time` across all `188,933` rows; `Release_Date <= known` (`176,188` rows); `osh_date <= known` (`87,339` rows); `osh_date_t <= time` (`87,683` rows); `bank_known <= time` (`3,084` rows); `rat_time <= time` (`141,488` rows); zero `shift(-1)` look-ahead and no `N_next` column.
  - Bank `E` basis & 3-tier backward-causal `N_pit`/`mc`: `E_src` uses `58,580 TA-L` and `1,133 MC/PB` (eliminating `E = TA - L` bank sub-ledger drops; `0` single-report drops `< 0.85` with `np_ttm >= 0`); `N_pit` uses `tier1_osh_pit_rows = 3,546`, `tier2_corp_actions_rows = 1`, `tier3_dpf_fallback_rows = 1,554`, passing all spot checks (`MBB 2026-07 E = 156.76T`, `MBB 2026-08 N_pit = 10.07B`, `ABW 2026-01 mc = 1.123T`, `TPB 2026-10 N_pit = 3.19B`).
  - `lam_cs` coverage (`2014+ in_universe`): `91.08%` non-null (`p50 = 3.42%`, `p75 = 14.05%`, `p90 = 34.80%`, `mean = 8.97%`); `dil_pit` coverage: `95.70%` (`p50 = 1.09%`, `p75 = 7.75%`, `mean = 5.59%`).
  - Embargoed IS fit window for 4-factor $r_{i,t}$: strictly **`2014-01 <= ym <= 2017-12`** (`fit_max_ym = "2017-12"`, zero 36M label overlap into OOS `2021-01+`).
  - Hedonic `V_mkt` freeze: strictly **`2020-12`** (`hed_freeze_ym = "2020-12"`, fitted on `2016-01..2020-12`).
  - Evaluation eras: **IS** `2014-01..2020-12` (complete 12–60M forward windows); **OOS** `2021-01..2026-10` (36M `<=2023-10`, 48M `<=2022-10`, 60M `<=2021-10`; portfolio backtest `2014-06..2026-09`, 148 months, OOS `2021-01..2026-09`, 69 months).
- **`D0` Baseline Sanity Check (aligned with V3.1)**:
  - `S1_D0_f1` `ALL` CAGR = **`14.65%`** (`OOS = 14.72%`).
  - `D0` between-ticker variance share (`2014+ in_universe`) = **`51.58%`** (`51.60%` over `2014-01..2026-10`, matching V3.1/PRELOCK `~51%`).

---

## 3. Full 12-Trial Comparison Table (`T01..T12`) & Baselines

All metrics on `in_universe` rows (`H = 50%` delisted haircut, `B = 2000` year-block bootstrap seed `20261126`). `T01..T10` are `V*` candidates; `T11..T12` are `V_mkt` references.

### 3.1 Valuation & Convergence Metrics (OOS unless noted; IS in `out/metrics_v4.csv`)

| ID | Model | Cov (IS/OOS) | IC36 (IS / OOS) | IC36_resid (IS / OOS) | tr_hit36 (IS / OOS) | tr_hit60 (IS / OOS) | U_hit36 (IS / OOS) | U_stat36 (IS / OOS) | Price-Led Gap (OOS) | Corr ΔV,ΔP 3m/12m (OOS) | Var_FE ALL (2014+) | Var_FE OOS |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Base | `D0` | 95.6 / 96.3 | .158 / .201 | .056 / .121 | 7.88 / 8.51 | 5.92 / 6.37 | 66.0 / 62.4 | 67.4 / 61.9 | 54.5% | .052 / .115 | **51.6%** | 68.6% |
| Base | `MULT_ROUTE` | 87.0 / 98.3 | .125 / .075 | .054 / .030 | 7.80 / 8.52 | 6.56 / 7.10 | 67.8 / 58.0 | 65.4 / 51.7 | 40.8% | .058 / .127 | 51.4% | 61.8% |
| Base | `N0` | 83.6 / 95.2 | .021 / .049 | .020 / .099 | 6.53 / 8.50 | 5.18 / 7.68 | 78.6 / 69.3 | 69.0 / 59.0 | 66.2% | .050 / .054 | 31.9% | 41.9% |
| Base | `EP` | 98.2 / 99.5 | .147 / .268 | -.080 / -.185 | — | — | — | — | — | — | — | — |
| **T01** | `DSRIM_a100` | 95.6 / 96.3 | .176 / .230 | .099 / .137 | 6.46 / 6.89 | 5.14 / 6.17 | 71.6 / 64.4 | 69.4 / 63.0 | 52.8% | .059 / .145 | **52.8%** | 68.3% |
| **T02** | `DSRIM_a080` | 95.6 / 96.3 | .144 / .193 | .073 / .114 | 4.87 / 5.57 | 4.12 / 4.48 | 74.3 / 75.5 | 70.9 / 69.4 | 53.7% | .050 / .134 | **52.2%** | 67.5% |
| **T03** | `DSRIM_a065` | 95.6 / 96.3 | .109 / .146 | .043 / .088 | 4.37 / 4.52 | 3.69 / 4.03 | 77.1 / 72.0 | 65.7 / 68.0 | 46.2% | .049 / .129 | **51.4%** | 66.5% |
| **T04** | `R4F_only_L1` | 95.6 / 96.3 | .162 / .203 | .057 / .122 | 7.07 / 8.42 | 5.68 / 6.55 | 64.3 / 58.8 | 67.0 / 59.3 | 53.8% | .092 / .189 | **51.8%** | 69.2% |
| **T05** | `R4F_only_L10` | 95.6 / 96.3 | .159 / .200 | .056 / .121 | 7.03 / 8.30 | 5.69 / 6.51 | 64.7 / 58.8 | 66.5 / 59.9 | 52.0% | .092 / .186 | **51.8%** | 69.1% |
| **T06** | `V4_a100_L1` | 95.6 / 96.3 | **.179 / .231** | **.099 / .136** | 6.00 / 6.84 | 4.70 / 6.17 | 71.6 / 61.9 | 68.0 / 62.6 | 52.2% | .089 / .205 | **52.9%** | 68.9% |
| **T07** | `V4_a080_L1` | 95.6 / 96.3 | .148 / .193 | .073 / .113 | 4.62 / 5.50 | 3.69 / 4.50 | 78.4 / 63.5 | 69.6 / 63.5 | 50.2% | .074 / .181 | **52.2%** | 67.9% |
| **T08** | `V4_a065_L1` | 95.6 / 96.3 | .112 / .147 | .043 / .088 | 4.22 / 4.13 | 3.67 / 3.96 | 79.5 / 65.6 | 65.4 / 59.0 | 46.1% | .068 / .169 | **51.4%** | 66.9% |
| **T09** | `V4_a080_L10` | 95.6 / 96.3 | .147 / .191 | .074 / .113 | 4.65 / 5.42 | 3.74 / 4.46 | 78.8 / 64.3 | 69.4 / 63.1 | 49.9% | .073 / .180 | **52.2%** | 67.9% |
| **T10** | `V4_BAND` | 95.6 / 96.3 | .148 / .194 | .073 / .114 | 4.61 / 5.47 | 3.72 / 4.53 | 78.5 / 63.5 | 68.7 / 64.7 | 49.4% | .074 / .181 | **52.2%** | 67.9% |
| **T11** | `VMKT_MULT_ICB` | 87.0 / 98.3 | .148 / .087 | .089 / .065 | 8.69 / 9.49 | 6.78 / 8.10 | 67.3 / 58.1 | 63.3 / 55.4 | 44.6% | .054 / .119 | 49.6% | 60.0% |
| **T12** | `VMKT_HED_ICB` | 83.8 / 95.6 | .109 / .120 | .020 / .073 | 8.66 / 10.36 | 6.96 / 7.62 | 67.9 / 60.3 | 60.8 / 53.1 | 36.5% | .109 / .259 | 49.2% | 61.9% |

*Why `DS-RIM` hurt `tr_band_hit` and `n` while raising floor-hits:* Under `DS-RIM`, `roe_eff = roe_tc5*(1 - lam_cs) - 0.5*dil_pit` reduces ROE by median `1.75pp` (`75th = 4.91pp`), and anchoring `p_eff` to `Dividend_Min3Y / max(BVPS, 1)` gives median `p_eff = 2.07%` (`ret_eff = 97.93%`), making `(1 - alpha_r)*g_t*B` subtract further residual value even for low-ROE firms. Floor hits (`V* == 0.2 * B_adj`) rise from `10.6%` (`D0`) to `25.4%` (`DSRIM_a100`), `35.6%` (`V4_a080_L1`), and `45.3%` (`V4_a065_L1`), pulling `median(V*/P)` down from `0.750` (`D0`) to `0.436` (`V4_a080_L1`) and moving `(P_{t+h} + CumDiv) / V*_t` out of `[0.90, 1.10]`.

### 3.2 Portfolio Backtest (`S1`, `S1_seccap10`, Matched `S3f`, Bootstrap & DSR)

| Strategy | ALL CAGR | IS CAGR | OOS CAGR | Sharpe (ALL) | MaxDD (ALL) | Avg N | Invested | OOS vs D0 [95% CI] (pp) | OOS vs S3f [95% CI] (pp) | OOS `seccap10` | DSR_act (N=12 / N=57) |
|---|---:|---:|---:|---:|---:|---:|---:|---|---|---:|---:|
| `EW_f1` | 6.12% | 7.22% | 4.87% | 0.367 | -51.7% | 264.7 | 100.0% | — | — | — | — |
| `S1_D0_f1` | **14.65%** | 14.60% | 14.72% | **0.722** | -41.0% | 36.7 | 84.5% | `0.00` | `+0.30 [-3.40, +2.92]` | 11.25% | .978 / .927 |
| `S3f_D0_f1` (E/P) | 12.65% | 11.12% | 14.42% | 0.629 | -42.5% | 36.7 | 85.9% | — | `0.00` | — | — |
| **T01** `S1_DSRIM_a100_f1` | 12.51% | 10.32% | 15.07% | 0.648 | -38.7% | 27.6 | 83.0% | `+0.35 [-5.08, +3.23]` | `+2.24 [-3.19, +6.44]` | 11.00% | .714 / .508 |
| **T02** `S1_DSRIM_a080_f1` | 10.74% | 7.75% | 14.26% | 0.576 | -41.6% | 17.3 | 75.8% | `-0.46 [-9.56, +5.22]` | `+4.25 [-3.68, +11.03]` | 9.81% | .392 / .205 |
| **T03** `S1_DSRIM_a065_f1` | 9.75% | 5.95% | 14.26% | 0.546 | -41.3% | 11.7 | 67.4% | `-0.46 [-10.04, +4.99]` | `-0.16 [-11.57, +6.87]` | 8.22% | .250 / .109 |
| **T04** `S1_R4F_only_L1_f1` | 14.05% | 13.38% | 14.82% | 0.701 | -41.6% | 35.1 | 84.2% | `+0.10 [-1.27, +1.49]` | `+0.32 [-2.36, +2.37]` | 11.28% | .955 / .874 |
| **T05** `S1_R4F_only_L10_f1` | 14.24% | 14.17% | 14.33% | 0.711 | -41.3% | 34.6 | 82.9% | `-0.39 [-1.83, +1.13]` | `-0.10 [-3.98, +3.34]` | 10.96% | .960 / .884 |
| **T06** `S1_V4_a100_L1_f1` | 12.31% | 9.55% | **15.56%** | 0.642 | -43.2% | 25.9 | 81.8% | `+0.84 [-4.33, +3.09]` | `+3.73 [-0.20, +6.60]` | **11.91%** | .669 / .457 |
| **T07** `S1_V4_a080_L1_f1` | 10.58% | 8.18% | 13.38% | 0.571 | -39.6% | 16.1 | 73.2% | `-1.34 [-8.90, +4.15]` | `+5.47 [-2.66, +12.35]` | 8.93% | .379 / .196 |
| **T08** `S1_V4_a065_L1_f1` | 10.16% | 6.64% | 14.33% | 0.560 | -38.1% | 10.8 | 66.5% | `-0.39 [-10.46, +6.61]` | `+10.28 [-1.53, +19.86]` | 8.81% | .283 / .129 |
| **T09** `S1_V4_a080_L10_f1` | 11.09% | 8.32% | 14.36% | 0.597 | -40.6% | 16.0 | 71.9% | `-0.36 [-9.52, +5.29]` | `+6.71 [-1.37, +13.92]` | 9.79% | .422 / .228 |
| **T10** `S1_V4_BAND_f1` | 10.59% | 8.04% | 13.58% | 0.571 | -40.4% | 16.0 | 73.1% | `-1.14 [-9.29, +4.72]` | `+4.12 [-4.88, +11.15]` | 9.23% | .378 / .195 |
| **T11** `S1_VMKT_MULT_ICB_f1` | 13.03% | 15.14% | 10.67% | 0.633 | -43.7% | 41.2 | 82.0% | **`-4.05 [-5.72, -1.25]`** | `-3.76 [-7.60, +0.45]` | 8.44% | .829 / .678 |
| **T12** `S1_VMKT_HED_ICB_f1` | 13.65% | 12.26% | 15.25% | 0.648 | -41.8% | 35.6 | 81.6% | `+0.53 [-2.97, +6.42]` | `+0.83 [-4.47, +6.90]` | 9.44% | .835 / .685 |

---

## 4. Triad Decomposition, Bootstrap CIs & Sensitivity Matrix

### 4.1 Economic Convergence Triad — Selected Key Comparisons

- **Criterion 1 (`tr_band_hit` & `U_hit36` bootstrap vs `D0`, `B = 2000`, seed `20261126`)**:
  - `V4_a100_L1` vs `D0`: `tr_band_hit36` OOS `-1.67pp [-2.70, -1.04]`, IS `-1.89pp [-3.06, -0.72]`; `U_hit36` OOS `-0.50pp [-31.25, +11.11]`.
  - `V4_a080_L1` vs `D0`: `tr_band_hit36` OOS `-3.01pp [-3.58, -2.06]`, IS `-3.26pp [-4.04, -2.43]`; `U_hit36` OOS `+1.16pp [-27.08, +13.33]` (`U_hit36` IS `+12.39pp [+2.76, +17.88]`).
  - `R4F_only_L1` vs `D0`: `tr_band_hit36` OOS `-0.08pp [-0.93, +0.29]`, `tr_band_hit60` OOS `+0.18pp` (1 calendar year 2021).
- **Criterion 2 (Price-Led vs Fundamental Drift)**:
  - All `V*` models pass Anti-Drift (`Corr(Δln V*, Δln Close)` OOS 3M `0.049–0.092`, 12M `0.129–0.205`; `Δln mc` 12M `0.173–0.252` — all well below `0.25`/`0.30`).
  - However, on converged cheap events (`lv_{t*} <= 0` within 36M), OOS gap closure `price_led_share_gap` is `46.1%–53.8%` (`price_led_share_v0` `59.8%–69.7%`, `U_hit/(U_hit+U_fall)` `85.1%–91.4%`), missing the `≥ 70%` threshold because fundamental value `V*` shifted downward during holding windows on roughly half the gap.
- **Criterion 3 (`(V_mkt / V*) × (P / V_mkt)` Variance Decomposition — `out/triad_summary.json`)**:

| Pair (OOS, `n = 30,095`) | `Var(ln P/V*)` | `Var(ln V_mkt/V*)` | `Var(ln P/V_mkt)` | `2·Cov` | `FE Share(P/V*)` | `FE Share(V_mkt/V*)` | `FE Share(P/V_mkt)` | `IC36(V_mkt/V*)` | `IC36(V_mkt/P)` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `D0` × `VMKT_MULT_ICB` | 0.681 | 0.352 | 0.564 | -0.235 | 68.5% | 64.4% | 60.3% | -0.126 | +0.087 |
| `V4_a080_L1` × `VMKT_MULT_ICB` | 0.674 | 0.489 | 0.564 | -0.379 | 67.8% | 68.9% | 60.3% | -0.140 | +0.087 |
| `V4_a100_L1` × `VMKT_MULT_ICB` | 0.694 | 0.471 | 0.564 | -0.340 | 68.7% | 68.5% | 60.3% | -0.177 | +0.087 |
| `V4_a080_L1` × `VMKT_HED_ICB` | 0.672 | 0.346 | 0.423 | -0.098 | 67.6% | 69.3% | 61.9% | -0.142 | +0.120 |

Look at what the decomposition proves: `68.5%–69.3%` of the divergence between `V_mkt` and `V*` (`ln(V_mkt / V*)`) is **persistent ticker fixed effects** with negative `IC36(V_mkt/V*)` (`-0.126` to `-0.177`), meaning market multiples permanently re-rate/de-rate firms relative to book/ROE-based RIM formulas (`V*`), and neither dirty-surplus leakage nor 4F `r_i` eliminates that permanent cross-stock wedge.

### 4.2 Sensitivity Matrix (`out/sensitivity_v4.json`, OOS `2021-01..2026-09` & ALL `2014-06..2026-09`)

| Sensitivity Case | `EW` (ALL/OOS) | `D0` (ALL/OOS) | `DSRIM_a080` (ALL/OOS) | `R4F_only_L1` (ALL/OOS) | `V4_a100_L1` (ALL/OOS) | `V4_a080_L1` (ALL/OOS) | `V4_BAND` (ALL/OOS) |
|---|---:|---:|---:|---:|---:|---:|---:|
| **Baseline (`f1`, `H=50%`)** | 6.12 / 4.87 | 14.65 / 14.72 | 10.74 / 14.26 | 14.05 / 14.82 | 12.31 / 15.56 | 10.58 / 13.38 | 10.59 / 13.58 |
| **Haircut `H=0%`** | 6.83 / 5.42 | 14.65 / 14.72 | 10.74 / 14.26 | 14.05 / 14.82 | 12.31 / 15.56 | 10.58 / 13.38 | 10.59 / 13.58 |
| **Haircut `H=99%`** | 5.43 / 4.34 | 14.65 / 14.72 | 10.74 / 14.26 | 14.05 / 14.82 | 12.31 / 15.56 | 10.58 / 13.38 | 10.59 / 13.58 |
| **Floor `f0` (`0` VND)** | 7.10 / 5.73 | 13.03 / 13.49 | 10.06 / 12.69 | 12.96 / 13.57 | 11.45 / 13.95 | 9.35 / 11.78 | 9.40 / 12.09 |
| **Floor `f5` (`5B` VND)** | 2.35 / 4.13 | 13.23 / 19.03 | 8.74 / 15.99 | 12.07 / 18.99 | 9.39 / 17.95 | 10.80 / 16.52 | 10.85 / 16.86 |
| **`deadin` (`VND` bypasses rating)** | 7.01 / 4.73 | 12.05 / 13.43 | 8.58 / 12.21 | 11.62 / 13.55 | 10.21 / 13.33 | 8.10 / 11.21 | 8.15 / 11.41 |

*(Note: `S1` strategies with `rating <= 3` were immune to `H=0%` vs `H=99%` because `rating <= 3` + `tv >= 1e9` avoided delistings during held windows, whereas `deadin` lowers `S1` ALL CAGR by `-2.1pp` to `-2.6pp`.)*

---

## 5. Component B: 4-Factor Structural $r_{i,t}$ Calibration & 5-Band Scoring Table

- **Embargoed IS Fit Window (`2014-01 <= ym <= 2017-12`)**:
  - Pool size: `13,357` in-universe rows; strictly monotone invertible rows (`r_impl ∈ (0.080, 0.250)`): **`3,752`** rows across **`224`** tickers. (Low-ROE rows `< ~0.08` cannot invert `DS-RIM(r) = P/B` above `0.2` floor without censoring bias.)
- **Monotone MSE-Ridge Fits (`scipy.optimize.lsq_linear`, `w1 <= 0, w2 >= 0, w3 >= 0, w4 <= 0`)**:
  - **`L1` (`eta = 1.0`)**: `b0 = 0.06729`, `w = [~0.0 (-5.6e-14), +0.00171, ~0.0 (+1.6e-19), -0.00158]`, `gkf5_oof_rmse = 0.03869`, `gkf5_mean_fold_corr = +0.1020`, `loto_oof_rmse = 0.03876`, `loto_oof_corr = -0.0171`.
  - **`L10` (`eta = 10.0`)**: `b0 = 0.06700`, `w = [~0.0, +0.00025, ~0.0, -0.00030]`, `gkf5_oof_rmse = 0.03873`, `gkf5_mean_fold_corr = +0.1004`, `loto_oof_corr = -0.3345` (intercept fold-offset artifact as `w -> 0`).
  - *Diagnostic Unconstrained OLS*: `b0 = 0.06704`, `w = [+0.00075, +0.00555, -0.00211, -0.00297]` — showing why `w1` and `w3` hit the sign-constraint boundary `0.0` (`z1` correlated `+0.237` with `roe_eff` and `r_impl` correlated `+0.201` with `roe_eff`, leaving `corr(z1, s_fit) = +0.016` and `corr(z3, s_fit) = -0.032`).
- **Frozen 5-Band Scoring Table (`out/r4f_scoring_table.json`, `T10` `V4_BAND`)**:
  `score = -5.58e-14*z1 + 0.001709*z2 + 1.58e-19*z3 - 0.001576*z4`; thresholds `[-0.001661, -0.000551, +0.000341, +0.001358]`:

| Band | Risk Tier | Embargo IS Count | Spread over `deposit_rate` | Implied `r` at `dep = 7.40%` (Nov 2026) |
|---|---|---:|---:|---:|
| **Band 1** | `B1_LowestRisk` | 2,811 | `+6.43%` (`0.064343`) | **`13.83%`** |
| **Band 2** | `B2_LowRisk` | 2,811 | `+6.63%` (`0.066258`) | **`14.03%`** |
| **Band 3** | `B3_MidRisk` | 2,810 | `+6.72%` (`0.067176`) | **`14.12%`** |
| **Band 4** | `B4_HighRisk` | 2,811 | `+6.81%` (`0.068120`) | **`14.21%`** |
| **Band 5** | `B5_HighestRisk` | 2,811 | `+7.03%` (`0.070324`) | **`14.43%`** |

*(Because `z2` and `z4` explain only `1.01%` constrained / `1.79%` OLS of raw cross-sectional `s_fit` variance, the 5 bands span `60 bps` around `deposit_rate + 6.73%`, keeping `r_{i,t}` dynamically anchored to Vietnam's deposit-rate cycle `[11.1%..14.5%]` well within `[10.0%, 15.5%]`.)*

---

## 6. Component C: `V_mkt` `ICB4 → ICB3 → ICB2` vs V3.1 `route` Comparison

Hierarchical P/B fallback breakdown (`2014+ in_universe`): **`ICB4 = 66.44%`**, **`ICB3 = 10.41%`**, **`ICB2 = 10.39%`**, **`MKT = 12.77%`** (eliminating V3.1's `78.5%` single-bucket `COMPOUNDER` collapse).

| Model | Era | `n` | `cs_R²(ln P/B)` | `RMSE(ln P)` | `MAE(ln P)` | `IC12` | `IC36` | `Var_FE` | `S1 CAGR` |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `MULT_ROUTE` (V3.1 diag) | IS | 21,834 | 0.150 | 0.730 | 0.553 | 0.096 | 0.125 | 61.7% | — |
| `VMKT_MULT_ICB` (`T11`) | IS | 21,834 | **0.197** | **0.710** | **0.533** | **0.108** | **0.148** | 60.8% | 15.14% |
| `VMKT_HED_ICB` (`T12`) | IS | 21,020 | **0.380** | **0.620** | **0.471** | 0.045 | 0.109 | 61.4% | 12.26% |
| `MULT_ROUTE` (V3.1 diag) | OOS | 30,882 | -0.141 | 0.786 | 0.572 | 0.083 | 0.075 | 61.9% | — |
| `VMKT_MULT_ICB` (`T11`) | OOS | 30,882 | **-0.101** | **0.772** | **0.560** | **0.096** | **0.087** | **60.1%** | 10.67% |
| `VMKT_HED_ICB` (`T12`) | OOS | 30,078 | **+0.114** | **0.693** | **0.504** | **0.103** | **0.120** | 61.9% | **15.25%** |

*Frozen `VMKT_HED_ICB` (`2020-12`) key coefficients:* `tc = +1.580`, `roe = +2.779`, `po = +0.262`, `sd = -0.778`, `le = +0.066`, `icb2_45 = +0.394`, `icb2_83 = +0.127`, `icb2_17 = -0.199`, `icb2_13 = -0.172`.

---

## 7. Catalyst Paper Overlay Scorecard (`out/catalyst_overlay.json`, OOS `2021-01..2026-09`)

Tested on `rating <= 3`, `tv >= 1e9`, `~forensic_excl_pit` with Catalyst ON = `(hi52 >= -0.05) | ((cfo_ttm > 0) & (cfo_ttm > np_ttm) & (revg > 0.10))` and `V_mkt = VMKT_MULT_ICB`:

| OOS Bucket (`V4_a080_L1` / `V4_a100_L1` / `D0`) | `n_12m` (`V4_a080_L1`) | Mean 12M Simple (`V4_a080` / `V4_a100` / `D0`) | Mean 12M Excess Log | `n_36m` (`V4_a080_L1`) | Mean 36M Simple (`V4_a080` / `V4_a100` / `D0`) | Mean 36M Excess Log |
|---|---:|---|---:|---:|---|---:|
| **`ACTIVE_3pct`** (`P ≤ 0.85·V*`, Cat ON) | 364 | **+22.5%** / +20.3% / +19.7% | **+0.156** | 169 | **+40.8%** / +45.3% / **+46.5%** | **+0.280** |
| **`PROBE_1pct`** (`P ≤ 0.85·V*`, Cat OFF) | 808 | +24.1% / +20.2% / +18.4% | +0.132 | 510 | +44.6% / +39.4% / +36.1% | +0.218 |
| **`MID_085_100`** (`0.85·V* < P ≤ V*`) | 549 | +13.2% / +7.6% / +8.5% | +0.099 | 340 | +34.3% / +31.3% / +33.3% | +0.265 |
| **`SECTOR_BUBBLE_FLAG`** (`P > V* & P < V_mkt`) | 2,715 | +9.8% / +8.7% / +7.3% | +0.068 | 1,602 | +29.3% / +25.5% / +15.7% | +0.178 |
| **`TRUE_EXPENSIVE`** (`P > V* & P ≥ V_mkt`) | 6,248 | **-0.5%** / -0.6% / -1.0% | +0.021 | 3,956 | +11.2% / +10.9% / +10.7% | +0.160 |

**OOS Portfolio Simulation (`1%` probe / `3%` active vs `Flat_S1`):**
- `D0`: `Overlay` OOS CAGR **`14.37%`** (`-0.35pp [-5.12, +2.99]` vs `Flat_S1 14.72%`), **Sharpe `0.805` vs `0.724`**, **MaxDD `-33.3%` vs `-41.0%`**, `invested = 71.3%`.
- `V4_a100_L1`: `Overlay` OOS CAGR **`13.26%`** (`-2.31pp [-11.54, +5.50]` vs `15.56%`), **Sharpe `0.938` vs `0.768`**, **MaxDD `-20.9%` vs `-36.0%`**, `invested = 57.4%`.
- `V4_a080_L1`: `Overlay` OOS CAGR **`8.09%`** (`-5.29pp [-22.11, +9.33]` vs `13.38%`), Sharpe `0.893` vs `0.675`, MaxDD `-11.8%` vs `-35.4%`, `invested = 35.6%` (severe cash drag from `1%/3%` cap when only ~18.5 stocks/month qualify).

---

## 8. Named Ticker Case Studies (`VCB`, `FPT`, `MBB`, `BMP`, `HPG`, `FLC`, `HAI`)

| Ticker | Src / ICB4 | Months (`P_end/P_0`) | `D0` med V/P (%Chp / %Wrn) | `V4_a100_L1` med V/P | `V4_a080_L1` med V/P (%Chp / %Wrn) | `VMKT_MULT_ICB` med V/P | Latest Snapshot (`mc` / `E` / `B_adj` / `r4f_L1`) |
|---|---|---|---:|---:|---:|---:|---|
| **`VCB`** | BQ / `8355` | 155 (`7.06×`) | 0.505 (0% / 75%) | 0.415 (0% / 79%) | 0.326 (0% / 95%) | 0.466 | `2026-11`: `409.0T` / `253.8T` / `253.8T` / `13.64%` (`V4_a100 V/P=0.874`, `HED V/P=1.128`) |
| **`FPT`** | BQ / `9537` | 155 (`7.70×`) | 0.978 (32% / 35%) | 0.954 (30% / 30%) | 0.832 (23% / 39%) | 0.739 | `2026-11`: `83.9T` / `44.0T` / `44.0T` / `13.76%` (`V4_a100 V/P=1.178`, `V4_a080=1.037`) |
| **`MBB`** | BQ / `8355` | 155 (`9.83×`) | 1.248 (50% / 3%) | 1.046 (37% / 21%) | 0.794 (23% / 34%) | 1.122 | `2026-11`: `178.2T` / `164.1T` / `162.9T` / `13.64%` (`V4_a100 V/P=1.581`, `V4_a080=1.331`; `2026-07 E=156.76T`, `2026-08 N_pit=10.07B`) |
| **`BMP`** | BQ / `2353` | 155 (`8.24×`) | 0.771 (16% / 29%) | 0.815 (8% / 25%) | 0.675 (1% / 50%) | 0.653 | `2026-11`: `10.7T` / `3.2T` / `3.2T` / `14.38%` (`V4_a100 V/P=0.853`, `V4_a080=0.778`) |
| **`HPG`** | BQ / `1757` | 155 (`8.75×`) | 1.169 (38% / 8%) | 1.112 (31% / 14%) | 0.921 (16% / 21%) | 0.639 | `2026-11`: `165.5T` / `149.6T` / `149.6T` / `13.89%` (`2018-12→2019-12 V4_a080 V/P: 1.114→1.290`) |
| **`FLC`** | VND / `null` | 105 (`0.64×`) | **1.599 (57% / 26%)** | **0.410 (1% / 83%)** | **0.386 (1% / 87%)** | 1.770 | `2016-12`: `dil=0.300`, `roe_eff=-0.030`, `V4_a080 V/P=0.486` vs `D0=2.368`; `2022-09` delist |
| **`HAI`** | VND / `null` | 96 (`0.09×`) | **1.482 (55% / 21%)** | **0.599 (9% / 61%)** | **0.588 (9% / 63%)** | 1.774 | `2016-12`: `lam=0.225`, `dil=0.300`, `roe_eff=-0.075`, `V4_a080 V/P=0.669` vs `D0=2.555`; `2022-09` delist |

---

## 9. 3-Timezone Independent Selfcheck & Determinism Verification

Executed `p2_models_v4.py` → `p3_eval_and_bt.py` → `p4_selfcheck_v4.py` sequentially under three timezone / hash-seed environments (`out/selfcheck_v4_{noTZ,NY,ICT}.txt`, `out/md5_{noTZ,NY,ICT}.txt`):

- **Run 1:** `env -u TZ PYTHONHASHSEED=0` → **32/32 PASS** (`SELFCHECK SUMMARY: PASS`)
- **Run 2:** `TZ=America/New_York PYTHONHASHSEED=777` → **32/32 PASS** (`SELFCHECK SUMMARY: PASS`)
- **Run 3:** `TZ=Asia/Ho_Chi_Minh PYTHONHASHSEED=12345` → **32/32 PASS** (`SELFCHECK SUMMARY: PASS`)
- **Key Check Precision**:
  - 0 VND NAV recompute across 8 portfolios (`S1_D0_f1`, `S1_V4_a100_L1_f1`, `S1_V4_a080_L1_f1`, `S1_V4_BAND_f1`, `S1_V4_a080_L1_f1_seccap10`, `S3f_D0_f1`, `S3f_V4_a080_L1_f1`, `EW_f1`): `max diff = 0.000519 VND` (`< 1.0 VND`).
  - Raw `px_t1` / `px_last` T+1 + 50% delisted return check (`EW_f1`, 400 random + 40 delisted): `max_err = 9.71e-17`.
  - Pure-Python loop recompute (100 random rows): `D0 max_err = 4.27e-15`, `DSRIM_a080 = 5.11e-15`, `4F r_i L1 = 5.55e-17`, `4F r_band = 0.00e+00`, `V4_a080_L1 = 4.22e-15`.
  - PIT, anti-leakage & spot-check invariants: `known <= time` (`188,933`), `bank_known <= time` (`3,084`), `Release_Date <= known` (`176,188`), `osh_date <= known` (`87,339`), `osh_date_t <= time` (`87,683`), `rat_time <= time` (`141,488`), `zero shift(-1)` / no `N_next`, `0` bank `E` drops (`< 0.85` with `np_ttm >= 0`), `MBB_07_E = 156.76T`, `MBB_08_N = 10.07B`, `ABW_01_mc = 1.123T`, `TPB_10_N = 3.19B`.
  - Hedonic 2020-12 frozen beta recompute: `max_diff = 4.94e-07`; between-ticker variance share: `2.22e-16`; `scipy.stats.spearmanr` IC36: `8.33e-17`; ICB4 `seccap10`: `max_sec_w = 0.100000`.
- **Identical Bitwise MD5 Checksums Across All 3 Timezones**:
  - `vp_v4.parquet`: `8c483d8be6b36f1d68a7c2c3ce55d47f`
  - `triad_summary.json`: `68a897979c1cc70f6a7bf2fd7f3d84e5`
  - `bt_v4_summary.csv`: `57554c9b1390eba1caafa973ed219ad0`
  - `metrics_v4.csv`: `75d7b09afab49991a4384730fcc26475`
  - `models_v4_fit.json`: `e5d5a971e9c25a70ad23af05f58ec2ea`
  - `r4f_scoring_table.json`: `b46801985e57c6570f18c4df378f79b7`
  - `catalyst_overlay.json`: `b7a8422363f2f68ceaedf02ef7b8e5cd`
  - `sensitivity_v4.json`: `bd52612763720fc3c9318d76920e143d`

---

## 10. Root-Cause Diagnosis & Research Conclusions

1. **Why did `V*` fail to reduce the 51% between-ticker `Var(ln P/V*)` fixed effect?**
   Vietnam equity cross-sectional valuation spreads reflect persistent franchise/liquidity/ownership multiples (`ln(V_mkt / V*)` itself has `68.9%` ticker fixed-effect share and negative 36M IC `-0.140`) rather than dirty-surplus accounting error or a `1–2%` discount-rate tilt. Adjusting ROE by `lam_cs`/`dil_pit` and penalizing retained earnings by `alpha_r = 0.80` shifts valuation levels down across the board (pushing `35.6%` of firms to the `0.2·B_adj` floor) without aligning persistent compounder multiples (`VCB`, `BMP`).
2. **What genuinely added value and what should NOT be promoted?**
   - **Do NOT promote `DS-RIM (alpha_r <= 0.80)` or `V4` as a replacement for `D0` / `E/P`** in production (`Verdict = NO-GO` per `PRELOCK.md` §4).
   - **Preserve as diagnostic / auxiliary findings** (requiring separate prelock if ever pursued):
     1. `lam_cs` + `dil_pit` (`alpha_r = 1.00`, `V4_a100_L1` / `DSRIM_a100`) flagged dilution/dirty-surplus traps (`FLC`, `HAI`) and improved OOS `IC36` (`0.201 → 0.231`) and `ic36_resid` (`0.121 → 0.136`).
     2. `VMKT_MULT_ICB` (`ICB4 → ICB3 → ICB2`) fixed the `route` bucket flaw cleanly as a parallel market-multiple reference column.
     3. Catalyst gating (`ACTIVE_3pct` vs `PROBE_1pct` and `TRUE_EXPENSIVE` avoidance) showed monotonic risk-adjusted behavior (`Sharpe 0.724 → 0.805` on `D0`, `MaxDD -41.0% → -33.3%`), though fixed `1%/3%` slot sizing under-invests when `V*` is conservative.

---

## 11. `quant-skeptic` Remediation Log (Rounds 1 & 2)

- **Round 1 — Auxiliary Label / Sign Fix (`calc/p3_eval_and_bt.py:746,751,762` & `REPORT.md:107`)**:
  - Fixed `vmkt_over_vs = LVS[vmkt_nm] - LVS[vstar_nm]` (`ln(V_mkt / V*)`), passed `vmkt_over_vs` directly to `ic_dates(vmkt_over_vs, ...)`, renamed the JSON output key in `out/triad_summary.json` from `"ic36_Vstar_over_Vmkt"` to `"ic36_Vmkt_over_Vstar"`, and aligned §4.1 header (`REPORT.md:107`) to `` `IC36(V_mkt/V*)` `` matching §4.1 prose.
- **Round 2 — Attack #1 & #8 PIT/Bank-`E` Panel Fix (`calc/p1_build_panel.py`), 32-Check Expansion (`calc/p4_selfcheck_v4.py`), Full 3-TZ Re-Run & Report Sync**:
  - `phase1-data-engineer` eliminated `shift(-1)` / `N_next` in `calc/p1_build_panel.py`, implemented `E = MC / PB` fallback (`1,133` bank/financial rows where `TA - L` sub-ledger under-reported book equity), and switched `N_pit`/`mc` to strictly backward-causal 3-tier PIT shares (`osh_date_t <= time`, `tier1=3,546`, `tier2=1`, `tier3=1,554`).
  - Expanded `calc/p4_selfcheck_v4.py` from 29 to **32 checks** adding `"Zero shift(-1) look-ahead & no N_next"`, `"PIT osh_date_t <= time"` (`87,683` rows), and `"Bank E continuity & ABW/MBB/TPB spot checks"` (`0` bank `E` drops `< 0.85` with `np_ttm >= 0`; `MBB 2026-07 E = 156.76T`, `MBB 2026-08 N_pit = 10.07B`, `ABW 2026-01 mc = 1.123T`, `TPB 2026-10 N_pit = 3.19B`).
  - Re-ran `p2_models_v4.py` → `p3_eval_and_bt.py` → `p4_selfcheck_v4.py` sequentially under `noTZ`, `America/New_York`, and `Asia/Ho_Chi_Minh`: **32/32 PASS** in all 3 runs and **bitwise-identical MD5s** across all 8 tracked artifacts (`out/md5_{noTZ,NY,ICT}.txt`). Refreshed every number, table, Triad scorecard, backtest metric, case study, and MD5 in `REPORT.md` to match the regenerated `out/` artifacts 100%; `Verdict = NO-GO` stands unchanged (with `V4_a080_L1` OOS CAGR now `13.38%`, `-1.34pp` vs `S1_D0_f1` `14.72%`).
