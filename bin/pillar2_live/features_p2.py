"""features_p2 — feature engineering PIT (N, roll stats, dilution, insider), port verbatim từ p2_build_panel_v2.py."""
# -*- coding: utf-8 -*-
# AUTO-PORT (verbatim) — KHÔNG sửa tay phần thân; sinh lại bằng tools/gen_port.py nếu nguồn đổi.
# Nguồn nghiên cứu (READ-ONLY, khoá hash): mike/agents/Taylor/research/pillar2_v2_itf_20261202/
# Chỉ giữ hàm INFERENCE trong closure AST của export_shadow_v21.main(); khối backtest/eval bỏ.
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

_WC_REAL = "/home/trido/thanhdt/WorkingClaude"
for _p in (_WC_REAL, os.path.join(_WC_REAL, "mike", "bin")):
    if _p not in sys.path:
        sys.path.append(_p)
from rating_8l_history import eff_date_of, release_date_untrusted  # noqa: E402,F401  (prod lib, chỉ đọc)
import capital_raise_lib as crl  # noqa: E402
import oshares_live  # noqa: E402
# ---- PORT VERBATIM từ p2_build_panel_v2.py sha256=b8588de10962dbeaed7a96f9c0659bdfab9e907701487478e5f542ccd5c07248
# ---- khối nguồn (dòng): 46-46, 64-64, 65-65, 66-66, 67-67, 76-79, 85-93, 96-97, 100-105, 108-113, 158-182, 241-281, 400-460, 463-480, 483-574, 577-616, 619-631, 634-675, 678-888, 891-1026

# [src p2_build_panel_v2.py:46-46]
WC = "/home/trido/thanhdt/WorkingClaude"

# [src p2_build_panel_v2.py:64-64]
NS = "datetime64[ns]"

# [src p2_build_panel_v2.py:65-65]
DAY_NS = 86_400 * 10**9

# [src p2_build_panel_v2.py:66-66]
KD_Q = int(os.environ.get("KD_Q", 45))

# [src p2_build_panel_v2.py:67-67]
KD_Y = int(os.environ.get("KD_Y", 90))

# [src p2_build_panel_v2.py:76-79]
SEASON_MONTH = {
    "DJF": 2, "JFM": 3, "FMA": 4, "MAM": 5, "AMJ": 6, "MJJ": 7,
    "JJA": 8, "JAS": 9, "ASO": 10, "SON": 11, "OND": 12, "NDJ": 1,
}

# [src p2_build_panel_v2.py:85-93]
def to_ns(s) -> pd.Series:
    dt = pd.to_datetime(s, errors="coerce")
    if isinstance(dt, pd.Series):
        if isinstance(dt.dtype, pd.DatetimeTZDtype):
            dt = dt.dt.tz_convert("UTC").dt.tz_localize(None)
        return dt.astype(NS)
    if getattr(dt, "tz", None) is not None:
        dt = dt.tz_convert("UTC").tz_localize(None)
    return dt.astype(NS)

# [src p2_build_panel_v2.py:96-97]
def to_i64(s) -> np.ndarray:
    return to_ns(s).to_numpy(dtype="datetime64[ns]").astype("int64")

# [src p2_build_panel_v2.py:100-105]
def fmt_icb(s: pd.Series) -> pd.Series:
    v = pd.to_numeric(s, errors="coerce").to_numpy(dtype=float)
    out = np.full(len(v), None, dtype=object)
    ok = np.isfinite(v) & (v > 0)
    out[ok] = [f"{int(round(float(x))):04d}" for x in v[ok]]
    return pd.Series(out, index=s.index, dtype=object)

# [src p2_build_panel_v2.py:108-113]
def quarter_end_ns(q_series: pd.Series) -> pd.Series:
    qs = q_series.astype(str).str.extract(r"^(\d{4})Q([1-4])$")
    yr = pd.to_numeric(qs[0], errors="coerce")
    qn = pd.to_numeric(qs[1], errors="coerce")
    qe = pd.to_datetime(dict(year=yr, month=qn * 3, day=1), errors="coerce") + pd.offsets.MonthEnd(0)
    return to_ns(qe)

# [src p2_build_panel_v2.py:158-182]
def pick_n(g: pd.DataFrame) -> pd.DataFrame:
    """V3.1 share count selection between OShares and E/BVPS via split-factor continuity."""
    a = g.OShares.values.astype(float)
    b = g.N_b.values
    pf = np.log(g.price_rel.values / g.close_rel.values)
    n = np.empty(len(g))
    how = np.empty(len(g), dtype=object)
    n[0] = a[0]
    how[0] = "OS"
    for i in range(1, len(g)):
        if not np.isfinite(b[i]) or abs(np.log(a[i] / b[i])) < 0.05:
            n[i] = a[i]
            how[i] = "OS"
            continue
        pred = np.log(n[i - 1]) - (pf[i] - pf[i - 1])
        if abs(np.log(b[i]) - pred) < abs(np.log(a[i]) - pred):
            n[i] = b[i]
            how[i] = "E/BVPS"
        else:
            n[i] = a[i]
            how[i] = "OS*"
    g = g.copy()
    g["N"] = n
    g["N_how"] = how
    return g

