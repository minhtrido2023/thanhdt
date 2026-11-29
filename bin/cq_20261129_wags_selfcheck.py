#!/usr/bin/env python3
"""Selfcheck hành vi cho 8 finding code-quality 2026-11-29 (owner Wags). Sandbox hoàn toàn: stub mọi
kênh gửi/dispatch, trích NGUYÊN đoạn code thật từ bin/ rồi chạy."""
import json, os, re, subprocess, sys, tempfile
from pathlib import Path

BIN = Path(__file__).resolve().parent
FAILS = []


def check(name, ok, extra=""):
    print(("PASS " if ok else "FAIL ") + name + ("" if ok else f"  {extra}"))
    if not ok:
        FAILS.append(name)


def sh(body):
    return subprocess.run(["bash", "-c", body], capture_output=True, text=True, timeout=60)


def sandbox(*stubs):
    t = Path(tempfile.mkdtemp(prefix="cq1129_"))
    (t / "bin").mkdir()
    (t / "logs").mkdir()
    for n in stubs:
        p = t / "bin" / n
        p.write_text(f'#!/bin/bash\necho "{n} $*" >> "{t}/calls"\n')
        p.chmod(0o755)
    return t


def calls(t):
    return (t / "calls").read_text() if (t / "calls").exists() else ""


def func(src, name):
    body = src[src.index(f"\n{name}() {{") + 1:]
    return body[:body.index("\n}\n") + 3]


def eod():
    src = (BIN / "eod_trading_report.sh").read_text()
    seg = src[src.index("# stderr của khối dựng báo cáo"):src.index("# DC-book NEUTRAL waterfall")]
    for acct in ("SpaceX", "ZaloPay"):
        for mode, py in (("crash", "raise KeyError('boom')"), ("empty", "pass"), ("ok", "print('BODY')")):
            t = sandbox("append_event.sh", "notify_thread.sh")
            s = re.sub(r"(<< 'PYEOF'\n).*?(\nPYEOF\n)", lambda m: m.group(1) + py + m.group(2), seg, count=1, flags=re.S)
            r = sh(f"set -uo pipefail\nROOT={t}; WC_ROOT={t}; PLAN_FILE=p; STATE_FILE=s; ACCOUNT={acct}; "
                   f"PLAN_DATE=2026-11-27; TRADING_REPORT_THREAD=trading_report\n{s}\necho REACHED=$REPORT; echo errline >&2")
            if mode == "ok":
                ok = r.returncode == 0 and "REACHED=BODY" in r.stdout and not calls(t) and "errline" in r.stderr
            else:
                ok = (r.returncode == 1 and "REACHED" not in r.stdout and "eod-trading-report-render-failed" in calls(t)
                      and "notify_thread.sh" in calls(t))
                if mode == "crash":  # lỗi thật vào log; bản SpaceX (nhà đầu tư) không lộ
                    ok = ok and "KeyError" in r.stderr and (("KeyError" in r.stdout) == (acct == "ZaloPay"))
            check(f"eod {acct} {mode}", ok, f"rc={r.returncode} out={r.stdout!r} err={r.stderr!r}")


def dispatch():
    src = (BIN / "dispatch.sh").read_text()
    fb = func(src, "_maybe_fallback_provider_on_usage_limit")
    for child_rc in (0, 4):
        t = sandbox("notify.sh", "notify_thread.sh")
        (t / "bin" / "dispatch.sh").write_text(f"#!/bin/bash\nexit {child_rc}\n")
        (t / "bin" / "dispatch.sh").chmod(0o755)
        r = sh(f"set -euo pipefail\nROOT={t}; PROVIDER=x; id=A; job_id=J; prompt=p; TIMEOUT=5; from=u; ts=1\n"
               "JSET(){ :; }; _looks_like_usage_limit(){ return 0; }; _job_thread_id(){ echo; }\n"
               f"{fb}\nif _maybe_fallback_provider_on_usage_limit lf; then echo HANDLED; else echo NOT; fi")
        c = calls(t)
        ok = (r.stdout.strip() == "HANDLED" and "đã fallback NGAY" in c) if child_rc == 0 else \
             (r.stdout.strip() == "NOT" and "THẤT BẠI rc=4" in c and "đã fallback NGAY" not in c)
        check(f"fallback child rc={child_rc}", ok, f"{r.stdout!r} {r.stderr!r} {c!r}")
    watcher = func(src, "_job_watcher")
    # rc theo từng lượt poll; trần zombie = TIMEOUT*1*1+900 = 960s ⇒ lượt 17 (1020s) phải báo 🧟.
    for label, rcs, want_hb, want_zombie in (("running→done", "2 2 0", 2, False), ("overdue không heartbeat", "2 3 3 1", 1, False),
                                             ("zombie overdue chạm trần", "3 " * 30, 0, True)):
        t = sandbox("notify_thread.sh", "append_event.sh")
        r = sh(f"set -euo pipefail\nROOT={t}; JOBS_DIR={t}; TIMEOUT=60; MAX_EXT=0; RETRIES=0\n"
               f"sleep(){{ :; }}; _job_thread_id(){{ echo 1; }}\n"
               f"RCS=({rcs})\n"
               # số lượt poll đếm bằng file (hàm stub chạy trong shell cha)
               'python3(){ case "$*" in *job-get*) local n; n=$(wc -l < "$ROOT/polls" 2>/dev/null || echo 0); echo x >> "$ROOT/polls"; '
               'return ${RCS[$n]:-1} ;; *) echo "9999 9999" ;; esac; }\n'
               f"{watcher}\n_job_watcher J u A '' m low")
        c = calls(t)
        hb = c.count("append_event.sh A heartbeat")
        check(f"watcher {label}", r.returncode == 0 and hb == want_hb and ("🧟" in c) == want_zombie,
              f"rc={r.returncode} hb={hb} {r.stderr[-300:]!r}")


