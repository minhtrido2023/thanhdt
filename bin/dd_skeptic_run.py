#!/usr/bin/env python3
"""dd_skeptic_run — chạy fundamental-skeptic headless cho 1 báo cáo DD và GHI verdict thành file (script ghi, agent KHÔNG ghi).

  python3 bin/dd_skeptic_run.py --dir agents/Taylor/research/dd_<MÃ>_<ngày> --report <REPORT.md> [--round N] [--dry-run]

Đầu ra: <dir>/skeptic/rN.json (+ rN_raw.md; có cost_usd lấy từ total_cost_usd của claude --output-format json, null nếu thiếu). N mặc định = max(rN.json hiện có)+1; --round trùng file có sẵn ⇒ từ chối.
Brief dựng từ template cố định (mù giá) và PHẢI qua bin/dd_blind_lint.py --mode skeptic: rc≠0 ⇒ không chạy.
rc: 0 ok · 2 lỗi dùng/đầu vào · 3 brief bị lint chặn · 4 claude lỗi/verdict không parse được (KHÔNG ghi rN.json; thô lưu logs/).
DD chuẩn v5 khoá theo vòng (thư mục có LOCK_r*.txt, bin/dd_lock_round.py — plan chốt 03/12/2026): BẮT BUỘC khoá cuối còn khớp 4 file,
CHƯA có post_lock*out*.json trong thư mục (phản biện mù giá chạy TRƯỚC bước so giá), và round ≤ 3 (cầu chì; vượt chỉ khi
DD_SKEPTIC_ALLOW_ROUND_GT3='<lý do user duyệt>'). rN.json ghi lock_file/lock_round để gate-post-lock đối chiếu.
Env: DD_SKEPTIC_CLAUDE_BIN (stub test) · DD_SKEPTIC_AGENT_DEF · DD_SKEPTIC_MODEL (mặc định opus) · DD_SKEPTIC_WORKDIR · DD_SKEPTIC_TIMEOUT_S · DD_SKEPTIC_MAX_USD (trần USD/ca, mặc định 3).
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
ENUM = ("CONFIRMED", "REFUTED", "INCONCLUSIVE")
MODEL_INTEGRITY_ENUM = ("CONFIRMED", "REFUTED")
DISCLOSURE_GAP_ENUM = ("LOW", "MEDIUM", "HIGH")
CLAUDE = os.environ.get("DD_SKEPTIC_CLAUDE_BIN", "/home/trido/.local/bin/claude")
AGENT_DEF = os.environ.get("DD_SKEPTIC_AGENT_DEF", os.path.expanduser("~/.claude/agents/fundamental-skeptic.md"))
MODEL = os.environ.get("DD_SKEPTIC_MODEL", "opus")
TIMEOUT_S = int(os.environ.get("DD_SKEPTIC_TIMEOUT_S", "1500"))
MAX_USD = os.environ.get("DD_SKEPTIC_MAX_USD", "3")  # trần chi phí/ca (user 22/11: dừng nếu >3 USD); "0" = tắt
ROUND_CAP = 3  # SKILL_ext §E14: hết vòng 3 của một rev chưa CONFIRMED ⇒ DỪNG, báo user
ALLOW_GT3 = os.environ.get("DD_SKEPTIC_ALLOW_ROUND_GT3", "").strip()
FRAMEWORK = "/home/trido/thanhdt/WorkingClaude/mike/agents/Taylor/research/calculated_fear_state_backstop.md"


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


WORKDIR = os.environ.get("DD_SKEPTIC_WORKDIR") or None

# Template CỐ ĐỊNH — không giá thị trường / PE / sổ giá-tâm. Dòng đường dẫn có blind-ok vì tên thư mục DD chứa mã (bắt buộc để skeptic mở được file).
BRIEF_DD_GENERAL = """Nhiệm vụ: phản biện (bác bỏ) báo cáo due diligence dưới đây. Làm cả hai chiều: tìm chỗ yếu khiến kết luận SAI THEO CHIỀU ĐẮT lẫn chiều RẺ.
Báo cáo cần phản biện: {report}  <!-- blind-ok: đường dẫn báo cáo bắt buộc -->
Cách làm: đọc phần mô hình của báo cáo, tự tính lại ít nhất một con số then chốt từ nguồn gốc (BCTC, bảng giả định), truy mọi con số về nguồn, kiểm tra đầy đủ đòn 8 (thiếu hạng mục), đòn 9 (doanh thu, giá vốn, biên), đòn 10 (chi phí theo yếu tố TT200 & co giãn ΔQ/ΔP), đòn 11 (kiểm toán cấu trúc DCF) và bảng đối xứng too_high / too_low. Khi chạy thử `model_v5.py` hoặc kiểm tra độ nhạy, chỉ ghi kết quả tạm vào `/tmp/...` để không thay đổi file trong thư mục báo cáo.
Đòn 9 — bắt buộc tự tính, ghi checks.cost_and_margin: (i) bảng đối chiếu doanh thu năm trước thực / năm nay ước / kế hoạch doanh nghiệp / quý gần nhất x4 / dự báo; dự báo thấp hơn quý x4 hoặc kế hoạch phải có lý do định lượng, mục "khác" khớp số thực đo, số kế thừa từ vòng trước phải ghi nguồn gốc và được kiểm lại. (ii) Biên gộp ngụ ý TỪNG năm dự báo đặt cạnh biên lũy kế năm nay và quý gần nhất; giá vốn phải co giãn theo doanh thu (cấm giữ số tuyệt đối khi đổi doanh thu), kể cả trong độ nhạy doanh thu. (iii) Bước tăng/giảm biên kế thừa không có cơ sở phải được nêu và kiểm. Biên EBIT/ROIC ngụ ý của dự án mới chỉ in để tham khảo.
Đòn 10 — kiểm và ghi checks.cost_by_nature_elasticity: neo thuyết minh Chi phí SXKD theo yếu tố (TT200) tách biến phí / định phí tiền mặt / D&A; hiệu chỉnh khớp YTD/quý; tách bạch ΔQ vs ΔP; tách dòng sản phẩm nếu cơ cấu dịch chuyển; mọi plug lớn hoặc định/biến phí suy ngược có biên hai chiều trong Tornado.
Đòn 11 — kiểm và ghi checks.dcf_structural_audit: `model.py` độc lập đọc 100% từ JSON (không import chéo vòng cũ, không monkey-patch/`globals()`/`exec()`), cầu `P&L → FCFF` tường minh 3–5 năm, nhất quán ngày định giá vs kỳ chiết khấu & `ytd_basis == q4_basis`, `nci_haircut=0` trên tài sản 100%, `3 ≤ n_outcomes ≤ 24` (cấm lưới nhiễu `MULTS` và hồi quy `<8` quý), kiểm `TV/Core EV` và dải GPM lịch sử 5Y.
Đối xứng (mục 5c định nghĩa vai trò): cộng % tác động lên tâm của các mục đã phát hiện mà mô hình chưa sửa, tách hai chiều (unfixed_too_high_sum_pct, unfixed_too_low_sum_pct); KHÔNG cộng tham số chính sách (r theo luật V1, dải Ke hiển thị, RONIC cuối = Ke) vào tổng nào; một chiều vượt 5% thì phải chứng minh từng mục hoặc REFUTED. Tham số nào được đặt chỉ để lọt ngưỡng của cổng kiểm toán (không có bằng chứng thực đo) ⇒ model_integrity REFUTED bất kể độ lớn; vượt ngưỡng thật phải đi qua trường *_override_reason có nguồn.
Dự án mới (luật V4, user chốt 03/11 và 01/12): NPV = 0 là mặc định. KHÔNG được REFUTE, và KHÔNG tính NPV âm từ giả định giá, biên, r của chính mô hình hay của người phản biện. Chỉ nêu khi có bằng chứng ĐỘC LẬP, có nguồn (lỗ thực đo của dự án, vướng giấy phép, đội vốn, hợp đồng đã ký dưới giá vốn), dưới dạng kịch bản, không đưa vào base. Vẫn kiểm đếm hai lần và vốn xây dựng dở dang.
Phân biệt 2 trục khi trả VERDICT_JSON: ghi thêm "model_integrity" ("CONFIRMED" | "REFUTED" — lỗi tính toán, đếm hai lần, vi phạm luật mô hình hoặc bỏ sót BCTC/NQ ĐÃ công bố) và "disclosure_gap_tier" ("LOW" | "MEDIUM" | "HIGH") kèm "disclosure_gap_items" (mục doanh nghiệp CHƯA công bố đã ghi nhận/mô hình hoá đúng chuẩn). Giữ nguyên trường "verdict" để tương thích ngược.
Ràng buộc mù: KHÔNG tra giá thị trường, P/E, P/B, vốn hoá; KHÔNG mở kb/dd_price_zones.json hay bất kỳ sổ vùng giá nào; không tra giá trên mạng. Đánh giá chất lượng mô hình và dữ kiện, không đánh giá "đắt/rẻ so với thị giá".
Kết thúc bằng đúng khối VERDICT_JSON theo định dạng ở định nghĩa vai trò của bạn.
"""

BRIEF_FEAR_BUY = """Nhiệm vụ: phản biện (bác bỏ) báo cáo due diligence dưới đây. Làm cả hai chiều: tìm chỗ yếu khiến kết luận SAI THEO CHIỀU ĐẮT lẫn chiều RẺ.
Báo cáo cần phản biện: {report}  <!-- blind-ok: đường dẫn báo cáo bắt buộc -->
Khung tiêu chí của fleet (đọc trước): {framework}
Cách làm: đọc phần mô hình của báo cáo, tự tính lại ít nhất một con số then chốt từ nguồn gốc (BCTC, bảng giả định), truy mọi con số về nguồn.
Ràng buộc mù: KHÔNG tra giá thị trường, P/E, P/B, vốn hoá; KHÔNG mở kb/dd_price_zones.json hay bất kỳ sổ vùng giá nào; không tra giá trên mạng. Đánh giá chất lượng mô hình và dữ kiện, không đánh giá "đắt/rẻ so với thị giá".
Kết thúc bằng đúng khối VERDICT_JSON theo định dạng ở định nghĩa vai trò của bạn.
"""

# Giữ alias BRIEF cho DD_GENERAL (mặc định; tương thích test monkeypatch m.BRIEF).
BRIEF = BRIEF_DD_GENERAL


def md5_of(b):
    return hashlib.md5(b).hexdigest()


def atomic_write(path, data):
    d = os.path.dirname(path)
    os.makedirs(d, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=d, prefix=".tmp_")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(data)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, path)
    except BaseException:
        if os.path.exists(tmp):
            os.unlink(tmp)
        raise


def rel(p):
    p = os.path.abspath(p)
    return os.path.relpath(p, ROOT) if p.startswith(ROOT + os.sep) else p


def next_round(skdir):
    rs = [int(m.group(1)) for f in (os.listdir(skdir) if os.path.isdir(skdir) else [])
          for m in [re.fullmatch(r"r(\d+)\.json", f)] if m]
    return max(rs, default=0) + 1


def lint_brief(brief):
    with tempfile.NamedTemporaryFile("w", suffix=".md", delete=False, encoding="utf-8") as f:
        f.write(brief)
        tmp = f.name
    try:
        p = subprocess.run([sys.executable, os.path.join(ROOT, "bin", "dd_blind_lint.py"), "--mode", "skeptic", tmp],
                           capture_output=True, text=True)
    finally:
        os.unlink(tmp)
    return p.returncode, (p.stdout + p.stderr).strip()


def parse_verdict(txt):
    """(obj, None) hoặc (None, lý_do_thật). Chịu trailing-comma (bài học verify_finding.sh 2026-07-11/08-10); KHÔNG suy đoán."""
    m = re.search(r"<<<VERDICT_JSON>>>(.*?)<<<END_VERDICT>>>", txt, re.S)
    if not m:
        return None, "không thấy khối <<<VERDICT_JSON>>>…<<<END_VERDICT>>> trong output"
    raw = m.group(1).strip()
    try:
        obj = json.loads(raw)
    except ValueError as e1:
        try:
            obj = json.loads(re.sub(r",(\s*[}\]])", r"\1", raw))
        except ValueError:
            return None, "VERDICT_JSON không parse được: %s" % e1
    if not isinstance(obj, dict) or obj.get("verdict") not in ENUM:
        return None, "verdict=%r ngoài enum %s" % (obj.get("verdict") if isinstance(obj, dict) else obj, ENUM)
    if obj.get("model_integrity") is not None and obj.get("model_integrity") not in MODEL_INTEGRITY_ENUM:
        return None, "model_integrity=%r ngoài enum %s" % (obj.get("model_integrity"), MODEL_INTEGRITY_ENUM)
    if obj.get("disclosure_gap_tier") is not None and obj.get("disclosure_gap_tier") not in DISCLOSURE_GAP_ENUM:
        return None, "disclosure_gap_tier=%r ngoài enum %s" % (obj.get("disclosure_gap_tier"), DISCLOSURE_GAP_ENUM)
    if obj.get("disclosure_gap_items") is not None and not isinstance(obj.get("disclosure_gap_items"), list):
        return None, "disclosure_gap_items=%r phải là list" % (obj.get("disclosure_gap_items"),)
    return obj, None


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--dir", required=True)
    ap.add_argument("--report", required=True)
    ap.add_argument("--round", type=int)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--mode", choices=("FEAR_BUY", "DD_GENERAL"), default="DD_GENERAL",
                    help="chế độ skeptic, chèn dòng đầu brief 'MODE: …'. Mặc định DD_GENERAL (user duyệt 22/11/2026 23:28); FEAR_BUY CHỈ khi truyền tường minh")
    try:
        a = ap.parse_args(argv)
    except SystemExit as e:
        return 2 if e.code else 0
    ddir = a.dir if os.path.isabs(a.dir) else os.path.join(ROOT, a.dir)
    report = a.report if os.path.isabs(a.report) else os.path.join(ROOT, a.report)
    if not os.path.isdir(ddir):
        print("LỖI: --dir không phải thư mục: %s" % ddir, file=sys.stderr)
        return 2
    try:
        rbytes = open(report, "rb").read()
    except OSError as e:
        print("LỖI: không đọc được báo cáo %s: %s" % (report, e), file=sys.stderr)
        return 2
    skdir = os.path.join(ddir, "skeptic")
    n = a.round or next_round(skdir)
    if n < 1 or os.path.exists(os.path.join(skdir, "r%d.json" % n)):
        print("LỖI: round %d không hợp lệ hoặc r%d.json đã tồn tại (không ghi đè)" % (n, n), file=sys.stderr)
        return 2
    lock_info = None
    if os.path.join(ROOT, "bin") not in sys.path:
        sys.path.insert(0, os.path.join(ROOT, "bin"))
    import dd_lock_round as LR
    if LR.lock_files(ddir):  # DD v5 khoá theo vòng
        ok, lp, lk, why = LR.verify(ddir)
        if not ok:
            print("LỖI: khoá vòng không khớp — %s. Khoá lại (bin/dd_lock_round.py lock) trước khi phản biện." % why, file=sys.stderr)
            return 2
        pl = LR.post_lock_outputs(ddir)
        if pl:
            print("LỖI: đã có %s — phản biện phải chạy TRƯỚC bước so giá (mù giá). Rev mới = thư mục DD mới." % ", ".join(rel(x) for x in pl), file=sys.stderr)
            return 2
        if n > ROUND_CAP and not ALLOW_GT3:
            print("LỖI: round %d > %d (cầu chì §E14): DỪNG, báo user. Chỉ chạy tiếp khi user duyệt: DD_SKEPTIC_ALLOW_ROUND_GT3='<lý do>'." % (n, ROUND_CAP), file=sys.stderr)
            return 2
        lock_info = {"lock_file": rel(lp), "lock_round": lk.get("round")}
    out_json, out_raw = os.path.join(skdir, "r%d.json" % n), os.path.join(skdir, "r%d_raw.md" % n)
    tmpl = BRIEF_FEAR_BUY if a.mode == "FEAR_BUY" else BRIEF
    brief = tmpl.format(report=os.path.abspath(report), framework=FRAMEWORK)
    if a.mode:
        brief = "MODE: %s\n" % a.mode + brief
    rc, msg = lint_brief(brief)
    if rc != 0:
        print("LỖI: brief bị dd_blind_lint chặn (rc=%d), KHÔNG chạy skeptic:\n%s" % (rc, msg), file=sys.stderr)
        return 3
    if a.dry_run:
        print("=== BRIEF ===\n%s=== sẽ ghi ===\n%s\n%s\n[dry-run] không gọi claude." % (brief, out_json, out_raw))
        return 0
    if not os.path.isfile(AGENT_DEF):
        print("LỖI: thiếu định nghĩa agent %s" % AGENT_DEF, file=sys.stderr)
        return 2
    sysdef = re.sub(r"\A---\n.*?\n---\n", "", open(AGENT_DEF, encoding="utf-8").read(), count=1, flags=re.S)
    prompt = sysdef + "\n\n--- NHIỆM VỤ ---\n" + brief
    started = dt.datetime.now(ICT).isoformat(timespec="seconds")
    workdir = WORKDIR or _default_isolated_workdir()
    cmd = [
        CLAUDE, "-p", prompt, "--model", MODEL, "--permission-mode", "auto",
        "--allowedTools", "Bash Read Grep Glob", "--add-dir", WC_ROOT,
        "--max-turns", "50", "--output-format", "json",
        "--strict-mcp-config", "--mcp-config", '{"mcpServers":{}}',
        "--disable-slash-commands",
    ]
    if MAX_USD not in ("", "0"):
        cmd += ["--max-budget-usd", MAX_USD]
    env = dict(os.environ, MIKE_SKIP="1")
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, cwd=workdir if os.path.isdir(workdir) else None, env=env, timeout=TIMEOUT_S)
    except (OSError, subprocess.TimeoutExpired) as e:
        print("LỖI: gọi claude thất bại: %s" % e, file=sys.stderr)
        return 4
    txt, cost = p.stdout, None
    if p.returncode == 0:  # --output-format json: {"result": "<text>", "total_cost_usd": N}
        try:
            env_ = json.loads(p.stdout)
            if isinstance(env_, dict) and isinstance(env_.get("result"), str):
                txt, cost = env_["result"], env_.get("total_cost_usd")
        except ValueError:
            pass  # không phải JSON envelope ⇒ coi stdout là text thô như trước, cost_usd=null
    obj, why = (None, "claude rc=%d, stderr: %s" % (p.returncode, p.stderr[-300:])) if p.returncode != 0 else parse_verdict(txt)
    if obj is None:
        os.makedirs(os.path.join(ROOT, "logs"), exist_ok=True)
        lp = os.path.join(ROOT, "logs", "dd_skeptic_%s_r%d.raw" % (dt.datetime.now(dt.timezone.utc).strftime("%Y%m%d_%H%M%S"), n))
        atomic_write(lp, txt)
        print("LỖI: %s\nKHÔNG ghi %s. Thô lưu %s. Đuôi output:\n%s" % (why, rel(out_json), lp, txt[-400:]), file=sys.stderr)
        return 4
    atomic_write(out_raw, txt)
    rec = {"round": n, "mode": a.mode, "verdict": obj["verdict"], "confidence": obj.get("confidence"),
           "report_path": rel(report), "report_md5": md5_of(rbytes), "brief_md5": md5_of(brief.encode("utf-8")),
           "model": MODEL, "cost_usd": cost, "started_at_ict": started, "summary": obj.get("summary"),
           "verdict_raw_path": rel(out_raw)}
    for k in ("model_integrity", "disclosure_gap_tier", "disclosure_gap_items"):
        if obj.get(k) is not None:
            rec[k] = obj[k]
    if lock_info:
        rec.update(lock_info)
        if n > ROUND_CAP:
            rec["round_gt3_user_approval"] = ALLOW_GT3
    sym = (obj.get("checks") or {}).get("symmetry") if isinstance(obj.get("checks"), dict) else None
    if isinstance(sym, dict):
        for k in ("unfixed_too_high_sum_pct", "unfixed_too_low_sum_pct"):
            if isinstance(sym.get(k), (int, float)):
                rec[k] = sym[k]
    atomic_write(out_json, json.dumps(rec, ensure_ascii=False, indent=2) + "\n")
    print("OK r%d verdict=%s -> %s" % (n, rec["verdict"], rel(out_json)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
