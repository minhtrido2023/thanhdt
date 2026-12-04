#!/usr/bin/env python3
"""Mutation test cho 1B.2/1B.4.2 (shadow_v22_view + funnel/picker/thesis). Mỗi mutant: sửa 1 chỗ tại chỗ → chạy
shadow_v22_view_selfcheck.py VÀ thesis_card_watch_selfcheck.py → bị giết khi một trong hai rc≠0 (hoặc treo quá
MUT_TIMEOUT_S) → khôi phục bytes gốc (kiểm sha). In JSON {killed, total, survivors}.
Danh sách: 24 mutant r1 + AR1–AR14 (arch-review r1, dựng lại theo mô tả trong ar_1b2_r1.out.txt; thêm AR3s chỉ check
tĩnh giết được) + N1–N11 (code vòng 2).
    python3 mike/bin/shadow_v22_view_mutation.py [--tz Pacific/Kiritimati]   (mặc định env -u TZ)"""
import hashlib
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SV, FN, PK, TW = "shadow_v22_view.py", "discretionary_candidate_funnel.py", "discretionary_dd_pick.py", "thesis_card_watch.py"
RS = os.path.join("pillar2_live", "run_shadow_v22.py")
SELFCHECKS = ("shadow_v22_view_selfcheck.py", "thesis_card_watch_selfcheck.py")
MUT_TIMEOUT_S = 90

AR4_FROM = (
    '    if str(r.get("route_diag_warn") or "") == "POWER_NO_SIGNAL_HIST" or str(r.get("route")) == "POWER":\n'
    '        return "POWER_NO_SIGNAL_HIST"\n'
    '    if q == "Q1":\n'
    '        return "Q1_WATCH" if str(r.get("route")) in VALIDATED_ROUTES else "Q1_ROUTE_CHUA_KIEM_DINH"\n')
AR4_TO = (
    '    if q == "Q1":\n'
    '        return "Q1_WATCH" if str(r.get("route")) in VALIDATED_ROUTES + ("POWER",) else "Q1_ROUTE_CHUA_KIEM_DINH"\n'
    '    if str(r.get("route_diag_warn") or "") == "POWER_NO_SIGNAL_HIST" or str(r.get("route")) == "POWER":\n'
    '        return "POWER_NO_SIGNAL_HIST"\n')

