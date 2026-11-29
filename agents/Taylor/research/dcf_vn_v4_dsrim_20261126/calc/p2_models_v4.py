# -*- coding: utf-8 -*-
"""p2_models_v4.py — Phase 1 v4 valuation models (strictly N_trials = 12: T01..T12) + reference baselines.

Implements PRELOCK.md §3 without look-ahead or price/ADV leakage into V* or r_{i,t}:
  - Reference baselines (not counted in N_trials): D0, EP, BP, N0, MULT_ROUTE (for ICB comparison)
  - Component A (DS-RIM): B_adj (bank uncovered NPL haircut; RE/IZ UnearnRev_P0 cushion),
    roe_eff = clip(roe_tc5 * (1 - lam_cs) - 0.5 * dil_pit, -0.1, 0.4),
    two-pocket cash-dividend vs retained-earnings residual income for alpha_r in {1.00, 0.80, 0.65}.
  - Component B (4-Factor Structural r_{i,t}): PIT cross-sectional z-scores within in_universe
    winsorized to [-2.5, +2.5], zero price/ADV/mc features, monotone sign-constrained Ridge
    (scipy.optimize.lsq_linear, eta in {1.0, 10.0}) fit strictly on embargoed IS (2014-01..2017-12)
    with GroupKFold & LOTO diagnostics, plus frozen 5-band scoring table (T10).
  - Component C (V_mkt): ICB4 -> ICB3 -> ICB2 hierarchical multiples (T11) and frozen-2020-12
    hedonic ln(P/B) with top icb2 dummies (T12).

Outputs under OUT_DIR (default ../out):
  vp_v4.parquet, models_v4_fit.json, r4f_scoring_table.json
"""
import json
import os
import numpy as np
import pandas as pd
from scipy.optimize import lsq_linear

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.environ.get("OUT_DIR") or os.path.join(HERE, "..", "out")

R_FLAT = 0.1225
GT = 0.055
KAPPA = 0.4
H_YR = 10
FIT_MIN_YM = "2014-01"
FIT_MAX_YM = "2017-12"
HED_FREEZE_YM = "2020-12"
R_INV_LO = 0.080
R_INV_HI = 0.250
R_CLIP_LO = 0.100
R_CLIP_HI = 0.155
FIN_ROUTES = ("BANK", "INSURANCE", "SECURITIES")
FIN_ICB2 = ("83", "85", "87")

TRIALS = [
    "DSRIM_a100",
    "DSRIM_a080",
    "DSRIM_a065",
    "R4F_only_L1",
    "R4F_only_L10",
    "V4_a100_L1",
    "V4_a080_L1",
    "V4_a065_L1",
    "V4_a080_L10",
    "V4_BAND",
    "VMKT_MULT_ICB",
    "VMKT_HED_ICB",
]


def rim_vb(roe_n, r, gT, ret, kappa, H=H_YR):
    """Exact V3.1 RIM V/B ratio."""
    roe_lr = r + kappa * (roe_n - r)
    B = np.ones_like(roe_n, dtype=float)
    pv = np.zeros_like(roe_n, dtype=float)
    for t in range(1, H + 1):
        roe_t = roe_n + (roe_lr - roe_n) * t / float(H)
        g_raw = np.clip(roe_t * ret, 0.0, 0.15)
        g_t = gT + (g_raw - gT) * (H - t) / float(H - 1)
        g_t = np.minimum(g_t, np.maximum(roe_t, 0.0))
        pv += (roe_t - r) * B / (1.0 + r) ** t
        B = B * (1.0 + g_t)
    g_term = np.minimum(gT, np.maximum(roe_lr, 0.0))
    return np.maximum(1.0 + pv + (roe_lr - r) * B / (r - g_term) / (1.0 + r) ** H, 0.2)


def dsrim_vb(roe_n, r, gT, ret, kappa, alpha_r, H=H_YR):
    """Two-pocket DS-RIM V/B ratio with retention efficiency alpha_r in [0.5, 1.0]."""
    roe_lr = r + kappa * (roe_n - r)
    B = np.ones_like(roe_n, dtype=float)
    pv = np.zeros_like(roe_n, dtype=float)
    for t in range(1, H + 1):
        roe_t = roe_n + (roe_lr - roe_n) * t / float(H)
        g_raw = np.clip(roe_t * ret, 0.0, 0.15)
        g_t = gT + (g_raw - gT) * (H - t) / float(H - 1)
        g_t = np.minimum(g_t, np.maximum(roe_t, 0.0))
        residual_t = (roe_t - r) * B - (1.0 - alpha_r) * g_t * B
        pv += residual_t / (1.0 + r) ** t
        B = B * (1.0 + g_t)
    g_term = np.minimum(gT, np.maximum(roe_lr, 0.0))
    res_term = (roe_lr - r) - (1.0 - alpha_r) * g_term
    return np.maximum(1.0 + pv + res_term * B / (r - g_term) / (1.0 + r) ** H, 0.2)


