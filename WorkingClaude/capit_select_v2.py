#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
capit_select_v2.py — Single-source-of-truth CAPIT Candidate Selector & Decision Menu.

Locked strategy specifications per PREREG_P2_LOCKED.md (MD5 24ede3d8be1f91fee4159239d184f2f9)
and Phase P3 Exit-Timing Audit (REPORT_P3_EXIT_TIMING.md):
  - C4 (PRIMARY, Priority A): Layer 1 (QUALITY_OK & ~forensic_excl_pit & adv20_pre>=2B & adv3m>=2B),
    0.35*pct(-pb_z) + 0.25*pct(-atr20_pct) + 0.20*pct(div_yield_min3y) + 0.20*pct(dist_vap3m),
    K=8, max_sec=3, equal-weight.
  - C6 (SECONDARY): C4 filtered to rating_8l <= 2.0 (fallback to full Layer 1 pool if < 8), K=8, max_sec=3.
  - C0..C7: All 8 locked variants computed causally on asof <= T for shadow tracking and comparison.

Two-Tier Anti-False-Positive Governance:
  - [HARD_BLOCK] ONLY on concrete evidence: forensic_flags.csv (severity=exclude, date<=asof)
    and active capit_user_exclusions.json (with optional apply_user_exclusions toggle).
  - [INFO/CHECK] SOFT BADGES ONLY (NEVER auto-exclude): anomaly_flags.json (+ clearances),
    pit_crash_flag_20d, insider_flags.json, dd_price_zones.json, commodity downtrend.

