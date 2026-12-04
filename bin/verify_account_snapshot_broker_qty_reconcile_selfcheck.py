#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Selfcheck Bước 0.1 (FINAL_PLAN council prod_strat_8l_v22, sự cố 2026-12-03 vị thế ma).

Sự cố thật: `verified_snapshot_SpaceX_2026-12-03.json` còn SCL 800 (broker 0) và DRI 4.500
(broker 3.300) vì (1) `dnse_fill_events` bỏ qua kind `order_history` — nơi duy nhất ghi lệnh
user đặt TAY (DRI bán 21/10, SCL bán 29/10); (2) `--dates` lấy từ journal bot ⇒ ngày chỉ có lệnh
tay bị bỏ; (3) không có bất biến KL sổ dựng lại == KL broker.

Mỗi test dưới đây khoá 1 mutation cụ thể (arch-review r1, job 2026-12-04 — 7/7 mutation từng sống):
  M1 bản-sau-ghi-đè thay vì giữ fill lớn nhất     → [3a]
  M2 hoà fill dùng `>` thay `>=` (bản sau thắng)    → [3b]
  M3 bỏ lọc journal_ids khi cộng lệnh ngoài bot     → [8]
  M4 external_fill_dates bỏ lọc account             → [4b]
  M5 nới dung sai bất biến (>1cp)                   → [9a]
  M6 external_fill_dates bỏ chặn d > end            → [4c]
  M7 tắt WARN thiếu journal cho mọi ngày            → [10]
Thêm: bất biến chạy trên mã thiếu giá BQ [9c], thiếu positions asof [9b], tôn trọng khai báo
lệch [9d]; lọc transDate [1c]; tag account mâu thuẫn [1d].

0 side-effect: fixture trong tempfile (dọn cuối), EXEC_DIR + BQ/corp-action/rights/known-
discrepancy bị monkeypatch. Chạy: python3 mike/bin/verify_account_snapshot_broker_qty_reconcile_selfcheck.py
                                  env -u TZ python3 <...>  (phải PASS y hệt)
