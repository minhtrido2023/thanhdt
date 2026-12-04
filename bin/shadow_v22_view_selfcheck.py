#!/usr/bin/env python3
"""Selfcheck 1B.2 + 1B.4 mục 2 — lớp hiển thị Shadow V2.2 (shadow_v22_view.py) trên Funnel/Picker/thesis_card_watch.

Sandbox hoàn toàn: shadow giả (csv+meta đúng hợp đồng read_latest) trong tempdir, funnel chạy trên rating giả của
discretionary_candidate_funnel_selfcheck; KHÔNG đọc/ghi data/ thật, KHÔNG gửi Telegram/Discord/bus.
Fixture = nhãn thật funnel 2026-12-03 (giá trị trích pillar2_live out_before asof 2026-11-25, L2 tươi):
AAA/LHG/BSR/TV2/VGS Q1 (COMPOUNDER/REALESTATE) · QTP POWER · HII/KSV/VGT RETAIL_LOTTERY_MANIP · OGC/ABI/HIO OUT_OF_IG.
Thêm PWQ giả (POWER + Q1, KHÔNG có route_diag_warn) ⇒ phải là POWER_NO_SIGNAL_HIST, không bao giờ Q1_WATCH.
Test thesis_card_watch (build/main/fail-open) nằm ở thesis_card_watch_selfcheck.py (dùng make_shadow của file này).

    python3 mike/bin/shadow_v22_view_selfcheck.py            # 1 lượt
    python3 mike/bin/shadow_v22_view_selfcheck.py --all-tz   # env -u TZ + Pacific/Kiritimati + America/New_York
"""
import contextlib
import datetime as dt
import fcntl
import hashlib
import io
import json
import os
import subprocess
import sys
import tempfile

os.environ.setdefault("MIKE_BOT_TEST_MODE", "1")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import pandas as pd  # noqa: E402

import discretionary_candidate_funnel_selfcheck as S  # noqa: E402 (rating giả + check + F đã sandbox)
F = S.F
sys.path.insert(0, HERE)  # F chèn mike/bin repo chính lên đầu sys.path ⇒ đặt lại thư mục này lên trước
import importlib  # noqa: E402
for _m in ("shadow_v22_view", "discretionary_dd_pick", "thesis_card_watch", "thesis_cards"):
    sys.modules.pop(_m, None)
SV = importlib.import_module("shadow_v22_view")
P = importlib.import_module("discretionary_dd_pick")
W = importlib.import_module("thesis_card_watch")
for _mod in (SV, P, W, F):
    assert os.path.dirname(os.path.abspath(_mod.__file__)) == HERE, f"nạp nhầm {_mod.__file__}"
R = SV._reader()
assert os.path.dirname(os.path.dirname(os.path.abspath(R.__file__))) == HERE, f"nạp nhầm {R.__file__}"

ICT = SV.ICT
check = S.check
N = S.N
PREREG_LOCK = "/home/trido/thanhdt/WorkingClaude/mike/agents/Taylor/research/shadow_v22_triage_eval_202612/prereg_lock.json"

# ticker, route, rating, in_universe, quartile, diag, itf_display, Dilution_3Y, potential_score
FIX = [
    ("AAA", "COMPOUNDER", 3, True, "Q1", "", "MACRO_CYCLICAL_BETA", 0.03, 30.412371),
    ("LHG", "REALESTATE", 3, True, "Q1", "", "MACRO_CYCLICAL_BETA", 0.0, 40.816327),
    ("BSR", "COMPOUNDER", 3, True, "Q1", "", "EVENT_TREND_DRIFT", 0.0, 34.536082),
    ("TV2", "COMPOUNDER", 3, True, "Q1", "", "EVENT_TREND_DRIFT", 0.0, 34.020619),
    ("VGS", "COMPOUNDER", 3, True, "Q1", "", "MACRO_CYCLICAL_BETA", 0.0, 44.329897),
    ("QTP", "POWER", 2, True, "NA_SMALL_ROUTE", "POWER_NO_SIGNAL_HIST", "THIN_STALE_NICHE", 0.0, 33.333333),
    ("HII", "COMPOUNDER", 3, True, "Q2", "", "RETAIL_LOTTERY_MANIP", 0.0, 47.938144),
    ("KSV", "COMPOUNDER", 3, True, "Q2", "", "RETAIL_LOTTERY_MANIP", 0.0, 65.979381),
    ("VGT", "COMPOUNDER", 3, True, "Q2", "", "RETAIL_LOTTERY_MANIP", 0.0, 64.948454),
    ("OGC", "REALESTATE", 3, False, "OUT_OF_IG", "", "THIN_STALE_NICHE", 0.0, 55.0),
    ("ABI", "INSURANCE", 1, False, "OUT_OF_IG", "", "THIN_STALE_NICHE", 0.0, 75.0),
    ("HIO", "POWER", 3, False, "OUT_OF_IG", "POWER_NO_SIGNAL_HIST", "THIN_STALE_NICHE", 1.0, 85.0),
    ("FPT", "COMPOUNDER", 2, True, "Q3", "", "INST_COMPOUNDER", 0.02074, 72.680412),
    ("NNC", "COMPOUNDER", 3, True, "Q4", "", "EVENT_TREND_DRIFT", 0.0, 88.659794),
    ("DRI", "CYCLICAL", 2, True, "NA_SMALL_ROUTE", "", "EVENT_TREND_DRIFT", 0.0, 83.333333),
    ("SIP", "REALESTATE", 2, True, "Q4", "", "INST_COMPOUNDER", 0.007, 91.836735),
    ("SSI", "SECURITIES", 2, True, "Q1", "", "INST_COMPOUNDER", 0.0, 10.0),   # Q1 giả trên route CHƯA kiểm định
    ("PWQ", "POWER", 3, True, "Q1", "", "EVENT_TREND_DRIFT", 0.0, 20.0),       # POWER + Q1, KHÔNG diag ⇒ POWER_NO_SIGNAL_HIST
    ("MBB", "BANK", 2, True, "SHADOW_ONLY_BANK", "", "INST_COMPOUNDER", 0.0, 60.0),
    ("PNJ", "COMPOUNDER", 2, True, "Q3", "", "INST_COMPOUNDER", 0.0, 60.0),
]
Q1_WATCH = {"AAA", "LHG", "BSR", "TV2", "VGS"}
RLM = {"HII", "KSV", "VGT"}
OIG = {"OGC", "ABI", "HIO"}


