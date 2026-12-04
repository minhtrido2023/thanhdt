#!/usr/bin/env python3
"""cron_health_check.py — deterministic audit of EVERY crontab entry: does it have a log
target at all, when did it last actually write, and does that recent output contain a
crash signature? Built 2026-08-01 (user mandate) after finding kb_nightly.sh's Friday/
Saturday dispatch had been silently failing for 2 weeks, and daily_retro.sh for 2 nights
straight — both invisible because "the cron fired" was mistaken for "the job worked".

This is the standing mechanism the user asked for: "cái gì đã lên lịch chạy phải có một
nơi để review lại". Wired into weekly_ops_audit.sh (replaces the ad-hoc log-grep
instruction in item 1) and runnable standalone any time: `python3 bin/cron_health_check.py`.

Not a full cron-semantics parser — good enough for triage, not a scheduler simulator:
  - Classifies each entry into a rough cadence bucket (frequent/daily/weekly/monthly) from
    its 5 schedule fields, to pick a "how stale is too stale" threshold.
  - Jobs with a literal `>> logfile 2>&1` redirect: check that file's mtime + tail for
    crash signatures.
  - Jobs whose log path embeds `$(date ...)` (e.g. run_bot_SpaceX_$(date +%Y-%m-%d).log):
    glob for the pattern instead of a literal path.
  - Jobs with NO explicit log redirect: flagged separately (NO_LOG) — cron's default
    behavior (mail via local MTA) silently discards output if no MTA is configured, which
    is exactly the "silently running, silently failing" shape the user is worried about.
"""
import glob
import json
import os
import re
import subprocess
import sys
import time

ROOT = "/home/trido/thanhdt/WorkingClaude/mike"
NOW = time.time()

ERROR_PATTERNS = [
    # Dấu hiệu THẤT BẠI do CHÍNH script fleet tự in ra, không phải do runtime/OS. Thêm
    # 2026-09-12 (weekly ops audit, job Mike_20260911_204825) sau khi phát hiện bộ này MÙ hoàn
    # toàn với quy ước báo lỗi phổ biến nhất của fleet: 9/72 log target đang có dòng mở đầu
    # bằng "❌" và KHÔNG cái nào bị bắt — gồm cả `investor_weekly_report.log` ("Cổng tỉ suất
    # KHÔNG chạy được", cổng §21 của báo cáo GỬI NHÀ ĐẦU TƯ) và `hit_details_daily.log` (hỏng
    # 100% số lần chạy kể từ khi cài 09-10). Neo vào ĐẦU DÒNG là điều bắt buộc: "❌" trần xuất
    # hiện 31 log, gần như toàn bộ là ô bảng markdown trong transcript dispatch của Taylor
    # ("| 08-04 | ❌ | rotation |") — pattern không neo sẽ là máy sinh báo động giả.
    # Đo trước khi bật (theo §Enforcement policy của coding_guidelines): trên đúng 72 log target
    # thật, 9 hit / 9 đều là thất bại thật, 0 false-positive.
    r"^\s*❌",
    r"Traceback \(most recent call last\)",
    r": line \d+: .+: (No such file or directory|Permission denied|command not found|unbound variable)",
    r"syntax error",
    r"ERROR: unknown argument",
    r"Errno \d+",
    r"CRITICAL",
    r"FATAL",
    r"Exception:",
    r"^\s*Error:",
    # Python's own terminal exception line ("SyntaxError: invalid syntax",
    # "ValueError: ...") — the OLD `^\s*Error:` pattern only matches a bare "Error:", missing
    # every real `\w+Error:`/`\w+Exception:` class name. Without this, a traceback whose only
    # match is the generic "Traceback (most recent call last):" header carries zero diagnostic
    # text and can't be ack-matched precisely (caught 2026-08-16 triaging the config.py
    # git-stash-conflict-marker false positive — see kb/coding_guidelines_ext.md).
    r"^\s*\w+(Error|Exception):",
    # Gap found by arch-reviewer (Wags_20260909_012007): the 11-night backup FAIL streak
    # 2026-08-29..09-08 (gitlink treo mike_paseo/agents/wt-*) printed `fatal: not a git
    # repository: ...` + `FAIL main backup` on every run, but NONE of the 10 patterns above
    # matched it — cron_health_check.py would have shown 0 lines, silence exactly where a
    # real 11-day-old failure sat in the log. Inline (?i:) keeps these two case-insensitive
    # WITHOUT loosening the other patterns above (which stay case-sensitive on purpose).
    r"(?i:fatal:)",
    r"(?im:^\s*FAIL )",
    # backup_freshness_check.sh writes this literal marker when a notify call (Discord/bus)
    # itself fails silently — same coord-2026-09-10 fix, same reasoning as the two above.
    r"NOTIFY_FAILED",
    # gate_block_question.py sweep (cron đề xuất 2026-10-20): file mode 644 ⇒ cron/bash báo
    # "failed to run command"/"Permission denied" rc=126 và KHÔNG có dòng nào của helper; helper tự
    # in SWEEP_ERROR cho bản ghi hỏng. Thiếu cả hai ⇒ sweep chết im lặng (arch-review vòng 2 B2).
    r"failed to run command",
    r"SWEEP_ERROR",
    # Các dòng helper tự in ra stderr khi sweep KHÔNG làm được việc nhưng vẫn rc=0 (NB-C vòng 3):
    # câu hỏi chưa từng lên bus, audit không đọc được, nhắc không kênh nào nhận.
    r"EXPIRED_UNPOSTED",
    r"POST_FAILED",
    r"AUDIT_UNREADABLE",
    r"REMIND_UNDELIVERED",
]
ERROR_RE = re.compile("|".join(ERROR_PATTERNS), re.MULTILINE)