"""
import json
import os
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import verify_account_snapshot as VAS  # noqa: E402

PASS, FAIL = [], []
TMPS = []


def check(name, cond, detail=""):
    (PASS if cond else FAIL).append(name)
    print(("  ✓ " if cond else "  ✗ ") + name + (f"   [{detail}]" if detail and not cond else ""))


def mktmp():
    d = tempfile.mkdtemp(prefix="vas_brq_")
    TMPS.append(d)
    return d


ACC, ACC_NO, OTHER_NO = "TestAcc", "0009990001", "0009990002"
D1, D2, D3, D4 = "2026-10-20", "2026-10-21", "2026-10-22", "2026-10-23"


def orders_rec(orders):
    return {"kind": "orders", "payload": {"orders": orders}}


def hist_rec(account_no, data, rec_tag=None):
    r = {"kind": "order_history", "payload": {"accountNo": account_no, "data": data}}
    if rec_tag:
        r["account_no"] = rec_tag
    return r


def positions_rec(account_no, pos):
    return {"kind": "positions", "account_no": account_no,
            "payload": {"positions": [{"symbol": s, "openQuantity": q, "marketPrice": 10000}
                                      for s, q in pos.items()]}}


def o(oid, sym, side, fq, px=10000, acct=ACC_NO, ts="2026-10-20T03:00:00Z", trans=None):
    r = {"id": oid, "symbol": sym, "side": side, "fillQuantity": fq, "quantity": fq,
         "averagePrice": px, "accountNo": acct, "modifiedDate": ts}
    if trans:
        r["transDate"] = trans
    return r


def h(oid, sym, side, fq, date, px=10000, ts=None):
    """Lệnh dạng order_history: id 'YYYYMMDD_<id>', accountNo=None như DNSE thật."""
    return o(f"{date.replace('-', '')}_{oid}", sym, side, fq, px=px, acct=None,
             ts=ts or f"{date}T07:00:00Z", trans=date)


def write(tmp, date, recs):
    with open(os.path.join(tmp, f"dnse_raw_{date}.jsonl"), "w", encoding="utf-8") as f:
        for r in recs:
            f.write(json.dumps(r) + "\n")


def write_journal(tmp, date, rows):
    with open(os.path.join(tmp, f"exec_{ACC}_{date}_journal.csv"), "w", encoding="utf-8") as f:
        f.write("ts,event,parent_id,ticker,side,child_oid,qty,price,filled_total,book,play_type,note\n")
        for ts, tk, side, oid, q, px in rows:
            f.write(f"{ts},FILL,P-{tk},{tk},{side},{oid},{q},{px},0,LAG,LAG_LO,\n")


def build_fixture(tmp, with_history=True, broker_d3=None):
    # D1: bot mua SCL 800 (id 1001) + DRI 100 (id 1002)
    write(tmp, D1, [orders_rec([o(1001, "SCL", "NB", 800), o(1002, "DRI", "NB", 100)]),
                    positions_rec(ACC_NO, {"SCL": 800, "DRI": 100})])
    write_journal(tmp, D1, [("2026-10-20T10:00:00", "SCL", "buy", 1001, 800, 10000),
                            ("2026-10-20T10:01:00", "DRI", "buy", 1002, 100, 10000)])
    # D2: user bán TAY SCL 800 — CHỈ có trong order_history, KHÔNG có journal.
    # Kèm: lệnh account KHÁC; lệnh transDate D1 lẫn trong trang lịch sử (phải bị loại).
    recs = [positions_rec(ACC_NO, {"DRI": 100})]
    if with_history:
        recs.append(hist_rec(ACC_NO, [h(2001, "SCL", "NS", 800, D2),
                                      h(2009, "DRI", "NB", 999, D1)]))
        recs.append(hist_rec(OTHER_NO, [h(2002, "DRI", "NS", 500, D2)]))
        # tag cấp bản ghi mâu thuẫn payload ⇒ không đoán, bỏ qua
        recs.append(hist_rec(ACC_NO, [h(2003, "DRI", "NS", 50, D2)], rec_tag=OTHER_NO))
    write(tmp, D2, recs)
    # D3: bot mua DRI 200 (id 3001); poll `orders` cuối chỉ thấy 150, order_history 200.
    # Bot cũng mua NNC 50 (id 3002) mà poll `orders` HỤT, chỉ order_history có — journal có.
    broker_d3 = {"DRI": 300, "NNC": 50} if broker_d3 is None else broker_d3
    write(tmp, D3, [orders_rec([o(3001, "DRI", "NB", 150, ts="2026-10-22T03:00:00Z")]),
                    hist_rec(ACC_NO, [h(3001, "DRI", "NB", 200, D3, ts="2026-10-22T03:05:00Z"),
                                      h(3002, "NNC", "NB", 50, D3)]),
                    positions_rec(ACC_NO, broker_d3)])
    write_journal(tmp, D3, [("2026-10-22T10:00:00", "DRI", "buy", 3001, 200, 10000),
                            ("2026-10-22T10:05:00", "NNC", "buy", 3002, 50, 10000)])
    # D4 (> asof D3): lệnh tay sau asof — không được bổ sung vào dates
    write(tmp, D4, [hist_rec(ACC_NO, [h(4001, "DRI", "NS", 100, D4)]),
                    positions_rec(ACC_NO, {"DRI": 200, "NNC": 50})])


def run_main(tmp, dates=None, asof=D3):
    out = os.path.join(tmp, "out.json")
    argv = ["verify_account_snapshot.py", "--account", ACC, "--account-no", ACC_NO,
            "--dates", dates or f"{D1},{D3}", "--asof", asof, "--out", out]
    old_argv, rc = sys.argv, 0
    sys.argv = argv
    try:
        VAS.main()
    except SystemExit as e:
        rc = e.code or 0
    finally:
        sys.argv = old_argv
    with open(out, encoding="utf-8") as f:
        return rc, json.load(f)


def patch(tmp, prices=None, acks_path=None):
    VAS.EXEC_DIR = tmp
    VAS.KNOWN_DISCREPANCY_PATH = acks_path or os.path.join(tmp, "none.json")
    VAS.bq_close_prices = prices or (lambda tickers, asof: ({t: 10000.0 for t in tickers}, None))
    VAS.today_ict_iso = lambda: "1999-01-01"
    VAS.load_corp_actions = lambda: {}
    VAS.rights_sub.fill_events = lambda *a, **k: {}


def main():
    orig = (VAS.EXEC_DIR, VAS.KNOWN_DISCREPANCY_PATH, VAS.bq_close_prices, VAS.today_ict_iso,
            VAS.load_corp_actions, VAS.rights_sub.fill_events)
    try:
        print("[1-3] dnse_fill_events_tagged")
        tmp = mktmp()
        build_fixture(tmp)
        patch(tmp)
        ev2, hist2, err2 = VAS.dnse_fill_events_tagged(ACC_NO, D2)
        got2 = [(e[2], e[3], e[4]) for e in ev2]
        check("[1a] D2 đọc order_history: đúng 1 lệnh SCL bán 800",
              err2 is None and got2 == [("SCL", "sell", 800.0)], str(got2))
        check("[1b] lệnh account khác (DRI 500) bị loại", ("DRI", "sell", 500.0) not in got2)
        check("[1c] lệnh transDate khác ngày file (DRI 999 ngày D1) bị loại",
              ("DRI", "buy", 999.0) not in got2)
        check("[1d] tag account bản ghi mâu thuẫn payload ⇒ bỏ qua (DRI 50)",
              ("DRI", "sell", 50.0) not in got2)
        check("[1e] lệnh tay vào tập history_only", hist2 == {"2001"}, str(hist2))
        ev3, hist3, _ = VAS.dnse_fill_events_tagged(ACC_NO, D3)
        dri3 = [e for e in ev3 if e[2] == "DRI"]
        check("[2a] id 3001 / '20261022_3001' không bị đếm trùng", len(dri3) == 1, str(ev3))
        check("[2b] lệnh bot có ở cả 2 kind KHÔNG phải history_only", "3001" not in hist3,
              str(hist3))
        check("[3] giữ fillQuantity lớn nhất khi history lớn hơn nằm sau (200)",
              dri3 and dri3[0][4] == 200.0, str(dri3))
        ev2b, _err = VAS.dnse_fill_events(ACC_NO, D2)
        check("[1f] wrapper dnse_fill_events giữ nguyên chữ ký 2-tuple", ev2b == ev2)

        # [3a] M1: history fill NHỎ hơn nằm SAU orders ⇒ vẫn giữ fill lớn
        t3 = mktmp()
        write(t3, D1, [orders_rec([o(5001, "FPT", "NB", 200, ts="2026-10-20T03:00:00Z")]),
                       hist_rec(ACC_NO, [h(5001, "FPT", "NB", 150, D1, ts="2026-10-20T03:05:00Z")])])
        patch(t3)
        e, _, _ = VAS.dnse_fill_events_tagged(ACC_NO, D1)
        check("[3a] M1: history fill nhỏ hơn nằm sau ⇒ vẫn giữ 200", e and e[0][4] == 200.0, str(e))
        # [3b] M2: hoà fill ⇒ bản SAU thắng (luật chốt: mới hơn)
        write(t3, D2, [orders_rec([o(6001, "FPT", "NB", 100, px=10000, ts="2026-10-21T03:00:00Z")]),
                       hist_rec(ACC_NO, [h(6001, "FPT", "NB", 100, D2, px=10100,
                                           ts="2026-10-21T03:05:00Z")])])
        e, _, _ = VAS.dnse_fill_events_tagged(ACC_NO, D2)
        check("[3b] M2: hoà fill ⇒ bản ghi sau thắng (giá 10.100)", e and e[0][5] == 10100.0, str(e))

        print("[4] external_fill_dates")
        patch(tmp)
        got = VAS.external_fill_dates(ACC_NO, D1, D3)
        check("[4a] tìm đúng ngày chỉ có lệnh tay (D2)", D2 in got, str(got))
        t4 = mktmp()
        write(t4, D2, [hist_rec(OTHER_NO, [h(7001, "DRI", "NS", 500, D2)])])
        patch(t4)
        check("[4b] M4: ngày chỉ account KHÁC có lệnh tay ⇒ không trả",
              VAS.external_fill_dates(ACC_NO, D1, D3) == [])
        patch(tmp)
        check("[4c] M6: lệnh tay SAU asof (D4) ⇒ không trả", D4 not in got, str(got))

        print("[5] main(): fixture đúng ⇒ không vị thế ma")
        rc, res = run_main(tmp)
        pos = {p["ticker"]: p["qty"] for p in res["positions"]}
        check("[5a] verified=True, rc=0", res["verified"] is True and rc == 0,
              f"rc={rc} warnings={res['warnings']}")
        check("[5b] SCL không còn trong vị thế", "SCL" not in pos, str(pos))
        check("[5c] DRI = 300 khớp broker", pos.get("DRI") == 300.0, str(pos))
        check("[5d] D2 được tự bổ sung vào dates_included", D2 in res["dates_included"])
        check("[5e] D4 (sau asof) KHÔNG vào dates_included", D4 not in res["dates_included"])
        check("[5f] không cảnh báo 'missing journal' cho ngày lệnh tay",
              not any("missing exec_" in w and D2 in w for w in res["warnings"]))

        print("[6] MUTATION: broker không giữ DRI ⇒ phải fail-closed")
        t6 = mktmp()
        build_fixture(t6, broker_d3={"NNC": 50})
        patch(t6)
        rc6, res6 = run_main(t6)
        check("[6a] verified=False, rc=1", res6["verified"] is False and rc6 == 1, f"rc={rc6}")
        check("[6b] có WARN qty mismatch vs broker DRI",
              any(w.startswith("WARN qty mismatch vs broker DRI") for w in res6["warnings"]),
              str(res6["warnings"]))

        print("[7] MUTATION: mất order_history (tái hiện bug cũ) ⇒ bất biến broker bắt SCL ma")
        t7 = mktmp()
        build_fixture(t7, with_history=False)
        patch(t7)
        rc7, res7 = run_main(t7)
        check("[7a] verified=False", res7["verified"] is False, str(res7["warnings"]))
        check("[7b] có WARN qty mismatch vs broker SCL",
              any(w.startswith("WARN qty mismatch vs broker SCL") for w in res7["warnings"]),
              str(res7["warnings"]))

        print("[8] M3: lệnh bot chỉ có ở history nhưng journal CÓ ⇒ không cộng trùng vào journal")
        check("[8] NNC: không WARN qty mismatch raw↔journal",
              not any(w.startswith("WARN qty mismatch NNC") for w in res["warnings"]),
              str(res["warnings"]))
        check("[8b] NNC = 50 trong vị thế", pos.get("NNC") == 50.0, str(pos))

        print("[9] broker_qty_invariant (hàm thuần)")
        bp = {"VIB": {"qty": 47.0}, "MBB": {"qty": 175.0}}
        w = VAS.broker_qty_invariant({"VIB": 47.5}, bp, {}, D3)
        check("[9a] M5: phần lẻ 0,5cp ⇒ không WARN", w == [], str(w))
        w = VAS.broker_qty_invariant({"VIB": 48.0}, bp, {}, D3)
        check("[9a] M5: lệch đúng 1cp ⇒ WARN qty", any(x.startswith("WARN qty") for x in w), str(w))
        w = VAS.broker_qty_invariant({"DRI": 100.0}, None, {}, D3)
        check("[9b] thiếu positions broker asof mà sổ có vị thế ⇒ WARN qty",
              any(x.startswith("WARN qty") for x in w), str(w))
        check("[9b] sổ rỗng + thiếu positions ⇒ không WARN",
              VAS.broker_qty_invariant({"DRI": 0.0}, None, {}, D3) == [])
        ack = {"MBB": {"qty_delta": 110.0, "reason": "quyền mua", "expires_at": "2027-01-31"}}
        w = VAS.broker_qty_invariant({"MBB": 65.0}, bp, ack, D3)
        check("[9d] lệch khớp khai báo (broker − sổ == qty_delta) ⇒ INFO",
              w and w[0].startswith("INFO") and not any(x.startswith("WARN") for x in w), str(w))
        w = VAS.broker_qty_invariant({"MBB": 32.299999999999955}, {"MBB": {"qty": 52.0}},
                                     {"MBB": {"qty_delta": 20.0, "reason": "quyền mua",
                                              "expires_at": "2027-01-31"}}, D3)
        check("[9e] khai báo + sổ có phần lẻ corp-action (32,3 vs 52, delta 20) ⇒ INFO",
              w and w[0].startswith("INFO") and not any(x.startswith("WARN") for x in w), str(w))
        w = VAS.broker_qty_invariant({"MBB": 60.0}, bp, ack, D3)
        check("[9d] lệch KHÁC số khai báo ⇒ vẫn WARN qty",
              any(x.startswith("WARN qty") for x in w), str(w))
        # [9c] mã thiếu giá BQ vẫn bị bất biến soi (bị loại khỏi positions TRƯỚC đây)
        t9 = mktmp()
        build_fixture(t9, with_history=False)
        patch(t9, prices=lambda tickers, asof: ({t: 10000.0 for t in tickers if t != "SCL"}, None))
        _rc9, res9 = run_main(t9)
        check("[9c] SCL ma không có giá BQ ⇒ vẫn WARN qty mismatch vs broker SCL",
              any(x.startswith("WARN qty mismatch vs broker SCL") for x in res9["warnings"]),
              str(res9["warnings"]))

        print("[11] legacy-reopen lệch broker ⇒ loại khỏi P&L + coverage=False, KHÔNG làm verified=False")
        t11 = mktmp()
        # VPB legacy: bot bán 500 không có lịch sử mua (net âm), rồi mua lại 100; broker giữ 150.
        write(t11, D1, [orders_rec([o(8101, "VPB", "NS", 500)]), positions_rec(ACC_NO, {})])
        write_journal(t11, D1, [("2026-10-20T10:00:00", "VPB", "sell", 8101, 500, 10000)])
        write(t11, D3, [orders_rec([o(8102, "VPB", "NB", 100, ts="2026-10-22T03:00:00Z")]),
                        positions_rec(ACC_NO, {"VPB": 150})])
        write_journal(t11, D3, [("2026-10-22T10:00:00", "VPB", "buy", 8102, 100, 10000)])
        patch(t11)
        rc11, res11 = run_main(t11)
        check("[11a] có 'WARN reconstructed qty vs broker VPB'",
              any(x.startswith("WARN reconstructed qty vs broker VPB")
                  for x in res11["warnings"]), str(res11["warnings"]))
        check("[11b] VPB KHÔNG có trong positions (không vị thế ma)",
              "VPB" not in {x["ticker"] for x in res11["positions"]})
        check("[11c] pnl_coverage_complete=False (VPB ngoài P&L được nêu rõ)",
              res11["pnl_coverage_complete"] is False, str(res11.get("legacy_positions_excluded_from_pnl")))
        check("[11d] verified không bị kéo False bởi lô lẻ legacy", res11["verified"] is True and rc11 == 0,
              f"rc={rc11} {res11['warnings']}")

        print("[12] thứ tự trong ngày: bot mua 09:15 ICT, tay bán 09:33 ICT (02:33Z), bot mua 10:00")
        t12 = mktmp()
        write(t12, D3, [orders_rec([o(9001, "FPT", "NB", 100, px=10000, ts="2026-10-22T02:15:00Z"),
                                    o(9003, "FPT", "NB", 200, px=12000, ts="2026-10-22T03:00:00Z")]),
                        hist_rec(ACC_NO, [h(9002, "FPT", "NS", 100, D3, ts="2026-10-22T02:33:00Z")]),
                        positions_rec(ACC_NO, {"FPT": 200})])
        write_journal(t12, D3, [("2026-10-22T09:15:00", "FPT", "buy", 9001, 100, 10000),
                                ("2026-10-22T10:00:00", "FPT", "buy", 9003, 200, 12000)])
        patch(t12)
        rc12, res12 = run_main(t12, dates=D3)
        p12 = {x["ticker"]: x for x in res12["positions"]}
        check("[12a] không WARN cost mismatch FPT (journal sắp đúng giờ ICT)",
              not any(x.startswith("WARN cost mismatch FPT") for x in res12["warnings"]),
              str(res12["warnings"]))
        check("[12b] verified=True, FPT 200 @12.000 (lô mới sau khi về 0)",
              res12["verified"] is True and p12.get("FPT", {}).get("true_avg_cost") == 12000.0,
              f"rc={rc12} {p12.get('FPT')}")

        print("[13] bản ghi order_history thiếu tag account ⇒ WARN, không im lặng")
        t13 = mktmp()
        build_fixture(t13)
        with open(os.path.join(t13, f"dnse_raw_{D3}.jsonl"), "a", encoding="utf-8") as f:
            f.write(json.dumps({"kind": "order_history",
                                "payload": {"data": [h(9901, "DRI", "NS", 10, D3)]}}) + "\n")
        patch(t13)
        _rc13, res13 = run_main(t13)
        check("[13] WARN bản ghi order_history bị bỏ (thiếu tag)",
              any(x.startswith("WARN:") and "order_history bị bỏ" in x and D3 in x
                  for x in res13["warnings"]), str(res13["warnings"]))

        print("[14] quyền mua đã khai + dòng journal tay <MÃ>-RIGHTS-* ⇒ không đếm 2 lần")
        t14 = mktmp()
        write(t14, D1, [orders_rec([o(8201, "MBB", "NB", 65)]), positions_rec(ACC_NO, {"MBB": 65})])
        write_journal(t14, D1, [("2026-10-20T10:00:00", "MBB", "buy", 8201, 65, 22000)])
        write(t14, D3, [positions_rec(ACC_NO, {"MBB": 175})])
        write_journal(t14, D3, [("2026-10-22T10:00:00", "MBB", "buy", "MBB-RIGHTS-TESTACC-2026-10-22",
                                 110, 10000)])
        patch(t14)
        VAS.rights_sub.fill_events = lambda *a, **k: {D3: [(f"{D3}T23:59:59", "rights_subscription|e1|"
                                                            f"{D3}|", "MBB", "buy", 110.0, 10000.0)]}
        rc14, res14 = run_main(t14)
        p14 = {x["ticker"]: x["qty"] for x in res14["positions"]}
        check("[14a] verified=True, MBB = 175 khớp broker", res14["verified"] is True
              and p14.get("MBB") == 175.0, f"rc={rc14} {p14} {res14['warnings']}")
        check("[14b] không WARN qty mismatch MBB raw↔journal",
              not any(x.startswith("WARN qty mismatch MBB") for x in res14["warnings"]))
        check("[14c] có INFO bỏ dòng journal tay MBB-RIGHTS",
              any("MBB-RIGHTS-TESTACC" in x and x.startswith("INFO") for x in res14["warnings"]))
        VAS.rights_sub.fill_events = lambda *a, **k: {}

        print("[15] ngày CHỈ có bản ghi order_history thiếu tag (không vào dates) ⇒ vẫn WARN")
        t15 = mktmp()
        write(t15, D1, [orders_rec([o(1502, "DRI", "NB", 100)]), positions_rec(ACC_NO, {"DRI": 100})])
        write_journal(t15, D1, [("2026-10-20T10:01:00", "DRI", "buy", 1502, 100, 10000)])
        write(t15, D2, [positions_rec(ACC_NO, {"DRI": 100}),
                        {"kind": "order_history", "payload": {"data": [h(2990, "DRI", "NS", 5, D2)]}}])
        write(t15, D3, [positions_rec(ACC_NO, {"DRI": 100})])
        write_journal(t15, D3, [])
        patch(t15)
        _rc15, res15 = run_main(t15, dates=f"{D1},{D3}")
        check("[15a] D2 KHÔNG vào dates (không có lệnh hợp lệ)", D2 not in res15["dates_included"])
        check("[15b] vẫn WARN bản ghi thiếu tag ngày D2",
              any(x.startswith("WARN:") and "order_history bị bỏ" in x and D2 in x
                  for x in res15["warnings"]), str(res15["warnings"]))

        print("[10] M7: ngày bot trong --dates thiếu journal ⇒ vẫn WARN")
        t10 = mktmp()
        build_fixture(t10)
        os.remove(os.path.join(t10, f"exec_{ACC}_{D3}_journal.csv"))
        patch(t10)
        _rc10, res10 = run_main(t10)
        check("[10] WARN missing journal cho D3",
              any(x.startswith("WARN:") and "missing exec_" in x and D3 in x
                  for x in res10["warnings"]), str(res10["warnings"]))
    finally:
        (VAS.EXEC_DIR, VAS.KNOWN_DISCREPANCY_PATH, VAS.bq_close_prices, VAS.today_ict_iso,
         VAS.load_corp_actions, VAS.rights_sub.fill_events) = orig
        for d in TMPS:
            shutil.rmtree(d, ignore_errors=True)

    print(f"\n{len(PASS)} PASS / {len(FAIL)} FAIL")
    sys.exit(1 if FAIL else 0)


if __name__ == "__main__":
    main()