def make_shadow(d, today, p2_age=2, itf_age=1, l2_stale=False, crp=(), ins=(), ca_stale=False, bad_sha=False):
    """Shadow giả đúng hợp đồng read_latest; p2_asof = today − p2_age, itf_asof = today − itf_age (âm ⇒ tương lai)."""
    os.makedirs(d, exist_ok=True)
    p2a, itfa = str(today - dt.timedelta(days=p2_age)), str(today - dt.timedelta(days=itf_age))
    rows = []
    for t, route, rating, iu, q, diag, itf, dil, sc in FIX:
        r = dict.fromkeys(R.CONSUMER_COLS, float("nan"))
        flags = [x for x, on in (("INSIDER_SELL_WARNING", t in ins), ("CAPITAL_RAISE_PENDING", t in crp),
                                 ("L2_STALE", l2_stale), ("RAW_STALE_CA", ca_stale)) if on]
        r.update(ticker=t, asof=itfa, time=itfa, route=route, rating=rating, in_universe=iu, potential_score=sc,
                 p2_quartile_route_ig=q, route_diag_warn=diag, Dilution_3Y=dil, itf_archetype_display=itf,
                 itf_badge_status="OK", itf_l2_stale=l2_stale, CAPITAL_RAISE_PENDING=t in crp,
                 insider_sell_warning=t in ins, risk_flags_summary=";".join(flags), p2_asof=p2a)
        rows.append(r)
    b = pd.DataFrame(rows, columns=list(R.CONSUMER_COLS)).to_csv(index=False).encode()
    with open(os.path.join(d, R.LATEST_NAME), "wb") as f:
        f.write(b)
    meta = {"csv_sha256": "0" * 64 if bad_sha else hashlib.sha256(b).hexdigest(), "p2_asof": p2a,
            "itf_asof": itfa, "rows": len(rows), "itf_l2_stale": l2_stale,
            "raw_guard": {"insider_stale": False, "ca_stale": ca_stale}}
    with open(os.path.join(d, R.LATEST_NAME[:-4] + ".meta.json"), "w") as f:
        json.dump(meta, f)
    return d


def now_of(today):
    return dt.datetime.combine(today, dt.time(19, 35), tzinfo=ICT)


def test_labels(tmp):
    today = dt.date(2026, 12, 3)
    v = SV.load(now=now_of(today), out_dir=make_shadow(os.path.join(tmp, "fresh"), today))
    check(v is not None, "fixture L2 tươi ⇒ view có")
    if v is None:
        return
    lab = {t: SV.p2_label(v["df"].loc[t]) for t, *_ in FIX}
    check({t for t, x in lab.items() if x == "Q1_WATCH"} == Q1_WATCH, f"Q1_WATCH đúng 5 mã: {lab}")
    check(lab["QTP"] == "POWER_NO_SIGNAL_HIST", f"QTP = POWER_NO_SIGNAL_HIST: {lab['QTP']}")
    check(lab["PWQ"] == "POWER_NO_SIGNAL_HIST", f"POWER + Q1 (không diag) ⇒ POWER_NO_SIGNAL_HIST, KHÔNG Q1_WATCH: {lab['PWQ']}")
    check(SV.p2_label({"p2_quartile_route_ig": "Q1", "route": "POWER", "route_diag_warn": ""}) == "POWER_NO_SIGNAL_HIST",
          "p2_label dict POWER+Q1 ⇒ POWER_NO_SIGNAL_HIST")
    check(lab["SSI"] != "Q1_WATCH", f"Q1 trên route chưa kiểm định KHÔNG thành Q1_WATCH: {lab['SSI']}")
    check({t for t, x in lab.items() if x == "OUT_OF_IG"} == OIG, f"OUT_OF_IG = OGC/ABI/HIO: {lab}")
    check(lab["HIO"] == "OUT_OF_IG", "HIO (POWER ngoài IG) ⇒ OUT_OF_IG")
    check(lab["DRI"] == "NA_SMALL_ROUTE" and lab["MBB"] == "SHADOW_ONLY_BANK", f"nhãn khác giữ nguyên: {lab}")
    itf = {t: SV.itf_label(v, t) for t, *_ in FIX}
    check({t for t, x in itf.items() if x == "RETAIL_LOTTERY_MANIP"} == RLM, f"RLM = HII/KSV/VGT khi L2 tươi: {itf}")
    g = SV.summary_groups(v, [t for t, *_ in FIX])
    check(set(g.get("Q1_WATCH", [])) == Q1_WATCH and set(g.get("RETAIL_LOTTERY_MANIP", [])) == RLM
          and set(g.get("OUT_OF_IG", [])) == OIG and g.get("POWER_NO_SIGNAL_HIST") == ["PWQ", "QTP"], f"summary: {g}")
    check(SV.badge(v, "AAA") == " · V2.2: Q1_WATCH p2 30 · ITF MACRO_CYCLICAL_BETA · Dil3Y +3%",
          f"badge AAA: {SV.badge(v, 'AAA')!r}")
    check(SV.badge(v, "ZZZ") == "", "mã không có trong shadow ⇒ badge rỗng")
    check("tuổi 1 ngày" not in SV.banner(v) and "tuổi 2 ngày (TTL 35d)" in SV.banner(v) and "ITF OK" in SV.banner(v),
          f"banner tuổi: {SV.banner(v)}")
    # L2 stale ⇒ RLM ẩn, nhãn P2 còn
    v2 = SV.load(now=now_of(today), out_dir=make_shadow(os.path.join(tmp, "l2"), today, l2_stale=True))
    check(v2 is not None and all(SV.itf_label(v2, t) is None for t in RLM), "L2 stale ⇒ ẩn RLM")
    check(v2 is not None and {t for t, *_ in FIX if SV.p2_label(v2["df"].loc[t]) == "Q1_WATCH"} == Q1_WATCH,
          "L2 stale ⇒ Q1_WATCH vẫn hiện")
    check(v2 is not None and "ITF ẨN" in SV.banner(v2) and "RETAIL_LOTTERY_MANIP" not in SV.summary_line(
        v2, [t for t, *_ in FIX]), "banner/summary khi L2 stale")
    # ITF quá TTL (asof ITF 6 ngày) ⇒ ẩn ITF + insider
    v3 = SV.load(now=now_of(today), out_dir=make_shadow(os.path.join(tmp, "itfttl"), today, p2_age=6, itf_age=6,
                                                         ins=("PNJ",)))
    check(v3 is not None and SV.itf_label(v3, "HII") is None and SV.insider_warn(v3["df"].loc["PNJ"]) is None,
          "ITF quá TTL ⇒ ẩn ITF, insider = không biết")
    # P2 quá TTL / thiếu / sha lệch ⇒ None
    check(SV.load(now=now_of(today), out_dir=make_shadow(os.path.join(tmp, "p2ttl"), today, p2_age=36,
                                                         itf_age=1)) is None, "P2 quá 35 ngày ⇒ None")
    check(SV.load(now=now_of(today), out_dir=make_shadow(os.path.join(tmp, "p2ok35"), today, p2_age=35,
                                                         itf_age=1)) is not None, "P2 đúng 35 ngày ⇒ còn")
    check(SV.load(now=now_of(today), out_dir=os.path.join(tmp, "nope")) is None, "thiếu file ⇒ None")
    check(SV.load(now=now_of(today), out_dir=make_shadow(os.path.join(tmp, "sha"), today, bad_sha=True)) is None,
          "sha lệch ⇒ None")
    for fn in (SV.banner, lambda x: SV.badge(x, "AAA"), lambda x: SV.summary_line(x, ["AAA"])):
        check(fn(None) == "", "view None ⇒ chuỗi rỗng")
    # CA stale ⇒ crp không biết
    v4 = SV.load(now=now_of(today), out_dir=make_shadow(os.path.join(tmp, "ca"), today, ca_stale=True))
    check(v4 is not None and SV.crp(v4["df"].loc["AAA"]) is None, "RAW_STALE_CA ⇒ crp None (không phải False)")


