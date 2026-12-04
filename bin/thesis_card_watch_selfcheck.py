#!/usr/bin/env python3
"""Selfcheck thesis_card_watch.build (dữ liệu bơm) + notify stub. env -u TZ / TZ=Pacific/Kiritimati."""
import copy
import datetime as dt
import os
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import thesis_card_watch as W  # noqa: E402
import thesis_cards as T  # noqa: E402

fails = []


def check(n, c, d=""):
    print(("PASS " if c else "FAIL ") + n + (f"  [{d}]" if d and not c else ""))
    if not c:
        fails.append(n)


doc = copy.deepcopy(T.read_json(T.CARDS))
# Ghim fixture: các test dưới mô phỏng ngày 24/11 nên cần FPT-M1/M2 CHƯA chấm và thẻ FPT rà lần cuối
# 22/11 — đúng trạng thái thật lúc đó. Không ghim thì test gãy mỗi khi thẻ thật được chấm/rà
# (FPT rev4 04/12/2026 chấm M1/M2 ⇒ 3 FAIL giả). Chỉ sửa bản sao trong bộ nhớ.
_fpt = max((c for c in doc["cards"] if c["ticker"] == "FPT"), key=lambda c: c["rev"])
for _m in _fpt["milestones"]:
    if _m["id"] in ("FPT-M1", "FPT-M2"):
        _m["status"], _m["checked_at"] = "pending", None
_fpt["last_review_at"] = "2026-11-22"
asof = dt.date(2026, 11, 24)
pos = {"SpaceX": {"FPT": {"qty": 800, "cost": 51137.5, "market": 45000}, "NNC": {"qty": 400, "cost": 46675, "market": 47450},
                  "VGS": {"qty": 2300, "cost": 20000, "market": 19200}},
       "ZaloPay": {"FPT": {"qty": 500, "cost": 51160, "market": 45000}, "NNC": {"qty": 300, "cost": 46950, "market": 47450},
                   "VGS": {"qty": 1500, "cost": 20000, "market": 19200}}}
ts = {"SpaceX": "2026-11-20T23:30:10", "ZaloPay": "2026-11-20T23:30:08"}
L, n = W.build(doc, asof, pos, ts, "dnse_raw_2026-11-20.jsonl")
txt = "\n".join(L)
check("mốc 27/11 (còn 3 ngày) được nhắc", "FPT-M1" in txt and "còn 3 ngày" in txt)
check("mốc 30/11 (6 ngày) chưa nhắc", "FPT-M2" not in txt)
check("FPT −12% chưa chạm ngưỡng 15%", "SpaceX FPT: giá 45.000 vs vốn 51.137,5 = -12,0%" in txt and "ZaloPay FPT: giá 45.000 vs vốn 51.160,0 = -12,0%" in txt and "T23:30:10." not in txt and "MỞ RÀ" not in txt, txt)
# mutation: giá 43.000 ⇒ −15,9% ⇒ mở rà
p2 = copy.deepcopy(pos)
p2["SpaceX"]["FPT"]["market"] = 43000
L2, n2 = W.build(doc, asof, p2, ts, "f")
check("giá −15,9% ⇒ MỞ RÀ 48 GIỜ (không phải lệnh bán)", any("MỞ RÀ 48 GIỜ" in x and "không phải lệnh bán" in x for x in L2))
check("đúng −15,0% ⇒ chạm", any("MỞ RÀ" in x for x in W.build(doc, asof, {"SpaceX": {"FPT": {"qty": 1, "cost": 100, "market": 85}}}, ts, "f")[0]))
check("−14,9% ⇒ chưa chạm", not any("MỞ RÀ" in x for x in W.build(doc, asof, {"SpaceX": {"FPT": {"qty": 1, "cost": 100, "market": 85.1}}}, ts, "f")[0]))
# quá hạn
L3, _ = W.build(doc, dt.date(2026, 12, 12), pos, ts, "f")
check("quá hạn chưa chấm ⇒ QUÁ HẠN", any("QUÁ HẠN" in x and "FPT-M1" in x for x in L3))
d4 = copy.deepcopy(doc)
for c in d4["cards"]:
    for m in c["milestones"]:
        if m["id"] == "FPT-M1":
            m["status"] = "checked_ok"
            m["checked_at"] = "2026-11-28"