def cancel():
    for st, pend, want in (("done", 0, 0), ("cancelled", 0, 0), ("superseded", 0, 0), ("retrying", 0, 3),
                           ("usage_limited", 1, 3), ("usage_limited", 0, 3), ("maxturns_pending", 1, 3),
                           ("provider_fallback", 0, 3), ("weird", 0, 3)):
        t = Path(tempfile.mkdtemp(prefix="cq1129_"))
        (t / "jobs").mkdir()
        (t / "pending_resumes").mkdir()
        (t / "jobs" / "J.json").write_text(json.dumps({"job_id": "J", "status": st}))
        if pend:
            (t / "pending_resumes" / "J.json").write_text("{}")
        r = subprocess.run([sys.executable, str(BIN / "mike_json.py"), "job-cancel", str(t / "jobs"), "J"],
                           capture_output=True, text=True, timeout=60)
        after = json.loads((t / "jobs" / "J.json").read_text())["status"]
        check(f"job-cancel {st} pending={pend}", r.returncode == want and after == st and (not pend or "queued" in r.stderr),
              f"rc={r.returncode} {r.stderr!r}")


def plan_gate():
    sys.path.insert(0, str(BIN))
    import plan_gate_recovery as G
    t = Path(tempfile.mkdtemp(prefix="cq1129_"))
    os.environ["SEND_PLAN_MARKER_DIR"] = str(t)
    G.plan_class = lambda a, d: "OK"
    plan = t / "plan.json"
    G.PP.plan_path = lambda *a, **k: str(plan)
    for key, want in (("approved_by_user", []), ("approved_by", []), (None, ["A"])):
        plan.write_text(json.dumps({key: "user"} if key else {}))
        check(f"unsent_plans {key}", G.unsent_plans("2026-11-30", ["A"]) == want)
    G.st_save = lambda *a, **k: None
    sent = []
    G.notify = lambda msg, telegram: sent.append(msg) or True
    for rc in (0, 2):
        G.run = lambda *a, _rc=rc, **k: (_rc, "smtp down")
        sent.clear()
        rec = {"retry": {}}
        ret = G._send_direct("2026-11-30", rec, "t", [], ["A"], "NOTE")
        ok = (ret == 0 and rec["retry"]["result"] == "ok") if rc == 0 else \
             (ret == 1 and rec["retry"]["result"] == "fail" and "GỬI để duyệt HỎNG" in sent[0] and "smtp down" in sent[0])
        check(f"_send_direct rc={rc}", ok, f"{ret} {rec} {sent}")


def bq_status_assert():
    src = (BIN / "bq_freshness_check.sh").read_text()
    fn = func(src, "_assert_fresh_artifact")
    start = src.index('_assert_fresh_artifact "golive_v23_status.json')
    call = src[start:src.index("\n", src.index('"$WORKDIR/data/golive_v23_status.json"', start)) + 1]
    for label, mtime, want in (("stale", 1000, 1), ("fresh", 3000, 0), ("missing", None, 1)):
        t = sandbox("notify_thread.sh")
        (t / "data").mkdir()
        f = t / "data" / "golive_v23_status.json"
        if mtime:
            f.write_text("{}")
            os.utime(f, (mtime, mtime))
        r = sh(f"set -uo pipefail\nROOT={t}; WORKDIR={t}; PIPELINE_START_EPOCH=2000; TODAY=d; DISCORD_STALE_CHANNEL=c\n{fn}\n{call}")
        check(f"bq golive_v23_status {label}", r.returncode == want, f"rc={r.returncode} {r.stdout!r} {r.stderr!r}")


def report_quarterly():
    src = (BIN / "report_v2" / "build.py").read_text()
    q = src[src.index("def build_quarterly("):src.index("\nBUILDERS = ")]
    check("quarterly có savings_cols + footnote + Hiệu suất lũy kế",
          all(s in q for s in ("savings_cols(", "*sav_notes", "S.period_table_md(acct, q_end)", "period_rows(")))


for case in (eod, dispatch, cancel, plan_gate, bq_status_assert, report_quarterly):
    case()
print(f"cq_20261129_wags_selfcheck: {'PASS' if not FAILS else 'FAIL ' + str(len(FAILS))}")
sys.exit(1 if FAILS else 0)
