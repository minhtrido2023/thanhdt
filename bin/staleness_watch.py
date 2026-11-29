#!/usr/bin/env python3
"""staleness_watch.py [--oneline]

Watch-the-watcher check for pipelines that self-report freshness in a JSON artifact but only
alert when they successfully RUN (e.g. macro_healthcheck.py sends Telegram on DEGRADED/FAILED,
but says nothing if the pipeline never runs at all — cron misfire, an earlier step in
daily_refresh_v34b_linux.sh crashing before reaching the healthcheck step, host down at the
scheduled time). Root cause of the 2026-06-30 "DT5G stuck 11 days" incident: nothing EXTERNAL
to that pipeline was checking whether its output artifact was still being refreshed.

This script is deliberately independent of the pipeline it watches (different cron entry,
different codepath) — it reads each artifact's own self-reported top-level "ts" field
(assumed Asia/Ho_Chi_Minh wall-clock, naive — matches how these scripts write it; see
macro_healthcheck.py's `datetime.now()` under TZ=Asia/Ho_Chi_Minh via wc_env.sh) and flags
anything older than its configured max age. An entry with path=None is instead measured by its
own probe below (kb_ingest_lag ages the oldest bus event not yet in the KB).

  staleness_watch.py            → human summary, one line per watched artifact
  staleness_watch.py --oneline  → "KEY AGE_H MAX_H FLAG" per artifact, for watchdog.sh
                                   FLAG: 0=fresh 1=stale 2=unknown(missing/unparseable)

Add new artifacts to WATCH below as more pipelines earn a real incident. Never raises; a
missing/unparseable file reports flag=2 (worse than stale, not silently treated as fresh).
"""
import sys
import os
import re
import json
import glob
import datetime
from zoneinfo import ZoneInfo

ICT = ZoneInfo("Asia/Ho_Chi_Minh")
MIKE = "/home/trido/thanhdt/WorkingClaude/mike"

# (key, path, max_age_hours). max_age_hours is generous enough to survive a normal weekend gap
# (Fri 23:15 ICT run -> next check Mon) without false-firing every Monday morning.
# path=None means the key has its own probe below instead of a self-reported "ts" artifact.
WATCH = [
    ("macro_health", "/home/trido/thanhdt/WorkingClaude/data/macro_health.json", 60),
    # KB ingestion: bus/inbox -> kb/events_buffer.md. Earned its slot on 2026-07-28, when a
    # stale consolidate.sh cursor first stranded ingestion fleet-wide for 21h and then silently
    # leapfrogged a CONFIRMED verification event. Neither failure was visible to any existing
    # check: consolidate.sh kept exiting 0 ("no new events") and only whispered into a logfile.
    # So measure the OUTCOME — how far the KB trails the bus — and any future cause (cursor
    # bug, cron misfire, lock starvation, crash) surfaces the same way. 3h ≫ the hourly :07
    # cron, so one missed run is not an alert.
    ("kb_ingest_lag", None, 3),
]