def _cands(tickers):
    return pd.DataFrame([{"ticker": t, "lane": ln, "route": "COMPOUNDER"} for t in tickers for ln in ("A",)]
                        + [{"ticker": "AAA", "lane": "C", "route": "COMPOUNDER"}])


def test_triage_log(tmp):
    today = dt.date(2026, 12, 3)
    base = os.path.join(tmp, "tl")
    os.makedirs(os.path.join(base, "research", "dd_AAA_20261120", "skeptic"))
    os.makedirs(os.path.join(base, "research", "dd_AAA_20261204", "skeptic"))
    os.makedirs(os.path.join(base, "research", "dd_LHG_20261201"))          # chưa có r1.json ⇒ rỗng
    json.dump({"verdict": "REFUTED"}, open(os.path.join(base, "research", "dd_AAA_20261120", "skeptic", "r1.json"), "w"))
    json.dump({"verdict": "CONFIRMED"}, open(os.path.join(base, "research", "dd_AAA_20261204", "skeptic", "r1.json"), "w"))
    pd.DataFrame([{"asof": "2026-12-03", "ticker": "BSR", "picked": True},
                  {"asof": "2026-12-03", "ticker": "AAA", "picked": False},
                  {"asof": "2026-12-02", "ticker": "TV2", "picked": True}]).to_csv(P.pick_paths(base)["log"], index=False)
    make_shadow(os.path.join(tmp, "tlshadow"), today, crp=("LHG",))
    old_dir = F.SHADOW_V22_DIR
    F.SHADOW_V22_DIR, F.SHADOW_V22_DISPLAY = os.path.join(tmp, "tlshadow"), True
    try:
        cands = _cands([t for t, *_ in FIX] + ["ZZZ"])
        n1 = F.write_triage_log(cands, today, now_of(today), base)
        path = SV.log_path(base, F.DATA_DIR)
        check(path == os.path.join(base, "shadow_v22_logs", "triage_eval_log.csv"), f"sandbox log path: {path}")
        check(n1 == len(cands), f"ghi đủ {len(cands)} dòng: {n1}")
        lock = json.load(open(PREREG_LOCK))
        raw = open(path).read()
        check(raw.splitlines()[0].split(",") == lock["log_schemas"]["triage_eval_log.csv"] == SV.TRIAGE_COLS,
              f"header = schema PREREG khoá: {raw.splitlines()[0]}")
        lg = pd.read_csv(path, dtype=str, keep_default_na=False).set_index(["ticker", "lane"])
        a = lg.loc[("AAA", "A")]
        check(a["p2_q_route"] == "Q1" and a["shadow_stale"] == "NONE" and a["shadow_asof"] == "2026-12-01"
              and a["out_of_ig"] == "False" and a["itf_arch"] == "MACRO_CYCLICAL_BETA" and a["route"] == "COMPOUNDER"
              and float(a["p2_score"]) == 30.412371 and float(a["dilution_3y"]) == 0.03 and a["crp"] == "False"
              and a["insider_warn"] == "False" and a["fwd_12m_due"] == "2027-12-03"
              and a["logged_at"].startswith("2026-12-03T19:35:00+07:00"), f"dòng AAA: {a.to_dict()}")
        check(a["skeptic_verdict"] == "REFUTED", f"verdict PIT: DD 20/11 (≤asof) thắng DD 04/12 (>asof): {a['skeptic_verdict']}")
        check(lg.loc[("LHG", "A")]["skeptic_verdict"] == "" and lg.loc[("LHG", "A")]["crp"] == "True",
              "LHG: DD chưa có r1 ⇒ rỗng; crp True")
        check(lg.loc[("BSR", "A")]["picked_dd"] == "True" and lg.loc[("TV2", "A")]["picked_dd"] == "False"
              and lg.loc[("AAA", "A")]["picked_dd"] == "False", "picked_dd đúng (asof, ticker, picked=True)")
        check(lg.loc[("HII", "A")]["itf_arch"] == "RETAIL_LOTTERY_MANIP", "itf_arch qua itf_archetype_display")
        check(lg.loc[("OGC", "A")]["out_of_ig"] == "True", "OGC out_of_ig")
        z = lg.loc[("ZZZ", "A")]
        check(z["p2_q_route"] == "" and z["itf_arch"] == "" and z["crp"] == "" and z["shadow_stale"] == "ABSENT"
              and z["shadow_asof"] == "2026-12-01", f"mã vắng trong shadow ⇒ ABSENT (ERRATA b), trường rỗng: {z.to_dict()}")
        check(set(lg.drop(index=("ZZZ", "A"))["shadow_stale"]) == {"NONE"}, "mã có trong shadow + ITF OK ⇒ NONE")
        check(("AAA", "C") in lg.index, "mã 2 làn ⇒ 2 dòng")
        # chạy lại cùng asof ⇒ 0 dòng mới; first-write-wins dù shadow đổi
        F.SHADOW_V22_DIR = make_shadow(os.path.join(tmp, "tlshadow2"), today, crp=("AAA",))
        n2 = F.write_triage_log(cands, today, now_of(today) + dt.timedelta(hours=1), base)
        check(n2 == 0 and open(path).read() == raw, f"idempotent + first-write-wins: n2={n2}")
        # view None ⇒ MISSING
        F.SHADOW_V22_DIR = os.path.join(tmp, "nope")
        d2 = today + dt.timedelta(days=1)
        n3 = F.write_triage_log(cands, d2, now_of(d2), base)
        lg2 = pd.read_csv(path, dtype=str, keep_default_na=False)
        m = lg2[lg2["asof"] == str(d2)]
        check(n3 == len(cands) and (m["shadow_stale"] == "MISSING").all() and (m["p2_q_route"] == "").all()
              and (m["shadow_asof"] == "").all(), "shadow thiếu ⇒ MISSING, trường shadow rỗng")
        # L2 stale ⇒ ITF, itf_arch rỗng
        F.SHADOW_V22_DIR = make_shadow(os.path.join(tmp, "tlshadow3"), today, l2_stale=True)
        d3 = today + dt.timedelta(days=2)
        F.write_triage_log(cands, d3, now_of(today), base)
        m = pd.read_csv(path, dtype=str, keep_default_na=False)
        m = m[(m["asof"] == str(d3)) & (m["ticker"] != "ZZZ")]
        check(len(m) == len(cands) - 1 and (m["shadow_stale"] == "ITF").all() and (m["itf_arch"] == "").all()
              and (m["p2_q_route"] != "").all(), f"L2 stale ⇒ shadow_stale=ITF, P2 còn (n={len(m)})")
        # header hỏng ⇒ fail-soft (None, không exception, file không đổi)
        bad = os.path.join(tmp, "bad")
        os.makedirs(os.path.join(bad, "shadow_v22_logs"))
        with open(SV.log_path(bad, F.DATA_DIR), "w") as f:
            f.write("x,y\n1,2\n")
        r = F.write_triage_log(cands, today, now_of(today), bad)
        check(r is None and open(SV.log_path(bad, F.DATA_DIR)).read() == "x,y\n1,2\n", "header lệch ⇒ fail-soft")
        check(F.write_triage_log(None, today, now_of(today), base) is None, "lỗi bất kỳ ⇒ None, không nổ")
    finally:
        F.SHADOW_V22_DIR, F.SHADOW_V22_DISPLAY = old_dir, False


