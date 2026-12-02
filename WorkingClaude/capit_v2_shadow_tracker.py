#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
capit_v2_shadow_tracker.py — Multi-Variant CAPIT Paper Shadow Tracker (C0..C7 + Multi-Horizon Checkpoints).

Paper-only research/forward validation tracker running independently of legacy pt_capitulation_shadow.py
and NEVER touching production plans, golive_recommend_v23 artifacts, or capit_episode.json.

Features:
  - Tracks ALL 8 locked variants (C0..C7) simultaneously on 1B VND notional paper capital per variant.
  - Strict PIT causality: reads local data/bq_cache (ticker, universe_pit_q, vnindex_5state_dt5g_live)
    and computes top-250 oversold breadth >= 0.31 matching golive_recommend_v23.py.
  - Freezes basket at signal date t Close via capit_select_v2.compute_all_variants(t, apply_user_exclusions=False)
    (and logs any active user exclusions as metadata for transparent live vs research comparison).
  - Enters on Open(t+1) with 0.50% buy cost; marks to market daily on Close; exits DEPLOYED sleeve
    to CASH on Open(t + H* + 2) with 0.60% sell cost (H* = 60td per P3 audit).
  - Separately tracks multi-horizon & regime checkpoints (H20, H30, H45, H60, H80, H90, NEUTRAL_CAP60)
    up to T+90 even after the main sleeve rotates back to CASH at T+60.
  - Fully idempotent incremental advances, atomic file writes (tmp + os.replace), and --replay-from / --state-dir support.
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import sys
from pathlib import Path
from typing import Any

os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

import duckdb
import numpy as np
import pandas as pd

WORKDIR = Path("/home/trido/thanhdt/WorkingClaude")
if str(WORKDIR) not in sys.path:
    sys.path.insert(0, str(WORKDIR))

import capit_select_v2 as cs  # noqa: E402
from deposit_rate_vn import deposit_events_df  # noqa: E402

CACHE = WORKDIR / "data" / "bq_cache"
DEFAULT_STATE_DIR = WORKDIR / "data"

VARIANTS = [v[0] for v in cs.LOCKED_SPECS]
NAV_BASIS = 1_000_000_000.0
BASE_BUY_COST = 0.0050
BASE_SELL_COST = 0.0060
WASHOUT_GATE = cs.WASHOUT_GATE
CHECKPOINT_HORIZONS = list(cs.SHADOW_CHECK_HORIZONS)


def _atomic_write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(f".{path.name}.{os.getpid()}.tmp")
    with open(tmp, "w", encoding="utf-8") as f:
        f.write(text)
    os.replace(tmp, path)


def _atomic_write_df(path: Path, df: pd.DataFrame) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(f".{path.name}.{os.getpid()}.tmp")
    df.to_csv(tmp, index=False)
    os.replace(tmp, path)