# Known-benign lines that match the crude patterns above but are NOT real failures —
# add here instead of loosening the real patterns (keeps signal tight).
BENIGN_SUBSTR = [
    "PASS] A1 consolidate.sh runs without error",  # selfcheck harness deliberately triggers this
    "PASS] C1 consolidate.sh runs without error",
]


def parse_crontab():
    out = subprocess.run(["crontab", "-l"], capture_output=True, text=True).stdout
    jobs = []
    for line in out.splitlines():
        line = line.rstrip()
        if not line or line.startswith("#") or "=" in line.split()[0:1][0] and not line[0].isdigit() and line[0] not in "*@":
            continue
        if line.startswith("PATH="):
            continue
        comment = ""
        if "#" in line:
            code, comment = line.split("#", 1)
        else:
            code = line
        code = code.strip()
        m = re.match(r"^(@\w+|\S+\s+\S+\s+\S+\s+\S+\s+\S+)\s+(.*)$", code)
        if not m:
            continue
        schedule, cmd = m.group(1), m.group(2).strip()
        if not cmd:
            continue
        jobs.append({"schedule": schedule, "cmd": cmd, "comment": comment.strip()})
    return jobs


def cadence_bucket(schedule):
    if schedule.startswith("@reboot"):
        return "reboot", None
    parts = schedule.split()
    if len(parts) != 5:
        return "unknown", 3 * 86400
    minute, hour, dom, month, dow = parts
    if minute.startswith("*/") or hour == "*":
        # Job tần suất cao nhưng CHỈ chạy ngày làm việc (dow != "*", vd `*/5 2-7 * * 1-5`): log
        # nằm yên suốt cuối tuần + Thứ Hai sáng sớm là BÌNH THƯỜNG — ngưỡng 2h gắn cờ STALE giả
        # cả T7/CN (rà 2026-11-22: 5 job). 3,5 ngày phủ T6 cuối phiên → T2 trước giờ chạy.
        if dow != "*":
            return "frequent_wd", int(3.5 * 86400)
        # Job tần suất cao có giới hạn khung giờ trong ngày (vd `*/15 1-15 * * *`, nghỉ đêm >9h):
        # ngưỡng 2h báo STALE giả mỗi sáng trước khi khung giờ mở lại.
        if hour != "*":
            return "frequent_window", 18 * 3600
        return "frequent", 2 * 3600
    if dom != "*" or month != "*":
        return "monthly", 33 * 86400
    if dow != "*":
        return "weekly", 8 * 86400
    return "daily", 3 * 86400  # 3d buffer covers Fri->Mon weekday-only jobs