def kb_ingest_lag_hours(root=MIKE, now=None):
    """Age (hours, vs NOW) of the OLDEST bus event that has not reached the KB yet; 0 if none.

    Đổi 2026-11-29 (user duyệt phương án A, bus question Mike/retro-pattern-recurring-guard-
    judges-by-proxy-not-artifact). Bản cũ đo KHOẢNG CÁCH giữa event mới nhất trên bus và event
    mới nhất trong KB — một chỉ dấu gián tiếp. Sau một quãng bus yên lặng (07:29Z→11:11Z 26/11),
    event đầu tiên kế tiếp làm khoảng cách nhảy ngay lên 3,7h dù event đó mới 9 phút và cron
    :07/:37 chưa tới lượt ⇒ PIPELINE STALE giả (25/11 23:40Z, 26/11 11:20Z, 26/11 23:40Z). Đại
    lượng cần đo là "event chưa ingest đã nằm chờ bao lâu": bus yên ⇒ 0; vừa có event ⇒ tuổi của
    nó; ingestion chết thật ⇒ tuổi tăng đều theo giờ đồng hồ và vẫn báo sau 3h như trước.

    Both sides are UTC Zulu (bus "ts" fields; the "- [<ts>]" lines consolidate.sh writes).
    Heartbeats are excluded on BOTH sides because kb_nightly.sh Phase 1a strips them from the KB
    side — counting them only on the bus side would raise a STALE ingestion never caused.
    Bus ts not in the Zulu second format cannot be compared with the KB lines and are ignored."""
    fmt = "%Y-%m-%dT%H:%M:%SZ"
    zulu = re.compile(r"^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ$")
    bus_ts = []
    for fp in glob.glob(os.path.join(root, "bus/inbox/*.jsonl")):
        try:
            with open(fp, encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if not line:
                        continue
                    try:
                        ev = json.loads(line)
                    except Exception:
                        continue          # unparseable line can't date the bus
                    if ev.get("event_type") == "heartbeat":
                        continue          # compare like with like (see docstring)
                    ts = ev.get("ts", "")
                    if isinstance(ts, str) and zulu.match(ts):
                        bus_ts.append(ts)
        except Exception:
            continue
    if not bus_ts:
        return 0.0                        # empty bus: nothing to ingest, not a fault
    newest_kb = ""
    try:
        with open(os.path.join(root, "kb/events_buffer.md"), encoding="utf-8") as f:
            for line in f:
                # "/heartbeat" is skipped on this side too, so the comparison is symmetric
                # both before and after Phase 1a first strips them from the buffer.
                m = re.match(r"^- \[(\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ)\] \S+?/(\S+)", line)
                if m and m.group(2) != "heartbeat" and m.group(1) > newest_kb:
                    newest_kb = m.group(1)
    except Exception:
        return -1.0                       # buffer unreadable -> UNKNOWN, louder than STALE
    if not newest_kb:
        return -1.0
    pending = [t for t in bus_ts if t > newest_kb]
    if not pending:
        return 0.0                        # everything on the bus is already in the KB
    now = now or datetime.datetime.now(datetime.timezone.utc)
    oldest = datetime.datetime.strptime(min(pending), fmt).replace(tzinfo=datetime.timezone.utc)
    return round(max(0.0, (now - oldest).total_seconds() / 3600), 1)


def age_hours(path):
    try:
        with open(path, encoding="utf-8") as f:
            d = json.load(f)
        ts = datetime.datetime.fromisoformat(d["ts"])
        # naive = giờ tường ICT (quy ước ghi của các script này) ⇒ gắn ICT; đã aware ⇒ quy đổi,
        # KHÔNG ghi đè múi giờ (ts UTC/+00:00 bị ép thành ICT sẽ lệch âm thầm 7 giờ).
        ts = ts.replace(tzinfo=ICT) if ts.tzinfo is None else ts.astimezone(ICT)
        now = datetime.datetime.now(ICT)
        return round((now - ts).total_seconds() / 3600, 1)
    except Exception:
        return -1.0


def main():
    oneline = "--oneline" in sys.argv
    any_bad = False
    for key, path, max_h in WATCH:
        age = kb_ingest_lag_hours() if path is None else age_hours(path)
        # flag: 0=fresh 1=stale (file readable but too old) 2=unknown (missing/unparseable —
        # worse than stale, since a vanished/broken artifact could mean the pipeline was
        # never even reached, not just delayed)
        if age < 0:
            flag, status = 2, "UNKNOWN"
        elif age >= max_h:
            flag, status = 1, "STALE"
        else:
            flag, status = 0, "fresh"
        any_bad = any_bad or flag != 0
        if oneline:
            print(f"{key} {age} {max_h} {flag}")
        else:
            src = path or "bus/inbox → kb/events_buffer.md"
            print(f"{key}: age={age}h max={max_h}h [{status}] ({src})")
    sys.exit(1 if any_bad else 0)


if __name__ == "__main__":
    main()
