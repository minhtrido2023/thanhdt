#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Selfcheck for capit_select_v2.py:
  T1. Exact P2 parity across C0..C7 on historical OOS washout dates.
  T2. Live 2026-11-26 & 2026-11-30 menu build + union_tickers coverage + readable Vietnamese briefs.
  T3. Anti-False-Positive Governance: anomaly_flags / pit_crash_20d ONLY create soft badges,
      NEVER hard-block; forensic_flags [exclude] & capit_user_exclusions DO hard-block.
  T4. SQL source dispatch (bq_fn callable vs DuckDB bq_cache) produces identical selections.
  T5. Determinism across TZ=UTC and TZ=Asia/Ho_Chi_Minh.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

import pandas as pd

WORKDIR = Path("/home/trido/thanhdt/WorkingClaude")
P2_DIR = WORKDIR / "mike" / "agents" / "Taylor" / "research" / "capit_select_v2_20261127"
sys.path.insert(0, str(WORKDIR))
sys.path.insert(0, str(P2_DIR))

import capit_select_v2 as cs  # noqa: E402
import p1_is_anatomy as p1  # noqa: E402
import p2_oos_validation as p2  # noqa: E402

PASS = 0
FAIL = 0


def check(name: str, cond: bool, extra: str = "") -> None:
    global PASS, FAIL
    if cond:
        PASS += 1
        print(f"  PASS  {name}" + (f" [{extra}]" if extra else ""))
    else:
        FAIL += 1
        print(f"  FAIL  {name}" + (f" <<< {extra}" if extra else ""))


