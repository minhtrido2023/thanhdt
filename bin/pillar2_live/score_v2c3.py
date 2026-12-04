"""score_v2c3 — scorecard route-aware, khoá N=1 C5 = V2_C3_neg_d_std_252, port verbatim từ p4_scorecards_v2.py."""
# -*- coding: utf-8 -*-
# AUTO-PORT (verbatim) — KHÔNG sửa tay phần thân; sinh lại bằng tools/gen_port.py nếu nguồn đổi.
# Nguồn nghiên cứu (READ-ONLY, khoá hash): mike/agents/Taylor/research/pillar2_v2_itf_20261202/
# Chỉ giữ hàm INFERENCE trong closure AST của export_shadow_v21.main(); khối backtest/eval bỏ.
from __future__ import annotations

from typing import Callable

import numpy as np
import pandas as pd

PRIMARY_CONFIG = "V2_C3_neg_d_std_252"
# ---- PORT VERBATIM từ p4_scorecards_v2.py sha256=bf00e7d8e92a64cfde82fbfe1de4e43fbc7f47979abcd047c8030fe5d6091ac6
# ---- khối nguồn (dòng): 41-47, 51-54, 55-59, 60-63, 64-69, 83-105, 108-141, 144-149, 152-222, 225-245, 248-270, 273-280, 283-297, 300-392, 395-439, 442-492, 495-509, 512-525, 528-539, 542-684

# [src p4_scorecards_v2.py:41-47]
V2_CONFIGS: list[tuple[str, str, tuple[float, float, float, float, float], str, bool]] = [
    ("v2_c1", "V2_C1_neg_rr_dev", (0.25, 0.25, 0.20, 0.20, 0.10), "neg_rr_dev", False),
    ("v2_c2", "V2_C2_neg_rr_d_dev", (0.25, 0.25, 0.20, 0.20, 0.10), "neg_rr_d_dev", False),
    ("v2_c3", "V2_C3_neg_d_std_252", (0.25, 0.25, 0.20, 0.20, 0.10), "neg_d_std_252", True),
    ("v2_c4", "V2_C4_itf_cleanrisk_l1", (0.25, 0.25, 0.20, 0.20, 0.10), "ITF_CleanRisk_L1", False),
    ("v2_c5", "V2_C5_itf_behav_l1l2", (0.25, 0.25, 0.20, 0.20, 0.10), "ITF_Behavioral_L1L2", False),
]

# [src p4_scorecards_v2.py:51-54]
CYCLICAL_EXPOSED_13 = {
    "PVS", "PVD", "PVC", "PVB", "GAS", "BSR", "TLH",
    "VOS", "HAH", "DRC", "CSM", "BMP", "NTP",
}

# [src p4_scorecards_v2.py:55-59]
HYDRO_31 = {
    "VSH", "CHP", "SHP", "SJD", "TBC", "TMP", "SBA", "DRL", "GHC", "HNA",
    "SEB", "S4A", "AVC", "ISH", "SBH", "HJS", "VPD", "DNH", "HPD", "BHA",
    "NTH", "QPH", "GSM", "SP2", "TTE", "NED", "BSA", "DNC", "HIO", "UIC", "ND2",
}

# [src p4_scorecards_v2.py:60-63]
KCN_SET = {
    "KBC", "IDC", "SZC", "PHR", "DPR", "SIP", "NTC", "TIP",
    "D2D", "BCM", "LHG", "VGC", "SNZ", "ITA", "MH3", "BII",
}

# [src p4_scorecards_v2.py:64-69]
POWER_TIER_BASE = {
    "PRE_INFLECTION": 0.85,
    "MID_CYCLE": 0.55,
    "MATURE_YIELD": 0.35,
    "DEBT_STRESS": 0.10,
}

# [src p4_scorecards_v2.py:83-105]
def pct_rank_series(vals: np.ndarray, use_minmax_if_lt5: bool = False) -> np.ndarray:
    """Deterministic percentile rank (average ties) on finite values, NaN preserved."""
    v = np.asarray(vals, dtype=float)
    out = np.full(len(v), np.nan, dtype=float)
    ok = np.isfinite(v)
    n = int(ok.sum())
    if n == 0:
        return out
    if n == 1:
        out[ok] = 0.5
        return out
    if use_minmax_if_lt5 and n < 5:
        sub = v[ok]
        vmin = float(np.min(sub))
        vmax = float(np.max(sub))
        if vmax - vmin <= 1e-12:
            out[ok] = 0.5
        else:
            out[ok] = (sub - vmin) / (vmax - vmin)
        return out
    s = pd.Series(v[ok]).rank(method="average", pct=True).to_numpy(dtype=float)
    out[ok] = s
    return out

