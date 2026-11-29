#!/usr/bin/env python3
"""Selfcheck dd_accounting_reconcile.py — 0 mạng, chạy dưới 3 TZ (A1..A4 + CLI exit codes)."""
import copy
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
TOOL = os.path.join(HERE, "dd_accounting_reconcile.py")
sys.path.insert(0, HERE)
import dd_accounting_reconcile as R  # noqa: E402

FAILS = []


def chk(name, cond):
    if not cond:
        FAILS.append(name)
    print(("PASS " if cond else "FAIL ") + name)


def baseline():
    return {
        "ticker": "FPT",
        "asof_date": "2026-11-20",
        "equity_bridge": {
            "equity_start_bn": 30000.0,
            "equity_end_bn": 34500.0,
            "npat_parent_bn": 8000.0,
            "cash_dividends_bn": 3200.0,
            "net_paid_in_bn": 100.0,
            "ktpl_appropriation_bn": 400.0,
            "other_equity_outflows_bn": 0.0,
            "tol_pct": 0.02,
        },
        "ev_bridge": {
            "cash_bn": 5000.0,
            "htm_123_bn": 12000.0,
            "st_debt_bn": 9000.0,
            "lt_debt_bn": 3000.0,
            "ktpl_balance_353_bn": 500.0,
            "restricted_advances_bn": 0.0,
            "net_cash_used_bn": 4500.0,
            "income_basis": "parent_only",
            "nci_bn": 2500.0,
            "nci_deducted_in_bridge": False,
        },
        "projects": [
            {
                "name": "Trung tam du lieu Q9",
                "classification": "growth",
                "spent_bn": 450.0,
                "remaining_bn": 600.0,
                "treatment": "NPV0_BOOK",
                "cip_or_npv0_accounted": True,
            },
            {
                "name": "He thong an toan PCCC",
                "classification": "compliance",
                "spent_bn": 20.0,
                "remaining_bn": 80.0,
                "treatment": "CASH_OUTFLOW",
            },
        ],
        "share_continuity": {
            "bctc_date": "2026-09-30",
            "asof_date": "2026-11-20",
            "shares_bctc_m": 1000.0,
            "shares_used_m": 1150.0,
            "ca_events": [
                {
                    "event_code": "ISS",
                    "ex_date": "2026-10-20",
                    "public_date": "2026-10-12",
                    "ratio": 0.15,
                    "price_adjusting": True,
                }
            ],
        },
    }


def codes(res):
    return [v["code"] for v in res["violations"]]