def main() -> int:
    print("== T1. Historical P2 Parity across C0..C7 ==")
    events = pd.read_csv(P2_DIR / "events_catalog.csv", parse_dates=["signal_date", "exit_date"])
    pan = pd.read_parquet(P2_DIR / "panel_stress_pit.parquet")
    c0_exact = pd.read_csv(P2_DIR / "c0_baskets_exact.csv", parse_dates=["signal_date"])
    hist_dates = [
        str(d.date())
        for d in sorted(
            events[(events["era"] == "OOS") & events["is_capit31_cluster"] & events["exit_date"].notna()]["signal_date"].unique()
        )
    ][:6]
    check("loaded 6 real OOS CAPIT31 dates from events_catalog.csv", len(hist_dates) == 6, str(hist_dates))

    for d_str in hist_dates:
        sd = pd.Timestamp(d_str)
        res = cs.compute_all_variants(d_str, apply_user_exclusions=False)
        day_pan = pan[pan["signal_date"] == sd]
        for vname, k, mps, inv_a in p2.LOCKED_SPECS:
            if vname == "C0":
                exp = c0_exact[c0_exact["signal_date"] == sd].sort_values(["pb_z", "ticker"], kind="mergesort")["ticker"].tolist()
            else:
                ranked = p2.score_pool_locked(day_pan, vname)
                exp = p1.select_with_sector_cap(ranked, k=k, max_per_sec=mps)["ticker"].tolist()
            got = res["variants"][vname]["tickers"]
            check(f"parity {d_str} {vname}", got == exp, f"got={got} exp={exp}")

    print("\n== T2. Live 2026-11-26 & 2026-11-30 Menu + Union Caps + Briefs ==")
    menu26 = cs.build_capit_v2_menu("2026-11-26", apply_user_exclusions=True)
    check("menu26 primary C4 has 8 names", len(menu26["primary_tickers"]) == 8, str(menu26["primary_tickers"]))
    check("menu26 secondary C6 has 8 names", len(menu26["secondary_tickers"]) == 8, str(menu26["secondary_tickers"]))
    union_req = (
        set(menu26["primary_tickers"])
        | set(menu26["secondary_tickers"])
        | set(menu26["reserve_tickers"])
        | set(menu26["legacy_c0_tickers"])
    )
    check("union_tickers covers C4 U C6 U Reserve U C0", union_req <= set(menu26["union_tickers"]))
    check("user exclusion VGC reported in hard_blocked on 2026-11-26",
          any(b["ticker"] == "VGC" and "USER_EXCL" in b["reason"] for b in menu26["hard_blocked"]),
          str(menu26["hard_blocked"]))
    md_s = cs.format_menu_markdown(menu26)
    pl_s = cs.format_menu_plan_block(menu26)
    check("markdown menu renders C4 & C6 & P3 hold 60td", ("Ưu tiên C4" in md_s) and ("60td" in md_s) and ("[C4" in md_s))
    check("plan block renders concise Vietnamese choices", ("ỨNG VIÊN CAPIT" in pl_s) and ("Dự phòng" in pl_s))

    menu30 = cs.build_capit_v2_menu("2026-11-30", apply_user_exclusions=True)
    check("menu30 runs cleanly on latest cache date 2026-11-30", len(menu30["primary_tickers"]) == 8, str(menu30["primary_tickers"]))

    print("\n== T3. Two-Tier Anti-False-Positive Governance ==")
    # Find an eligible QUALITY_OK name on 2026-11-26, give it pit_crash_flag_20d=True, verify NOT excluded
    pan26, _, _ = cs.build_daily_panel("2026-11-26")
    top1 = menu26["primary_tickers"][0]
    pan26_crash = pan26.copy()
    pan26_crash.loc[pan26_crash["ticker"] == top1, "pit_crash_flag_20d"] = True
    ranked_crash = cs.score_pool_locked(pan26_crash, "C4", apply_user_exclusions=True)
    check("pit_crash_flag_20d does NOT hard-exclude candidate in C4", top1 in set(ranked_crash["ticker"]))

    # Forensic exclude MUST hard-exclude
    pan26_for = pan26.copy()
    pan26_for.loc[pan26_for["ticker"] == top1, "forensic_excl_pit"] = True
    ranked_for = cs.score_pool_locked(pan26_for, "C4", apply_user_exclusions=True)
    check("forensic_excl_pit DOES hard-exclude candidate in C4", top1 not in set(ranked_for["ticker"]))

    # Verify SOFT badge exists on PVT on 2026-11-26 (PVT had pit_crash_flag_20d + cleared anomaly)
    pvt_cards = [c for c in menu26["candidates"] if c["ticker"] == "PVT"]
    check("PVT retained with INFO_CHECK badge on 2026-11-26",
          bool(pvt_cards) and pvt_cards[0]["governance_action"] == "INFO_CHECK" and any("crash20d" in b for b in pvt_cards[0]["soft_badges"]),
          str(pvt_cards[0]["soft_badges"]) if pvt_cards else "missing PVT")

    print("\n== T4. BQ Callback Runner Equivalence ==")
    import duckdb
    con = duckdb.connect(":memory:")
    con.execute("SET threads=1;")
    seen_sql = []

    def mock_bq(sql: str) -> pd.DataFrame:
        seen_sql.append(sql)
        q = (sql
             .replace("tav2_bq.ticker_prune", f"read_parquet('{cs.CACHE / 'ticker_prune' / '*.parquet'}')")
             .replace("tav2_bq.ticker", f"read_parquet('{cs.CACHE / 'ticker' / '*.parquet'}')")
             .replace("`lithe-record-440915-m9.tav2_mike.universe_pit_q`", f"read_parquet('{cs.CACHE / 'universe_pit_q' / '*.parquet'}', union_by_name=true)"))
        return con.execute(q).df()

    menu_bq = cs.build_capit_v2_menu("2026-11-26", apply_user_exclusions=True, bq_fn=mock_bq)
    con.close()
    check("bq_fn path called live SQL tables and matches DuckDB C4/C6",
          len(seen_sql) == 4
          and menu_bq["primary_tickers"] == menu26["primary_tickers"]
          and menu_bq["secondary_tickers"] == menu26["secondary_tickers"]
          and menu_bq["legacy_c0_tickers"] == menu26["legacy_c0_tickers"])

    print("\n== T5. Multi-TZ Determinism (UTC vs Asia/Ho_Chi_Minh) ==")
    tz_code = (
        "import json, sys; sys.path.insert(0, '/home/trido/thanhdt/WorkingClaude'); "
        "import capit_select_v2 as cs; "
        "m = cs.build_capit_v2_menu('2026-11-26'); "
        "print(json.dumps({'p': m['primary_tickers'], 's': m['secondary_tickers'], 'r': m['reserve_tickers'], 'c0': m['legacy_c0_tickers']}, sort_keys=True))"
    )
    outs = []
    for tz in ("UTC", "Asia/Ho_Chi_Minh"):
        env = dict(os.environ, TZ=tz, OMP_NUM_THREADS="1")
        p = subprocess.run([sys.executable, "-c", tz_code], capture_output=True, text=True, env=env, check=True)
        outs.append(p.stdout.strip())
    check("deterministic output across UTC and Asia/Ho_Chi_Minh", outs[0] == outs[1], outs[0])

    print(f"\nSUMMARY: {PASS}/{PASS + FAIL} PASS")
    return 0 if FAIL == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