# [src p2_build_panel_v2.py:241-281]
def rolling_ols_resid_std(y: np.ndarray, x: np.ndarray, window: int, min_periods: int) -> np.ndarray:
    """Strictly causal rolling OLS residual std of y ~ a + b*x over trailing `window` obs."""
    n = len(y)
    out = np.full(n, np.nan, dtype=float)
    valid = np.isfinite(y) & np.isfinite(x)
    yv = np.where(valid, y, 0.0)
    xv = np.where(valid, x, 0.0)

    cm = np.concatenate([[0], np.cumsum(valid.astype(np.int64))])
    sx = np.concatenate([[0.0], np.cumsum(xv)])
    sy = np.concatenate([[0.0], np.cumsum(yv)])
    sxx = np.concatenate([[0.0], np.cumsum(xv * xv)])
    sxy = np.concatenate([[0.0], np.cumsum(xv * yv)])
    syy = np.concatenate([[0.0], np.cumsum(yv * yv)])

    idx = np.arange(n)
    lo = np.maximum(0, idx - window + 1)
    hi = idx + 1

    m = cm[hi] - cm[lo]
    ok = m >= min_periods
    if not ok.any():
        return out

    m_f = m[ok].astype(float)
    dx = sx[hi[ok]] - sx[lo[ok]]
    dy = sy[hi[ok]] - sy[lo[ok]]
    dxx = sxx[hi[ok]] - sxx[lo[ok]]
    dxy = sxy[hi[ok]] - sxy[lo[ok]]
    dyy = syy[hi[ok]] - syy[lo[ok]]

    mx = dx / m_f
    my = dy / m_f
    s_xx = np.maximum(dxx - m_f * mx * mx, 0.0)
    s_xy = dxy - m_f * mx * my
    s_yy = np.maximum(dyy - m_f * my * my, 0.0)

    beta = np.where(s_xx > 1e-16, s_xy / np.where(s_xx > 1e-16, s_xx, 1.0), 0.0)
    sse = np.maximum(s_yy - beta * s_xy, 0.0)
    out[ok] = np.sqrt(sse / np.maximum(m_f - 2.0, 1.0))
    return out

# [src p2_build_panel_v2.py:400-460]
def build_msplit_lookup(
    ca_df: pd.DataFrame,
    corp_actions_json_path: str | Path = os.path.join(WC, "data", "corp_actions.json"),  # noqa: B008 (verbatim; default gắn WC lúc import — run_shadow luôn truyền tường minh)
) -> dict[str, tuple[np.ndarray, np.ndarray, np.ndarray]]:
    """Build causal non-cash split/bonus/stock-dividend multiplier lookup M_split per ticker.

    Sources:
      1. ca_snapshot_v2: event_code == 'ISS', issue_status_code == 'D',
         issue_method_code IN ('DIV', 'Bonus'), exercise_ratio > 0 -> mult = 1 + exercise_ratio.
      2. corp_actions.json: _status startswith('CONFIRMED'), qty_multiplier > 1.0,
         excluding entries within +/- 5 calendar days of any ISS DIV/Bonus exright_date for same ticker.

    Returns dict[ticker -> (ex_ns_sorted, mult_arr, is_iss_div_bonus_arr)].
    """
    iss_db = ca_df[
        (ca_df["event_code"] == "ISS")
        & (ca_df["issue_status_code"] == "D")
        & (ca_df["issue_method_code"].isin(["DIV", "Bonus"]))
    ].copy()
    iss_db["ex_dt"] = to_ns(iss_db["exright_date"])
    iss_db["ex_ratio"] = pd.to_numeric(iss_db["exercise_ratio"], errors="coerce")
    iss_db = iss_db[iss_db["ex_dt"].notna() & (iss_db["ex_ratio"] > 0)].copy()
    iss_db["ex_ns"] = to_i64(iss_db["ex_dt"])

    events_by_tk: dict[str, list[tuple[int, float, bool]]] = {}
    iss_dates_by_tk: dict[str, list[int]] = {}
    for r in iss_db.itertuples(index=False):
        tk = str(r.ticker)
        ex_ns = int(r.ex_ns)
        mult = 1.0 + float(r.ex_ratio)
        events_by_tk.setdefault(tk, []).append((ex_ns, mult, True))
        iss_dates_by_tk.setdefault(tk, []).append(ex_ns)

    if corp_actions_json_path and os.path.exists(corp_actions_json_path):
        with open(corp_actions_json_path, encoding="utf-8") as fh:
            ca_raw = json.load(fh)
        acts = ca_raw.get("actions", []) if isinstance(ca_raw, dict) else ca_raw
        five_d_ns = 5 * DAY_NS
        for a in acts:
            if not str(a.get("_status", "")).startswith("CONFIRMED"):
                continue
            mult = float(a.get("qty_multiplier", 1.0))
            if mult <= 1.0:
                continue
            tk = str(a["ticker"])
            ex_dt = pd.Timestamp(a["ex_date"]).tz_localize(None)
            ex_ns = int(ex_dt.as_unit("ns").value)
            # Exclude if within +/-5 calendar days of an ISS DIV/Bonus exright_date
            prior_iss = iss_dates_by_tk.get(tk, [])
            if any(abs(ex_ns - d_iss) <= five_d_ns for d_iss in prior_iss):
                continue
            events_by_tk.setdefault(tk, []).append((ex_ns, mult, False))

    out: dict[str, tuple[np.ndarray, np.ndarray, np.ndarray]] = {}
    for tk, evs in events_by_tk.items():
        evs.sort(key=lambda x: x[0])
        ex_arr = np.array([e[0] for e in evs], dtype=np.int64)
        m_arr = np.array([e[1] for e in evs], dtype=float)
        b_arr = np.array([e[2] for e in evs], dtype=bool)
        out[tk] = (ex_arr, m_arr, b_arr)
    return out