def _run_funnel(tmp, tag, display, shadow_dir):
    root = os.path.join(tmp, f"run_{tag}")       # cùng tên file con ⇒ chuẩn hoá đường dẫn bằng root
    base = os.path.join(root, "data")
    os.makedirs(base)
    rcsv = os.path.join(root, "rating.csv")
    fcsv = os.path.join(root, "forensic.csv")
    fin = os.path.join(root, "fin.parquet")
    S.write_forensic(fcsv)
    df = S.rating_df()
    # đổi 3 mã thành mã fixture để badge có chỗ hiện
    df.loc[df["ticker"] == "BAN", "ticker"] = "VGS"
    df.to_csv(rcsv, index=False)
    S.write_fin(fin, S.flat_fin(df["ticker"].tolist()))
    S.set_mtime_ict(rcsv, 2026, 12, 3, 19, 25)
    now = dt.datetime(2026, 12, 3, 19, 35, tzinfo=ICT)
    F.SHADOW_V22_DISPLAY, F.SHADOW_V22_DIR = display, shadow_dir
    try:
        res = F.run_daily(rcsv, base, True, now, fcsv, S.INSIDER, fin_parquet=fin)
        files = {}
        for k in ("state", "log", "result"):
            with open(F.daily_paths(base)[k], "rb") as f:
                files[k] = f.read()
        blk = F.format_topic_block(res, dt.date(2026, 12, 4), pick_base_dir=base,
                                   shadow=F._shadow_view(now) if display else None)
        rep = F.format_run_report(res, shadow=F._shadow_view(now) if display else None)
        pb = F.print_block(dt.date(2026, 12, 4), F.daily_paths(base)["result"],
                           dd_zone_path=os.path.join(tmp, "nozone.json"))
    finally:
        F.SHADOW_V22_DISPLAY, F.SHADOW_V22_DIR = False, None
    return res, files, blk, rep, pb, root


def _norm(b, base):
    return b.replace(base.encode() if isinstance(b, bytes) else base, b"" if isinstance(b, bytes) else "")


