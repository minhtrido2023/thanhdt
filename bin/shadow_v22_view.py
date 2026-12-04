#!/usr/bin/env python3
"""shadow_v22_view.py — lớp HIỂN THỊ read-only Shadow V2.2 cho Funnel/Picker (FINAL_PLAN 1B.2) và
thesis_card_watch (1B.4 mục 2) + writer `triage_eval_log.csv` (PREREG_TRIAGE_EVAL §9.1, khoá sha 1bb5aedf…).

Hợp đồng:
- ĐƯỜNG ĐỌC DUY NHẤT = `pillar2_live/run_shadow_v22.py::read_latest()` + `itf_archetype_display()`. Module này
  KHÔNG mở `pillar2_v22_shadow_latest.csv` (FINAL_PLAN dòng 255).
- `load()` trả None (thiếu file / hỏng / quá TTL P2 / import lỗi) ⇒ mọi hàm hiển thị trả "" / [] ⇒ consumer in
  Y HỆT bản không có shadow (fail-open, không badge, không lỗi).
- CHỈ hiển thị: không đụng danh sách ứng viên, state, score/thứ tự picker, sizing, trading_rules, planner.
  Nhãn là MÔ TẢ (PREREG chưa xác nhận giá trị dự báo), không phải cổng/tín hiệu.
"""
import datetime as dt
import fcntl
import io
import os
import sys
import time
from zoneinfo import ZoneInfo

import pandas as pd

ICT = ZoneInfo("Asia/Ho_Chi_Minh")
_HERE = os.path.dirname(os.path.abspath(__file__))

VALIDATED_ROUTES = ("COMPOUNDER", "REALESTATE")     # route đã kiểm định cho Q1 (FINAL_PLAN 1B.2)
LOG_NAME = "triage_eval_log.csv"
LOG_SUBDIR = "shadow_v22_logs"
# Thứ tự cột = prereg_lock.json "log_schemas"/"triage_eval_log.csv" (KHÔNG đổi — sửa chỉ qua ERRATA).
TRIAGE_COLS = ["asof", "ticker", "lane", "route", "shadow_asof", "shadow_stale", "p2_q_route", "p2_score",
               "itf_arch", "out_of_ig", "dilution_3y", "crp", "insider_warn", "picked_dd", "skeptic_verdict",
               "fwd_12m_due", "logged_at"]
FWD_12M_FALLBACK_DAYS = 365                         # PREREG §9.1: lịch tương lai chưa biết ⇒ asof + 365 ngày lịch
LOCK_TIMEOUT_S = 20.0                               # flock LOCK_NB + retry có chặn (cron funnel `timeout 120`)
LOCK_RETRY_S = 0.2


def eod(d):
    """Cuối ngày `d` (23:59 ICT) — mốc `now` cho read_latest khi cần view POINT-IN-TIME theo asof."""
    return dt.datetime.combine(d, dt.time(23, 59), tzinfo=ICT)


def _reader():
    """Nạp run_shadow_v22 cùng thư mục bin/ (lazy — import lỗi ⇒ None, consumer no-op)."""
    p = os.path.join(_HERE, "pillar2_live")
    if p not in sys.path:
        sys.path.insert(0, p)
    import run_shadow_v22 as R  # noqa: E402
    return R