def cs_zscore(series, ym_series, mask_pool, clip_val=2.5):
    """PIT monthly cross-sectional z-score standardized on mask_pool, clipped, NaN -> 0.0."""
    s = pd.Series(series, dtype=float)
    pool = s.where(mask_pool)
    mu = pool.groupby(ym_series).transform("mean")
    sd = pool.groupby(ym_series).transform(
        lambda x: float(np.std(x.dropna().to_numpy(), ddof=0)) if x.notna().sum() >= 2 else np.nan
    )
    z = (s - mu) / sd.where(sd > 1e-12)
    return z.clip(-clip_val, clip_val).fillna(0.0).to_numpy(dtype=float)


def fit_monotone_ridge(X, y, eta):
    """Fit sign-constrained MSE Ridge: min (1/N)||X b - y||^2 + eta ||w||^2.

    b = [b0, w1, w2, w3, w4], with w1 <= 0, w2 >= 0, w3 >= 0, w4 <= 0.
    """
    n = len(y)
    lb = np.array([-np.inf, -np.inf, 0.0, 0.0, -np.inf])
    ub = np.array([np.inf, 0.0, np.inf, np.inf, 0.0])
    P = np.zeros((4, 5), dtype=float)
    P[:, 1:] = np.sqrt(float(eta) * n) * np.eye(4)
    A = np.vstack([X, P])
    b_vec = np.concatenate([y, np.zeros(4, dtype=float)])
    res = lsq_linear(A, b_vec, bounds=(lb, ub), method="trf", tol=1e-12, max_iter=2000)
    return float(res.x[0]), res.x[1:].astype(float)


def invert_dsrim_r(target_vb, roe_n, ret_n, alpha_r=0.80, r_lo=R_INV_LO, r_hi=R_INV_HI):
    """Invert DS-RIM(r) = target_vb via 48-step bisection on strictly monotone invertible rows."""
    v_lo = dsrim_vb(roe_n, np.full_like(roe_n, r_lo), GT, ret_n, KAPPA, alpha_r)
    v_mid1 = dsrim_vb(roe_n, np.full_like(roe_n, 0.12), GT, ret_n, KAPPA, alpha_r)
    v_mid2 = dsrim_vb(roe_n, np.full_like(roe_n, 0.18), GT, ret_n, KAPPA, alpha_r)
    v_hi = dsrim_vb(roe_n, np.full_like(roe_n, r_hi), GT, ret_n, KAPPA, alpha_r)
    mono = (v_lo > v_mid1) & (v_mid1 > v_mid2) & (v_mid2 > v_hi)
    inv_mask = np.isfinite(target_vb) & mono & (v_lo > target_vb) & (target_vb > v_hi)

    r_impl = np.full(len(target_vb), np.nan, dtype=float)
    if inv_mask.sum() == 0:
        return r_impl, inv_mask

    lo = np.full(inv_mask.sum(), r_lo, dtype=float)
    hi = np.full(inv_mask.sum(), r_hi, dtype=float)
    rn = roe_n[inv_mask]
    rt = ret_n[inv_mask]
    tv = target_vb[inv_mask]
    for _ in range(48):
        mid = 0.5 * (lo + hi)
        vm = dsrim_vb(rn, mid, GT, rt, KAPPA, alpha_r)
        lo = np.where(vm > tv, mid, lo)
        hi = np.where(vm > tv, hi, mid)
    r_impl[inv_mask] = 0.5 * (lo + hi)
    return r_impl, inv_mask


def compute_mult_route(pan, M, iu, tc, E, lmc, isfin):
    """Exact V3.1 route-based MULT diagnostic (for ICB vs route comparison only)."""
    all_mi = range(int(pan.mi.min()), int(pan.mi.max()) + 1)
    mult_est = []
    for k in ("pe", "pb", "ps", "ee"):
        d = pan.loc[iu, ["mi", "route"]].assign(val=M[k][iu]).dropna()
        rm = d.groupby(["mi", "route"])["val"].agg(["median", "count"]).reset_index()
        mm = d.groupby("mi")["val"].median().rename("mkt")
        rm = rm.merge(mm, on="mi")
        rm["v"] = np.where(rm["count"] >= 8, rm["median"], rm["mkt"])
        piv = rm.pivot(index="mi", columns="route", values="v").reindex(all_mi)
        piv = piv.apply(lambda s: s.fillna(mm.reindex(piv.index)))
        tr = piv.shift(1).rolling(60, min_periods=24).mean().stack().rename("mult").reset_index()
        x = pan[["mi", "route"]].merge(tr, on=["mi", "route"], how="left")["mult"].to_numpy(dtype=float)
        if k == "pe":
            v = np.where((tc > 0) & (E > 0), np.exp(x) * tc * E, np.nan)
        elif k == "pb":
            v = np.where(E > 0, np.exp(x) * E, np.nan)
        elif k == "ps":
            v = np.where(~isfin & (pan.rev_ttm.to_numpy() > 0), np.exp(x) * pan.rev_ttm.to_numpy(), np.nan)
        else:
            v = np.where(
                ~isfin & (pan.ebit_ttm.to_numpy() > 0),
                np.exp(x) * pan.ebit_ttm.to_numpy() - pan.debt.fillna(0.0).to_numpy() + pan.cash.fillna(0.0).to_numpy(),
                np.nan,
            )
        with np.errstate(all="ignore"):
            mult_est.append(np.where(v > 0, np.log(v), np.nan) - lmc)
    me_ = np.vstack(mult_est)
    cnt = np.isfinite(me_).sum(axis=0)
    out = np.full(me_.shape[1], np.nan, dtype=float)
    valid = cnt >= 2
    if valid.any():
        out[valid] = np.nanmedian(me_[:, valid], axis=0)
    return out