def test_funnel_noop_and_display(tmp):
    today = dt.date(2026, 12, 3)
    sdir = make_shadow(os.path.join(tmp, "fx"), today)
    off = _run_funnel(tmp, "off", False, None)
    miss = _run_funnel(tmp, "miss", True, os.path.join(tmp, "nope"))
    ttl = _run_funnel(tmp, "ttl", True, make_shadow(os.path.join(tmp, "fxttl"), today, p2_age=40))
    on = _run_funnel(tmp, "on", True, sdir)
    for name, x in (("miss", miss), ("ttl", ttl)):
        same = all(_norm(x[1][k], x[5]) == _norm(off[1][k], off[5]) for k in x[1])
        check(same, f"no-op {name}: state/log/result funnel y hệt bản tắt")
        check(x[2].replace(x[5], "") == off[2].replace(off[5], "") and x[3].replace(x[5], "") == off[3].replace(off[5], ""),
              f"no-op {name}: khối topic + run report y hệt")
        check(x[4].replace(x[5], "") == off[4].replace(off[5], ""), f"no-op {name}: print_block y hệt")
        check(os.path.exists(SV.log_path(os.path.join(x[5], "data"), F.DATA_DIR)), f"{name}: vẫn ghi log triage (MISSING)")
    check(not os.path.exists(SV.log_path(os.path.join(off[5], "data"), F.DATA_DIR)), "tắt cờ ⇒ không ghi log triage")
    # bật + shadow có: state/log/result funnel KHÔNG đổi 1 byte (chống rò nhãn vào output/planner)
    check(all(_norm(on[1][k], on[5]) == _norm(off[1][k], off[5]) for k in on[1]),
          "shadow có: state/log/result funnel y hệt (0 trường shadow trong result)")
    rj = on[1]["result"].decode()
    check(not any(tok in rj for tok in ("p2_", "ITF_", "Q1_WATCH", "shadow_v22", "V2.2")),
          "result JSON 0 token shadow")
    check([c["ticker"] for c in on[0]["candidates"]] == [c["ticker"] for c in off[0]["candidates"]],
          "danh sách ứng viên y hệt")
    check("Shadow V2.2 — MÔ TẢ" in on[2] and "Q1_WATCH: AAA, VGS" in on[2], f"khối topic có banner + summary:\n{on[2]}")
    check("Shadow V2.2 — MÔ TẢ" in on[3] and "VGS" in on[3] and "· V2.2: Q1_WATCH p2 44" in on[3],
          "run report có badge VGS")
    stripped = "\n".join(ln for ln in on[2].splitlines() if not ln.startswith(("ℹ️ Shadow V2.2", "Shadow V2.2 trên")))
    check(stripped.replace(on[5], "") == off[2].replace(off[5], ""),
          "khối topic: bỏ 2 dòng shadow ⇒ y hệt (chỉ THÊM, không sửa dòng cũ)")
    lg = pd.read_csv(SV.log_path(os.path.join(on[5], "data"), F.DATA_DIR), dtype=str, keep_default_na=False)
    check(len(lg) == len(on[0]["candidates"]) and set(lg["lane"]) <= {"A", "B", "C"}, f"log 1 dòng/ứng viên: {len(lg)}")
    check(lg.loc[lg["ticker"] == "VGS", "p2_q_route"].eq("Q1").all(), "log VGS Q1")
    # dry-run ⇒ không ghi log
    base = os.path.join(tmp, "dry")
    os.makedirs(base)
    F.SHADOW_V22_DISPLAY, F.SHADOW_V22_DIR = True, sdir
    try:
        r_on = os.path.join(tmp, "run_on")
        F.run_daily(os.path.join(r_on, "rating.csv"), base, False, dt.datetime(2026, 12, 3, 19, 35, tzinfo=ICT),
                    os.path.join(r_on, "forensic.csv"), S.INSIDER, fin_parquet=os.path.join(r_on, "fin.parquet"))
    finally:
        F.SHADOW_V22_DISPLAY, F.SHADOW_V22_DIR = False, None
    check(not os.path.exists(SV.log_path(base, F.DATA_DIR)), "dry-run ⇒ không ghi log triage")
    check("Shadow V2.2 — MÔ TẢ" in on[4] and "Q1_WATCH: AAA, VGS" in on[4] and "Shadow V2.2 —" not in off[4],
          "print_block (topic sáng 08:00): shadow có ⇒ banner + summary")
    return on[0]


def test_picker(tmp):
    import inspect
    today = dt.date(2026, 12, 3)
    v = SV.load(now=now_of(today), out_dir=make_shadow(os.path.join(tmp, "pk"), today))
    pick = {"picked": {"ticker": "VGS", "score": 0.8, "V": 0.9, "E": 0.7, "R": 0.33, "mos": 0.3, "rating": 3,
                       "escalate_full": "True", "labels": "x", "release_date": "", "g_yoy": None},
            "warnings": [], "reason": "điểm cao nhất pool"}
    base = os.path.join(tmp, "pkb")
    os.makedirs(base)
    old = P.topic_line(pick, today, base_dir=base)
    check(P.topic_line(pick, today, base_dir=base, shadow=None) == old, "picker shadow=None ⇒ y hệt")
    new = P.topic_line(pick, today, base_dir=base, shadow=v)
    check("V2.2: Q1_WATCH p2 44" in new and new.replace(SV.badge(v, "VGS"), "", 1) == old,
          f"picker chỉ THÊM badge cạnh mã:\n{new}")
    for fn in (P.score_pool, P._run_pick, P.run_pick, P.pick_allowed):
        src = inspect.getsource(fn)
        check("shadow" not in src and "p2_" not in src, f"{fn.__name__}: không đọc shadow (score/thứ tự 0 đổi)")
    check((P.W_V, P.W_E, P.W_R) == (0.50, 0.30, 0.20) and P.R_SCORE == {1: 1.0, 2: 0.67, 3: 0.33},
          "W_V/W_E/W_R/R_SCORE nguyên PREREG")


def _setup(tmp, tag, mtime=(2026, 12, 3, 19, 25), head=None):
    """Sandbox funnel: rating giả (BAN→VGS), forensic, fin. → (rcsv, base, fcsv, fin)."""
    root = os.path.join(tmp, f"e2e_{tag}")
    base = os.path.join(root, "data")
    os.makedirs(base)
    rcsv, fcsv, fin = (os.path.join(root, x) for x in ("rating.csv", "forensic.csv", "fin.parquet"))
    S.write_forensic(fcsv)
    df = S.rating_df()
    df.loc[df["ticker"] == "BAN", "ticker"] = "VGS"
    (df.head(head) if head else df).to_csv(rcsv, index=False)
    S.write_fin(fin, S.flat_fin(df["ticker"].tolist()))
    S.set_mtime_ict(rcsv, *mtime)
    return rcsv, base, fcsv, fin


