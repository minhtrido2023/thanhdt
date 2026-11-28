#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Selfcheck khép kín: cổng tạm ngừng HNX→HOSE + bảng sàn HOSE qua đợt chuyển."""
import os
import sys
from types import SimpleNamespace as NS

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [ROOT, os.path.join(ROOT, "mike", "bin")]
import hose_membership_refresh as H  # noqa: E402
from trading_bot import hnx_transfer as T  # noqa: E402
from trading_bot.plan import filter_transfer_suspended  # noqa: E402

N = 0


def ok(cond, msg):
    global N
    assert cond, msg
    N += 1


def plan():
    return NS(orders=[NS(ticker="VGS", side="sell"), NS(ticker="PVS", side="buy"), NS(ticker="FPT", side="buy")])


for d in T.SUSPENDED_DATES:
    p, b = filter_transfer_suspended(plan(), d)
    ok([o.ticker for o in p.orders] == ["FPT"] and len(b) == 2, f"{d}: phải chặn VGS+PVS")
for d in ("2026-12-23", "2026-12-28"):
    p, b = filter_transfer_suspended(plan(), d)
    ok(len(p.orders) == 3 and not b, f"{d}: no-op")

import datetime as dt  # noqa: E402

p, b = filter_transfer_suspended(plan(), dt.date(2026, 12, 24))
ok(len(b) == 2, "plan_date kiểu date cũng chặn")
src = open(os.path.join(ROOT, "bot_execute.py"), encoding="utf-8").read()
ok(0 < src.find("filter_transfer_suspended(plan, plan_date)") < src.find("net_offsetting_orders(plan"),
   "cổng tạm ngừng phải đứng trước netting")

movers = sorted(T.TRANSFER_TICKERS)
old_codes = [f"H{i:03d}" for i in range(400)]
old = {"vintage": "2026-12-26", "hose_now": old_codes}
lists = {"HOSE": [{"code": c, "status": "listed", "listedDate": "2010-01-04"} for c in old_codes + movers],
         "HNX": [], "UPCOM": []}


class Empty:
    """DataFrame rỗng tối thiểu cho hose_spells."""

    def __new__(cls):
        import pandas as pd
        return pd.DataFrame(columns=["ticker", "event_code", "effective_date", "event_title_vi"], dtype=object)


def run(flag, vintage="2027-01-02", extra=0):
    T.VNINDEX_INCLUDES_TRANSFERRED = flag
    ls = dict(lists, HOSE=lists["HOSE"] + [{"code": f"Z{i:03d}", "status": "listed",
                                            "listedDate": "2026-12-30"} for i in range(extra)])
    s = H.snapshot(ls, Empty(), {}, vintage, {})
    return s, H.implausible(old, s)


s, bad = run(None)
ok(bad, "chưa biết VN-Index ⇒ giữ cổng chặn")
s, bad = run(True)
ok(bad is None, "True ⇒ chấp nhận đợt chuyển")
ok(s["spells"]["VGS"][0][0] == T.FIRST_HOSE_DATE, "mã chuyển không được lùi về trước 28/12")
ok(s["spells"]["H000"][0][0] == "2010-01-04", "mã HOSE cũ giữ nguyên")
ok(run(True, extra=40)[1], "True nhưng có thêm 40 mã lạ ⇒ vẫn chặn")
ok(run(True, vintage="2026-12-26")[1], "trước 28/12 ⇒ vẫn chặn")
s, bad = run(False)
ok(bad is None and "VGS" not in s["spells"] and "VGS" not in s["hose_now"], "False ⇒ loại mã chuyển")
print(f"OK — {N} assertion PASS (hnx_transfer_selfcheck.py)")