def compute_mult_icb(pan, M, iu, tc, E, lmc, isfin):
    """T11: Hierarchical ICB4 (>=8) -> ICB3 (>=8) -> ICB2 (>=8) -> market median multiples."""
    all_mi = pd.Index(range(int(pan.mi.min()), int(pan.mi.max()) + 1), name="mi")
    icb4_list = sorted(pan.loc[pan.icb4.notna(), "icb4"].unique())
    icb_map = pan.loc[pan.icb4.notna(), ["icb4", "icb3", "icb2"]].drop_duplicates("icb4")

    mult_est = []
    hier_stats = {}
    for k in ("pe", "pb", "ps", "ee"):
        d = pan.loc[iu, ["mi", "icb4", "icb3", "icb2"]].assign(val=M[k][iu])
        d_ok = d.dropna(subset=["val"])
        mm = d_ok.groupby("mi")["val"].median().reindex(all_mi)

        g2 = d_ok.dropna(subset=["icb2"]).groupby(["mi", "icb2"])["val"].agg(["median", "count"])
        g3 = d_ok.dropna(subset=["icb3"]).groupby(["mi", "icb3"])["val"].agg(["median", "count"])
        g4 = d_ok.dropna(subset=["icb4"]).groupby(["mi", "icb4"])["val"].agg(["median", "count"])

        m2 = g2["median"].where(g2["count"] >= 8)
        m3 = g3["median"].where(g3["count"] >= 8)
        m4 = g4["median"].where(g4["count"] >= 8)

        # Build (mi x icb4) resolved monthly median matrix cleanly using merges
        grid = pd.MultiIndex.from_product([all_mi, icb4_list], names=["mi", "icb4"]).to_frame(index=False)
        grid = grid.merge(icb_map, on="icb4", how="left")
        grid = grid.merge(mm.rename("v_mkt").reset_index(), on="mi", how="left")
        grid = grid.merge(m2.rename("v2").reset_index(), on=["mi", "icb2"], how="left")
        grid = grid.merge(m3.rename("v3").reset_index(), on=["mi", "icb3"], how="left")
        grid = grid.merge(m4.rename("v4").reset_index(), on=["mi", "icb4"], how="left")
        grid["v_res"] = grid["v4"].combine_first(grid["v3"]).combine_first(grid["v2"]).combine_first(grid["v_mkt"])

        if k == "pb":
            # Record level breakdown on in_universe rows for diagnostic clarity
            lvl = np.where(grid["v4"].notna(), "ICB4", np.where(grid["v3"].notna(), "ICB3", np.where(grid["v2"].notna(), "ICB2", "MKT")))
            grid["lvl"] = lvl
            u_chk = pan.loc[iu & (pan.ym >= "2014-01"), ["mi", "icb4"]].merge(grid[["mi", "icb4", "lvl"]], on=["mi", "icb4"], how="left")
            hier_stats["pb_level_share_in_universe_2014plus"] = u_chk["lvl"].fillna("MKT").value_counts(normalize=True).round(4).to_dict()

        piv = grid.pivot(index="mi", columns="icb4", values="v_res").reindex(all_mi)
        tr_icb = piv.shift(1).rolling(60, min_periods=24).mean()
        tr_mkt = mm.shift(1).rolling(60, min_periods=24).mean()

        tr_long = tr_icb.stack().rename("mult_icb").reset_index()
        merged = pan[["mi", "icb4"]].merge(tr_long, on=["mi", "icb4"], how="left")
        merged["mult_mkt"] = merged["mi"].map(tr_mkt)
        x = merged["mult_icb"].fillna(merged["mult_mkt"]).to_numpy(dtype=float)

        if k == "pe":
            v = np.where((tc > 0) & (E > 0), np.exp(x) * tc * E, np.nan)
        elif k == "pb":
            v = np.where(E > 0, np.exp(x) * E, np.nan)
        elif k == "ps":
            v = np.where(~isfin & (pan.rev_ttm.to_numpy() > 0), np.exp(x) * pan.rev_ttm.to_numpy(), np.nan)
        else:
            v = np.where(
                ~isfin & (pan.ebit_ttm.to_numpy() > 0),
                np.exp(x) * pan.ebit_ttm.to_numpy() - pan.debt.fillna(0.0).to_numpy() + pan.cash.fillna(0.0).to_numpy(),
                np.nan,
            )
        with np.errstate(all="ignore"):
            mult_est.append(np.where(v > 0, np.log(v), np.nan) - lmc)

    me_ = np.vstack(mult_est)
    cnt = np.isfinite(me_).sum(axis=0)
    lv = np.full(me_.shape[1], np.nan, dtype=float)
    valid = cnt >= 2
    if valid.any():
        lv[valid] = np.nanmedian(me_[:, valid], axis=0)
    return lv, hier_stats