# [src p2_build_panel_v2.py:463-480]
def m_split_between(
    msplit_by_tk: dict[str, tuple[np.ndarray, np.ndarray, np.ndarray]] | None,
    ticker: str,
    t_lo_ns: int,
    t_hi_ns: int,
) -> tuple[float, bool]:
    """Return (M_split, has_recent_iss_div_bonus_90d) for events in (t_lo_ns, t_hi_ns]."""
    if not msplit_by_tk or ticker not in msplit_by_tk:
        return 1.0, False
    ex_arr, m_arr, b_arr = msplit_by_tk[ticker]
    k0 = int(np.searchsorted(ex_arr, t_lo_ns, side="right"))
    k1 = int(np.searchsorted(ex_arr, t_hi_ns, side="right"))
    m_split = float(np.prod(m_arr[k0:k1])) if k1 > k0 else 1.0

    r0 = int(np.searchsorted(ex_arr, t_hi_ns - 90 * DAY_NS, side="right"))
    r1 = int(np.searchsorted(ex_arr, t_hi_ns, side="right"))
    recent_iss_db = bool(np.any(b_arr[r0:r1])) if r1 > r0 else False
    return m_split, recent_iss_db

# [src p2_build_panel_v2.py:483-574]
def roll_stats_p2(
    g: pd.DataFrame,
    msplit_by_tk: dict[str, tuple[np.ndarray, np.ndarray, np.ndarray]] | None = None,
) -> pd.DataFrame:
    """Compute PIT backward rolling statistics + ROE_TrimMin5Y, Rev_CAGR_3Y, E_3Y_CAGR,
    split-adjusted lam_cs & dil_pit (cash-dividend contamination removed per Part A2).
    """
    g = g.copy()
    tk = str(g["ticker"].iloc[0]) if len(g) else ""
    t = to_ns(g["known"]).to_numpy(dtype="datetime64[ns]")
    t_ns = t.astype("int64")
    roe_raw = g.roe_raw.to_numpy(dtype=float)
    roe_min5_bq = g.ROE_Min5Y.to_numpy(dtype=float)
    E = g.E.to_numpy(dtype=float)
    N = g.N.to_numpy(dtype=float)
    np_ttm = g.np_ttm.to_numpy(dtype=float)
    rev_ttm = g.rev_ttm.to_numpy(dtype=float)
    div_cash = g.div_cash.fillna(0).to_numpy(dtype=float)
    n = len(g)

    cols_out = (
        "roe_trim_min5y", "rev_cagr_3y", "e_3y_cagr", "E_3y", "lam_cs", "dil_pit",
    )
    o = {k: np.full(n, np.nan) for k in cols_out}
    ds_yr = np.full(n, np.nan)
    leak_yr = np.full(n, np.nan)

    for i in range(n):
        m5 = (t <= t[i]) & (t > t[i] - np.timedelta64(1826, "D"))

        # Causal Trimmed-5Y ROE floor
        roes = []
        if np.isfinite(roe_raw[i]):
            roes.append(float(roe_raw[i]))
        t_anchor = t[i]
        for _step in range(4):
            j_prev = int(np.searchsorted(t, t_anchor - np.timedelta64(330, "D"), side="right")) - 1
            if j_prev < 0:
                break
            gap_d = int((t_anchor - t[j_prev]) / np.timedelta64(1, "D"))
            if gap_d > 460:
                break
            if np.isfinite(roe_raw[j_prev]):
                roes.append(float(roe_raw[j_prev]))
            t_anchor = t[j_prev]
        if len(roes) >= 4:
            o["roe_trim_min5y"][i] = sorted(roes)[1]
        elif len(roes) == 3:
            o["roe_trim_min5y"][i] = min(roes)
        elif np.isfinite(roe_min5_bq[i]):
            o["roe_trim_min5y"][i] = float(roe_min5_bq[i])

        # 1Y pair for split-adjusted lam_cs & dil_pit (NO Close cash-dividend subtraction!)
        j = int(np.searchsorted(t, t[i] - np.timedelta64(330, "D"), side="right")) - 1
        if j >= 0:
            dt_days = int((t[i] - t[j]) / np.timedelta64(1, "D"))
            if 330 <= dt_days <= 460 and np.isfinite(N[i]) and np.isfinite(N[j]) and N[i] > 0 and N[j] > 0:
                ln_n_ratio = float(np.log(N[i] / N[j]))
                m_split, recent_iss_db = m_split_between(msplit_by_tk, tk, int(t_ns[j]), int(t_ns[i]))
                if m_split > 1.0 and recent_iss_db and abs(ln_n_ratio) <= 0.02:
                    # Known ~7-week AIS lag: N[i] not yet updated post-exright
                    ds_split_adj = ln_n_ratio
                else:
                    ds_split_adj = ln_n_ratio - float(np.log(m_split))
                if np.isfinite(ds_split_adj):
                    ds_yr[i] = ds_split_adj
                    if abs(ds_split_adj) <= 0.05 and np.isfinite(np_ttm[i]) and np.isfinite(E[i]) and np.isfinite(E[j]):
                        raw_lk = (np_ttm[i] - div_cash[i] - (E[i] - E[j])) / max(abs(np_ttm[i]), 1.0)
                        leak_yr[i] = float(np.clip(raw_lk, 0.0, 0.35))

        # 3Y lookback (~1060-1250d) for Rev_CAGR_3Y & E_3Y_CAGR
        j3 = int(np.searchsorted(t, t[i] - np.timedelta64(1060, "D"), side="right")) - 1
        if j3 >= 0 and (t[i] - t[j3]) < np.timedelta64(1250, "D"):
            o["E_3y"][i] = E[j3]
            if np.isfinite(E[i]) and np.isfinite(E[j3]) and E[i] > 0 and E[j3] > 0:
                o["e_3y_cagr"][i] = float((E[i] / E[j3]) ** (1.0 / 3.0) - 1.0)
            if np.isfinite(rev_ttm[i]) and np.isfinite(rev_ttm[j3]) and rev_ttm[i] > 0 and rev_ttm[j3] > 0:
                o["rev_cagr_3y"][i] = float((rev_ttm[i] / rev_ttm[j3]) ** (1.0 / 3.0) - 1.0)

        lk5 = leak_yr[m5]
        lk5 = lk5[np.isfinite(lk5)]
        if len(lk5):
            o["lam_cs"][i] = float(np.median(lk5))

        ds5 = ds_yr[m5]
        ds5 = ds5[np.isfinite(ds5)]
        if len(ds5):
            o["dil_pit"][i] = float(np.clip(np.mean(np.maximum(ds5, 0.0)), 0.0, 0.30))

    for kk, v in o.items():
        g[kk] = v
    return g

