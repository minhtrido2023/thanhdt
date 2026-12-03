#!/usr/bin/env python3
"""dd_blind_valuer_run — điều phối phiên định giá MÙ GIÁ cô lập cho Bước 5 DD.

Chạy Claude trong `agents/_reviewers/` với `MIKE_SKIP=1` để KHÔNG nạp `kb/context_pack.md`
hay `kb/memory/Taylor.md`; đồng thời ép chạy `bin/dd_blind_lint.py --mode valuation` lên brief
và prompt lắp ghép trước khi gọi agent (rc=3 fail-closed nếu phát hiện rò giá/bội số/vốn hoá/kết luận).

Dùng:
  python3 bin/dd_blind_valuer_run.py --ticker MÃ --dir agents/Taylor/research/dd_<MÃ>_<ngày> \
    --brief <FILE|-> [--model opus] [--effort medium] [--max-turns 80] [--max-budget-usd 6] \
    [--lint-ticker] [--dry-run] [--out-dir DIR]

rc: 0 ok · 2 lỗi tham số/đầu vào · 3 lint mù giá chặn · 4 claude lỗi / trả mã ≠ 0 (không ghi blind_run.json).
Env: DD_VALUER_CLAUDE_BIN · DD_VALUER_WORKDIR · DD_VALUER_TIMEOUT_S.
"""
import argparse
import datetime as dt
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WC_ROOT = os.path.dirname(ROOT)
ICT = dt.timezone(dt.timedelta(hours=7))
CLAUDE = os.environ.get("DD_VALUER_CLAUDE_BIN", "/home/trido/.local/bin/claude")
TIMEOUT_S = int(os.environ.get("DD_VALUER_TIMEOUT_S", "5400"))
ALLOWED_TOOLS = "Bash Read Write Edit Grep Glob"


def _default_isolated_workdir():
    """Return an isolated CWD outside WorkingClaude/ synced with agents/_reviewers/CLAUDE.md."""
    iso_dir = os.environ.get("MIKE_ISOLATED_REV_DIR") or os.path.join(
        os.environ.get("XDG_CACHE_HOME") or os.path.join(os.path.expanduser("~"), ".cache"),
        "mike_isolated_rev",
    )
    os.makedirs(iso_dir, exist_ok=True)
    src = os.path.join(ROOT, "agents", "_reviewers", "CLAUDE.md")
    if os.path.isfile(src):
        dst = os.path.join(iso_dir, "CLAUDE.md")
        src_b = open(src, "rb").read()
        dst_b = open(dst, "rb").read() if os.path.isfile(dst) else None
        if dst_b != src_b:
            atomic_write(dst, src_b.decode("utf-8"))
    return iso_dir


WORKDIR = os.environ.get("DD_VALUER_WORKDIR") or None

PROMPT_HEADER = """NHIỆM VỤ ĐỊNH GIÁ MÙ GIÁ (cô lập bộ nhớ làm việc, MIKE_SKIP=1).
Thư mục nghiên cứu DD (nguồn BCTC & giả định): {dd_dir}  <!-- blind-ok: thư mục BCTC nguồn bắt buộc -->
Quy tắc bắt buộc (chuẩn Taylor-Mason v5 — Luật V11):
- Chỉ đọc BCTC gốc trong thư mục `src/`, các tài liệu kỹ thuật/ngành đã cung cấp, và tự dựng `model_v5.py` độc lập đọc 100% giả định từ `assumptions_v2.json` (`schema_version = "dd_assumptions_v2"`, `method_version = "M20261203"` cho DD từ 2026-12-03; mẫu chuẩn tại `agents/Taylor/research/dd_template_v5_20261202/`).
- Chi phí phải neo thuyết minh Chi phí SXKD theo yếu tố (TT200), tách biến phí / định phí tiền mặt / D&A, tách dòng sản phẩm khi cơ cấu dịch chuyển, dựng bảng `P&L → FCFF` tường minh 3–5 năm, kiểm `ΔQ` vs `ΔP`, giới hạn 3 ≤ n_outcomes ≤ 24 (cấm lưới nhiễu MULTS và hồi quy dưới 8 quý `polyfit`). Ghi rõ ngày định giá (`as_of_date`) đồng bộ mốc BCTC & kỳ chiết khấu.
- KHÔNG truy vấn hay suy diễn từ thị giá cổ phiếu, vốn hoá thị trường, bội số giao dịch, dữ liệu khối lượng hoặc sổ mức giá trước khi hoàn tất file khoá giả định.
- BẮT BUỘC chạy đủ 3 cổng trước khi bàn giao: `bin/dd_accounting_reconcile.py --strict`, `bin/dd_assumptions_lint.py --strict`, và `/usr/bin/python3 bin/dd_dcf_audit.py --model <model_v5.py> --assumptions <assumptions_v2.json> --output <model_v5_out.json> --strict` (0 vi phạm), kèm kiểm tái lập trùng byte MD5 trên 3 múi giờ (`unset TZ`, `America/New_York`, `Asia/Ho_Chi_Minh`).
- Bất kỳ số liệu nào doanh nghiệp chưa công bố rõ phải ghi theo chuẩn `khong_cong_bo` kèm `searched` và Bảng điều kiện đổi số hai chiều, tuyệt đối không bịa.
- CẤM đặt/chỉnh tham số chỉ để lọt ngưỡng của cổng kiểm toán (V11f): vượt ngưỡng mềm thật ⇒ khai `*_override_reason` có nguồn (vd `fcf_bridge_rules.maint_capex_override_reason`); phản biện sẽ bác mô hình bất kể độ lớn.
- Sau 3 cổng: khoá vòng bằng `bin/dd_lock_round.py lock` (LOCK_rN.txt, đủ 4 file, không ghi đè). KHÔNG chạy bước so giá (`post_lock`) và KHÔNG đưa giá vào REPORT — so giá chỉ chạy sau khi phản biện xác nhận mô hình, qua `bin/dd_lock_round.py gate-post-lock`, ghi file riêng `POST_LOCK_v5.md`.
- REPORT in bảng tồn đọng theo TỪNG chiều (V11g); tham số chính sách (r theo V1, dải Ke hiển thị, RONIC cuối = Ke) không dùng để bù trừ.
"""