def main():
    clean = R.reconcile(baseline())
    chk("fixture chuẩn sạch A1..A4", clean["ok"] and clean["violation_count"] == 0)

    # A1: rò rỉ dirty-surplus kiểu MBB (~9% LNST biến mất khỏi vốn chủ không hạch toán)
    d1 = copy.deepcopy(baseline())
    d1["equity_bridge"]["equity_end_bn"] -= 720.0
    r1 = R.reconcile(d1)
    chk(
        "A1 MBB-style rò rỉ 9% LNST bắn A1 + đo leak_pct=0.09",
        "A1" in codes(r1) and abs(r1["metrics"]["equity_bridge"]["unexplained_leak_pct"] - 0.09) < 1e-6,
    )

    # A2a: sai cầu net cash (quên HTM 123 hoặc KTPL 353)
    d2a = copy.deepcopy(baseline())
    d2a["ev_bridge"]["net_cash_used_bn"] = -7000.0
    chk("A2a lệch tiền ròng (bỏ sót HTM 123 / KTPL 353) bắn A2a", "A2a" in codes(R.reconcile(d2a)))

    # A2b: POW/NNC NCI double count & consolidated thiếu trừ NCI
    d2b1 = copy.deepcopy(baseline())
    d2b1["ev_bridge"]["nci_deducted_in_bridge"] = True
    d2b2 = copy.deepcopy(baseline())
    d2b2["ev_bridge"]["income_basis"] = "consolidated_total"
    d2b2["ev_bridge"]["nci_deducted_in_bridge"] = False
    d2b_ok = copy.deepcopy(baseline())
    d2b_ok["ev_bridge"]["income_basis"] = "consolidated_total"
    d2b_ok["ev_bridge"]["nci_deducted_in_bridge"] = True
    chk(
        "A2b parent_only+trừ NCI bắn A2b; consolidated_total+không trừ NCI bắn A2b; consolidated_total+có trừ sạch",
        "A2b" in codes(R.reconcile(d2b1)) and "A2b" in codes(R.reconcile(d2b2)) and R.reconcile(d2b_ok)["ok"],
    )

    # A3a & A3b & A3c: MVC XDCB quên + QTP tuân thủ + V4 growth lệch NPV0 thiếu cơ sở
    d3a = copy.deepcopy(baseline())
    d3a["projects"][0]["cip_or_npv0_accounted"] = False
    d3b = copy.deepcopy(baseline())
    d3b["projects"][1]["treatment"] = "NPV0_BOOK"
    d3c = copy.deepcopy(baseline())
    d3c["projects"][0]["treatment"] = "SCENARIO_ONLY"
    chk(
        "A3a (MVC XDCB) + A3b (QTP tuân thủ) + A3c (V4 growth thiếu independent_basis)",
        "A3a" in codes(R.reconcile(d3a)) and "A3b" in codes(R.reconcile(d3b)) and "A3c" in codes(R.reconcile(d3c)),
    )

    # A4: PVT ex-date cổ phiếu chưa điều chỉnh vs đã điều chỉnh + PIT future event bị bỏ qua
    d4_bad = copy.deepcopy(baseline())
    d4_bad["share_continuity"]["shares_used_m"] = 1000.0
    d4_fut = copy.deepcopy(baseline())
    d4_fut["share_continuity"]["ca_events"].append(
        {"event_code": "ISS", "ex_date": "2026-11-18", "public_date": "2026-11-25", "ratio": 0.50}
    )
    chk(
        "A4 PVT ex-date chưa điều chỉnh cổ phiếu bắn A4; sự kiện có public_date > asof bị bỏ qua PIT",
        "A4" in codes(R.reconcile(d4_bad)) and R.reconcile(d4_fut)["ok"],
    )

    # CLI exit codes + --ca-csv + --json + --strict
    with tempfile.TemporaryDirectory() as td:
        p_ok = os.path.join(td, "ok.json")
        p_bad = os.path.join(td, "bad.json")
        p_csv_in = os.path.join(td, "ca_inline_empty.json")
        p_csv = os.path.join(td, "ca.csv")
        json.dump(baseline(), open(p_ok, "w", encoding="utf-8"))
        json.dump(d1, open(p_bad, "w", encoding="utf-8"))
        d_csv = copy.deepcopy(baseline())
        d_csv["share_continuity"]["ca_events"] = []
        d_csv["share_continuity"]["shares_used_m"] = 1000.0
        json.dump(d_csv, open(p_csv_in, "w", encoding="utf-8"))
        open(p_csv, "w", encoding="utf-8").write(
            "ticker,event_code,ex_date,public_date,ratio,price_adjusting\n"
            "FPT,ISS,2026-10-25,2026-10-15,0.32,true\n"
            "OTHER,ISS,2026-10-25,2026-10-15,0.50,true\n"
        )
        r_ok = subprocess.run([sys.executable, TOOL, p_ok, "--strict", "--json"], capture_output=True, text=True)
        r_warn = subprocess.run([sys.executable, TOOL, p_bad], capture_output=True, text=True)
        r_str = subprocess.run([sys.executable, TOOL, p_bad, "--strict", "--json"], capture_output=True, text=True)
        r_csv = subprocess.run([sys.executable, TOOL, p_csv_in, "--ca-csv", p_csv, "--strict", "--json"], capture_output=True, text=True)
        r_miss = subprocess.run([sys.executable, TOOL, os.path.join(td, "none.json")], capture_output=True, text=True)
        chk("CLI --strict sạch ⇒ rc=0 + JSON ok=true", r_ok.returncode == 0 and json.loads(r_ok.stdout)["ok"] is True)
        chk("CLI mặc định có vi phạm ⇒ rc=0 (cảnh báo); --strict ⇒ rc=1", r_warn.returncode == 0 and r_str.returncode == 1 and json.loads(r_str.stdout)["violation_count"] == 1)
        chk("CLI --ca-csv phát hiện ISS 0.32 của riêng FPT và bắn A4", r_csv.returncode == 1 and json.loads(r_csv.stdout)["violations"][0]["code"] == "A4")
        chk("CLI file không tồn tại ⇒ rc=2", r_miss.returncode == 2)

    print(f"-- {sum([1]) if not FAILS else 0} OK · FAIL={FAILS} (TZ={os.environ.get('TZ', '<unset>')})")
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