# [src p2_build_panel_v2.py:577-616]
def compute_3y_osh_dilution(
    pan: pd.DataFrame,
    msplit_by_tk: dict[str, tuple[np.ndarray, np.ndarray, np.ndarray]],
    ref_pan: pd.DataFrame | None = None,
) -> np.ndarray:
    """Compute causal 3Y non-split share growth dil_osh_3y = clip(expm1(ds_osh_adj), 0, 5.0),
    where ds_osh_adj = ln(N_pit[t] / N_pit[t-36]) - ln(M_split(ticker, t-36, t]).
    Reusable by p6_export_shadow_v2.py via `ref_pan=panel_p2_v2`.
    """
    src_ref = pan if ref_pan is None else ref_pan
    ref_t_ns = to_i64(src_ref["time"])
    ref_tks = src_ref["ticker"].to_numpy()
    ref_yms = src_ref["ym"].astype(str).to_numpy()
    ref_npit = pd.to_numeric(src_ref["N_pit"], errors="coerce").to_numpy(dtype=float)

    n_map: dict[tuple[str, str], tuple[float, int]] = {}
    for i in range(len(src_ref)):
        n_map[(str(ref_tks[i]), ref_yms[i])] = (float(ref_npit[i]), int(ref_t_ns[i]))

    ym_36_back = (pd.PeriodIndex(pan["ym"].astype(str), freq="M") - 36).astype(str)
    p_tks = pan["ticker"].to_numpy()
    p_npit = pd.to_numeric(pan["N_pit"], errors="coerce").to_numpy(dtype=float)
    p_t_ns = to_i64(pan["time"])
    out = np.full(len(pan), np.nan, dtype=float)

    for i in range(len(pan)):
        tk = str(p_tks[i])
        n_cur = p_npit[i]
        if not (np.isfinite(n_cur) and n_cur > 0):
            continue
        prev = n_map.get((tk, str(ym_36_back[i])))
        if prev is None:
            continue
        n_prev, t_prev_ns = prev
        if not (np.isfinite(n_prev) and n_prev > 0):
            continue
        m_split, _ = m_split_between(msplit_by_tk, tk, t_prev_ns, int(p_t_ns[i]))
        ds_osh_adj = float(np.log(n_cur / n_prev) - np.log(m_split))
        out[i] = float(np.clip(np.expm1(ds_osh_adj), 0.0, 5.0))
    return out

# [src p2_build_panel_v2.py:619-631]
def compute_8q_cv(arr: np.ndarray) -> np.ndarray:
    """Compute CV across 8 quarters (require >= 6 finite; assign worst penalty 10.0 if mean <= 0)."""
    cnt = np.sum(np.isfinite(arr), axis=1)
    out = np.full(len(arr), np.nan, dtype=float)
    ok = cnt >= 6
    if not ok.any():
        return out
    sub = arr[ok]
    mu = np.nanmean(sub, axis=1)
    sd = np.nanstd(sub, axis=1, ddof=1)
    cv = np.where(mu > 0, np.minimum(sd / np.where(mu > 0, mu, 1.0), 10.0), 10.0)
    out[ok] = cv
    return out

