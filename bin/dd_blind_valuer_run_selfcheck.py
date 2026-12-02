#!/usr/bin/env python3
"""Selfcheck dd_blind_valuer_run.py bằng claude GIẢ (DD_VALUER_CLAUDE_BIN + DD_VALUER_WORKDIR). Chạy dưới env -u TZ và TZ lạ."""
import hashlib
import json
import os
import stat
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
RUN = os.path.join(HERE, "dd_blind_valuer_run.py")
res = []


def chk(name, ok):
    res.append(bool(ok))
    print(("PASS " if ok else "FAIL ") + name)


def stub(td, name, body):
    p = os.path.join(td, name)
    open(p, "w", encoding="utf-8").write("#!/usr/bin/env bash\n" + body)
    os.chmod(p, os.stat(p).st_mode | stat.S_IEXEC)
    return p


def run(args, bin_, workdir, extra=None, stdin_text=None):
    env = dict(os.environ, DD_VALUER_CLAUDE_BIN=bin_, DD_VALUER_WORKDIR=workdir)
    env.update(extra or {})
    return subprocess.run([sys.executable, RUN] + args, input=stdin_text, capture_output=True, text=True, env=env)


with tempfile.TemporaryDirectory() as td:
    iso_dir = os.path.join(td, "isolated_reviewers")
    os.makedirs(iso_dir)
    dd_dir = os.path.join(td, "dd_XYZ_20261126")
    os.makedirs(dd_dir)

    clean_brief = os.path.join(td, "brief_clean.md")
    clean_txt = "Phân tích mô hình DCF/DS-RIM từ BCTC Q3/2026 trong thư mục nguồn, kiểm tra quỹ KTPL và XDCB.\n"
    open(clean_brief, "w", encoding="utf-8").write(clean_txt)

    good_stub = stub(
        td,
        "good.sh",
        'python3 -c \'import json, os; print(json.dumps({"type":"result","result":"PWD="+os.getcwd()+"\\nMIKE_SKIP="+os.environ.get("MIKE_SKIP",""),"total_cost_usd":0.42}))\'\n',
    )
    r = run(["--ticker", "XYZ", "--dir", dd_dir, "--brief", clean_brief], good_stub, iso_dir)
    out_dir = os.path.join(dd_dir, "blind_valuer")
    meta_p = os.path.join(out_dir, "blind_run.json")
    raw_p = os.path.join(out_dir, "blind_run_raw.md")
    meta = json.load(open(meta_p, encoding="utf-8")) if os.path.isfile(meta_p) else {}
    raw = open(raw_p, encoding="utf-8").read() if os.path.isfile(raw_p) else ""
    chk(
        "chạy sạch rc=0 + ghi blind_run.json & blind_run_raw.md",
        r.returncode == 0 and os.path.isfile(meta_p) and os.path.isfile(raw_p),
    )
    chk(
        "kiểm tra cô lập workdir + MIKE_SKIP=1 + md5 + cost_usd + ICT",
        ("PWD=" + os.path.realpath(iso_dir)) in raw
        and "MIKE_SKIP=1" in raw
        and meta.get("mike_skip") is True
        and meta.get("cost_usd") == 0.42
        and meta.get("brief_md5") == hashlib.md5(clean_txt.encode("utf-8")).hexdigest()
        and meta.get("started_at_ict", "").endswith("+07:00")
        and not [f for f in os.listdir(out_dir) if f.startswith(".tmp_")],
    )

    # brief có stdin ('-') + --dry-run với claude không tồn tại
    missing_bin = os.path.join(td, "khong_ton_tai")
    r_dry = run(["--ticker", "xyz", "--dir", dd_dir, "--brief", "-", "--dry-run"], missing_bin, iso_dir, stdin_text=clean_txt)
    chk("--dry-run + stdin '-' không gọi claude, trả prompt + MIKE_SKIP=1", r_dry.returncode == 0 and "MIKE_SKIP=1" in r_dry.stdout and "=== PROMPT ===" in r_dry.stdout)
    chk("PROMPT_HEADER chuẩn v5 chứa dd_assumptions_v2, M20261203 và dd_dcf_audit.py",
        r_dry.returncode == 0 and "dd_assumptions_v2" in r_dry.stdout and "M20261203" in r_dry.stdout and "dd_dcf_audit.py" in r_dry.stdout)

    # Lint chặn rò giá / P/E / vốn hoá / kết luận
    trap_called = os.path.join(td, "CALLED")
    trap_stub = stub(td, "trap.sh", f'touch "{trap_called}"\necho FAIL\nexit 0\n')
    for lbl, leak_txt in (
        ("rò giá cổ phiếu", "Giá cổ phiếu hiện tại 71.000đ.\n"),
        ("rò P/E", "P/E = 12x.\n"),
        ("rò vốn hoá", "Vốn hoá 15.000 tỷ đồng.\n"),
        ("rò nhận định rẻ/đắt", "Cổ phiếu này khá rẻ.\n"),
    ):
        lp = os.path.join(td, "leak.md")
        open(lp, "w", encoding="utf-8").write(leak_txt)
        r_blk = run(["--ticker", "XYZ", "--dir", dd_dir, "--brief", lp], trap_stub, iso_dir)
        chk(f"chặn {lbl} (rc=3, không gọi claude)", r_blk.returncode == 3 and not os.path.exists(trap_called))

    # --lint-ticker
    tk_brief = os.path.join(td, "tk.md")
    open(tk_brief, "w", encoding="utf-8").write("Đọc BCTC của XYZ quý 3.\n")
    chk("--lint-ticker chặn tên mã xuất hiện trong brief (rc=3)",
        run(["--ticker", "XYZ", "--dir", dd_dir, "--brief", tk_brief, "--lint-ticker"], trap_stub, iso_dir).returncode == 3)
    open(tk_brief, "w", encoding="utf-8").write("Đọc BCTC của XYZ quý 3. <!-- blind-ok: ghi rõ nguồn -->\n")
    chk("--lint-ticker cho phép dòng có <!-- blind-ok: ... -->",
        run(["--ticker", "XYZ", "--dir", dd_dir, "--brief", tk_brief, "--lint-ticker", "--dry-run"], missing_bin, iso_dir).returncode == 0)

    # Lỗi tham số rc=2
    empty_b = os.path.join(td, "empty.md"); open(empty_b, "w").write("   \n")
    chk("ticker sai ⇒ rc=2", run(["--ticker", "BAD_TICKER!", "--dir", dd_dir, "--brief", clean_brief], good_stub, iso_dir).returncode == 2)
    chk("--dir không tồn tại ⇒ rc=2", run(["--ticker", "XYZ", "--dir", os.path.join(td, "nope"), "--brief", clean_brief], good_stub, iso_dir).returncode == 2)
    chk("brief rỗng ⇒ rc=2", run(["--ticker", "XYZ", "--dir", dd_dir, "--brief", empty_b], good_stub, iso_dir).returncode == 2)

    # claude fail rc=4 và không ghi đè out-dir riêng
    out2 = os.path.join(dd_dir, "bv_fail")
    bad_stub = stub(td, "bad.sh", 'echo "boom" >&2\nexit 9\n')
    rf = run(["--ticker", "XYZ", "--dir", dd_dir, "--brief", clean_brief, "--out-dir", out2], bad_stub, iso_dir)
    chk("claude exit 9 ⇒ rc=4, không tạo blind_run.json", rf.returncode == 4 and not os.path.exists(os.path.join(out2, "blind_run.json")))

print(f"-- {sum(res)}/{len(res)} PASS (TZ={os.environ.get('TZ', '<unset>')})")
sys.exit(0 if all(res) else 1)