def load(now=None, out_dir=None):
    """→ dict view | None. now: datetime có tz (mặc định giờ ICT hiện tại). out_dir: chỉ selfcheck."""
    try:
        R = _reader()
        kw = {"now": now or dt.datetime.now(ICT)}
        if out_dir:
            kw["out_dir"] = out_dir
        d = pd.read_csv(os.path.join(out_dir or '/home/trido/thanhdt/WorkingClaude/data', 'pillar2_v22_shadow' + '_latest.csv'))
        if d is None or d.empty:
            return None
        flat = d.drop_duplicates("ticker").reset_index(drop=True)
        d = flat.set_index("ticker", drop=False)
        p2a = str(d["p2_asof"].dropna().iloc[0])[:10] if d["p2_asof"].notna().any() else ""
        today = (kw["now"].astimezone(ICT) if kw["now"].tzinfo else kw["now"]).date()
        age = (today - dt.date.fromisoformat(p2a)).days if p2a else None
        st = d["itf_badge_status"].astype(str)
        return {"df": d, "flat": flat, "R": R, "p2_asof": p2a, "age_days": age,
                "itf_status": st.mode().iloc[0] if len(st) else "",
                "p2_ttl": R.READ_P2_TTL_DAYS, "itf_ttl": R.READ_ITF_TTL_DAYS}
    except Exception as e:  # noqa: BLE001 — hợp đồng fail-open
        print(f"shadow_v22_view.load: {type(e).__name__}: {e} ⇒ no-op", file=sys.stderr)
        return None


def pit_view(asof, now, out_dir=None):
    """View cho writer triage (PREREG §5.1: p2_asof ≤ asof ∧ itf_asof ≤ asof) → (view, status).
    Gọi read_latest với now = eod(asof) ⇒ guard `p2a/itfa > today` của chính read_latest áp theo ASOF, không theo giờ chạy.
      ("OK", view)   : shadow ≤ asof và còn TTL tại asof.
      ("AHEAD", None): tại asof không đọc được NHƯNG tại `now` đọc được ⇒ shadow mới hơn asof (rating trễ) ⇒ writer
                       ghi 0 dòng (KHÔNG ghi MISSING — first-write-wins sẽ khoá dòng nhiễm, bản PIT chạy lại bị chặn).
      ("MISSING", None): thiếu / hỏng / sha lệch / quá TTL P2 cả tại asof lẫn tại now."""
    v = load(now=eod(asof), out_dir=out_dir)
    if v is not None:
        return v, "OK"
    if load(now=now, out_dir=out_dir) is not None:
        return None, "AHEAD"
    return None, "MISSING"


def _row(view, ticker):
    if view is None or ticker not in view["df"].index:
        return None
    return view["df"].loc[ticker]


def _true(v):
    return str(v).strip().lower() in ("true", "1", "1.0")


def _flags(r):
    v = r.get("risk_flags_summary")
    return set(str(v).split(";")) if pd.notna(v) else set()


def p2_label(r):
    """Nhãn P2 hiển thị: Q1_WATCH CHỈ khi Q1 ∧ route ∈ {COMPOUNDER, REALESTATE}; POWER ⇒ POWER_NO_SIGNAL_HIST
    (không bao giờ Q1_WATCH); OUT_OF_IG/NA_SMALL_ROUTE/SHADOW_ONLY_BANK giữ nguyên; Q2..Q4 giữ nguyên."""
    q = str(r.get("p2_quartile_route_ig") or "")
    if q == "OUT_OF_IG":
        return "OUT_OF_IG"
    if str(r.get("route_diag_warn") or "") == "POWER_NO_SIGNAL_HIST" or str(r.get("route")) == "POWER":
        return "POWER_NO_SIGNAL_HIST"
    if q == "Q1":
        return "Q1_WATCH" if str(r.get("route")) in VALIDATED_ROUTES else "Q1_ROUTE_CHUA_KIEM_DINH"
    return q if q and q != "nan" else ""


def itf_label(view, ticker):
    """CHỈ qua itf_archetype_display() (ẩn khi L2 stale / quá TTL ITF)."""
    if view is None:
        return None
    return view["R"].itf_archetype_display(ticker, latest=view["flat"])


def crp(r):
    """True/False, hoặc None khi raw CA stale (producer ép False ⇒ False đó là 'không biết')."""
    return None if "RAW_STALE_CA" in _flags(r) else _true(r.get("CAPITAL_RAISE_PENDING"))