def extract_script(cmd):
    """Trích tên script thực thi từ lệnh cron, bỏ qua `wc_env.sh` và pattern `[b]ot_execute`."""
    cmd_body = re.split(r">>", cmd)[0]
    found = []
    for m in re.finditer(r"([^\s\"';&|]+\.(?:sh|py))\b", cmd_body):
        tok = m.group(1)
        if tok.startswith("[") or "[b]ot_execute" in tok:
            continue
        if os.path.basename(tok) == "wc_env.sh":
            continue
        found.append(tok)
    if len(found) >= 2:
        return f"{found[0]} -> {found[-1]}"
    if found:
        return found[0]
    return cmd_body.strip()[:60]


INTERNAL_LOG_MAP = {
    "papertrade_daily.sh": "/home/trido/thanhdt/WorkingClaude/data/papertrade_run_*.log",
    "pt_8l_daily.sh": "/home/trido/thanhdt/WorkingClaude/data/pt_8l_daily_*.log",
    "telegram_run_daily.sh": "/home/trido/thanhdt/WorkingClaude/telegram_run_*.log",
    "daily_refresh_v34b_linux.sh": "/home/trido/thanhdt/WorkingClaude/data/refresh_v34b_linux_*.log",
    "auto_update_commodity_wb.sh": "/home/trido/thanhdt/WorkingClaude/data/auto_update_commodity_wb_*.log",
    "rubber_weekly.sh": "/home/trido/thanhdt/WorkingClaude/data/rubber_weekly_*.log",
    "update_shares_live.sh": "/home/trido/thanhdt/WorkingClaude/data/shares_scan_*.log",
    "fetch_new_listings_daily.sh": "/home/trido/thanhdt/WorkingClaude/mike/logs/new_listings.log",
    "refresh_deposit_rate_vn.sh": "/home/trido/thanhdt/WorkingClaude/data/refresh_deposit_rate_vn_*.log",
    "paper_late_feeds.sh": "/home/trido/thanhdt/WorkingClaude/data/paper_late_feeds_*.log",
    "bq_monthly_pin.sh": "/home/trido/thanhdt/WorkingClaude/mike/logs/bq_monthly_pin.log",
    "fleet_housekeeping.sh": "/home/trido/thanhdt/WorkingClaude/mike/logs/fleet_housekeeping.log",
    "refresh_deposit_cctg_weekly.sh": "/home/trido/thanhdt/WorkingClaude/data/refresh_deposit_cctg_weekly_*.log",
    "ai_momentum_cron.sh": "/home/trido/thanhdt/WorkingClaude/mike/logs/ai_momentum/cron.log",
}


def extract_log_target(cmd):
    # Path can contain a `$(...)` command substitution with embedded spaces (e.g.
    # run_bot_SpaceX_$(date +\%Y-\%m-\%d).log) — one shell "word" despite the spaces.
    m = re.search(r">>\s*((?:\$\([^)]*\)|\S)+)\s+2>&1", cmd)
    if not m:
        return None
    return m.group(1)


def resolve_log_paths(path, script=""):
    cands = []
    if path:
        if "$(date" in path or "%Y" in path:
            # dynamic filename (e.g. run_bot_SpaceX_$(date +%Y-%m-%d).log) -> glob the stem
            stem = re.split(r"\$\(", path)[0]
            cands.extend(glob.glob(stem + "*"))
        elif os.path.exists(path):
            cands.append(path)
    if script:
        parts = [os.path.basename(p.strip()) for p in script.split("->")]
        for k, pat in INTERNAL_LOG_MAP.items():
            if k in parts:
                cands.extend(glob.glob(pat))
    uniq = [p for p in dict.fromkeys(cands) if os.path.exists(p)]
    if not uniq:
        return []
    uniq.sort(key=lambda p: (os.path.getsize(p) > 0, os.path.getmtime(p)), reverse=True)
    return uniq[:1]