Pure, side-effect-free module: supports both local DuckDB bq_cache (default, shadow/offline)
and live BigQuery runner `bq_fn` passed by golive_recommend_v23.py at 19:00 ICT.
"""
from __future__ import annotations

import json
import os
import sys
from datetime import timedelta
from pathlib import Path
from typing import Any, Callable

import numpy as np
import pandas as pd

WORKDIR = Path("/home/trido/thanhdt/WorkingClaude")
CACHE = WORKDIR / "data" / "bq_cache"
DATA = WORKDIR / "data"
KB = WORKDIR / "mike" / "kb"

if str(WORKDIR) not in sys.path:
    sys.path.insert(0, str(WORKDIR))

import anomaly_gate  # noqa: E402

CAPIT_TOPN = 250
WASHOUT_GATE = 0.31
LIVE_DEFAULT_HOLD_TD = 60
SHADOW_CHECK_HORIZONS = [20, 30, 45, 60, 80, 90]

# Locked Phase P2 variant specs: (name, K, max_per_sec, inv_atr)
LOCKED_SPECS = [
    ("C0", 15, 99, False),
    ("C1", 8, 3, False),
    ("C2", 8, 3, False),
    ("C3", 8, 3, False),
    ("C4", 8, 3, False),
    ("C5", 8, 3, True),
    ("C6", 8, 3, False),
    ("C7", 6, 2, False),
]

# Phase P3 empirically validated hold horizons per strategy (live default + shadow horizon note)
RECOMMENDED_HOLD_TD = {
    "C4": 60,
    "C6": 60,
    "C5": 60,
    "C1": 60,
    "C7": 60,
    "C0": 60,
    "C2": 60,
    "C3": 60,
}

EXIT_TIMING_NOTES = {
    "C4": "60 phiên (đỉnh SharpeAnn 0.614 trên CAPIT>=0.31, stop-exempt; shadow theo dõi thêm T+80/T+90)",
    "C6": "60 phiên (đỉnh toàn cục OOS Sharpe 0.345 / SharpeAnn 0.708, Tail -15% 5.88%; check T+80)",
    "C5": "60 phiên (SharpeAnn 0.635 trên CAPIT>=0.31; theo dõi T+80/T+90)",
    "C1": "60 phiên (đỉnh SharpeAnn 0.761 trên CAPIT>=0.31; check T+80)",
    "C7": "60 phiên (K=6 chặt ngành, mạnh ở T+60..T+80)",
    "C0": "60 phiên chuẩn live (trên CAPIT>=0.31 hồi chậm hơn tới T+80/T+90, nhưng tail stress nặng)",
    "C2": "60 phiên chuẩn live (đỉnh ngắn T+30 trên stress nhẹ nhưng yếu trên CAPIT>=0.31; giữ shadow)",
    "C3": "60 phiên chuẩn live (đỉnh ngắn T+30 trên stress nhẹ nhưng yếu trên CAPIT>=0.31; giữ shadow)",
}

SECTOR_VI = {
    "BANK": "Ngân hàng",
    "CONSUMER": "Tiêu dùng",
    "ENERGY_MAT_TRANS": "NL/VL/Vận tải",
    "INDUSTRIAL_TECH": "CN/Công nghệ",
    "REALESTATE": "BĐS",
    "SECURITIES": "Chứng khoán",
    "INSURANCE": "Bảo hiểm",
    "UTILITY": "Tiện ích",
}

STRATEGY_ORDER = ["C4", "C6", "C0"]


def _to_ns(s) -> pd.Series:
    return pd.to_datetime(s, errors="coerce").dt.normalize().astype("datetime64[ns]")


def _norm_icb4(val) -> str:
    if pd.isna(val):
        return "0000"
    try:
        return f"{int(round(float(val))):04d}"
    except Exception:
        return "0000"


def map_sector_group(icb4: str) -> str:
    icb2 = icb4[:2]
    if icb4 == "8355":
        return "BANK"
    if icb4 == "8777":
        return "SECURITIES"
    if icb2 == "85":
        return "INSURANCE"
    if icb2 == "86":
        return "REALESTATE"
    if icb2 == "75":
        return "UTILITY"
    if icb2 in ("05", "13", "17") or icb4 in ("2773", "2777", "2779"):
        return "ENERGY_MAT_TRANS"
    if icb2 in ("35", "37", "53", "55", "57"):
        return "CONSUMER"
    return "INDUSTRIAL_TECH"


def _assign_commodity_key(ticker: str, icb4: str) -> str | None:
    if ticker in ("DRI", "DPR", "PHR", "TRC", "GVR", "BRC", "HRC", "RTB"):
        return "rubber"
    if icb4 in ("0533", "0573", "0577") or ticker in ("GAS", "PVT", "PVP", "BSR", "PVD", "PVS", "PLX", "OIL", "CNG", "PGD"):
        return "brent"
    if ticker in ("DPM", "DCM", "BFC", "LAS"):
        return "urea"
    if ticker in ("DDV",):
        return "dap"
    if icb4 == "1757" or ticker in ("HPG", "HSG", "NKG", "VGS", "TVN", "SMC", "TLH"):
        return "iron_ore"
    if ticker in ("QNS", "SBT", "SLS", "LSS"):
        return "sugar"
    return None


def _commodity_uptrend_map(asof_ts: pd.Timestamp) -> dict[str, float]:
    out = {}
    for key, fname in [
        ("brent", "brent_monthly.csv"),
        ("rubber", "rubber_monthly.csv"),
        ("urea", "urea_monthly.csv"),
        ("dap", "dap_monthly.csv"),
        ("iron_ore", "iron_ore_monthly.csv"),
        ("sugar", "sugar_monthly.csv"),
    ]:
        p = DATA / fname
        if not p.exists():
            continue
        try:
            df = pd.read_csv(p)
            df["month_dt"] = _to_ns(df["month"].astype(str) + "-01")
            df["avail_date"] = _to_ns(df["month_dt"] + pd.offsets.MonthBegin(1) + pd.Timedelta(days=9))
            df = df.sort_values("avail_date").reset_index(drop=True)
            px = df["price"].astype(float)
            ma6 = px.rolling(6, min_periods=4).mean()
            df["up"] = np.where(ma6.isna(), np.nan, (px >= ma6).astype(float))
            sub = df[df["avail_date"] <= asof_ts]
            if not sub.empty:
                out[key] = float(sub["up"].iloc[-1])
        except Exception:
            continue
    return out


def _duckdb_runner(sql: str) -> pd.DataFrame:
    import duckdb
    con = duckdb.connect(":memory:")
    con.execute("SET threads=1;")
    try:
        return con.execute(sql).df()
    finally:
        con.close()


def _sql_sources(bq_fn: Callable[[str], pd.DataFrame] | None, universe_pit_table: str) -> tuple[Callable[[str], pd.DataFrame], str, str, str]:
    if bq_fn is not None:
        return bq_fn, "tav2_bq.ticker", f"`{universe_pit_table}`", "tav2_bq.ticker_prune"
    t_glob = f"read_parquet('{CACHE / 'ticker' / '*.parquet'}')"
    u_glob = f"read_parquet('{CACHE / 'universe_pit_q' / '*.parquet'}', union_by_name=true)"
    tp_glob = f"read_parquet('{CACHE / 'ticker_prune' / '*.parquet'}')"
    return _duckdb_runner, t_glob, u_glob, tp_glob


def pct_rank_safe(s: pd.Series, ascending: bool = True, fill: float = 0.5) -> pd.Series:
    r = s.rank(pct=True, ascending=ascending, method="average")
    return r.fillna(fill)


def select_with_sector_cap(df_sorted: pd.DataFrame, k: int, max_per_sec: int) -> pd.DataFrame:
    chosen_idx = []
    sec_cnt: dict[str, int] = {}
    for idx, row in df_sorted.iterrows():
        sec = str(row["sector_group"])
        if sec_cnt.get(sec, 0) < max_per_sec:
            chosen_idx.append(idx)
            sec_cnt[sec] = sec_cnt.get(sec, 0) + 1
            if len(chosen_idx) >= k:
                break
    if len(chosen_idx) < k:
        chosen_set = set(chosen_idx)
        for idx in df_sorted.index:
            if idx not in chosen_set:
                chosen_idx.append(idx)
                chosen_set.add(idx)
                if len(chosen_idx) >= k:
                    break
    return df_sorted.loc[chosen_idx]


def compute_weights(basket: pd.DataFrame, inv_atr: bool = False) -> np.ndarray:
    n = len(basket)
    if n == 0:
        return np.array([], dtype=float)
    if not inv_atr:
        return np.full(n, 1.0 / n, dtype=float)
    atr = basket["atr20_pct"].fillna(basket["atr20_pct"].median()).fillna(0.03).to_numpy(dtype=float)
    atr_clipped = np.clip(atr, 0.015, 0.060)
    raw = 1.0 / atr_clipped
    return raw / raw.sum()


def score_pool_locked(df: pd.DataFrame, variant: str, apply_user_exclusions: bool = False) -> pd.DataFrame:
    """Exact PREREG_P2_LOCKED.md scoring for C1..C7."""
    g = df.copy()
    excl_mask = g["forensic_excl_pit"].fillna(False)
    if apply_user_exclusions and "user_excl_pit" in g.columns:
        excl_mask = excl_mask | g["user_excl_pit"].fillna(False)
    base_ok = (
        (g["quality_flag"] == "QUALITY_OK")
        & (~excl_mask)
        & (g["adv20_pre_bn"] >= 2.0)
        & (g["adv3m_bn"] >= 2.0)
    )
    pool = g[base_ok].copy()
    if pool.empty:
        return pool

    if variant == "C1":
        pool["score_sel"] = -pool["pb_z"].fillna(999.0)
        pool["score_f"] = pool["score_sel"]
        pool["score_b"] = np.nan
        return pool.sort_values(["score_sel", "ticker"], ascending=[False, True], kind="mergesort")

    if variant in ("C2", "C3"):
        p_ey = pool["ey_pct_sec"].fillna(0.5)
        p_pbz = pct_rank_safe(-pool["pb_z"], ascending=True, fill=0.5)
        p_fs = pct_rank_safe(pool["FSCORE"], ascending=True, fill=0.5)
        p_div = pool["div_min3y_pos"].astype(float).fillna(0.0)
        score_f = 0.35 * p_ey + 0.25 * p_pbz + 0.20 * p_fs + 0.20 * p_div
        pool["score_f"] = score_f
        if variant == "C2":
            pool["score_b"] = np.nan
            pool["score_sel"] = score_f
        else:
            p_lowvol = pct_rank_safe(-pool["atr20_pct"], ascending=True, fill=0.5)
            p_vap = pct_rank_safe(pool["dist_vap3m"], ascending=True, fill=0.5)
            p_dry = pct_rank_safe(-pool["vol_r5"], ascending=True, fill=0.5)
            score_b = 0.40 * p_lowvol + 0.30 * p_vap + 0.30 * p_dry
            pool["score_b"] = score_b
            pool["score_sel"] = 0.70 * score_f + 0.30 * score_b
        return pool.sort_values(["score_sel", "ticker"], ascending=[False, True], kind="mergesort")

    if variant in ("C4", "C5", "C6", "C7"):
        if variant == "C6":
            tight = pool[pool["rating_8l"] <= 2.0]
            if len(tight) >= 8:
                pool = tight.copy()
        p_pbz = pct_rank_safe(-pool["pb_z"], ascending=True, fill=0.5)
        p_lowvol = pct_rank_safe(-pool["atr20_pct"], ascending=True, fill=0.5)
        p_dy = pct_rank_safe(pool["div_yield_min3y"], ascending=True, fill=0.5)
        p_vap = pct_rank_safe(pool["dist_vap3m"], ascending=True, fill=0.5)
        pool["score_f"] = 0.636 * p_pbz + 0.364 * p_dy
        pool["score_b"] = 0.556 * p_lowvol + 0.444 * p_vap
        pool["score_sel"] = 0.35 * p_pbz + 0.25 * p_lowvol + 0.20 * p_dy + 0.20 * p_vap
        return pool.sort_values(["score_sel", "ticker"], ascending=[False, True], kind="mergesort")

    raise ValueError(f"Unknown variant: {variant}")


def _load_forensic_excludes(asof_ts: pd.Timestamp) -> tuple[dict[str, dict], str | None]:
    p = DATA / "forensic_flags.csv"
    if not p.exists():
        return {}, f"forensic_flags.csv không tồn tại tại {p}"
    try:
        ff = pd.read_csv(p)
        ff["date_ns"] = _to_ns(ff["date"])
        active_mask = (ff["severity"].astype(str).str.strip() == "exclude") & (ff["date_ns"] <= asof_ts)
        if "cleared_date" in ff.columns:
            clr_ns = _to_ns(ff["cleared_date"])
            active_mask = active_mask & ~(clr_ns.notna() & (clr_ns <= asof_ts))
        sub = ff[active_mask].copy()
        sub = sub.sort_values(["date_ns"], kind="mergesort")
        out = {}
        for r in sub.itertuples(index=False):
            tk = str(r.ticker).strip().upper()
            if tk not in out:
                out[tk] = {
                    "flag_type": str(getattr(r, "flag_type", "forensic_exclude")),
                    "date": str(pd.Timestamp(r.date_ns).date()),
                    "note": str(getattr(r, "note", "") or "")[:160],
                }
        return out, None
    except Exception as ex:
        return {}, f"lỗi đọc forensic_flags.csv: {ex}"


def build_daily_panel(
    asof_date: str | pd.Timestamp,
    bq_fn: Callable[[str], pd.DataFrame] | None = None,
    universe_pit_table: str = "lithe-record-440915-m9.tav2_mike.universe_pit_q",
) -> tuple[pd.DataFrame, pd.DataFrame, dict[str, Any]]:
    """Build strictly causal panel on `asof_date` + exact legacy C0 DataFrame + audit metadata."""
    asof_ts = pd.Timestamp(asof_date).normalize()
    asof_str = str(asof_ts.date())
    win_start = str((asof_ts - pd.Timedelta(days=450)).date())
    runner, t_src, u_src, tp_src = _sql_sources(bq_fn, universe_pit_table)

    # 1) Universe PIT snapshot on asof
    u_df = runner(f"""
        SELECT u.ticker, u.in_universe, u.quality_flag, u.banned, u.pass_golden_floor, u.rating_8l
        FROM {u_src} u
        WHERE CAST(u.time AS DATE) = DATE '{asof_str}' AND u.in_universe
    """)
    if u_df.empty:
        return pd.DataFrame(), pd.DataFrame(), {"asof": asof_str, "n_universe": 0, "warnings": ["universe_pit_q rỗng"]}

    tickers = sorted(set(u_df["ticker"].astype(str)))
    tl_sql = ",".join(f"'{t}'" for t in tickers)

    # 2) Ticker snapshot on asof
    t_ev = runner(f"""
        SELECT t.ticker, t.ICB_Code, t.Open, t.High, t.Low, t.Close, t.Price, t.Volume,
               t.Close_T1, t.D_RSI, t.Volume_3M_P50, t.VAP3M,
               t.PB, t.PB_MA5Y, t.PB_SD5Y, t.PE,
               t.ROE5Y, t.ROE_Min3Y, t.ROE_Min5Y, t.ROIC5Y, t.FSCORE, t.Dividend_Min3Y
        FROM {t_src} t
        WHERE CAST(t.time AS DATE) = DATE '{asof_str}'
          AND t.ticker IN ({tl_sql})
    """)
    ev_u = t_ev.merge(u_df, on="ticker", how="inner")
    if ev_u.empty:
        return pd.DataFrame(), pd.DataFrame(), {"asof": asof_str, "n_universe": len(u_df), "warnings": ["ticker snapshot rỗng"]}

    ev_u["px_raw"] = ev_u["Price"].fillna(ev_u["Close"])
    ev_u["tv1d_bn"] = ev_u["px_raw"] * ev_u["Volume"] / 1e9
    ev_u["adv3m_bn"] = ev_u["Volume_3M_P50"] * ev_u["px_raw"] / 1e9
    ev_u["pb_z"] = (ev_u["PB"] - ev_u["PB_MA5Y"]) / ev_u["PB_SD5Y"].replace(0, np.nan)
    ev_u["dist_vap3m"] = ev_u["Close"] / ev_u["VAP3M"].replace(0, np.nan) - 1.0

    # 3) Rolling history for causal behavioral & ADV20_pre features
    hist = runner(f"""
        SELECT t.ticker, CAST(t.time AS DATE) AS time,
               t.High, t.Low, t.Close, t.Price, t.Volume, t.Volume_3M_P50
        FROM {t_src} t
        WHERE CAST(t.time AS DATE) BETWEEN DATE '{win_start}' AND DATE '{asof_str}'
          AND (t.ticker IN ({tl_sql}) OR t.ticker = 'VNINDEX')
        ORDER BY t.ticker, t.time
    """)
    hist["time"] = _to_ns(hist["time"])
    vni_h = hist[hist["ticker"] == "VNINDEX"].drop_duplicates("time").sort_values("time").copy()
    vni_h["vni_ret1d"] = vni_h["Close"].pct_change()
    vni_r1_map = dict(zip(vni_h["time"], vni_h["vni_ret1d"]))

    st_h = hist[hist["ticker"] != "VNINDEX"].copy()
    behav_rows = []
    for tk, g in st_h.groupby("ticker", sort=False):
        g = g.drop_duplicates("time").sort_values("time").reset_index(drop=True)
        # Keep rows <= asof_ts
        if g.empty or g["time"].iloc[-1] != asof_ts:
            # Find index matching asof_ts
            g = g[g["time"] <= asof_ts]
            if g.empty or g["time"].iloc[-1] != asof_ts:
                continue
        cl = g["Close"].to_numpy(dtype=float)
        hi = g["High"].to_numpy(dtype=float)
        lo = g["Low"].to_numpy(dtype=float)
        pr = g["Price"].to_numpy(dtype=float)
        vol = g["Volume"].to_numpy(dtype=float)
        v3m = float(g["Volume_3M_P50"].iloc[-1]) if pd.notna(g["Volume_3M_P50"].iloc[-1]) else np.nan
        dts = g["time"].tolist()
        n = len(g)

        prev_cl = np.roll(cl, 1)
        prev_cl[0] = np.nan
        with np.errstate(divide="ignore", invalid="ignore"):
            ret1d = cl / prev_cl - 1.0
            tr_pct = np.maximum.reduce([hi - lo, np.abs(hi - prev_cl), np.abs(lo - prev_cl)]) / np.where(cl > 0, cl, np.nan)
            px_use = np.where(np.isfinite(pr) & (pr > 0), pr, cl)
            tv_raw_bn = px_use * vol / 1e9

        # ADV20_pre strictly over prior 20 rows [n-21 : n-1]
        pre_slice = tv_raw_bn[max(0, n - 21): max(0, n - 1)]
        pre_valid = pre_slice[np.isfinite(pre_slice)]
        adv20_pre_bn = float(np.median(pre_valid)) if len(pre_valid) >= 10 else np.nan

        # ATR20_pct over last 20 rows (count >= 10)
        atr_slice = tr_pct[max(0, n - 20): n]
        atr_valid = atr_slice[np.isfinite(atr_slice)]
        atr20_pct = float(np.mean(atr_valid)) if len(atr_valid) >= 10 else np.nan

        # dd60 over last 60 rows (count >= 20)
        c60 = cl[max(0, n - 60): n]
        c60_v = c60[np.isfinite(c60)]
        dd60 = float(cl[-1] / np.max(c60_v) - 1.0) if (len(c60_v) >= 20 and np.max(c60_v) > 0 and np.isfinite(cl[-1])) else np.nan

        # vol_r5 over last 5 rows (count >= 3)
        v5 = vol[max(0, n - 5): n]
        v5_v = v5[np.isfinite(v5)]
        vol_r5 = float(np.mean(v5_v) / v3m) if (len(v5_v) >= 3 and np.isfinite(v3m) and v3m > 0) else np.nan

        # pit_crash_flag_20d over last 20 rows
        vni_r1 = np.array([float(vni_r1_map.get(d, np.nan)) for d in dts], dtype=float)
        prev_r1 = np.roll(ret1d, 1)
        prev_r1[0] = np.nan
        day_crash = ((ret1d <= -0.06) & ((ret1d - vni_r1) <= -0.05)) | ((ret1d <= -0.065) & (prev_r1 <= -0.065))
        pit_crash_20d = bool(np.any(day_crash[max(0, n - 20): n]))

        behav_rows.append({
            "ticker": tk,
            "adv20_pre_bn": adv20_pre_bn,
            "atr20_pct": atr20_pct,
            "dd60": dd60,
            "vol_r5": vol_r5,
            "pit_crash_flag_20d": pit_crash_20d,
        })
    behav_df = pd.DataFrame(behav_rows)
    pan = ev_u.merge(behav_df, on="ticker", how="left")

    pan["icb4"] = pan["ICB_Code"].apply(_norm_icb4)
    pan["sector_group"] = pan["icb4"].apply(map_sector_group)
    pan["ey"] = np.where((pan["PE"] > 0) & (pan["PE"] <= 200), 1.0 / pan["PE"], np.nan)
    pan["div_min3y_pos"] = pan["Dividend_Min3Y"].fillna(0.0) > 0
    pan["div_yield_min3y"] = np.where(pan["px_raw"] > 0, pan["Dividend_Min3Y"].fillna(0.0) / pan["px_raw"], np.nan)
    pan["adv_cap_vnd"] = 0.10 * (pan["adv20_pre_bn"] * 1e9) * 2.0

    # ey_pct_sec exact parity with p0_build_panel.py (before forensic_excl filter)
    pan["ey_pct_sec"] = np.nan
    elig_mask = (pan["quality_flag"] == "QUALITY_OK") & (pan["adv20_pre_bn"] >= 2.0) & (pan["adv3m_bn"] >= 2.0)
    if elig_mask.any():
        grp = pan[elig_mask]
        cs_pct = grp["ey"].rank(pct=True, method="average")
        sec_counts = grp.groupby("sector_group")["ey"].transform("count")
        sec_pct = grp.groupby("sector_group")["ey"].rank(pct=True, method="average")
        pan.loc[grp.index, "ey_pct_sec"] = np.where(sec_counts >= 5, sec_pct, cs_pct)

    # Governance maps (strictly causal <= asof_ts)
    ff_excl, ff_err = _load_forensic_excludes(asof_ts)
    user_excl_map, user_excl_err = anomaly_gate.capit_user_excluded(asof_str)
    pan["forensic_excl_pit"] = pan["ticker"].isin(set(ff_excl))
    pan["user_excl_pit"] = pan["ticker"].isin(set(user_excl_map))

    # Commodity uptrends
    comm_up = _commodity_uptrend_map(asof_ts)
    pan["comm_key"] = [_assign_commodity_key(tk, icb4) for tk, icb4 in zip(pan["ticker"], pan["icb4"])]
    pan["comm_uptrend"] = [comm_up.get(ck, np.nan) if ck is not None else np.nan for ck in pan["comm_key"]]

    # 4) Legacy C0 from ticker_prune
    tp_df = runner(f"""
        SELECT p.ticker, p.Close, p.Price, p.Volume, p.PB, p.PB_MA5Y, p.PB_SD5Y, p.ROE_Min5Y, p.ROIC5Y, p.FSCORE
        FROM {tp_src} p
        WHERE CAST(p.time AS DATE) = DATE '{asof_str}'
    """)
    if not tp_df.empty:
        tp_df["pb_z"] = (tp_df["PB"] - tp_df["PB_MA5Y"]) / tp_df["PB_SD5Y"].replace(0, np.nan)
        tp_df["tv1d_bn"] = tp_df["Price"].fillna(tp_df["Close"]) * tp_df["Volume"] / 1e9
        c0_pool = tp_df[
            (tp_df["ROE_Min5Y"] >= 0.12)
            & (tp_df["ROIC5Y"] >= 0.10)
            & (tp_df["FSCORE"] >= 6)
            & (tp_df["tv1d_bn"] >= 2.0)
        ].dropna(subset=["pb_z"]).copy()
        c0_pool["forensic_excl_pit"] = c0_pool["ticker"].isin(set(ff_excl))
        c0_pool["user_excl_pit"] = c0_pool["ticker"].isin(set(user_excl_map))
    else:
        c0_pool = pd.DataFrame(columns=["ticker", "pb_z", "forensic_excl_pit", "user_excl_pit"])

    pan = pan.sort_values(["ticker"], kind="mergesort").reset_index(drop=True)
    meta = {
        "asof": asof_str,
        "n_universe": int(len(pan)),
        "ff_excl": ff_excl,
        "ff_err": ff_err,
        "user_excl_map": user_excl_map,
        "user_excl_err": user_excl_err,
    }
    return pan, c0_pool, meta


def _select_c0_from_pool(c0_pool: pd.DataFrame, apply_user_exclusions: bool = False) -> pd.DataFrame:
    if c0_pool.empty:
        return c0_pool
    e = c0_pool.copy()
    if apply_user_exclusions and "user_excl_pit" in e.columns:
        e = e[~e["user_excl_pit"].fillna(False)]
    if e.empty:
        return e
    g_sub = e[e["pb_z"] < -1.0]
    c_sub = e[e["pb_z"] < 0.0]
    pick = g_sub if len(g_sub) >= 3 else (c_sub if len(c_sub) >= 3 else e)
    return pick.sort_values(["pb_z", "ticker"], ascending=[True, True], kind="mergesort").head(15).copy()


def compute_all_variants(
    asof_date: str | pd.Timestamp,
    apply_user_exclusions: bool = True,
    bq_fn: Callable[[str], pd.DataFrame] | None = None,
    universe_pit_table: str = "lithe-record-440915-m9.tav2_mike.universe_pit_q",
) -> dict[str, Any]:
    """Compute selected baskets + weights + metadata for all 8 locked variants C0..C7 on asof_date."""
    pan, c0_pool, meta = build_daily_panel(asof_date, bq_fn=bq_fn, universe_pit_table=universe_pit_table)
    pan_map = pan.set_index("ticker") if not pan.empty else pd.DataFrame()

    variants: dict[str, dict[str, Any]] = {}
    ranked_pools: dict[str, pd.DataFrame] = {}

    c0_pick = _select_c0_from_pool(c0_pool, apply_user_exclusions=apply_user_exclusions)
    if not c0_pick.empty:
        c0_w = compute_weights(c0_pick, inv_atr=False)
        c0_rows = []
        for idx_i, r in enumerate(c0_pick.itertuples(index=False)):
            tk = str(r.ticker)
            sec = str(pan_map.loc[tk, "sector_group"]) if (not pan_map.empty and tk in pan_map.index) else "?"
            c0_rows.append({
                "rank": idx_i + 1,
                "ticker": tk,
                "sector": sec,
                "weight": float(c0_w[idx_i]),
                "pb_z": round(float(r.pb_z), 3) if pd.notna(r.pb_z) else None,
                "score_sel": round(-float(r.pb_z), 4) if pd.notna(r.pb_z) else None,
            })
        variants["C0"] = {"tickers": [x["ticker"] for x in c0_rows], "rows": c0_rows, "recommended_hold_td": RECOMMENDED_HOLD_TD["C0"]}
    else:
        variants["C0"] = {"tickers": [], "rows": [], "recommended_hold_td": RECOMMENDED_HOLD_TD["C0"]}

    for vname, k, mps, inv_a in LOCKED_SPECS:
        if vname == "C0":
            continue
        if pan.empty:
            variants[vname] = {"tickers": [], "rows": [], "recommended_hold_td": RECOMMENDED_HOLD_TD[vname]}
            continue
        ranked = score_pool_locked(pan, vname, apply_user_exclusions=apply_user_exclusions)
        ranked_pools[vname] = ranked
        if ranked.empty:
            variants[vname] = {"tickers": [], "rows": [], "recommended_hold_td": RECOMMENDED_HOLD_TD[vname]}
            continue
        basket = select_with_sector_cap(ranked, k=k, max_per_sec=mps).copy()
        w = compute_weights(basket, inv_atr=inv_a)
        v_rows = []
        for idx_i, (_, row) in enumerate(basket.iterrows()):
            v_rows.append({
                "rank": idx_i + 1,
                "ticker": str(row["ticker"]),
                "sector": str(row["sector_group"]),
                "weight": float(w[idx_i]),
                "pb_z": round(float(row["pb_z"]), 3) if pd.notna(row["pb_z"]) else None,
                "score_sel": round(float(row["score_sel"]), 4) if pd.notna(row["score_sel"]) else None,
            })
        variants[vname] = {"tickers": [x["ticker"] for x in v_rows], "rows": v_rows, "recommended_hold_td": RECOMMENDED_HOLD_TD[vname]}

    # Identify HARD_BLOCK hits relevant to the eligible pool (QOK+liq>=2B or C0 pool)
    ff_excl = meta.get("ff_excl", {})
    user_excl = meta.get("user_excl_map", {})
    pool_tks = set()
    if not pan.empty:
        pool_tks |= set(pan[(pan["quality_flag"] == "QUALITY_OK") & (pan["adv20_pre_bn"] >= 2.0) & (pan["adv3m_bn"] >= 2.0)]["ticker"])
    if not c0_pool.empty:
        pool_tks |= set(c0_pool["ticker"])
    hard_blocked = []
    for tk in sorted(pool_tks):
        reasons = []
        if tk in ff_excl:
            reasons.append(f"FORENSIC[{ff_excl[tk]['flag_type']}]: {ff_excl[tk]['note']}")
        if apply_user_exclusions and tk in user_excl:
            reasons.append(f"USER_EXCL: {user_excl[tk]}")
        if reasons:
            hard_blocked.append({"ticker": tk, "reason": " | ".join(reasons)})

    return {
        "asof": meta["asof"],
        "pan": pan,
        "c0_pool": c0_pool,
        "ranked_pools": ranked_pools,
        "variants": variants,
        "hard_blocked": hard_blocked,
        "meta": meta,
    }


def _load_soft_overlays(asof_str: str) -> dict[str, Any]:
    asof_ts = pd.Timestamp(asof_str)
    # 1) dd_price_zones.json
    dd_latest = {}
    try:
        ddz = json.loads((KB / "dd_price_zones.json").read_text(encoding="utf-8"))
        for e in ddz.get("entries", []):
            tk = e.get("ticker")
            if tk:
                prev = dd_latest.get(tk)
                if prev is None or (e.get("rev", 0), str(e.get("recorded_at", ""))) > (prev.get("rev", 0), str(prev.get("recorded_at", ""))):
                    dd_latest[tk] = e
    except Exception:
        pass

    # 2) anomaly_flags.json + anomaly_clearances.json
    anom_flags = {}
    clear_map = {}
    try:
        anom_flags = json.loads((DATA / "anomaly_flags.json").read_text(encoding="utf-8"))
    except Exception:
        pass
    try:
        cl_list = json.loads((DATA / "anomaly_clearances.json").read_text(encoding="utf-8")).get("clearances", [])
        clear_map = {
            (c["ticker"], c["flag_date"]): c.get("verdict", "CLEARED")
            for c in cl_list
            if pd.Timestamp(c.get("decided_on", "2999-01-01")) <= asof_ts
        }
    except Exception:
        pass

    # 3) insider_flags.json (respect cutoff <= asof)
    insider = anomaly_gate.insider_sell_flagged(asof_str, quiet=True)

    # 4) moat_tags.csv
    moat_map = {}
    try:
        mdf = pd.read_csv(DATA / "moat_tags.csv")
        for r in mdf.itertuples(index=False):
            moat_map[str(r.ticker).strip().upper()] = {
                "moat_tier": str(getattr(r, "moat_tier", "-") or "-"),
                "moat_type": str(getattr(r, "moat_type", "") or ""),
            }
    except Exception:
        pass

    return {
        "dd_latest": dd_latest,
        "anom_flags": anom_flags,
        "clear_map": clear_map,
        "insider": insider,
        "moat_map": moat_map,
    }


def _candidate_card(
    tk: str,
    group: str,
    row: pd.Series | None,
    c4_rank_map: dict[str, int],
    c6_rank_map: dict[str, int],
    c4_score_map: dict[str, float],
    variants: dict[str, dict[str, Any]],
    overlays: dict[str, Any],
    asof_ts: pd.Timestamp,
) -> dict[str, Any]:
    strats = [v for v in STRATEGY_ORDER if tk in set(variants[v]["tickers"])]
    all_vars = [v[0] for v in LOCKED_SPECS if tk in set(variants[v[0]]["tickers"])]
    if strats:
        strat_tag = "[" + "+".join(strats) + "]"
    elif group == "RESERVE_C4":
        strat_tag = "[RES-C4]"
    else:
        strat_tag = "[OTHER]"

    sec = str(row["sector_group"]) if (row is not None and pd.notna(row.get("sector_group"))) else "?"
    sec_vi = SECTOR_VI.get(sec, sec)

    def _f(col, mult=1.0, nd=2):
        if row is None or col not in row or pd.isna(row[col]):
            return None
        return round(float(row[col]) * mult, nd)

    close_v = _f("Close", 1.0, 0)
    px_raw_v = _f("px_raw", 1.0, 0)
    pbz_v = _f("pb_z", 1.0, 2)
    pe_v = _f("PE", 1.0, 1)
    roe_v = _f("ROE5Y", 100.0, 1)
    roic_v = _f("ROIC5Y", 100.0, 1)
    dy_v = _f("div_yield_min3y", 100.0, 1)
    fs_v = int(row["FSCORE"]) if (row is not None and pd.notna(row.get("FSCORE"))) else None
    r8l_v = int(row["rating_8l"]) if (row is not None and pd.notna(row.get("rating_8l"))) else None
    atr_v = _f("atr20_pct", 100.0, 2)
    vap_v = _f("dist_vap3m", 100.0, 1)
    dd60_v = _f("dd60", 100.0, 1)
    rsi_v = _f("D_RSI", 1.0, 2)
    adv20_v = _f("adv20_pre_bn", 1.0, 1)

    moat_info = overlays["moat_map"].get(tk, {})
    moat_tier = moat_info.get("moat_tier")

    # DD zone
    dd_str = None
    dd = overlays["dd_latest"].get(tk)
    if dd:
        ctr = dd.get("center")
        verdict = str(dd.get("skeptic_final", "?"))
        if ctr and float(ctr) > 0 and px_raw_v:
            diff_pct = (px_raw_v / float(ctr) - 1.0) * 100.0
            dd_str = f"DD {verdict} ({diff_pct:+.1f}% vs {float(ctr):,.0f})"
        else:
            dd_str = f"DD {verdict}"

    # Two-Tier Soft Badges ONLY (NEVER exclude!)
    badges = []
    if row is not None and bool(row.get("pit_crash_flag_20d")):
        badges.append("[INFO/CHECK] crash20d <= -25%")
    an_info = overlays["anom_flags"].get(tk)
    if isinstance(an_info, dict) and an_info.get("last_alert"):
        al_str = str(an_info["last_alert"])
        al_dt = pd.Timestamp(al_str)
        age = (asof_ts - al_dt).days
        if 0 <= age <= 30:
            retracted = an_info.get("retracted")
            if isinstance(retracted, dict) and str(retracted.get("on", "9999")) <= str(asof_ts.date()):
                badges.append(f"[INFO] cờ giá đã rút ({al_str})")
            elif (tk, al_str) in overlays["clear_map"]:
                badges.append(f"[INFO] cờ {al_str} đã gỡ ({overlays['clear_map'][(tk, al_str)]})")
            else:
                badges.append(f"[INFO/CHECK] anom_{an_info.get('tier', '')}[{an_info.get('reasons', '')}]@{al_str}")
    ins_info = overlays["insider"].get(tk)
    if isinstance(ins_info, dict):
        badges.append(f"[INFO/CHECK] insider bán [{ins_info.get('reasons', '')}]")
    if row is not None and pd.notna(row.get("comm_key")) and row.get("comm_key") is not None:
        if row.get("comm_uptrend") == 0.0:
            badges.append(f"[INFO] hàng hóa {row['comm_key']} yếu")
        elif row.get("comm_uptrend") == 1.0:
            badges.append(f"HH {row['comm_key']}:UP")

    gov_action = "INFO_CHECK" if any("[INFO/CHECK]" in b for b in badges) else "ALLOW"

    bits = [sec_vi]
    if pbz_v is not None:
        bits.append(f"PBz {pbz_v:+.2f}")
    if pe_v is not None:
        bits.append(f"PE {pe_v:.1f}")
    if roe_v is not None:
        bits.append(f"ROE5y {roe_v:.0f}%")
    if dy_v is not None and dy_v > 0:
        bits.append(f"DY {dy_v:.1f}%")
    if r8l_v is not None:
        bits.append(f"8L={r8l_v}")
    elif fs_v is not None:
        bits.append(f"FS={fs_v}")
    if atr_v is not None:
        bits.append(f"ATR {atr_v:.1f}%")
    if vap_v is not None:
        bits.append(f"VAP {vap_v:+.0f}%")
    if moat_tier and moat_tier != "-":
        bits.append(f"Moat {moat_tier}")
    if dd_str:
        bits.append(dd_str)
    brief_note = " · ".join(bits)

    return {
        "ticker": tk,
        "group": group,
        "strategies": strats,
        "all_variants": all_vars,
        "strategy_tag": strat_tag,
        "c4_rank": c4_rank_map.get(tk),
        "c6_rank": c6_rank_map.get(tk),
        "c4_score": round(c4_score_map[tk], 3) if tk in c4_score_map else None,
        "sector": sec,
        "sector_vi": sec_vi,
        "recommended_hold_td": RECOMMENDED_HOLD_TD["C4" if "C4" in strats or not strats else strats[0]],
        "governance_action": gov_action,
        "soft_badges": badges,
        "brief_note": brief_note,
        "metrics": {
            "close": close_v,
            "px_raw": px_raw_v,
            "pb_z": pbz_v,
            "pe": pe_v,
            "roe5y_pct": roe_v,
            "roic5y_pct": roic_v,
            "fscore": fs_v,
            "div_y3y_pct": dy_v,
            "rating_8l": r8l_v,
            "atr20_pct": atr_v,
            "dist_vap3m_pct": vap_v,
            "dd60_pct": dd60_v,
            "d_rsi": rsi_v,
            "adv20_pre_bn": adv20_v,
            "moat_tier": moat_tier,
            "dd_zone": dd_str,
        },
    }


def build_capit_v2_menu(
    asof_date: str | pd.Timestamp,
    primary: str = "C4",
    secondary: str = "C6",
    n_reserve: int = 5,
    apply_user_exclusions: bool = True,
    bq_fn: Callable[[str], pd.DataFrame] | None = None,
    universe_pit_table: str = "lithe-record-440915-m9.tav2_mike.universe_pit_q",
) -> dict[str, Any]:
    """Build complete structured selection menu (C4 Primary + C6 Secondary + Reserve + Legacy C0)."""
    res = compute_all_variants(
        asof_date,
        apply_user_exclusions=apply_user_exclusions,
        bq_fn=bq_fn,
        universe_pit_table=universe_pit_table,
    )
    asof_str = res["asof"]
    asof_ts = pd.Timestamp(asof_str)
    pan = res["pan"]
    pan_map = pan.set_index("ticker") if not pan.empty else pd.DataFrame()
    variants = res["variants"]
    ranked_pools = res["ranked_pools"]

    primary_tks = list(variants[primary]["tickers"])
    secondary_tks = list(variants[secondary]["tickers"])
    c0_tks = list(variants["C0"]["tickers"])

    ranked_p = ranked_pools.get(primary, pd.DataFrame())
    exclude_res = set(primary_tks) | set(secondary_tks)
    if not ranked_p.empty:
        res_df = ranked_p[~ranked_p["ticker"].isin(exclude_res)].head(n_reserve)
        reserve_tks = res_df["ticker"].astype(str).tolist()
    else:
        reserve_tks = []

    c4_rank_map = {str(tk): i + 1 for i, tk in enumerate(ranked_p["ticker"].tolist())} if not ranked_p.empty else {}
    c4_score_map = {str(r["ticker"]): float(r["score_sel"]) for _, r in ranked_p.iterrows()} if not ranked_p.empty else {}
    ranked_s = ranked_pools.get(secondary, pd.DataFrame())
    c6_rank_map = {str(tk): i + 1 for i, tk in enumerate(ranked_s["ticker"].tolist())} if not ranked_s.empty else {}

    overlays = _load_soft_overlays(asof_str)

    # Ordered menu:
    # 1) PRIMARY_C4 (Top-8 C4)
    # 2) ALT_C6 (in C6 \ C4)
    # 3) RESERVE_C4 (next n_reserve from C4 ranked pool)
    # 4) LEGACY_C0_EXTRA (up to 6 tickers in C0 not yet listed)
    ordered_specs: list[tuple[str, str]] = []
    seen = set()
    for tk in primary_tks:
        ordered_specs.append((tk, "PRIMARY_C4"))
        seen.add(tk)
    for tk in secondary_tks:
        if tk not in seen:
            ordered_specs.append((tk, "ALT_C6"))
            seen.add(tk)
    for tk in reserve_tks:
        if tk not in seen:
            ordered_specs.append((tk, "RESERVE_C4"))
            seen.add(tk)
    for tk in c0_tks:
        if tk not in seen:
            ordered_specs.append((tk, "LEGACY_C0_EXTRA"))
            seen.add(tk)

    candidates = []
    for tk, grp in ordered_specs:
        row = pan_map.loc[tk] if (not pan_map.empty and tk in pan_map.index) else None
        candidates.append(_candidate_card(
            tk, grp, row, c4_rank_map, c6_rank_map, c4_score_map, variants, overlays, asof_ts
        ))

    union_tks = sorted(set(primary_tks) | set(secondary_tks) | set(reserve_tks) | set(c0_tks))
    soft_flagged = {c["ticker"]: c["soft_badges"] for c in candidates if c["governance_action"] == "INFO_CHECK"}

    return {
        "asof": asof_str,
        "primary_variant": primary,
        "secondary_variant": secondary,
        "live_default_hold_td": LIVE_DEFAULT_HOLD_TD,
        "recommended_hold_by_variant": dict(RECOMMENDED_HOLD_TD),
        "exit_timing_notes": dict(EXIT_TIMING_NOTES),
        "primary_tickers": primary_tks,
        "secondary_tickers": secondary_tks,
        "reserve_tickers": reserve_tks,
        "legacy_c0_tickers": c0_tks,
        "union_tickers": union_tks,
        "candidates": candidates,
        "hard_blocked": res["hard_blocked"],
        "soft_flagged": soft_flagged,
        "variants_summary": {
            v: {
                "tickers": variants[v]["tickers"],
                "n": len(variants[v]["tickers"]),
                "recommended_hold_td": variants[v]["recommended_hold_td"],
            }
            for v in [x[0] for x in LOCKED_SPECS]
        },
        "warnings": [w for w in (res["meta"].get("ff_err"), res["meta"].get("user_excl_err")) if w],
    }


def format_menu_markdown(
    menu: dict[str, Any],
    caps_total: dict[str, float] | None = None,
    slot_targets: dict[str, dict[str, Any]] | None = None,
) -> str:
    """Render detailed Markdown candidate selection section for golive_v23_recommendations_<END>.md."""
    if not menu or not menu.get("candidates"):
        return ""
    lines = []
    p_v = menu.get("primary_variant", "C4")
    s_v = menu.get("secondary_variant", "C6")
    holds = menu.get("recommended_hold_by_variant") or {}
    notes = menu.get("exit_timing_notes") or {}

    lines.append(f"\n### Menu Chọn Lọc Ứng Viên CAPIT v2 (`{p_v}` ưu tiên · `{s_v}` chọn thêm · Dự phòng)\n")
    lines.append(f"- **Mặc định khuyến nghị (`{p_v}` Top-{len(menu.get('primary_tickers', []))})**: {', '.join(menu.get('primary_tickers', []))}")
    c6_only = [c["ticker"] for c in menu["candidates"] if c["group"] == "ALT_C6"]
    lines.append(f"- **Bổ sung `{s_v}` (`8L <= 2.0`, ngoài `{p_v}`)**: {', '.join(c6_only) if c6_only else '(trùng hết với ' + p_v + ')'}")
    lines.append(f"- **Dự phòng `{p_v}` (`Reserve`)**: {', '.join(menu.get('reserve_tickers', [])) or '-'}")
    lines.append(f"- **Mốc chốt kết quả tối ưu (P3 audit)**: "
                 f"`{p_v}` **{holds.get(p_v, 60)}td** ({notes.get(p_v, '')}); "
                 f"`{s_v}` **{holds.get(s_v, 60)}td** ({notes.get(s_v, '')}).")
    if slot_targets:
        parts = []
        for a in sorted(slot_targets):
            by_k = (slot_targets[a] or {}).get("slot_target_by_k") or {}
            if by_k:
                k_str = " / ".join(f"K={k}:{v/1e6:,.1f}tr" for k, v in sorted(by_k.items(), key=lambda x: int(x[0])))
                parts.append(f"{a} ({k_str})")
        if parts:
            lines.append("- **VND/slot theo số mã anh chốt (K=6/7/8)**: " + " · ".join(parts))

    lines.append("\n| Nhóm | Mã | Chiến lược | Hold | Ngành | Tóm tắt cơ bản & kỹ thuật | Cờ / Lưu ý | Trần %ADV fleet |")
    lines.append("|---|---|---|---:|---|---|---|---|")
    for c in menu["candidates"]:
        tk = c["ticker"]
        grp_lbl = {
            "PRIMARY_C4": f"Ưu tiên {p_v}",
            "ALT_C6": f"Chọn thêm {s_v}",
            "RESERVE_C4": f"Dự phòng {p_v}",
            "LEGACY_C0_EXTRA": "C0 cũ",
        }.get(c["group"], c["group"])
        badge_s = " ; ".join(c["soft_badges"]) if c["soft_badges"] else "Sạch"
        cap_s = f"{caps_total[tk]/1e6:,.0f}tr" if (caps_total and tk in caps_total) else "-"
        lines.append(f"| {grp_lbl} | **{tk}** | `{c['strategy_tag']}` | {c['recommended_hold_td']}td | {c['sector_vi']} | {c['brief_note']} | {badge_s} | {cap_s} |")

    if menu.get("hard_blocked"):
        lines.append("\n- ⛔ **Loại cứng `[HARD_BLOCK]`** (bằng chứng forensic/user): " +
                     "; ".join(f"{b['ticker']} ({b['reason']})" for b in menu["hard_blocked"]))
    return "\n".join(lines)


def format_menu_plan_block(menu: dict[str, Any], max_reserve: int = 5) -> str:
    """Render concise Vietnamese Telegram/Discord selection block for send_plan_report.sh."""
    if not menu or not menu.get("candidates"):
        return ""
    p_v = menu.get("primary_variant", "C4")
    s_v = menu.get("secondary_variant", "C6")
    holds = menu.get("recommended_hold_by_variant") or {}

    lines = [
        f"**🎯 ỨNG VIÊN CAPIT ({p_v} ưu tiên · {s_v} chọn thêm · Dự phòng)**",
        f"_Hold tối ưu (P3): {p_v} **{holds.get(p_v, 60)}td** · {s_v} **{holds.get(s_v, 60)}td** · C0 **{holds.get('C0', 60)}td** (stop-exempt). Chốt 6–8 mã; toàn bộ {p_v}/{s_v}/Reserve đã cấp trần %ADV._",
    ]

    prim = [c for c in menu["candidates"] if c["group"] == "PRIMARY_C4"]
    alt6 = [c for c in menu["candidates"] if c["group"] == "ALT_C6"]
    resv = [c for c in menu["candidates"] if c["group"] == "RESERVE_C4"][:max_reserve]
    c0x = [c for c in menu["candidates"] if c["group"] == "LEGACY_C0_EXTRA"][:4]

    if prim:
        lines.append(f"⭐ **Ưu tiên {p_v} ({len(prim)} mã — mặc định đề xuất mua):**")
        for c in prim:
            chk = [b for b in c["soft_badges"] if "[INFO/CHECK]" in b or "DD " in str(c["metrics"].get("dd_zone") or "")]
            extra = f" · {' | '.join(b for b in c['soft_badges'] if '[INFO/CHECK]' in b)}" if any("[INFO/CHECK]" in b for b in c["soft_badges"]) else ""
            lines.append(f"   • **{c['ticker']}** `{c['strategy_tag']}` — {c['brief_note']}{extra}")
    if alt6:
        lines.append(f"➕ **Chọn thêm từ {s_v} (`8L<=2`, ngoài {p_v}):**")
        for c in alt6:
            extra = f" · {' | '.join(b for b in c['soft_badges'] if '[INFO/CHECK]' in b)}" if any("[INFO/CHECK]" in b for b in c["soft_badges"]) else ""
            lines.append(f"   • **{c['ticker']}** `{c['strategy_tag']}` — {c['brief_note']}{extra}")
    if resv:
        lines.append("🔄 **Dự phòng (nếu thay mã hoặc thiếu thanh khoản):** " +
                     " · ".join(f"**{c['ticker']}** `[RES]` ({c['sector_vi']}, PBz {c['metrics']['pb_z']:+.1f}, ATR {c['metrics']['atr20_pct']:.1f}%)"
                                if c['metrics']['pb_z'] is not None and c['metrics']['atr20_pct'] is not None
                                else f"**{c['ticker']}** `[RES]` ({c['sector_vi']})" for c in resv))
    if c0x:
        lines.append("ℹ️ **C0 cũ (chỉ nằm ở C0, shadow theo dõi):** " +
                     ", ".join(f"{c['ticker']}{'[CHECK]' if c['governance_action']=='INFO_CHECK' else ''}" for c in c0x))
    if menu.get("hard_blocked"):
        lines.append("⛔ **Loại cứng `[HARD_BLOCK]`:** " +
                     "; ".join(f"{b['ticker']} ({b['reason'][:90]})" for b in menu["hard_blocked"]))
    return "\n".join(lines)
