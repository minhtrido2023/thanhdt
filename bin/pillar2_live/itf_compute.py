"""itf_compute — 5-axis ITF (L1+L2) + archetype, port verbatim từ p1_itf_features.py."""
# -*- coding: utf-8 -*-
# AUTO-PORT (verbatim) — KHÔNG sửa tay phần thân; sinh lại bằng tools/gen_port.py nếu nguồn đổi.
# Nguồn nghiên cứu (READ-ONLY, khoá hash): mike/agents/Taylor/research/pillar2_v2_itf_20261202/
# Chỉ giữ hàm INFERENCE trong closure AST của export_shadow_v21.main(); khối backtest/eval bỏ.
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

# Ngoại lệ verbatim DUY NHẤT: đường VNINDEX.csv hardcode trong _build_vni_weekly → biến module,
# run_shadow_v22.set_root() đặt lại khi chạy trên fixture.
VNINDEX_CSV = "/home/trido/thanhdt/WorkingClaude/data/VNINDEX.csv"
# ---- PORT VERBATIM từ p1_itf_features.py sha256=3a082fa4e52c5462eea218c1c249903c57fa5bff85b1fb44451b92e7afbb8d2c
# ---- khối nguồn (dòng): 25-25, 26-26, 36-46, 48-88, 91-105, 108-113, 116-138, 141-178, 181-188, 191-197, 200-218, 221-237, 240-256, 259-313, 316-358, 361-885, 888-1113, 1116-1196

# [src p1_itf_features.py:25-25]
NS = "datetime64[ns]"

# [src p1_itf_features.py:26-26]
DAY_NS = np.int64(86400 * 10**9)

# [src p1_itf_features.py:36-46]
DEFAULT_ARCHETYPE_CUTOFFS: dict[str, float] = {
    "liq_friction_min": 75.0,
    "pct_zero_ret_min": 0.25,
    "tv_1m_max": 1.0e9,
    "herd_manip_min": 70.0,
    "retail_flow_max": 50.0,
    "inst_flow_min": 60.0,
    "inst_herd_max": 60.0,
    "inst_liq_max": 60.0,
    "macro_sync_min": 65.0,
}

# [src p1_itf_features.py:48-88]
RAW_ITF_COLS = [
    # Axis 1
    "neg_cv_log_tv",
    "avg_ticket_vnd",
    "foreign_footprint",
    "deal_share",
    "prop_footprint",
    # Axis 2
    "vol_burst_freq",
    "max5_252d",
    "downside_skew",
    "exact_limit_lock_freq",
    "unmatched_queue_intensity",
    "atc_paint_bias",
    "whale_retail_asym",
    # Axis 3
    "vr_5",
    "vr_20",
    "ac1_5d",
    "ac1_20d",
    "recov_prob_dd15",
    # Axis 4
    "market_r2_w",
    "downside_beta_w",
    "upside_beta_w",
    "idio_vol_clean_w",
    # Axis 5
    "pct_zero_ret_252d",
    "amihud_illiq_252d",
    "neg_tv_1m_p50",
    "tv_1m_p50_eff",
    # Strategy S2/S3 helpers
    "dd_60d",
    "ret_6m_ex1m",
    # Layer availability diagnostics
    "l1_cnt_252",
    "l2_cnt_400d",
    "prop_cnt_400d",
    "itf_l2_avail",
    "itf_prop_avail",
]

# [src p1_itf_features.py:91-105]
def to_ns(s: pd.Series | pd.DatetimeIndex | pd.Timestamp | str) -> pd.Series | pd.Timestamp:
    """Normalize timestamps to timezone-naive datetime64[ns] without TZ env dependence."""
    if isinstance(s, (pd.Timestamp, str, np.datetime64)):
        ts = pd.Timestamp(s)
        if ts.tzinfo is not None:
            ts = ts.tz_convert("UTC").tz_localize(None)
        return ts.as_unit("ns")
    dt = pd.to_datetime(s, errors="coerce")
    if isinstance(dt, pd.DatetimeIndex):
        if dt.tz is not None:
            dt = dt.tz_convert("UTC").tz_localize(None)
        return dt.astype(NS)
    if isinstance(dt.dtype, pd.DatetimeTZDtype):
        dt = dt.dt.tz_convert("UTC").dt.tz_localize(None)
    return dt.astype(NS)

# [src p1_itf_features.py:108-113]
def to_i64(s: pd.Series | pd.DatetimeIndex) -> np.ndarray:
    """Convert datetime series/index to int64 nanoseconds."""
    ns = to_ns(s)
    if isinstance(ns, pd.DatetimeIndex):
        return ns.asi8
    return ns.to_numpy(dtype="datetime64[ns]").astype(np.int64)

# [src p1_itf_features.py:116-138]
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

# [src p1_itf_features.py:141-178]
def cross_section_norm(
    vals: np.ndarray,
    ref_mask: np.ndarray,
    use_minmax_if_lt5: bool = False,
) -> np.ndarray:
    """Normalize `vals` cross-sectionally: exact pct_rank on `ref_mask` (in_universe),
    and empirical rank mapping against `ref_mask` for non-reference rows (when ref has >= 3 obs,
    else pooled across all finite rows).
    """
    v = np.asarray(vals, dtype=float)
    ref_b = np.asarray(ref_mask, dtype=bool)
    ref_ok = ref_b & np.isfinite(v)
    n_ref = int(ref_ok.sum())
    if n_ref < 3:
        return pct_rank_series(v, use_minmax_if_lt5=use_minmax_if_lt5)

    out = np.full(len(v), np.nan, dtype=float)
    ref_vals = v[ref_ok]
    ref_norm = pct_rank_series(ref_vals, use_minmax_if_lt5=use_minmax_if_lt5)
    out[ref_ok] = ref_norm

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

# [src p1_itf_features.py:181-188]
def _mean_present_cols(mat_list: list[np.ndarray]) -> np.ndarray:
    arr = np.column_stack(mat_list)
    cnt = np.sum(np.isfinite(arr), axis=1)
    out = np.full(arr.shape[0], np.nan, dtype=float)
    ok = cnt > 0
    if ok.any():
        out[ok] = np.nanmean(arr[ok], axis=1)
    return out

# [src p1_itf_features.py:191-197]
def _split_ticker_slices(df: pd.DataFrame) -> dict[str, tuple[int, int]]:
    """Return {ticker: (start, end)} on a DataFrame sorted by ['ticker', 'time']."""
    if len(df) == 0:
        return {}
    tks = df["ticker"].astype(str).to_numpy()
    uniq_tks, starts, counts = np.unique(tks, return_index=True, return_counts=True)
    return {str(tk): (int(st), int(st + cnt)) for tk, st, cnt in zip(uniq_tks, starts, counts)}

