#!/usr/bin/env python3
"""Selfcheck cho quiet_ok + ngưỡng weekday của cron_health_check.py (2026-11-22)."""
import importlib.util, json, os, sys, tempfile, time
HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("chc", os.path.join(HERE, "cron_health_check.py"))
chc = importlib.util.module_from_spec(spec); spec.loader.exec_module(chc)
fails = []
def check(name, cond):
    print(("PASS  " if cond else "FAIL  ") + name)
    if not cond: fails.append(name)

# 1. ngưỡng: weekday-only frequent ≠ frequent 24/7
check("frequent 24/7 giữ 2h", chc.cadence_bucket("*/5 * * * *") == ("frequent", 7200))
check("frequent theo khung giờ ⇒ 18h", chc.cadence_bucket("*/15 1-15 * * *") == ("frequent_window", 18 * 3600))
b, t = chc.cadence_bucket("*/5 2-7 * * 1-5")
check("frequent chỉ ngày làm việc ⇒ 3,5 ngày", b == "frequent_wd" and t == int(3.5 * 86400))
check("daily/weekly/monthly không đổi",
      chc.cadence_bucket("0 1 * * *")[0] == "daily" and chc.cadence_bucket("0 1 * * 6")[0] == "weekly"
      and chc.cadence_bucket("0 1 5 * *")[0] == "monthly")

# 1b. extract_script: bỏ wc_env.sh, lấy script tương đối sau cd, giữ wrapper + con, xử lý pkill
check("bỏ wc_env.sh + lấy script con",
      chc.extract_script("cd /w && . ./wc_env.sh && python3 mike/bin/thesis.py >> log 2>&1") == "mike/bin/thesis.py")
check("lấy script tương đối không có /",
      chc.extract_script("cd /w && TZ=Asia/Ho_Chi_Minh python3 dcf_refresh_gate.py --season >> log 2>&1") == "dcf_refresh_gate.py")
check("wrapper + script con",
      chc.extract_script("/a/for_each_live_account.sh /a/preflight_check.sh >> log 2>&1")
      == "/a/for_each_live_account.sh -> /a/preflight_check.sh")
check("pkill không bị cắt vào đường dẫn log",
      chc.extract_script('pkill -f "[b]ot_execute.py --account SpaceX" >> /x/lunch.log 2>&1')
      == 'pkill -f "[b]ot_execute.py --account SpaceX"')

# 2. quiet_ok: cần reason, chưa hết hạn
now = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(chc.NOW - 3600))
old = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(chc.NOW - 40 * 86400))
data = {"quiet_ok": [
    {"script": "a.sh", "reason": "ok", "acked_at": now, "expires_days": 30},
    {"script": "b.sh", "acked_at": now, "expires_days": 30},                       # thiếu reason
    {"script": "c.sh", "reason": "ok", "acked_at": old, "expires_days": 30},       # hết hạn
    {"reason": "ok", "acked_at": now},                                              # không khoá khớp
    {"script": "for_each.sh", "log": "egg.log", "reason": "ok", "acked_at": now},
]}
with tempfile.TemporaryDirectory() as d:
    p = os.path.join(d, "ack.json"); json.dump(data, open(p, "w"))
    chc.ACK_PATH = p
    q = chc.load_quiet_ok()
    check("giữ mục hợp lệ, loại thiếu-reason + hết hạn", len(q) == 3)
    check("khớp theo script", chc.find_quiet_ok("/x/a.sh", "* * * * *", "/l/a.log", q) is not None)
    check("thiếu reason ⇒ không khớp", chc.find_quiet_ok("/x/b.sh", "", "", q) is None)
    check("hết hạn ⇒ không khớp", chc.find_quiet_ok("/x/c.sh", "", "", q) is None)
    check("mục không khoá ⇒ không khớp bừa", chc.find_quiet_ok("/x/zzz.sh", "", "", q) is None)
    check("script chung phải khớp thêm log: sai log ⇒ không",
          chc.find_quiet_ok("/x/for_each.sh", "", "/l/other.log", q) is None)
    check("script chung + đúng log ⇒ khớp",
          chc.find_quiet_ok("/x/for_each.sh", "", "/l/egg.log", q) is not None)
    chc.ACK_PATH = os.path.join(d, "missing.json")
    check("file ack thiếu ⇒ [] (fail-open)", chc.load_quiet_ok() == [])

