# -*- coding: utf-8 -*-
"""Bước 2 — Thực thi trading plan trong phiên (chạy sáng trước 09:15, để chạy cả ngày).

  python bot_execute.py                       # MỌI account có plan hôm nay, 1 process
  python bot_execute.py --account main        # chỉ 1 account (lặp lại được)
  python bot_execute.py --otp main=123456 --otp acc2=654321   # Smart OTP theo account
  python bot_execute.py --otp 123456          # 1 OTP áp cho mọi account live cùng login
  python bot_execute.py --date 2026-06-13     # ép ngày plan
  python bot_execute.py --once                # 1 vòng rồi thoát (debug)
  python bot_execute.py --force-phase MORNING # test ngoài giờ (paper)
  python bot_execute.py --probe HPG [--broker dnse]  # dump quote thô rồi thoát
  python bot_execute.py --send-otp acc_dnse   # gửi email OTP (DNSE email_otp) rồi thoát

Tất cả account chạy trong MỘT vòng lặp, dùng chung quota participation
(các tài khoản không tự cạnh tranh nhau trên cùng một mã).
Dừng khẩn cấp: tạo file data/BOT_STOP (hủy lệnh treo MỌI account rồi thoát).
Giết process giữa chừng vô hại — chạy lại là resume từ state đã lưu.
"""

import argparse
import copy
import contextlib
import datetime as dt
import fcntl
import json
import os
import subprocess
import sys
import time

if hasattr(sys.stdout, "reconfigure"):  # console Windows cp1252 → utf-8
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

from trading_bot.config import load_config, load_accounts, pick_accounts, EXEC_DIR
from trading_bot.brokers import make_broker, get_quote_source, get_dnse_client
from trading_bot.plan import APPROVAL_PLACEHOLDERS
from trading_bot.plan import (load_plan, filter_excluded_tickers, net_offsetting_orders,
                              cap_capit_orders, cap_lag_orders, filter_lag_rating_orders,
                              filter_transfer_suspended,
                              filter_lag_governance_orders, filter_signal_holds,
                              filter_dd_flag_orders, filter_lag_dd_zone_orders,
                              apply_capit_lever, lever_live_preflight, approval_block_reason)
from trading_bot.plan_funding_gate import check_plan_funding
from trading_bot.exdate_gate import apply_exdate_gate
from trading_bot import price_frame as exprice
from trading_bot.gdkhq_rollout import (ACCEPTANCE_STATE_PATH as GDKHQ_ACCEPTANCE_STATE,
                                       accept_shadow as accept_gdkhq_shadow,
                                       STATE_PATH as GDKHQ_ROLLOUT_STATE,
                                       enabled as gdkhq_rollout_enabled,
                                       pending_resolver as gdkhq_pending_resolver,
                                       record_shadow_pass as record_gdkhq_shadow_pass,
                                       write_acceptance_report as write_gdkhq_acceptance_report)
from trading_bot.netting_recon import (reconcile_netted_fills, get_net_fill_from_journal,
                                       write_recon_log)
from trading_bot.executor import Executor, run_session, _publish_bot_event
from trading_bot.vn_market import today_ict

_LOCK_HANDLES = []  # giữ sống file descriptor để lock tồn tại suốt vòng đời process

_WC_ROOT = os.path.abspath(os.environ.get("TRADING_BOT_RUNTIME_ROOT") or
                           os.path.dirname(os.path.abspath(__file__)))
_TRADING_DAILY_THREAD = "1521470705563340910"  # cùng thread run_bot.sh dùng
_GDKHQ_DECISION_THREAD = "1522519012066721923"  # nơi user duyệt shadow→rollout 2026-08-15


def _notify_gdkhq_shadow(message):
    """Best-effort Discord notice; a notification failure never changes the trace verdict."""
    script = os.path.join(_WC_ROOT, "mike", "bin", "notify_thread.sh")
    if not os.path.isfile(script):
        return
    for target in (_TRADING_DAILY_THREAD, _GDKHQ_DECISION_THREAD):
        # try/except PER target: lỗi/timeout ở topic đầu không được nuốt thông báo tới
        # topic user duyệt rollout (_GDKHQ_DECISION_THREAD).
        try:
            subprocess.run([script, message, target], timeout=20, check=False,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        except Exception:
            pass


def _write_trace_atomic(trace_path, trace):
    """Ghi trace JSON nguyên tử (tmp + fsync + os.replace): kill giữa chừng không để file nửa vời."""
    tmp_path = trace_path + f".tmp.{os.getpid()}"
    with open(tmp_path, "w", encoding="utf-8") as f:
        json.dump(trace, f, ensure_ascii=False, indent=2, default=str)
        f.write("\n")
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp_path, trace_path)