def _dd(base, ticker, ymd, verdict):
    d = os.path.join(base, "research", f"dd_{ticker}_{ymd}", "skeptic")
    os.makedirs(d)
    with open(os.path.join(d, "r1.json"), "w") as f:
        json.dump({"verdict": verdict}, f)


def test_lookahead_e2e(tmp):
    """PREREG §5.1 qua run_daily: rating mtime 01/12 < ngày chạy 04/12 ⇒ asof = 01/12 ≠ now.date()."""
    asof, now = dt.date(2026, 12, 1), dt.datetime(2026, 12, 4, 19, 35, tzinfo=ICT)
    run_day = now.date()
    cases = (("ahead_both", dict(p2_age=0, itf_age=0)),          # p2_asof = itf_asof = 04/12 > asof
             ("ahead_itf", dict(p2_age=5, itf_age=2)),           # p2 29/11 ≤ asof nhưng itf 02/12 > asof
             ("ahead_p2", dict(p2_age=1, itf_age=1)))            # 03/12 cả hai
    for tag, kw in cases:
        rcsv, base, fcsv, fin = _setup(tmp, tag, mtime=(2026, 12, 1, 19, 25))
        F.SHADOW_V22_DISPLAY, F.SHADOW_V22_DIR = True, make_shadow(os.path.join(tmp, f"sh_{tag}"), run_day, **kw)
        err = io.StringIO()
        try:
            with contextlib.redirect_stderr(err):
                res = F.run_daily(rcsv, base, True, now, fcsv, S.INSIDER, fin_parquet=fin)
        finally:
            F.SHADOW_V22_DISPLAY, F.SHADOW_V22_DIR = False, None
        lp = SV.log_path(base, F.DATA_DIR)
        n = len(pd.read_csv(lp, dtype=str)) if os.path.exists(lp) else 0
        check(res["state_ok"] and res["asof"] == str(asof) and n == 0,
              f"{tag}: shadow mới hơn asof ⇒ 0 dòng log (n={n}, asof={res['asof']})")
        check("shadow mới hơn asof" in err.getvalue() and "MISSING" not in (open(lp).read() if os.path.exists(lp) else ""),
              f"{tag}: in stderr, KHÔNG ghi MISSING")
    # shadow ≤ asof (p2 29/11, itf 30/11) ⇒ ghi; mọi cột PIT ghim theo ASOF, không theo now
    rcsv, base, fcsv, fin = _setup(tmp, "pit", mtime=(2026, 12, 1, 19, 25))
    _dd(base, "VGS", "20261125", "REFUTED")
    _dd(base, "VGS", "20261203", "CONFIRMED")          # > asof, ≤ now ⇒ KHÔNG được dùng
    F.SHADOW_V22_DISPLAY, F.SHADOW_V22_DIR = True, make_shadow(os.path.join(tmp, "sh_pit"), run_day, p2_age=5, itf_age=4)
    try:
        res = F.run_daily(rcsv, base, True, now, fcsv, S.INSIDER, fin_parquet=fin)
    finally:
        F.SHADOW_V22_DISPLAY, F.SHADOW_V22_DIR = False, None
    lg = pd.read_csv(SV.log_path(base, F.DATA_DIR), dtype=str, keep_default_na=False)
    check(len(lg) == len(res["candidates"]) > 0, f"shadow ≤ asof ⇒ ghi 1 dòng/ứng viên ({len(lg)})")
    check(set(lg["asof"]) == {"2026-12-01"}, f"cột asof = asof funnel, không phải now.date(): {set(lg['asof'])}")
    check(set(lg["fwd_12m_due"]) == {"2027-12-01"}, f"fwd_12m_due = asof + 365: {set(lg['fwd_12m_due'])}")
    check(set(lg["shadow_asof"]) == {"2026-11-29"}, f"shadow_asof = p2_asof thật: {set(lg['shadow_asof'])}")
    check(lg["logged_at"].str.startswith("2026-12-04T19:35:00+07:00").all(), "logged_at = giờ chạy thật")
    v = lg[lg["ticker"] == "VGS"]
    check(len(v) > 0 and (v["skeptic_verdict"] == "REFUTED").all() and (v["p2_q_route"] == "Q1").all(),
          f"VGS: verdict PIT theo asof (DD 25/11 thắng DD 03/12 > asof): {v['skeptic_verdict'].tolist()}")
    # rerun cùng asof với shadow đã tươi hơn asof ⇒ 0 dòng mới, file không đổi
    raw = open(SV.log_path(base, F.DATA_DIR)).read()
    F.SHADOW_V22_DISPLAY, F.SHADOW_V22_DIR = True, F.SHADOW_V22_DIR or os.path.join(tmp, "sh_ahead_both")
    try:
        with contextlib.redirect_stderr(io.StringIO()):
            F.run_daily(rcsv, base, True, now, fcsv, S.INSIDER, fin_parquet=fin)
    finally:
        F.SHADOW_V22_DISPLAY, F.SHADOW_V22_DIR = False, None
    check(open(SV.log_path(base, F.DATA_DIR)).read() == raw, "chạy lại ⇒ log không đổi")
    # pit_view trực tiếp: 3 trạng thái
    d_ok = make_shadow(os.path.join(tmp, "pv_ok"), asof, p2_age=1, itf_age=0)
    d_ah = make_shadow(os.path.join(tmp, "pv_ah"), run_day, p2_age=0, itf_age=0)
    check(SV.pit_view(asof, now, d_ok)[1] == "OK" and SV.pit_view(asof, now, d_ah)[1] == "AHEAD"
          and SV.pit_view(asof, now, os.path.join(tmp, "nope"))[1] == "MISSING", "pit_view OK/AHEAD/MISSING")


