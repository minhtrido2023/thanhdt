# -*- coding: utf-8 -*-
"""anomaly_gate_prod_parity_selfcheck.py — D1 mở rộng (job Taylor_20260721_092529).

So bản inline trong deploy_golive_dt5g_v4/golive_recommend_v23.py (PRODUCTION) với bản
dùng chung anomaly_gate.anomaly_excluded trên MỌI phiên giao dịch trong 60 ngày gần nhất
(gồm cả ngày có cờ anomaly active lẫn ngày không cờ) — phải zero-diff thì refactor
"production gọi module chung" mới là refactor thuần tuý.

Read-only: KHÔNG sửa file nào, chỉ exec đúng nguyên văn thân hàm inline hiện tại.
"""
import io
import json
import os
import subprocess
import sys
from datetime import date, timedelta

import pandas as pd

W = r"/home/trido/thanhdt/WorkingClaude"
sys.path.insert(0, W)
PROJECT = "lithe-record-440915-m9"

from anomaly_gate import anomaly_excluded as shared, anomaly_skipped

# --- bản inline production PRE-PATCH, ghim vào 1 git rev bất biến (commit 569bdca, ngay
# trước khi golive_recommend_v23.py được sửa thành delegate sang anomaly_gate.py) — KHÔNG
# đọc file production hiện tại: từ 2026-07-21 nó chỉ còn 1 dòng gọi module chung, exec
# nguyên văn sẽ NameError (_anomaly_excluded_shared không có trong ns). Ghim git rev để bài
# test không rot theo lần refactor production tiếp theo.
PINNED_REV = "569bdca742b55a13314df4c83108b059ec14e543"
_o = subprocess.run(["git", "show", f"{PINNED_REV}:WorkingClaude/deploy_golive_dt5g_v4/golive_recommend_v23.py"],
                     cwd=W, capture_output=True, text=True)
if _o.returncode != 0:
    raise RuntimeError(f"không đọc được rev ghim {PINNED_REV}: {_o.stderr}")
src = _o.stdout
body = src[src.index("def anomaly_excluded"):src.index("def capit_adv_caps")]
ns = {"os": os, "json": json, "pd": pd, "WORKDIR": W, "ANOMALY_TTL_DAYS": 30}
exec("from datetime import timedelta\n" + body, ns)
prod = ns["anomaly_excluded"]

# --- tập ngày: mọi phiên giao dịch trong 60 ngày gần nhất ---
o = subprocess.run(["bq", "query", "--use_legacy_sql=false", f"--project_id={PROJECT}",
                    "--format=csv", "--max_rows=200",
                    "SELECT time FROM tav2_bq.vnindex_5state_dt5g_live "
                    "ORDER BY time DESC LIMIT 60"], capture_output=True, text=True)
if o.returncode != 0:
    raise RuntimeError(o.stdout + o.stderr)
days = sorted(pd.read_csv(io.StringIO(o.stdout))["time"].astype(str))

flags = json.load(open(os.path.join(W, "data", "anomaly_flags.json"), encoding="utf-8"))
# "_meta" là dấu độ tươi CỦA CẢ FILE (anomaly_scan.py write_flags(), audit §14 2026-08-01),
# KHÔNG phải 1 cờ mã CK — không có "last_alert". anomaly_excluded() production đã loại tường
# minh key bắt đầu bằng "_"; selfcheck NÀY tự duyệt flags.items() riêng cho dòng in debug,
# bỏ sót cùng exclusion nên crash KeyError khi chạy lại lần đầu sau khi _meta được thêm vào
# (bắt được bởi bin/run_selfchecks.sh — chính selfcheck production đã PASS lúc đó vì đi qua
# anomaly_excluded(), file NÀY không được re-run cùng lúc).
print(f"cờ hiện có: { {t: f['last_alert'] for t, f in flags.items() if not t.startswith('_')} }")

# Từ 2026-11-27 (user duyệt) bản dùng chung CỐ Ý bỏ qua cờ người dùng duyệt gỡ + cờ giá giả đã
# rút; bản ghim pre-patch không biết 2 cơ chế này. Parity đúng: shared == prod − skipped, VÀ mỗi mã
# skipped phải có chỗ dựa đọc THẲNG từ file (không tin lời module đang bị kiểm).
cp = os.path.join(W, "data", "anomaly_clearances.json")
clear_rows = json.load(open(cp, encoding="utf-8"))["clearances"] if os.path.exists(cp) else []


def backed(t, d):
    r = flags[t].get("retracted")
    if isinstance(r, dict) and str(r.get("on", "9999")) <= d:
        return True
    return any(c.get("ticker") == t and c.get("flag_date") == flags[t]["last_alert"]
               and c.get("decided_by") == "user" and str(c.get("decided_on", "9999")) <= d
               for c in clear_rows)


diffs, n_active, n_empty, n_skip = [], 0, 0, 0
for d in days:
    a, b, sk = prod(d), shared(d), set(anomaly_skipped(d))
    unbacked = sorted(t for t in sk if not backed(t, d))
    if unbacked:
        diffs.append((d, "skipped KHÔNG có chỗ dựa trong file", unbacked))
    n_skip += bool(sk)
    a = a - sk
    if a != b:
        diffs.append((d, sorted(a), sorted(b)))
    (n_active := n_active + 1) if a else (n_empty := n_empty + 1)

print(f"\nso sánh {len(days)} phiên ({days[0]} → {days[-1]})")
print(f"  ngày CÓ cờ active : {n_active}")
print(f"  ngày KHÔNG cờ     : {n_empty}")
print(f"  ngày có cờ bỏ qua : {n_skip}")
print(f"  diff              : {len(diffs)}")
for d in diffs:
    print("   ", d)

# Ca "ngày KHÔNG cờ" trong 60 phiên gần nhất KHÔNG còn đảm bảo tự nhiên (2026-09-22: 13 cờ chồng
# TTL 30 ngày liên tục từ 2026-06-24 → không có khoảng trống). Thay vì phụ thuộc may rủi dữ liệu
# thật, thêm 1 ngày probe TẤT ĐỊNH: bất kỳ ngày nào TRƯỚC min(last_alert) của mọi cờ hiện có chắc
# chắn rỗng (anomaly_excluded chỉ active khi asof >= last_alert — xem anomaly_gate.py:95-99).
real_flags = {t: f for t, f in flags.items() if not t.startswith("_")}
earliest = min(date.fromisoformat(f["last_alert"]) for f in real_flags.values())
probe_day = str(earliest - timedelta(days=1))
pa, pb = prod(probe_day), shared(probe_day)
probe_diff = pa != pb
probe_empty = not pa
print(f"\nprobe rỗng tất định ({probe_day}, trước mọi last_alert hiện có): "
      f"prod={sorted(pa)} shared={sorted(pb)} diff={probe_diff}")
if probe_diff:
    diffs.append((probe_day, sorted(pa), sorted(pb)))
if probe_empty:
    n_empty += 1

ok = len(diffs) == 0 and len(days) >= 15 and n_active >= 1 and n_empty >= 1 and probe_empty
print(("\nPASS — zero-diff, phủ cả 2 loại ngày" if ok else "\nFAIL"))
sys.exit(0 if ok else 1)