# [src p1_itf_features.py:200-218]
def _fast_wfri_returns(tm_ns: np.ndarray, cl: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Compute W-FRI weekly simple returns bit-for-bit equivalent to resample('W-FRI').last().pct_change(fill_method=None).dropna()."""
    if len(tm_ns) < 2:
        return np.array([], dtype=np.int64), np.array([], dtype=float)
    d = tm_ns // DAY_NS
    fri_d = d + (1 - d) % 7
    keep = np.empty(len(fri_d), dtype=bool)
    keep[:-1] = fri_d[:-1] != fri_d[1:]
    keep[-1] = True
    f_u = fri_d[keep]
    c_u = cl[keep]
    if len(f_u) < 2:
        return np.array([], dtype=np.int64), np.array([], dtype=float)
    ok = ((f_u[1:] - f_u[:-1]) == 7) & np.isfinite(c_u[1:]) & np.isfinite(c_u[:-1]) & (c_u[:-1] > 0.0)
    if not ok.any():
        return np.array([], dtype=np.int64), np.array([], dtype=float)
    w_ns = f_u[1:][ok] * DAY_NS
    w_ret = c_u[1:][ok] / c_u[:-1][ok] - 1.0
    return w_ns, w_ret

# [src p1_itf_features.py:221-237]
def _safe_corr(x: np.ndarray, y: np.ndarray, min_periods: int) -> float:
    m = np.isfinite(x) & np.isfinite(y)
    n = int(m.sum())
    if n < min_periods:
        return np.nan
    xv = x[m]
    yv = y[m]
    inv_n = 1.0 / float(n)
    mx = float(np.add.reduce(xv)) * inv_n
    my = float(np.add.reduce(yv)) * inv_n
    dx = xv - mx
    dy = yv - my
    sxx = float(np.dot(dx, dx))
    syy = float(np.dot(dy, dy))
    if sxx <= 1e-16 or syy <= 1e-16:
        return np.nan
    return float(np.clip(np.dot(dx, dy) / np.sqrt(sxx * syy), -1.0, 1.0))

# [src p1_itf_features.py:240-256]
def _sample_skew(x: np.ndarray) -> float:
    """Unbiased sample skewness (matching pandas Series.skew()), 0.0 when constant."""
    n = len(x)
    if n < 3:
        return np.nan
    mu = float(np.add.reduce(x)) / float(n)
    d = x - mu
    m2 = float(np.dot(d, d))
    if m2 <= 1e-24:
        return 0.0
    m3 = float(np.add.reduce(d * d * d))
    s3 = (m2 / n) ** 1.5
    if s3 <= 1e-24:
        return 0.0
    g1 = (m3 / n) / s3
    adj = np.sqrt(n * (n - 1.0)) / (n - 2.0)
    return float(adj * g1)

# [src p1_itf_features.py:259-313]
def _weekly_ols_metrics(rs: np.ndarray, rm: np.ndarray) -> tuple[float, float, float, float]:
    """Compute (market_r2_w, downside_beta_w, upside_beta_w, idio_vol_clean_w) on >= 26 paired weeks."""
    m = np.isfinite(rs) & np.isfinite(rm)
    n = int(m.sum())
    if n < 26:
        return np.nan, np.nan, np.nan, np.nan
    yv = rs[m]
    xv = rm[m]
    inv_n = 1.0 / float(n)
    mx = float(np.add.reduce(xv)) * inv_n
    my = float(np.add.reduce(yv)) * inv_n
    dx = xv - mx
    dy = yv - my
    sxx = float(np.dot(dx, dx))
    syy = float(np.dot(dy, dy))
    sxy = float(np.dot(dx, dy))

    if sxx > 1e-16:
        beta = sxy / sxx
        sse = max(syy - beta * sxy, 0.0)
        r2 = float(np.clip((sxy * sxy) / (sxx * syy), 0.0, 1.0)) if syy > 1e-16 else 0.0
    else:
        sse = max(syy, 0.0)
        r2 = np.nan
    idio = float(np.sqrt(sse / float(n - 2)))

    # Downside beta (min 10 down weeks)
    dm = xv < 0.0
    nd = int(dm.sum())
    dbeta = np.nan
    if nd >= 10:
        xd = xv[dm]
        yd = yv[dm]
        inv_nd = 1.0 / float(nd)
        dxd = xd - float(np.add.reduce(xd)) * inv_nd
        sxx_d = float(np.dot(dxd, dxd))
        if sxx_d > 1e-16:
            dyd = yd - float(np.add.reduce(yd)) * inv_nd
            dbeta = float(np.dot(dxd, dyd) / sxx_d)

    # Upside beta (min 10 up weeks)
    um = xv > 0.0
    nu = int(um.sum())
    ubeta = np.nan
    if nu >= 10:
        xu = xv[um]
        yu = yv[um]
        inv_nu = 1.0 / float(nu)
        dxu = xu - float(np.add.reduce(xu)) * inv_nu
        sxx_u = float(np.dot(dxu, dxu))
        if sxx_u > 1e-16:
            dyu = yu - float(np.add.reduce(yu)) * inv_nu
            ubeta = float(np.dot(dxu, dyu) / sxx_u)

    return r2, dbeta, ubeta, idio

# [src p1_itf_features.py:316-358]
def _build_vni_weekly(px_df: pd.DataFrame, asof_ts: pd.Timestamp | None) -> tuple[np.ndarray, np.ndarray]:
    """Build causal W-FRI VNINDEX weekly returns from px_df['VNINDEX'] (with pre-2013 VNINDEX.csv fallback)."""
    parts = []
    if "VNINDEX" in px_df.columns:
        sub = px_df.loc[px_df["VNINDEX"].notna() & (px_df["VNINDEX"] > 0), ["time", "VNINDEX"]]
        if len(sub) > 0:
            vni_px = (
                sub.groupby("time", sort=True)["VNINDEX"]
                .median()
                .reset_index()
                .rename(columns={"VNINDEX": "vni_close"})
            )
            parts.append(vni_px)

    vni_csv_path = Path(VNINDEX_CSV)
    if vni_csv_path.exists():
        min_t = parts[0]["time"].min() if parts else None
        if min_t is None or min_t > pd.Timestamp("2012-01-01"):
            vcsv = pd.read_csv(vni_csv_path, usecols=["time", "Close"])
            vcsv["time"] = to_ns(vcsv["time"])
            vcsv = vcsv[vcsv["Close"] > 0].rename(columns={"Close": "vni_close"})
            if asof_ts is not None:
                vcsv = vcsv[vcsv["time"] <= asof_ts]
            if min_t is not None:
                vcsv = vcsv[vcsv["time"] < min_t]
            if len(vcsv) > 0:
                parts.append(vcsv[["time", "vni_close"]])

    if not parts:
        return np.array([], dtype=np.int64), np.array([], dtype=float)

    vni = (
        pd.concat(parts, ignore_index=True)
        .sort_values("time", kind="mergesort")
        .drop_duplicates("time", keep="last")
        .reset_index(drop=True)
    )
    if asof_ts is not None:
        vni = vni[vni["time"] <= asof_ts]
    if len(vni) < 2:
        return np.array([], dtype=np.int64), np.array([], dtype=float)

    return _fast_wfri_returns(to_i64(vni["time"]), vni["vni_close"].to_numpy(dtype=float))

# [src p1_itf_features.py:361-885]
def compute_raw_itf_at_eval_dates(
    px_df: pd.DataFrame,
    eval_grid: pd.DataFrame,
    foreign_flow_path: str | Path,
    prop_flow_path: str | Path | None = None,
    asof: pd.Timestamp | None = None,
) -> pd.DataFrame:
    """Compute strictly causal Layer 1 & Layer 2 raw ITF metrics at eval_grid dates.

    Parameters
    ----------
    px_df : pd.DataFrame
        Daily prices with columns ['ticker', 'time', 'Close', 'Price', 'Volume', ...].
        May include 'Trading_Value', 'Trading_Value_1M_P50', 'VNINDEX'.
    eval_grid : pd.DataFrame
        Target evaluation points with columns ['ticker', 'time', 'ym', 'in_universe', ...].
    foreign_flow_path : str | Path
        Path to out/foreign_flow_v2.parquet.
    prop_flow_path : str | Path | None
        Optional path to out/prop_flow_v2.parquet (2019-01-02+).
    asof : pd.Timestamp | None
        Optional hard cutoff; enforces px_df['time'] <= asof and flow['time'] <= asof.

    Returns
    -------
    pd.DataFrame
        Copy of eval_grid with all raw ITF features attached on ['ticker', 'time'].
    """
    asof_ts = to_ns(asof) if asof is not None else None

    orig_index = eval_grid.index
    eg = eval_grid.reset_index(drop=True).copy()
    eg["ticker"] = eg["ticker"].astype(str)
    eg["time"] = to_ns(eg["time"])
    n_eval = len(eg)
    if n_eval == 0:
        for col in RAW_ITF_COLS:
            eg[col] = np.nan if col not in ("itf_l2_avail", "itf_prop_avail") else False
        eg.index = orig_index
        return eg

    eval_tks = eg["ticker"].to_numpy()
    eval_ns = to_i64(eg["time"])
    eval_tk_set = set(np.unique(eval_tks))

    # Group eval_grid row indices by ticker
    eval_idx_by_tk: dict[str, np.ndarray] = {}
    for tk, idxs in eg.groupby("ticker", sort=False).groups.items():
        eval_idx_by_tk[str(tk)] = np.asarray(list(idxs), dtype=np.int64)

    # Preallocate output arrays
    out: dict[str, np.ndarray] = {}
    for col in RAW_ITF_COLS:
        if col in ("itf_l2_avail", "itf_prop_avail"):
            out[col] = np.zeros(n_eval, dtype=bool)
        elif col in ("l1_cnt_252", "l2_cnt_400d", "prop_cnt_400d"):
            out[col] = np.zeros(n_eval, dtype=np.int32)
        else:
            out[col] = np.full(n_eval, np.nan, dtype=float)

    # ---------- 1. LAYER 1 (100% COVERAGE OHLCV + VNINDEX) ----------
    px_cols_want = [
        "ticker", "time", "Close", "Price", "Volume",
        "Trading_Value", "Trading_Value_1M_P50", "VNINDEX",
    ]
    px_cols_have = [c for c in px_cols_want if c in px_df.columns]
    px = px_df[px_cols_have].copy()
    px["ticker"] = px["ticker"].astype(str)
    px["time"] = to_ns(px["time"])
    if asof_ts is not None:
        px = px[px["time"] <= asof_ts]
    px = px[px["Close"].notna() & (px["Close"] > 0)].copy()
    px = (
        px.sort_values(["ticker", "time"], kind="mergesort")
        .drop_duplicates(["ticker", "time"], keep="last")
        .reset_index(drop=True)
    )

    vni_w_ns, vni_w_ret = _build_vni_weekly(px, asof_ts)
    vni_w_map = dict(zip(vni_w_ns.tolist(), vni_w_ret.tolist()))

    # Filter px to eval tickers AFTER building vni_daily (so VNINDEX uses full market)
    px = px[px["ticker"].isin(eval_tk_set)].reset_index(drop=True)

    # Effective daily Trading_Value
    vol_arr = pd.to_numeric(px["Volume"], errors="coerce").to_numpy(dtype=float)
    cl_arr = pd.to_numeric(px["Close"], errors="coerce").to_numpy(dtype=float)
    pr_arr = (
        pd.to_numeric(px["Price"], errors="coerce").to_numpy(dtype=float)
        if "Price" in px.columns
        else np.full(len(px), np.nan, dtype=float)
    )
    tv_raw = (
        pd.to_numeric(px["Trading_Value"], errors="coerce").to_numpy(dtype=float)
        if "Trading_Value" in px.columns
        else np.full(len(px), np.nan, dtype=float)
    )
    tv_d_all = np.where(
        np.isfinite(tv_raw) & (tv_raw > 0.0),
        tv_raw,
        np.where(
            np.isfinite(pr_arr) & (pr_arr > 0.0) & np.isfinite(vol_arr) & (vol_arr >= 0.0),
            pr_arr * vol_arr,
            np.where(
                np.isfinite(cl_arr) & (cl_arr > 0.0) & np.isfinite(vol_arr) & (vol_arr >= 0.0),
                cl_arr * vol_arr,
                np.where(vol_arr == 0.0, 0.0, np.nan),
            ),
        ),
    )
    tv1m_raw_all = (
        pd.to_numeric(px["Trading_Value_1M_P50"], errors="coerce").to_numpy(dtype=float)
        if "Trading_Value_1M_P50" in px.columns
        else np.full(len(px), np.nan, dtype=float)
    )
    px_tm_ns_all = to_i64(px["time"])
    px_slices = _split_ticker_slices(px)

    win_400d_ns = np.int64(400) * DAY_NS

    for tk, e_idxs in eval_idx_by_tk.items():
        sl = px_slices.get(tk)
        if sl is None:
            continue
        st, en = sl
        n = en - st
        tm_ns = px_tm_ns_all[st:en]
        cl = cl_arr[st:en]
        vol = vol_arr[st:en]
        tv_d = tv_d_all[st:en]
        tv1m_raw = tv1m_raw_all[st:en]

        e_tms = eval_ns[e_idxs]
        pos_arr = np.searchsorted(tm_ns, e_tms, side="right") - 1
        valid_e = pos_arr >= 0
        if not valid_e.any():
            continue

        # Simple & log returns
        ret = np.full(n, np.nan, dtype=float)
        lr1 = np.full(n, np.nan, dtype=float)
        if n > 1:
            ret[1:] = cl[1:] / cl[:-1] - 1.0
            lr1[1:] = np.log(cl[1:] / cl[:-1])
        ret_clip = np.clip(ret, -0.5, 0.5)

        lr5 = np.full(n, np.nan, dtype=float)
        if n > 5:
            lr5[5:] = np.log(cl[5:] / cl[:-5])
        lr20 = np.full(n, np.nan, dtype=float)
        if n > 20:
            lr20[20:] = np.log(cl[20:] / cl[:-20])

        # Rolling series on daily ticker grid (fast Cython rolling)
        ltv = np.where(np.isfinite(tv_d) & (tv_d >= 0.0), np.log1p(np.maximum(tv_d, 0.0)), np.nan)
        s_ltv = pd.Series(ltv)
        r_ltv = s_ltv.rolling(252, min_periods=126)
        neg_cv_ltv_arr = (-r_ltv.std(ddof=1) / r_ltv.mean().clip(lower=1e-6)).to_numpy(dtype=float)

        # Volume burst: strictly causal prior 60d median t-60..t-1
        med60_prior = pd.Series(vol).shift(1).rolling(60, min_periods=60).median().to_numpy(dtype=float)
        burst_ind = np.where(
            np.isfinite(med60_prior) & np.isfinite(vol),
            ((vol > 0.0) & (vol > 3.0 * med60_prior)).astype(float),
            np.nan,
        )
        vol_burst_arr = pd.Series(burst_ind).rolling(252, min_periods=126).mean().to_numpy(dtype=float)

        # Liquidity friction daily rolling
        zero_ind = np.where(
            np.isfinite(ret),
            ((np.abs(ret) < 1e-6) | (np.isfinite(vol) & (vol <= 0.0))).astype(float),
            np.where(np.isfinite(vol) & (vol <= 0.0), 1.0, np.nan),
        )
        pct_zero_arr = pd.Series(zero_ind).rolling(252, min_periods=126).mean().to_numpy(dtype=float)

        amihud_d = np.where(
            np.isfinite(ret) & np.isfinite(tv_d),
            np.abs(ret) / np.maximum(tv_d / 1.0e9, 1.0e-4),
            np.nan,
        )
        amihud_arr = pd.Series(amihud_d).rolling(252, min_periods=126).mean().to_numpy(dtype=float)

        tv20_med = pd.Series(tv_d).rolling(20, min_periods=10).median().to_numpy(dtype=float)
        tv1m_eff_arr = np.where(np.isfinite(tv1m_raw) & (tv1m_raw > 0.0), tv1m_raw, tv20_med)
        neg_tv1m_arr = np.where(
            np.isfinite(tv1m_eff_arr) & (tv1m_eff_arr >= 0.0),
            -np.log1p(np.maximum(tv1m_eff_arr, 0.0)),
            np.nan,
        )

        # S2/S3 helpers: dd_60d & ret_6m_ex1m
        pk60 = pd.Series(cl).rolling(60, min_periods=20).max().to_numpy(dtype=float)
        dd60_arr = np.where(pk60 > 0.0, cl / pk60 - 1.0, np.nan)
        ret_6m_ex1m_arr = np.full(n, np.nan, dtype=float)
        if n > 126:
            ret_6m_ex1m_arr[126:] = cl[126 - 21 : n - 21] / cl[: n - 126] - 1.0

        # Precompute recov_prob_dd15 event triggers & recovery outcome for s <= n - 64
        # Since we evaluate at s <= pos - 63, min(s + 63, pos) == s + 63 ALWAYS!
        dd60_strict = pd.Series(cl).rolling(60, min_periods=60).max().to_numpy(dtype=float)
        dd60_for_ev = np.where(dd60_strict > 0.0, cl / dd60_strict - 1.0, np.nan)
        ev_cand = np.isfinite(dd60_for_ev) & (dd60_for_ev <= -0.15)
        ev_recovered = np.zeros(n, dtype=bool)
        if n > 63 and ev_cand[: n - 63].any():
            # Forward 63-session max Close(s+1..s+63)
            fut_max63 = (
                pd.Series(cl)
                .iloc[::-1]
                .rolling(63, min_periods=63)
                .max()
                .iloc[::-1]
                .shift(-1)
                .to_numpy(dtype=float)
            )
            recov_thresh = np.minimum(1.10 * cl, 0.50 * (dd60_strict + cl))
            ev_recovered = ev_cand & np.isfinite(fut_max63) & (fut_max63 >= recov_thresh)

        # Weekly W-FRI series for this ticker (evaluated strictly at week_end <= eval_time)
        tk_w_ns = np.array([], dtype=np.int64)
        tk_w_ret = np.array([], dtype=float)
        tk_vni_ret = np.array([], dtype=float)
        if n >= 30 and len(vni_w_ns) >= 26:
            w_ns_tmp, w_ret_tmp = _fast_wfri_returns(tm_ns, cl)
            if len(w_ns_tmp) >= 26:
                tk_w_ns = w_ns_tmp
                tk_w_ret = w_ret_tmp
                tk_vni_ret = np.array([vni_w_map.get(wt, np.nan) for wt in tk_w_ns.tolist()], dtype=float)

        # Evaluate at each eval point for this ticker
        for k in np.flatnonzero(valid_e):
            ei = int(e_idxs[k])
            pos = int(pos_arr[k])
            et_ns = int(e_tms[k])

            lo_252 = max(0, pos - 251)
            cnt_252 = pos - lo_252 + 1
            out["l1_cnt_252"][ei] = cnt_252

            out["neg_cv_log_tv"][ei] = neg_cv_ltv_arr[pos]
            out["vol_burst_freq"][ei] = vol_burst_arr[pos]
            out["pct_zero_ret_252d"][ei] = pct_zero_arr[pos]
            out["amihud_illiq_252d"][ei] = amihud_arr[pos]
            out["neg_tv_1m_p50"][ei] = neg_tv1m_arr[pos]
            out["tv_1m_p50_eff"][ei] = tv1m_eff_arr[pos]
            out["dd_60d"][ei] = dd60_arr[pos]
            out["ret_6m_ex1m"][ei] = ret_6m_ex1m_arr[pos]

            # Axis 2 L1: max5_252d & downside_skew
            rc_win = ret_clip[lo_252 : pos + 1]
            rc_fin = rc_win[np.isfinite(rc_win)]
            if len(rc_fin) >= 126:
                top5 = np.partition(rc_fin, -5)[-5:]
                out["max5_252d"][ei] = float(top5.mean())
                r_win = ret[lo_252 : pos + 1]
                r_fin = r_win[np.isfinite(r_win)]
                if len(r_fin) >= 126:
                    sk = _sample_skew(r_fin)
                    out["downside_skew"][ei] = -sk if np.isfinite(sk) else np.nan

            # Axis 3 L1: vr_5, vr_20, ac1_5d, ac1_20d
            lr1_win = lr1[lo_252 : pos + 1]
            lr1_fin = lr1_win[np.isfinite(lr1_win)]
            if len(lr1_fin) >= 126:
                var1 = float(np.var(lr1_fin, ddof=1))
                if var1 > 1e-16:
                    lr5_win = lr5[lo_252 : pos + 1]
                    lr5_fin = lr5_win[np.isfinite(lr5_win)]
                    if len(lr5_fin) >= 120:
                        out["vr_5"][ei] = float(np.var(lr5_fin, ddof=1) / (5.0 * var1))
                    lr20_win = lr20[lo_252 : pos + 1]
                    lr20_fin = lr20_win[np.isfinite(lr20_win)]
                    if len(lr20_fin) >= 106:
                        out["vr_20"][ei] = float(np.var(lr20_fin, ddof=1) / (20.0 * var1))

                if pos - lo_252 + 1 >= 126:
                    # Non-overlapping lag-1 autocorrelations: corr(r5_u, r5_{u-5}) & corr(r20_u, r20_{u-20})
                    if lo_252 + 5 <= pos:
                        r5_cur = lr5[lo_252 + 5 : pos + 1]
                        r5_lag = lr5[lo_252 : pos + 1 - 5]
                        out["ac1_5d"][ei] = _safe_corr(r5_cur, r5_lag, min_periods=60)
                    if lo_252 + 20 <= pos:
                        r20_cur = lr20[lo_252 + 20 : pos + 1]
                        r20_lag = lr20[lo_252 : pos + 1 - 20]
                        out["ac1_20d"][ei] = _safe_corr(r20_cur, r20_lag, min_periods=60)

            # Axis 3 L1: recov_prob_dd15 (trailing 504d min 126, events s <= pos - 63 separated by >= 20d)
            lo_504 = max(0, pos - 503)
            if pos - lo_504 + 1 >= 126 and pos - 63 >= lo_504:
                cand_idxs = np.flatnonzero(ev_cand[lo_504 : pos - 63 + 1])
                if len(cand_idxs) > 0:
                    last_s = -1000
                    n_ev = 0
                    n_rec = 0
                    for rel_s in cand_idxs:
                        s_abs = lo_504 + int(rel_s)
                        if s_abs - last_s >= 20:
                            last_s = s_abs
                            n_ev += 1
                            if ev_recovered[s_abs]:
                                n_rec += 1
                    if n_ev > 0:
                        out["recov_prob_dd15"][ei] = float(n_rec) / float(n_ev)

            # Axis 4 L1: weekly OLS over trailing 252 sessions (~52 weeks, min_periods=26 weeks)
            if len(tk_w_ns) >= 26:
                w_pos = int(np.searchsorted(tk_w_ns, et_ns, side="right")) - 1
                if w_pos >= 25:
                    w_lo_400 = int(np.searchsorted(tk_w_ns, et_ns - win_400d_ns, side="left"))
                    w_lo = max(w_pos - 51, w_lo_400)
                    if w_pos - w_lo + 1 >= 26:
                        r2, dbeta, ubeta, idio = _weekly_ols_metrics(
                            tk_w_ret[w_lo : w_pos + 1],
                            tk_vni_ret[w_lo : w_pos + 1],
                        )
                        out["market_r2_w"][ei] = r2
                        out["downside_beta_w"][ei] = dbeta
                        out["upside_beta_w"][ei] = ubeta
                        out["idio_vol_clean_w"][ei] = idio

    # ---------- 2. LAYER 2 FOREIGN FLOW (2000-2026, min 60 in 400d) ----------
    ff_path = Path(foreign_flow_path)
    if ff_path.exists():
        ff = pd.read_parquet(ff_path)
        ff["ticker"] = ff["ticker"].astype(str)
        ff["time"] = to_ns(ff["time"])
        if asof_ts is not None:
            ff = ff[ff["time"] <= asof_ts]
        ff = ff[ff["ticker"].isin(eval_tk_set)].copy()
        ff = (
            ff.sort_values(["ticker", "time"], kind="mergesort")
            .drop_duplicates(["ticker", "time"], keep="last")
            .reset_index(drop=True)
        )
        ff_tm_ns_all = to_i64(ff["time"])
        ff_slices = _split_ticker_slices(ff)

        # Precompute daily Layer 2 vectors cleanly across all ff rows
        ff_tv = ff["total_value"].to_numpy(dtype=float)
        ff_tmv = ff["total_match_value"].to_numpy(dtype=float)
        ff_tdv = ff["total_deal_value"].to_numpy(dtype=float)
        ff_tvol = ff["total_volume"].to_numpy(dtype=float)
        ff_cl = ff["close_price"].to_numpy(dtype=float)
        ff_mp = ff["match_price"].to_numpy(dtype=float)
        ff_ceil = ff["ceiling_price"].to_numpy(dtype=float)
        ff_flr = ff["floor_price"].to_numpy(dtype=float)
        ff_hi = ff["highest_price"].to_numpy(dtype=float)
        ff_lo = ff["lowest_price"].to_numpy(dtype=float)
        ff_avg = ff["average_price"].to_numpy(dtype=float)
        ff_fb = ff["foreign_buy_value_total"].to_numpy(dtype=float)
        ff_fs = ff["foreign_sell_value_total"].to_numpy(dtype=float)
        ff_bt = ff["total_buy_trade"].to_numpy(dtype=float)
        ff_st = ff["total_sell_trade"].to_numpy(dtype=float)
        ff_abv = ff["average_buy_trade_volume"].to_numpy(dtype=float)
        ff_asv = ff["average_sell_trade_volume"].to_numpy(dtype=float)
        ff_buv = ff["total_buy_unmatched_volume"].to_numpy(dtype=float)
        ff_suv = ff["total_sell_unmatched_volume"].to_numpy(dtype=float)

        # avg_ticket_vnd daily log1p
        prim_ok = np.isfinite(ff_abv) & np.isfinite(ff_asv) & np.isfinite(ff_mp) & (ff_mp > 0.0)
        tot_tr = np.where(np.isfinite(ff_bt), ff_bt, 0.0) + np.where(np.isfinite(ff_st), ff_st, 0.0)
        fb_ok = (~prim_ok) & np.isfinite(ff_tmv) & (ff_tmv > 0.0) & (tot_tr > 0.0)
        ticket_raw = np.where(
            prim_ok,
            0.5 * (ff_abv + ff_asv) * ff_mp,
            np.where(fb_ok, ff_tmv / np.where(tot_tr > 0.0, tot_tr, 1.0), np.nan),
        )
        log_ticket_all = np.where(
            np.isfinite(ticket_raw) & (ticket_raw > 0.0),
            np.log1p(ticket_raw),
            np.nan,
        )

        # foreign_footprint & deal_share
        tv_pos = np.isfinite(ff_tv) & (ff_tv > 0.0)
        ff_foot_all = np.where(
            tv_pos & np.isfinite(ff_fb) & np.isfinite(ff_fs),
            np.clip((ff_fb + ff_fs) / (2.0 * np.where(tv_pos, ff_tv, 1.0)), 0.0, 1.0),
            np.nan,
        )
        deal_sh_all = np.where(
            tv_pos & np.isfinite(ff_tdv),
            np.clip(ff_tdv / np.where(tv_pos, ff_tv, 1.0), 0.0, 1.0),
            np.nan,
        )

        # exact_limit_lock_freq (active sessions only)
        act_ok = (
            np.isfinite(ff_tvol) & (ff_tvol > 0.0)
            & np.isfinite(ff_ceil) & np.isfinite(ff_flr) & (ff_ceil > ff_flr) & (ff_flr > 0.0)
            & np.isfinite(ff_cl)
        )
        lim_lock_all = np.where(
            act_ok,
            ((ff_cl >= ff_ceil - 1e-6) | (ff_cl <= ff_flr + 1e-6)).astype(float),
            np.nan,
        )

        # unmatched_queue_intensity
        q_sum = ff_buv + ff_suv
        q_den = ff_tvol + q_sum
        q_ok = np.isfinite(ff_buv) & np.isfinite(ff_suv) & np.isfinite(ff_tvol) & (q_den > 0.0)
        unmatched_all = np.where(q_ok, q_sum / np.where(q_ok, q_den, 1.0), np.nan)

        # atc_paint_bias
        tmv_pos = np.isfinite(ff_tmv) & (ff_tmv > 0.0)
        px_fin = np.isfinite(ff_cl) & np.isfinite(ff_avg) & np.isfinite(ff_hi) & np.isfinite(ff_lo)
        spread_pos = tmv_pos & px_fin & (ff_hi > ff_lo)
        flat_lock = tmv_pos & px_fin & (ff_hi == ff_lo) & (np.abs(ff_cl - ff_avg) <= 1e-6)
        atc_all = np.where(
            spread_pos,
            np.abs(ff_cl - ff_avg) / np.where(spread_pos, ff_hi - ff_lo, 1.0),
            np.where(flat_lock, 0.0, np.nan),
        )

        # whale_retail_asym
        ab_sum = ff_abv + ff_asv
        wr_ok = np.isfinite(ff_abv) & np.isfinite(ff_asv) & (ab_sum > 0.0)
        wr_asym_all = np.where(wr_ok, np.abs(ff_abv - ff_asv) / np.where(wr_ok, ab_sum, 1.0), np.nan)

        for tk, e_idxs in eval_idx_by_tk.items():
            sl = ff_slices.get(tk)
            if sl is None:
                continue
            st, en = sl
            tm_ns = ff_tm_ns_all[st:en]
            e_tms = eval_ns[e_idxs]
            pos_arr = np.searchsorted(tm_ns, e_tms, side="right") - 1
            valid_e = pos_arr >= 0
            if not valid_e.any():
                continue

            # Compute 400d causal session count & availability
            lo_400_arr = np.searchsorted(tm_ns, e_tms - win_400d_ns, side="left")
            cnt_400_arr = np.where(valid_e, np.maximum(0, pos_arr - lo_400_arr + 1), 0)
            avail_arr = cnt_400_arr >= 60

            for k in np.flatnonzero(valid_e):
                ei = int(e_idxs[k])
                out["l2_cnt_400d"][ei] = int(cnt_400_arr[k])
                out["itf_l2_avail"][ei] = bool(avail_arr[k])

            if not avail_arr.any():
                continue

            # Rolling 252d (min_periods=60) computed once per ticker slice
            r_ticket = pd.Series(log_ticket_all[st:en]).rolling(252, min_periods=60).median().to_numpy(dtype=float)
            r_ffoot = pd.Series(ff_foot_all[st:en]).rolling(252, min_periods=60).mean().to_numpy(dtype=float)
            r_deal = pd.Series(deal_sh_all[st:en]).rolling(252, min_periods=60).mean().to_numpy(dtype=float)
            r_lim = pd.Series(lim_lock_all[st:en]).rolling(252, min_periods=60).mean().to_numpy(dtype=float)
            r_unm = pd.Series(unmatched_all[st:en]).rolling(252, min_periods=60).mean().to_numpy(dtype=float)
            r_atc = pd.Series(atc_all[st:en]).rolling(252, min_periods=60).mean().to_numpy(dtype=float)
            r_wra = pd.Series(wr_asym_all[st:en]).rolling(252, min_periods=60).mean().to_numpy(dtype=float)

            for k in np.flatnonzero(avail_arr):
                ei = int(e_idxs[k])
                pos = int(pos_arr[k])
                out["avg_ticket_vnd"][ei] = r_ticket[pos]
                out["foreign_footprint"][ei] = r_ffoot[pos]
                out["deal_share"][ei] = r_deal[pos]
                out["exact_limit_lock_freq"][ei] = r_lim[pos]
                out["unmatched_queue_intensity"][ei] = r_unm[pos]
                out["atc_paint_bias"][ei] = r_atc[pos]
                out["whale_retail_asym"][ei] = r_wra[pos]

    # ---------- 3. LAYER 2 PROP FLOW (2019-01-02+, min 40 in 400d, OOS/Live only) ----------
    if prop_flow_path is not None and Path(prop_flow_path).exists():
        pf = pd.read_parquet(prop_flow_path)
        pf["ticker"] = pf["ticker"].astype(str)
        pf["time"] = to_ns(pf["time"])
        if asof_ts is not None:
            pf = pf[pf["time"] <= asof_ts]
        pf = pf[pf["ticker"].isin(eval_tk_set)].copy()
        pf = (
            pf.sort_values(["ticker", "time"], kind="mergesort")
            .drop_duplicates(["ticker", "time"], keep="last")
            .reset_index(drop=True)
        )
        pf_tm_ns_all = to_i64(pf["time"])
        pf_slices = _split_ticker_slices(pf)

        pf_btv = pf["total_buy_trade_value"].to_numpy(dtype=float)
        pf_stv = pf["total_sell_trade_value"].to_numpy(dtype=float)
        pf_tv = pf["total_value"].to_numpy(dtype=float)
        pf_ok = np.isfinite(pf_tv) & (pf_tv > 0.0) & np.isfinite(pf_btv) & np.isfinite(pf_stv)
        pf_foot_all = np.where(
            pf_ok,
            np.clip((pf_btv + pf_stv) / (2.0 * np.where(pf_ok, pf_tv, 1.0)), 0.0, 1.0),
            np.nan,
        )

        for tk, e_idxs in eval_idx_by_tk.items():
            sl = pf_slices.get(tk)
            if sl is None:
                continue
            st, en = sl
            tm_ns = pf_tm_ns_all[st:en]
            e_tms = eval_ns[e_idxs]
            pos_arr = np.searchsorted(tm_ns, e_tms, side="right") - 1
            valid_e = pos_arr >= 0
            if not valid_e.any():
                continue

            lo_400_arr = np.searchsorted(tm_ns, e_tms - win_400d_ns, side="left")
            cnt_400_arr = np.where(valid_e, np.maximum(0, pos_arr - lo_400_arr + 1), 0)
            avail_arr = cnt_400_arr >= 40

            for k in np.flatnonzero(valid_e):
                ei = int(e_idxs[k])
                out["prop_cnt_400d"][ei] = int(cnt_400_arr[k])
                out["itf_prop_avail"][ei] = bool(avail_arr[k])

            if not avail_arr.any():
                continue

            r_prop = pd.Series(pf_foot_all[st:en]).rolling(252, min_periods=40).mean().to_numpy(dtype=float)
            for k in np.flatnonzero(avail_arr):
                ei = int(e_idxs[k])
                pos = int(pos_arr[k])
                out["prop_footprint"][ei] = r_prop[pos]

    for col, arr in out.items():
        eg[col] = arr
    eg.index = orig_index
    return eg

# [src p1_itf_features.py:888-1113]
def score_itf_cross_sections(
    df: pd.DataFrame,
    group_col: str = "ym",
    ref_col: str = "in_universe",
) -> pd.DataFrame:
    """Compute survivorship-safe within-stratum ITF axes & composite C5 candidates.

    Implements SPEC.md §4.1 & §4.2:
      - Pure 100%-coverage L1 axes across all rows per group_col:
        ITF_FLOW_TYPE_L1, ITF_HERD_MANIP_L1, ITF_PERSIST_vs_MR, ITF_MACRO_SYNC, ITF_LIQ_FRICTION
      - Within-stratum (itf_l2_avail == True vs False) axes per group_col:
        ITF_FLOW_TYPE, ITF_HERD_MANIP
        (falls back to pure L1 score if a stratum has < 3 total finite rows in that group)
      - OOS/live Prop enrichment: itf_flow_type_l2prop
      - C5 candidates: ITF_CleanRisk_L1 (+ _raw), ITF_Behavioral_L1L2 (+ _raw), ITF_Behavioral_L1 (+ _raw)
    """
    orig_index = df.index
    res = df.reset_index(drop=True).copy()
    n = len(res)
    if n == 0:
        res.index = orig_index
        return res

    out_cols_float = [
        "ITF_FLOW_TYPE_L1",
        "ITF_HERD_MANIP_L1",
        "ITF_FLOW_TYPE",
        "ITF_HERD_MANIP",
        "ITF_PERSIST_vs_MR",
        "ITF_MACRO_SYNC",
        "ITF_LIQ_FRICTION",
        "itf_flow_type_l2prop",
        "ITF_CleanRisk_L1_raw",
        "ITF_CleanRisk_L1",
        "ITF_Behavioral_L1L2_raw",
        "ITF_Behavioral_L1L2",
        "ITF_Behavioral_L1_raw",
        "ITF_Behavioral_L1",
    ]
    buf = {c: np.full(n, np.nan, dtype=float) for c in out_cols_float}

    ref_all = res[ref_col].fillna(False).to_numpy(dtype=bool) if ref_col in res.columns else np.ones(n, dtype=bool)
    l2_avail_all = res["itf_l2_avail"].fillna(False).to_numpy(dtype=bool) if "itf_l2_avail" in res.columns else np.zeros(n, dtype=bool)
    prop_avail_all = res["itf_prop_avail"].fillna(False).to_numpy(dtype=bool) if "itf_prop_avail" in res.columns else np.zeros(n, dtype=bool)

    def _col(name: str) -> np.ndarray:
        if name in res.columns:
            return pd.to_numeric(res[name], errors="coerce").to_numpy(dtype=float)
        return np.full(n, np.nan, dtype=float)

    # Pull raw arrays once
    neg_cv = _col("neg_cv_log_tv")
    avg_tk = _col("avg_ticket_vnd")
    ffoot = _col("foreign_footprint")
    deal_sh = _col("deal_share")
    prop_ft = _col("prop_footprint")

    vburst = _col("vol_burst_freq")
    max5 = _col("max5_252d")
    dskew = _col("downside_skew")
    lim_freq = _col("exact_limit_lock_freq")
    unm_q = _col("unmatched_queue_intensity")
    atc_b = _col("atc_paint_bias")
    wr_asym = _col("whale_retail_asym")

    vr5 = _col("vr_5")
    vr20 = _col("vr_20")
    ac1_5 = _col("ac1_5d")
    ac1_20 = _col("ac1_20d")
    recov = _col("recov_prob_dd15")

    mr2 = _col("market_r2_w")
    dbeta = _col("downside_beta_w")
    ubeta = _col("upside_beta_w")
    idio = _col("idio_vol_clean_w")

    pzero = _col("pct_zero_ret_252d")
    amihud = _col("amihud_illiq_252d")
    neg_tv1m = _col("neg_tv_1m_p50")

    for _gval, idx in res.groupby(group_col, sort=True).groups.items():
        pos = np.asarray(list(idx), dtype=np.int64)
        ref_m = ref_all[pos]
        l2_m = l2_avail_all[pos]
        pr_m = prop_avail_all[pos]

        # ---- 1. Pure 100%-coverage Layer 1 Axes ----
        p_neg_cv_l1 = cross_section_norm(neg_cv[pos], ref_m)
        flow_l1 = 100.0 * p_neg_cv_l1
        buf["ITF_FLOW_TYPE_L1"][pos] = flow_l1

        raw_herd_l1 = _mean_present_cols([
            cross_section_norm(vburst[pos], ref_m),
            cross_section_norm(max5[pos], ref_m),
            cross_section_norm(dskew[pos], ref_m),
        ])
        herd_l1 = 100.0 * cross_section_norm(raw_herd_l1, ref_m)
        buf["ITF_HERD_MANIP_L1"][pos] = herd_l1

        raw_persist = _mean_present_cols([
            cross_section_norm(vr5[pos], ref_m),
            cross_section_norm(vr20[pos], ref_m),
            cross_section_norm(ac1_5[pos], ref_m),
            cross_section_norm(ac1_20[pos], ref_m),
            cross_section_norm(-recov[pos], ref_m),
        ])
        buf["ITF_PERSIST_vs_MR"][pos] = 100.0 * cross_section_norm(raw_persist, ref_m)

        raw_macro = _mean_present_cols([
            cross_section_norm(mr2[pos], ref_m),
            cross_section_norm(dbeta[pos], ref_m),
            cross_section_norm(ubeta[pos], ref_m),
            cross_section_norm(-idio[pos], ref_m),
        ])
        buf["ITF_MACRO_SYNC"][pos] = 100.0 * cross_section_norm(raw_macro, ref_m)

        raw_liq = _mean_present_cols([
            cross_section_norm(pzero[pos], ref_m),
            cross_section_norm(amihud[pos], ref_m),
            cross_section_norm(neg_tv1m[pos], ref_m),
        ])
        buf["ITF_LIQ_FRICTION"][pos] = 100.0 * cross_section_norm(raw_liq, ref_m)

        # ---- 2. Within-Stratum Stratified Axes (itf_l2_avail == True vs False) ----
        flow_strat = np.full(len(pos), np.nan, dtype=float)
        herd_strat = np.full(len(pos), np.nan, dtype=float)

        for strat_val in (True, False):
            s_loc = np.flatnonzero(l2_m == strat_val)
            if len(s_loc) == 0:
                continue
            s_pos = pos[s_loc]
            s_ref = ref_m[s_loc]

            if strat_val:
                # L1+L2 stratum
                raw_f = _mean_present_cols([
                    cross_section_norm(avg_tk[s_pos], s_ref),
                    cross_section_norm(ffoot[s_pos], s_ref),
                    cross_section_norm(deal_sh[s_pos], s_ref),
                    cross_section_norm(neg_cv[s_pos], s_ref),
                ])
                if int(np.isfinite(raw_f).sum()) < 3:
                    flow_strat[s_loc] = flow_l1[s_loc]
                else:
                    flow_strat[s_loc] = 100.0 * cross_section_norm(raw_f, s_ref)

                raw_h = _mean_present_cols([
                    cross_section_norm(vburst[s_pos], s_ref),
                    cross_section_norm(max5[s_pos], s_ref),
                    cross_section_norm(dskew[s_pos], s_ref),
                    cross_section_norm(lim_freq[s_pos], s_ref),
                    cross_section_norm(unm_q[s_pos], s_ref),
                    cross_section_norm(atc_b[s_pos], s_ref),
                    cross_section_norm(wr_asym[s_pos], s_ref),
                ])
                if int(np.isfinite(raw_h).sum()) < 3:
                    herd_strat[s_loc] = herd_l1[s_loc]
                else:
                    herd_strat[s_loc] = 100.0 * cross_section_norm(raw_h, s_ref)
            else:
                # L1-only stratum
                if int(np.isfinite(neg_cv[s_pos]).sum()) < 3:
                    flow_strat[s_loc] = flow_l1[s_loc]
                else:
                    flow_strat[s_loc] = 100.0 * cross_section_norm(neg_cv[s_pos], s_ref)

                raw_h_l1 = _mean_present_cols([
                    cross_section_norm(vburst[s_pos], s_ref),
                    cross_section_norm(max5[s_pos], s_ref),
                    cross_section_norm(dskew[s_pos], s_ref),
                ])
                if int(np.isfinite(raw_h_l1).sum()) < 3:
                    herd_strat[s_loc] = herd_l1[s_loc]
                else:
                    herd_strat[s_loc] = 100.0 * cross_section_norm(raw_h_l1, s_ref)

        buf["ITF_FLOW_TYPE"][pos] = flow_strat
        buf["ITF_HERD_MANIP"][pos] = herd_strat

        # ---- 3. OOS/Live Prop Enrichment (itf_flow_type_l2prop) ----
        flow_prop = flow_strat.copy()
        pr_loc = np.flatnonzero(pr_m & l2_m)
        if len(pr_loc) >= 3:
            pr_pos = pos[pr_loc]
            pr_ref = ref_m[pr_loc]
            raw_fp = _mean_present_cols([
                cross_section_norm(avg_tk[pr_pos], pr_ref),
                cross_section_norm(ffoot[pr_pos], pr_ref),
                cross_section_norm(deal_sh[pr_pos], pr_ref),
                cross_section_norm(neg_cv[pr_pos], pr_ref),
                cross_section_norm(prop_ft[pr_pos], pr_ref),
            ])
            if int(np.isfinite(raw_fp).sum()) >= 3:
                flow_prop[pr_loc] = 100.0 * cross_section_norm(raw_fp, pr_ref)
        buf["itf_flow_type_l2prop"][pos] = flow_prop

        # ---- 4. C5 Candidate Composite Metrics ----
        cr_raw = _mean_present_cols([
            cross_section_norm(-idio[pos], ref_m),
            cross_section_norm(-max5[pos], ref_m),
            cross_section_norm(-vburst[pos], ref_m),
        ])
        buf["ITF_CleanRisk_L1_raw"][pos] = cr_raw
        buf["ITF_CleanRisk_L1"][pos] = 100.0 * cross_section_norm(cr_raw, ref_m)

        behav_raw = _mean_present_cols([
            cross_section_norm(flow_strat, ref_m),
            cross_section_norm(100.0 - herd_strat, ref_m),
            cross_section_norm(-idio[pos], ref_m),
        ])
        buf["ITF_Behavioral_L1L2_raw"][pos] = behav_raw
        buf["ITF_Behavioral_L1L2"][pos] = 100.0 * cross_section_norm(behav_raw, ref_m)

        behav_l1_raw = _mean_present_cols([
            cross_section_norm(flow_l1, ref_m),
            cross_section_norm(100.0 - herd_l1, ref_m),
            cross_section_norm(-idio[pos], ref_m),
        ])
        buf["ITF_Behavioral_L1_raw"][pos] = behav_l1_raw
        buf["ITF_Behavioral_L1"][pos] = 100.0 * cross_section_norm(behav_l1_raw, ref_m)

    for col, arr in buf.items():
        res[col] = arr
    res.index = orig_index
    return res

# [src p1_itf_features.py:1116-1196]
def classify_itf_archetype(df: pd.DataFrame, cutoffs: dict | None = None) -> pd.Series:
    """Deterministic 5-label priority classification from SPEC.md §4.3.

    Priority order:
      1. THIN_STALE_NICHE
      2. RETAIL_LOTTERY_MANIP
      3. INST_COMPOUNDER
      4. MACRO_CYCLICAL_BETA
      5. EVENT_TREND_DRIFT
    Returns 'UNKNOWN' ONLY if all 5 ITF axes are NaN.
    """
    c = dict(DEFAULT_ARCHETYPE_CUTOFFS)
    if cutoffs:
        c.update(cutoffs)

    n = len(df)
    if n == 0:
        return pd.Series([], index=df.index, dtype=object)

    def _arr(col: str) -> np.ndarray:
        if col in df.columns:
            return pd.to_numeric(df[col], errors="coerce").to_numpy(dtype=float)
        return np.full(n, np.nan, dtype=float)

    flow = _arr("ITF_FLOW_TYPE")
    herd = _arr("ITF_HERD_MANIP")
    persist = _arr("ITF_PERSIST_vs_MR")
    macro = _arr("ITF_MACRO_SYNC")
    liq = _arr("ITF_LIQ_FRICTION")

    pzero = _arr("pct_zero_ret_252d")
    if "tv_1m_p50_eff" in df.columns:
        tv1m = _arr("tv_1m_p50_eff")
    elif "Trading_Value_1M_P50" in df.columns:
        tv1m = _arr("Trading_Value_1M_P50")
    elif "neg_tv_1m_p50" in df.columns:
        ntv = _arr("neg_tv_1m_p50")
        tv1m = np.where(np.isfinite(ntv), np.expm1(-ntv), np.nan)
    else:
        tv1m = np.full(n, np.nan, dtype=float)

    any_axis = (
        np.isfinite(flow)
        | np.isfinite(herd)
        | np.isfinite(persist)
        | np.isfinite(macro)
        | np.isfinite(liq)
    )

    m_thin = (
        (np.isfinite(liq) & (liq >= float(c["liq_friction_min"])))
        | (
            np.isfinite(pzero)
            & (pzero >= float(c["pct_zero_ret_min"]))
            & np.isfinite(tv1m)
            & (tv1m < float(c["tv_1m_max"]))
        )
    )
    m_retail = (
        np.isfinite(herd)
        & (herd >= float(c["herd_manip_min"]))
        & np.isfinite(flow)
        & (flow < float(c["retail_flow_max"]))
    )
    m_inst = (
        np.isfinite(flow)
        & (flow >= float(c["inst_flow_min"]))
        & np.isfinite(herd)
        & (herd < float(c["inst_herd_max"]))
        & np.isfinite(liq)
        & (liq < float(c["inst_liq_max"]))
    )
    m_macro = np.isfinite(macro) & (macro >= float(c["macro_sync_min"]))

    out = np.full(n, "UNKNOWN", dtype=object)
    out[any_axis] = "EVENT_TREND_DRIFT"
    out[any_axis & m_macro] = "MACRO_CYCLICAL_BETA"
    out[any_axis & m_inst] = "INST_COMPOUNDER"
    out[any_axis & m_retail] = "RETAIL_LOTTERY_MANIP"
    out[any_axis & m_thin] = "THIN_STALE_NICHE"
    return pd.Series(out, index=df.index, dtype=object)