def compute_hed_icb(pan, y_pb, iu, tc, roe, E):
    """T12: Hedonic ln(P/B) regression with PIT covariates + top icb2 (>=15 tickers), frozen at 2020-12."""
    is_win = iu & (pan.ym.to_numpy() >= "2014-01") & (pan.ym.to_numpy() <= HED_FREEZE_YM)
    icb2_counts = pan.loc[is_win & pan.icb2.notna()].groupby("icb2")["ticker"].nunique()
    top_icb2 = sorted(icb2_counts[icb2_counts >= 15].index.tolist())

    sd_pit = pan["roe_sd5"].fillna(pan.groupby("mi")["roe_sd5"].transform("median")).to_numpy(dtype=float)
    X = pd.DataFrame(
        {
            "c": 1.0,
            "tc": tc,
            "roe": np.clip(roe, -0.3, 0.5),
            "loss": (pan["np_ttm"].to_numpy() < 0).astype(float),
            "revg": pan["revg"].fillna(0.0).to_numpy(dtype=float),
            "po": pan["payout"].fillna(0.3).clip(0.0, 1.0).to_numpy(dtype=float),
            "lev": (pan["debt"].fillna(0.0).to_numpy() / np.where(E > 0, E, np.nan)),
            "sd": sd_pit,
            "le": np.where(E > 0, np.log(np.where(E > 0, E, np.nan)), np.nan),
        }
    )
    X["lev"] = X["lev"].clip(0.0, 3.0)
    for c2 in top_icb2:
        X[f"icb2_{c2}"] = (pan["icb2"].to_numpy() == c2).astype(float)

    Xv = X.to_numpy(dtype=float)
    good = np.isfinite(Xv).all(axis=1) & np.isfinite(y_pb)
    fit = good & iu
    mi = pan["mi"].to_numpy(dtype=int)
    lo, hi = int(mi.min()), int(mi.max())
    p_ = Xv.shape[1]

    xtx = np.zeros((hi - lo + 2, p_, p_), dtype=float)
    xty = np.zeros((hi - lo + 2, p_), dtype=float)
    nm = np.zeros(hi - lo + 2, dtype=float)
    for m in np.unique(mi[fit]):
        s = fit & (mi == m)
        a = Xv[s]
        yy_s = y_pb[s]
        yy = np.clip(yy_s, np.nanpercentile(yy_s, 1), np.nanpercentile(yy_s, 99))
        xtx[m - lo] = a.T @ a
        xty[m - lo] = a.T @ yy
        nm[m - lo] = 1.0

    # Frozen at 2020-12: for any month m >= 2021-01 (mi == 2021*12+1), freeze window ends at 2020-12 (<= FRZ_MI - 1)
    frz_mi = 2021 * 12 + 1  # Jan 2021 -> training window [mm_ - 60, mm_ - 1] ends at Dec 2020 (2020-12)
    pred = np.full(len(pan), np.nan, dtype=float)
    betas = {}
    for m in range(lo, hi + 1):
        mm_ = min(m, frz_mi)
        a0 = max(0, mm_ - lo - 60)
        a1 = mm_ - lo
        if nm[a0:a1].sum() < 24:
            continue
        b = np.linalg.lstsq(xtx[a0:a1].sum(axis=0) + 1e-6 * np.eye(p_), xty[a0:a1].sum(axis=0), rcond=None)[0]
        betas[m] = b
        s = good & (mi == m)
        pred[s] = Xv[s] @ b

    lv = pred - y_pb
    return lv, X.columns.tolist(), top_icb2, betas.get(frz_mi, np.array([]))