# [src p2_build_panel_v2.py:634-675]
def _build_oshares_live_cache_for_ticker(
    tk: str,
    fin_raw: pd.DataFrame,
    ca_df: pd.DataFrame,
) -> tuple[list[dict], list[dict]]:
    """Build local offline _cache=(quarters, corp) for oshares_live.oshares_at()."""
    qs_df = fin_raw[(fin_raw["ticker"] == tk) & (fin_raw["OShares"] > 0)].sort_values("time")
    quarters = [
        {
            "ticker": tk,
            "time": pd.Timestamp(r.time).strftime("%Y-%m-%d"),
            "OShares": float(r.OShares),
        }
        for r in qs_df.itertuples(index=False)
        if pd.notna(r.time)
    ]

    ca_tk = ca_df[
        (ca_df["ticker"] == tk)
        & (ca_df["event_status"] == "executed")
        & (ca_df["event_code"].isin(["ISS", "AIS"]))
    ].copy()
    corp = []
    for r in ca_tk.itertuples(index=False):
        ex_s = pd.Timestamp(r.exright_date).strftime("%Y-%m-%d") if pd.notna(r.exright_date) else None
        ef_s = pd.Timestamp(r.effective_date).strftime("%Y-%m-%d") if pd.notna(r.effective_date) else None
        ls_s = pd.Timestamp(r.listing_date).strftime("%Y-%m-%d") if pd.notna(r.listing_date) else None
        corp.append({
            "ticker": tk,
            "event_code": str(r.event_code),
            "exright_date": ex_s,
            "effective_date": ef_s,
            "listing_date": ls_s,
            "exercise_ratio": None if pd.isna(r.exercise_ratio) else float(r.exercise_ratio),
            "issue_volumn": None if pd.isna(r.issue_volumn) else float(r.issue_volumn),
            "issue_method_name_vi": None if pd.isna(r.issue_method_name_vi) else str(r.issue_method_name_vi),
            "shares_delta": None if pd.isna(r.shares_delta) else float(r.shares_delta),
            "shares_total_after": None if pd.isna(r.shares_total_after) else float(r.shares_total_after),
            "title": str(getattr(r, "issue_method_code", "") or ""),
        })
    corp.sort(key=lambda c: c.get("exright_date") or c.get("effective_date") or "")
    return quarters, corp