# [src p4_scorecards_v2.py:108-141]
def cross_section_norm(
    vals: np.ndarray,
    ref_mask: np.ndarray,
    use_minmax_if_lt5: bool = False,
) -> np.ndarray:
    """Normalize `vals` cross-sectionally against `ref_mask` (in_universe)."""
    v = np.asarray(vals, dtype=float)
    ref_b = np.asarray(ref_mask, dtype=bool)
    ref_ok = ref_b & np.isfinite(v)
    n_ref = int(ref_ok.sum())
    if n_ref < 3:
        return pct_rank_series(v, use_minmax_if_lt5=use_minmax_if_lt5)

    out = np.full(len(v), np.nan, dtype=float)
    ref_vals = v[ref_ok]
    out[ref_ok] = pct_rank_series(ref_vals, use_minmax_if_lt5=use_minmax_if_lt5)

    other_ok = (~ref_b) & np.isfinite(v)
    if other_ok.any():
        sorted_ref = np.sort(ref_vals, kind="mergesort")
        ov = v[other_ok]
        if use_minmax_if_lt5 and n_ref < 5:
            vmin = float(sorted_ref[0])
            vmax = float(sorted_ref[-1])
            if vmax - vmin <= 1e-12:
                out[other_ok] = 0.5
            else:
                out[other_ok] = np.clip((ov - vmin) / (vmax - vmin), 0.0, 1.0)
        else:
            left = np.searchsorted(sorted_ref, ov, side="left")
            right = np.searchsorted(sorted_ref, ov, side="right")
            avg_pos = 0.5 * (left + 1.0 + right)
            out[other_ok] = np.clip(avg_pos / float(n_ref + 1), 1.0 / (2.0 * n_ref), 1.0)
    return out

# [src p4_scorecards_v2.py:144-149]
def _col_num(df: pd.DataFrame, *names: str) -> np.ndarray:
    """Pick first existing column as float64 array, else NaN array."""
    for name in names:
        if name in df.columns:
            return pd.to_numeric(df[name], errors="coerce").to_numpy(dtype=float)
    return np.full(len(df), np.nan, dtype=float)

# [src p4_scorecards_v2.py:152-222]
def compute_engine_labels(df: pd.DataFrame) -> np.ndarray:
    """Exact deterministic 5-engine classifier matching SPEC §4.2 & PREREG_V2."""
    n = len(df)
    out = np.empty(n, dtype=object)

    rev_g = _col_num(df, "rev_cagr_3y", "Rev_CAGR_3Y")
    roic3 = _col_num(df, "ROIC3Y")
    dil = _col_num(df, "dilution_3y", "Dilution_3Y")
    fcf3 = _col_num(df, "fcf_3y", "FCF_3Y")
    roe_trim = _col_num(df, "roe_trim_min5y", "ROE_TrimMin5Y")
    roe_min5 = _col_num(df, "ROE_Min5Y")
    roe_t = np.where(np.isfinite(roe_trim), roe_trim, roe_min5)
    lam = _col_num(df, "lam_cs")
    droic = _col_num(df, "d_roic", "dROIC")
    deb = _col_num(df, "d_ebitm", "dEBITM")
    dat = _col_num(df, "d_asset_turn", "dAssetTurn")
    routes = df["route"].astype(str).to_numpy() if "route" in df.columns else np.full(n, "COMPOUNDER", dtype=object)

    for i in range(n):
        if routes[i] not in ("COMPOUNDER", "CYCLICAL"):
            out[i] = routes[i]
            continue
        if not (np.isfinite(rev_g[i]) and np.isfinite(roic3[i]) and np.isfinite(dil[i])):
            out[i] = "UNCLASSIFIED"
            continue

        rg = float(rev_g[i])
        r3 = float(roic3[i])
        dl = float(dil[i])
        fcf_pos = np.isfinite(fcf3[i]) and float(fcf3[i]) > 0.0
        fcf_nonpos = np.isfinite(fcf3[i]) and float(fcf3[i]) <= 0.0

        if dl > 0.15 or (rg >= 0.10 and fcf_nonpos and dl > 0.10):
            out[i] = "DILUTIVE_GROWTH"
            continue

        er_base = (
            (r3 < 0.08)
            or (np.isfinite(roe_t[i]) and float(roe_t[i]) < 0.05)
            or (np.isfinite(lam[i]) and float(lam[i]) >= 0.15)
        )
        er_trend = (
            (np.isfinite(droic[i]) and float(droic[i]) < -0.02)
            or (np.isfinite(deb[i]) and float(deb[i]) < -0.02)
            or (rg < 0.0)
        )
        er_shrink = (
            rg < -0.05
            and (np.isfinite(droic[i]) and float(droic[i]) < -0.02)
            and (np.isfinite(deb[i]) and float(deb[i]) < -0.02)
        )
        if (er_base and er_trend) or er_shrink:
            out[i] = "ERODING"
            continue

        droic_ok = (not np.isfinite(droic[i])) or (float(droic[i]) >= -0.02)
        if rg >= 0.10 and (fcf_pos or dl <= 0.10) and r3 >= 0.12 and droic_ok:
            out[i] = "COMPOUNDER_ENGINE"
            continue

        inf_trend = (
            (np.isfinite(droic[i]) and float(droic[i]) >= 0.015)
            or (np.isfinite(deb[i]) and float(deb[i]) >= 0.015)
            or (np.isfinite(dat[i]) and float(dat[i]) >= 0.05)
        )
        if inf_trend and rg >= 0.03 and fcf_pos:
            out[i] = "INFLECTING"
            continue

        out[i] = "MATURE_YIELD"
    return out