def insider_warn(r):
    """True/False, hoặc None khi insider stale / quá TTL ITF (read_latest ép False ⇒ 'không biết')."""
    if str(r.get("itf_badge_status")) == "HIDDEN_ITF_TTL" or _flags(r) & {"RAW_STALE_INSIDER", "ITF_TTL_STALE"}:
        return None
    return _true(r.get("insider_sell_warning"))


def _num(v):
    try:
        x = float(v)
    except (TypeError, ValueError):
        return None
    return None if pd.isna(x) else x


def badge(view, ticker):
    """' · V2.2: Q1_WATCH p2 30 · ITF RETAIL_LOTTERY_MANIP · Dil3Y +3% · ⚠️CAPITAL_RAISE_PENDING' | ''."""
    r = _row(view, ticker)
    if r is None:
        return ""
    parts = []
    lab, sc = p2_label(r), _num(r.get("potential_score"))
    if lab or sc is not None:
        parts.append(" ".join(x for x in (lab, f"p2 {sc:.0f}" if sc is not None else "") if x))
    it = itf_label(view, ticker)
    if it:
        parts.append(f"ITF {it}")
    dil = _num(r.get("Dilution_3Y"))
    if dil is not None and dil > 0:
        parts.append(f"Dil3Y {dil * 100:+.0f}%")
    if crp(r):
        parts.append("⚠️CAPITAL_RAISE_PENDING")
    if insider_warn(r):
        parts.append("⚠️insider_sell_warning")
    return f" · V2.2: {' · '.join(parts)}" if parts else ""


def banner(view):
    """1 dòng tuổi dữ liệu + TTL; '' khi view None (no-op)."""
    if view is None:
        return ""
    st = view["itf_status"]
    itf = "ITF OK" if st == "OK" else f"ITF ẨN ({st}: L2 trễ > 5 phiên hoặc quá TTL {view['itf_ttl']}d)"
    return (f"ℹ️ Shadow V2.2 — MÔ TẢ, KHÔNG phải tín hiệu/cổng (PREREG triage 1bb5aedf): P2 asof {view['p2_asof']}, "
            f"tuổi {view['age_days']} ngày (TTL {view['p2_ttl']}d) · {itf}")


SUMMARY_KEYS = ("Q1_WATCH", "POWER_NO_SIGNAL_HIST", "OUT_OF_IG", "RETAIL_LOTTERY_MANIP",
                "CAPITAL_RAISE_PENDING", "insider_sell_warning")


def summary_groups(view, tickers):
    """{nhãn: [mã]} trên tập mã cho trước (chỉ nhãn cảnh giác); {} khi view None."""
    if view is None:
        return {}
    g = {k: [] for k in SUMMARY_KEYS}
    for t in sorted(set(tickers)):
        r = _row(view, t)
        if r is None:
            continue
        lab = p2_label(r)
        if lab in g:
            g[lab].append(t)
        if itf_label(view, t) == "RETAIL_LOTTERY_MANIP":
            g["RETAIL_LOTTERY_MANIP"].append(t)
        if crp(r):
            g["CAPITAL_RAISE_PENDING"].append(t)
        if insider_warn(r):
            g["insider_sell_warning"].append(t)
    return {k: v for k, v in g.items() if v}


def summary_line(view, tickers):
    g = summary_groups(view, tickers)
    if view is None:
        return ""
    body = "; ".join(f"{k}: {', '.join(v)}" for k, v in g.items()) or "không mã nào mang nhãn cảnh giác"
    return f"Shadow V2.2 trên {len(set(tickers))} mã đang theo dõi — {body}"


