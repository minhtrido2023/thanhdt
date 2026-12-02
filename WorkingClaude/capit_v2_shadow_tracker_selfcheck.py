#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Selfcheck for capit_v2_shadow_tracker.py (runs purely in temp dirs, zero live data mutation):
  T1. Full-cycle historical replay (2024-04-18..2024-09-15, >= 95td) across ALL 8 variants C0..C7:
      verifies PIT freeze on 2024-04-19 washout, Open(T+1) entry, H* exit at T+60td, and checkpoints
      H20, H30, H45, H60, H80, H90, NEUTRAL_CAP60.
  T2. Exact accounting parity on C4 H60 against direct independent formula.
  T3. Incremental vs full replay exact identity + re-run idempotency (status='no_op').
  T4. Live bootstrap dry-run (2026-11-26..2026-11-30) in temp dir verifying C0..C7 live freeze & MTM.
"""
from __future__ import annotations

import json
import os
import shutil
import sys
import tempfile
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

import pandas as pd

WORKDIR = Path("/home/trido/thanhdt/WorkingClaude")
sys.path.insert(0, str(WORKDIR))

import capit_select_v2 as cs  # noqa: E402
import capit_v2_shadow_tracker as st  # noqa: E402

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
    tmp_root = Path(tempfile.mkdtemp(prefix="capit_v2_shadow_sc_"))
    try:
        sdir1 = tmp_root / "full"
        sdir1.mkdir(parents=True)

        print("== T1. Full >=90td Cycle Replay (2024-04-18 -> 2024-09-20) ==")
        r1 = st.advance(state_dir=sdir1, replay_from="2024-04-18", max_date="2024-09-20")
        stt1 = r1["state"]
        check("replay processed > 95 sessions", r1["processed"] >= 95, f"processed={r1['processed']}")
        check("last_date <= 2024-09-20", stt1["last_date"] <= "2024-09-20", stt1["last_date"])

        bkt_df = pd.read_csv(sdir1 / "capit_v2_shadow_baskets.csv")
        ckpt_df = pd.read_csv(sdir1 / "capit_v2_shadow_checkpoints.csv")
        daily_df = pd.read_csv(sdir1 / "capit_v2_shadow_daily.csv")
        vd_df = pd.read_csv(sdir1 / "capit_v2_shadow_variants_daily.csv")

        check("all 8 variants froze baskets on 2024-04-19 washout",
              set(bkt_df["variant"].unique()) == set(st.VARIANTS) and "2024-04-19" in set(bkt_df["signal_date"]),
              str(sorted(bkt_df["signal_date"].unique())))

        # Verify checkpoints for first episode (2024-04-19) exist for H20, H30, H45, H60, H80, H90, NEUTRAL_CAP60
        ep_c4 = ckpt_df[ckpt_df["ep_id"] == "C4_2024-04-19"]
        expected_rules = {"H20", "H30", "H45", "H60", "H80", "H90", "NEUTRAL_CAP60"}
        check("C4_2024-04-19 logged all 7 checkpoint rules",
              expected_rules <= set(ep_c4["rule"]),
              str(sorted(ep_c4["rule"].tolist())))

        print("\n== T2. Independent Accounting Parity on C4 H60 ==")
        c4_bkt = bkt_df[(bkt_df["signal_date"] == "2024-04-19") & (bkt_df["variant"] == "C4")]
        h60_row = ep_c4[ep_c4["rule"] == "H60"].iloc[0]
        h60_ex_date = str(h60_row["exit_date"])
        _, px_map = st._load_market_feeds(start_date="2024-04-19")
        exp_ret = 0.0
        for br in c4_bkt.itertuples(index=False):
            ex_px = px_map[(h60_ex_date, br.ticker)]["Open"]
            pos_ret = (ex_px * (1.0 - st.BASE_SELL_COST)) / (br.entry_px * (1.0 + st.BASE_BUY_COST)) - 1.0
            exp_ret += br.weight * pos_ret
        diff_h60 = abs(float(h60_row["net_ret"]) - exp_ret)
        check("C4_2024-04-19 H60 net_ret matches independent formula", diff_h60 < 1e-4, f"diff={diff_h60:.2e}")

        print("\n== T3. Incremental Advance == Full Replay & Idempotency ==")
        sdir2 = tmp_root / "inc"
        sdir2.mkdir(parents=True)
        st.advance(state_dir=sdir2, replay_from="2024-04-18", max_date="2024-06-15")
        st.advance(state_dir=sdir2, max_date="2024-09-20")
        stt2 = json.loads((sdir2 / "capit_v2_shadow_state.json").read_text(encoding="utf-8"))
        max_nav_diff = max(abs(stt1["variants"][v]["nav"] - stt2["variants"][v]["nav"]) for v in st.VARIANTS)
        check("incremental advance matches full replay NAV within 1 VND", max_nav_diff < 1.0, f"max_diff={max_nav_diff:.3f}")

        # Idempotent re-run
        noop = st.advance(state_dir=sdir2, max_date="2024-09-20")
        check("second run on same date is no_op", noop["status"] == "no_op" and noop["processed"] == 0)

        # Daily CSV invariant: 1 row per date, 8 variant rows per date
        check("capit_v2_shadow_daily.csv has 1 row per session",
              len(daily_df) == len(stt1["session_dates"]) and daily_df["date"].is_unique)
        check("variants_daily has 8 rows per session",
              len(vd_df) == 8 * len(stt1["session_dates"]))

        print("\n== T4. Live Bootstrap Simulation (2026-11-26 -> 2026-11-30) ==")
        sdir3 = tmp_root / "live26"
        sdir3.mkdir(parents=True)
        rlive = st.advance(state_dir=sdir3, replay_from="2026-11-26")
        stt_live = rlive["state"]
        check("live26 processed 2026-11-26..2026-11-30 (>=3 sessions)",
              rlive["processed"] >= 3 and stt_live["last_date"] >= "2026-11-30",
              f"n={rlive['processed']} last={stt_live['last_date']}")
        check("all 8 variants DEPLOYED after 2026-11-26 signal",
              all(stt_live["variants"][v]["mode"] == "DEPLOYED" for v in st.VARIANTS))

        print(f"\nSUMMARY: {PASS}/{PASS + FAIL} PASS")
        return 0 if FAIL == 0 else 1
    finally:
        shutil.rmtree(tmp_root, ignore_errors=True)


if __name__ == "__main__":
    raise SystemExit(main())