# [src p4_scorecards_v2.py:225-245]
def compute_re_liq_gate_fail(df: pd.DataFrame) -> np.ndarray:
    """Locked PREREG_V2.md REALESTATE liquidity / insolvency gate:
    ((STLTDebt_Eq_P0 > 2.5) & (cfo3y < 0) & (re_stdebt_cov > 2.0)) | ((E <= 0) & (total_debt > 0))
    """
    is_re = df["route"].astype(str).to_numpy() == "REALESTATE"
    stlt = _col_num(df, "STLTDebt_Eq_P0")
    cfo3 = _col_num(df, "cfo3y", "CF_OA_3Y")
    cov = _col_num(df, "re_stdebt_cov")
    eq = _col_num(df, "E")
    st_d = np.nan_to_num(_col_num(df, "StDebt_P0"), nan=0.0)
    lt_d = np.nan_to_num(_col_num(df, "LtDebt_P0"), nan=0.0)
    tot_debt = st_d + lt_d

    insolv = is_re & np.isfinite(eq) & (eq <= 0.0) & (tot_debt > 0.0)
    cov_fail = (
        is_re
        & np.isfinite(stlt) & (stlt > 2.5)
        & np.isfinite(cfo3) & (cfo3 < 0.0)
        & np.isfinite(cov) & (cov > 2.0)
    )
    return insolv | cov_fail

# [src p4_scorecards_v2.py:248-270]
def classify_power_lifecycle(df: pd.DataFrame) -> tuple[np.ndarray, np.ndarray]:
    n = len(df)
    lc = np.full(n, None, dtype=object)
    tag = np.full(n, None, dtype=object)
    routes = df["route"].astype(str).to_numpy()
    deq0 = _col_num(df, "STLTDebt_Eq_P0")
    deq4 = _col_num(df, "STLTDebt_Eq_P4")
    cfo = _col_num(df, "cfo_ttm", "CFO_TTM")

    for i in range(n):
        if routes[i] != "POWER":
            continue
        d0, d4, cf = deq0[i], deq4[i], cfo[i]
        if np.isfinite(d0) and np.isfinite(d4) and np.isfinite(cf) and d0 >= 0.5 and d0 < (d4 - 0.02) and cf > 0.0:
            lc[i] = "PRE_INFLECTION"
        elif np.isfinite(d0) and np.isfinite(cf) and d0 < 0.3 and cf > 0.0:
            lc[i] = "MATURE_YIELD"
            tag[i] = "INCOME/YIELD"
        elif np.isfinite(d0) and d0 > 1.0 and ((np.isfinite(d4) and d0 >= d4) or (np.isfinite(cf) and cf <= 0.0)):
            lc[i] = "DEBT_STRESS"
        else:
            lc[i] = "MID_CYCLE"
    return lc, tag

# [src p4_scorecards_v2.py:273-280]
def _mean_present_cols(mat_list: list[np.ndarray]) -> np.ndarray:
    arr = np.column_stack(mat_list)
    cnt = np.sum(np.isfinite(arr), axis=1)
    out = np.full(arr.shape[0], np.nan, dtype=float)
    ok = cnt > 0
    if ok.any():
        out[ok] = np.nanmean(arr[ok], axis=1)
    return out

# [src p4_scorecards_v2.py:283-297]
def _weighted_coverage_combine(
    axes: list[np.ndarray],
    weights: tuple[float, ...],
    min_axes: int,
) -> np.ndarray:
    arr = np.column_stack(axes)
    w = np.asarray(weights, dtype=float)
    fin = np.isfinite(arr)
    cnt = fin.sum(axis=1)
    w_present = (fin * w[None, :]).sum(axis=1)
    num = np.where(fin, arr * w[None, :], 0.0).sum(axis=1)
    out = np.full(arr.shape[0], np.nan, dtype=float)
    ok = (cnt >= min_axes) & (w_present > 1e-12)
    out[ok] = num[ok] / w_present[ok]
    return out