DATE_RE = re.compile(r"(20\d\d-\d\d-\d\d)")
RECENT_DAYS = 10  # a hit whose nearest surrounding datestamp is older than this = historical noise


def scan_errors(path, with_dates=False):
    """Lỗi gần đây trong đuôi log — cửa sổ DUY NHẤT là RECENT_DAYS (theo datestamp gần nhất).
    `with_dates=True` ⇒ trả [(dòng, ngày-gần-nhất-của-lần-xuất-hiện-MUỘN-nhất)] để main() biết
    một ack có đang che một lần TÁI DIỄN sau ngày ack hay không."""
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            content = f.read()
    except Exception as e:
        msg = f"(không đọc được log: {e})"
        return [(msg, None)] if with_dates else [msg]
    # only look at the tail — bound cost on multi-MB logs
    tail = content[-200_000:]
    lines = tail.splitlines()
    cutoff = time.strftime("%Y-%m-%d", time.gmtime(NOW - RECENT_DAYS * 86400))

    # Nearest datestamp EITHER direction, not look-behind-only — a look-behind-only scan
    # never ages out a hit whose only nearby datestamp appears a few lines AFTER it (e.g. a
    # Traceback immediately followed by a "[<date>] FATAL ..." summary line one line down, or
    # any hit that is the very first thing in the file). Real case: newdeals_daily_report.log
    # carried a 2026-07-06 HTTPError 41 days past the 10-day window because its only nearby
    # date sat 3 lines after the traceback, never before it (found 2026-08-16 while triaging
    # "same warnings every day" — see kb/coding_guidelines_ext.md's cron-health-check entry).
    date_positions = [(i, m.group(1)) for i, ln in enumerate(lines) if (m := DATE_RE.search(ln))]

    def nearest_date(idx):
        if not date_positions:
            return None
        return min(date_positions, key=lambda p: abs(p[0] - idx))[1]

    hits = []
    for i, line in enumerate(lines):
        if ERROR_RE.search(line) and not any(b in line for b in BENIGN_SUBSTR):
            nd = nearest_date(i)
            if nd is not None and nd < cutoff:
                continue
            hits.append((line.strip()[:200], nd))
    # dedup, keep last 5 (lần xuất hiện muộn nhất của mỗi dòng giữ ngày của nó)
    seen, out = [], []
    for h, nd in reversed(hits):
        if h not in seen:
            seen.append(h)
            out.append((h, nd))
        if len(seen) >= 5:
            break
    out.reverse()
    return out if with_dates else [h for h, _ in out]


ACK_PATH = os.path.join(ROOT, "state", "cron_health_ack.json")


def load_acks():
    """Signatures a human/Mike has already investigated and confirmed fixed — suppressed
    from the daily alert (but still printed, under ACKED) until they expire. Prevents the
    exact 'same warning every day' complaint for an error whose log just hasn't been
    rotated/overwritten yet since the fix landed. Expiry is the safety valve: if the
    signature is STILL appearing after expires_days, it resurfaces for real re-triage —
    an ack is a snooze, not a permanent silence."""
    try:
        with open(ACK_PATH, encoding="utf-8") as f:
            data = json.load(f)
    except Exception:
        return []
    live = []
    for a in data.get("signatures", []):
        try:
            acked_ts = time.mktime(time.strptime(a["acked_at"], "%Y-%m-%dT%H:%M:%SZ")) - time.timezone
        except Exception:
            continue
        if NOW - acked_ts > a.get("expires_days", 14) * 86400:
            continue  # expired -> treat as not-acked, let it resurface if still real
        live.append(a)
    return live