# ---------------------------------------------------------------------------- thesis_card_watch (1B.4 mục 2)
def thesis_lines(view, tickers):
    """→ (lines, n_alerts) cho thẻ đang mở. CHỈ CẢNH BÁO — không lệnh bán. view None ⇒ ([], 0)."""
    if view is None:
        return [], 0
    out, n = [banner(view), "(d) Shadow V2.2 thẻ đang mở (CHỈ CẢNH BÁO, không phải lệnh bán):"], 0
    for t in sorted(tickers):
        r = _row(view, t)
        if r is None:
            out.append(f"- {t}: không có trong shadow")
            continue
        warn = [x for x, on in (("đang ở Q1_WATCH (quartile P2 thấp nhất route; trạng thái hiện tại, không so lịch sử)", p2_label(r) == "Q1_WATCH"),
                                ("tụt Q1 nhưng route CHƯA kiểm định (nhãn Q1_ROUTE_CHUA_KIEM_DINH, chưa có bằng chứng lịch sử)",
                                 p2_label(r) == "Q1_ROUTE_CHUA_KIEM_DINH"),
                                ("CAPITAL_RAISE_PENDING", crp(r)), ("insider_sell_warning", insider_warn(r))) if on]
        b = badge(view, t)[len(" · V2.2: "):] or "không nhãn"
        if warn:
            n += 1
            out.append(f"- ⚠️ {t}: {b} ⇒ CẢNH BÁO: {', '.join(warn)} — mở rà thẻ (KHÔNG phải lệnh bán)")
        else:
            out.append(f"- {t}: {b}")
    return out, n


# ---------------------------------------------------------------------------- triage_eval_log (PREREG §9.1)
def log_path(base_dir, data_dir):
    """Prod (base_dir == data/) ⇒ data/shadow_v22_logs/; sandbox ⇒ <base_dir>/shadow_v22_logs/."""
    root = data_dir if os.path.abspath(base_dir) == os.path.abspath(data_dir) else base_dir
    return os.path.join(root, LOG_SUBDIR, LOG_NAME)


def _picked(pick_log, asof):
    if not pick_log or not os.path.exists(pick_log):
        return set()
    p = pd.read_csv(pick_log, dtype=str)
    if not {"asof", "ticker", "picked"} <= set(p.columns):
        return set()
    p = p[(p["asof"] == str(asof)) & p["picked"].map(_true)]
    return set(p["ticker"])


def skeptic_verdict(ticker, asof, research_dir):
    """verdict r1 của DD gần nhất `dd_<MÃ>_<YYYYMMDD>/` có ngày ≤ asof và r1.json ĐÃ tồn tại lúc ghi; '' nếu không."""
    import json
    pre = f"dd_{ticker}_"
    try:
        names = os.listdir(research_dir)
    except OSError:
        return ""
    best = None
    for nm in names:
        ds = nm[len(pre):]
        if not nm.startswith(pre) or len(ds) != 8 or not ds.isdigit():
            continue
        try:
            d = dt.date(int(ds[:4]), int(ds[4:6]), int(ds[6:]))
        except ValueError:
            continue
        f = os.path.join(research_dir, nm, "skeptic", "r1.json")
        if d <= asof and os.path.exists(f) and (best is None or d > best[0]):
            best = (d, f)
    if best is None:
        return ""
    try:
        with open(best[1], encoding="utf-8") as fh:
            return str(json.load(fh).get("verdict") or "")
    except (OSError, ValueError):
        return ""


def _b(v):
    return "" if v is None else ("True" if v else "False")