def md5_of(data_bytes):
    return hashlib.md5(data_bytes).hexdigest()


def atomic_write(path, text):
    d = os.path.dirname(path)
    os.makedirs(d, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=d, prefix=".tmp_")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(text)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, path)
    except BaseException:
        if os.path.exists(tmp):
            os.unlink(tmp)
        raise


def rel(path):
    ap = os.path.abspath(path)
    return os.path.relpath(ap, ROOT) if ap.startswith(ROOT + os.sep) else ap


def lint_text(text, ticker=None):
    with tempfile.NamedTemporaryFile("w", suffix=".md", delete=False, encoding="utf-8") as f:
        f.write(text)
        tmp = f.name
    try:
        cmd = [sys.executable, os.path.join(ROOT, "bin", "dd_blind_lint.py"), "--mode", "valuation"]
        if ticker:
            cmd += ["--ticker", ticker]
        cmd.append(tmp)
        p = subprocess.run(cmd, capture_output=True, text=True)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)
    return p.returncode, (p.stdout + p.stderr).strip()


def _read_brief(brief_arg):
    if brief_arg == "-":
        return sys.stdin.read()
    path = brief_arg if os.path.isabs(brief_arg) else os.path.join(ROOT, brief_arg)
    with open(path, encoding="utf-8") as f:
        return f.read()


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--ticker", required=True)
    ap.add_argument("--dir", required=True)
    ap.add_argument("--brief", required=True, help="đường dẫn file brief hoặc '-' đọc từ stdin")
    ap.add_argument("--model", default="opus")
    ap.add_argument("--effort", default="medium")
    ap.add_argument("--max-turns", type=int, default=80)
    ap.add_argument("--max-budget-usd", default="6")
    ap.add_argument("--lint-ticker", action="store_true", help="cũng bật --ticker trong dd_blind_lint.py (chặn tên mã không có blind-ok)")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--out-dir", default=None)
    try:
        a = ap.parse_args(argv)
    except SystemExit as e:
        return 2 if e.code else 0

    ticker = a.ticker.strip().upper()
    if not re.fullmatch(r"[A-Z0-9]{3,4}", ticker):
        print("LỖI: --ticker không hợp lệ: %r" % (a.ticker,), file=sys.stderr)
        return 2

    ddir = a.dir if os.path.isabs(a.dir) else os.path.join(ROOT, a.dir)
    if not os.path.isdir(ddir):
        print("LỖI: --dir không phải thư mục: %s" % ddir, file=sys.stderr)
        return 2

    workdir = WORKDIR or _default_isolated_workdir()
    if not os.path.isdir(workdir):
        print("LỖI: workdir cô lập không tồn tại: %s" % workdir, file=sys.stderr)
        return 2

    try:
        brief_text = _read_brief(a.brief)
    except OSError as e:
        print("LỖI: không đọc được brief %s: %s" % (a.brief, e), file=sys.stderr)
        return 2

    if not brief_text.strip():
        print("LỖI: brief rỗng", file=sys.stderr)
        return 2

    if a.max_turns < 1:
        print("LỖI: --max-turns phải ≥ 1", file=sys.stderr)
        return 2

    lint_t = ticker if a.lint_ticker else None
    rc, msg = lint_text(brief_text, ticker=lint_t)
    if rc != 0:
        print("LỖI: brief bị dd_blind_lint chặn (rc=%d), KHÔNG gọi valuer:\n%s" % (rc, msg), file=sys.stderr)
        return 3

    header = PROMPT_HEADER.format(dd_dir=os.path.abspath(ddir))
    prompt = header + "\n--- BRIEF ---\n" + brief_text
    rc2, msg2 = lint_text(prompt, ticker=lint_t)
    if rc2 != 0:
        print("LỖI: prompt lắp ghép bị dd_blind_lint chặn (rc=%d), KHÔNG gọi valuer:\n%s" % (rc2, msg2), file=sys.stderr)
        return 3

    out_dir = (a.out_dir if os.path.isabs(a.out_dir) else os.path.join(ROOT, a.out_dir)) if a.out_dir else os.path.join(ddir, "blind_valuer")
    out_json = os.path.join(out_dir, "blind_run.json")
    out_raw = os.path.join(out_dir, "blind_run_raw.md")

    if a.dry_run:
        print("=== PROMPT ===\n%s\n=== CẤU HÌNH CÔ LẬP ===\nworkdir=%s\nMIKE_SKIP=1\n=== SẼ GHI ===\n%s\n%s\n[dry-run] không gọi claude." % (
            prompt, workdir, out_json, out_raw
        ))
        return 0

    started = dt.datetime.now(ICT).isoformat(timespec="seconds")
    cmd = [
        CLAUDE, "-p", prompt, "--model", a.model, "--permission-mode", "auto",
        "--allowedTools", ALLOWED_TOOLS, "--add-dir", WC_ROOT,
        "--max-turns", str(a.max_turns), "--output-format", "json",
        "--strict-mcp-config", "--mcp-config", '{"mcpServers":{}}',
        "--disable-slash-commands",
    ]
    if str(a.effort or "").strip():
        cmd += ["--effort", str(a.effort).strip()]
    if str(a.max_budget_usd or "").strip() not in ("", "0"):
        cmd += ["--max-budget-usd", str(a.max_budget_usd).strip()]

    env = dict(os.environ)
    env["MIKE_SKIP"] = "1"
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, cwd=workdir, env=env, timeout=TIMEOUT_S)
    except (OSError, subprocess.TimeoutExpired) as e:
        print("LỖI: gọi claude thất bại: %s" % e, file=sys.stderr)
        return 4

    txt, cost = p.stdout, None
    if p.returncode == 0:
        try:
            env_ = json.loads(p.stdout)
            if isinstance(env_, dict) and isinstance(env_.get("result"), str):
                txt, cost = env_["result"], env_.get("total_cost_usd")
        except ValueError:
            pass
    else:
        os.makedirs(os.path.join(ROOT, "logs"), exist_ok=True)
        lp = os.path.join(ROOT, "logs", "dd_blind_valuer_%s_%s.raw" % (
            dt.datetime.now(dt.timezone.utc).strftime("%Y%m%d_%H%M%S"), ticker
        ))
        atomic_write(lp, (p.stdout or "") + "\n--- STDERR ---\n" + (p.stderr or ""))
        print("LỖI: claude rc=%d, stderr: %s\nThô lưu %s" % (p.returncode, (p.stderr or "")[-300:], lp), file=sys.stderr)
        return 4

    atomic_write(out_raw, txt)
    rec = {
        "ticker": ticker,
        "dd_dir": rel(ddir),
        "brief_md5": md5_of(brief_text.encode("utf-8")),
        "prompt_md5": md5_of(prompt.encode("utf-8")),
        "model": a.model,
        "effort": a.effort,
        "cost_usd": cost,
        "started_at_ict": started,
        "workdir": workdir,
        "mike_skip": True,
        "lint_mode": "valuation",
        "lint_ticker": bool(a.lint_ticker),
        "raw_path": rel(out_raw),
    }
    atomic_write(out_json, json.dumps(rec, ensure_ascii=False, indent=2) + "\n")
    print("OK %s -> %s (MIKE_SKIP=1, workdir=%s)" % (ticker, rel(out_json), workdir))
    return 0


if __name__ == "__main__":
    sys.exit(main())