def _load_market_feeds(start_date: str | None = None) -> tuple[pd.DataFrame, dict[tuple[str, str], dict[str, float]]]:
    """Load PIT breadth, DT5G, VNINDEX calendar + daily Open/Low/Close from local bq_cache."""
    t_glob = str(CACHE / "ticker" / "*.parquet")
    u_glob = str(CACHE / "universe_pit_q" / "*.parquet")
    con = duckdb.connect(":memory:")
    con.execute("SET threads=1;")
    try:
        t_max = con.execute(f"SELECT MAX(CAST(time AS DATE)) FROM read_parquet('{t_glob}') WHERE Close > 0").fetchone()[0]
        u_max = con.execute(f"SELECT MAX(CAST(time AS DATE)) FROM read_parquet('{u_glob}', union_by_name=true)").fetchone()[0]
        max_date = min(pd.Timestamp(t_max), pd.Timestamp(u_max))
        max_str = str(max_date.date())

        cal_where = f"AND CAST(t.time AS DATE) >= DATE '{start_date}'" if start_date else ""
        # Compute exact top-250 PIT breadth on full calendar (back 45d buffer if start_date given)
        br_df = con.execute(f"""
            WITH base AS (
                SELECT CAST(t.time AS DATE) AS time, t.ticker, t.D_RSI,
                       t.Volume_3M_P50 * COALESCE(t.Price, t.Close) AS liq
                FROM read_parquet('{t_glob}') t
                JOIN read_parquet('{u_glob}', union_by_name=true) u
                  ON u.ticker = t.ticker AND CAST(u.time AS DATE) = CAST(t.time AS DATE) AND u.in_universe
                WHERE CAST(t.time AS DATE) <= DATE '{max_str}'
                  AND t.Close_T1 > 0
                  {cal_where}
            ),
            r AS (
                SELECT time, D_RSI,
                       ROW_NUMBER() OVER (PARTITION BY time ORDER BY liq DESC NULLS LAST, ticker ASC) AS rn
                FROM base
            )
            SELECT time, AVG(CASE WHEN D_RSI < 0.3 THEN 1.0 ELSE 0.0 END) AS br_pit, COUNT(*) AS n_top
            FROM r WHERE rn <= {cs.CAPIT_TOPN}
            GROUP BY time ORDER BY time
        """).df()
        br_df["time"] = pd.to_datetime(br_df["time"]).dt.strftime("%Y-%m-%d")

        px_where = f"WHERE CAST(time AS DATE) BETWEEN DATE '{start_date}' AND DATE '{max_str}'" if start_date else f"WHERE CAST(time AS DATE) <= DATE '{max_str}'"
        px_df = con.execute(f"""
            SELECT ticker, CAST(time AS DATE) AS time, Open, Low, Close
            FROM read_parquet('{t_glob}')
            {px_where}
            ORDER BY time, ticker
        """).df()
        px_df["time"] = pd.to_datetime(px_df["time"]).dt.strftime("%Y-%m-%d")
    finally:
        con.close()

    dt5g = pd.read_parquet(CACHE / "vnindex_5state_dt5g_live.parquet")
    dt5g["time"] = pd.to_datetime(dt5g["time"]).dt.strftime("%Y-%m-%d")
    br_df = br_df.merge(dt5g[["time", "state"]], on="time", how="left")
    br_df["state"] = br_df["state"].fillna(3).astype(int)

    px_map: dict[tuple[str, str], dict[str, float]] = {}
    for r in px_df.itertuples(index=False):
        o = float(r.Open) if pd.notna(r.Open) and r.Open > 0 else np.nan
        l = float(r.Low) if pd.notna(r.Low) and r.Low > 0 else np.nan
        c = float(r.Close) if pd.notna(r.Close) and r.Close > 0 else np.nan
        px_map[(r.time, r.ticker)] = {"Open": o, "Low": l, "Close": c}

    return br_df, px_map


def _deposit_rate_lookup(dep_ev: pd.DataFrame, date_str: str) -> float:
    ts = pd.Timestamp(date_str)
    sub = dep_ev[dep_ev["time"] <= ts]
    return float(sub["deposit_rate"].iloc[-1]) / 100.0 if not sub.empty else 0.065


def _empty_state() -> dict[str, Any]:
    variants = {}
    for v in VARIANTS:
        variants[v] = {
            "mode": "CASH",           # CASH | DEPLOYED
            "nav": NAV_BASIS,
            "cash": NAV_BASIS,
            "pending_entry": None,    # {signal_date, weights:{tk:w}, n_slots, target_hold_td, sector_map}
            "active_episode": None,   # {ep_id, signal_date, entry_date, entry_nav, sess_offset, target_hold_td, positions:{tk:{shares,entry_px,last_close}}, peak_close_mdd, intra_low_mdd}
            "n_episodes_completed": 0,
            "last_exit": None,
        }
    return {
        "schema": "capit_v2_shadow_v1",
        "nav_basis": NAV_BASIS,
        "buy_cost": BASE_BUY_COST,
        "sell_cost": BASE_SELL_COST,
        "washout_gate": WASHOUT_GATE,
        "last_date": None,
        "session_dates": [],
        "variants": variants,
        "open_checkpoints": [],  # Active multi-horizon checkpoint cohorts up to T+90
    }