# [src p4_scorecards_v2.py:300-392]
def _score_compounder_slice(
    df: pd.DataFrame,
    ref_m: np.ndarray,
    weights: tuple[float, float, float, float, float],
    risk_col: str,
    apply_unclassified_cap: bool = True,
) -> tuple[np.ndarray, list[np.ndarray]]:
    """Part A1-patched COMPOUNDER slice scorer.
    - If rev_cagr_3y is NaN while >=1 of {d_roic, d_ebitm, d_asset_turn} is finite:
      p_rev = 0.0 (denominator stays 4). If all 4 C4 inputs are NaN, c4 remains NaN.
    - When apply_unclassified_cap=True, caps scores <= 70.0 for UNCLASSIFIED or rev_cagr_3y=NaN.
    """
    neg_cv_rev = -_col_num(df, "cv_rev_8q", "cv_rev")
    neg_cv_np = -_col_num(df, "cv_np_8q", "cv_np")
    roe_trim = np.where(
        np.isfinite(_col_num(df, "roe_trim_min5y", "ROE_TrimMin5Y")),
        _col_num(df, "roe_trim_min5y", "ROE_TrimMin5Y"),
        _col_num(df, "ROE_Min5Y"),
    )
    roic_min = _col_num(df, "ROIC_Min5Y")
    neg_ar_rev = -_col_num(df, "ar_rev")
    neg_ddso = -_col_num(df, "d_dso")
    bs_acc = _col_num(df, "bs_accruals")
    fcf_3y_ta = _col_num(df, "fcf_3y_ta")
    dil = _col_num(df, "dilution_3y", "Dilution_3Y")
    neg_dil = -dil
    neg_lam = -_col_num(df, "lam_cs")
    rev_g = _col_num(df, "rev_cagr_3y", "Rev_CAGR_3Y")
    fcf3 = _col_num(df, "fcf_3y", "FCF_3Y")
    droic = _col_num(df, "d_roic", "dROIC")
    deb = _col_num(df, "d_ebitm", "dEBITM")
    dat = _col_num(df, "d_asset_turn", "dAssetTurn")
    rfp = _col_num(df, risk_col)

    has_c1 = np.isfinite(neg_cv_rev) | np.isfinite(neg_cv_np) | np.isfinite(roe_trim) | np.isfinite(roic_min)
    has_c2 = np.isfinite(neg_ar_rev) | np.isfinite(neg_ddso) | np.isfinite(bs_acc) | np.isfinite(fcf_3y_ta)
    has_c3 = np.isfinite(neg_dil) | np.isfinite(neg_lam)
    has_c4 = np.isfinite(rev_g) | np.isfinite(droic) | np.isfinite(deb) | np.isfinite(dat)
    has_c5 = np.isfinite(rfp)
    comp_cnt = (
        (has_c1 & (weights[0] > 0)).astype(int)
        + (has_c2 & (weights[1] > 0)).astype(int)
        + (has_c3 & (weights[2] > 0)).astype(int)
        + (has_c4 & (weights[3] > 0)).astype(int)
        + (has_c5 & (weights[4] > 0)).astype(int)
    )
    elig_score = comp_cnt >= 3
    ref_eff = np.asarray(ref_m, dtype=bool) & elig_score

    p_rev = cross_section_norm(rev_g, ref_eff, use_minmax_if_lt5=False)
    self_fund = (np.isfinite(fcf3) & (fcf3 > 0.0)) | (np.isfinite(dil) & (dil <= 0.10))
    p_rev = np.where(np.isfinite(p_rev) & (~self_fund), np.minimum(p_rev, 0.5), p_rev)

    c1 = _mean_present_cols([
        cross_section_norm(neg_cv_rev, ref_eff),
        cross_section_norm(neg_cv_np, ref_eff),
        cross_section_norm(roe_trim, ref_eff),
        cross_section_norm(roic_min, ref_eff),
    ])
    c2 = _mean_present_cols([
        cross_section_norm(neg_ar_rev, ref_eff),
        cross_section_norm(neg_ddso, ref_eff),
        cross_section_norm(bs_acc, ref_eff),
        cross_section_norm(fcf_3y_ta, ref_eff),
    ])
    c3 = _mean_present_cols([
        cross_section_norm(neg_dil, ref_eff),
        cross_section_norm(neg_lam, ref_eff),
    ])

    p_droic = cross_section_norm(droic, ref_eff)
    p_deb = cross_section_norm(deb, ref_eff)
    p_dat = cross_section_norm(dat, ref_eff)
    has_c4_other = np.isfinite(p_droic) | np.isfinite(p_deb) | np.isfinite(p_dat)
    # Part A1 fix: assign p_rev = 0.0 when rev_cagr_3y is NaN and >=1 of {d_roic, d_ebitm, d_asset_turn} finite
    p_rev_a1 = np.where(np.isnan(p_rev) & has_c4_other, 0.0, p_rev)
    c4 = _mean_present_cols([p_rev_a1, p_droic, p_deb, p_dat])

    c5 = cross_section_norm(rfp, ref_eff)

    raw_w = _weighted_coverage_combine([c1, c2, c3, c4, c5], weights, min_axes=3)
    raw_w = np.where(elig_score, raw_w, np.nan)
    scores = 100.0 * cross_section_norm(raw_w, ref_eff, use_minmax_if_lt5=False)

    if apply_unclassified_cap:
        if "engine_label" in df.columns:
            eng = df["engine_label"].astype(str).to_numpy()
        else:
            eng = compute_engine_labels(df)
        cap_mask = (eng == "UNCLASSIFIED") | np.isnan(rev_g)
        scores = np.where(cap_mask & np.isfinite(scores), np.minimum(scores, 70.0), scores)

    return scores, [c1, c2, c3, c4, c5]

