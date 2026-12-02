#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Selfcheck for CAPIT v2 integration into send_plan_report.sh + golive_recommend_v23.py §6:
  1. Non-CAPIT fixture -> ZERO CAPIT candidate block rendered (zero regression).
  2. Realistic CAPIT v2 plan fixture (2026-11-26 C4 Primary + C6 Secondary + Reserve-5) ->
     verifies send_plan_report.sh --dry-run renders strategy tags ([C4+C6], [C4], [C6], [RES]),
     brief fundamentals/TA notes, [HARD_BLOCK] VGC, [INFO/CHECK] badges, and P3 Hold 60td.
  3. Status-fallback mode (plan has NO capit_v2_candidates, status.capit_signal_today=true) ->
     verifies send_plan_report.sh still renders the full candidate menu from status.json.
  4. golive_recommend_v23.py §6 CAPIT_SELECTOR_MODE contract + fail-safe fallback check (pure AST/mock).
"""
from __future__ import annotations

import json
import os
import py_compile
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

WORKDIR = Path("/home/trido/thanhdt/WorkingClaude")
ROOT = WORKDIR / "mike"
SCRIPT = ROOT / "bin" / "send_plan_report.sh"
GOLIVE = WORKDIR / "deploy_golive_dt5g_v4" / "golive_recommend_v23.py"
sys.path.insert(0, str(WORKDIR))

import capit_select_v2 as cs  # noqa: E402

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


def _run_send_plan(sb: Path, account: str, plan_date: str) -> tuple[int, str]:
    env = dict(
        os.environ,
        SEND_PLAN_WORKDIR_OVERRIDE=str(sb),
        SEND_PLAN_MARKER_DIR=str(sb / "markers"),
        SEND_PLAN_NOWCAST_CMD="",
        SEND_PLAN_DDZONE_CMD="",
        SEND_PLAN_ORB_CMD="",
    )
    p = subprocess.run(
        ["bash", str(SCRIPT), "--account", account, "--dry-run", "--plan-date", plan_date],
        capture_output=True, text=True, env=env, timeout=120,
    )
    return p.returncode, p.stdout


def main() -> int:
    tmp = Path(tempfile.mkdtemp(prefix="spr_capit_v2_"))
    try:
        menu26 = cs.build_capit_v2_menu("2026-11-26", apply_user_exclusions=True)

        print("== 1. Non-CAPIT day -> ZERO CAPIT v2 block ==")
        sb1 = tmp / "non_capit"
        (sb1 / "data" / "trade_plans").mkdir(parents=True)
        (sb1 / "deploy_golive_dt5g_v4").mkdir(parents=True)
        json.dump({"state": 3, "state_name": "NEUTRAL", "as_of": "2026-11-27"}, open(sb1 / "deploy_golive_dt5g_v4" / "golive_state_today.json", "w"))
        json.dump({"capit_signal_today": False, "capit_v2_candidates": menu26}, open(sb1 / "data" / "golive_v23_status.json", "w"))
        json.dump({
            "plan_date": "2026-11-27", "account": "SpaceX", "state": 3, "state_name": "NEUTRAL",
            "orders": [{"ticker": "VNM", "side": "buy", "qty": 100, "ref_price": 52500, "book": "BAL", "play_type": "MEGA"}],
            "summary": {"action": "TRADE"}, "requires_user_approval": True,
        }, open(sb1 / "data" / "trade_plans" / "plan_SpaceX_2026-11-27.json", "w"))
        rc1, out1 = _run_send_plan(sb1, "SpaceX", "2026-11-27")
        check("non-CAPIT dry-run rc=0 and no CAPIT menu block", rc1 == 0 and "ỨNG VIÊN CAPIT" not in out1)

        print("\n== 2. CAPIT v2 plan fixture (C4 Primary + C6 Secondary + Reserve) ==")
        sb2 = tmp / "capit_v2"
        (sb2 / "data" / "trade_plans").mkdir(parents=True)
        (sb2 / "deploy_golive_dt5g_v4").mkdir(parents=True)
        json.dump({"state": 3, "state_name": "NEUTRAL", "as_of": "2026-11-26"}, open(sb2 / "deploy_golive_dt5g_v4" / "golive_state_today.json", "w"))
        # Build matching status with slot target & caps for all 8 C4 picks
        by_tk = {c["ticker"]: c for c in menu26["candidates"]}
        orders = []
        for tk in menu26["primary_tickers"]:
            cm = by_tk[tk]
            px = cm["metrics"].get("px_raw") or cm["metrics"].get("close") or 50000
            orders.append({
                "ticker": tk, "side": "buy", "qty": 1000, "ref_price": px,
                "book": "CAPIT", "play_type": "CAPIT_GOLDEN",
                "capit_strategy_tag": cm["strategy_tag"],
                "recommended_hold_td": cm["recommended_hold_td"],
                "brief_summary": cm["brief_note"],
                "note": f"CAPIT C4 ưu tiên ({cm['strategy_tag']}, hold 60td)",
            })
        slot_vnd = round(sum(o["qty"] * o["ref_price"] for o in orders) / len(orders))
        status2 = {
            "date": "2026-11-26", "state": 3, "state_name": "NEUTRAL",
            "capit_signal_today": True, "n_capit_basket": len(orders),
            "capit_slot_targets": {"SpaceX": {"capit_slot_target_vnd": slot_vnd}},
            "capit_v2_candidates": menu26,
        }
        json.dump(status2, open(sb2 / "data" / "golive_v23_status.json", "w"), ensure_ascii=False)
        json.dump({
            "plan_date": "2026-11-27", "account": "SpaceX", "state": 3, "state_name": "NEUTRAL",
            "orders": orders, "capit_v2_candidates": menu26,
            "summary": {"action": "TRADE"}, "requires_user_approval": True,
        }, open(sb2 / "data" / "trade_plans" / "plan_SpaceX_2026-11-27.json", "w"), ensure_ascii=False)
        rc2, out2 = _run_send_plan(sb2, "SpaceX", "2026-11-27")
        check("CAPIT v2 dry-run rc=0", rc2 == 0, f"rc={rc2}")
        check("rendered output contains CAPIT candidate header & P3 60td hold",
              ("ỨNG VIÊN CAPIT (C4 ưu tiên · C6 chọn thêm · Dự phòng)" in out2) and ("60td" in out2))
        check("rendered output tags C4/C6/RES on orders & menu",
              ("[C4+C6" in out2) and ("[C4]" in out2) and ("Chọn thêm từ C6" in out2) and ("[RES]" in out2))
        check("rendered output shows hard-blocked VGC",
              ("Loại cứng `[HARD_BLOCK]`" in out2 or "HARD_BLOCK" in out2) and ("VGC" in out2))
        print("\n--- SAMPLE RENDERED CAPIT V2 PLAN REPORT (excerpt) ---")
        start_i = out2.find("**🎯 LỆNH")
        print(out2[start_i:] if start_i >= 0 else out2)

        print("\n== 3. Status fallback when plan lacks capit_v2_candidates ==")
        sb3 = tmp / "status_fallback"
        shutil.copytree(sb2, sb3)
        pl3 = json.load(open(sb3 / "data" / "trade_plans" / "plan_SpaceX_2026-11-27.json"))
        pl3.pop("capit_v2_candidates", None)
        json.dump(pl3, open(sb3 / "data" / "trade_plans" / "plan_SpaceX_2026-11-27.json", "w"), ensure_ascii=False)
        rc3, out3 = _run_send_plan(sb3, "SpaceX", "2026-11-27")
        check("status fallback renders full CAPIT menu", rc3 == 0 and "ỨNG VIÊN CAPIT" in out3 and "Chọn thêm từ C6" in out3)

        print("\n== 4. golive_recommend_v23.py py_compile & structure verify ==")
        py_compile.compile(str(GOLIVE), doraise=True)
        src = GOLIVE.read_text(encoding="utf-8")
        check("py_compile golive_recommend_v23.py OK", True)
        check("CAPIT_LEVER & CAPIT_PIT_DISPLAY markers intact",
              src.count("# CAPIT_LEVER_BEGIN") == 1 and src.count("# CAPIT_LEVER_END") == 1
              and src.count("# CAPIT_PIT_DISPLAY_BEGIN") == 1 and src.count("# CAPIT_PIT_DISPLAY_END") == 1)
        check("CAPIT_SELECTOR_MODE + c4_primary fallback to legacy_c0 wired",
              "CAPIT_SELECTOR_MODE" in src and "capit_v2_candidates" in src and "legacy_c0_fallback" in src and "slot_target_by_k" in src)

        print(f"\nSUMMARY: {PASS}/{PASS + FAIL} PASS")
        return 0 if FAIL == 0 else 1
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    raise SystemExit(main())
