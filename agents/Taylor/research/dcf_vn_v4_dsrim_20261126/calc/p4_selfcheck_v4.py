# -*- coding: utf-8 -*-
"""p4_selfcheck_v4.py — Independent verification suite for Phase 1 v4 valuation pipeline.

Exits with code 1 if ANY check fails. Checks:
  1. Independent 0 VND NAV recompute across key portfolios (< 1.0 VND tolerance)
  2. Independent T+1 price & delisted haircut return check from raw px_t1/px_last (< 1e-9)
  3. Pure-Python loop recompute of D0, DS-RIM, and 4F r_i on 100 random rows (< 1e-9)
  4. PIT invariants (known <= time, bank_known <= time, etc.), embargo (fit_max_ym <= 2017-12,
     hed_freeze <= 2020-12), zero price/ADV/mc in r4f features, r_i in [0.100, 0.155], N_trials <= 12,
     and independent hedonic 2020-12 frozen beta recompute
  5. Independent between-ticker variance share, scipy.stats.spearmanr IC36, and ICB4 <= 10% sector cap check
"""
import json
import math
import os
import sys
import numpy as np
import pandas as pd
from scipy.stats import spearmanr

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.environ.get("OUT_DIR") or os.path.join(HERE, "..", "out")
FORBIDDEN_R4F = {"Close", "Price", "tv", "Volume", "mc", "mc_old", "Trading_Value", "hi52", "PC_6M", "ep", "bp", "sp", "ev"}


