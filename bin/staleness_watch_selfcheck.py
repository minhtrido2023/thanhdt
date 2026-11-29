#!/usr/bin/env python3
"""Selfcheck cho bin/staleness_watch.py::age_hours — múi giờ của field "ts".

Ca cần giữ: ts naive = giờ tường ICT (quy ước ghi của macro_healthcheck.py) ⇒ gắn ICT; ts ĐÃ có
múi giờ ⇒ quy đổi (astimezone), KHÔNG ghi đè. Bản cũ `.replace(tzinfo=ICT)` ép mọi ts thành ICT
nên một ts UTC bị đọc lệch đúng 7 giờ mà không báo gì.

Chỉ đọc/ghi trong thư mục tạm. Chạy dưới `env -u TZ` và một múi giờ lạ (§16): kết quả không được
phụ thuộc TZ của tiến trình.
"""
import datetime
import importlib.util
import json
import sys
import tempfile
from pathlib import Path
from zoneinfo import ZoneInfo

BIN = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("staleness_watch", BIN / "staleness_watch.py")
sw = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sw)

ICT = ZoneInfo("Asia/Ho_Chi_Minh")
PASS = FAIL = 0


def check(name, ok, detail=""):
    global PASS, FAIL
    if ok:
        PASS += 1
        print(f"PASS {name}")
    else:
        FAIL += 1
        print(f"FAIL {name}: {detail}")


def age_of(td: Path, ts_text) -> float:
    p = td / "artifact.json"
    p.write_text(json.dumps({"ts": ts_text}), encoding="utf-8")
    return sw.age_hours(str(p))


def main():
    with tempfile.TemporaryDirectory() as d:
        td = Path(d)
        # Cùng MỘT thời điểm (3 giờ trước), viết theo 4 cách — tuổi phải như nhau.
        t = datetime.datetime.now(ICT).replace(microsecond=0) - datetime.timedelta(hours=3)
        utc = t.astimezone(datetime.timezone.utc)
        forms = {
            "naive (giờ tường ICT)": t.replace(tzinfo=None).isoformat(),
            "aware +07:00": t.isoformat(),
            "aware UTC +00:00": utc.isoformat(),
            "aware -05:00": t.astimezone(datetime.timezone(datetime.timedelta(hours=-5))).isoformat(),
        }
        check("S0 fixture đúng dạng: naive không offset, +07:00, +00:00, -05:00",
              "+" not in forms["naive (giờ tường ICT)"] and forms["aware +07:00"].endswith("+07:00")
              and forms["aware UTC +00:00"].endswith("+00:00") and forms["aware -05:00"].endswith("-05:00"),
              forms)
        for i, (label, text) in enumerate(forms.items(), 1):
            age = age_of(td, text)
            check(f"S{i} ts {label} ⇒ tuổi 3,0 giờ", abs(age - 3.0) <= 0.1, (text, age))

        check("S5 ts không parse được ⇒ -1 (UNKNOWN), không ném lỗi", age_of(td, "khong-phai-ngay") == -1.0)
        (td / "artifact.json").write_text("{}", encoding="utf-8")
        check("S6 thiếu field ts ⇒ -1 (UNKNOWN)", sw.age_hours(str(td / "artifact.json")) == -1.0)
        check("S7 file không tồn tại ⇒ -1 (UNKNOWN)", sw.age_hours(str(td / "khong_co.json")) == -1.0)


    # ---- kb_ingest_lag_hours (2026-11-29): tuổi event CHƯA ingest, không phải khoảng cách 2 ts.
    # Checklist guard (arch-reviewer.md): ca nội dung KHÔNG đổi + ca VỪA có sự kiện + ca chết thật.
    def lag(bus, kb, now):
        with tempfile.TemporaryDirectory() as d:
            r = Path(d)
            (r / "bus/inbox").mkdir(parents=True)
            (r / "kb").mkdir()
            (r / "bus/inbox/A.jsonl").write_text(
                "".join(json.dumps({"ts": t, "event_type": et}) + "\n" for t, et in bus), encoding="utf-8")
            (r / "kb/events_buffer.md").write_text(
                "".join(f"- [{t}] A/{et} topic\n" for t, et in kb), encoding="utf-8")
            return sw.kb_ingest_lag_hours(str(r), now)

    Z = datetime.timezone.utc
    now = datetime.datetime(2026, 11, 26, 11, 20, 10, tzinfo=Z)
    quiet = [("2026-11-26T07:29:00Z", "status")]
    check("L1 ca thật 26/11 11:20Z: bus yên 07:29→11:11, event mới 9 phút chưa ingest ⇒ fresh (<3h)",
          lag(quiet + [("2026-11-26T11:11:19Z", "finding")], quiet, now) < 0.3,
          lag(quiet + [("2026-11-26T11:11:19Z", "finding")], quiet, now))
    check("L2 nội dung không đổi: mọi event đã vào KB, bus yên 4h ⇒ 0",
          lag(quiet, quiet, now) == 0.0)
    check("L3 ingestion chết thật: event chưa ingest nằm chờ 5h ⇒ 5,0 (STALE)",
          abs(lag(quiet + [("2026-11-26T06:20:10Z", "finding")],
                  [("2026-11-26T06:00:00Z", "status")], now) - 5.0) < 0.05)
    check("L4 nhiều event chưa ingest ⇒ đo theo event CŨ NHẤT",
          abs(lag(quiet + [("2026-11-26T08:20:10Z", "finding"), ("2026-11-26T11:00:00Z", "answer")],
                  quiet, now) - 3.0) < 0.05)
    check("L5 chỉ heartbeat chưa ingest ⇒ 0 (KB side bỏ heartbeat)",
          lag(quiet + [("2026-11-26T08:00:00Z", "heartbeat")], quiet, now) == 0.0)
    check("L6 KB rỗng ⇒ -1 (UNKNOWN)", lag(quiet, [], now) == -1.0)

    print(f"=== {PASS} PASS / {FAIL} FAIL ===")
    return 1 if FAIL else 0


if __name__ == "__main__":
    sys.exit(main())