L4, _ = W.build(d4, dt.date(2026, 12, 12), pos, ts, "f")
check("mốc đã chấm không nhắc lại", not any("FPT-M1" in x for x in L4))
# thẻ quá 30 ngày
L5, _ = W.build(doc, dt.date(2026, 12, 30), pos, ts, "f")
check("thẻ >30 ngày ⇒ nhắc rà", any(x.startswith("- FPT: last_review_at") for x in L5))
# fail-loud thiếu giá
L6, _ = W.build(doc, asof, {}, {}, None)
check("thiếu dữ liệu giá ⇒ nói thẳng lý do", any("KHÔNG đọc được giá" in x for x in L6))
L7, _ = W.build(doc, asof, {"SpaceX": pos["SpaceX"]}, ts, "f")
check("thiếu 1 account ⇒ cảnh báo, không đoán", any("ZaloPay: không có bản ghi" in x for x in L7))
L8, _ = W.build(doc, dt.date(2026, 11, 30), pos, ts, "f")
check("giá cũ >4 ngày ⇒ cảnh báo", any("giá cũ" in x for x in L8))
# notify stub: lệnh được gọi với TÊN kênh (không ID trần)
with tempfile.TemporaryDirectory() as td:
    stub = os.path.join(td, "stub.sh")
    out = os.path.join(td, "out.txt")
    open(stub, "w").write(f'#!/bin/bash\necho "$2" > {out}\n')
    os.chmod(stub, 0o755)
    env = dict(os.environ, TCW_NOTIFY_CMD=stub)
    r = subprocess.run([sys.executable, os.path.join(os.path.dirname(__file__), "thesis_card_watch.py"), "--asof", "2026-11-24", "--notify"],
                       env=env, capture_output=True, text=True)
    check("--notify gọi kênh theo TÊN", r.returncode == 0 and open(out).read().strip() == "discretionary_stocks", r.stderr)
    r = subprocess.run([sys.executable, os.path.join(os.path.dirname(__file__), "thesis_card_watch.py"), "--asof", "2026-11-24", "--notify", "--dry-run"],
                       env=env, capture_output=True, text=True)
    check("--dry-run không POST", "notify=off" in r.stdout)