def load_quiet_ok():
    """Job ĐƯỢC THIẾT KẾ im lặng khi rảnh (chỉ ghi log khi có việc/đổi trạng thái) hoặc tự ghi
    log ở file khác — checker không thể phân biệt "im lặng đúng thiết kế" với "chết" chỉ bằng
    mtime. Mỗi mục trong `state/cron_health_ack.json` → `quiet_ok` PHẢI có `reason` (bằng chứng
    job vẫn sống) và hết hạn sau `expires_days` rồi hiện lại để xác minh lại — là SNOOZE có lý
    do, không phải im lặng vĩnh viễn. Chỉ áp cho STALE / LOG_MISSING / NO_LOG_REDIRECT; KHÔNG che ERRORS_FOUND."""
    try:
        with open(ACK_PATH, encoding="utf-8") as f:
            data = json.load(f)
    except Exception:
        return []
    live = []
    for a in data.get("quiet_ok", []):
        try:
            acked_ts = time.mktime(time.strptime(a["acked_at"], "%Y-%m-%dT%H:%M:%SZ")) - time.timezone
        except Exception:
            continue
        if NOW - acked_ts > a.get("expires_days", 30) * 86400:
            continue
        if not a.get("reason"):
            continue  # không có lý do = không có hiệu lực (ack không bằng chứng bị loại)
        live.append(a)
    return live


def find_quiet_ok(script, schedule, log_path, quiet):
    """Khớp theo: `script` (chuỗi con của đường dẫn script) VÀ/HOẶC `log` (chuỗi con của đường
    dẫn log) VÀ/HOẶC `schedule` (chuỗi con của 5 trường lịch) — cần ≥1 khoá, mọi khoá có mặt
    phải khớp. `for_each_live_account.sh` dùng chung cho nhiều cron nên phải khớp thêm theo log."""
    for a in quiet:
        keys = [k for k in ("script", "log", "schedule") if a.get(k)]
        if not keys:
            continue
        if ("script" in keys and a["script"] not in script) \
                or ("log" in keys and a["log"] not in (log_path or "")) \
                or ("schedule" in keys and a["schedule"] not in schedule):
            continue
        return a
    return None


def find_job_ack(script, errs, acks):
    """One stack trace produces several distinct hit lines (the generic 'Traceback (most
    recent call last):' header, file/line frames, the terminal exception message) — acking
    only the exact line containing the distinctive text leaves the generic header line
    unacked and still alarming (caught live 2026-08-16: discover.log kept showing the header
    line even after acking its OSError message). Match at job granularity instead: if the
    ack's script matches AND its match_substr appears ANYWHERE among this job's hits, treat
    the whole batch as one already-triaged incident. Nhiều ack cùng khớp ⇒ lấy ack MỚI NHẤT
    (acked_at lớn nhất): một lần triage lại sau tái diễn phải thay được ack cũ hơn."""
    best = None
    for a in acks:
        if a.get("script") and a["script"] not in script:
            continue
        sub = a.get("match_substr", "")
        if sub and any(sub in e for e in errs):
            if best is None or str(a.get("acked_at", "")) > str(best.get("acked_at", "")):
                best = a
    return best