def _paths(state_dir: Path) -> dict[str, Path]:
    return {
        "state": state_dir / "capit_v2_shadow_state.json",
        "daily": state_dir / "capit_v2_shadow_daily.csv",
        "variants_daily": state_dir / "capit_v2_shadow_variants_daily.csv",
        "baskets": state_dir / "capit_v2_shadow_baskets.csv",
        "checkpoints": state_dir / "capit_v2_shadow_checkpoints.csv",
    }


def _append_or_init_csv(path: Path, new_rows: list[dict[str, Any]], cols: list[str], reset: bool = False) -> None:
    if not new_rows and path.exists() and not reset:
        return
    new_df = pd.DataFrame(new_rows, columns=cols)
    if path.exists() and not reset:
        old_df = pd.read_csv(path)
        comb = pd.concat([old_df, new_df], ignore_index=True)
    else:
        comb = new_df
    _atomic_write_df(path, comb)


def advance(
    state_dir: Path = DEFAULT_STATE_DIR,
    replay_from: str | None = None,
    max_date: str | None = None,
) -> dict[str, Any]:
    paths = _paths(state_dir)
    reset = replay_from is not None or not paths["state"].exists()
    if reset:
        stt = _empty_state()
    else:
        stt = json.loads(paths["state"].read_text(encoding="utf-8"))

    # Load market data starting cleanly from earliest needed date
    fetch_start = replay_from
    if not reset and stt.get("last_date"):
        # Start from slightly before last_date to preserve MTM fallback if needed
        fetch_start = str((pd.Timestamp(stt["last_date"]) - pd.Timedelta(days=10)).date())

    cal_df, px_map = _load_market_feeds(start_date=fetch_start)
    if max_date:
        cal_df = cal_df[cal_df["time"] <= max_date].reset_index(drop=True)
    if cal_df.empty:
        return {"status": "empty_calendar", "last_date": stt.get("last_date"), "processed": 0}

    last_done = stt.get("last_date")
    todo_df = cal_df[cal_df["time"] > last_done].reset_index(drop=True) if last_done else cal_df
    if replay_from:
        todo_df = todo_df[todo_df["time"] >= replay_from].reset_index(drop=True)
    if todo_df.empty:
        return {"status": "no_op", "last_date": last_done, "processed": 0, "state": stt}

    dep_ev = deposit_events_df().sort_values("time")
    dep_ev["time"] = pd.to_datetime(dep_ev["time"]).dt.normalize()

    daily_rows: list[dict[str, Any]] = []
    var_daily_rows: list[dict[str, Any]] = []
    basket_rows: list[dict[str, Any]] = []
    ckpt_rows: list[dict[str, Any]] = []

    for row in todo_df.itertuples(index=False):
        d_str = str(row.time)
        br_pit = float(row.br_pit)
        dt5g_state = int(row.state)
        dep_ann = _deposit_rate_lookup(dep_ev, d_str)
        sig_today = bool(br_pit >= WASHOUT_GATE)

        # Track cumulative trading sessions seen
        sess_dates = stt["session_dates"]
        sess_dates.append(d_str)
        sess_idx = len(sess_dates) - 1
        sess_pos_map = {ds: idx for idx, ds in enumerate(sess_dates)}

        # ---- Phase A: Open-of-day execution (entries from t-1 signal + H* exits + checkpoint exits) ----
        for v in VARIANTS:
            vst = stt["variants"][v]

            # 1) Pending entry execution at Open(d_str)
            pe = vst.get("pending_entry")
            if pe is not None and vst["mode"] == "CASH":
                weights: dict[str, float] = pe["weights"]
                pre_cash = float(vst["cash"])
                positions = {}
                cash_rem = 0.0
                for tk, w in weights.items():
                    alloc = pre_cash * float(w)
                    px_rec = px_map.get((d_str, tk), {})
                    en_px = px_rec.get("Open", np.nan)
                    if not np.isfinite(en_px) or en_px <= 0:
                        en_px = px_rec.get("Close", np.nan)
                    if np.isfinite(en_px) and en_px > 0:
                        eff_px = en_px * (1.0 + BASE_BUY_COST)
                        sh = alloc / eff_px
                        positions[tk] = {"shares": sh, "entry_px": en_px, "last_close": en_px, "weight": float(w)}
                    else:
                        cash_rem += alloc
                if positions:
                    # Store entry_nav = pre_cash (post-cost basis so ret = mtm / pre_cash - 1 matches buy+sell net)
                    ep_id = f"{v}_{pe['signal_date']}"
                    vst["mode"] = "DEPLOYED"
                    vst["cash"] = cash_rem
                    vst["pending_entry"] = None
                    vst["active_episode"] = {
                        "ep_id": ep_id,
                        "signal_date": pe["signal_date"],
                        "entry_date": d_str,
                        "entry_nav": pre_cash,
                        "target_hold_td": int(pe["target_hold_td"]),
                        "positions": positions,
                        "intra_low_mdd": 0.0,
                        "close_mdd": 0.0,
                    }
                    # Add multi-horizon checkpoint cohort (tracks 20/30/45/60/80/90 + NEUTRAL_CAP60 independently up to T+90)
                    stt["open_checkpoints"].append({
                        "ep_id": ep_id,
                        "variant": v,
                        "signal_date": pe["signal_date"],
                        "entry_date": d_str,
                        "positions": {tk: {"shares": p["shares"], "entry_px": p["entry_px"], "last_close": p["entry_px"]} for tk, p in positions.items()},
                        "entry_basis": pre_cash - cash_rem,
                        "cash_hurdle_ann": dep_ann,
                        "done_rules": [],
                        "neutral_triggered_on": None,
                        "neutral_exit_pending": False,
                        "intra_low_mdd": 0.0,
                    })
                    for tk, p in positions.items():
                        basket_rows.append({
                            "signal_date": pe["signal_date"],
                            "entry_date": d_str,
                            "variant": v,
                            "ticker": tk,
                            "sector": pe.get("sector_map", {}).get(tk, "?"),
                            "weight": round(p["weight"], 6),
                            "entry_px": round(p["entry_px"], 2),
                            "shares": round(p["shares"], 4),
                            "user_excluded_live": bool(tk in pe.get("user_excl_tks", [])),
                        })

            # 2) Scheduled exit at Open(d_str) when sess_offset == target_hold_td + 2
            ep = vst.get("active_episode")
            if ep is not None and vst["mode"] == "DEPLOYED":
                sig_pos = sess_pos_map.get(ep["signal_date"])
                sess_off = (sess_idx - sig_pos) if sig_pos is not None else 0
                if sess_off >= ep["target_hold_td"] + 2:
                    proceeds = 0.0
                    for tk, p in ep["positions"].items():
                        px_rec = px_map.get((d_str, tk), {})
                        ex_px = px_rec.get("Open", np.nan)
                        if not np.isfinite(ex_px) or ex_px <= 0:
                            cl_fb = px_rec.get("Close", np.nan)
                            ex_px = cl_fb if (np.isfinite(cl_fb) and cl_fb > 0) else p["last_close"]
                        proceeds += p["shares"] * ex_px * (1.0 - BASE_SELL_COST)
                    final_nav = float(vst["cash"]) + proceeds
                    ep_ret = final_nav / ep["entry_nav"] - 1.0
                    vst["last_exit"] = {
                        "ep_id": ep["ep_id"],
                        "signal_date": ep["signal_date"],
                        "entry_date": ep["entry_date"],
                        "exit_date": d_str,
                        "hold_td": ep["target_hold_td"],
                        "net_ret": round(ep_ret, 6),
                        "intra_low_mdd": round(ep["intra_low_mdd"], 6),
                    }
                    vst["mode"] = "CASH"
                    vst["cash"] = final_nav
                    vst["nav"] = final_nav
                    vst["active_episode"] = None
                    vst["n_episodes_completed"] = int(vst["n_episodes_completed"]) + 1

        # 3) Advance open_checkpoints for Open exits (NEUTRAL trigger from previous close OR fixed horizons 20/30/45/60/80/90)
        still_open_ckpts = []
        for ck in stt["open_checkpoints"]:
            sig_pos = sess_pos_map.get(ck["signal_date"])
            sess_off = (sess_idx - sig_pos) if sig_pos is not None else 0

            # Compute proceeds if any checkpoint exits today at Open(d_str)
            def _exit_open_ret() -> tuple[float, float]:
                val = 0.0
                for tk, p in ck["positions"].items():
                    px_rec = px_map.get((d_str, tk), {})
                    ex_px = px_rec.get("Open", np.nan)
                    if not np.isfinite(ex_px) or ex_px <= 0:
                        cl_fb = px_rec.get("Close", np.nan)
                        ex_px = cl_fb if (np.isfinite(cl_fb) and cl_fb > 0) else p["last_close"]
                    val += p["shares"] * ex_px * (1.0 - BASE_SELL_COST)
                return val, (val / ck["entry_basis"] - 1.0 if ck["entry_basis"] > 0 else 0.0)

            if ck.get("neutral_exit_pending") and "NEUTRAL_CAP60" not in ck["done_rules"]:
                _, r_net = _exit_open_ret()
                en_pos = sess_pos_map.get(ck["entry_date"], sess_idx)
                h_act = max(1, (sess_idx - en_pos) - 1)
                cash_h = (1.0 + ck["cash_hurdle_ann"]) ** (h_act / 252.0) - 1.0
                ckpt_rows.append({
                    "ep_id": ck["ep_id"], "variant": ck["variant"],
                    "signal_date": ck["signal_date"], "entry_date": ck["entry_date"],
                    "exit_date": d_str, "rule": "NEUTRAL_CAP60", "hold_td": h_act,
                    "net_ret": round(r_net, 6), "cash_hurdle": round(cash_h, 6),
                    "excess_cash": round(r_net - cash_h, 6),
                    "intra_low_mdd": round(ck["intra_low_mdd"], 6),
                })
                ck["done_rules"].append("NEUTRAL_CAP60")
                ck["neutral_exit_pending"] = False

            for h in CHECKPOINT_HORIZONS:
                rname = f"H{h}"
                if rname not in ck["done_rules"] and sess_off >= h + 2:
                    _, r_net = _exit_open_ret()
                    cash_h = (1.0 + ck["cash_hurdle_ann"]) ** (h / 252.0) - 1.0
                    ckpt_rows.append({
                        "ep_id": ck["ep_id"], "variant": ck["variant"],
                        "signal_date": ck["signal_date"], "entry_date": ck["entry_date"],
                        "exit_date": d_str, "rule": rname, "hold_td": h,
                        "net_ret": round(r_net, 6), "cash_hurdle": round(cash_h, 6),
                        "excess_cash": round(r_net - cash_h, 6),
                        "intra_low_mdd": round(ck["intra_low_mdd"], 6),
                    })
                    ck["done_rules"].append(rname)

            # Fallback NEUTRAL_CAP60 at H60 if DT5G never reached >=3 before H60
            if "NEUTRAL_CAP60" not in ck["done_rules"] and sess_off >= 62:
                _, r_net = _exit_open_ret()
                cash_h = (1.0 + ck["cash_hurdle_ann"]) ** (60.0 / 252.0) - 1.0
                ckpt_rows.append({
                    "ep_id": ck["ep_id"], "variant": ck["variant"],
                    "signal_date": ck["signal_date"], "entry_date": ck["entry_date"],
                    "exit_date": d_str, "rule": "NEUTRAL_CAP60", "hold_td": 60,
                    "net_ret": round(r_net, 6), "cash_hurdle": round(cash_h, 6),
                    "excess_cash": round(r_net - cash_h, 6),
                    "intra_low_mdd": round(ck["intra_low_mdd"], 6),
                })
                ck["done_rules"].append("NEUTRAL_CAP60")

            # MTM update at Close(d_str) for checkpoint cohort
            mtm_low = 0.0
            for tk, p in ck["positions"].items():
                px_rec = px_map.get((d_str, tk), {})
                cl = px_rec.get("Close", np.nan)
                lo = px_rec.get("Low", np.nan)
                if np.isfinite(cl) and cl > 0:
                    p["last_close"] = cl
                use_lo = lo if (np.isfinite(lo) and lo > 0) else p["last_close"]
                mtm_low += p["shares"] * use_lo
            if ck["entry_basis"] > 0:
                ck["intra_low_mdd"] = min(float(ck["intra_low_mdd"]), mtm_low / ck["entry_basis"] - 1.0)

            en_pos = sess_pos_map.get(ck["entry_date"], sess_idx)
            held_from_entry = sess_idx - en_pos
            if "NEUTRAL_CAP60" not in ck["done_rules"] and held_from_entry >= 10 and dt5g_state >= 3:
                ck["neutral_exit_pending"] = True

            # Retire checkpoint cohort once H90 and NEUTRAL_CAP60 are done
            if "H90" in ck["done_rules"] and "NEUTRAL_CAP60" in ck["done_rules"]:
                continue
            still_open_ckpts.append(ck)
        stt["open_checkpoints"] = still_open_ckpts

        # ---- Phase B: Close-of-day Mark-to-Market + Cash Deposit Accrual ----
        for v in VARIANTS:
            vst = stt["variants"][v]
            ep = vst.get("active_episode")
            if vst["mode"] == "DEPLOYED" and ep is not None:
                mtm_close = 0.0
                mtm_low = 0.0
                for tk, p in ep["positions"].items():
                    px_rec = px_map.get((d_str, tk), {})
                    cl = px_rec.get("Close", np.nan)
                    lo = px_rec.get("Low", np.nan)
                    if np.isfinite(cl) and cl > 0:
                        p["last_close"] = cl
                    use_lo = lo if (np.isfinite(lo) and lo > 0) else p["last_close"]
                    mtm_close += p["shares"] * p["last_close"]
                    mtm_low += p["shares"] * use_lo
                nav = float(vst["cash"]) + mtm_close
                low_nav = float(vst["cash"]) + mtm_low
                ep["intra_low_mdd"] = min(float(ep["intra_low_mdd"]), low_nav / ep["entry_nav"] - 1.0)
                ep["close_mdd"] = min(float(ep["close_mdd"]), nav / ep["entry_nav"] - 1.0)
                vst["nav"] = nav
                sig_pos = sess_pos_map.get(ep["signal_date"])
                sess_held = max(0, (sess_idx - sig_pos) if sig_pos is not None else 0)
                ret_ep = nav / ep["entry_nav"] - 1.0
                n_hold = len(ep["positions"])
            else:
                # Cash accrues 1 trading day deposit yield
                vst["cash"] = float(vst["cash"]) * ((1.0 + dep_ann) ** (1.0 / 252.0))
                vst["nav"] = vst["cash"]
                sess_held = 0
                ret_ep = 0.0
                n_hold = 0

            var_daily_rows.append({
                "date": d_str,
                "variant": v,
                "mode": vst["mode"],
                "nav_vnd": round(vst["nav"], 2),
                "cum_ret_pct": round((vst["nav"] / NAV_BASIS - 1.0) * 100.0, 4),
                "ep_mtm_pct": round(ret_ep * 100.0, 4) if vst["mode"] == "DEPLOYED" else 0.0,
                "ep_intra_mdd_pct": round((vst["active_episode"]["intra_low_mdd"] * 100.0), 4) if vst.get("active_episode") else 0.0,
                "sessions_held": int(sess_held),
                "n_holdings": int(n_hold),
                "br_pit": round(br_pit, 6),
                "signal_fired": int(sig_today),
                "dt5g_state": int(dt5g_state),
            })

        # ---- Phase C: Signal Detection at Close(d_str) -> Freeze Baskets for Open(t+1) ----
        if sig_today:
            # Check if ANY variant needs a fresh basket (in CASH and no pending entry)
            need_any = any(stt["variants"][v]["mode"] == "CASH" and stt["variants"][v]["pending_entry"] is None for v in VARIANTS)
            if need_any:
                all_v = cs.compute_all_variants(d_str, apply_user_exclusions=False)
                user_excl_set = set((all_v["meta"].get("user_excl_map") or {}).keys())
                for v in VARIANTS:
                    vst = stt["variants"][v]
                    if vst["mode"] == "CASH" and vst["pending_entry"] is None:
                        vdata = all_v["variants"][v]
                        if not vdata["rows"]:
                            continue
                        w_map = {r["ticker"]: float(r["weight"]) for r in vdata["rows"]}
                        s_map = {r["ticker"]: str(r["sector"]) for r in vdata["rows"]}
                        vst["pending_entry"] = {
                            "signal_date": d_str,
                            "weights": w_map,
                            "sector_map": s_map,
                            "n_slots": len(w_map),
                            "target_hold_td": int(cs.RECOMMENDED_HOLD_TD.get(v, 60)),
                            "user_excl_tks": sorted(set(w_map.keys()) & user_excl_set),
                        }

        # Summary row for daily report table
        def _vinfo(vn: str) -> dict[str, Any]:
            st = stt["variants"][vn]
            ep = st.get("active_episode")
            ret = (ep and (st["nav"] / ep["entry_nav"] - 1.0) * 100.0) or 0.0
            return {
                "nav": round(st["nav"], 2),
                "cum": round((st["nav"] / NAV_BASIS - 1.0) * 100.0, 3),
                "ep": round(ret, 3),
                "mode": st["mode"],
            }

        c4i, c6i, c0i = _vinfo("C4"), _vinfo("C6"), _vinfo("C0")
        c4_ep = stt["variants"]["C4"].get("active_episode")
        c4_sess = max(0, sess_idx - sess_pos_map.get(c4_ep["signal_date"], sess_idx)) if c4_ep else 0
        c4_pend = stt["variants"]["C4"].get("pending_entry")
        note = (
            f"WASHOUT FIRE br={br_pit*100:.1f}% (pending T+1 Open)"
            if (sig_today and c4_pend)
            else (f"C4 DEPLOYED s{c4_sess}/{c4_ep['target_hold_td']} ({c4i['ep']:+.2f}%)" if c4_ep else "CASH")
        )
        daily_rows.append({
            "date": d_str,
            "br_pit": round(br_pit, 6),
            "signal_fired": int(sig_today),
            "dt5g_state": int(dt5g_state),
            "c4_mode": c4i["mode"],
            "c4_sessions": int(c4_sess),
            "c4_nav_vnd": c4i["nav"],
            "c4_cum_pct": c4i["cum"],
            "c4_ep_pct": c4i["ep"],
            "c6_nav_vnd": c6i["nav"],
            "c6_cum_pct": c6i["cum"],
            "c6_ep_pct": c6i["ep"],
            "c0_nav_vnd": c0i["nav"],
            "c0_cum_pct": c0i["cum"],
            "c0_ep_pct": c0i["ep"],
            "note": note,
        })
        stt["last_date"] = d_str

    # Atomic persistence
    _append_or_init_csv(
        paths["daily"], daily_rows,
        ["date", "br_pit", "signal_fired", "dt5g_state", "c4_mode", "c4_sessions",
         "c4_nav_vnd", "c4_cum_pct", "c4_ep_pct", "c6_nav_vnd", "c6_cum_pct", "c6_ep_pct",
         "c0_nav_vnd", "c0_cum_pct", "c0_ep_pct", "note"],
        reset=reset,
    )
    _append_or_init_csv(
        paths["variants_daily"], var_daily_rows,
        ["date", "variant", "mode", "nav_vnd", "cum_ret_pct", "ep_mtm_pct",
         "ep_intra_mdd_pct", "sessions_held", "n_holdings", "br_pit", "signal_fired", "dt5g_state"],
        reset=reset,
    )
    _append_or_init_csv(
        paths["baskets"], basket_rows,
        ["signal_date", "entry_date", "variant", "ticker", "sector", "weight", "entry_px", "shares", "user_excluded_live"],
        reset=reset,
    )
    _append_or_init_csv(
        paths["checkpoints"], ckpt_rows,
        ["ep_id", "variant", "signal_date", "entry_date", "exit_date", "rule", "hold_td",
         "net_ret", "cash_hurdle", "excess_cash", "intra_low_mdd"],
        reset=reset,
    )
    _atomic_write_text(paths["state"], json.dumps(stt, ensure_ascii=False, indent=2))
    return {"status": "updated", "last_date": stt["last_date"], "processed": len(daily_rows), "state": stt}