def test_state_not_ok(tmp):
    """state_ok=False (sanity fail) ⇒ KHÔNG ghi log triage (dù shadow tươi)."""
    rcsv, base, fcsv, fin = _setup(tmp, "insane", head=3)
    F.SHADOW_V22_DISPLAY, F.SHADOW_V22_DIR = True, make_shadow(os.path.join(tmp, "sh_insane"), dt.date(2026, 12, 3))
    try:
        res = F.run_daily(rcsv, base, True, dt.datetime(2026, 12, 3, 19, 35, tzinfo=ICT), fcsv, S.INSIDER,
                          fin_parquet=fin)
    finally:
        F.SHADOW_V22_DISPLAY, F.SHADOW_V22_DIR = False, None
    check(not res["state_ok"] and not os.path.exists(SV.log_path(base, F.DATA_DIR)), "state_ok=False ⇒ không ghi log")


def test_bus_and_lock(tmp):
    today = dt.date(2026, 12, 3)
    cands = _cands(["AAA", "VGS"])
    # (a) fail-soft ⇒ phát bus `error` qua TRIAGE_BUS_CMD (stub) khi _triage_bus_enabled
    stub, rec = os.path.join(tmp, "bus_stub.sh"), os.path.join(tmp, "bus_rec.txt")
    with open(stub, "w") as f:
        f.write(f'#!/bin/bash\nprintf "%s|" "$@" >> {rec}\necho >> {rec}\n')
    os.chmod(stub, 0o755)
    bad = os.path.join(tmp, "busbad")
    os.makedirs(os.path.join(bad, "shadow_v22_logs"))
    with open(SV.log_path(bad, F.DATA_DIR), "w") as f:
        f.write("x,y\n1,2\n")
    o_en, o_cmd = F._triage_bus_enabled, F.TRIAGE_BUS_CMD
    F._triage_bus_enabled, F.TRIAGE_BUS_CMD = (lambda b: True), stub
    F.SHADOW_V22_DISPLAY, F.SHADOW_V22_DIR = True, make_shadow(os.path.join(tmp, "sh_bus"), today)
    try:
        with contextlib.redirect_stderr(io.StringIO()):
            r = F.write_triage_log(cands, today, now_of(today), bad)
    finally:
        F._triage_bus_enabled, F.TRIAGE_BUS_CMD = o_en, o_cmd
    got = open(rec).read() if os.path.exists(rec) else ""
    check(r is None and got.startswith("Taylor|error|shadow-v22-triage-log|") and "header lệch" in got,
          f"lỗi log ⇒ bus error qua append_event (stub): {got[:120]!r}")
    # rc≠0 của append_event ⇒ in stderr (không nuốt)
    fail_stub = os.path.join(tmp, "bus_fail.sh")
    with open(fail_stub, "w") as f:
        f.write("#!/bin/bash\necho boom >&2\nexit 3\n")
    os.chmod(fail_stub, 0o755)
    F.TRIAGE_BUS_CMD = fail_stub
    err = io.StringIO()
    try:
        with contextlib.redirect_stderr(err):
            rc = F._triage_bus_error("x")
    finally:
        F.TRIAGE_BUS_CMD = o_cmd
    check(rc == 3 and "rc=3" in err.getvalue() and "boom" in err.getvalue(), "append_event rc≠0 ⇒ stderr")
    check(not F._triage_bus_enabled(F.DATA_DIR) and not F._triage_bus_enabled(bad),
          "test-mode / sandbox ⇒ KHÔNG phát bus thật")
    old_env = os.environ.pop("MIKE_BOT_TEST_MODE", None)
    try:
        check(not F._triage_bus_enabled(bad), "sandbox base ⇒ không bus dù tắt test-mode")
    finally:
        if old_env is not None:
            os.environ["MIKE_BOT_TEST_MODE"] = old_env
    # (b) flock có chặn: lock đang bị giữ ⇒ TimeoutError trong ~LOCK_TIMEOUT_S ⇒ write_triage_log fail-soft None
    base = os.path.join(tmp, "lockb")
    path = SV.log_path(base, F.DATA_DIR)
    os.makedirs(os.path.dirname(path))
    hold = os.open(path + ".lock", os.O_CREAT | os.O_RDWR, 0o644)
    fcntl.flock(hold, fcntl.LOCK_EX)
    o_to = SV.LOCK_TIMEOUT_S
    SV.LOCK_TIMEOUT_S = 0.6
    import time as _t
    t0 = _t.monotonic()
    try:
        try:
            SV.append_triage_log(path, [dict.fromkeys(SV.TRIAGE_COLS, "x")])
            timed_out = False
        except TimeoutError:
            timed_out = True
        el = _t.monotonic() - t0
        with contextlib.redirect_stderr(io.StringIO()):
            r2 = F.write_triage_log(cands, today, now_of(today), base)
        check(timed_out and 0.5 <= el < 3 and r2 is None and not os.path.exists(path),
              f"lock bị giữ ⇒ TimeoutError sau {el:.2f}s, fail-soft, không ghi")
    finally:
        SV.LOCK_TIMEOUT_S = o_to
        fcntl.flock(hold, fcntl.LOCK_UN)
        os.close(hold)
    with contextlib.redirect_stderr(io.StringIO()):
        r3 = F.write_triage_log(cands, today, now_of(today), base)
    F.SHADOW_V22_DISPLAY, F.SHADOW_V22_DIR = False, None
    check(r3 == len(cands), f"nhả lock ⇒ ghi bình thường ({r3})")


def test_main_display(tmp, res_on):
    """F.main() run report: shadow có ⇒ banner + badge; shadow thiếu ⇒ y hệt format_run_report(result)."""
    real_today = dt.datetime.now(ICT).date()
    sdir = make_shadow(os.path.join(tmp, "sh_main"), real_today)       # main dùng giờ THẬT (_shadow_view())
    o_rd = F.run_daily
    F.run_daily = lambda **kw: res_on
    outs = {}
    try:
        for tag, d in (("on", sdir), ("miss", os.path.join(tmp, "nope"))):
            F.SHADOW_V22_DISPLAY, F.SHADOW_V22_DIR = True, d
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                rc = F.main(["--dry-run"])
            outs[tag] = (rc, buf.getvalue())
    finally:
        F.run_daily = o_rd
        F.SHADOW_V22_DISPLAY, F.SHADOW_V22_DIR = False, None
    check(outs["on"][0] == 0 and "Shadow V2.2 — MÔ TẢ" in outs["on"][1] and "· V2.2: Q1_WATCH p2 44" in outs["on"][1],
          "main() run report: shadow có ⇒ banner + badge VGS")
    check(outs["miss"][1] == F.format_run_report(res_on) + "\n", "main() shadow thiếu ⇒ y hệt bản không shadow")