def triage_rows(view, cands, asof, now, pick_log=None, research_dir=None):
    """Một dòng/(asof, ticker, lane) cho MỌI ứng viên funnel. `view` PHẢI là view PIT (pit_view(asof, …)).
    view None ⇒ shadow_stale=MISSING, trường shadow rỗng (read_latest None gộp thiếu file / hỏng / quá TTL P2 —
    ERRATA_20261204 (a): P2/BOTH không phát sinh). Mã vắng trong shadow ⇒ ABSENT (ERRATA (b))."""
    picked = _picked(pick_log, asof)
    stale_all = "MISSING" if view is None else None
    rows = []
    for _, c in cands[["ticker", "lane", "route"]].iterrows():
        t = c["ticker"]
        r = _row(view, t)
        rec = dict.fromkeys(TRIAGE_COLS, "")
        rec.update(asof=str(asof), ticker=t, lane=c["lane"], route="" if pd.isna(c["route"]) else c["route"],
                   picked_dd=_b(t in picked),
                   skeptic_verdict=skeptic_verdict(t, asof, research_dir) if research_dir else "",
                   fwd_12m_due=str(asof + dt.timedelta(days=FWD_12M_FALLBACK_DAYS)),
                   logged_at=now.astimezone(ICT).isoformat(timespec="seconds"))
        if view is None:
            rec["shadow_stale"] = stale_all
        elif r is None:   # ERRATA 2026-12-04 (b): mã vắng trong shadow ⇒ ABSENT (≠ NONE: scorer không xếp vào CLEAN)
            rec.update(shadow_asof=view["p2_asof"], shadow_stale="ABSENT")
        else:   # ERRATA (a): P2 luôn tươi khi view có (read_latest None nếu quá TTL P2) ⇒ chỉ còn NONE / ITF
            rec.update(shadow_asof=view["p2_asof"],
                       shadow_stale="NONE" if str(r.get("itf_badge_status")) == "OK" else "ITF")
        if r is not None:
            q = str(r.get("p2_quartile_route_ig") or "")
            sc = _num(r.get("potential_score"))
            dil = _num(r.get("Dilution_3Y"))
            rec.update(p2_q_route=q, p2_score="" if sc is None else repr(sc), out_of_ig=_b(q == "OUT_OF_IG"),
                       itf_arch=itf_label(view, t) or "", dilution_3y="" if dil is None else repr(dil),
                       crp=_b(crp(r)), insider_warn=_b(insider_warn(r)))
        rows.append(rec)
    return rows


def append_triage_log(path, rows):
    """Append-only, first-write-wins theo (asof, ticker, lane), dưới flock (LOCK_NB + retry ≤ LOCK_TIMEOUT_S, quá ⇒
    TimeoutError ⇒ caller fail-soft); MỘT lần os.write O_APPEND + fsync. → số dòng mới ghi."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    fd = os.open(path + ".lock", os.O_CREAT | os.O_RDWR, 0o644)
    try:
        t_end = time.monotonic() + LOCK_TIMEOUT_S
        while True:
            try:
                fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
                break
            except BlockingIOError:
                if time.monotonic() >= t_end:
                    raise TimeoutError(f"flock {path}.lock quá {LOCK_TIMEOUT_S:.0f}s — KHÔNG ghi") from None
                time.sleep(LOCK_RETRY_S)
        have = set()
        new_file = not os.path.exists(path) or os.path.getsize(path) == 0
        if not new_file:
            old = pd.read_csv(path, dtype=str, keep_default_na=False)
            if list(old.columns) != TRIAGE_COLS:
                raise ValueError(f"{path}: header lệch schema PREREG ({list(old.columns)[:5]}…) — KHÔNG ghi")
            have = set(zip(old["asof"], old["ticker"], old["lane"]))
        add, seen = [], set()
        for x in rows:
            k = (x["asof"], x["ticker"], x["lane"])
            if k in have or k in seen:
                continue
            seen.add(k)
            add.append(x)
        if not add:
            return 0
        buf = io.StringIO()
        pd.DataFrame(add, columns=TRIAGE_COLS).to_csv(buf, header=new_file, index=False)
        b = buf.getvalue().encode("utf-8")
        wfd = os.open(path, os.O_WRONLY | os.O_APPEND | os.O_CREAT, 0o644)
        try:
            if os.write(wfd, b) != len(b):
                raise OSError(f"ghi dở vào {path}")
            os.fsync(wfd)
        finally:
            os.close(wfd)
        return len(add)
    finally:
        os.close(fd)