def main():
    jobs = parse_crontab()
    acks = load_acks()
    quiet = load_quiet_ok()
    rows = []
    for j in jobs:
        bucket, max_age = cadence_bucket(j["schedule"])
        if bucket == "reboot":
            continue
        log_target = extract_log_target(j["cmd"])
        script = extract_script(j["cmd"])
        if log_target is None:
            q = find_quiet_ok(script, j["schedule"], "", quiet)
            rows.append({
                "script": script, "schedule": j["schedule"], "bucket": bucket,
                "status": "ACKED" if q else "NO_LOG_REDIRECT",
                "detail": (f"quiet_ok ({q.get('acked_by', '?')} {str(q.get('acked_at', ''))[:10]}, "
                           f"hết hạn {q.get('expires_days', 30)}d): {str(q['reason'])[:180]}") if q else
                          "Không có `>> logfile 2>&1` — output đi vào cron mail mặc định "
                          "(im lặng mất nếu không có MTA cấu hình), không thể verify freshness/lỗi.",
            })
            continue
        # Đường dẫn log TƯƠNG ĐỐI (vd `cd /home/trido/thanhdt/WorkingClaude && ... >> mike/logs/x.log`)
        # được shell resolve theo thư mục của `cd` đầu lệnh — không có `cd` thì cron chạy ở $HOME.
        # Trước 2026-11-14 bộ kiểm resolve theo CWD của chính nó ⇒ 10 job báo LOG_MISSING giả
        # VÀ không bao giờ được quét lỗi (điểm mù, weekly ops audit 2026-11-14).
        if not os.path.isabs(log_target):
            # `cd` có thể đứng SAU một guard (vd `[ "$(date -u +%Y)" = 2026 ] && cd X && ...`,
            # one-shot cron 15/12) — re.match neo ^ bỏ sót ⇒ LOG_MISSING giả (weekly audit 05/12).
            # Lấy `cd` CUỐI CÙNG ở ranh giới lệnh (đầu dòng / sau && ; ||).
            cds = re.findall(r"(?:^|&&|;|\|\|)\s*cd\s+([^\s;&|]+)\s*(?:&&|;)", j["cmd"])
            base = cds[-1] if cds else os.path.expanduser("~")
            log_target = os.path.join(base, log_target)
        paths = resolve_log_paths(log_target, script)
        if not paths:
            q = find_quiet_ok(script, j["schedule"], log_target, quiet)
            rows.append({
                "script": script, "schedule": j["schedule"], "bucket": bucket,
                "status": "ACKED" if q else "LOG_MISSING",
                "detail": (f"quiet_ok ({q.get('acked_by', '?')} {str(q.get('acked_at', ''))[:10]}, "
                           f"hết hạn {q.get('expires_days', 30)}d): {str(q['reason'])[:180]}") if q else
                          f"Log target khai báo ({log_target}) nhưng không tìm thấy file nào khớp.",
            })
            continue
        p = paths[0]
        age_s = NOW - os.path.getmtime(p)
        age_days = age_s / 86400
        errs_d = scan_errors(p, with_dates=True)
        errs = [e for e, _ in errs_d]
        job_ack = find_job_ack(script, errs, acks) if errs else None
        # Ack = snooze cho DƯ ÂM của một sự cố đã sửa, KHÔNG phải giấy phép im lặng cho lần TÁI
        # DIỄN sau đó. Trước 2026-11-28 ack khớp theo chuỗi con chung chung (vd "FAIL fleet")
        # che luôn lỗi mới trong suốt expires_days: fleet_backup FAIL commit 24/26/27-11 nằm dưới
        # ack 22/11 ("Đã vá 70eeb517d"), cron_health báo "0 cần chú ý" (weekly ops audit
        # 2026-11-28, job Mike_20261127_222246). Hit có ngày > ngày ack ⇒ ack không áp; ack cho
        # dòng LẶP LẠI theo thiết kế (phán quyết cổng, timeout thoáng qua) khai "recurring": true.
        recur = []
        if job_ack and not job_ack.get("recurring"):
            ack_day = str(job_ack.get("acked_at", ""))[:10]
            recur = [f"[{d}] {e}" for e, d in errs_d if d and ack_day and d > ack_day]
            if recur:
                job_ack = None
        if age_s > max_age:
            q = find_quiet_ok(script, j["schedule"], p, quiet)
            if q:
                rows.append({
                    "script": script, "schedule": j["schedule"], "bucket": bucket,
                    "status": "ACKED",
                    "detail": f"quiet_ok ({q.get('acked_by', '?')} {str(q.get('acked_at', ''))[:10]}, "
                              f"hết hạn {q.get('expires_days', 30)}d): {str(q['reason'])[:180]}",
                })
                continue
            rows.append({
                "script": script, "schedule": j["schedule"], "bucket": bucket,
                "status": "STALE",
                "detail": f"Log {os.path.basename(p)} không đổi {age_days:.1f} ngày (ngưỡng {bucket}={max_age/86400:.1f}d).",
            })
        elif errs and not job_ack:
            rows.append({
                "script": script, "schedule": j["schedule"], "bucket": bucket,
                "status": "ERRORS_FOUND",
                "detail": (f"TÁI DIỄN SAU NGÀY ACK — {len(recur)} dòng mới hơn ack trong {os.path.basename(p)}: "
                           + " | ".join(recur)) if recur else
                          f"{len(errs)} dòng lỗi gần nhất trong {os.path.basename(p)}: " + " | ".join(errs),
            })
        elif errs and job_ack:
            rows.append({
                "script": script, "schedule": j["schedule"], "bucket": bucket,
                "status": "ACKED",
                # .get() cho MỌI trường mô tả: một ack viết tay thiếu/gõ sai 1 khoá phụ từng
                # làm CHÍNH bộ kiểm tra sức khoẻ cron chết bằng KeyError (đo thật 2026-09-12,
                # weekly ops audit) — tức là một lỗi chính tả trong file ack làm mù toàn bộ 90 job.
                # Ack là dữ liệu người nhập; đọc nó phải fail-open, không fail-hard.
                "detail": f"{len(errs)} dòng đã xác nhận-đã-sửa (ack {job_ack.get('acked_by', '?')} "
                          f"{str(job_ack.get('acked_at', ''))[:10]}, hết hạn {job_ack.get('expires_days', 14)}d): "
                          f"{str(job_ack.get('note', '(không có ghi chú)'))[:180]}",
            })
        else:
            rows.append({
                "script": script, "schedule": j["schedule"], "bucket": bucket,
                "status": "OK",
                "detail": f"{os.path.basename(p)} tươi ({age_days:.1f}d), 0 dấu hiệu lỗi trong tail.",
            })

    # ACKED = human-confirmed-already-fixed, not "cần chú ý" — that's the whole point of an
    # ack (see load_acks docstring). Only ERRORS_FOUND/STALE/LOG_MISSING/NO_LOG_REDIRECT drive
    # the daily Discord alert (cron_health_check_daily.sh's `RC != 0` branch).
    bad = [r for r in rows if r["status"] not in ("OK", "ACKED")]
    print(f"cron_health_check — {len(rows)} job có log target, {len(bad)} cần chú ý\n")
    for status in ("ERRORS_FOUND", "STALE", "LOG_MISSING", "NO_LOG_REDIRECT", "ACKED"):
        grp = [r for r in rows if r["status"] == status]
        if not grp:
            continue
        print(f"=== {status} ({len(grp)}) ===")
        for r in grp:
            print(f"  [{r['schedule']}] {r['script']}")
            print(f"    {r['detail']}")
        print()
    ok = [r for r in rows if r["status"] == "OK"]
    print(f"=== OK ({len(ok)}) ===")
    for r in ok:
        print(f"  [{r['schedule']}] {r['script']} — {r['detail']}")

    if "--bus" in sys.argv:
        # flush TRƯỚC subprocess: append_event.sh ghi thẳng stdout (không buffer) trong khi
        # print() của Python bị buffer khi chạy qua $(...) — không flush thì dòng của con in
        # TRƯỚC dòng tóm tắt, và cron_health_check_daily.sh:20 `head -1` bắt nhầm dòng con.
        # Cùng root cause với time_claim_audit.py (retro 2026-08-26, commit 1f136767); ở đây
        # còn TIỀM ẨN vì chưa caller nào truyền --bus, vá trước khi ai đó thêm cờ vào cron.
        sys.stdout.flush()
        sys.path.insert(0, ROOT)
        summary = {"total": len(rows), "ok": len(ok), "bad": len(bad),
                   "by_status": {s: len([r for r in rows if r["status"] == s])
                                 for s in ("ERRORS_FOUND", "STALE", "LOG_MISSING", "NO_LOG_REDIRECT", "ACKED")}}
        subprocess.run([os.path.join(ROOT, "bin", "append_event.sh"), "Mike", "finding",
                         "cron-health-check", json.dumps(summary, ensure_ascii=False)])

    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