# [src p2_build_panel_v2.py:678-888]
def compute_ca_dilution_3y(
    pan: pd.DataFrame,
    ca_df: pd.DataFrame,
    os_pit: pd.DataFrame,
    f_n_pit: pd.DataFrame,
    fin_raw: pd.DataFrame | None = None,
    allow_live_asof_fallback: bool = False,
) -> tuple[np.ndarray, np.ndarray, dict]:
    """Compute causal 3Y cash-raise dilution from ca_snapshot_v2 + Part A3 resolution chain:
      1. exercise_ratio > 0 -> ratio
      2. issue_volumn < 0 -> 0.0 (non_dilutive_reduction, NO unknown flag)
      3. issue_volumn == 0 & (total_value is None or <= 0) -> 0.0 (zero_stub)
      4. issue_volumn > 0 -> causal N_pit_pre (< exright_date):
         (i) fiinprox_oshares_pit
         (ii) f_n_pit
         (iii) corporate_action AIS (effective_date < exright_date, shares_total_after > 0)
         (iv) causal post-listing pre-IPO backout (exright_date < first_known <= eval_time,
              first_known_N > issue_volumn -> N_pit_pre = first_known_N - issue_volumn)
         (v) post-2026-09-25: oshares_live.oshares_at(tk, exright_date - 1d, live=False)
             (and only if allow_live_asof_fallback=True in shadow live script, fallback at asof).
    """
    iss = ca_df[ca_df["event_code"] == "ISS"].copy()
    iss["ex_dt"] = to_ns(iss["exright_date"])
    iss = iss[iss["ex_dt"].notna()].copy()

    keep_mask = []
    for _, row in iss.iterrows():
        r = row.to_dict()
        keep_mask.append((not crl.is_dead(r)) and (crl.severity(r) == "WARN") and (r.get("issue_status_code") == "D"))
    iss = iss[np.array(keep_mask, dtype=bool)].sort_values(["ticker", "ex_dt"], kind="mergesort").reset_index(drop=True)
    iss["ex_ns"] = to_i64(iss["ex_dt"])

    os_tmp = os_pit.sort_values(["ticker", "osh_date"], kind="mergesort").copy()
    os_tmp["osh_ns"] = to_i64(os_tmp["osh_date"])
    osh_by_tk = {
        tk: (g["osh_ns"].to_numpy(dtype=np.int64), g["osh_pit"].to_numpy(dtype=float))
        for tk, g in os_tmp.groupby("ticker", sort=False)
    }

    fn_tmp = f_n_pit.sort_values(["ticker", "known"], kind="mergesort").copy()
    fn_tmp["known_ns"] = to_i64(fn_tmp["known"])
    fn_by_tk = {
        tk: (g["known_ns"].to_numpy(dtype=np.int64), g["N"].to_numpy(dtype=float))
        for tk, g in fn_tmp.groupby("ticker", sort=False)
    }
    first_known_by_tk = {
        tk: (int(dts[0]), float(vals[0]))
        for tk, (dts, vals) in fn_by_tk.items()
        if len(dts) > 0 and np.isfinite(vals[0]) and vals[0] > 0
    }

    ais_tmp = ca_df[ca_df["event_code"] == "AIS"].copy()
    ais_tmp["eff_dt"] = to_ns(ais_tmp["effective_date"])
    ais_tmp["sta"] = pd.to_numeric(ais_tmp["shares_total_after"], errors="coerce")
    ais_tmp = ais_tmp[ais_tmp["eff_dt"].notna() & (ais_tmp["sta"] > 0)].sort_values(["ticker", "eff_dt"], kind="mergesort")
    ais_tmp["eff_ns"] = to_i64(ais_tmp["eff_dt"])
    ais_by_tk = {
        tk: (g["eff_ns"].to_numpy(dtype=np.int64), g["sta"].to_numpy(dtype=float))
        for tk, g in ais_tmp.groupby("ticker", sort=False)
    }

    post_sep25_ns = int(pd.Timestamp("2026-09-25").as_unit("ns").value)
    oshares_cache_memo: dict[str, tuple[list[dict], list[dict]]] = {}

    ev_de = np.full(len(iss), np.nan, dtype=float)
    ev_src = np.empty(len(iss), dtype=object)
    # For causal pre-IPO backout evaluated at eval_time: (first_known_ns, first_known_N, vol)
    ev_backout_meta: list[tuple[int, float, float] | None] = [None] * len(iss)

    for idx, r in enumerate(iss.itertuples(index=False)):
        tk = str(r.ticker)
        ratio = float(r.exercise_ratio) if (pd.notna(r.exercise_ratio) and float(r.exercise_ratio) > 0) else np.nan
        if np.isfinite(ratio):
            ev_de[idx] = min(ratio, 10.0)
            ev_src[idx] = "ratio"
            continue

        has_vol = pd.notna(r.issue_volumn)
        vol_raw = float(r.issue_volumn) if has_vol else np.nan
        if has_vol and vol_raw < 0.0:
            ev_de[idx] = 0.0
            ev_src[idx] = "non_dilutive_reduction"
            continue

        tot_val = float(r.total_value) if pd.notna(r.total_value) else np.nan
        if has_vol and vol_raw == 0.0 and ((not np.isfinite(tot_val)) or tot_val <= 0.0):
            ev_de[idx] = 0.0
            ev_src[idx] = "zero_stub"
            continue

        if not (has_vol and vol_raw > 0.0):
            ev_src[idx] = "unresolved"
            continue

        ex_t = int(r.ex_ns)
        n_pre = np.nan
        src_lbl = "unresolved"

        # (i) fiinprox_oshares_pit (osh_date < exright_date)
        if tk in osh_by_tk:
            dts, vals = osh_by_tk[tk]
            pos = int(np.searchsorted(dts, ex_t, side="left")) - 1
            if pos >= 0 and np.isfinite(vals[pos]) and vals[pos] > 0:
                n_pre = float(vals[pos])
                src_lbl = "fiinprox_pit"

        # (ii) f_n_pit (known < exright_date)
        if (not np.isfinite(n_pre)) and (tk in fn_by_tk):
            dts, vals = fn_by_tk[tk]
            pos = int(np.searchsorted(dts, ex_t, side="left")) - 1
            if pos >= 0 and np.isfinite(vals[pos]) and vals[pos] > 0:
                n_pre = float(vals[pos])
                src_lbl = "N_pit_fallback"

        # (iii) AIS (effective_date < exright_date)
        if (not np.isfinite(n_pre)) and (tk in ais_by_tk):
            dts, vals = ais_by_tk[tk]
            pos = int(np.searchsorted(dts, ex_t, side="left")) - 1
            if pos >= 0 and np.isfinite(vals[pos]) and vals[pos] > 0:
                n_pre = float(vals[pos])
                src_lbl = "ais_pit"

        # (v) post-2026-09-25: causal oshares_live.oshares_at(..., live=False)
        if (not np.isfinite(n_pre)) and (ex_t > post_sep25_ns) and (fin_raw is not None):
            if tk not in oshares_cache_memo:
                oshares_cache_memo[tk] = _build_oshares_live_cache_for_ticker(tk, fin_raw, ca_df)
            ex_prev_day = (pd.Timestamp(r.ex_dt) - pd.Timedelta(days=1)).strftime("%Y-%m-%d")
            res = oshares_live.oshares_at([tk], ex_prev_day, _cache=oshares_cache_memo[tk], live=False).get(tk, {})
            val = res.get("value")
            if val is not None and float(val) > 0:
                n_pre = float(val)
                src_lbl = "oshares_live_pit"
            elif allow_live_asof_fallback:
                # Only allowed in live shadow script at asof when causal oshares_live returned None
                qs_tk = oshares_cache_memo[tk][0]
                if qs_tk:
                    n_pre = float(qs_tk[-1]["OShares"])
                    src_lbl = "oshares_shadow_asof_fallback"

        if np.isfinite(n_pre) and n_pre > 0:
            ev_de[idx] = min(vol_raw / n_pre, 10.0)
            ev_src[idx] = src_lbl
            continue

        # (iv) causal pre-IPO backout candidate (checked against eval_time in panel loop)
        fk = first_known_by_tk.get(tk)
        if fk is not None:
            fk_ns, fk_n = fk
            if ex_t < fk_ns and fk_n > vol_raw:
                ev_backout_meta[idx] = (fk_ns, fk_n, vol_raw)
                src_lbl = "pre_ipo_backout_candidate"

        ev_src[idx] = src_lbl

    iss["d_e"] = ev_de
    iss["d_src"] = ev_src
    iss["_idx"] = np.arange(len(iss), dtype=np.int64)

    iss_by_tk = {
        tk: (
            g["ex_ns"].to_numpy(dtype=np.int64),
            g["d_e"].to_numpy(dtype=float),
            g["_idx"].to_numpy(dtype=np.int64),
        )
        for tk, g in iss.groupby("ticker", sort=False)
    }

    dil_ca = np.zeros(len(pan), dtype=float)
    unk_cnt = np.zeros(len(pan), dtype=np.int32)
    pan_tks = pan["ticker"].to_numpy()
    pan_tms = to_i64(pan["time"])
    win_ns = 1095 * DAY_NS
    backout_resolved_rows = 0

    for i in range(len(pan)):
        tk = str(pan_tks[i])
        evs = iss_by_tk.get(tk)
        if evs is None:
            continue
        ex_arr, de_arr, idx_arr = evs
        t_hi = int(pan_tms[i])
        t_lo = t_hi - win_ns
        j0 = int(np.searchsorted(ex_arr, t_lo, side="right"))
        j1 = int(np.searchsorted(ex_arr, t_hi, side="right"))
        if j1 <= j0:
            continue
        prod = 1.0
        unk = 0
        for pos_k in range(j0, j1):
            d = de_arr[pos_k]
            if np.isfinite(d) and d >= 0.0:
                prod *= (1.0 + d)
            else:
                meta = ev_backout_meta[int(idx_arr[pos_k])]
                if meta is not None and meta[0] <= t_hi:
                    fk_ns, fk_n, vol_raw = meta
                    n_pre_bo = fk_n - vol_raw
                    if n_pre_bo > 0:
                        d_bo = min(vol_raw / n_pre_bo, 10.0)
                        prod *= (1.0 + d_bo)
                        backout_resolved_rows += 1
                    else:
                        unk += 1
                else:
                    unk += 1
        dil_ca[i] = prod - 1.0
        unk_cnt[i] = unk

    src_counts = {str(k): int(v) for k, v in iss["d_src"].value_counts().items()}
    src_counts["pre_ipo_backout_resolved_panel_rows"] = int(backout_resolved_rows)
    return dil_ca, unk_cnt, src_counts