def format_summary(state_dir: Path = DEFAULT_STATE_DIR) -> str:
    paths = _paths(state_dir)
    if not paths["state"].exists():
        return f"Chưa có state shadow tại {paths['state']}"
    stt = json.loads(paths["state"].read_text(encoding="utf-8"))
    sess_dates = stt.get("session_dates", [])
    n_sess = len(sess_dates)
    lines = [
        f"CAPIT v2 Shadow Tracker — asof {stt.get('last_date')} ({n_sess} phiên theo dõi, cơ sở 1B/chiến lược)",
        f"{'Var':<4} {'Mode':<9} {'NAV(B)':>7} {'Cum%':>8} {'EpMTM%':>8} {'LowMDD%':>8} {'Phiên':>6} {'Hold*':>5}  Basket / Ghi chú",
    ]
    for v in VARIANTS:
        vst = stt["variants"][v]
        nav_b = vst["nav"] / 1e9
        cum_pct = (vst["nav"] / NAV_BASIS - 1.0) * 100.0
        ep = vst.get("active_episode")
        pe = vst.get("pending_entry")
        if ep:
            ep_ret = (vst["nav"] / ep["entry_nav"] - 1.0) * 100.0
            mdd = ep["intra_low_mdd"] * 100.0
            sig_i = sess_dates.index(ep["signal_date"]) if ep["signal_date"] in sess_dates else n_sess - 1
            held_s = f"{max(0, (n_sess - 1) - sig_i)}/{ep['target_hold_td']}"
            b_str = f"sig {ep['signal_date']} ({len(ep['positions'])} mã: {','.join(sorted(ep['positions'])[:8])}{'…' if len(ep['positions'])>8 else ''})"
        elif pe:
            ep_ret = 0.0
            mdd = 0.0
            held_s = f"0/{pe['target_hold_td']}"
            b_str = f"PENDING Open(T+1) sig {pe['signal_date']} ({len(pe['weights'])} mã)"
        else:
            ep_ret = 0.0
            mdd = 0.0
            held_s = f"0/{cs.RECOMMENDED_HOLD_TD.get(v, 60)}"
            b_str = f"CASH (đã chốt {vst['n_episodes_completed']} lượt)"
        lines.append(
            f"{v:<4} {vst['mode']:<9} {nav_b:7.4f} {cum_pct:+7.2f}% {ep_ret:+7.2f}% {mdd:+7.2f}% {held_s:>6} {cs.RECOMMENDED_HOLD_TD[v]:>4}d  {b_str}"
        )

    if paths["checkpoints"].exists():
        cdf = pd.read_csv(paths["checkpoints"])
        if not cdf.empty:
            lines.append("\nCheckpoints đã chốt gần nhất:")
            piv = cdf.pivot_table(index="variant", columns="rule", values="net_ret", aggfunc="mean") * 100.0
            lines.append(piv.round(2).to_string())
    return "\n".join(lines)


def main() -> int:
    ap = argparse.ArgumentParser(description="CAPIT v2 Multi-Variant Shadow Tracker")
    ap.add_argument("--replay-from", default=None, help="Rebuild state from scratch starting YYYY-MM-DD")
    ap.add_argument("--max-date", default=None, help="Optional upper date cap YYYY-MM-DD")
    ap.add_argument("--state-dir", default=str(DEFAULT_STATE_DIR), help="Override state/CSV output dir")
    ap.add_argument("--summary", action="store_true", help="Print comparison table across C0..C7")
    ap.add_argument("--quiet", action="store_true", help="Suppress normal summary unless --summary passed")
    args = ap.parse_args()

    sdir = Path(args.state_dir)
    if args.summary and args.replay_from is None and args.max_date is None and (sdir / "capit_v2_shadow_state.json").exists():
        print(format_summary(sdir))
        return 0

    res = advance(state_dir=sdir, replay_from=args.replay_from, max_date=args.max_date)
    if not args.quiet or args.summary:
        print(f"[{res['status']}] last_date={res.get('last_date')} processed={res.get('processed')}")
        print(format_summary(sdir))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