MUTANTS = [
    # ---- 24 mutant vòng 1
    ("route chưa kiểm định thành Q1_WATCH", SV, 'VALIDATED_ROUTES = ("COMPOUNDER", "REALESTATE")',
     'VALIDATED_ROUTES = ("COMPOUNDER", "REALESTATE", "SECURITIES")'),
    ("bỏ nhánh POWER", SV, 'if str(r.get("route_diag_warn") or "") == "POWER_NO_SIGNAL_HIST" or str(r.get("route")) == "POWER":',
     'if False:'),
    ("bỏ ưu tiên OUT_OF_IG", SV, '    if q == "OUT_OF_IG":\n        return "OUT_OF_IG"', '    if False:\n        return "OUT_OF_IG"'),
    ("ITF đọc thô, bỏ itf_archetype_display", SV, 'return view["R"].itf_archetype_display(ticker, latest=view["flat"])',
     'return view["df"].loc[ticker, "itf_archetype_display"] if ticker in view["df"].index else None'),
    ("crp bỏ RAW_STALE_CA", SV, 'return None if "RAW_STALE_CA" in _flags(r) else', 'return'),
    ("insider bỏ TTL", SV, 'if str(r.get("itf_badge_status")) == "HIDDEN_ITF_TTL" or _flags(r) & {"RAW_STALE_INSIDER", "ITF_TTL_STALE"}:',
     'if False:'),
    ("bỏ first-write-wins", SV, "if k in have or k in seen:", "if k in seen:"),
    ("đảo cột schema", SV, '"asof", "ticker", "lane", "route",', '"asof", "ticker", "route", "lane",'),
    ("verdict không PIT", SV, "if d <= asof and os.path.exists(f)", "if os.path.exists(f)"),
    ("picked bỏ lọc asof", SV, 'p = p[(p["asof"] == str(asof)) & p["picked"].map(_true)]', 'p = p[p["picked"].map(_true)]'),
    ("MISSING thành NONE", SV, 'stale_all = "MISSING" if view is None else None', 'stale_all = "NONE" if view is None else None'),
    ("fwd_12m sai ngày", SV, "FWD_12M_FALLBACK_DAYS = 365", "FWD_12M_FALLBACK_DAYS = 364"),
    ("stale ITF thành NONE", SV, 'shadow_stale="NONE" if str(r.get("itf_badge_status")) == "OK" else "ITF")',
     'shadow_stale="NONE")'),
    ("thesis bỏ cảnh báo Q1", SV, '("đang ở Q1_WATCH (quartile P2 thấp nhất route; trạng thái hiện tại, không so lịch sử)", p2_label(r) == "Q1_WATCH")',
     '("đang ở Q1_WATCH (quartile P2 thấp nhất route; trạng thái hiện tại, không so lịch sử)", False)'),
    ("TTL P2 nới", SV, '"p2_ttl": R.READ_P2_TTL_DAYS', '"p2_ttl": 99'),
    ("run report bỏ badge", FN, "+ mark + bdg(c[\"ticker\"]))", "+ mark)"),
    ("dry-run vẫn ghi log", FN, "if SHADOW_V22_DISPLAY and write and state_ok:", "if SHADOW_V22_DISPLAY and state_ok:"),
    ("topic block bỏ banner", FN, "        lines.append(sv.banner(shadow))\n", ""),
    ("topic block chèn dòng khi shadow None", FN, "    if shadow is not None:                                  # 1B.2: CHỈ hiển thị; None ⇒ y hệt bản cũ",
     "    if True:"),
    ("rò nhãn vào result", FN, '    if SHADOW_V22_DISPLAY and write and state_ok:\n        write_triage_log(cands, asof, now, base_dir)',
     '    if SHADOW_V22_DISPLAY and write and state_ok:\n        write_triage_log(cands, asof, now, base_dir)\n'
     '        result["shadow_v22_p2_"] = 1\n        _atomic_write_text(paths["result"], json.dumps(result))'),
    ("log không fail-soft", FN, "    except Exception as e:                                  # noqa: BLE001 — fail-soft (PREREG §9.3)",
     "    except ValueError as e:"),
    ("picker bỏ badge", PK, '        why += SV.badge(shadow, p["ticker"])', '        why += ""'),
    ("thesis không đếm cảnh báo", TW, "            n += nd\n", ""),
    ("thesis bỏ khối (d)", TW, "            out += d_\n", ""),
    # ---- AR1–AR14 (arch-review r1)
    ("AR1 bỏ guard p2a/itfa > today trong read_latest", RS,
     "if p2a is None or itfa is None or p2a > today or itfa > today or p2a > itfa:",
     "if p2a is None or itfa is None or p2a > itfa:"),
    ("AR2 đọc thẳng CSV qua LATEST_NAME", SV, "        d = R.read_latest(**kw)\n",
     "        d = pd.read_csv(os.path.join(out_dir or '/home/trido/thanhdt/WorkingClaude/data', R.LATEST_NAME))\n"),
    ("AR3 đọc thẳng CSV, nối chuỗi né check", SV, "        d = R.read_latest(**kw)\n",
     "        d = pd.read_csv(os.path.join(out_dir or '/home/trido/thanhdt/WorkingClaude/data', "
     "'pillar2_v22_shadow' + '_latest.csv'))\n"),
    ("AR3s chuỗi ghép shadow_latest trong consumer (chỉ check tĩnh giết)", TW,
     "THESIS_SHADOW_DIR = None", '_LATEST = "pillar2_v22_" + "shadow_latest.csv"\nTHESIS_SHADOW_DIR = None'),
    ("AR4 Q1 + POWER ⇒ Q1_WATCH", SV, AR4_FROM, AR4_TO),
    ("AR5 POWER chỉ nhận qua route_diag_warn", SV, ' or str(r.get("route")) == "POWER":', ':'),
    ("AR6 ghi log bỏ điều kiện state_ok", FN, "if SHADOW_V22_DISPLAY and write and state_ok:",
     "if SHADOW_V22_DISPLAY and write:"),
    ("AR7 thesis main không nạp shadow", TW, "shadow = SV.load(now=SV.eod(asof), out_dir=THESIS_SHADOW_DIR)", "shadow = None"),
    ("AR8 print_block không truyền shadow", FN, "format_topic_block(result, today, pick_base_dir=base, shadow=shadow)",
     "format_topic_block(result, today, pick_base_dir=base, shadow=None)"),
    ("AR9 main() run report không kèm shadow", FN, "print(format_run_report(result, shadow=_shadow_view()))",
     "print(format_run_report(result))"),
    ("AR10 fwd_12m_due theo now", SV, "fwd_12m_due=str(asof + dt.timedelta(days=FWD_12M_FALLBACK_DAYS))",
     "fwd_12m_due=str(now.date() + dt.timedelta(days=FWD_12M_FALLBACK_DAYS))"),
    ("AR11 cột asof = now.date()", SV, "rec.update(asof=str(asof),", "rec.update(asof=str(now.date()),"),
    ("AR12 skeptic_verdict PIT theo now", SV, "skeptic_verdict(t, asof, research_dir)",
     "skeptic_verdict(t, now.date(), research_dir)"),
    ("AR13 fail-soft bỏ phát bus error", FN, "            _triage_bus_error(msg)\n", "            pass\n"),
    ("AR14 thesis main bỏ fail-open", TW,
     "        except Exception as e:  # noqa: BLE001 — fail-open: không shadow ⇒ khối như cũ", "        except ImportError as e:"),
    # ---- N1–N11 (code vòng 2)
    ("N1 writer dùng view giờ chạy thay PIT", FN, "view, st = SV.pit_view(asof, now, out_dir=SHADOW_V22_DIR)",
     'view, st = _shadow_view(now), "OK"'),
    ("N2 AHEAD vẫn ghi (MISSING)", FN, '        if st == "AHEAD":', "        if False:"),
    ("N3 pit_view AHEAD ⇒ MISSING", SV, 'return None, "AHEAD"', 'return None, "MISSING"'),
    ("N4 ABSENT ⇒ NONE", SV, 'shadow_stale="ABSENT")', 'shadow_stale="NONE")'),
    ("N5 flock chặn vô hạn (bỏ LOCK_NB)", SV, "fcntl.LOCK_EX | fcntl.LOCK_NB", "fcntl.LOCK_EX"),
    ("N6 bỏ qua rc append_event", FN, "        if r.returncode != 0:\n            print(f\"triage_eval_log: append_event rc=",
     "        if False:\n            print(f\"triage_eval_log: append_event rc="),
    ("N7 thesis main không PIT theo asof", TW, "SV.load(now=SV.eod(asof), out_dir=THESIS_SHADOW_DIR)",
     "SV.load(out_dir=THESIS_SHADOW_DIR)"),
    ("N8 thesis build khối (d) bỏ fail-open", TW, "        except Exception as e:  # noqa: BLE001\n            print(f\"shadow_v22 (d)",
     "        except ImportError as e:\n            print(f\"shadow_v22 (d)"),
    ("N9 thesis bỏ cảnh báo Q1 route chưa kiểm định", SV, 'p2_label(r) == "Q1_ROUTE_CHUA_KIEM_DINH"),', "False),"),
    ("N10 bus thật cả khi test-mode", FN,
     '            and os.environ.get("MIKE_BOT_TEST_MODE") != "1" and not os.environ.get("PYTEST_CURRENT_TEST"))', ")"),
    ("N11 pit_view dùng now thay eod(asof)", SV, "v = load(now=eod(asof), out_dir=out_dir)", "v = load(now=now, out_dir=out_dir)"),
]


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def main():
    env = {k: v for k, v in os.environ.items() if k != "TZ"}
    if "--tz" in sys.argv:
        env["TZ"] = sys.argv[sys.argv.index("--tz") + 1]
    env["MIKE_BOT_TEST_MODE"] = "1"
    files = {f: open(os.path.join(HERE, f), "rb").read() for f in {m[1] for m in MUTANTS}}
    before = {f: sha(os.path.join(HERE, f)) for f in files}
    res = []
    try:
        for name, f, a, b in MUTANTS:
            src = files[f].decode()
            if src.count(a) != 1:
                res.append({"mutant": name, "status": f"BAD_PATTERN(count={src.count(a)})"})
                continue
            open(os.path.join(HERE, f), "w").write(src.replace(a, b))
            try:
                rcs, fails, crash, tmo, tail = [], [], False, False, ""
                for sc in SELFCHECKS:
                    try:
                        r = subprocess.run([sys.executable, os.path.join(HERE, sc)], env=env, capture_output=True,
                                           text=True, timeout=MUT_TIMEOUT_S)
                    except subprocess.TimeoutExpired:
                        rcs.append(f"{sc}:TIMEOUT")
                        tmo = True
                        continue
                    rcs.append(f"{sc}:{r.returncode}")
                    fails += [f"{sc[:14]}… {ln[:130]}" for ln in r.stdout.splitlines() if ln.startswith("FAIL")]
                    crash |= "Traceback" in r.stderr
                    if r.returncode != 0 and not tail:
                        tail = (r.stderr.strip().splitlines() or [""])[-1][:140]
                killed = tmo or any(not x.endswith(":0") for x in rcs)
                res.append({"mutant": name, "file": f, "rc": rcs, "crash": crash, "timeout": tmo, "n_fail": len(fails),
                            "status": "KILLED" if killed else "SURVIVED",
                            "first_fail": fails[0] if fails else tail})
            finally:
                open(os.path.join(HERE, f), "wb").write(files[f])
    finally:
        for f, b in files.items():
            open(os.path.join(HERE, f), "wb").write(b)
    after = {f: sha(os.path.join(HERE, f)) for f in files}
    out = {"tz": env.get("TZ", "<unset>"), "total": len(res), "killed": sum(x["status"] == "KILLED" for x in res),
           "survivors": [x for x in res if x["status"] != "KILLED"], "restored_ok": before == after, "detail": res}
    print(json.dumps(out, ensure_ascii=False, indent=1))
    return 0 if out["killed"] == out["total"] and out["restored_ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