def main():
    fails = []

    def chk(name, ok, detail):
        print("PASS" if ok else "FAIL", "|", name, "|", detail)
        if not ok:
            fails.append(name)

    # 1. Independent 0 VND NAV recompute
    nav_targets = [
        "S1_D0_f1",
        "S1_V4_a100_L1_f1",
        "S1_V4_a080_L1_f1",
        "S1_V4_BAND_f1",
        "S1_V4_a080_L1_f1_seccap10",
        "S3f_D0_f1",
        "S3f_V4_a080_L1_f1",
        "EW_f1",
    ]
    for nm in nav_targets:
        h = pd.read_csv(os.path.join(OUT, f"bt_v4_holdings_{nm}.csv"))
        m = pd.read_csv(os.path.join(OUT, f"bt_v4_monthly_{nm}.csv"))
        nav = 50e9
        prev = {}
        for ym in m["ym"]:
            g = h[h["ym"] == ym]
            w = dict(zip(g["ticker"], g["w"]))
            gross = float(sum(a * b for a, b in zip(g["w"], g["ret"])))
            to = sum(abs(w.get(t, 0.0) - prev.get(t, 0.0)) for t in set(w) | set(prev))
            nav *= 1.0 + gross - 0.001 * to
            prev = {t: a * (1.0 + b) / (1.0 + gross) for t, a, b in zip(g["ticker"], g["w"], g["ret"])} if len(g) else {}
        diff = abs(nav - float(m["nav"].iloc[-1]))
        chk(f"NAV {nm}", diff < 1.0, f"diff={diff:.6f} VND on {float(m['nav'].iloc[-1]):,.0f}")

    # Load panels and metadata
    vp = pd.read_parquet(os.path.join(OUT, "vp_v4.parquet"))
    raw_pan = pd.read_parquet(os.path.join(OUT, "panel_v4.parquet"))
    fit = json.load(open(os.path.join(OUT, "models_v4_fit.json"), encoding="utf-8"))
    stbl = json.load(open(os.path.join(OUT, "r4f_scoring_table.json"), encoding="utf-8"))
    triad = json.load(open(os.path.join(OUT, "triad_summary.json"), encoding="utf-8"))
    met = pd.read_csv(os.path.join(OUT, "metrics_v4.csv"))

    # 2. Independent T+1 price & delisting return check from raw px_t1 / px_last
    t1 = pd.read_parquet(os.path.join(OUT, "px_t1.parquet"))
    lg = pd.read_parquet(os.path.join(OUT, "px_last.parquet")).set_index("ticker")
    tk_px = {t: dict(zip(g["ym"], g["c1"])) for t, g in t1.groupby("ticker")}

    def next_ym(ym, k):
        return str(pd.Period(ym, freq="M") + k)

    def first_at_or_after(t, ym):
        d = tk_px.get(t, {})
        yms = sorted(y for y in d if y >= ym)
        return float(d[yms[0]]) if yms else np.nan

    h_ew = pd.read_csv(os.path.join(OUT, "bt_v4_holdings_EW_f1.csv"))
    h_sub = pd.concat([h_ew.sample(min(400, len(h_ew)), random_state=11), h_ew[h_ew["ret"] <= -0.45].head(200)]).drop_duplicates()
    cl_map = vp.set_index(["ticker", "ym"])["Close"].to_dict()
    mx_px_err = 0.0
    n_dead_ret = 0
    for r in h_sub.itertuples():
        m1, m2 = next_ym(r.ym, 1), next_ym(r.ym, 2)
        last_y = str(lg.loc[r.ticker, "last_ym"])
        a = first_at_or_after(r.ticker, m1) if last_y >= m1 else np.nan
        if not np.isfinite(a):
            a = float(cl_map[(r.ticker, r.ym)])
        if last_y < m2:
            ret_chk = float(lg.loc[r.ticker, "last_close"]) * 0.5 / a - 1.0
            n_dead_ret += 1
        else:
            ret_chk = first_at_or_after(r.ticker, m2) / a - 1.0
        mx_px_err = max(mx_px_err, abs(ret_chk - float(r.ret)))
    chk("T+1 & delisting return check (EW_f1)", mx_px_err < 1e-9, f"max_err={mx_px_err:.2e}, dead_rows={n_dead_ret}")

    # 3. Pure-Python loop recompute of D0, DS-RIM, and 4F r_i on 100 random rows
    pool = vp[vp["in_universe"] & (vp["ym"] >= "2014-01") & vp["lv_D0"].notna() & vp["lv_V4_a080_L1"].notna()]
    samp = pool.sample(100, random_state=20261126)

    def py_rim(roe_n, r_rate, ret_rate, alpha_r):
        gT = 0.055
        kappa = 0.4
        lr = r_rate + kappa * (roe_n - r_rate)
        B = 1.0
        pv = 0.0
        for t in range(1, 11):
            roe_t = roe_n + (lr - roe_n) * t / 10.0
            g_raw = min(max(roe_t * ret_rate, 0.0), 0.15)
            g_t = gT + (g_raw - gT) * (10 - t) / 9.0
            g_t = min(g_t, max(roe_t, 0.0))
            res_t = (roe_t - r_rate) * B - (1.0 - alpha_r) * g_t * B
            pv += res_t / ((1.0 + r_rate) ** t)
            B *= 1.0 + g_t
        g_term = min(gT, max(lr, 0.0))
        res_term = (lr - r_rate) - (1.0 - alpha_r) * g_term
        return max(1.0 + pv + res_term * B / (r_rate - g_term) / ((1.0 + r_rate) ** 10), 0.2)

    # Pre-group raw_pan by ym for independent scalar z-score recomputation
    raw_by_ym = {ym: g for ym, g in raw_pan[raw_pan["in_universe"] & (raw_pan["ym"] >= "2014-01")].groupby("ym")}
    b0_l1 = float(fit["r4f_fits"]["L1"]["b0"])
    w_l1 = [float(x) for x in fit["r4f_fits"]["L1"]["w"]]
    q_thresh = [float(x) for x in stbl["quantile_thresholds_20_40_60_80"]]
    band_spreads = [float(b["spread_over_deposit"]) for b in stbl["bands"]]

    def py_z_scalar(val, pool_vals):
        clean = [float(x) for x in pool_vals if x == x and math.isfinite(x)]
        if val != val or not math.isfinite(val) or len(clean) < 2:
            return 0.0
        mu = sum(clean) / len(clean)
        var = sum((x - mu) ** 2 for x in clean) / len(clean)
        sd = math.sqrt(var)
        if sd <= 1e-12:
            return 0.0
        return max(-2.5, min(2.5, (float(val) - mu) / sd))

    err_d0 = err_dsrim = err_v4 = err_r4f = err_band = 0.0
    for row in samp.itertuples():
        # D0
        tc = min(max(float(row.roe_tc5), -0.1), 0.4)
        po = 0.3 if (row.payout != row.payout) else float(row.payout)
        ret = min(max(1.0 - po, 0.1), 1.0)
        lv_d0_py = math.log(py_rim(tc, 0.1225, ret, 1.0) * float(row.E) / float(row.mc))
        err_d0 = max(err_d0, abs(lv_d0_py - float(row.lv_D0)))

        # B_adj, roe_eff, p_eff
        is_bk = (row.icb4 == "8355") or (row.route == "BANK")
        b_adj = float(row.E)
        if is_bk and (row.llr_coverage_pct == row.llr_coverage_pct) and (row.npl_ratio_3_5_pct == row.npl_ratio_3_5_pct) and float(row.llr_coverage_pct) < 100.0:
            hc = min(max(max(0.0, (float(row.npl_ratio_3_5_pct) / 100.0) * (1.0 - float(row.llr_coverage_pct) / 100.0)) * 8.0, 0.0), 0.35)
            b_adj = float(row.E) * (1.0 - hc)
        if row.icb4 in ("8633", "8637") and (row.UnearnRev_P0 == row.UnearnRev_P0) and float(row.UnearnRev_P0) > 0.0:
            b_adj += min(0.25 * float(row.UnearnRev_P0), 0.25 * float(row.E))

        lam = 0.0 if (row.lam_cs != row.lam_cs) else float(row.lam_cs)
        dil = 0.0 if (row.dil_pit != row.dil_pit) else float(row.dil_pit)
        roe_e = min(max(float(row.roe_tc5) * (1.0 - lam) - 0.5 * dil, -0.1), 0.4)
        bvps_s = max(float(row.BVPS), 1.0) if (row.BVPS == row.BVPS) else float("nan")
        div_bv = float(row.Dividend_Min3Y) / bvps_s if (row.Dividend_Min3Y == row.Dividend_Min3Y and bvps_s == bvps_s) else float("nan")
        p_e = div_bv if (div_bv == div_bv and 0.0 < div_bv <= 0.90) else po
        ret_e = min(max(1.0 - p_e, 0.1), 1.0)

        # Pure-Python z1..z4 from raw_pan month slice
        gm = raw_by_ym[row.ym]
        f1a_pool = [min(max(float(d) / max(float(b), 1.0), 0.0), 0.30) if (d == d and b == b) else float("nan") for d, b in zip(gm["Dividend_Min3Y"], gm["BVPS"])]
        f1a_val = min(max(div_bv, 0.0), 0.30) if div_bv == div_bv else float("nan")
        z1_py = 0.5 * py_z_scalar(f1a_val, f1a_pool) + 0.5 * py_z_scalar(float(row.div_cnt20), gm["div_cnt20"].tolist())

        f2b_pool = [max(0.0, float(a) - float(b)) if (a == a and b == b) else float("nan") for a, b in zip(gm["roe_tc5"], gm["roe_min5"])]
        f2b_val = max(0.0, float(row.roe_tc5) - float(row.roe_min5)) if (row.roe_tc5 == row.roe_tc5 and row.roe_min5 == row.roe_min5) else float("nan")
        z2_py = 0.5 * py_z_scalar(float(row.roe_sd5), gm["roe_sd5"].tolist()) + 0.5 * py_z_scalar(f2b_val, f2b_pool)

        gm_is_bk = (gm["icb4"] == "8355") | (gm["route"] == "BANK")
        if is_bk:
            if row.casa_ratio_pct == row.casa_ratio_pct and row.llr_coverage_pct == row.llr_coverage_pct and row.npl_ratio_3_5_pct == row.npl_ratio_3_5_pct:
                bk_m = gm_is_bk & gm["casa_ratio_pct"].notna() & gm["llr_coverage_pct"].notna() & gm["npl_ratio_3_5_pct"].notna()
                gmb = gm[bk_m]
                raw_bk_pool = [
                    -py_z_scalar(c, gmb["casa_ratio_pct"].tolist())
                    - py_z_scalar(l, gmb["llr_coverage_pct"].tolist())
                    + py_z_scalar(n, gmb["npl_ratio_3_5_pct"].tolist())
                    for c, l, n in zip(gmb["casa_ratio_pct"], gmb["llr_coverage_pct"], gmb["npl_ratio_3_5_pct"])
                ]
                raw_bk_val = (
                    -py_z_scalar(float(row.casa_ratio_pct), gmb["casa_ratio_pct"].tolist())
                    - py_z_scalar(float(row.llr_coverage_pct), gmb["llr_coverage_pct"].tolist())
                    + py_z_scalar(float(row.npl_ratio_3_5_pct), gmb["npl_ratio_3_5_pct"].tolist())
                )
                z3_py = py_z_scalar(raw_bk_val, raw_bk_pool)
            else:
                z3_py = 0.0
        else:
            nb = gm[(~gm_is_bk) & (gm["E"] > 0)]
            nb_pool = [min(max((float(d) - float(c)) / max(float(e), 1.0), -1.0), 5.0) for d, c, e in zip(nb["debt"].fillna(0.0), nb["cash"].fillna(0.0), nb["E"])]
            c_val = 0.0 if (row.cash != row.cash) else float(row.cash)
            d_val = 0.0 if (row.debt != row.debt) else float(row.debt)
            nb_val = min(max((d_val - c_val) / max(float(row.E), 1.0), -1.0), 5.0)
            z3_py = py_z_scalar(nb_val, nb_pool)

        f4_pool = [math.log(max(float(e), 1e9)) for e in gm["E"] if e == e and float(e) > 0]
        f4_val = math.log(max(float(row.E), 1e9))
        z4_py = py_z_scalar(f4_val, f4_pool)

        sc_py = w_l1[0] * z1_py + w_l1[1] * z2_py + w_l1[2] * z3_py + w_l1[3] * z4_py
        r_py = min(max(float(row.deposit_rate) + b0_l1 + sc_py, 0.100), 0.155)
        err_r4f = max(err_r4f, abs(r_py - float(row.r4f_L1)))

        bid = sum(1 for q in q_thresh if sc_py > q)
        r_band_py = min(max(float(row.deposit_rate) + band_spreads[bid], 0.100), 0.155)
        err_band = max(err_band, abs(r_band_py - float(row.r4f_band)))

        lv_ds_py = math.log(py_rim(roe_e, 0.1225, ret_e, 0.80) * b_adj / float(row.mc))
        lv_v4_py = math.log(py_rim(roe_e, r_py, ret_e, 0.80) * b_adj / float(row.mc))
        err_dsrim = max(err_dsrim, abs(lv_ds_py - float(row.lv_DSRIM_a080)))
        err_v4 = max(err_v4, abs(lv_v4_py - float(row.lv_V4_a080_L1)))

    chk("Pure-Python D0 (100 rows)", err_d0 < 1e-9, f"max_err={err_d0:.2e}")
    chk("Pure-Python DSRIM_a080 (100 rows)", err_dsrim < 1e-9, f"max_err={err_dsrim:.2e}")
    chk("Pure-Python 4F r_i L1 (100 rows)", err_r4f < 1e-9, f"max_err={err_r4f:.2e}")
    chk("Pure-Python 4F r_band (100 rows)", err_band < 1e-9, f"max_err={err_band:.2e}")
    chk("Pure-Python V4_a080_L1 (100 rows)", err_v4 < 1e-9, f"max_err={err_v4:.2e}")

    # 4. PIT, Embargo, Zero Price/ADV/MC in r4f, Bounds, N_trials <= 12, Hedonic Freeze
    chk("PIT known <= time", bool((vp["known"] <= vp["time"]).all()), f"rows={len(vp)}")
    bm_nn = vp["bank_known"].notna()
    chk("PIT bank_known <= time", bool((vp.loc[bm_nn, "bank_known"] <= vp.loc[bm_nn, "time"]).all()), f"rows={int(bm_nn.sum())}")
    rel_nn = vp["Release_Date"].notna()
    chk("PIT Release_Date <= known", bool((vp.loc[rel_nn, "Release_Date"] <= vp.loc[rel_nn, "known"]).all()), f"rows={int(rel_nn.sum())}")
    osh_nn = vp["osh_date"].notna()
    chk("PIT osh_date <= known", bool((vp.loc[osh_nn, "osh_date"] <= vp.loc[osh_nn, "known"]).all()), f"rows={int(osh_nn.sum())}")
    has_osh_t = "osh_date_t" in raw_pan.columns
    osh_t_ok = False
    osh_t_n = 0
    if has_osh_t:
        osh_t_nn = raw_pan["osh_date_t"].notna()
        osh_t_n = int(osh_t_nn.sum())
        osh_t_ok = bool((raw_pan.loc[osh_t_nn, "osh_date_t"] <= raw_pan.loc[osh_t_nn, "time"]).all())
    chk("PIT osh_date_t <= time", has_osh_t and osh_t_ok, f"rows={osh_t_n}")
    rat_nn = vp["rat_time"].notna()
    chk("PIT rat_time <= time", bool((vp.loc[rat_nn, "rat_time"] <= vp.loc[rat_nn, "time"]).all()), f"rows={int(rat_nn.sum())}")
    chk("Zero TZ-aware datetime cols", len(vp.select_dtypes(include=["datetimetz"]).columns) == 0, "tz_cols=0")
    p1_src = open(os.path.join(HERE, "p1_build_panel.py"), encoding="utf-8").read()
    chk(
        "Zero shift(-1) look-ahead & no N_next",
        ("N_next" not in raw_pan.columns) and ("shift(-1)" not in p1_src),
        f"N_next_in_cols={'N_next' in raw_pan.columns}, shift_m1_in_p1={'shift(-1)' in p1_src}",
    )
    u_raw = raw_pan[raw_pan["in_universe"] & (raw_pan["ym"] >= "2014-01")]
    bk_cont = u_raw[u_raw["icb4"] == "8355"].sort_values(["ticker", "known"]).drop_duplicates(["ticker", "known"]).copy()
    bk_cont["e_prev"] = bk_cont.groupby("ticker")["E"].shift(1)
    n_bk_drop = int(((bk_cont["E"] / bk_cont["e_prev"] < 0.85) & (bk_cont["np_ttm"] >= 0)).sum())
    mbb07 = raw_pan[(raw_pan["ticker"] == "MBB") & (raw_pan["ym"] == "2026-07")]
    mbb08 = raw_pan[(raw_pan["ticker"] == "MBB") & (raw_pan["ym"] == "2026-08")]
    abw01 = raw_pan[(raw_pan["ticker"] == "ABW") & (raw_pan["ym"] == "2026-01")]
    tpb10 = raw_pan[(raw_pan["ticker"] == "TPB") & (raw_pan["ym"] == "2026-10")]
    spots_ok = (
        len(mbb07) == 1 and float(mbb07["E"].iloc[0]) > 150e12
        and len(mbb08) == 1 and float(mbb08["N_pit"].iloc[0]) > 10e9
        and len(abw01) == 1 and float(abw01["mc"].iloc[0]) < 1.3e12
        and len(tpb10) == 1 and float(tpb10["N_pit"].iloc[0]) > 3.1e9
    )
    chk(
        "Bank E continuity & ABW/MBB/TPB spot checks",
        (n_bk_drop == 0) and spots_ok,
        (
            f"bk_drops={n_bk_drop}, MBB_07_E={float(mbb07['E'].iloc[0])/1e12:.2f}T, "
            f"MBB_08_N={float(mbb08['N_pit'].iloc[0])/1e9:.2f}B, "
            f"ABW_01_mc={float(abw01['mc'].iloc[0])/1e12:.3f}T, "
            f"TPB_10_N={float(tpb10['N_pit'].iloc[0])/1e9:.2f}B"
        ) if spots_ok else f"bk_drops={n_bk_drop}, spot_rows=({len(mbb07)},{len(mbb08)},{len(abw01)},{len(tpb10)})",
    )
    chk("Embargo fit_max_ym <= 2017-12", fit["fit_max_ym"] <= "2017-12", f"fit_max_ym={fit['fit_max_ym']}")
    chk("Embargo hed_freeze_ym <= 2020-12", fit["hed_freeze_ym"] <= "2020-12", f"hed_freeze_ym={fit['hed_freeze_ym']}")
    chk("N_trials <= 12", fit["N_trials"] <= 12 and len(fit["trials"]) == 12, f"N_trials={fit['N_trials']}")

    used_inputs = set()
    for k in ("z1_inputs", "z2_inputs", "z3_inputs", "z4_inputs"):
        used_inputs |= set(fit["r4f_feature_audit"][k])
    chk("Zero price/ADV/mc in r4f", len(used_inputs & FORBIDDEN_R4F) == 0 and not fit["r4f_feature_audit"]["forbidden_price_adv_mc_in_r4f"], f"overlap={sorted(used_inputs & FORBIDDEN_R4F)}")

    u14 = vp["ym"] >= "2014-01"
    r_ok = True
    for rcol in ("r4f_L1", "r4f_L10", "r4f_band"):
        s = vp.loc[u14, rcol].dropna()
        r_ok &= bool(((s >= 0.100 - 1e-12) & (s <= 0.155 + 1e-12)).all())
    chk("r_i bounds [0.100, 0.155]", r_ok, "checked r4f_L1, r4f_L10, r4f_band")

    # Independent Hedonic frozen 2020-12 beta check (window 2016-01 .. 2020-12)
    hcols = fit["hed_cols"]
    E_pos = vp["E"].where(vp["E"] > 0)
    lpb = np.log(vp["mc"] / E_pos)
    sd_pit = vp["roe_sd5"].fillna(vp.groupby("mi")["roe_sd5"].transform("median"))
    Xh = pd.DataFrame(
        {
            "c": 1.0,
            "tc": vp["roe_tc5"].clip(-0.1, 0.4),
            "roe": vp["roe"].clip(-0.3, 0.5),
            "loss": (vp["np_ttm"] < 0).astype(float),
            "revg": vp["revg"].fillna(0.0),
            "po": vp["payout"].fillna(0.3).clip(0.0, 1.0),
            "lev": (vp["debt"].fillna(0.0) / E_pos).clip(0.0, 3.0),
            "sd": sd_pit,
            "le": np.log(E_pos),
        }
    )
    for c in hcols:
        if c.startswith("icb2_"):
            Xh[c] = (vp["icb2"] == c[5:]).astype(float)
    Xh = Xh[hcols]
    frz_mi = 2021 * 12 + 1
    ok_h = np.isfinite(Xh.to_numpy()).all(axis=1) & np.isfinite(lpb.to_numpy()) & vp["in_universe"].to_numpy() & (vp["mi"].to_numpy() >= frz_mi - 60) & (vp["mi"].to_numpy() <= frz_mi - 1)
    yy = lpb[ok_h].groupby(vp.loc[ok_h, "mi"]).transform(lambda s: s.clip(np.nanpercentile(s, 1), np.nanpercentile(s, 99)))
    b_ind = np.linalg.lstsq(Xh[ok_h].to_numpy(), yy.to_numpy(), rcond=None)[0]
    b_ref = np.array([fit["hed_beta_frozen_2020_12"][c] for c in hcols])
    hed_diff = float(np.abs(b_ind - b_ref).max())
    chk("Hedonic frozen 2020-12 beta recompute", hed_diff < 2e-3, f"max_diff={hed_diff:.2e}")

    # 5. Independent Between-Ticker Variance Share, scipy spearmanr IC36, and ICB4 <= 10% sector cap
    u_all = vp[vp["in_universe"] & (vp["ym"] >= "2014-01") & (vp["ym"] <= "2026-10")].copy()
    fe_max_err = 0.0
    for mnm in ("D0", "DSRIM_a080", "V4_a100_L1", "V4_a080_L1", "VMKT_MULT_ICB"):
        sub = u_all[u_all[f"lv_{mnm}"].notna()]
        tm = sub.groupby("ticker")[f"lv_{mnm}"].transform("mean").to_numpy()
        fe_ind = float(np.var(tm) / np.var(sub[f"lv_{mnm}"].to_numpy()))
        fe_ref = float(triad["models"][mnm]["ALL_2014plus"]["var_fe_share"])
        fe_max_err = max(fe_max_err, abs(fe_ind - fe_ref))
    chk("Between-ticker variance share recompute", fe_max_err < 1e-9, f"max_err={fe_max_err:.2e}")

    # Independent IC36 via scipy.stats.spearmanr
    u_all["mth"] = pd.PeriodIndex(u_all["ym"], freq="M").month
    bm36 = np.log(u_all.assign(x=np.exp(u_all["fwd36_h50"])).groupby("ym")["x"].mean())
    u_all["ex36_ind"] = u_all["fwd36_h50"] - u_all["ym"].map(bm36)
    met_idx = met.set_index(["model", "era"])
    ic_max_err = 0.0
    for mnm in ("D0", "V4_a100_L1", "V4_a080_L1", "VMKT_MULT_ICB"):
        for era, a_ym, b_ym in (("IS", "2014-01", "2020-12"), ("OOS", "2021-01", "2023-10")):
            q = u_all[(u_all["ym"] >= a_ym) & (u_all["ym"] <= b_ym) & u_all["mth"].isin([3, 6, 9, 12])][["ym", f"lv_{mnm}", "ex36_ind"]].dropna()
            ic_ind = float(np.mean([spearmanr(g[f"lv_{mnm}"], g["ex36_ind"])[0] for _, g in q.groupby("ym") if len(g) >= 30]))
            ic_ref = float(met_idx.loc[(mnm, era), "ic36"])
            ic_max_err = max(ic_max_err, abs(ic_ind - ic_ref))
    chk("IC36 scipy.stats.spearmanr recompute", ic_max_err < 1e-9, f"max_err={ic_max_err:.2e}")

    # Check ICB4 <= 10% sector cap on S1_V4_a080_L1_f1_seccap10
    h_cap = pd.read_csv(os.path.join(OUT, "bt_v4_holdings_S1_V4_a080_L1_f1_seccap10.csv"))
    icb_map = vp[["ticker", "ym", "icb4"]].drop_duplicates(["ticker", "ym"])
    h_cap = h_cap.merge(icb_map, on=["ticker", "ym"], how="left")
    h_cap["sec"] = h_cap["icb4"].where(h_cap["icb4"].notna(), "_NONE_" + h_cap["ticker"])
    max_sec_w = float(h_cap.groupby(["ym", "sec"])["w"].sum().max())
    chk("Sector cap ICB4 <= 10% (S1_V4_a080_L1_f1_seccap10)", max_sec_w <= 0.100001, f"max_sec_w={max_sec_w:.6f}")

    print("SELFCHECK SUMMARY:", "PASS" if not fails else f"FAIL {fails}")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