# [src p2_build_panel_v2.py:891-1026]
def compute_insider_features(pan: pd.DataFrame, insider_path: str | Path) -> pd.DataFrame:
    """Compute strictly causal 90-day (t - 90d, t] insider transaction features on `pan`.

    - t < 2026-08-17: uses `source == 'hist'`
    - t >= 2026-08-17: uses `source == 'snapshot'` at MAX(snapshot_date) <= t
    - Drops ESOP buy clusters (>= 5 distinct trader_person_id buyers on (source, snapshot_date, ticker, public_date))
    - Exports: ins_buy_osh_90d, ins_sell_osh_90d, ins_net_osh_90d, ins_nbuy_90d, ins_nsell_90d,
      ins_activity_flag, INSIDER_REVERSAL_FLAG.
    """
    ins = pd.read_parquet(insider_path)
    ins = ins[
        ins["event_code"].isin(["DDIND", "DDRP"])
        & ins["action_code"].isin(["B", "S"])
        & ins["share_acquire"].notna()
        & (ins["share_acquire"].abs() > 0)
    ].copy()
    ins["public_date"] = to_ns(ins["public_date"])
    ins["snapshot_date"] = to_ns(ins["snapshot_date"])
    ins = ins[ins["public_date"].notna()].copy()
    ins["qty"] = np.where(
        ins["action_code"] == "S",
        -ins["share_acquire"].abs().astype(float),
        ins["share_acquire"].abs().astype(float),
    )

    # Drop ESOP clusters (>= 5 distinct trader_person_id buyers on same (source, snapshot_date, ticker, public_date))
    buys = ins[ins["qty"] > 0].copy()
    buys["_snap_key"] = buys["snapshot_date"].fillna(pd.Timestamp("1970-01-01"))
    esop_grp = (
        buys.groupby(["source", "_snap_key", "ticker", "public_date"], sort=False)["trader_person_id"]
        .nunique()
        .reset_index(name="n_buyers")
    )
    esop_keys = esop_grp[esop_grp["n_buyers"] >= 5][["source", "_snap_key", "ticker", "public_date"]]
    if len(esop_keys):
        ins["_snap_key"] = ins["snapshot_date"].fillna(pd.Timestamp("1970-01-01"))
        esop_keys["_drop"] = True
        ins = ins.merge(esop_keys, on=["source", "_snap_key", "ticker", "public_date"], how="left")
        ins = ins[~((ins["qty"] > 0) & ins["_drop"].fillna(False))].drop(columns=["_snap_key", "_drop"])

    ins["pub_ns"] = to_i64(ins["public_date"])
    hist_ins = ins[ins["source"] == "hist"].sort_values(["ticker", "pub_ns"], kind="mergesort")
    snap_ins = ins[ins["source"] == "snapshot"].copy()
    snap_ins["snap_ns"] = to_i64(snap_ins["snapshot_date"])

    hist_by_tk = {
        tk: (
            g["pub_ns"].to_numpy(dtype=np.int64),
            g["qty"].to_numpy(dtype=float),
            g["trader_person_id"].to_numpy(),
        )
        for tk, g in hist_ins.groupby("ticker", sort=False)
    }

    snap_dates_ns = np.sort(snap_ins["snap_ns"].unique())
    snap_by_date_tk: dict[int, dict[str, tuple[np.ndarray, np.ndarray, np.ndarray]]] = {}
    for sd_ns, sg in snap_ins.groupby("snap_ns", sort=False):
        sg_s = sg.sort_values(["ticker", "pub_ns"], kind="mergesort")
        snap_by_date_tk[int(sd_ns)] = {
            tk: (
                g["pub_ns"].to_numpy(dtype=np.int64),
                g["qty"].to_numpy(dtype=float),
                g["trader_person_id"].to_numpy(),
            )
            for tk, g in sg_s.groupby("ticker", sort=False)
        }

    snap_cutoff_ns = int(pd.Timestamp("2026-08-17").as_unit("ns").value)
    win_90_ns = 90 * DAY_NS

    n = len(pan)
    buy_sh = np.zeros(n, dtype=float)
    sell_sh = np.zeros(n, dtype=float)
    nbuy = np.zeros(n, dtype=np.int32)
    nsell = np.zeros(n, dtype=np.int32)

    tks = pan["ticker"].to_numpy()
    t_ns_arr = to_i64(pan["time"])
    npit_arr = pd.to_numeric(pan["N_pit"], errors="coerce").to_numpy(dtype=float)

    for i in range(n):
        tk = str(tks[i])
        t_hi = int(t_ns_arr[i])
        t_lo = t_hi - win_90_ns

        if t_hi >= snap_cutoff_ns and len(snap_dates_ns) > 0:
            s_idx = int(np.searchsorted(snap_dates_ns, t_hi, side="right")) - 1
            if s_idx < 0:
                continue
            sd_ns = int(snap_dates_ns[s_idx])
            evs = snap_by_date_tk.get(sd_ns, {}).get(tk)
        else:
            evs = hist_by_tk.get(tk)

        if evs is None:
            continue
        p_arr, q_arr, pid_arr = evs
        j0 = int(np.searchsorted(p_arr, t_lo, side="right"))
        j1 = int(np.searchsorted(p_arr, t_hi, side="right"))
        if j1 <= j0:
            continue

        qs = q_arr[j0:j1]
        pids = pid_arr[j0:j1]
        b_mask = qs > 0
        s_mask = qs < 0
        if b_mask.any():
            buy_sh[i] = float(np.sum(qs[b_mask]))
            b_pids = pids[b_mask]
            nbuy[i] = len({p for p in b_pids if pd.notna(p)})
        if s_mask.any():
            sell_sh[i] = float(np.sum(-qs[s_mask]))
            s_pids = pids[s_mask]
            nsell[i] = len({p for p in s_pids if pd.notna(p)})

    valid_n = np.isfinite(npit_arr) & (npit_arr > 0)
    ins_buy_osh = np.where(valid_n, buy_sh / np.where(valid_n, npit_arr, 1.0), 0.0)
    ins_sell_osh = np.where(valid_n, sell_sh / np.where(valid_n, npit_arr, 1.0), 0.0)
    ins_net_osh = ins_buy_osh - ins_sell_osh
    ins_act = (ins_buy_osh >= 0.002) | (ins_sell_osh >= 0.002)

    rev_flag = np.full(n, "NONE", dtype=object)
    bull_m = (nbuy > nsell) & (ins_net_osh >= 0.002)
    bear_m = (nsell > nbuy) & (ins_sell_osh >= 0.010)
    rev_flag[bull_m] = "INSIDER_BULL_REV"
    rev_flag[bear_m] = "INSIDER_BEAR_WATCH"

    out = pan.copy()
    out["ins_buy_osh_90d"] = ins_buy_osh
    out["ins_sell_osh_90d"] = ins_sell_osh
    out["ins_net_osh_90d"] = ins_net_osh
    out["ins_nbuy_90d"] = nbuy
    out["ins_nsell_90d"] = nsell
    out["ins_activity_flag"] = ins_act
    out["INSIDER_REVERSAL_FLAG"] = rev_flag
    return out
