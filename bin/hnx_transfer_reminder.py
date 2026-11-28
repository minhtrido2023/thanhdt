#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Nhắc một lần 20/12/2026 cho đợt chuyển cổ phiếu HNX → HOSE (user yêu cầu 28/11/2026).

CHỈ ĐỌC: so bảng sàn HNX hôm nay (VNDirect) với `trading_bot/hnx_transfer.TRANSFER_TICKERS` và in MỘT
dòng '📋 ...' (fund_bench_cron.sh chuyển lên Trading Daily; lỗi lấy dữ liệu ⇒ rc≠0, wrapper cũng báo).
Không tự sửa danh sách. Cron `20 12` lặp hằng năm ⇒ ngoài năm 2026 thì im lặng.
"""
import datetime as dt
import json
import os
import sys
import urllib.request
from zoneinfo import ZoneInfo

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wc_paths  # noqa: E402

sys.path.insert(0, wc_paths.find_wc_root(__file__))
from trading_bot import hnx_transfer as T  # noqa: E402

URL = "https://api-finfo.vndirect.com.vn/v4/stocks?q=type:STOCK~floor:HNX&size=3000"


def message(live: set, frozen: set, flag) -> str:
    added, gone = sorted(live - frozen), sorted(frozen - live)
    diff = (f"LỆCH: mới trên HNX {added or '—'}; không còn trên HNX {gone or '—'} ⇒ cập nhật "
            "trading_bot/hnx_transfer.py" if added or gone else "danh sách khớp")
    return (f"📋 HNX→HOSE (nhắc 20/12): phiên HNX cuối 23/12, tạm ngừng 24–25/12, HOSE từ 28/12. "
            f"HNX hôm nay {len(live)} mã, danh sách cổng {len(frozen)} mã: {diff}. "
            f"VNINDEX_INCLUDES_TRANSFERRED={flag} (None = chờ thông báo HOSE). Việc cần làm: đọc thông báo "
            f"gốc HOSE/VNX (mốc ngày, biên độ 28/12); vị thế mã HNX muốn xử lý phải xong trước hết 23/12.")


def main() -> int:
    if not T.FIRST_HOSE_DATE.startswith(str(dt.datetime.now(ZoneInfo("Asia/Ho_Chi_Minh")).year)):
        return 0
    req = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0", "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as r:
        j = json.load(r)
    live = {x["code"] for x in j["data"] if x.get("status") != "delisted"}
    if not live or j.get("totalElements", 0) > len(j["data"]):
        print(f"VNDirect HNX trả thiếu/rỗng ({len(live)} mã) — kiểm tay danh sách chuyển sàn", file=sys.stderr)
        return 2
    print(message(live, set(T.TRANSFER_TICKERS), T.VNINDEX_INCLUDES_TRANSFERRED))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