# ---------------------------------------------------------------- 1B.4 mục 2: Shadow V2.2 (CHỈ CẢNH BÁO)
def shadow_tests():
    import contextlib
    import io
    import shadow_v22_view_selfcheck as SVS     # make_shadow + sandbox; re-import W/SV từ cùng thư mục
    W2, SV = SVS.W, SVS.SV
    d0 = dt.date(2026, 12, 3)
    with tempfile.TemporaryDirectory() as td:
        v = SV.load(now=SV.eod(d0), out_dir=SVS.make_shadow(os.path.join(td, "th"), d0, crp=("MBB",), ins=("PNJ",)))
        lines, nn = SV.thesis_lines(v, ["FPT", "NNC", "VGS", "DRI", "SIP", "MBB", "PNJ", "SSI", "PWQ", "ZZZ"])
        t = "\n".join(lines)
        row = {x.split(":")[0].replace("- ⚠️ ", "").replace("- ", ""): x for x in lines if x.startswith("- ")}
        check("shadow: 4 cảnh báo (VGS Q1, SSI Q1 route chưa kiểm định, MBB CRP, PNJ insider)", nn == 4, t)
        check("shadow: VGS = Q1 ⇒ cảnh báo Q1_WATCH", "⚠️" in row["VGS"] and "đang ở Q1_WATCH" in row["VGS"], t)
        check("shadow: Q1 route chưa kiểm định ⇒ cảnh báo riêng", "⚠️" in row["SSI"] and "CHƯA kiểm định" in row["SSI"], t)
        check("shadow: POWER+Q1 ⇒ không cảnh báo Q1", "⚠️" not in row["PWQ"] and "POWER_NO_SIGNAL_HIST" in row["PWQ"], t)
        check("shadow: MBB CRP ⇒ cảnh báo", "⚠️" in row["MBB"] and "CAPITAL_RAISE_PENDING" in row["MBB"].split("⇒")[-1], t)
        check("shadow: PNJ insider ⇒ cảnh báo", "⚠️" in row["PNJ"] and "insider_sell_warning" in row["PNJ"].split("⇒")[-1], t)
        check("shadow: FPT sạch, ZZZ vắng ⇒ không cảnh báo", "⚠️" not in row["FPT"] and "không có trong shadow" in row["ZZZ"], t)
        check("shadow: nhãn CHỈ CẢNH BÁO, không lệnh bán", "KHÔNG phải lệnh bán" in t)
        check("shadow: view None ⇒ rỗng", SV.thesis_lines(None, ["VGS"]) == ([], 0))
        base_l, base_n = W2.build(doc, d0, {}, {}, "f.jsonl")
        check("build shadow=None ⇒ y hệt", W2.build(doc, d0, {}, {}, "f.jsonl", shadow=None) == (base_l, base_n))
        l1, n1 = W2.build(doc, d0, {}, {}, "f.jsonl", shadow=v)
        act = sorted(tk for tk, c in W2.T.latest_cards(doc).items() if c.get("status") == "active")
        _, nd = SV.thesis_lines(v, act)
        check("build shadow có ⇒ chỉ THÊM khối (d)", all(x in l1 for x in base_l)
              and any(x.startswith("(d) Shadow V2.2") for x in l1) and n1 == base_n + nd, f"{base_n}->{n1} nd={nd}")
        orig = SV.thesis_lines
        SV.thesis_lines = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("boom"))
        try:
            with contextlib.redirect_stderr(io.StringIO()) as e:
                lf, nf = W2.build(doc, d0, {}, {}, "f.jsonl", shadow=v)
        finally:
            SV.thesis_lines = orig
        check("build: khối (d) lỗi ⇒ fail-open, khối cũ y hệt", (lf, nf) == (base_l, base_n) and "boom" in e.getvalue())
        # main(): stub notify (ghi $1 = text), shadow sandbox
        stub, outp = os.path.join(td, "n.sh"), os.path.join(td, "n.txt")
        open(stub, "w").write(f'#!/bin/bash\nprintf "%s" "$1" > {outp}\n')
        os.chmod(stub, 0o755)
        sdir = SVS.make_shadow(os.path.join(td, "main"), d0)          # p2 01/12, itf 02/12
        old = (os.environ.get("TCW_NOTIFY_CMD"), W2.THESIS_SHADOW_DIR)
        os.environ["TCW_NOTIFY_CMD"] = stub
        W2.THESIS_SHADOW_DIR = sdir

        def run(args):
            if os.path.exists(outp):
                os.remove(outp)
            o, e_ = io.StringIO(), io.StringIO()
            with contextlib.redirect_stdout(o), contextlib.redirect_stderr(e_):
                rc = W2.main(args)
            return rc, (open(outp).read() if os.path.exists(outp) else ""), e_.getvalue()
        try:
            rc, txt, _ = run(["--asof", "2026-12-03", "--notify"])
            check("main(): shadow có ⇒ tin notify có khối (d) + banner", rc == 0 and "(d) Shadow V2.2" in txt
                  and "Shadow V2.2 — MÔ TẢ" in txt and "P2 asof 2026-12-01" in txt, txt[-300:])
            rc, txt, _ = run(["--asof", "2026-11-24", "--notify"])
            check("main(): --asof quá khứ < shadow ⇒ KHÔNG dùng shadow mới hơn (PIT)", rc == 0 and txt
                  and "(d) Shadow V2.2" not in txt, txt[-200:])
            W2.THESIS_SHADOW_DIR = os.path.join(td, "nope")
            rc, txt, _ = run(["--asof", "2026-12-03", "--notify"])
            check("main(): shadow thiếu ⇒ không khối (d)", rc == 0 and txt and "(d) Shadow V2.2" not in txt)
            W2.THESIS_SHADOW_DIR = sdir
            o_load = SV.load
            SV.load = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("load hỏng"))
            try:
                rc, txt, err = run(["--asof", "2026-12-03", "--notify"])
            finally:
                SV.load = o_load
            check("main(): load ném exception ⇒ fail-open rc 0, tin vẫn gửi", rc == 0 and txt
                  and "(d) Shadow V2.2" not in txt and "load hỏng" in err, err[-200:])
        finally:
            if old[0] is None:
                os.environ.pop("TCW_NOTIFY_CMD", None)
            else:
                os.environ["TCW_NOTIFY_CMD"] = old[0]
            W2.THESIS_SHADOW_DIR = old[1]
    check("cờ THESIS_SHADOW_DISPLAY mặc định bật", W2.THESIS_SHADOW_DISPLAY is True)


shadow_tests()

check("kênh có trong discord_channels.json", "discretionary_stocks" in T.read_json(os.path.join(T.MIKE, "kb", "discord_channels.json"))["channels"])
print(f"\n{'ALL PASS' if not fails else 'FAILED: ' + str(fails)}  (TZ={os.environ.get('TZ')!r})")
sys.exit(1 if fails else 0)