# 3. resolve_log_paths + INTERNAL_LOG_MAP: ưu tiên file log nội bộ không rỗng nếu redirect ngoài 0B
with tempfile.TemporaryDirectory() as d:
    stub = os.path.join(d, "stub.log")
    open(stub, "w").close()
    real_log = os.path.join(d, "real_2026-11-26.log")
    open(real_log, "w").write("2026-11-26 OK\n")
    orig_map = dict(chc.INTERNAL_LOG_MAP)
    try:
        chc.INTERNAL_LOG_MAP["demo_internal.sh"] = os.path.join(d, "real_*.log")
        res = chc.resolve_log_paths(stub, "/w/demo_internal.sh")
        check("INTERNAL_LOG_MAP chọn log thật không rỗng thay vì stub 0B", res == [real_log])
        os.remove(stub)
        res_missing_stub = chc.resolve_log_paths(stub, "/w/demo_internal.sh")
        check("INTERNAL_LOG_MAP vẫn thấy log thật kể cả khi thiếu stub", res_missing_stub == [real_log])
    finally:
        chc.INTERNAL_LOG_MAP.clear()
        chc.INTERNAL_LOG_MAP.update(orig_map)

# 4. ack KHÔNG che lần tái diễn sau ngày ack (weekly ops audit 2026-11-28: ack "FAIL fleet" 22/11
#    che FAIL commit 24-27/11). recurring:true giữ hành vi cũ cho dòng lặp theo thiết kế.
import contextlib, io
def _run_main(log_text, ack):
    with tempfile.TemporaryDirectory() as d:
        log = os.path.join(d, "job.log"); open(log, "w").write(log_text)
        ap = os.path.join(d, "ack.json"); json.dump({"signatures": [ack]}, open(ap, "w"))
        orig_pc, orig_ap = chc.parse_crontab, chc.ACK_PATH
        chc.parse_crontab = lambda: [{"schedule": "0 1 * * *", "cmd": f"/w/job.sh >> {log} 2>&1"}]
        chc.ACK_PATH = ap
        buf = io.StringIO()
        try:
            with contextlib.redirect_stdout(buf):
                rc = chc.main()
        finally:
            chc.parse_crontab, chc.ACK_PATH = orig_pc, orig_ap
        return rc, buf.getvalue()
_d = lambda days: time.strftime("%Y-%m-%d", time.gmtime(chc.NOW - days * 86400))
_ack = {"script": "job.sh", "match_substr": "FAIL fleet", "acked_by": "t",
        "acked_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(chc.NOW - 5 * 86400)), "expires_days": 12}
old_only = f"== start {_d(7)} ==\nFAIL fleet commit\n== done {_d(7)} ==\n== start {_d(1)} ==\nok\n"
rc, out = _run_main(old_only, _ack)
check("ack che dư âm CŨ hơn ngày ack ⇒ rc 0, ACKED", rc == 0 and "=== ACKED (1)" in out)
recur = old_only + f"== start {_d(1)} ==\nFAIL fleet commit\n"
rc, out = _run_main(recur, _ack)
check("tái diễn SAU ngày ack ⇒ rc 1, ERRORS_FOUND 'TÁI DIỄN'", rc == 1 and "TÁI DIỄN SAU NGÀY ACK" in out)
rc, out = _run_main(recur, dict(_ack, recurring=True))
check("ack recurring:true vẫn che dòng lặp theo thiết kế", rc == 0 and "=== ACKED (1)" in out)

_ack_new = dict(_ack, acked_at=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(chc.NOW - 3600)))
check("nhiều ack khớp ⇒ lấy ack MỚI NHẤT (re-triage sau tái diễn có hiệu lực)",
      chc.find_job_ack("/w/job.sh", ["FAIL fleet commit"], [_ack, _ack_new]) is _ack_new
      and chc.find_job_ack("/w/job.sh", ["FAIL fleet commit"], [_ack_new, _ack]) is _ack_new)

sys.exit(1 if fails else 0)