def _run_gdkhq_shadow(profiles, args, plan_date, otp_by_label, otp_common):
    """Run D1-D3 against live DNSE reads only; never construct or run an Executor."""
    watch = sorted({x.strip().upper() for x in (args.gdkhq_watch or "").split(",") if x.strip()})
    if not watch:
        print("⛔ --gdkhq-shadow cần --gdkhq-watch có ít nhất một mã")
        return 4
    d = dt.date.fromisoformat(plan_date)
    trace = {
        "kind": "GDKHQ_D1_D3_LIVE_SHADOW",
        "plan_date": plan_date,
        "watch": watch,
        "read_only": True,
        "accounts": [],
        "passed": False,
    }
    try:
        events = exprice.pricing_events(watch, since=(d - dt.timedelta(days=1)).isoformat(),
                                        until=d.isoformat())
        event_map = exprice.events_by_ticker_date(events)
        missing = [tk for tk in watch if not exprice.events_on(event_map, tk, plan_date)]
    except Exception as exc:  # noqa: BLE001 - trace must turn every dependency failure into FAIL
        trace["calendar_error"] = f"{type(exc).__name__}: {exc}"
        missing = list(watch)
        event_map = {}
    trace["calendar_missing"] = missing

    all_ok = not missing
    for p in profiles:
        account = {"label": p["label"], "frames": {}, "plan_adjustments": [], "ok": False}
        try:
            cfg = dict(p["cfg"])
            if args.mode:
                cfg["mode"] = args.mode
            otp = otp_by_label.get(p["label"], otp_common)
            broker = make_broker(cfg, otp=otp, profile=p).connect()
            getter = getattr(broker, "positions_raw", None)
            if not callable(getter):
                raise RuntimeError("broker không có positions_raw()")
            position_rows = getter()
            if not isinstance(position_rows, list):
                raise TypeError(f"positions_raw() trả {type(position_rows).__name__}, cần list")
            account["position_rows"] = len(position_rows)
            for tk in watch:
                frame = exprice.resolve_reference(broker, tk, plan_date,
                                                  events_map=event_map,
                                                  position_rows=position_rows)
                account["frames"][tk] = frame
            plan = load_plan(plan_date, account=p["label"])
            if plan is not None:
                shadow_plan, adjustments = apply_exdate_gate(
                    copy.deepcopy(plan), broker, plan_date, events_map=event_map,
                    position_rows=position_rows)
                account["plan_orders_before"] = len(plan.orders)
                account["plan_orders_after"] = len(shadow_plan.orders)
                account["plan_adjustments"] = adjustments
            bad_frames = [tk for tk, frame in account["frames"].items() if not frame.get("ok")]
            # Cổng G6 = "bản đọc thuộc phiên KHÁC" (chạy ngoài phiên, secdef đã lật). Vẫn KHÔNG
            # promote — nhưng phải tách khỏi FAIL logic, nếu không báo cáo nghiệm thu sẽ nói
            # "công thức sở sai" trong khi thứ sai là GIỜ CHẠY (ca thật BID 2026-08-17 21:41).
            account["stale_frames"] = [tk for tk, frame in account["frames"].items()
                                       if frame.get("gate") == "G6"]
            bad_plan = [a for a in account["plan_adjustments"]
                        if a.get("action") in ("BLOCKED", "CALENDAR_FAIL")]
            account["ok"] = not bad_frames and not bad_plan
            account["bad_frames"] = bad_frames
            all_ok = all_ok and account["ok"]
        except Exception as exc:  # noqa: BLE001
            account["error"] = f"{type(exc).__name__}: {exc}"
            all_ok = False
        trace["accounts"].append(account)

    trace["passed"] = bool(all_ok and trace["accounts"])
    trace_dir = os.path.join(_WC_ROOT, "data", "gdkhq_shadow")
    os.makedirs(trace_dir, exist_ok=True)
    trace_path = os.path.join(trace_dir, f"gdkhq_shadow_{plan_date}.json")
    _write_trace_atomic(trace_path, trace)

    trace["promoted"] = False
    stale = sorted({tk for a in trace["accounts"] for tk in (a.get("stale_frames") or [])})
    trace["stale_frames"] = stale
    trace["indeterminate"] = bool(stale) and not trace["passed"]
    if trace["passed"]:
        verdict = (f"✅ GDKHQ D1-D3 shadow {plan_date} PASS ({', '.join(watch)}; "
                   f"{len(trace['accounts'])} account) — ghi report, chưa promote.")
    elif trace["indeterminate"]:
        verdict = (f"⚠️ GDKHQ D1-D3 shadow {plan_date} KHÔNG KẾT LUẬN ĐƯỢC ({', '.join(stale)}): "
                   f"bản đọc tham chiếu của DNSE đã lật sang phiên kế (cổng G6) vì chạy NGOÀI "
                   f"phiên. Không phải lỗi logic — chạy lại TRONG phiên (trước 15:00 giờ VN) "
                   f"của một ngày GDKHQ. KHÔNG rollout. Trace: {trace_path}")
    else:
        verdict = (f"⛔ GDKHQ D1-D3 shadow {plan_date} FAIL — KHÔNG rollout; lệnh mã GDKHQ "
                   f"tiếp tục bị chặn riêng. Trace: {trace_path}")

    report_path = None
    report_error = None
    try:
        report_path, acceptance = write_gdkhq_acceptance_report(
            trace, verdict, plan_date, trace_path, state_path=GDKHQ_ACCEPTANCE_STATE)
        trace["report_path"] = report_path
        trace["acceptance_status"] = acceptance["acceptance_status"]
    except Exception as exc:  # noqa: BLE001
        report_error = f"{type(exc).__name__}: {exc}"
        trace["report_error"] = report_error
        verdict = (f"⛔ GDKHQ D1-D3 shadow {plan_date} report LỖI — KHÔNG promote; "
                   f"trace vẫn được giữ để điều tra không im lặng. {report_error}")

    recorded = False
    record_error = None
    if trace["passed"] and (args.promote_gdkhq_on_pass or args.record_gdkhq_shadow_pass) \
            and report_error is None:
        try:
            record_gdkhq_shadow_pass(
                trace_path, plan_date, report_path=report_path,
                acceptance_path=GDKHQ_ACCEPTANCE_STATE)
            recorded = True
            trace["shadow_recorded"] = True
            verdict = (f"✅ GDKHQ D1-D3 shadow {plan_date} PASS ({', '.join(watch)}; "
                       f"{len(trace['accounts'])} account) — đã ghi shadow PASS, chờ nghiệm "
                       f"thu; chưa bật lệnh thật. "
                       f"Trace: {trace_path}")
        except Exception as exc:  # noqa: BLE001
            record_error = f"{type(exc).__name__}: {exc}"
            trace["record_error"] = record_error
            verdict = (f"⛔ GDKHQ D1-D3 shadow {plan_date} PASS nhưng GHI SHADOW PASS LỖI — "
                       f"chưa thể nghiệm thu; cần xử lý trước khi bật vốn thật. {record_error}")

    _write_trace_atomic(trace_path, trace)
    print(verdict)
    print(json.dumps(trace, ensure_ascii=False, indent=2, default=str))
    _notify_gdkhq_shadow(verdict)
    run_ok = trace["passed"] and report_error is None and record_error is None
    return 0 if run_ok else 4


def _alert_approval_block(label, plan_date, reason):
    """Alert khi approval gate chặn plan: stdout + bus event + Discord + Telegram.

    Mọi kênh fail-safe (không bao giờ raise) — alert hỏng không được làm hỏng phần
    còn lại của phiên (account khác trong cùng process vẫn phải chạy bình thường).
    """
    msg = (f"⛔ APPROVAL GATE — account {label}: plan {plan_date} bị TỪ CHỐI thực thi.\n"
           f"{reason}\n"
           f"Xử lý: user duyệt plan, ghi approved_by vào "
           f"data/trade_plans/plan_{label}_{plan_date}.json rồi chạy lại "
           f"bin/run_bot.sh --account {label} --auto-otp.")
    print(msg)
    _publish_bot_event("error", "APPROVAL_GATE_BLOCK", {
        "account": label, "plan_date": plan_date, "reason": reason,
    })
    _notify_trading_daily(msg)


def _alert_funding_block(label, plan_date, verdict):
    """Alert khi FUNDING GATE chặn plan (Σ lệnh MUA > sức mua thật) — cùng khuôn, cùng kênh
    fail-safe với _alert_approval_block ngay trên (stdout + bus + Discord + Telegram)."""
    msg = (f"⛔ FUNDING GATE — account {label}: plan {plan_date} bị TỪ CHỐI thực thi, "
           f"KHÔNG lệnh nào được đặt.\n"
           f"{verdict['reason']}\n"
           f"Xử lý: (1) nếu thiếu vì tiền còn trong Trứng vàng — CHUYỂN Trứng vàng → cash "
           f"(bin/egg_transfer_alert.py nhắc số tiền cần chuyển) rồi chạy "
           f"bin/run_bot.sh --account {label} --auto-otp; (2) nếu cash + Trứng vàng vẫn không đủ — "
           f"sửa plan cho Σ orders[] ≤ sức mua thật, phần thiếu chuyển sang "
           f"deferred_orders[] (ưu tiên giữ: LAG deadline T+1/T+2 > CAPIT top-up > "
           f"discretionary), user duyệt lại rồi chạy lại như trên.")
    print(msg)
    _publish_bot_event("error", "PLAN_FUNDING_GATE_BLOCK", {
        "account": label, "plan_date": plan_date, "reason": verdict["reason"],
        "need_vnd": verdict["need_vnd"], "buying_power_vnd": verdict["buying_power_vnd"],
        "utilization": verdict["utilization"],
        "fallback_bound_vnd": verdict["fallback_bound_vnd"], "groups": verdict["groups"],
    })
    _notify_trading_daily(msg)


