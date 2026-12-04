#!/usr/bin/env python3
"""Selfcheck collect_order_history.py — 0 gọi DNSE thật (fetch_fn giả), fixture trong tempfile.

[1] ghi bản ghi kind=order_history đúng tag account_no cấp bản ghi + payload
[2] chạy lại cùng dữ liệu ⇒ 'unchanged', không nối thêm dòng (idempotent)
[3] fill tăng (khớp thêm) ⇒ ghi bản mới
[4] envelope sai tiểu khoản ⇒ raise (§12), không ghi
[5] envelope không có list data ⇒ raise
[6] không có lệnh khớp ⇒ 'empty', không ghi
[7] verify_account_snapshot đọc được bản ghi vừa ghi (end-to-end với reader)
"""
import json
import os
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import collect_order_history as C  # noqa: E402
import verify_account_snapshot as VAS  # noqa: E402

PASS, FAIL = [], []


def check(name, cond, detail=""):
    (PASS if cond else FAIL).append(name)
    print(("  ✓ " if cond else "  ✗ ") + name + (f"   [{detail}]" if detail and not cond else ""))


ACC, NO, DATE = "TestAcc", "0009990001", "2026-10-21"


def env(orders, acct=NO):
    return {"accountNo": acct, "data": orders, "_pages": 1, "_page_size": 100}


def od(oid, sym, side, fq):
    return {"id": f"20261021_{oid}", "symbol": sym, "side": side, "fillQuantity": fq,
            "quantity": fq, "averagePrice": 15400, "accountNo": None,
            "modifiedDate": "2026-10-21T07:38:03Z", "transDate": DATE}


def lines(tmp):
    p = os.path.join(tmp, f"dnse_raw_{DATE}.jsonl")
    return open(p, encoding="utf-8").read().splitlines() if os.path.exists(p) else []


def main():
    tmp = tempfile.mkdtemp(prefix="coh_selfcheck_")
    try:
        f1 = lambda no, d: env([od(1, "DRI", "NS", 1200)])  # noqa: E731
        st, n = C.collect(ACC, DATE, tmp, fetch_fn=f1, account_no=NO)
        recs = [json.loads(x) for x in lines(tmp)]
        check("[1] ghi 1 bản ghi order_history", st == "written" and len(recs) == 1, f"{st} {recs}")
        check("[1] tag account_no cấp bản ghi + payload đúng",
              recs and recs[0]["kind"] == "order_history" and recs[0]["account_no"] == NO
              and recs[0]["payload"]["accountNo"] == NO)
        st, _ = C.collect(ACC, DATE, tmp, fetch_fn=f1, account_no=NO)
        check("[2] chạy lại ⇒ unchanged, không nối thêm", st == "unchanged" and len(lines(tmp)) == 1)
        f3 = lambda no, d: env([od(1, "DRI", "NS", 1200), od(2, "SCL", "NS", 800)])  # noqa: E731
        st, n = C.collect(ACC, DATE, tmp, fetch_fn=f3, account_no=NO)
        check("[3] có lệnh khớp mới ⇒ ghi thêm", st == "written" and len(lines(tmp)) == 2, st)
        try:
            C.collect(ACC, DATE, tmp, fetch_fn=lambda no, d: env([od(3, "X", "NB", 1)], acct="0000"),
                      account_no=NO)
            check("[4] sai tiểu khoản ⇒ raise", False)
        except RuntimeError:
            check("[4] sai tiểu khoản ⇒ raise, không ghi", len(lines(tmp)) == 2)
        try:
            C.collect(ACC, DATE, tmp, fetch_fn=lambda no, d: {"error": "x"}, account_no=NO)
            check("[5] envelope lạ ⇒ raise", False)
        except RuntimeError:
            check("[5] envelope lạ ⇒ raise", True)
        st, _ = C.collect(ACC, "2026-10-22", tmp, fetch_fn=lambda no, d: env([]), account_no=NO)
        check("[6] không có lệnh khớp ⇒ empty, không tạo file",
              st == "empty" and not os.path.exists(os.path.join(tmp, "dnse_raw_2026-10-22.jsonl")))
        import io, contextlib
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = C.main(["--account", ACC, "--date", DATE, "--exec-dir", tmp],
                        fetch_fn=lambda no, d: (_ for _ in ()).throw(RuntimeError("DNSE 503")),
                        account_no=NO)
        check("[8] main(): lỗi DNSE ⇒ rc=2 + dòng mở đầu '❌'",
              rc == 2 and buf.getvalue().startswith("❌"), f"rc={rc} out={buf.getvalue()!r}")
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = C.main(["--account", ACC, "--catchup", "3", "--exec-dir", tmp],
                        fetch_fn=lambda no, d: env([]), account_no=NO)
        check("[9] main() chạy bù 3 phiên T2–T6 khi không có --date",
              rc == 0 and buf.getvalue().count("[collect_order_history]") == 3, buf.getvalue())
        check("[9b] recent_weekdays bỏ T7/CN", C.recent_weekdays(
            __import__("datetime").date(2026, 12, 7), 3) == ["2026-12-03", "2026-12-04", "2026-12-07"])
        old = VAS.EXEC_DIR
        VAS.EXEC_DIR = tmp
        try:
            ev, hist, err = VAS.dnse_fill_events_tagged(NO, DATE)
        finally:
            VAS.EXEC_DIR = old
        got = sorted((e[2], e[3], e[4]) for e in (ev or []))
        check("[7] verify_account_snapshot đọc đúng 2 lệnh tay, không trùng",
              err is None and got == [("DRI", "sell", 1200.0), ("SCL", "sell", 800.0)], str(got))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print(f"\n{len(PASS)} PASS / {len(FAIL)} FAIL")
    sys.exit(1 if FAIL else 0)


if __name__ == "__main__":
    main()
