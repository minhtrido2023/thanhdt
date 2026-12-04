#!/usr/bin/env python3
"""collect_order_history.py --account <label> [--date YYYY-MM-DD] [--exec-dir DIR]

Thu order_history DNSE CUỐI NGÀY (mọi lệnh khớp, GỒM LỆNH USER ĐẶT TAY trên app) và nối vào
`dnse_raw_<date>.jsonl` dạng `kind=order_history` — nguồn mà `verify_account_snapshot.py` đọc
để thấy lệnh tay (sự cố 2026-12-03 vị thế ma SCL/DRI, FINAL_PLAN council prod_strat_8l_v22
Bước 0.1). Trước đây bản ghi này CHỈ có khi ai đó chạy `manual_actions.py --verify`
(cả lịch sử 4 bản ghi) ⇒ lệnh tay chưa khai là vô hình. User duyệt cron 2026-12-04.

- Đọc HẾT các trang: tái dùng `manual_actions._dnse_fetch` (trang lặp / chạm trần ⇒ raise,
  không bao giờ kết luận "không có lệnh" từ danh sách có thể cụt).
- Ghi: tái dùng `manual_actions._archive_raw` (tag `account_no` cấp bản ghi = tiểu khoản
  envelope trả về — §12).
- Idempotent: cùng tập (id, fillQuantity) đã có trong file ngày đó ⇒ không ghi thêm.
- Chỉ ĐỌC broker; không đặt/huỷ lệnh, không sửa plan/journal/sổ khai.
Exit: 0 = đã ghi hoặc không đổi; 2 = lỗi đọc DNSE / envelope lạ (log rõ, cron ghi log).
⚠️ KHÔNG chạy `--date 2026-07-10` cho ZaloPay: fill VHC 600 ngày đó đã nằm trong seed
   `missing_fills_broker_confirmed` (data/account_seed_capital.json) ⇒ reconcile_equity sẽ đếm 2 lần.
"""
import argparse
import datetime as dt
import json
import os
import sys
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import manual_actions as MA  # noqa: E402

ICT = ZoneInfo("Asia/Ho_Chi_Minh")


def fill_signature(orders):
    """Tập (id, fillQuantity) của lệnh có khớp — dùng so idempotent."""
    return {(str(o.get("id")), int(o.get("fillQuantity") or 0))
            for o in (orders or []) if isinstance(o, dict) and (o.get("fillQuantity") or 0) > 0}


def archived_signature(exec_dir, date, account_no):
    """Hợp mọi (id, fillQuantity) đã nối cho tiểu khoản này trong dnse_raw_<date>.jsonl."""
    sig = set()
    path = MA.raw_log_path(exec_dir, date)
    if not os.path.exists(path):
        return sig
    with open(path, encoding="utf-8") as f:
        for line in f:
            if '"order_history"' not in line:
                continue
            try:
                r = json.loads(line)
            except json.JSONDecodeError:
                continue
            if r.get("kind") != "order_history" or str(r.get("account_no")) != str(account_no):
                continue
            sig |= fill_signature((r.get("payload") or {}).get("data"))
    return sig


def collect(account, date, exec_dir, fetch_fn=None, account_no=None):
    """Trả (status, n_fills). status ∈ {'written', 'unchanged', 'empty'}. Lỗi ⇒ raise."""
    acc_no = str(account_no or MA.account_no_for(account))
    env = (fetch_fn or MA._dnse_fetch)(acc_no, date)
    if not isinstance(env, dict) or not isinstance(env.get("data"), list):
        raise RuntimeError(f"envelope order_history lạ: {str(env)[:200]}")
    if str(env.get("accountNo")) != acc_no:
        raise RuntimeError(f"envelope accountNo={env.get('accountNo')} ≠ {acc_no} (§12)")
    new = fill_signature(env["data"])
    if not new:
        return "empty", 0
    if new <= archived_signature(exec_dir, date, acc_no):
        return "unchanged", len(new)
    MA._archive_raw(exec_dir, account, date, env)
    return "written", len(new)


def recent_weekdays(today, n):
    """n ngày T2–T6 gần nhất tính cả `today` (cũ → mới). Ngày lễ không có lệnh ⇒ 'empty', vô hại."""
    out, d = [], today
    while len(out) < n:
        if d.weekday() < 5:
            out.append(d.isoformat())
        d -= dt.timedelta(days=1)
    return sorted(out)


def main(argv=None, fetch_fn=None, account_no=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--account", required=True)
    ap.add_argument("--date", default=None, help="1 ngày cụ thể; mặc định = hôm nay ICT + chạy bù")
    ap.add_argument("--catchup", type=int, default=5,
                    help="khi không truyền --date: thu lại N phiên T2–T6 gần nhất (idempotent) — "
                         "bù ngày cron lỡ (vd host tắt 01/12/2026)")
    ap.add_argument("--exec-dir", default=None)
    a = ap.parse_args(argv)
    dates = [a.date] if a.date else recent_weekdays(dt.datetime.now(ICT).date(), max(1, a.catchup))
    exec_dir = a.exec_dir or MA.exec_dir_for()
    rc = 0
    for date in dates:
        try:
            status, n = collect(a.account, date, exec_dir, fetch_fn=fetch_fn, account_no=account_no)
        except Exception as e:  # noqa: BLE001 — log rõ; verify vẫn có bất biến KL broker
            # tiền tố ❌ để cron_health_check bắt được (arch-review r3)
            print(f"❌ [collect_order_history] {a.account} {date} LỖI: {e}")
            rc = 2
            continue
        print(f"[collect_order_history] {a.account} {date}: {status} ({n} lệnh khớp)")
    return rc


if __name__ == "__main__":
    sys.exit(main())