def _notify_failopen(label, gate, reason):
    """Cong fail-open DA KEU tren stdout — nhung stdout cua run_bot chi nam trong LOG.

    User chot 16:52 ICT 2026-09-28: "fail-open bao vao telegram". `_notify_trading_daily` da gui
    CA Discord Trading Daily LAN Telegram (xem docstring cua no) nen dung lai, khong dung kenh moi.
    Fail-safe: ham do khong bao gio raise.
    """
    print(f"[{label}] ⚠⚠ {gate} KHÔNG CHẠY ĐƯỢC — {reason}")
    _notify_trading_daily(
        f"⚠️ **{label} — CỔNG {gate} KHÔNG CHẠY ĐƯỢC (fail-open)**\n"
        f"{reason}\n"
        f"Lệnh VẪN ĐI RA theo plan. Cần người kiểm tra TRƯỚC khi tin kết quả phiên này.")


def _notify_dd_flag_summary(label, plan_date, lines, title="cổng cờ DD",
                            footer="Luật user 2026-11-02: mã có cờ ⇒ loại lệnh MUA mọi book (trừ DISCRETIONARY)."):
    """Cổng cờ DD đã BỎ/CẢNH BÁO lệnh ⇒ 1 tin tóm tắt / account (cùng khuôn _notify_failopen).

    stdout của run_bot chỉ nằm trong LOG; lệnh mua bị cổng loại phải đến được người (Trading
    Daily + Telegram qua _notify_trading_daily). Fail-safe: không bao giờ raise.
    """
    try:
        _notify_trading_daily(
            f"🚩 **{label} — {title} phiên {plan_date}: {len(lines)} lệnh**\n"
            + "\n".join(lines) + "\n" + footer)
    except Exception:
        pass


def _notify_trading_daily(msg):
    """Post msg → Trading Daily Discord + Telegram — fail-safe (không bao giờ raise)."""
    notify_thread = os.path.join(_WC_ROOT, "mike", "bin", "notify_thread.sh")
    if os.path.isfile(notify_thread):
        try:
            subprocess.Popen([notify_thread, msg, _TRADING_DAILY_THREAD],
                             stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                             close_fds=True)
        except Exception:
            pass
    try:
        with open(os.path.join(_WC_ROOT, "secrets", "telegram_config.json"),
                  encoding="utf-8") as f:
            tg = json.load(f)
        from telegram_recommend import send_telegram_text
        send_telegram_text(tg["bot_token"], tg["chat_id"], msg, parse_mode="")
    except Exception:
        pass


def _alert_recon_failure(label, plan_date, failures):
    """Netting reconciliation post-fill phát hiện bất nhất → BÁO LOUD, KHÔNG tự gộp.

    Fail-loud theo coding_guidelines §5/§6: bus error + Discord + Telegram. Không raise
    (để account khác vẫn được audit + report). Caller KHÔNG đổi exit-code (xem main()).
    Kênh báo THẬT: Discord Trading Daily + Telegram gửi trực tiếp (_notify_trading_daily — cả hai
    fail-silent, độc lập nhau) + bus error NETTING_RECON_FAIL thô (KHÔNG có watcher máy:
    ops_health_check chỉ xét event `question`; chỉ daily retro đọc lại error).
    """
    lines = "\n".join(f"  • {f['ticker']}: {f['reason']}" for f in failures)
    msg = (f"⚠️ NETTING RECON FAIL — account {label} ({plan_date}): đối soát post-fill lệnh "
           f"đã netted phát hiện {len(failures)} bất nhất, CẦN NGƯỜI KIỂM TRA (không tự gộp):\n"
           f"{lines}")
    print(msg)
    _publish_bot_event("error", "NETTING_RECON_FAIL", {
        "account": label, "plan_date": plan_date, "failures": failures,
    })
    _notify_trading_daily(msg)


def _reconcile_net_fills(executors, net_adjustments, pre_net_refs, plan_date):
    """Đối soát post-fill cho các lệnh đã netted — chạy SAU khi phiên đóng (fills đã chốt).

    Với mỗi account có netting (net_adjustments[label] non-empty): đọc GIÁ KHỚP THẬT của lệnh
    net (parent `NET-<ticker>-<SIDE>`) từ journal FILL của executor (avg_price broker qua
    `get_net_fill_from_journal`, KHÔNG phải giá đặt lệnh — §6), chạy `reconcile_netted_fills`:
      • records → ghi audit-trail JSONL (2 leg từng book @ cùng giá thật);
      • failures → BÁO LOUD (bus error + Discord + Telegram), KHÔNG tự gộp.
    Đây là AUDIT read-only + ghi log atomic — process chết trước khi chạy chỉ mất audit, không
    ảnh hưởng lệnh (side-effect đã xảy ra trong phiên). ref_price_of dùng ref trước-net để định
    giá chuyển nội bộ khi NET=0 / net order khớp 0cp (không có giá khớp thật để dùng).
    Trả list label có failures (caller chỉ in cảnh báo, KHÔNG đổi exit-code — kênh báo thật xem
    _alert_recon_failure)."""
    failed = []
    for e in executors:
        adj = net_adjustments.get(e.label)
        if not adj:
            continue
        refs = pre_net_refs.get(e.label, {})
        get_net_fill = (lambda tk, side, _j=e.journal_file:
                        get_net_fill_from_journal(_j, tk, side))
        ref_price_of = lambda tk, _r=refs: _r.get(tk)
        records, failures = reconcile_netted_fills(adj, get_net_fill, ref_price_of)
        if records:
            path = write_recon_log(records, e.label, plan_date, EXEC_DIR)
            print(f"[{e.label}] ✅ netting reconcile: {len(records)} mã audited → {path}")
        if failures:
            failed.append(e.label)
            _alert_recon_failure(e.label, plan_date, failures)
    return failed