def _consts(node):
    """Mảnh chuỗi hằng trong cây con (gộp nối chuỗi/f-string/join) ⇒ 1 chuỗi để dò 'shadow_latest'."""
    import ast
    return "".join(n.value for n in ast.walk(node) if isinstance(n, ast.Constant) and isinstance(n.value, str))


def static_violations(src):
    """AST: (1) mọi tham chiếu LATEST_NAME; (2) chuỗi hằng (kể cả nối 'a' + 'b', f-string, join) chứa 'shadow_latest'
    ngoài docstring; (3) lời gọi read_csv/open/read_bytes/read_text/read_parquet/Path có đối số dính (1)/(2)."""
    import ast
    tree = ast.parse(src)
    docs = {id(n.body[0].value) for n in ast.walk(tree)
            if isinstance(n, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))
            and n.body and isinstance(n.body[0], ast.Expr) and isinstance(n.body[0].value, ast.Constant)}
    bad = []
    for n in ast.walk(tree):
        if (isinstance(n, ast.Name) and n.id == "LATEST_NAME") or (isinstance(n, ast.Attribute) and n.attr == "LATEST_NAME"):
            bad.append(f"L{n.lineno}: tham chiếu LATEST_NAME")
        if isinstance(n, (ast.BinOp, ast.JoinedStr, ast.Call, ast.Constant)) and id(n) not in docs:
            if isinstance(n, ast.Constant) and not isinstance(n.value, str):
                continue
            if "shadow_latest" in _consts(n).replace("\n", "") and not (
                    isinstance(n, ast.Call) and any(id(x) in docs for x in ast.walk(n))):
                bad.append(f"L{n.lineno}: chuỗi chứa 'shadow_latest'")
        if isinstance(n, ast.Call):
            fn = n.func.attr if isinstance(n.func, ast.Attribute) else getattr(n.func, "id", "")
            if fn in ("read_csv", "open", "read_bytes", "read_text", "read_parquet", "Path"):
                for a in list(n.args) + [k.value for k in n.keywords]:
                    s_ = _consts(a)
                    names = {x.id for x in ast.walk(a) if isinstance(x, ast.Name)} | {
                        x.attr for x in ast.walk(a) if isinstance(x, ast.Attribute)}
                    if "shadow_latest" in s_ or "LATEST_NAME" in names or ("shadow" in s_ and "latest" in s_):
                        bad.append(f"L{n.lineno}: {fn}() trên file shadow latest")
    return sorted(set(bad))


def test_static():
    import ast
    files = ("shadow_v22_view.py", "discretionary_candidate_funnel.py", "discretionary_dd_pick.py", "thesis_card_watch.py")
    for f in files:
        v = static_violations(open(os.path.join(HERE, f), encoding="utf-8").read())
        check(not v, f"AST {f}: không đọc thẳng shadow latest {v[:3]}")
    # detector tự kiểm: các dạng lách phải bị bắt
    for snip in ('pd.read_csv(os.path.join(d, R.LATEST_NAME))', 'x = "pillar2_v22_shadow" + "_latest.csv"',
                 'open(f"{d}/pillar2_v22_" "shadow_latest.csv")', 'p = "_".join(["pillar2_v22", "shadow_latest.csv"])',
                 'pd.read_csv(os.path.join(d, "pillar2_v22_shadow", "_latest.csv"))', 'Path(d, "shadow" + "_" + "latest")'):
        check(static_violations(snip), f"detector bắt dạng lách: {snip}")
    check(not static_violations('R.read_latest(now=n)\nR.itf_archetype_display("A", latest=x)'), "detector: đường hợp lệ sạch")
    tree = ast.parse(open(os.path.join(HERE, "shadow_v22_view.py"), encoding="utf-8").read())
    names = {n.attr for n in ast.walk(tree) if isinstance(n, ast.Attribute)} | {
        n.id for n in ast.walk(tree) if isinstance(n, ast.Name)}
    docs = {id(n.body[0].value) for n in ast.walk(tree) if isinstance(n, (ast.Module, ast.FunctionDef))
            and n.body and isinstance(n.body[0], ast.Expr) and isinstance(n.body[0].value, ast.Constant)}
    strs = [n.value for n in ast.walk(tree) if isinstance(n, ast.Constant) and isinstance(n.value, str)
            and id(n) not in docs]
    check({"read_latest", "itf_archetype_display"} <= names, "đường đọc = read_latest + itf_archetype_display")
    check(not any("golive_v23_status" in x or "trading_rules" in x for x in strs), "không chạm golive/trading_rules")
    fsrc = open(os.path.join(HERE, "discretionary_candidate_funnel.py"), encoding="utf-8").read()
    check("\nSHADOW_V22_DISPLAY = True" in fsrc, "rollback 1 dòng: SHADOW_V22_DISPLAY = True mặc định")


def run_once():
    with tempfile.TemporaryDirectory() as tmp:
        F.SHADOW_V22_DISPLAY = False
        test_static()
        test_labels(tmp)
        test_triage_log(tmp)
        res_on = test_funnel_noop_and_display(tmp)
        test_main_display(tmp, res_on)
        test_lookahead_e2e(tmp)
        test_state_not_ok(tmp)
        test_bus_and_lock(tmp)
        test_picker(tmp)
    print(f"shadow_v22_view_selfcheck TZ={os.environ.get('TZ', '<unset>')}: {N['ok']} PASS, {N['fail']} FAIL")
    return 1 if N["fail"] else 0


def main():
    if "--all-tz" in sys.argv:
        rc = 0
        for env_tz in (None, "Pacific/Kiritimati", "America/New_York"):
            env = {k: v for k, v in os.environ.items() if k != "TZ"}
            if env_tz:
                env["TZ"] = env_tz
            rc |= subprocess.run([sys.executable, os.path.abspath(__file__)], env=env).returncode
        return rc
    return run_once()


if __name__ == "__main__":
    sys.exit(main())