# [src p4_scorecards_v2.py:395-439]
def _score_bank_slice(
    g: pd.DataFrame,
    ref_m: np.ndarray,
    risk_col: str,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Compute BOTH BANK (a) Quality (0-100) and BANK (b) 50/50 Quality + 1/PB (0-100).

    Returns (score_bank_a_quality, score_bank_b_50_50, bank_pb_missing_mask).
    """
    a1 = _mean_present_cols([
        cross_section_norm(_col_num(g, "ROE3Y"), ref_m, use_minmax_if_lt5=True),
        cross_section_norm(_col_num(g, "ROE_Min3Y"), ref_m, use_minmax_if_lt5=True),
    ])
    a2 = _mean_present_cols([
        cross_section_norm(_col_num(g, "nim_pct"), ref_m, use_minmax_if_lt5=True),
        cross_section_norm(_col_num(g, "d_nim_4q"), ref_m, use_minmax_if_lt5=True),
    ])
    a3 = cross_section_norm(_col_num(g, "casa_ratio_pct"), ref_m, use_minmax_if_lt5=True)
    a4 = _mean_present_cols([
        cross_section_norm(-_col_num(g, "npl_ratio_3_5_pct"), ref_m, use_minmax_if_lt5=True),
        cross_section_norm(_col_num(g, "llr_coverage_pct"), ref_m, use_minmax_if_lt5=True),
        cross_section_norm(-_col_num(g, "d_npl_4q"), ref_m, use_minmax_if_lt5=True),
    ])
    eg_net = _col_num(g, "e_3y_cagr") - _col_num(g, "dilution_3y", "Dilution_3Y")
    a5 = _mean_present_cols([
        cross_section_norm(eg_net, ref_m, use_minmax_if_lt5=True),
        cross_section_norm(_col_num(g, risk_col), ref_m, use_minmax_if_lt5=True),
    ])
    raw_q = _weighted_coverage_combine([a1, a2, a3, a4, a5], (0.20, 0.20, 0.20, 0.20, 0.20), min_axes=2)
    q_pct = cross_section_norm(raw_q, ref_m, use_minmax_if_lt5=True)
    score_a = 100.0 * q_pct

    pb = _col_num(g, "pb", "PB")
    pb_valid = np.isfinite(pb) & (pb > 0.0)
    inv_pb = np.where(pb_valid, 1.0 / np.where(pb_valid, pb, 1.0), np.nan)
    v_pct = cross_section_norm(inv_pb, ref_m, use_minmax_if_lt5=True)

    pb_missing = ~pb_valid
    raw_b = np.where(
        np.isfinite(q_pct) & np.isfinite(v_pct),
        0.50 * q_pct + 0.50 * v_pct,
        q_pct,
    )
    score_b = 100.0 * cross_section_norm(raw_b, ref_m, use_minmax_if_lt5=True)
    return score_a, score_b, pb_missing

# [src p4_scorecards_v2.py:442-492]
def _score_realestate_slice(g: pd.DataFrame, ref_m: np.ndarray, risk_col: str) -> np.ndarray:
    is_kcn = g["is_kcn"].fillna(False).to_numpy(dtype=bool) if "is_kcn" in g.columns else np.zeros(len(g), dtype=bool)
    kcn_ref = ref_m & is_kcn
    res_ref = ref_m & (~is_kcn)

    k_u_ta = cross_section_norm(_col_num(g, "unearn_rev_ta"), kcn_ref, use_minmax_if_lt5=True)
    k_u_yoy = cross_section_norm(_col_num(g, "unearn_rev_yoy"), kcn_ref, use_minmax_if_lt5=True)
    k_lb = cross_section_norm(_col_num(g, "landbank_ta"), kcn_ref, use_minmax_if_lt5=True)
    k_prof = _mean_present_cols([
        cross_section_norm(_col_num(g, "ROIC_Min5Y"), ref_m, use_minmax_if_lt5=True),
        cross_section_norm(_col_num(g, "fcf_3y_ta"), ref_m, use_minmax_if_lt5=True),
        cross_section_norm(-_col_num(g, "re_stdebt_cov"), ref_m, use_minmax_if_lt5=True),
    ])

    r_adv_ta = cross_section_norm(_col_num(g, "adv_cust_ta"), res_ref, use_minmax_if_lt5=True)
    r_adv_yoy = cross_section_norm(_col_num(g, "adv_cust_yoy"), res_ref, use_minmax_if_lt5=True)
    roe_t = np.where(
        np.isfinite(_col_num(g, "roe_trim_min5y", "ROE_TrimMin5Y")),
        _col_num(g, "roe_trim_min5y", "ROE_TrimMin5Y"),
        _col_num(g, "ROE_Min5Y"),
    )
    r_prof = _mean_present_cols([
        cross_section_norm(roe_t, ref_m, use_minmax_if_lt5=True),
        cross_section_norm(_col_num(g, "fcf_3y_ta"), ref_m, use_minmax_if_lt5=True),
        cross_section_norm(-_col_num(g, "re_stdebt_cov"), ref_m, use_minmax_if_lt5=True),
    ])

    s_ar = cross_section_norm(-_col_num(g, "ar_rev"), ref_m, use_minmax_if_lt5=True)
    s_cap = _mean_present_cols([
        cross_section_norm(-_col_num(g, "dilution_3y", "Dilution_3Y"), ref_m, use_minmax_if_lt5=True),
        cross_section_norm(-_col_num(g, "lam_cs"), ref_m, use_minmax_if_lt5=True),
    ])
    s_rfp = cross_section_norm(_col_num(g, risk_col), ref_m, use_minmax_if_lt5=True)

    raw_kcn = _weighted_coverage_combine(
        [k_u_ta, k_u_yoy, k_lb, k_prof, s_ar, s_cap, s_rfp],
        (0.25, 0.15, 0.10, 0.15, 0.15, 0.10, 0.10),
        min_axes=3,
    )
    raw_res = _weighted_coverage_combine(
        [r_adv_ta, r_adv_yoy, r_prof, s_ar, s_cap, s_rfp],
        (0.25, 0.15, 0.20, 0.15, 0.15, 0.10),
        min_axes=3,
    )
    raw_w = np.where(is_kcn, raw_kcn, raw_res)
    scores = 100.0 * cross_section_norm(raw_w, ref_m, use_minmax_if_lt5=True)

    # Hard FLOOR 4 removal gate using locked PREREG_V2.md rule
    gate_fail = compute_re_liq_gate_fail(g)
    scores = np.where(gate_fail & np.isfinite(scores), np.minimum(scores, 15.0), scores)
    return scores

# [src p4_scorecards_v2.py:495-509]
def _score_power_slice(g: pd.DataFrame, ref_m: np.ndarray, risk_col: str) -> np.ndarray:
    lc = g["power_lifecycle"].astype(str).to_numpy()
    tier_base = np.array([POWER_TIER_BASE.get(x, 0.55) for x in lc], dtype=float)
    pb = _col_num(g, "pb", "PB")
    inv_pb = np.where(np.isfinite(pb) & (pb > 0.0), 1.0 / np.where(np.isfinite(pb) & (pb > 0.0), pb, 1.0), np.nan)

    within = _mean_present_cols([
        cross_section_norm(-_col_num(g, "d_stlt_deq"), ref_m, use_minmax_if_lt5=True),
        cross_section_norm(_col_num(g, "cfo_debt_cov"), ref_m, use_minmax_if_lt5=True),
        cross_section_norm(inv_pb, ref_m, use_minmax_if_lt5=True),
        cross_section_norm(-_col_num(g, "dilution_3y", "Dilution_3Y"), ref_m, use_minmax_if_lt5=True),
        cross_section_norm(_col_num(g, risk_col), ref_m, use_minmax_if_lt5=True),
    ])
    raw_w = np.where(np.isfinite(within), 0.60 * tier_base + 0.40 * within, tier_base)
    return 100.0 * cross_section_norm(raw_w, ref_m, use_minmax_if_lt5=True)

# [src p4_scorecards_v2.py:512-525]
def _score_sec_ins_slice(g: pd.DataFrame, ref_m: np.ndarray, risk_col: str) -> np.ndarray:
    roe_mix = _mean_present_cols([
        cross_section_norm(_col_num(g, "ROE5Y"), ref_m, use_minmax_if_lt5=True),
        cross_section_norm(_col_num(g, "ROE3Y"), ref_m, use_minmax_if_lt5=True),
    ])
    fin_lev = _col_num(g, "FinLev_P0")
    debt_eq = _col_num(g, "debt_eq")
    lev_raw = np.where(np.isfinite(fin_lev), -fin_lev, -debt_eq)
    a_lev = cross_section_norm(lev_raw, ref_m, use_minmax_if_lt5=True)
    a_dil = cross_section_norm(-_col_num(g, "dilution_3y", "Dilution_3Y"), ref_m, use_minmax_if_lt5=True)
    a_cv = cross_section_norm(-_col_num(g, "cv_np_8q", "cv_np"), ref_m, use_minmax_if_lt5=True)
    a_rfp = cross_section_norm(_col_num(g, risk_col), ref_m, use_minmax_if_lt5=True)
    raw_w = _weighted_coverage_combine([roe_mix, a_lev, a_dil, a_cv, a_rfp], (0.35, 0.20, 0.20, 0.15, 0.10), min_axes=3)
    return 100.0 * cross_section_norm(raw_w, ref_m, use_minmax_if_lt5=True)

# [src p4_scorecards_v2.py:528-539]
def _score_cyclical_slice(g: pd.DataFrame, ref_m: np.ndarray, risk_col: str) -> np.ndarray:
    a1 = cross_section_norm(_col_num(g, "ROIC_Min5Y"), ref_m, use_minmax_if_lt5=True)
    a2 = cross_section_norm(_col_num(g, "fcf_3y_ta"), ref_m, use_minmax_if_lt5=True)
    a3 = cross_section_norm(-_col_num(g, "debt_eq"), ref_m, use_minmax_if_lt5=True)
    a4 = cross_section_norm(-_col_num(g, "cv_np_8q", "cv_np"), ref_m, use_minmax_if_lt5=True)
    a5 = _mean_present_cols([
        cross_section_norm(-_col_num(g, "dilution_3y", "Dilution_3Y"), ref_m, use_minmax_if_lt5=True),
        cross_section_norm(-_col_num(g, "lam_cs"), ref_m, use_minmax_if_lt5=True),
    ])
    a6 = cross_section_norm(_col_num(g, risk_col), ref_m, use_minmax_if_lt5=True)
    raw_w = _weighted_coverage_combine([a1, a2, a3, a4, a5, a6], (0.25, 0.20, 0.15, 0.15, 0.15, 0.10), min_axes=3)
    return 100.0 * cross_section_norm(raw_w, ref_m, use_minmax_if_lt5=True)

# [src p4_scorecards_v2.py:542-684]

def expected_bank_quarter_idx(t: pd.Timestamp) -> int:
    """[LIVE r2] q_idx (= year*4 + quarter) của quý mới nhất có known(q) = cuối quý + KD_Q (Q4: KD_Y) ngày <= t."""
    from features_p2 import KD_Q, KD_Y
    best = -1
    for y in (t.year - 2, t.year - 1, t.year):
        for q in (1, 2, 3, 4):
            q_end = pd.Timestamp(year=y, month=3 * q, day=1) + pd.offsets.MonthEnd(0)
            if q_end + pd.Timedelta(days=KD_Y if q == 4 else KD_Q) <= t:
                best = max(best, y * 4 + q)
    return best


def bank_aq_stale_by_quarter(bank_quarter, t_dt: pd.Series) -> np.ndarray:
    """[LIVE r2] True khi bank_quarter ('YYYYQn') < quý kỳ vọng tại t_dt. bank_quarter thiếu ⇒ False (BANK_AQ_MISSING lo)."""
    n = len(t_dt)
    if bank_quarter is None:
        return np.zeros(n, dtype=bool)
    bq = pd.Series(bank_quarter).astype("string").str.extract(r"^(\d{4})Q([1-4])$")
    have = bq[0].notna().to_numpy()
    q_idx = np.where(have, pd.to_numeric(bq[0], errors="coerce").fillna(0).to_numpy() * 4
                     + pd.to_numeric(bq[1], errors="coerce").fillna(0).to_numpy(), -1)
    cache: dict = {}
    exp = np.array([cache.setdefault(t, expected_bank_quarter_idx(t)) if pd.notna(t) else -1
                    for t in pd.to_datetime(t_dt).tolist()], dtype=int)
    return have & (exp >= 0) & (q_idx < exp)

def score_all_routes(df_full: pd.DataFrame, group_col: str = "ym") -> pd.DataFrame:
    """Compute all 5 C5 PREREG_V2.md configurations, BANK (a) & (b), engine labels, and route flags."""
    df = df_full.sort_values(["ticker", group_col], kind="mergesort").reset_index(drop=True)

    # Ensure signed C5 columns exist
    if "neg_d_std_252" not in df.columns and "d_std_252" in df.columns:
        df["neg_d_std_252"] = -pd.to_numeric(df["d_std_252"], errors="coerce")
    if "neg_rr_dev" not in df.columns and "rr_dev" in df.columns:
        df["neg_rr_dev"] = -pd.to_numeric(df["rr_dev"], errors="coerce")
    if "neg_rr_d_dev" not in df.columns and "rr_d_dev" in df.columns:
        df["neg_rr_d_dev"] = -pd.to_numeric(df["rr_d_dev"], errors="coerce")
    if "neg_idio_vol60" not in df.columns and "idio_vol60" in df.columns:
        df["neg_idio_vol60"] = -pd.to_numeric(df["idio_vol60"], errors="coerce")
    df["risk_fp_val"] = _col_num(df, "neg_d_std_252")

    # Ensure ITF C5 columns exist even on minimal synthetic test frames
    if "ITF_CleanRisk_L1" not in df.columns:
        df["ITF_CleanRisk_L1"] = _col_num(df, "neg_d_std_252")
    if "ITF_Behavioral_L1L2" not in df.columns:
        df["ITF_Behavioral_L1L2"] = _col_num(df, "ITF_FLOW_TYPE")

    # Flags & metadata
    df["engine_label"] = compute_engine_labels(df)
    is_kcn_arr = df["is_kcn"].fillna(False).to_numpy(dtype=bool) if "is_kcn" in df.columns else np.zeros(len(df), dtype=bool)
    df["re_subtype"] = np.where(
        df["route"].astype(str) == "REALESTATE",
        np.where(is_kcn_arr, "KCN", "RESIDENTIAL"),
        None,
    )
    re_gate_fail = compute_re_liq_gate_fail(df)
    df["RE_LIQ_GATE_FAIL"] = re_gate_fail
    df["re_liq_gate_fail"] = re_gate_fail

    pwr_lc, pwr_tag = classify_power_lifecycle(df)
    df["power_lifecycle"] = pwr_lc
    df["power_tag"] = pwr_tag

    oni_v = _col_num(df, "oni_anom")
    in_hydro = df["ticker"].isin(HYDRO_31).to_numpy(dtype=bool)
    h_flag = np.full(len(df), None, dtype=object)
    for i in range(len(df)):
        if in_hydro[i]:
            if np.isfinite(oni_v[i]) and oni_v[i] <= -0.5:
                h_flag[i] = "HYDRO_ONI_LA_NINA"
            elif np.isfinite(oni_v[i]) and oni_v[i] >= 0.5:
                h_flag[i] = "HYDRO_ONI_EL_NINO"
            else:
                h_flag[i] = "HYDRO_ONI_NEUTRAL"
    df["HYDRO_ONI_FLAG"] = h_flag
    df["CYCLICAL_EXPOSED"] = df["ticker"].isin(CYCLICAL_EXPOSED_13)

    is_bank = df["route"].astype(str).to_numpy() == "BANK"
    npl = _col_num(df, "npl_ratio_3_5_pct")
    nim = _col_num(df, "nim_pct")
    casa = _col_num(df, "casa_ratio_pct")
    aq_missing = is_bank & np.isnan(npl) & np.isnan(nim) & np.isnan(casa)
    t_dt = pd.to_datetime(df["time"], errors="coerce")
    df["BANK_AQ_MISSING"] = aq_missing
    # [LIVE r2, arch-review R1 mục 8] BỎ hardcode `t_dt > 2026-08-14` (verbatim p4). Stale = quý AQ của mã < quý kỳ vọng
    # tại ngày dòng (quý mới nhất có known = cuối quý + KD_Q/KD_Y <= time — cùng luật bank_known của khối nạp AQ).
    # Tên cột giữ (tương thích parity/cột cũ, DEPRECATED); giá trị trùng bản cũ mọi ngày time >= 2026-11-14 (Q3 đã
    # known, nguồn fiinprox dừng ở 2026Q2) — khác bản cũ chỉ trong (2026-08-14, 2026-11-14) (cũ: stale; mới: Q2 = kỳ vọng).
    df["BANK_AQ_STALE_2026Q2"] = is_bank & (~aq_missing) & bank_aq_stale_by_quarter(df.get("bank_quarter"), t_dt)

    pb_arr = _col_num(df, "pb", "PB")
    pb_valid = np.isfinite(pb_arr) & (pb_arr > 0.0)
    df["inv_pb"] = np.where(is_bank & pb_valid, 1.0 / np.where(pb_valid, pb_arr, 1.0), np.nan)
    df["BANK_PB_MISSING"] = is_bank & (~pb_valid)

    n = len(df)
    comp_arrays = [np.full(n, np.nan, dtype=float) for _ in range(5)]
    cfg_scores_bank_b = {short_tag: np.full(n, np.nan, dtype=float) for short_tag, _, _, _, _ in V2_CONFIGS}
    bank_quality_primary = np.full(n, np.nan, dtype=float)
    bank_val_q4_flag = np.zeros(n, dtype=bool)

    for (_gval, rt), idx in df.groupby([group_col, "route"], sort=True).groups.items():
        pos = np.asarray(list(idx), dtype=np.int64)
        g = df.iloc[pos]
        ref_m = g["in_universe"].fillna(False).to_numpy(dtype=bool)

        if rt == "COMPOUNDER":
            for short_tag, _cfg_id, w, rcol, is_prim in V2_CONFIGS:
                sc, comps = _score_compounder_slice(g, ref_m, w, rcol, apply_unclassified_cap=True)
                cfg_scores_bank_b[short_tag][pos] = sc
                if is_prim:
                    for ci in range(5):
                        comp_arrays[ci][pos] = comps[ci]
        elif rt == "BANK":
            cache_b: dict[str, tuple[np.ndarray, np.ndarray, np.ndarray]] = {}
            for short_tag, _cfg_id, _w, rcol, is_prim in V2_CONFIGS:
                if rcol not in cache_b:
                    cache_b[rcol] = _score_bank_slice(g, ref_m, rcol)
                sc_a, sc_b, _ = cache_b[rcol]
                cfg_scores_bank_b[short_tag][pos] = sc_b
                if is_prim:
                    bank_quality_primary[pos] = sc_a
                    comp_arrays[4][pos] = cross_section_norm(_col_num(g, rcol), ref_m, use_minmax_if_lt5=True)
            # BANK_VALUE_Q4_FLAG: top quartile of inv_pb among in_universe banks in ym
            inv_pb_g = g["inv_pb"].to_numpy(dtype=float)
            vp_g = cross_section_norm(inv_pb_g, ref_m, use_minmax_if_lt5=True)
            bank_val_q4_flag[pos] = np.isfinite(vp_g) & (vp_g >= 0.75)
        else:
            fn_map: dict[str, Callable[[pd.DataFrame, np.ndarray, str], np.ndarray]] = {
                "REALESTATE": _score_realestate_slice,
                "POWER": _score_power_slice,
                "SECURITIES": _score_sec_ins_slice,
                "INSURANCE": _score_sec_ins_slice,
                "CYCLICAL": _score_cyclical_slice,
            }
            scorer = fn_map.get(str(rt))
            if scorer is not None:
                cache_r: dict[str, np.ndarray] = {}
                for short_tag, _cfg_id, _w, rcol, is_prim in V2_CONFIGS:
                    if rcol not in cache_r:
                        cache_r[rcol] = scorer(g, ref_m, rcol)
                    cfg_scores_bank_b[short_tag][pos] = cache_r[rcol]
                    if is_prim:
                        comp_arrays[4][pos] = cross_section_norm(_col_num(g, rcol), ref_m, use_minmax_if_lt5=True)

    # Hard cap <= 70.0 across ALL potential_score* columns for UNCLASSIFIED or rev_cagr_3y=NaN on COMPOUNDER/CYCLICAL
    rev_g_all = _col_num(df, "rev_cagr_3y", "Rev_CAGR_3Y")
    routes_all = df["route"].astype(str).to_numpy()
    eng_all = df["engine_label"].astype(str).to_numpy()
    uncls_cap_mask = (eng_all == "UNCLASSIFIED") | (
        np.isin(routes_all, ["COMPOUNDER", "CYCLICAL"]) & np.isnan(rev_g_all)
    )

    df["c1_durability"] = comp_arrays[0]
    df["c2_cf_quality"] = comp_arrays[1]
    df["c3_cap_alloc"] = comp_arrays[2]
    df["c4_growth"] = comp_arrays[3]
    df["c5_risk"] = comp_arrays[4]

    df["bank_quality_score"] = bank_quality_primary
    df["BANK_VALUE_Q4_FLAG"] = bank_val_q4_flag

    for short_tag, cfg_id, _w, _rcol, is_prim in V2_CONFIGS:
        arr_sc = cfg_scores_bank_b[short_tag]
        arr_sc = np.where(uncls_cap_mask & np.isfinite(arr_sc), np.minimum(arr_sc, 70.0), arr_sc)
        df[f"potential_score_{short_tag}"] = arr_sc
        if is_prim:
            df["potential_score_bank_b"] = arr_sc
            df["potential_score_bank_a"] = np.where(is_bank, np.nan, arr_sc)
            df["potential_score_non_bank"] = df["potential_score_bank_a"]
            df["potential_score"] = arr_sc

    return df