def run():
    os.makedirs(OUT, exist_ok=True)
    pan = pd.read_parquet(os.path.join(OUT, "panel_v4.parquet")).sort_values(["ticker", "ym"], kind="mergesort").reset_index(drop=True)
    pan["mi"] = pd.PeriodIndex(pan["ym"], freq="M").year * 12 + pd.PeriodIndex(pan["ym"], freq="M").month

    E = pan["E"].where(pan["E"] > 0).to_numpy(dtype=float)
    mc = pan["mc"].to_numpy(dtype=float)
    lmc = np.log(mc)
    roe = pan["roe"].clip(-0.3, 0.5).to_numpy(dtype=float)
    tc = pan["roe_tc5"].clip(-0.1, 0.4).to_numpy(dtype=float)
    ret = (1.0 - pan["payout"].fillna(0.3)).clip(0.1, 1.0).to_numpy(dtype=float)
    iu = pan["in_universe"].to_numpy(dtype=bool)
    iu2014 = iu & (pan["ym"].to_numpy() >= "2014-01")
    is_bank = (pan["icb4"].to_numpy() == "8355") | (pan["route"].to_numpy() == "BANK")
    isfin = pan["route"].isin(FIN_ROUTES).to_numpy(dtype=bool) | pan["icb2"].isin(FIN_ICB2).to_numpy(dtype=bool)

    # -------- Reference Baselines (not counted in N_trials = 12) --------
    pan["ep"] = pan["np_ttm"] / pan["mc"]
    pan["bp"] = pan["E"] / pan["mc"]
    pan["sp"] = pan["rev_ttm"] / pan["mc"]
    ev = pan["mc"] + pan["debt"].fillna(0.0) - pan["cash"].fillna(0.0)
    pan["ev"] = ev

    with np.errstate(all="ignore"):
        pan["lv_D0"] = np.log(rim_vb(tc, R_FLAT, GT, ret, KAPPA) * E) - lmc
    pan["lv_EP"] = pan["ep"].to_numpy(dtype=float)
    pan["lv_BP"] = np.where(pan["bp"].to_numpy() > 0, np.log(pan["bp"].where(pan["bp"] > 0).to_numpy()), np.nan)
    pan["lv_N0"] = np.log(pan.groupby("ticker", sort=False)["Close"].transform(lambda x: x.shift(1).rolling(60, min_periods=24).median()) / pan["Close"])

    with np.errstate(all="ignore"):
        M_ratios = {
            "pe": np.where((tc > 0) & (E > 0), np.log(mc / (tc * E)), np.nan),
            "pb": np.where(E > 0, np.log(mc / E), np.nan),
            "ps": np.where(~isfin & (pan["rev_ttm"].to_numpy() > 0), np.log(mc / pan["rev_ttm"].to_numpy()), np.nan),
            "ee": np.where(~isfin & (ev.to_numpy() > 0) & (pan["ebit_ttm"].to_numpy() > 0), np.log(ev.to_numpy() / pan["ebit_ttm"].to_numpy()), np.nan),
        }
    for k in M_ratios:
        M_ratios[k] = np.where(np.isfinite(M_ratios[k]), M_ratios[k], np.nan)

    pan["lv_MULT_ROUTE"] = compute_mult_route(pan, M_ratios, iu, tc, E, lmc, isfin)

    # -------- Component A: DS-RIM B_adj, roe_eff, p_eff --------
    B_adj = E.copy()
    npl = pan["npl_ratio_3_5_pct"].to_numpy(dtype=float)
    llr = pan["llr_coverage_pct"].to_numpy(dtype=float)
    bank_hc_mask = is_bank & np.isfinite(llr) & np.isfinite(npl) & (llr < 100.0) & np.isfinite(E) & (E > 0)
    haircut = np.clip(np.maximum(0.0, (npl / 100.0) * (1.0 - llr / 100.0)) * 8.0, 0.0, 0.35)
    B_adj = np.where(bank_hc_mask, E * (1.0 - haircut), B_adj)

    unearn = pan["UnearnRev_P0"].fillna(0.0).to_numpy(dtype=float)
    re_mask = pan["icb4"].isin(["8633", "8637"]).to_numpy(dtype=bool) & (unearn > 0.0) & np.isfinite(E) & (E > 0)
    B_adj = np.where(re_mask, B_adj + np.minimum(0.25 * unearn, 0.25 * E), B_adj)

    lam_cs = pan["lam_cs"].fillna(0.0).to_numpy(dtype=float)
    dil_pit = pan["dil_pit"].fillna(0.0).to_numpy(dtype=float)
    roe_eff = np.clip(pan["roe_tc5"].to_numpy(dtype=float) * (1.0 - lam_cs) - 0.5 * dil_pit, -0.1, 0.4)

    bvps_safe = np.maximum(pan["BVPS"].to_numpy(dtype=float), 1.0)
    div_bv = pan["Dividend_Min3Y"].to_numpy(dtype=float) / bvps_safe
    valid_div_bv = np.isfinite(div_bv) & (div_bv > 0.0) & (div_bv <= 0.90)
    p_eff = np.where(valid_div_bv, div_bv, pan["payout"].fillna(0.3).to_numpy(dtype=float))
    ret_eff = np.clip(1.0 - p_eff, 0.1, 1.0)

    pan["B_adj"] = B_adj
    pan["roe_eff"] = roe_eff
    pan["p_eff"] = p_eff
    pan["ret_eff"] = ret_eff

    # T01..T03: DSRIM_a100, DSRIM_a080, DSRIM_a065 (flat r = 0.1225)
    with np.errstate(all="ignore"):
        for tag, alpha_r in (("DSRIM_a100", 1.00), ("DSRIM_a080", 0.80), ("DSRIM_a065", 0.65)):
            pan[f"lv_{tag}"] = np.log(dsrim_vb(roe_eff, R_FLAT, GT, ret_eff, KAPPA, alpha_r) * B_adj) - lmc

    # -------- Component B: Exact 4 Structural Factors (zero price/ADV/mc) --------
    # z1 (w1 <= 0): 0.5 * z(clip(Dividend_Min3Y / max(BVPS, 1), 0, 0.30)) + 0.5 * z(div_cnt20)
    f1a = np.where(np.isfinite(div_bv), np.clip(div_bv, 0.0, 0.30), np.nan)
    z1 = 0.5 * cs_zscore(f1a, pan["ym"], iu2014) + 0.5 * cs_zscore(pan["div_cnt20"], pan["ym"], iu2014)

    # z2 (w2 >= 0): 0.5 * z(roe_sd5) + 0.5 * z(maximum(0, roe_tc5 - roe_min5))
    f2b = np.maximum(0.0, pan["roe_tc5"].to_numpy(dtype=float) - pan["roe_min5"].to_numpy(dtype=float))
    z2 = 0.5 * cs_zscore(pan["roe_sd5"], pan["ym"], iu2014) + 0.5 * cs_zscore(f2b, pan["ym"], iu2014)

    # z3 (w3 >= 0): non-banks z(clip((debt - cash)/max(E, 1), -1, 5)); banks z(-z_bank(casa)-z_bank(llr)+z_bank(npl))
    nb_lev = np.clip((pan["debt"].fillna(0.0).to_numpy(dtype=float) - pan["cash"].fillna(0.0).to_numpy(dtype=float)) / np.maximum(E, 1.0), -1.0, 5.0)
    nb_lev = np.where(np.isfinite(E) & (E > 0) & (~is_bank), nb_lev, np.nan)
    z3_nb = cs_zscore(nb_lev, pan["ym"], iu2014 & (~is_bank))

    casa = pan["casa_ratio_pct"].to_numpy(dtype=float)
    bk_valid = is_bank & np.isfinite(casa) & np.isfinite(llr) & np.isfinite(npl)
    zb_casa = cs_zscore(np.where(bk_valid, casa, np.nan), pan["ym"], iu2014 & bk_valid)
    zb_llr = cs_zscore(np.where(bk_valid, llr, np.nan), pan["ym"], iu2014 & bk_valid)
    zb_npl = cs_zscore(np.where(bk_valid, npl, np.nan), pan["ym"], iu2014 & bk_valid)
    raw_bk = np.where(bk_valid, -zb_casa - zb_llr + zb_npl, np.nan)
    z3_bk = cs_zscore(raw_bk, pan["ym"], iu2014 & bk_valid)
    z3 = np.where(is_bank, np.where(bk_valid, z3_bk, 0.0), z3_nb)

    # z4 (w4 <= 0): z(ln(max(E, 1e9))) — strictly fundamental book equity scale
    f4 = np.where(np.isfinite(E) & (E > 0), np.log(np.maximum(E, 1e9)), np.nan)
    z4 = cs_zscore(f4, pan["ym"], iu2014)

    pan["z1"], pan["z2"], pan["z3"], pan["z4"] = z1, z2, z3, z4
    Z = np.column_stack([z1, z2, z3, z4])

    # Embargoed IS fit window: strictly 2014-01 <= ym <= 2017-12
    fit_pool = (
        iu2014
        & (pan["ym"].to_numpy() <= FIT_MAX_YM)
        & np.isfinite(B_adj)
        & (B_adj > 0)
        & np.isfinite(roe_eff)
        & (mc > 0)
        & pan["deposit_rate"].notna().to_numpy()
    )
    idx_pool = np.where(fit_pool)[0]
    target_vb_pool = mc[idx_pool] / B_adj[idx_pool]
    r_impl_pool, inv_local = invert_dsrim_r(target_vb_pool, roe_eff[idx_pool], ret_eff[idx_pool], alpha_r=0.80)

    idx_fit = idx_pool[inv_local]
    s_fit = r_impl_pool[inv_local] - pan["deposit_rate"].to_numpy(dtype=float)[idx_fit]
    Z_fit = Z[idx_fit]
    X_fit = np.column_stack([np.ones(len(idx_fit), dtype=float), Z_fit])
    tk_fit = pan["ticker"].to_numpy()[idx_fit]

    fit_models = {}
    for eta, tag in ((1.0, "L1"), (10.0, "L10")):
        b0, w = fit_monotone_ridge(X_fit, s_fit, eta)

        # 5-fold GroupKFold by ticker (deterministic sorted modulo assignment)
        u_tks = sorted(set(tk_fit))
        tk_fold = {t: i % 5 for i, t in enumerate(u_tks)}
        folds = np.array([tk_fold[t] for t in tk_fit])
        oof_gkf = np.full(len(idx_fit), np.nan)
        fold_corrs = []
        fold_ws = []
        for f in range(5):
            tr, te = folds != f, folds == f
            fb0, fw = fit_monotone_ridge(X_fit[tr], s_fit[tr], eta)
            pred_te = fb0 + Z_fit[te] @ fw
            oof_gkf[te] = pred_te
            fold_ws.append([fb0, *fw])
            if np.std(pred_te) > 1e-12:
                fold_corrs.append(float(np.corrcoef(s_fit[te], pred_te)[0, 1]))

        # Leave-One-Ticker-Out (LOTO) diagnostics on embargoed IS
        oof_loto = np.full(len(idx_fit), np.nan)
        for t in u_tks:
            tr, te = tk_fit != t, tk_fit == t
            lb0, lw = fit_monotone_ridge(X_fit[tr], s_fit[tr], eta)
            oof_loto[te] = lb0 + Z_fit[te] @ lw

        dep_all = pan["deposit_rate"].to_numpy(dtype=float)
        r_pred = np.clip(dep_all + b0 + Z @ w, R_CLIP_LO, R_CLIP_HI)
        r_pred = np.where((pan["ym"].to_numpy() >= "2014-01") & np.isfinite(dep_all), r_pred, np.nan)
        pan[f"r4f_{tag}"] = r_pred

        fit_models[tag] = {
            "eta": eta,
            "b0": b0,
            "w": [float(x) for x in w],
            "n_embargo_pool": int(len(idx_pool)),
            "n_invertible": int(len(idx_fit)),
            "n_tickers": int(len(u_tks)),
            "gkf5_oof_rmse": float(np.sqrt(np.mean((s_fit - oof_gkf) ** 2))),
            "gkf5_mean_fold_corr": float(np.mean(fold_corrs)) if fold_corrs else None,
            "gkf5_w_std": [float(x) for x in np.std(np.array(fold_ws)[:, 1:], axis=0)],
            "loto_oof_rmse": float(np.sqrt(np.mean((s_fit - oof_loto) ** 2))),
            "loto_oof_corr": float(np.corrcoef(s_fit, oof_loto)[0, 1]) if np.std(oof_loto) > 1e-12 else 0.0,
        }

    # Unconstrained OLS reference on embargoed IS (diagnostic only)
    ols_beta = np.linalg.lstsq(X_fit, s_fit, rcond=None)[0]

    # Frozen 5-band scoring table (T10) from L1 weights on embargoed IS in_universe
    b0_l1 = fit_models["L1"]["b0"]
    w_l1 = np.array(fit_models["L1"]["w"], dtype=float)
    emb_iu_mask = iu2014 & (pan["ym"].to_numpy() <= FIT_MAX_YM)
    score_all = Z @ w_l1
    score_emb = score_all[emb_iu_mask]
    q_thresh = [float(x) for x in np.quantile(score_emb, [0.2, 0.4, 0.6, 0.8])]
    band_emb = np.digitize(score_emb, q_thresh, right=True)  # 0..4
    band_spreads = [float(b0_l1 + np.mean(score_emb[band_emb == k])) for k in range(5)]
    band_counts_is = [int((band_emb == k).sum()) for k in range(5)]
    band_id_all = np.digitize(score_all, q_thresh, right=True)
    spread_all = np.array([band_spreads[k] for k in band_id_all], dtype=float)
    dep_all = pan["deposit_rate"].to_numpy(dtype=float)
    pan["r4f_band_id"] = np.where(pan["ym"].to_numpy() >= "2014-01", band_id_all + 1, np.nan)
    pan["r4f_band"] = np.where((pan["ym"].to_numpy() >= "2014-01") & np.isfinite(dep_all), np.clip(dep_all + spread_all, R_CLIP_LO, R_CLIP_HI), np.nan)

    scoring_table = {
        "fit_window": f"{FIT_MIN_YM}..{FIT_MAX_YM}",
        "source_ridge": "L1",
        "b0": b0_l1,
        "w": [float(x) for x in w_l1],
        "factor_names": ["z1_div_stability", "z2_roe_cyclicality", "z3_balance_sheet_moat", "z4_book_scale"],
        "sign_constraints": ["w1 <= 0", "w2 >= 0", "w3 >= 0", "w4 <= 0"],
        "score_formula": "score = w1*z1 + w2*z2 + w3*z3 + w4*z4",
        "quantile_thresholds_20_40_60_80": q_thresh,
        "bands": [
            {
                "band": k + 1,
                "label": ["B1_LowestRisk", "B2_LowRisk", "B3_MidRisk", "B4_HighRisk", "B5_HighestRisk"][k],
                "spread_over_deposit": float(band_spreads[k]),
                "r_at_dep_0740": round(float(np.clip(0.074 + band_spreads[k], R_CLIP_LO, R_CLIP_HI)), 6),
                "is_embargo_count": band_counts_is[k],
            }
            for k in range(5)
        ],
    }

    # T04..T10
    with np.errstate(all="ignore"):
        pan["lv_R4F_only_L1"] = np.log(rim_vb(tc, pan["r4f_L1"].to_numpy(dtype=float), GT, ret, KAPPA) * E) - lmc
        pan["lv_R4F_only_L10"] = np.log(rim_vb(tc, pan["r4f_L10"].to_numpy(dtype=float), GT, ret, KAPPA) * E) - lmc
        for tag, alpha_r in (("V4_a100_L1", 1.00), ("V4_a080_L1", 0.80), ("V4_a065_L1", 0.65)):
            pan[f"lv_{tag}"] = np.log(dsrim_vb(roe_eff, pan["r4f_L1"].to_numpy(dtype=float), GT, ret_eff, KAPPA, alpha_r) * B_adj) - lmc
        pan["lv_V4_a080_L10"] = np.log(dsrim_vb(roe_eff, pan["r4f_L10"].to_numpy(dtype=float), GT, ret_eff, KAPPA, 0.80) * B_adj) - lmc
        pan["lv_V4_BAND"] = np.log(dsrim_vb(roe_eff, pan["r4f_band"].to_numpy(dtype=float), GT, ret_eff, KAPPA, 0.80) * B_adj) - lmc

    # -------- Component C: V_mkt (T11 VMKT_MULT_ICB, T12 VMKT_HED_ICB) --------
    pan["lv_VMKT_MULT_ICB"], hier_stats = compute_mult_icb(pan, M_ratios, iu, tc, E, lmc, isfin)
    pan["lv_VMKT_HED_ICB"], hed_cols, top_icb2, hed_beta_frz = compute_hed_icb(pan, M_ratios["pb"], iu, tc, roe, E)

    # Clean non-finite lv_* -> NaN
    lv_cols = [c for c in pan.columns if c.startswith("lv_")]
    for c in lv_cols:
        v = pan[c].to_numpy(dtype=float)
        pan[c] = np.where(np.isfinite(v), v, np.nan)

    assert len(TRIALS) == 12, f"Expected 12 trials, got {len(TRIALS)}"
    for t in TRIALS:
        assert f"lv_{t}" in pan.columns, f"Missing trial column lv_{t}"

    fit_meta = {
        "N_trials": len(TRIALS),
        "trials": TRIALS,
        "fit_min_ym": FIT_MIN_YM,
        "fit_max_ym": FIT_MAX_YM,
        "hed_freeze_ym": HED_FREEZE_YM,
        "r_clip_bounds": [R_CLIP_LO, R_CLIP_HI],
        "r_inv_bracket": [R_INV_LO, R_INV_HI],
        "r4f_feature_audit": {
            "z1_inputs": ["Dividend_Min3Y", "BVPS", "div_cnt20"],
            "z2_inputs": ["roe_sd5", "roe_tc5", "roe_min5"],
            "z3_inputs": ["debt", "cash", "E", "casa_ratio_pct", "llr_coverage_pct", "npl_ratio_3_5_pct"],
            "z4_inputs": ["E"],
            "forbidden_price_adv_mc_in_r4f": False,
        },
        "r4f_fits": fit_models,
        "r4f_unconstrained_ols_diag": {"b0": float(ols_beta[0]), "w": [float(x) for x in ols_beta[1:]]},
        "vmkt_icb_hierarchy": hier_stats,
        "hed_top_icb2": top_icb2,
        "hed_cols": hed_cols,
        "hed_beta_frozen_2020_12": {c: round(float(b), 6) for c, b in zip(hed_cols, hed_beta_frz)},
    }

    with open(os.path.join(OUT, "models_v4_fit.json"), "w", encoding="utf-8") as fh:
        json.dump(fit_meta, fh, ensure_ascii=False, indent=1)
    with open(os.path.join(OUT, "r4f_scoring_table.json"), "w", encoding="utf-8") as fh:
        json.dump(scoring_table, fh, ensure_ascii=False, indent=1)
    pan.to_parquet(os.path.join(OUT, "vp_v4.parquet"), index=False)

    show_cols = ["lv_D0", "lv_MULT_ROUTE"] + [f"lv_{t}" for t in TRIALS]
    print("models_v4_fit:", json.dumps({"N_trials": len(TRIALS), "fit_max_ym": FIT_MAX_YM, "hed_freeze_ym": HED_FREEZE_YM, "L1": fit_models["L1"], "L10": fit_models["L10"]}, ensure_ascii=False))
    print(pan.loc[iu2014, show_cols].describe(percentiles=[0.25, 0.5, 0.75]).T[["count", "25%", "50%", "75%"]].round(3).to_string())


if __name__ == "__main__":
    run()