def _acquire_account_lock(label, plan_date):
    """Khoá độc quyền per (account, plan_date) — chống 2 tiến trình bot_execute.py cùng
    chạy 1 account/ngày (vd heartbeat autoheal đua với cron đúng giờ, 2026-07-02: cả 2
    process cùng khớp đủ toàn bộ plan độc lập → mua GẤP ĐÔI mọi lệnh, tài khoản âm tiền).
    Trả True nếu giữ được khoá (tiếp tục chạy); False nếu process khác đang giữ (bỏ qua
    account này, KHÔNG phải lỗi — tiến trình kia đang xử lý đúng rồi)."""
    os.makedirs(EXEC_DIR, exist_ok=True)
    path = os.path.join(EXEC_DIR, f"exec_{label}_{plan_date}.lock")
    f = open(path, "a")
    try:
        fcntl.flock(f.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        f.close()
        return False
    _LOCK_HANDLES.append(f)  # không đóng — giữ khoá tới khi process thoát
    return True


@contextlib.contextmanager
def _otp_flow_lock(cred_file):
    """Khoá độc quyền LIÊN TIẾN TRÌNH cho trọn chu trình OTP (send → đọc Gmail → tạo
    trading-token). Key theo file credentials: các account CHUNG login DNSE (SpaceX +
    ZaloPay dùng chung secrets/dnse_credentials.json → chung hộp Gmail OTP + chung token
    cache) phải chờ nhau; login khác nhau không chặn nhau. Sự cố 2026-07-08: 2 cron
    09:05 chạy cùng giây, cả 2 cùng send_email_otp rồi cùng đọc Gmail với cùng cutoff →
    cùng lấy 1 mã; bên submit sau dính INVALID_OTP ('have been used'). Blocking là chủ
    đích — bên chờ tối đa ~95s (fetch của bên giữ khoá timeout 90s), xong reload token
    cache là dùng chung token, khỏi cần OTP mới."""
    os.makedirs(EXEC_DIR, exist_ok=True)
    key = os.path.basename(cred_file) if cred_file else "default"
    with open(os.path.join(EXEC_DIR, f"otp_{key}.lock"), "a") as f:
        fcntl.flock(f.fileno(), fcntl.LOCK_EX)
        try:
            yield
        finally:
            fcntl.flock(f.fileno(), fcntl.LOCK_UN)


def gdkhq_accepted_by_error(accepted_by):
    """Lý do từ chối `--accept-gdkhq-by`, hoặc None nếu hợp lệ (cq-2026-11-08 #3, §20).

    Không truyền ⇒ từ chối (trước đây default 'user' = bịa bản ghi "user duyệt" trên đường tiền
    thật). Rỗng/placeholder (APPROVAL_PLACEHOLDERS: auto/agent/pending/tên agent…) ⇒ từ chối.
    'user' chỉ hợp lệ khi được GÕ tường minh.
    """
    if accepted_by is None:
        return ("--accept-gdkhq-shadow bắt buộc --accept-gdkhq-by <người nghiệm thu thật> "
                "(không còn mặc định 'user' — coding_guidelines §20)")
    if str(accepted_by).strip().lower() in APPROVAL_PLACEHOLDERS:
        return (f"--accept-gdkhq-by={accepted_by!r} là rỗng/placeholder, không phải người "
                "nghiệm thu thật — từ chối ghi nghiệm thu")
    return None


def parse_otp(items):
    """["main=123456","acc2=654321"] hoặc ["123456"] → (dict label→otp, otp chung)."""
    per, common = {}, None
    for it in items or []:
        if "=" in it:
            k, v = it.split("=", 1)
            per[k.strip()] = v.strip()
        else:
            common = it.strip()
    return per, common


def main():
    ap = argparse.ArgumentParser(description="Thực thi trading plan (đa tài khoản)")
    ap.add_argument("--account", action="append", default=None,
                    help="label account (lặp lại được); mặc định mọi account enabled")
    ap.add_argument("--date", default=None, help="plan date YYYY-MM-DD (mặc định hôm nay)")
    ap.add_argument("--mode", default=None, choices=["paper", "live"],
                    help="override mode cho MỌI account được chọn")
    ap.add_argument("--otp", action="append", default=None,
                    help="Smart OTP: 'label=123456' (lặp lại) hoặc '123456' chung")
    ap.add_argument("--once", action="store_true", help="chạy 1 vòng rồi thoát")
    ap.add_argument("--max-cycles", type=int, default=None)
    ap.add_argument("--force-phase", default=None,
                    choices=["MORNING", "AFTERNOON", "ATC"], help="test ngoài giờ")
    ap.add_argument("--probe", default=None, metavar="SYMBOL",
                    help="in payload quote thô của 1 mã rồi thoát")
    ap.add_argument("--broker", default="phs", choices=["phs", "dnse"],
                    help="broker cho --probe")
    ap.add_argument("--send-otp", default=None, metavar="LABEL",
                    help="gửi email OTP cho account DNSE (email_otp) rồi thoát")
    ap.add_argument("--auto-otp", action="store_true",
                    help="tự động gửi + đọc OTP qua Gmail API cho account DNSE live")
    ap.add_argument("--gdkhq-shadow", action="store_true",
                    help="đọc DNSE sống + chạy D1-D3 trong RAM rồi thoát; KHÔNG tạo Executor")
    ap.add_argument("--gdkhq-watch", default="",
                    help="danh sách mã GDKHQ phân cách dấu phẩy cho --gdkhq-shadow")
    ap.add_argument("--promote-gdkhq-on-pass", action="store_true",
                    help="[tương thích cũ] sau shadow PASS, ghi marker shadow PASS chờ nghiệm thu")
    ap.add_argument("--record-gdkhq-shadow-pass", action="store_true",
                    help="sau shadow PASS, ghi marker shadow PASS chờ nghiệm thu (chưa bật live)")
    ap.add_argument("--accept-gdkhq-shadow", default=None, metavar="YYYY-MM-DD",
                    help="nghiệm thu trace shadow PASS và bật live D1-D3 (không cần broker)")
    ap.add_argument("--accept-gdkhq-by", default=None,
                    help="người nghiệm thu cho --accept-gdkhq-shadow — BẮT BUỘC, ghi tường "
                         "minh (§20: không mặc định 'user'; placeholder như auto/agent bị từ chối)")
    args = ap.parse_args()

    # Kiểm --accept-gdkhq-by NGAY sau parse (cq-2026-11-08 r2): trước khối --send-otp/--auto-otp,
    # để đầu vào sai không gửi OTP rồi mới ap.error.
    if args.accept_gdkhq_shadow:
        why = gdkhq_accepted_by_error(args.accept_gdkhq_by)
        if why:
            ap.error(why)

    if args.probe:
        b = get_quote_source(args.broker).connect()
        q = b.get_quote(args.probe)
        print(json.dumps(q.raw if q else None, indent=2, ensure_ascii=False, default=str))
        print("\nparsed:", q)
        return 0

    # Config (và plan bên dưới) được đọc MỘT LẦN ở đây rồi ĐÓNG BĂNG trong RAM cho cả
    # phiên bot — CHỦ ĐÍCH, không phải bug (ghi chú audit Winston_20260711_031745):
    # executor phải chạy deterministic theo đúng bản config/plan đã duyệt lúc khởi động;
    # hot-reload giữa phiên = lệnh đặt ra khác bản user đã duyệt. Hệ quả vận hành: sửa
    # trading_rules.json / plan_*.json trên đĩa GIỮA phiên KHÔNG có hiệu lực cho tới lần
    # restart tự nhiên kế tiếp (vd nghỉ trưa 11:30 → resume 13:00). Cần can thiệp ngay
    # trong phiên: dùng kill-switch data/BOT_STOP, đừng sửa file rồi chờ bot tự thấy.
    base = load_config()

    if args.send_otp:
        profiles = pick_accounts(load_accounts(base), [args.send_otp])
        c = get_dnse_client(profiles[0].get("credentials_file"))
        c.send_email_otp()
        print(f"✅ đã gửi OTP vào email (hạn 2 phút) — chạy lại với "
              f"--otp {args.send_otp}=<mã>")
        return 0

    if args.auto_otp:
        from gmail_otp_reader import fetch_dnse_otp
        auto_profiles = pick_accounts(load_accounts(base), args.account)
        for p in auto_profiles:
            cred_file = p.get("credentials_file")  # None → get_dnse_client uses default
            c = get_dnse_client(cred_file)
            if c.has_trading_token():
                print(f"[{p['label']}] trading-token còn hạn — bỏ qua OTP")
                continue
            with _otp_flow_lock(cred_file):
                # Trong lúc chờ khoá, process khác (account chung login) có thể đã tạo
                # token — reload cache từ đĩa rồi kiểm tra lại trước khi xin OTP mới.
                c._load_token_cache()
                if c.has_trading_token():
                    print(f"[{p['label']}] trading-token vừa được tiến trình khác tạo "
                          f"(chung login) — dùng chung, bỏ qua OTP")
                    continue
                print(f"[{p['label']}] gửi email OTP...")
                sent_at = time.time()
                c.send_email_otp()
                print(f"[{p['label']}] chờ OTP từ Gmail (tối đa 90s)...")
                # sent_after chặt (đúng khuyến nghị trong docstring fetch_dnse_otp):
                # chỉ nhận email đến SAU request của chính mình (buffer 5s cho lệch
                # đồng hồ), loại hẳn email OTP cũ/của request khác còn trong hộp thư.
                otp_code = fetch_dnse_otp(timeout=90, sent_after=sent_at - 5)
                c.create_trading_token(otp_code)
                print(f"[{p['label']}] ✅ trading-token OK (hạn 8h)")

    profiles = pick_accounts(load_accounts(base), args.account)
    otp_by_label, otp_common = parse_otp(args.otp)
    plan_date = args.date or today_ict().strftime("%Y-%m-%d")

    if args.accept_gdkhq_shadow:
        acceptance = accept_gdkhq_shadow(
            args.accept_gdkhq_shadow, args.accept_gdkhq_by,
            path=GDKHQ_ACCEPTANCE_STATE, rollout_path=GDKHQ_ROLLOUT_STATE)
        print("✅ GDKHQ shadow đã được nghiệm thu "
              f"{args.accept_gdkhq_shadow} bởi {args.accept_gdkhq_by}.")
        print(json.dumps(acceptance, ensure_ascii=False, indent=2, default=str))
        return 0

    if (args.promote_gdkhq_on_pass or args.record_gdkhq_shadow_pass) and not args.gdkhq_shadow:
        ap.error("--promote-gdkhq-on-pass / --record-gdkhq-shadow-pass chỉ hợp lệ cùng "
                 "--gdkhq-shadow")
    if args.gdkhq_shadow:
        return _run_gdkhq_shadow(profiles, args, plan_date, otp_by_label, otp_common)

    shared_fills = {}                            # sổ participation chung của fleet
    net_adjustments = {}                         # label -> adj của net_offsetting_orders
    pre_net_refs = {}                            # label -> {ticker: ref_price} TRƯỚC khi net

    executors = []
    approval_blocked = []                        # account bị approval gate từ chối
    funding_blocked = []                         # account bị funding gate từ chối
    for p in profiles:
        cfg = dict(p["cfg"])
        if args.mode:
            cfg["mode"] = args.mode
        # Plan cũng đóng băng theo phiên như config — xem ghi chú by-design tại
        # load_config() phía trên.
        plan = load_plan(plan_date, account=p["label"])
        if plan is None:
            print(f"[{p['label']}] không có plan cho {plan_date} — bỏ qua "
                  f"(plan do DollarBill lập — kiểm data/trade_plans/plan_{p['label']}_{plan_date}.json)")
            continue
        before = len(plan.orders)
        plan, blocked = filter_excluded_tickers(plan, p.get("excluded_tickers"))
        if blocked:
            print(f"[{p['label']}] ⚠ BỎ {len(blocked)}/{before} lệnh cho mã "
                  f"excluded_tickers={sorted({o.ticker for o in blocked})}: "
                  f"{[o.ticker for o in blocked]} — không bao giờ tự động giao dịch "
                  f"các mã này (xem trading_bot_accounts.json).")
        plan, susp_blocked = filter_transfer_suspended(plan, plan_date)
        if susp_blocked:
            print(f"[{p['label']}] ⛔ HNX→HOSE tạm ngừng {plan_date}: BỎ {len(susp_blocked)} lệnh "
                  f"{[(o.side, o.ticker, o.qty) for o in susp_blocked]}")
        # GATE signal_holds (tầng chặn cứng #2, fix lỗi #3 RCA 2026-08-20): loại lệnh MỞ MỚI
        # vi phạm ranh giới tạm giữ tín hiệu (data/signal_holds.json — quyết định user/rủi ro).
        # LƯỚI AN TOÀN cuối cho gate vốn cũng sống ở prompt DollarBill + send_plan_report; cùng
        # khuôn filter_excluded_tickers, enforce ở tầng order không tin plan generator nhớ.
        plan, holds_blocked = filter_signal_holds(plan)
        for b in holds_blocked:
            if b.get("action") == "FAIL_OPEN":
                _notify_failopen(p["label"], "signal_holds", b["reason"])
            else:
                o, h = b["order"], b["hold"]
                print(f"[{p['label']}] ⛔ signal_holds BỎ lệnh {o.ticker} ({o.side} {o.qty} cp, "
                      f"book {o.book}) — vi phạm hold [{h['scope']}={h['value']}] tới "
                      f"{h['until']}: {h['reason']}")
        # CỔNG CỜ DD (user chốt 2026-11-02 23:01 ICT): mã có 🔴 RED_FLAG_CODES hoặc ⚠ quality_flag
        # ≠ QUALITY_OK ⇒ LOẠI lệnh MUA mọi book trừ DISCRETIONARY* (chỉ cảnh báo) và PROBE của
        # account paper `main`. Lệnh BÁN không bao giờ bị chặn. Fail-OPEN + báo to khi không kết
        # luận được cờ (lỗi nguồn). PHẢI ĐỨNG TRƯỚC net_offsetting_orders: netting gán lệnh NET vào
        # book chân lớn hơn, nên cổng chạy sau netting xoá mất SELL thật (BUY BAL 1000 + SELL
        # DISCRETIONARY 300 ⇒ broker nhận []), để MUA mã cờ đi qua chuyển nội bộ (BUY LAG 300 +
        # SELL PARK 1000 ⇒ SELL 700) và để chân LAG trốn vào nhãn DISCRETIONARY (arch-review vòng 1).
        plan, dd_blocked = filter_dd_flag_orders(plan)
        _dd_lines = []
        for a in dd_blocked:
            if a["action"] == "FAIL_OPEN":
                _notify_failopen(p["label"], "cờ DD (mã có cờ ⇒ loại)", a["reason"])
            elif a["action"] == "WARN_DISCRETIONARY":
                print(f"[{p['label']}] ⚠ DISCRETIONARY {a['ticker']} ({a['qty_before']:,} cp, "
                      f"book {a['book']}) có cờ {a['codes']} — chỉ cảnh báo, lệnh GIỮ")
                _dd_lines.append(f"⚠ GIỮ {a['ticker']} {a['qty_before']:,} cp [{a['book']}] "
                                 f"cờ {a['codes']} (sleeve discretionary — chỉ cảnh báo)")
            else:
                print(f"[{p['label']}] ⛔ CỜ DD BỎ lệnh MUA {a['ticker']} ({a['qty_before']:,} cp, "
                      f"book {a['book']}) — {a['reason']}")
                _dd_lines.append(f"⛔ BỎ MUA {a['ticker']} {a['qty_before']:,} cp [{a['book']}] "
                                 f"cờ {a['codes']}")
        if _dd_lines:
            _notify_dd_flag_summary(p["label"], plan_date, _dd_lines)
        # CỔNG LAG: DD + giá ≤ tâm (user 2026-11-09, TẠM tới khi edge LAG bình thường lại). Fail-closed.
        # ĐỨNG TRƯỚC netting vì cùng lý do cổng cờ DD ngay trên.
        plan, lagzone_blocked = filter_lag_dd_zone_orders(plan)
        _lz_lines = []
        for a in lagzone_blocked:
            print(f"[{p['label']}] ⛔ LAG DD-ZONE BỎ lệnh MUA {a['ticker']} ({a['qty_before']:,} cp) — "
                  f"{a['reason']}")
            _lz_lines.append(f"⛔ BỎ MUA LAG {a['ticker']} {a['qty_before']:,} cp — {a['reason']}")
        if _lz_lines:
            _notify_dd_flag_summary(p["label"], plan_date, _lz_lines, title="cổng LAG DD-vùng",
                                    footer="Luật user 2026-11-09: mua LAG cần DD và giá ≤ tâm "
                                           "(tạm, tới khi edge LAG bình thường lại).")
        # Netting lệnh NGƯỢC CHIỀU cùng mã trong cùng plan (vd SELL park + BUY LAG cùng VPB)
        # → 1 lệnh NET ra broker; phần bù trừ là chuyển nội bộ giữa book (0 phí/spread). ĐẶT
        # SAU filter_excluded, TRƯỚC các trần %ADV — CHỦ ĐÍCH: trần đo tác động THỊ TRƯỜNG, mà
        # chỉ phần NET mới thật chạm thị trường (xem docstring net_offsetting_orders). Lưới an
        # toàn tầng chuẩn hoá plan: case cần gộp đến từ plan LLM-authored
        # của DollarBill. ref_price trước-net + adj giữ lại để reconcile post-fill (netting_recon).
        pre_net_refs[p["label"]] = {o.ticker: o.ref_price for o in plan.orders}
        plan, net_adj = net_offsetting_orders(plan)
        net_adjustments[p["label"]] = net_adj
        for a in net_adj:
            print(f"[{p['label']}] ⟲ NET {a['ticker']} ({a['action']}): {a['reason']}")
        # Trần %ADV cho book CAPIT (X·ADV20·D, đọc từ data/golive_v23_status.json) — enforce
        # ở ĐÂY, không dựa vào plan generator nhớ áp, giống filter_excluded_tickers ngay trên.
        # Fail-closed khi thiếu cap/artifact cũ: chặn lệnh chứ không mua không giới hạn.
        plan, capped = cap_capit_orders(plan, p["label"])
        for a in capped:
            print(f"[{p['label']}] ⚠ CAPIT trần %ADV {a['action']} {a['ticker']}: "
                  f"{a['qty_before']:,} → {a['qty_after']:,} cp — {a['reason']}")
        # Trần %ADV cho book LAG (20% ADV/phiên = liquidity_volume_pct của LIQ_LAG trong
        # backtest pinned R3) — đóng lỗ hổng live-vs-backtest 2026-07-21. Cùng luồng, cùng
        # nguyên tắc fail-closed như CAPIT ngay trên; phần bị cắt tự mua tiếp phiên sau qua
        # diff target-vs-thật của plan hôm sau.
        plan, lag_capped = cap_lag_orders(plan, p["label"], account_mode=cfg["mode"])
        for a in lag_capped:
            print(f"[{p['label']}] ⚠ LAG trần %ADV {a['action']} {a['ticker']}: "
                  f"{a['qty_before']:,} → {a['qty_after']:,} cp — {a['reason']}")
        # GATE CỨNG 8L rating ≤3 cho lệnh MUA book LAG (chính sách user chốt 2026-07-27) —
        # LƯỚI AN TOÀN tầng order cho gate vốn chỉ sống ở tầng sinh ứng viên
        # (lag_rating_filter.py:33-34 tự thừa nhận thiếu lưới executor). Cùng nhóm LAG nên
        # đặt ngay sau trần %ADV. Fail-closed từng mã, fail-OPEN khi cả nguồn rating hỏng.
        plan, rating_blocked = filter_lag_rating_orders(plan)
        for a in rating_blocked:
            if a["action"] == "FAIL_OPEN":
                _notify_failopen(p["label"], "LAG rating 8L≤3", a["reason"])
            else:
                print(f"[{p['label']}] ⛔ LAG BỎ lệnh {a['ticker']} ({a['qty_before']:,} cp, "
                      f"8L rating={a['rating']}) — {a['reason']}")
        # GATE QUẢN TRỊ book LAG: BANNED vĩnh viễn + mã user LOẠI TƯỜNG MINH (LAG_USER_EXCLUDED)
        # + cờ forensic severity=exclude. LƯỚI AN TOÀN tầng order cho gate vốn chỉ sống ở tầng
        # sinh ứng viên (lag_forensic_filter.py tự ghi là thiếu lưới executor) — chính tầng mà
        # sự cố 2026-07-23 xảy ra (IVS vào plan CẢ 2 account dù user đã loại 07-21).
        # Fail-closed cho 2 hằng số trong code; fail-OPEN + báo to khi CSV forensic hỏng.
        plan, gov_blocked = filter_lag_governance_orders(plan)
        for a in gov_blocked:
            if a["action"] in ("FAIL_OPEN", "FAIL_OPEN_FORENSIC"):
                _notify_failopen(p["label"], "LAG quản trị (BANNED/forensic)", a["reason"])
            else:
                print(f"[{p['label']}] ⛔ LAG BỎ lệnh {a['ticker']} ({a['qty_before']:,} cp, "
                      f"{a['kind']}) — {a['reason']}")
        # ĐÒN BẨY MARGIN sleeve CAPIT (chính sách 2026-08-03, data/trading_rules.json →
        # capit_margin_lever, MẶC ĐỊNH enabled=false). Cấp cờ vay CHỈ cho lệnh mua CAPIT khi
        # artifact golive nói active=true; đồng thời GỠ mọi cờ vay lạ mà plan tự viết vào —
        # đó mới là lý do hàm này nằm ở cascade chứ không nằm ở nơi sinh plan. Đặt CUỐI để
        # nhìn thấy tập lệnh chung cuộc (lệnh đã bị các trần/gate loại thì không gắn cờ).
        plan, lever_adj = apply_capit_lever(plan, p["label"])
        for a in lever_adj:
            if a["action"] == "MARGIN_APPROVAL_REQUIRED":
                # Cổng NGƯỜI thứ hai (user chốt 2026-08-03): công tắc tổng `enabled=true` là
                # ĐIỀU KIỆN CẦN; mỗi ngày thật sự có vay còn cần 1 lần duyệt riêng cho đúng
                # ngày đó. Thiếu ⇒ phiên chạy vốn tự có, và phải nói to lý do ở đây.
                print(f"[{p['label']}] ⛔ ĐÒN BẨY BỊ GỠ — THIẾU DUYỆT RIÊNG NGÀY CÓ VAY: "
                      f"{a['reason']}")
            elif a["action"] == "LEVER_REFUSED_ARTIFACT_ACTIVE":
                print(f"[{p['label']}] ⚠️ ARTIFACT NÓI ĐÒN BẨY BẬT NHƯNG KHÔNG CẤP ĐƯỢC — "
                      f"{a['reason']}")
            elif a["action"] == "PLAN_SIZED_LEVERED_BUT_OFF":
                # Cảnh báo cấp-PLAN (không gắn với lệnh nào): plan đã sizing theo đòn bẩy
                # nhưng thực thi chạy bằng vốn tự có. Nếu không in dòng này thì triệu chứng
                # duy nhất là WAIT_CASH, trông y hệt thiếu tiền bình thường.
                print(f"[{p['label']}] ⚠️ ĐÒN BẨY TẮT NHƯNG PLAN ĐÃ SIZING THEO ĐÒN BẨY — "
                      f"{a['reason']}")
            elif a["action"] == "STRIPPED":
                print(f"[{p['label']}] ⛔ GỠ cờ đòn bẩy khỏi lệnh {a['ticker']} "
                      f"(f={a['lever_f']}, gói={a['loan_package_id']}) — {a['reason']}")
            else:
                print(f"[{p['label']}] 🔺 ĐÒN BẨY {a['action']} {a['ticker']}: f={a['lever_f']}, "
                      f"gói vay {a['loan_package_id']} — {a['reason']}")
        if not plan.orders:
            print(f"[{p['label']}] plan {plan_date} không có lệnh — bỏ qua")
            continue
        # Code-gate approval (2026-07-13): plan yêu cầu duyệt mà chưa duyệt → TỪ CHỐI
        # account này (account khác không liên quan vẫn chạy), exit code cuối ≠ 0 để
        # run_bot.sh/heartbeat/ops_health_check bắt được. Xét SAU filter_excluded_tickers
        # để "có lệnh" nghĩa là lệnh THẬT SỰ sắp được đặt.
        gate_reason = approval_block_reason(plan)
        if gate_reason:
            _alert_approval_block(p["label"], plan_date, gate_reason)
            approval_blocked.append(p["label"])
            continue
        if not _acquire_account_lock(p["label"], plan_date):
            print(f"[{p['label']}] ⚠ đã có tiến trình bot_execute.py khác đang xử lý "
                  f"{plan_date} (lock đang giữ) — bỏ qua, KHÔNG chạy trùng.")
            continue
        otp = otp_by_label.get(p["label"], otp_common)
        if cfg["mode"] == "live" and otp is None and not args.auto_otp:
            print(f"⚠ [{p['label']}] mode live chưa có --otp: nếu otp_token cache "
                  f"còn hạn vẫn chạy được, hết hạn lệnh sẽ bị từ chối.")
        broker = make_broker(cfg, otp=otp, profile=p).connect()
        if cfg["mode"] == "paper" and hasattr(broker, "set_fallback_refs"):
            broker.set_fallback_refs({o.ticker: o.ref_price for o in plan.orders})
        # CỔNG NGÀY GIAO DỊCH KHÔNG HƯỞNG QUYỀN (GDKHQ) — cưỡng chế MỘT hệ quy chiếu giá.
        # Mã có exright_date == plan_date thì ref_price PHẢI là giá tham chiếu chính thức của
        # phiên (DNSE q.ref, qua 5 cổng G1-G5), qty tính lại trên chính giá đó, trần dựng lại
        # trên chính giá đó; chốt không được ⇒ BỎ lệnh mã đó. Phải nằm SAU connect() (cần
        # q.ref + positions RAW sống) và TRƯỚC shadow-log/funding gate (Σ mua phải là tập lệnh
        # ĐÃ quy về hệ đúng). Ngày thường: 0 lệnh bị đụng, 0 lời gọi thêm.
        # Cơ chế + độ lớn đã đo (median 5,46%, max 50,0%): trading_bot/price_frame.py và
        # mike/agents/Taylor/research/exdate_order_pipeline_20260815/README.md.
        # User duyệt rollout hai bước 2026-08-15: một live shadow 2026-08-17 rồi mới bật vốn
        # thật. Shadow command chỉ ghi marker PENDING_ACCEPTANCE + report; lệnh accept riêng
        # mới chuyển sang ENABLED. Trước lúc đó, resolver cố ý từ chối: chỉ lệnh của mã GDKHQ
        # bị bỏ, mọi mã thường là NO-OP.
        _gdkhq_live = gdkhq_rollout_enabled()
        plan, ex_adj = apply_exdate_gate(
            plan, broker, plan_date,
            resolver=None if _gdkhq_live else gdkhq_pending_resolver)
        for a in ex_adj:
            if a["action"] == "BLOCKED":
                print(f"[{p['label']}] ⛔ GDKHQ BỎ lệnh {a['ticker']} "
                      f"({a.get('side')}, {a.get('qty_before')} cp) — {a['reason']}")
            elif a["action"] == "REPRICED":
                print(f"[{p['label']}] 🔁 GDKHQ quy hệ quy chiếu {a['ticker']}: {a['reason']}")
            elif a["action"] == "CALENDAR_FAIL":
                print(f"[{p['label']}] ⚠️⚠️ CỔNG GDKHQ KHÔNG CHẠY ĐƯỢC — {a['reason']}")
        if not _gdkhq_live and any(a.get("action") == "BLOCKED" for a in ex_adj):
            print(f"[{p['label']}] ℹ️ D1-D3 đang SHADOW_PENDING ({GDKHQ_ROLLOUT_STATE}); "
                  f"chỉ mã GDKHQ bị chặn tới khi shadow trace được nghiệm thu")
        if not plan.orders:
            print(f"[{p['label']}] plan {plan_date} không còn lệnh nào sau cổng GDKHQ — bỏ qua")
            continue
        # PREFLIGHT SỐNG cho lệnh ĐÒN BẨY — phải nằm SAU connect() (cần sổ broker sống) và
        # TRƯỚC shadow-log + Executor (shadow-log đo sức mua theo gói vay của lệnh, nên nó
        # phải thấy trạng thái đòn bẩy CHUNG CUỘC). Chỉ GỠ, không bao giờ cấp: neo NAV sống
        # (đóng khe artifact hai-trường) + đọc thật pp0Buy ở gói vay của lệnh. Không có lệnh
        # đòn bẩy nào ⇒ hàm trả rỗng, 0 dòng log, 0 lệnh gọi broker (mọi phiên thường lệ).
        plan, pf_adj = lever_live_preflight(
            plan, p["label"], broker, cfg["mode"],
            excluded_tickers=p.get("excluded_tickers"),
            offbook_vnd=p.get("manual_offbook_assets_vnd") or 0)
        for a in pf_adj:
            icon = {"LIVE_PREFLIGHT_OK": "🔎", "LIVE_PREFLIGHT_STRIP": "⛔",
                    "LIVE_PREFLIGHT_WARN": "⚠️", "LIVE_PREFLIGHT_SKIPPED": "ℹ️"}.get(a["action"], "•")
            print(f"[{p['label']}] {icon} PREFLIGHT ĐÒN BẨY {a['action']}: {a['reason']}")
        # GATE CỨNG cấp PLAN — Σ lệnh MUA (đã gồm phí) ≤ SỨC MUA THẬT `ppse.pp0Buy` đo SỐNG
        # tại ĐÚNG thời điểm thực thi (sau khi injector đêm trước đã trừ tiền xong; KHÔNG dùng
        # bất kỳ số cash nào trong plan JSON). Vá lỗ hổng khiến luật "Σ orders[] ≤ cash thực,
        # tự SHRINK" tái phạm 3 lần/15 ngày trong khi tầng duy nhất enforce nó là một shadow log
        # WARN_ONLY (`_log_plan_buying_power_shadow`, ĐÃ XOÁ 2026-09-27 — xem git log: mục đích
        # "tích luỹ ≥10 phiên trước khi bàn ACTIVE" hoàn thành chính bằng gate NÀY ở bb8583cc). Vượt ⇒ KHÔNG đặt BẤT KỲ lệnh nào của account này (thực thi một
        # phần chính là hành vi "list-rồi-đợi-tiền" mà luật cấm), báo to, exit ≠ 0. Đặt CUỐI
        # cascade: mọi bộ lọc/trần/đòn bẩy đã chốt nên Σ ở đây là tập lệnh THẬT SỰ sắp đặt.
        # Resume phải tính phần chưa khớp. Module funding chỉ dùng state khi đủ cùng phiên;
        # đọc lỗi/hỏng giữ nguyên qty gốc (fail-closed), không thể nới gate từ state mù.
        state_path = os.path.join(EXEC_DIR, f"exec_{p['label']}_{plan_date}_state.json")
        try:
            with open(state_path, encoding="utf-8") as sf:
                execution_state = json.load(sf)
        except Exception:
            execution_state = None
        fund = check_plan_funding(plan, broker, cfg["mode"], execution_state=execution_state)
        if fund["action"] == "BLOCK":
            _alert_funding_block(p["label"], plan_date, fund)
            funding_blocked.append(p["label"])
            continue
        if fund["action"] == "UNVERIFIED":
            # Không đo được sức mua nhưng Σ nằm trong cận ngoài → KHÔNG chặn (ca TV1 07-29
            # chứng minh đo-không-được xảy ra trên plan hợp lệ), nhưng phải nói to.
            print(f"[{p['label']}] ⚠️ FUNDING GATE CHƯA XÁC MINH ĐƯỢC: {fund['reason']}")
            _publish_bot_event("status", "PLAN_FUNDING_GATE_UNVERIFIED", {
                "account": p["label"], "plan_date": plan_date, "reason": fund["reason"],
                "need_vnd": fund["need_vnd"], "groups": fund["groups"]})
        elif fund["action"] == "OK":
            print(f"[{p['label']}] ✅ FUNDING GATE: {fund['reason']}")
        executors.append(Executor(plan, broker, cfg, shared=shared_fills))

    if not executors:
        if funding_blocked:
            print(f"⛔ {len(funding_blocked)} account bị FUNDING gate chặn "
                  f"({', '.join(funding_blocked)}), không account nào chạy — exit 3.")
            return 3
        if approval_blocked:
            print(f"⛔ {len(approval_blocked)} account bị approval gate chặn "
                  f"({', '.join(approval_blocked)}), không account nào chạy — exit 2.")
            return 2
        print(f"ℹ️ không có account nào có plan/lệnh cho {plan_date} — không phải lỗi, "
              f"chỉ là ngày không giao dịch. Thoát bình thường.")
        return 0

    run_session(executors, once=args.once, max_cycles=args.max_cycles,
                force_phase=args.force_phase)
    # Đối soát post-fill cho lệnh đã netted (fills đã chốt sau run_session). Audit + fail-loud.
    # Fail-loud = bus error NETTING_RECON_FAIL + Discord + Telegram (trong _alert_recon_failure);
    # bus error chỉ là bản ghi thô (ops_health_check KHÔNG xét event error — chỉ `question`;
    # daily retro đọc lại). Không đổi exit-code (side-effect lệnh đã xảy ra;
    # đây là AUDIT post-hoc, không nên đổi trạng thái thoát của tầng đặt lệnh live).
    recon_failed = _reconcile_net_fills(executors, net_adjustments, pre_net_refs, plan_date)
    if recon_failed:
        print(f"⚠️ netting reconciliation FAIL: {len(recon_failed)} account "
              f"({', '.join(recon_failed)}) — đã BÁO LOUD (bus/Discord/Telegram), cần người kiểm tra.")
    if approval_blocked:
        print(f"⛔ lưu ý: {len(approval_blocked)} account đã bị approval gate chặn đầu "
              f"phiên ({', '.join(approval_blocked)}) — exit 2 để giám sát bắt được.")
        return 2
    if funding_blocked:
        print(f"⛔ lưu ý: {len(funding_blocked)} account đã bị FUNDING gate chặn đầu "
              f"phiên ({', '.join(funding_blocked)}) — exit 3 để giám sát bắt được.")
        return 3
    return 0


if __name__ == "__main__":
    sys.exit(main())

