# -*- coding: utf-8 -*-
"""Executor — chạy xuyên phiên, thực thi TradePlan bằng các lệnh con nhỏ.

Đa tài khoản: mỗi account 1 Executor (state/journal riêng theo label), tất cả
chạy trong MỘT vòng lặp run_session() và dùng CHUNG sổ participation
(shared[ticker] = tổng KL bot đã khớp ở mã đó, mọi tài khoản cộng lại) —
quota ≤ max_participation × KL khớp lũy kế của mã tính trên TOÀN BỘ fleet,
tránh các tài khoản tự cạnh tranh đẩy giá.

Cơ chế mỗi parent order:
  • Tối đa 1 lệnh con sống tại 1 thời điểm (không bao giờ over-fill).
  • Mỗi slice_interval phút đặt 1 lệnh con: qty = min(còn lại, max_child_value/giá,
    quota tham gia còn lại của fleet).
  • Giá mua: ask (cross) hoặc bid+chase_ticks, nhưng KHÔNG vượt
    ref_plan×(1+max_chase_pct_buy) và trần sàn. Vượt → đặt nằm chờ tại trần đuổi.
  • Giá bán: bid, không thấp hơn ref_plan×(1−max_chase_pct_sell) và sàn.
  • Lệnh con treo quá slice_interval → hủy, vòng sau đặt lại theo giá mới.
  • Phiên ATC: phần bán còn sót quét ATC (config), phần mua mặc định bỏ.
  • File data/BOT_STOP xuất hiện → hủy mọi lệnh treo (mọi account) và thoát.

Trạng thái ghi liên tục → giết process giữa chừng chạy lại là resume tiếp.
"""

import csv
import datetime as dt
import glob
import json
import os
import re
import subprocess
import time
from zoneinfo import ZoneInfo

from .config import EXEC_DIR, STOP_FILE
from .plan import CHECK_FIELDS_AS_DICT, normalize_check_field
from .plan_funding_gate import _effective_loan_package

# Root of the Mike fleet (two levels up from trading_bot/).
_MIKE_ROOT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                          "mike")
_APPEND_EVENT = os.path.join(_MIKE_ROOT, "bin", "append_event.sh")


# ─── PLACE_FAIL có LỖI CẤU TRÚC: dừng thử lại sau N lượt liên tiếp ────────────────────
# Sự cố 2026-09-29 (kb/incidents/2026-09/2026-09-29-zalopay-sell-deal-not-found-loanpackage-1826.md):
# 6 mã ZaloPay trả HTTP 400 "deal not found" — lỗi KHÔNG tự lành — nhưng vòng poll thử lại
# 2.628 lượt trong 4h15 (~10 lượt/phút), không có điểm dừng: tốn quota API và nhấn chìm log.
# Ngưỡng 5: lỗi CẤU TRÚC giống hệt nhau 5 lượt LIÊN TIẾP không còn là nhiễu — ở nhịp thật đo
# được của sự cố (~10 lượt/phút) nó dừng trong ~30 giây thay vì cả phiên, mà vẫn đủ rộng để
# một ca đơn lẻ (vd bản đọc positions cũ 1 nhịp) tự hồi phục mà không bị chặn oan.
PLACE_FAIL_STRUCTURAL_LIMIT = 5


class _OrphanParent:
    """Đủ để `_journal` ghi ra một dòng parent_id MÁY ĐỌC ĐƯỢC cho parent chỉ còn trong state.

    `_journal` đọc `o.id` / `o.ticker` / `o.side` (+ `book`/`play_type` qua getattr). Parent
    nằm trong `state["parents"]` mà không còn trong `plan.orders` là trạng thái CÓ THẬT —
    `_load_state` chỉ THÊM vào `parents`, không bao giờ xoá. Truyền `None` cho `_journal` sẽ
    ghi ra dòng parent_id rỗng (arch-review 2026-09-29 vòng 3 F-C).
    """

    __slots__ = ("id", "ticker", "side")

    def __init__(self, pid):
        self.id, self.ticker, self.side = pid, "", ""

# Lỗi TẠM THỜI — thử lại là ĐÚNG, không bao giờ tính vào bộ đếm dừng. Nhận diện bằng BẰNG
# CHỨNG trong chính chuỗi lỗi (coding_guidelines §29: không đoán nguyên nhân), không bằng
# suy luận chung chung.
_PLACE_FAIL_TRANSIENT_MARKERS = (
    "timeout", "timed out", "time out", "temporarily", "try again", "rate limit",
    "too many requests", "connection", "connect", "reset by peer", "unreachable",
    "ssl", "read error", "eof occurred", "service unavailable", "gateway",
)


def _place_fail_structural(note):
    """True khi chuỗi lỗi PLACE_FAIL là lỗi CẤU TRÚC (gửi lại y hệt sẽ lại hỏng y hệt).

    Bằng chứng đọc được, không đoán:
      • `dnse_api.DNSEError` luôn mở đầu bằng `HTTP <status>: …` (dnse_api.py:304/309) ⇒
        lấy status THẬT từ chuỗi. Không có `HTTP <status>` ⇒ KHÔNG kết luận (lỗi mạng/
        ngoại lệ Python khác) ⇒ False, giữ nguyên retry như cũ.
      • 4xx = client/business reject: request sai với trạng thái sổ ⇒ CẤU TRÚC. Trừ 408
        (Request Timeout) và 429 (rate limit) — hai mã 4xx duy nhất mang nghĩa "thử lại sau".
      • 5xx = phía server ⇒ TẠM THỜI (DNSE có quirk trả 500 cho modify thành công).
      • Chuỗi chứa dấu hiệu tạm thời (`timeout`, `connection`, …) ⇒ TẠM THỜI, kể cả khi
        status là 4xx.
    """
    low = str(note or "").lower()
    if low.startswith("margin_not_approved"):
        return True
    if any(k in low for k in _PLACE_FAIL_TRANSIENT_MARKERS):
        return False
    m = re.search(r"http\s*(\d{3})", low)
    if not m:
        return False
    status = int(m.group(1))
    return 400 <= status < 500 and status not in (408, 429)


def _publish_bot_event(event_type: str, topic: str, payload: dict) -> None:
    """Push a bot event to the Mike fleet bus (fire-and-forget, never raises).

    event_type: "error" | "status" | "finding"
    topic: short slug, e.g. "STEP_FAIL" or "fill_lagging"
    payload: dict serialised to JSON

    TEST-MODE GUARD (2026-08-08): selfcheck/pytest runs constructing an Executor
    reach these call sites and used to write FAKE events onto the production bus
    labelled `agent_id=Mafee` (232 events counted on the bus across 08-03/04/05/07:
    149 LEVER_PACKAGE_UNAUTHORIZED + 83 dd-redflag-fill — retro-2026-08-07
    Pattern 1). Existing fields (account label, plan_date sentinel,
    strategy) are NOT reliable test signals (inconsistent across selfcheck files),
    so the gate is an explicit env var: selfchecks set MIKE_BOT_TEST_MODE=1;
    pytest sets PYTEST_CURRENT_TEST by itself.
    MIKE_BOT_TEST_EVENT_SINK (optional) = path to append the suppressed events to,
    so a test can still assert an event WOULD have fired.
    """
    if os.environ.get("MIKE_BOT_TEST_MODE") == "1" or os.environ.get("PYTEST_CURRENT_TEST"):
        sink = os.environ.get("MIKE_BOT_TEST_EVENT_SINK")
        if sink:
            try:
                with open(sink, "a", encoding="utf-8") as fh:
                    fh.write(json.dumps({"event_type": event_type, "topic": topic,
                                         "payload": payload}, ensure_ascii=False) + "\n")
            except Exception:
                pass
        return
    if not os.path.isfile(_APPEND_EVENT):
        return
    try:
        subprocess.Popen(
            [_APPEND_EVENT, "Mafee", event_type, topic, json.dumps(payload, ensure_ascii=False)],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            close_fds=True,
        )
    except Exception:
        pass
from .vn_market import (session_phase, tick_size, round_price, round_lot, LOT, now_ict,
                        normalize_price_vnd, is_holiday, SESSIONS)
from .brokers import qget
from .no_chase_ceiling import rule_a_in_force, check_ref_vs_live, RULE_A_REF_TOL_DEFAULT

# §16: neo TZ tường minh khi đổi ngày ICT ↔ epoch cho DNSE `ohlc` — `now_ict()` trả datetime
# NAIVE nên `.timestamp()` trần trụi sẽ diễn giải theo TZ của process (sai dưới cron/test).
ICT_TZ = ZoneInfo("Asia/Ho_Chi_Minh")

_GAP_Z_DOWN_THRESHOLD = -2.0  # gap_z < this on a BUY → full-speed 09:15-09:45

# Chờ kết quả đấu giá ATC sau khi vào CLOSED (aria-K) — xem `_await_postclose_fills`. Giờ ICT,
# so với `now_ict()` (naive ICT) ⇒ không phụ thuộc TZ của process (§16).
ATC_POSTCLOSE_DEADLINE = dt.time(14, 55)
ATC_POSTCLOSE_POLL_SEC = 15
SESSIONS_CLOSE = next(st for name, st, _end, _cont in SESSIONS if name == "CLOSED")  # 14:45


# Ngưỡng dò seam năm của _drop_year_seam_returns (hệ số Close/Price đổi tại ranh giới năm).
YEAR_SEAM_TOL_REL = 0.005    # 0,5% — dưới mức corp-action nhỏ nhất đáng kể (cổ tức ~1%)
YEAR_SEAM_TOL_TICK = 10.0    # bước giá 10đ ⇒ nhiễu làm tròn hệ số ≈ 10/Close


def _drop_year_seam_returns(tk, rets):
    """Bỏ (NaN) lợi suất vắt ranh giới năm khi hệ số điều chỉnh Close/Price đổi tại đó.

    `data/bq_cache/ticker/` chia file theo năm; file năm CŨ có thể kẹt hệ số corp-action
    cũ (đo 2026-12-05: SJS +56,7%, 32/1.264 mã lệch >0,5% ở 2023-12-29) ⇒ cặp
    (phiên cuối năm cũ → phiên đầu năm mới) mang một lợi suất GIẢ ⇒ rvol_20d phồng ⇒
    nới chase cap / làm cùn EXTREME. Trong CÙNG một file năm hệ số đồng nhất nên chỉ
    ranh giới năm mới cần soi.

    Không phân biệt được "cache cũ kẹt hệ số" với "ex-date THẬT rơi đúng phiên đầu năm"
    (cả hai đều làm Close/Price đổi tại ranh giới) ⇒ BỎ lợi suất đó trong cả hai trường
    hợp, không bao giờ thay bằng lợi suất Price (Price-return ở ex-date thật cũng giả).
    Mất 1 mẫu / 20 — tail(22) cho 21 lợi suất nên vẫn còn đủ 20.
    Ngưỡng = YEAR_SEAM_TOL_REL (0,5%) + nhiễu làm tròn Close YEAR_SEAM_TOL_TICK/min Close.
    Hệ số đổi nhỏ hơn ngưỡng ⇒ KHÔNG che (lợi suất giả ≤ ~0,5–1%). Thiếu Price/Price≤0 ⇒
    giữ nguyên như trước vá. Không có ranh giới năm trong cửa sổ ⇒ trả `rets` y nguyên.
    Ngưỡng bị selfcheck chặn CẢ HAI phía (gap_ref_seam_selfcheck.py E8 seam 2% phải bỏ,
    E9 lệch 0,3% ở Close ~30.000 phải giữ) — seam thật đo được 8,5–13% (ABI/GDA/MSH).
    """
    if "Price" not in tk.columns or len(tk) < 2:
        return rets
    yrs = tk["time"].dt.year.values
    close = tk["Close"].values
    price = tk["Price"].values
    out = rets.copy()
    for i in range(1, len(tk)):
        if yrs[i] == yrs[i - 1]:
            continue
        c0, c1, p0, p1 = close[i - 1], close[i], price[i - 1], price[i]
        if not (c0 > 0 and c1 > 0 and p0 > 0 and p1 > 0):
            continue
        tol = YEAR_SEAM_TOL_REL + YEAR_SEAM_TOL_TICK / min(c0, c1)
        if abs((c1 / p1) / (c0 / p0) - 1.0) > tol:
            out.iloc[i] = float("nan")
    return out


def _parse_hhmm(s):
    """'HH:MM' → dt.time."""
    h, m = s.split(":")
    return dt.time(int(h), int(m))


class Executor:

    def __init__(self, plan, broker, cfg, shared=None):
        self.plan = plan
        # Lớp phòng thủ THỨ HAI cho field check sai kiểu (sự cố POLL_FAIL 1:1-với-FILL
        # 2026-08-11→08-14 — xem trading_bot/plan.py::normalize_check_field). `load_plan()` đã
        # chuẩn hoá ở ranh giới nạp file, nhưng KHÔNG phải TradePlan nào cũng đi qua đó:
        # selfcheck (trước 2026-09-13 cả `bot_prepare_plan`/`V23Strategy`) dựng PlannedOrder thẳng trong bộ nhớ. Chuẩn
        # hoá MỘT LẦN tại đây (không phải mỗi lần đọc trong `_sync_fills`, chạy mỗi 20s) ⇒ mọi
        # chỗ sau đó — kể cả audit trail `state["parents"][id]["dcf_check"]` — thấy cùng một
        # kiểu. Idempotent + không mất thông tin nên gọi lại trên plan đã chuẩn hoá là vô hại.
        for _o in getattr(plan, "orders", None) or []:
            for _cf in CHECK_FIELDS_AS_DICT:
                setattr(_o, _cf, normalize_check_field(_cf, getattr(_o, _cf, None),
                                                       getattr(_o, "id", "")))
        self.broker = broker
        self.cfg = cfg
        self.label = plan.account
        self.shared = shared if shared is not None else {}   # ticker -> KL fleet đã khớp
        os.makedirs(EXEC_DIR, exist_ok=True)
        tag = f"{self.label}_{plan.plan_date}"
        self.state_file = os.path.join(EXEC_DIR, f"exec_{tag}_state.json")
        self.journal_file = os.path.join(EXEC_DIR, f"exec_{tag}_journal.csv")
        self.report_file = os.path.join(EXEC_DIR, f"exec_{tag}_report.md")
        self.orderbook_file = os.environ.get(
            "ORDER_BOOK_TEST_SINK",
            os.path.join(EXEC_DIR, f"orderbook_shadow_{tag}.jsonl"),
        )
        # Quan sát THUẦN của probe harness paper (probe_tick_log) — không đường nào đọc lại.
        self.probe_tick_file = os.environ.get(
            "PROBE_TICK_TEST_SINK",
            os.path.join(EXEC_DIR, f"probe_ticks_{tag}.csv"),
        )
        self._gap_ref = {}      # ticker -> {prior_close, rvol_20d}; loaded once at startup
        self._gap_z_cache = {}  # ticker -> gap_z or None (None = fail-safe, no override)
        self._last_gap_override = {}  # ticker -> gap_z; populated when override fires this tick
        self._expvol_logged = set()   # (order id, ngày) đã ghi journal EXPVOL_PACING — 1 lần/
                                      # parent/phiên. `_child_qty` chạy từ CẢ `_place_slices`
                                      # LẪN `_would_be_unchanged` mỗi chu kỳ 20s ⇒ không chặn
                                      # thì journal ngập vô ích (cùng lý do `_hybrid_deferred`).
        self._expvol_shadow_logged = set()  # (order id, 'YYYY-MM-DD HH:MM') đã ghi EXPVOL_SHADOW.
                                      # Khoá THEO PHÚT (không theo ngày như `_expvol_logged`):
                                      # đây là chuỗi thời gian dùng để ĐO — 1 điểm/phút là độ
                                      # phân giải cần; nhưng vẫn phải chặn 2 lời gọi `_child_qty`
                                      # trong CÙNG chu kỳ 20s ghi thành 2 quan sát, vì đếm trùng
                                      # sẽ thổi phồng N của chính paper trial này.
        self._hybrid_deferred = set()  # order id đã ghi journal HYBRID_DEFER (1 lần/parent mỗi
                                       # lần chạy process — không bền qua restart, cố ý: chỉ là
                                       # dòng quan sát, không phải state điều khiển)
        self._extreme_defer_poll = {}  # ticker -> `now` của lần poll EXTREME **THÀNH CÔNG** gần
                                       # nhất TRONG LÚC HOÃN (lần quote lỗi KHÔNG đóng dấu — nếu
                                       # không, 1 quote lỗi tiêu trọn cửa sổ throttle mà bộ đếm
                                       # 2-poll không nhích; chỉ dùng cho throttle, không phải
                                       # state điều khiển) — xem `extreme_defer_poll_sec`
        self._extreme_state = {}      # ticker -> {"n": confirm-count, "until": iso}; EXTREME-regime gate
        self._extreme_cache = {}      # (ticker, now) -> bool; memoise _extreme_regime_raw so a
                                       # cycle where BOTH _cancel_stale (via _would_be_unchanged)
                                       # AND _place_slices ask only mutates the 2-poll counter once
        # (cache giá đóng phiên trước đã GỠ 2026-08-15: cổng luật A nay đọc `q.ref` từ chính
        #  quote đã lấy sẵn ở call-site, không còn lời gọi `ohlc` riêng nào để phải cache.)
        self._rule_a_blocked = set()  # (ticker, check) đã bắn event bus — 1 lần/mã/loại lỗi mỗi
                                       # lần chạy; journal vẫn ghi mọi chu kỳ (rẻ, tại chỗ), chỉ
                                       # kênh bus mới bị chặn lặp.
        self._load_gap_ref_data()
        # ticker -> ADV20 causal (giá trị giao dịch VND, TỔNG cả fleet) cho lệnh CAPIT.
        # Rỗng {} = không phải phiên CAPIT, hoặc artifact thiếu/stale → _child_qty tự
        # fail-safe về guard realtime cũ. Xem _load_capit_adv20_basis().
        self._capit_adv20_vnd = self._load_capit_adv20_basis()
        # ticker -> ADV20 (adv_ref_vnd) cho lệnh DISCRETIONARY_SPECIAL — nguồn KHÁC CAPIT:
        # đọc từ state file riêng của từng case (state_<TICKER>_<account>.json). Rỗng/thiếu
        # → cùng fail-safe về guard realtime cũ. Xem _load_discretionary_adv20_basis().
        self._disc_adv20_vnd = self._load_discretionary_adv20_basis()
        self.state = self._load_state()
        # PHẢI gọi SAU `self.state = …`: _clear_place_blocks ghi journal, và `_journal` đọc
        # `self.state["parents"]`. Gọi từ trong _load_state (bản 82732a05) làm __init__ ném
        # AttributeError ở MỌI lần resume có cờ chặn ⇒ chết cả phiên chiều của account —
        # arch-review 2026-09-29 vòng 3 F-A (đã tái lập). State MỚI không có parent nào mang
        # cờ nên gọi vô điều kiện ở đây là no-op, không cần biết nhánh nào vừa chạy.
        self._clear_place_blocks(self.state)
        self._step_fail_count = 0   # consecutive STEP_FAIL counter for escalation

    @staticmethod
    def _is_capit_buy(o):
        return (o.book or "").upper() == "CAPIT" and (o.side or "").lower() == "buy"

    def _load_capit_adv20_basis(self, status_path=None):
        """ticker -> ADV20 causal (giá trị giao dịch VND, TỔNG cả fleet) cho lệnh CAPIT.

        Đọc cùng artifact mà plan.cap_capit_orders() dùng (data/golive_v23_status.json).
        ADV20_vnd = capit_adv_caps_total[t] / (capit_adv_x · capit_adv_d) — đảo ngược đúng
        công thức golive_recommend_v23.py:132 (cap_vnd = X·ADV20·D), KHÔNG tính lại khác đi.
        Dùng caps_TOTAL (không chia account) vì self.shared = KL fleet đã khớp trên MỌI
        account, khớp đúng ngữ nghĩa guard fleet-level trong _child_qty.

        FAIL-SAFE (trả {} → _child_qty tự lùi về guard realtime cũ, KHÔNG mua vô hạn):
        không có lệnh CAPIT buy / thiếu file / signal_date artifact ≠ plan (artifact cũ) /
        thiếu capit_adv_caps_total / thiếu-sai capit_adv_x·d. Đây là lớp phòng thủ THỨ HAI:
        cap_capit_orders() đã CHẶN lệnh CAPIT ở tầng plan khi artifact hỏng trước khi tới đây.
        """
        if not any(self._is_capit_buy(o) for o in self.plan.orders):
            return {}
        from .config import WORKDIR
        path = status_path or os.path.join(WORKDIR, "data", "golive_v23_status.json")
        try:
            with open(path, encoding="utf-8") as f:
                st = json.load(f)
            if (st.get("signal_date") and self.plan.signal_date
                    and st["signal_date"] != self.plan.signal_date):
                return {}
            caps_total = st.get("capit_adv_caps_total") or {}
            x = st.get("capit_adv_x")
            d = st.get("capit_adv_d")
            if not (isinstance(x, (int, float)) and isinstance(d, (int, float))
                    and x > 0 and d > 0):
                return {}
            out = {}
            for t, v in caps_total.items():
                if isinstance(v, (int, float)) and v > 0:
                    out[t] = float(v) / (x * d)     # = ADV20_vnd
            return out
        except Exception:
            return {}

    @staticmethod
    def _is_discretionary_special_buy(o):
        return (o.book or "").upper() == "DISCRETIONARY_SPECIAL" and (o.side or "").lower() == "buy"

    def _load_discretionary_adv20_basis(self, base_dir=None):
        """ticker -> ADV20 (adv_ref_vnd, VND) cho lệnh DISCRETIONARY_SPECIAL buy.

        Đọc adv_ref_vnd từ state file RIÊNG của từng case theo quy ước playbook
        lowliq_execution_playbook_20260724.md: data/trade_plans/discretionary/
        state_<TICKER>_<account>.json. TỔNG QUÁT — không hardcode TV1; case sau (DGC/…)
        đăng ký state cùng convention là tự được nhận diện.

        Nguồn ADV20 KHÁC CAPIT: CAPIT lấy từ golive_v23_status.json (fleet-level, chia đảo
        ngược từ cap_vnd), còn DISCRETIONARY_SPECIAL lấy adv_ref_vnd đã đo sẵn trong state.
        adv_ref_vnd là turnover 1 phiên (median 20 phiên), dùng CHUNG ngữ nghĩa với ADV20
        CAPIT trong _child_qty (floor = max_participation × ADV20 / px).

        FAIL-SAFE (bỏ qua ticker → _child_qty tự lùi về guard %KL-ngày cũ, KHÔNG mua vô hạn):
        không có lệnh DISCRETIONARY_SPECIAL buy / thiếu file state / thiếu-sai adv_ref_vnd /
        state không có (order phát sinh thủ công không đăng ký playbook) → ticker vắng khỏi
        dict → nhánh elif q.day_volume cũ áp dụng như trước (không crash).
        """
        disc_orders = [o for o in self.plan.orders if self._is_discretionary_special_buy(o)]
        if not disc_orders:
            return {}
        from .config import WORKDIR
        base = base_dir or os.path.join(WORKDIR, "data", "trade_plans", "discretionary")
        out = {}
        for o in disc_orders:
            path = os.path.join(base, f"state_{o.ticker}_{self.label}.json")
            try:
                with open(path, encoding="utf-8") as f:
                    st = json.load(f)
                v = st.get("adv_ref_vnd")
                if isinstance(v, (int, float)) and v > 0:
                    out[o.ticker] = float(v)
            except Exception:
                continue
        return out

    def _adv20_basis_for(self, o):
        """ADV20 (turnover VND) cho lệnh cần pacing theo ADV20 thay vì %KL-ngày, hoặc None.

        None → KHÔNG phải lệnh cần ADV20-pacing (CAPIT/DISCRETIONARY_SPECIAL buy), HOẶC
        thiếu nguồn ADV20 → _child_qty fail-safe về guard %KL-ngày thật (KHÔNG mua vô hạn).
        Route theo book để 2 nguồn ADV20 (CAPIT vs DISCRETIONARY_SPECIAL) không lẫn nhau.
        """
        if self._is_capit_buy(o):
            return self._capit_adv20_vnd.get(o.ticker)
        if self._is_discretionary_special_buy(o):
            return self._disc_adv20_vnd.get(o.ticker)
        return None

    # ------------------------------------------------------------ state/journal

    def _load_state(self):
        if os.path.exists(self.state_file):
            with open(self.state_file, encoding="utf-8") as f:
                st = json.load(f)
            if st.get("plan_created_at") == self.plan.created_at:
                print(f"[exec:{self.label}] resume từ {self.state_file}")
                st.setdefault("exchange_override", {})  # state cũ (trước fix) chưa có key này
                # Reconcile: plan.orders có thể ĐÔNG hơn state cũ nếu 1 fail-safe (vd
                # cap_capit_orders) đã loại tạm vài order khi state được tạo lần đầu rồi sau
                # đó plan đầy đủ trở lại mà created_at KHÔNG đổi (incident ZaloPay 2026-07-21).
                # Backfill parent MỚI đúng format fresh-state cho order còn thiếu — KHÔNG động
                # vào parent đã tồn tại (giữ nguyên filled/done/children đã ghi nhận).
                st.setdefault("parents", {})
                for o in self.plan.orders:
                    st["parents"].setdefault(o.id, {"filled": 0, "done": False,
                                                    "atc_sent": False, "children": [],
                                                    "last_slice_ts": None,
                                                    "dcf_check": o.dcf_check})
                return st
            print(f"[exec:{self.label}] ⚠ plan đã đổi so với state cũ — state mới")
            # Tạm dừng đòn bẩy sống qua việc đổi plan trong CÙNG ngày (state file theo ngày; ngày
            # sau lớp chặn là MARGIN_NOT_APPROVED ở brokers).
            if st.get("plan_date") == self.plan.plan_date and st.get("_lever_paused"):
                carried = {"_lever_paused": st["_lever_paused"]}
            else:
                carried = {}
        else:
            carried = {}
        return {**carried, "plan_date": self.plan.plan_date,
                "plan_created_at": self.plan.created_at,
                "px_hist": {},          # ticker -> [[ts, last], …] phục vụ r15 (dip-cross)
                "exchange_override": {},  # ticker -> "HOSE"|"HNX" học được sau 1 lần bị từ chối
                                          # tick-size (xem _is_invalid_tick_lot + _place_slices)
                "parents": {o.id: {"filled": 0, "done": False, "atc_sent": False,
                                   "children": [], "last_slice_ts": None,
                                   "dcf_check": o.dcf_check}  # audit trail Pha 2 DCF
                            for o in self.plan.orders}}

    def _clear_place_blocks(self, st):
        """Xoá cờ `place_blocked` khi TIẾN TRÌNH MỚI khởi động (resume state cùng plan).

        `place_blocked` (xem `_count_place_fail`) sống trong state.json, mà state.json được
        resume nguyên si khi `plan_created_at` không đổi — `run_bot.sh` khởi động lại lúc
        13:00 chính là ca đó. Nếu không xoá, cờ thành chặn VĨNH VIỄN và lối thoát duy nhất là
        sửa tay state.json.

        Đo trên journal THẬT (arch-review 2026-09-29 F1 replay mọi `exec_*_journal.csv`), cơ
        chế "chặn vĩnh viễn" sẽ giữ chết 20 lệnh mà thực tế ĐÃ KHỚP sau mốc bị chặn:
          • 2026-07-06 SpaceX: 11 lệnh bán chặn 09:16-09:30 vì `Trade quantity not enough`
            (T+2 chỉ sellable từ phiên CHIỀU) → khớp hết 13:00-13:08.
          • 2026-08-10 ZaloPay: 8 lệnh bán chặn 09:51 vì `deal not found` — ĐÚNG lớp lỗi của
            sự cố này — → hot-fix + restart → khớp hết 10:35.
          • 2026-07-28 SpaceX: 1 lệnh mua chặn 13:44 (`loanPackageId is required`) → khớp 14:13.
        Cả ba đều là "người sửa nguyên nhân rồi khởi động lại" — đúng quy trình cần hồi phục
        được. Vì vậy cờ chặn chỉ có phạm vi TIẾN TRÌNH: nó cắt vòng retry vô hạn TRONG phiên
        chạy, không phải bản án cho cả ngày.
        """
        by_id = {o.id: o for o in self.plan.orders}
        for pid, ps in sorted((st.get("parents") or {}).items()):
            if not ps.get("place_blocked"):
                continue
            prev_note = ps.get("place_fail_note") or ""
            ps.pop("place_blocked", None)
            ps.pop("place_blocked_ts", None)
            ps["place_fail_streak"] = 0
            ps["place_fail_note"] = ""
            # MỘT dòng cho MỖI parent, `o` truyền vào để cột parent_id/ticker của journal có
            # giá trị MÁY ĐỌC ĐƯỢC. Nhồi danh sách id vào `note` văn xuôi thì mọi logic hạ cấp
            # per-parent về sau buộc phải parse tiếng Việt (§28) — arch-review R2.
            # Tên sự kiện cố ý KHÔNG chứa "FAIL": execution_quality_review.py đếm mọi event
            # khớp `FAIL|ERROR|REJECT` là lỗi, một lần PHỤC HỒI không phải lỗi.
            o = by_id.get(pid)
            if o is None:
                # Parent còn trong state mà KHÔNG còn trong plan: _load_state chỉ THÊM vào
                # `parents`, không bao giờ xoá (ca cap_capit_orders 2026-07-21). `_journal`
                # lấy parent_id/ticker từ `o` ⇒ o=None ghi ra dòng parent_id RỖNG, đúng cái
                # §28 mà dòng này sinh ra để tránh. Shim chỉ mang ID — arch-review vòng 3 F-C.
                o = _OrphanParent(pid)
            self._journal("PLACE_BLOCK_CLEARED", o, note=(
                f"tiến trình mới → gỡ chặn (lỗi cũ: {prev_note}). Nếu nguyên nhân CHƯA được "
                f"sửa, lệnh này sẽ lại bị dừng sau {PLACE_FAIL_STRUCTURAL_LIMIT} lượt."))

    def seed_shared(self):
        """Khôi phục sổ participation fleet khi resume.

        Bất biến: shared[ticker] = Σ (qty nếu child đang sống & chưa release,
        ngược lại = filled) — tức KL đã khớp + KL đang TREO (reservation),
        để account khác không vượt quota trong lúc lệnh chưa khớp.
        """
        for o in self.plan.orders:
            for c in self.state["parents"][o.id]["children"]:
                live = c["status"] == "open" and not c.get("released")
                add = c["qty"] if live else c.get("filled", 0)
                if add:
                    self.shared[o.ticker] = self.shared.get(o.ticker, 0) + add

    def _release_child(self, ticker, c):
        """Nhả phần reservation chưa khớp khi child đóng (hủy/từ chối/khớp hết)."""
        if not c.get("released"):
            c["released"] = True
            unfilled = c["qty"] - c.get("filled", 0)
            if unfilled:
                self.shared[ticker] = self.shared.get(ticker, 0) - unfilled

    def _save_state(self):
        # Atomic write (tmp + os.replace): _save_state() now runs far more often (right
        # after every place_order, not just once per cycle — see _ghost_tickers), so a
        # kill mid-write is more likely to be hit; a direct overwrite could truncate
        # state.json exactly when the idempotency guard needs it most. os.replace is a
        # single atomic rename on POSIX — readers always see either the old or new file,
        # never a partial one.
        tmp = self.state_file + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(self.state, f, indent=2, ensure_ascii=False)
        os.replace(tmp, self.state_file)

    def _journal(self, event, o=None, child_oid="", qty="", price="", note=""):
        # `book`/`play_type` (P0 book-tagging, 2026-08-04): tag sổ TẠI THỜI ĐIỂM khớp, để
        # dựng lại được vị thế theo book (PARK/LAG/CAPIT/...) mà không phải suy luận theo tên
        # mã — suy-luận-theo-tên đã sai thật với VPB (nằm cả LAG lẫn PARK). Nguồn là
        # PlannedOrder.book/.play_type đã có sẵn (plan.py:24-25), không đổi plan, không đụng
        # đường đặt lệnh. Ghi ở đây (không ở chỗ gọi) ⇒ MỌI event được tag đồng nhất.
        # ⚠️ Chèn TRƯỚC `note`: `note` là trường tự do có thể chứa dấu phẩy, giữ nó ở cột
        # cuối là quy ước của file này; đồng thời chỉ số cột 0-8 giữ nguyên nên các reader
        # positional hiện có (row[1] == event) không vỡ. Journal CŨ có 10 cột, journal MỚI
        # có 12 ⇒ reader phải dùng csv.DictReader + row.get("book", ""), không đọc theo vị trí.
        new = not os.path.exists(self.journal_file)
        # File ĐANG MỞ DỞ do bản code CŨ tạo (10 cột) — chỉ xảy ra khi executor khởi động lại
        # giữa phiên ngay sau khi deploy thay đổi này. Ghi 12 giá trị dưới một header 10 cột sẽ
        # làm cả file lệch cột (DictReader đọc `note` thành `book`) ⇒ giữ nguyên layout CŨ cho
        # đúng file đó. Hệ quả: phiên đó không có tag ⇒ park_holdings coi là chưa xác định
        # (UNVERIFIED) và L1 tự chặn — fail-safe, không phải im lặng sai.
        legacy = False
        if not new:
            try:
                with open(self.journal_file, newline="", encoding="utf-8") as rf:
                    legacy = "book" not in (next(csv.reader(rf), []) or [])
            except (OSError, StopIteration):
                legacy = False
        with open(self.journal_file, "a", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            if new:
                w.writerow(["ts", "event", "parent_id", "ticker", "side",
                            "child_oid", "qty", "price", "filled_total",
                            "book", "play_type", "note"])
            ps = self.state["parents"].get(o.id) if o else None
            row = [now_ict().isoformat(timespec="seconds"), event,
                   o.id if o else "", o.ticker if o else "",
                   o.side if o else "", child_oid, qty, price,
                   ps["filled"] if ps else ""]
            if not legacy:
                row += [(getattr(o, "book", "") or "") if o else "",
                        (getattr(o, "play_type", "") or "") if o else ""]
            w.writerow(row + [note])

    def _order_book_shadow(self, o, q, child_oid, qty, price, cross, baseline_note,
                           order_attempt_epoch_ms):
        """Ghi một observation order-book v1; tuyệt đối không trả giá/KL/quyết định cho caller.

        Policy KEEP/REDUCE/DEFER chỉ là khuyến nghị shadow. Snapshot thiếu/cũ/lỗi luôn KEEP
        (fail-open về baseline). File JSONL riêng tránh làm phình journal kế toán dùng chung.
        """
        try:
            if not self.cfg.get("order_book_shadow_enabled", False):
                return
            if os.environ.get("MIKE_BOT_TEST_MODE") == "1" and not os.environ.get("ORDER_BOOK_TEST_SINK"):
                return
            # Selfcheck/tickcheck fixtures dùng account tag "selfcheck-*"/"tickcheck-*" +
            # plan_date sentinel "2099-01-01" >= ORDER_BOOK_START → lọt qua guard ngày ở dưới
            # và ghi rác vào EXEC_DIR thật. Cùng cơ chế lọc với order_book_shadow_probe.py.
            if self.label.startswith(("selfcheck-", "tickcheck-")):
                return
            # Cửa sổ trial: chỉ ghi từ ngày bắt đầu chương trình paper (registry
            # `order_book_execution_shadow`.start = 2026-08-18). `order_book_shadow_probe.py`
            # lọc quan sát theo ĐÚNG mốc này (cùng biến `ORDER_BOOK_START`) — áp cùng một luật
            # ở NGUỒN GHI để artifact trên đĩa và mẫu được đếm không thể lệch nhau, và để những
            # phiên chạy trước ngày bắt đầu không đẻ ra quan sát nửa vời nằm ngoài mẫu.
            if str(self.plan.plan_date) < os.environ.get("ORDER_BOOK_START", "2026-08-18"):
                return
            snap = getattr(q, "l2_snapshot", None) or {}
            cap_ms = snap.get("captured_epoch_ms")
            latency_ms = (max(0, int(order_attempt_epoch_ms - cap_ms))
                          if isinstance(cap_ms, (int, float)) else None)
            source_age = snap.get("source_age_ms")
            max_age = int(self.cfg.get("order_book_snapshot_max_age_ms", 5000))
            source_ok = (snap.get("source_time_status") == "ok"
                         and isinstance(source_age, (int, float)) and 0 <= source_age <= max_age)
            latency_ok = isinstance(latency_ms, int) and latency_ms <= max_age

            bids, offers = snap.get("bids") or [], snap.get("offers") or []
            bid = bids[0].get("price") if bids else None
            ask = offers[0].get("price") if offers else None
            touch = offers[0] if o.side == "buy" and offers else (bids[0] if bids else {})
            touch_qty = touch.get("quantity")
            spread = ask - bid if isinstance(ask, (int, float)) and isinstance(bid, (int, float)) else None
            mid = (ask + bid) / 2 if spread is not None else None
            tick = tick_size(mid, symbol=o.ticker, exchange=getattr(q, "exchange", "HOSE")) if mid else None
            spread_ticks = spread / tick if spread is not None and tick else None
            depth_ratio = (float(touch_qty) / qty
                           if isinstance(touch_qty, (int, float)) and qty else None)
            bid_qty = bids[0].get("quantity") if bids else None
            ask_qty = offers[0].get("quantity") if offers else None
            denom = ((bid_qty or 0) + (ask_qty or 0)
                     if isinstance(bid_qty, (int, float)) and isinstance(ask_qty, (int, float)) else 0)
            imbalance = (bid_qty - ask_qty) / denom if denom else None
            microprice = ((ask * bid_qty + bid * ask_qty) / denom
                          if denom and isinstance(bid, (int, float)) and isinstance(ask, (int, float)) else None)
            depth_bid_10 = sum(float(x.get("quantity") or 0) for x in bids)
            depth_ask_10 = sum(float(x.get("quantity") or 0) for x in offers)
            levels_ok = (isinstance(bid, (int, float)) and isinstance(ask, (int, float))
                         and ask >= bid and isinstance(touch_qty, (int, float))
                         and touch_qty >= 0 and spread_ticks is not None)
            units_ok = snap.get("price_unit") == "VND" and snap.get("quantity_unit") == "shares"
            valid = bool(levels_ok and source_ok and latency_ok and units_ok)

            recommendation, reason, shadow_qty = "KEEP", "baseline", qty
            if not valid:
                reason = "invalid_or_stale_snapshot_fail_open"
            elif (spread_ticks >= float(self.cfg.get("order_book_defer_spread_ticks", 4.0))
                  and depth_ratio is not None
                  and depth_ratio < float(self.cfg.get("order_book_defer_depth_ratio", 0.5))):
                recommendation, reason, shadow_qty = "DEFER", "wide_spread_and_thin_touch", 0
            elif (spread_ticks >= float(self.cfg.get("order_book_reduce_spread_ticks", 2.0))
                  and depth_ratio is not None
                  and depth_ratio < float(self.cfg.get("order_book_reduce_depth_ratio", 1.0))):
                recommendation, reason = "REDUCE", "spread_and_touch_depth"
                shadow_qty = max(0, round_lot(qty / 2))

            rec = {
                "schema_version": "orderbook_execution_v1",
                "policy_version": self.cfg.get("order_book_shadow_policy_version", "spread_depth_v1"),
                # KHOÁ NỐI immutable, có `plan_date` ở giữa (account:ngày:parent:child): probe
                # gộp MỌI file của MỌI ngày rồi dedup theo `trace_id`, mà `o.id` chỉ do plan
                # sinh ra nên KHÔNG có gì bảo đảm nó duy nhất xuyên ngày. Thiếu ngày ⇒ hai quan
                # sát của hai phiên khác nhau có thể đè nhau và N tụt xuống lặng lẽ — đúng loại
                # hỏng mà cả chương trình này đang phải sửa.
                "trace_id": f"{self.label}:{self.plan.plan_date}:{o.id}:{child_oid}",
                "recorded_at": now_ict().isoformat(timespec="milliseconds"),
                "account": self.label, "plan_date": self.plan.plan_date,
                "parent_id": o.id, "child_oid": str(child_oid), "ticker": o.ticker,
                "side": o.side, "book": getattr(o, "book", "") or "",
                "baseline": {"qty": qty, "price": price, "cross": bool(cross),
                             "decision_note": baseline_note or ""},
                "shadow": {"recommendation": recommendation, "reason": reason,
                            "qty": shadow_qty},
                "snapshot_valid": valid,
                "latency_snapshot_to_order_ms": latency_ms,
                # `touch_qty` = KL Ở PHÍA MÌNH TIÊU THỤ (buy → offers[0], sell → bids[0]) — đó là
                # thanh khoản thật sự khả dụng cho lệnh con này. Ghi kèm CẢ HAI mức 1
                # (`bid_qty`/`ask_qty`) để nếu sau này muốn đọc "depth" theo quy ước phía ĐỐI
                # DIỆN (KL đang xếp cùng chiều mình, tức vị trí hàng đợi khi kê lệnh chờ) thì
                # dựng lại được offline từ chính bản ghi, không phải chạy lại trial.
                "features": {"bid": bid, "ask": ask, "mid": mid, "spread": spread,
                             "spread_ticks": spread_ticks, "touch_qty": touch_qty,
                             "touch_side": "offer" if o.side == "buy" else "bid",
                             "bid_qty": bid_qty, "ask_qty": ask_qty,
                             "touch_depth_ratio": depth_ratio, "microprice": microprice,
                             "imbalance_top": imbalance, "depth_bid_10": depth_bid_10,
                             "depth_ask_10": depth_ask_10},
                "snapshot": snap,
                "behavior_contract": "LOG_ONLY_NO_BROKER_PATH",
            }
            os.makedirs(os.path.dirname(self.orderbook_file), exist_ok=True)
            with open(self.orderbook_file, "a", encoding="utf-8") as fh:
                fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
        except Exception:
            # Telemetry nằm trên đường tiền thật: mọi lỗi phải rơi về baseline hiện hữu.
            return

    # ------------------------------------------------------------ pricing/sizing

    def _record_prices(self, now, phase):
        """Lấy mẫu giá last mỗi px_sample_sec cho các mã còn lệnh → px_hist (tính r15).
        get_quote có TTL cache 3s nên chi phí ~1 call/phút/mã.

        Probe harness paper (`probe_linger_min` > 0, xem config.py): mẫu được lấy cho CẢ parent
        đã `done`. Không đổi hành vi đặt lệnh — parent done không bao giờ được `_place_slices`
        xét tới; đây thuần là mở rộng chuỗi quan sát để `_r15` có đủ lịch sử. Cổng LIVE tắt
        ⇒ nhánh này không tồn tại với account thật."""
        if phase in ("PRE", "CLOSED"):
            return
        linger = self._probe_linger_on()
        hist = self.state.setdefault("px_hist", {})
        keep_from = (now - dt.timedelta(minutes=40)).isoformat(timespec="seconds")
        for o in self.plan.orders:
            if self.state["parents"][o.id]["done"] and not linger:
                continue
            h = hist.setdefault(o.ticker, [])
            if h and (now - dt.datetime.fromisoformat(h[-1][0])).total_seconds() \
                    < self.cfg["px_sample_sec"]:
                continue
            q = self.broker.get_quote(o.ticker)
            if q and q.ok() and q.last:
                h.append([now.isoformat(timespec="seconds"), q.last])
                hist[o.ticker] = [s for s in h if s[0] >= keep_from]
                self._probe_tick_log(o, q, now)

    # ------------------------------------------------- probe harness (PAPER only)

    def _probe_linger_on(self):
        """Harness kéo dài phiên có được BẬT cho account này không.

        BA chốt, mỗi chốt tự nó đủ để tắt — KHÔNG chốt nào lồng trong chốt nào (quant-skeptic
        2026-08-19 bác đúng bản đầu: khi viết `live_gate and mode != "paper"` thì đặt
        `probe_linger_live_gate=False` ở override của MỘT account live là bỏ qua luôn cả phép
        kiểm `mode` — một dòng cấu hình sai, không phải hai hỏng hóc độc lập):
          1. `probe_linger_min` > 0 (rác/không parse được ⇒ tắt, không raise)
          2. `mode == "paper"` — CỨNG, KHÔNG cấu hình nào bỏ qua được
          3. `probe_linger_live_gate` phải True — `.get(..., True)` ⇒ thiếu khoá = BẬT cổng
             (fail-safe, không mở toang)

        ⚠️ Ngữ nghĩa chốt 3 KHÁC `fill_timing_live_gate` một cách CỐ Ý. Ở đó `False` = "cho
        phép chạy trên tiền thật" vì cơ chế kia có công dụng live. Đây là DỤNG CỤ ĐO của
        paper — không có công dụng live nào chính đáng — nên `False` = **tắt hẳn harness**,
        không bao giờ là "mở sang live". Muốn tắt harness thì đặt cờ này False hoặc
        `probe_linger_min=0`; không có đường nào bật nó trên account live."""
        try:
            mins = float(self.cfg.get("probe_linger_min", 0) or 0)
        except (TypeError, ValueError):
            return False
        if mins <= 0:
            return False
        if self.cfg.get("mode") != "paper":
            return False
        if not self.cfg.get("probe_linger_live_gate", True):
            return False
        return True

    def _probe_linger_active(self, now, phase):
        """True = đã khớp hết nhưng còn trong cửa sổ lấy mẫu ⇒ giữ phiên sống.

        Mốc `until` đóng dấu MỘT LẦN (lưu vào state, bền qua restart giữa phiên) nên linger
        không tự gia hạn vô hạn: process khởi động lại vẫn kết thúc đúng mốc cũ.

        Chỉ linger trong phiên KHỚP LIÊN TỤC. Hai lý do, không phải cho gọn: (a) ngoài phiên
        liên tục giá đứng im nên mẫu vô nghĩa — r15 sẽ đọc ra 0% giả; (b) cron `pkill` 11:32
        dừng paper main qua trưa, nếu còn linger lúc đó process bị giết giữa chừng và
        `write_report()` không bao giờ chạy. Dừng đúng lúc 11:30 ⇒ phiên tự kết thúc sạch."""
        if not self._probe_linger_on():
            return False
        if phase not in ("MORNING", "AFTERNOON"):
            return False
        until = self.state.get("_probe_linger_until")
        if not until:
            until = (now + dt.timedelta(
                minutes=float(self.cfg["probe_linger_min"]))).isoformat(timespec="seconds")
            self.state["_probe_linger_until"] = until
            self._journal("PROBE_LINGER_START",
                          note=f"mọi parent đã khớp — giữ phiên lấy mẫu giá tới {until} "
                               f"(harness paper, KHÔNG đặt lệnh)")
        try:
            if now < dt.datetime.fromisoformat(until):
                return True
        except (TypeError, ValueError):
            return False        # state rác → kết thúc phiên như cũ (fail-safe)
        if not self.state.get("_probe_linger_ended"):
            self.state["_probe_linger_ended"] = True
            self._journal("PROBE_LINGER_END", note="hết cửa sổ lấy mẫu → kết thúc phiên")
        return False

    def _probe_tick_log(self, o, q, now):
        """Ghi 1 dòng quan sát tại đúng giây executor còn sống: khoảng cách tới SÀN so với
        `extreme_band`, và r15 so với ngưỡng −extreme_move_z × rvol_20d.

        Đây là câu trả lời trực tiếp cho việc checkpoint 2026-08-19 chỉ suy được gián tiếp từ
        OHLC ngày ("giá có vào band lúc executor còn sống không?"). THUẦN QUAN SÁT: không giá
        trị nào ở đây được đọc lại bởi `_extreme_regime*`, `_floor_guard_buy`, `_extreme_slice_mult`
        hay bất kỳ nhánh đặt lệnh nào. Nuốt mọi lỗi — một dòng log hỏng KHÔNG được làm hỏng phiên."""
        if not self.cfg.get("probe_tick_log", False) or not self._probe_linger_on():
            return
        try:
            last = q.last or q.ref
            floor = q.floor if (q.floor and q.floor > 0) else None
            band = float(self.cfg.get("extreme_band", 0.03))
            headroom = (last / floor - 1.0) if (floor and last and last > 0) else None
            in_band = (headroom is not None and headroom <= band)
            ref = self._gap_ref.get(o.ticker) or {}
            rvol = ref.get("rvol_20d")
            z = float(self.cfg.get("extreme_move_z", 3.0))
            thr = (-z * rvol) if (rvol and rvol > 0) else None
            r15 = self._r15(o.ticker, now)
            fmt = lambda v: "" if v is None else f"{v:.6f}"
            new = not os.path.exists(self.probe_tick_file)
            with open(self.probe_tick_file, "a", newline="", encoding="utf-8") as f:
                w = csv.writer(f)
                if new:
                    w.writerow(["ts", "account", "ticker", "last", "floor", "ceiling", "ref",
                                "headroom_floor", "extreme_band", "in_band",
                                "r15", "rvol_20d", "trig_ii_threshold", "trig_ii_would_fire",
                                "parent_done", "linger"])
                w.writerow([
                    now.isoformat(timespec="seconds"), self.label, o.ticker,
                    last or "", floor or "", q.ceiling or "", q.ref or "",
                    fmt(headroom), f"{band:.6f}", int(in_band),
                    fmt(r15), fmt(rvol), fmt(thr),
                    "" if (r15 is None or thr is None) else int(r15 < thr),
                    int(bool(self.state["parents"][o.id]["done"])),
                    int(bool(self.state.get("_probe_linger_until"))),
                ])
        except Exception:
            return

    def _r15(self, ticker, now):
        """Return ~dip_window_min phút gần nhất từ px_hist; None = chưa đủ lịch sử."""
        h = self.state.get("px_hist", {}).get(ticker) or []
        if not h:
            return None
        # mẫu hiện tại phải tươi (≤2 chu kỳ sample)
        if (now - dt.datetime.fromisoformat(h[-1][0])).total_seconds() \
                > 2 * self.cfg["px_sample_sec"] + 5:
            return None
        win = self.cfg["dip_window_min"]
        best = None
        for ts, px in h:
            age = (now - dt.datetime.fromisoformat(ts)).total_seconds() / 60.0
            if 0.7 * win <= age <= 2.0 * win and \
                    (best is None or abs(age - win) < abs(best[0] - win)):
                best = (age, px)
        if best is None or best[1] <= 0:
            return None
        return h[-1][1] / best[1] - 1.0

    def _decide_cross(self, o, now, q=None):
        """→ (cross: bool, note).

        cross_mode="adaptive" (default): DIP khi order_value/ADV < threshold,
          TWAP (always cross) khi >=. ADV proxy = q.day_volume × giá hiện tại.
        cross_mode="always": cross mọi slice (TWAP, archived).
        cross_mode="dip": S2 mean-reversion 15' (archived).
        Urgency "high" → cross ngay bất kể mode.
        """
        if o.urgency == "high":
            return True, ""
        mode = self.cfg.get("cross_mode", "adaptive")
        if mode == "adaptive":
            return self._decide_cross_adaptive(o, now, q)
        if mode == "dip":
            r = self._r15(o.ticker, now)
            if r is None:
                return True, "dip:no-hist"
            side = 1 if o.side == "buy" else -1
            if r * side <= 0:
                return True, f"dip:cross r15={r*100:+.2f}%"
            return False, f"dip:passive r15={r*100:+.2f}%"
        # "always" or unknown → TWAP
        return (bool(self.cfg["buy_cross_spread"]) if o.side == "buy" else True), ""

    def _decide_cross_adaptive(self, o, now, q):
        """SIZE-ADAPTIVE: DIP khi order_value/ADV < threshold; TWAP khi >=.

        ADV proxy = q.day_volume (shares khớp hôm nay) × giá tham chiếu.
        Thiếu dữ liệu volume → TWAP (fail-safe, đảm bảo fill).
        DIP nhánh: dùng r15 mean-reversion; thiếu lịch sử → cross (safe).
        """
        ps = self.state["parents"][o.id]
        remaining = o.qty - ps["filled"]
        threshold = self.cfg.get("adaptive_cross_adv_threshold", 0.01)

        ref_px = ((q.ask or q.bid or q.last) if q else None) or o.ref_price
        order_value = remaining * ref_px if ref_px else 0

        use_twap = True
        ratio_str = "no-vol"
        if q and getattr(q, "day_volume", None) and q.day_volume > 0 and ref_px > 0:
            adv_value = q.day_volume * ref_px
            ratio = order_value / adv_value
            ratio_str = f"{ratio*100:.2f}%"
            use_twap = ratio >= threshold

        if use_twap:
            return True, f"adp:twap(ratio={ratio_str}>={threshold*100:.0f}%ADV)"

        # Small order → DIP (mean-reversion 15')
        r = self._r15(o.ticker, now)
        if r is None:
            return True, f"adp:dip(ratio={ratio_str},no-hist→cross)"
        side = 1 if o.side == "buy" else -1
        if r * side <= 0:
            return True, f"adp:dip(ratio={ratio_str},r15={r*100:+.2f}%→cross)"
        return False, f"adp:dip(ratio={ratio_str},r15={r*100:+.2f}%→passive)"

    def _buy_chase_pct(self, ticker):
        """Buy chase-cap %: static max_chase_pct_buy, optionally widened by 20d realised vol
        (clamp(k*rvol_20d, static, ceil)) when chase_cap_vol_scale_enabled. Monotone-safe (never
        below the static cap) and fail-safe to static when disabled or rvol_20d absent/<=0."""
        static = self.cfg["max_chase_pct_buy"]
        if not self.cfg.get("chase_cap_vol_scale_enabled", False):
            return static
        ref = self._gap_ref.get(ticker)
        rvol = ref.get("rvol_20d") if ref else None
        if not rvol or rvol <= 0:
            return static
        k = self.cfg.get("chase_cap_vol_k", 2.0)
        ceil = self.cfg.get("chase_cap_vol_ceil", 0.04)
        return min(max(k * rvol, static), ceil)

    @staticmethod
    def _hard_buy_ceiling(o):
        """Trần giá MUA tuyệt đối (VND) của lệnh, hoặc None nếu không đặt trần.

        Chỉ áp cho side="buy" — lệnh BÁN không có khái niệm "mua đuổi". Giá trị rác
        (không parse được, ≤0) → None = hành vi cũ, KHÔNG bao giờ nới trần vì lỗi parse."""
        if o.side != "buy":
            return None
        try:
            v = float(getattr(o, "hard_no_chase_ceiling_vnd", None) or 0)
        except (TypeError, ValueError):
            return None
        return v if v > 0 else None

    @staticmethod
    def _hard_sell_floor(o):
        """Sàn giá BÁN tuyệt đối (VND) của lệnh (`hard_sell_floor_vnd`, §24), hoặc None.

        Đối xứng `_hard_buy_ceiling`: chỉ side="sell"; giá trị rác (không parse được, ≤0) → None
        = hành vi cũ. Sinh bởi auto_exit_inject nhánh DISCRETIONARY (chốt lời TARGET)."""
        if o.side != "sell":
            return None
        try:
            v = float(getattr(o, "hard_sell_floor_vnd", None) or 0)
        except (TypeError, ValueError):
            return None
        return v if v > 0 else None

    def _rule_a_ref_guard(self, o, q):
        """Cổng FAIL-SAFE ngay TRƯỚC khi đặt lệnh mua luật A → None nếu được phép đặt.

        Trả `(reason, info)` ⇒ KHÔNG đặt lệnh này chu kỳ này (giống HARD_CEILING_BLOCK /
        WAIT_CASH: `continue`, thử lại chu kỳ sau — KHÔNG raise, KHÔNG giết cả bot; §5
        coding_guidelines "fail-safe pause", cùng khuôn `_ghost_tickers`).

        Vì sao đặt Ở ĐÂY chứ không ở `load_plan()`: `load_plan` chỉ chứng minh được trần TỰ
        NHẤT QUÁN với provenance plan khai; nó không biết gì về phiên giao dịch mà lệnh THẬT SỰ
        chạy trong đó. Khoảng cách giữa hai điều đó chính là lỗ hổng quant-skeptic chỉ ra.

        MỐC SỐNG = `q.ref` — **giá tham chiếu chính thức của phiên đang chạy**, đúng cùng đại
        lượng mà tầng lập plan đã neo vào. Bản đầu (commit `59f9569`) dùng giá ĐÓNG phiên trước
        qua DNSE `ohlc` 1D; mốc đó mắc đúng lỗi mà bản vá 2026-08-15 đang sửa (giá đóng ≠ giá
        tham chiếu trên UPCOM và ở mọi ngày GDKHQ), nên giữ nó sẽ **chặn oan sạch UPCOM** khi
        anchor đã đổi cơ sở. Đổi mốc cũng gỡ được một lời gọi mạng/mã mỗi lần chạy: `q` đã có
        sẵn ở call-site.

        Ngoại lệ DUY NHẤT giữ nguyên như cũ: broker không có client `ohlc` (Sim/PHS/paper) ⇒ bỏ
        qua cổng. Đó là dấu hiệu "không phải feed sàn thật" — chân paper không đụng tiền thật,
        chặn ở đó chỉ làm hỏng đối chứng.
        """
        if not rule_a_in_force(o):
            return None
        client = getattr(self.broker, "client", None)
        if client is None or not hasattr(client, "ohlc"):
            return None          # broker không phải feed sàn thật (paper/sim) — không chặn
        live = getattr(q, "ref", None) if q is not None else None
        ok, info = check_ref_vs_live(o, live, self._buy_chase_pct(o.ticker),
                                     tol=self.cfg.get("rule_a_ref_tol_pct",
                                                      RULE_A_REF_TOL_DEFAULT))
        if ok:
            return None
        info["live_source"] = "DNSE q.ref (giá tham chiếu phiên đang chạy)"
        info["exchange"] = getattr(q, "exchange", None)
        info["exchange_known"] = getattr(q, "exchange_known", None)
        return info.get("reason", "cơ sở giá luật A không đối soát được"), info

    def _limit_price(self, o, q, cross=True, extreme=False):
        """Giá LO cho lệnh con; None = không đặt được (thiếu quote).

        extreme=True (EXTREME-regime SELL only): nới sàn đuổi từ ref×(1−3%) xuống thẳng
        q.floor để bán tới sàn (thoát dứt điểm) thay vì nằm kẹt tại −3% khi giá gap thủng.

        BUY có `o.hard_no_chase_ceiling_vnd` (VND tuyệt đối, vd anchor entry-window LAG):
        trần đó là BẤT BIẾN — min() với trần đuổi %, và nếu kết quả cuối vẫn > trần (chỉ xảy
        ra khi chính giá SÀN phiên đã trên trần) thì trả None = KHÔNG đặt lệnh. Nhờ trần
        tuyệt đối này, `desired = q.ask` (giá đang chào THẬT, đọc lại mỗi chu kỳ) mới là thứ
        quyết định giá đặt — bám thị trường mà không bao giờ vượt trần.
        """
        ex = self.state.get("exchange_override", {}).get(o.ticker) or q.exchange or "HOSE"
        last = q.last or q.ref or o.ref_price
        tick = tick_size(last, o.ticker, ex)
        if o.side == "buy":
            cap = o.ref_price * (1 + self._buy_chase_pct(o.ticker))
            if q.ceiling:
                cap = min(cap, q.ceiling)
            hard = self._hard_buy_ceiling(o)
            if hard:
                cap = min(cap, hard)
            desired = (q.ask if (cross and q.ask) else
                       (q.bid + self.cfg["chase_ticks"] * tick) if q.bid else last)
            px = min(desired, cap)
            px = round_price(px, o.ticker, ex, "down")
            if q.floor:
                px = max(px, q.floor)
            if hard and px > hard:
                # giá sàn phiên đã > trần tuyệt đối → không tồn tại giá hợp lệ nào ≤ trần.
                # KHÔNG đặt lệnh (thà lỡ phiên còn hơn mua trên anchor).
                return None
        else:
            floor_cap = o.ref_price * (1 - self.cfg["max_chase_pct_sell"])
            if q.floor:
                floor_cap = max(floor_cap, q.floor)
            if extreme and q.floor:
                floor_cap = q.floor          # EXTREME sell-to-floor: bỏ trần −3%, đuổi xuống sàn
            hard_floor = self._hard_sell_floor(o)
            if hard_floor:
                floor_cap = max(floor_cap, hard_floor)   # §24: kể cả EXTREME không đuổi dưới sàn này
            if cross:
                desired = q.bid if q.bid else last - self.cfg["chase_ticks"] * tick
            else:   # passive sell: nằm ở ask chờ nhịp hồi chạm tới
                desired = q.ask if q.ask else last + self.cfg["chase_ticks"] * tick
            px = max(desired, floor_cap)
            px = round_price(px, o.ticker, ex, "up")
            if q.ceiling:
                px = min(px, q.ceiling)
            if hard_floor and px < hard_floor:
                # trần phiên < sàn tuyệt đối → không có giá hợp lệ ≥ sàn. KHÔNG đặt lệnh.
                return None
        return px if px and px > 0 else None

    @staticmethod
    def _is_invalid_tick_lot(e):
        """True nếu lỗi broker là do giá không đúng bước giá (tick), KHÔNG phải lý do khác
        (hết tiền, sai mã, mất phiên...). Xác nhận thật từ log live 2026-07-01 (SHS/MBS):
        DNSE trả 'HTTP 400: Invalid price lot' khi giá tính theo bước giá HOSE (10/50/100 theo
        vùng giá) bị áp nhầm cho mã HNX/UPCOM (bước giá cố định 100đ) hoặc ngược lại."""
        if getattr(e, "status", None) != 400:
            return False
        return "price lot" in str(e).lower() or "invalid price" in str(e).lower()

    @staticmethod
    def _is_invalid_ordertype(e):
        """True nếu lỗi broker là do order_type không được sàn hỗ trợ (vd UPCOM không có
        ATO/ATC) — lưới an toàn PHỤ cho `_atc_sweep` khi nhận diện sàn ở trên vẫn lọt (quote
        câm + chưa có override → fail-open HOSE sai cho một mã thật ra UPCOM). Xác nhận thật:
        DNSE trả 'HTTP 400: Invalid ordertype for the exchange' (SCL/ZaloPay 2026-10-01)."""
        if getattr(e, "status", None) != 400:
            return False
        return "invalid ordertype" in str(e).lower()

    def _sell_split_leg(self, o, qty):
        """Lệnh con BÁN `qty` mà KHÔNG deal/gói vay nào đủ hàng một mình ⇒ (qty_chân, gói):
        đặt CHÂN NÀY như một lệnh con bình thường (≤ sellable của MỘT gói, mang đúng id gói),
        phần còn lại để các vòng sau tự tính lại trên positions mới. None ⇒ giữ NGUYÊN hành vi
        cũ (có gói đủ / broker không hỗ trợ / lệnh đòn bẩy CAPIT / lỗi bất kỳ).

        Sự cố 2026-10-06 ZaloPay PARKMERGE-SELL-BID: 27 = 1258:20 + 1826:7, một lệnh 27@1258 ⇒
        DNSE HTTP 400 "Trade quantity not enough" — từ chối CẢ lệnh, không khớp một phần.

        Vì sao tách ở EXECUTOR, tuần tự từng chân, chứ không bắn N lệnh trong broker:
        mọi cơ chế an toàn (`_open_child` 1-lệnh-mở/parent, `_cancel_stale`, `cancel_all_open`,
        CANCEL_FAIL của `_atc_sweep`, `_ghost_tickers`, `_save_state` ngay sau mỗi lệnh) giả định
        MỘT oid mỗi lần đặt. Mỗi chân = một child bình thường ⇒ kill giữa 2 chân không tạo cửa
        sổ mới: chân 1 đã ở state (hoặc là "ma" bị ghost-guard chặn), chân 2 chưa tồn tại và
        sẽ được tính lại từ positions THẬT.

        `o.loan_package_id` (đòn bẩy CAPIT) ≠ None ⇒ KHÔNG tách: tham số đó đi qua
        `_validate_lever_package`, ngữ nghĩa khác, giữ nguyên đường cũ."""
        if o.side != "sell" or getattr(o, "loan_package_id", None) is not None:
            return None
        fn = getattr(self.broker, "plan_sell_leg", None)
        if fn is None:
            return None
        try:
            leg = fn(o.ticker, qty)
        except Exception as e:
            # Rơi về hành vi cũ (không tách) nhưng KHÔNG im lặng: lỗi ở đây = lệnh bán trải
            # nhiều gói sẽ lại bị 400 "Trade quantity not enough", cần có dấu vết để biết vì sao.
            self._journal("SPLIT_LEG_ERROR", o, qty=qty, note=(
                f"plan_sell_leg lỗi ({type(e).__name__}: {e}) — không tách, đặt như cũ"))
            return None
        # Kiểu chặt: stub MagicMock trong selfcheck trả Mock "giống tuple" — không được
        # để nó lọt thành một lệnh 1cp.
        if not (isinstance(leg, tuple) and len(leg) == 2 and isinstance(leg[0], int)
                and leg[1] is not None):
            return None
        lq, lp = leg
        if not (0 < lq < qty) or (lq >= LOT and lq % LOT):
            return None
        return lq, lp

    @staticmethod
    def _split_leg_completed(ps):
        """Chân tách gần nhất đã khớp ĐỦ ⇒ chân kế tiếp đi ngay, không chờ `slice_interval_min`
        (8'): đó là MỘT lệnh bán bị cắt vì ràng buộc gói của broker, không phải 2 lát pacing."""
        if not ps["children"]:
            return False
        c = ps["children"][-1]
        return c.get("sell_lp") is not None and c.get("filled", 0) >= c["qty"]

    def _retry_tick_mismatch(self, o, q, cross, extreme_down, px, qty, err, place_kw=None):
        """Khi place_order lỗi vì SAI BƯỚC GIÁ (xem `_is_invalid_tick_lot`): thử lại NGAY MỘT
        LẦN với quy ước bước giá còn lại (HOSE↔HNX/UPCOM — UPCOM dùng chung tick cố định 100đ
        với HNX nên chỉ cần đảo 2 chiều). Không tự đoán/khẳng định `exchange` thật của DNSE trả
        về gì — chỉ suy ra từ chính phản hồi CÓ THẬT của broker, không look-ahead, không giả định.
        Thành công → cache lại exchange đúng cho mã này (self.state, bền qua resume) để các lần
        sau tính đúng ngay từ đầu, không cần thử-sai lại. Trả (oid, px_mới) hoặc None nếu không
        áp dụng/không sửa được (caller giữ nguyên PLACE_FAIL cũ, không đổi hành vi)."""
        if not self._is_invalid_tick_lot(err):
            return None
        overrides = self.state.setdefault("exchange_override", {})
        if o.ticker in overrides:
            return None   # đã học rồi mà vẫn lỗi → không phải do tick, đừng thử vòng lặp vô hạn
        ex_used = q.exchange or "HOSE"
        ex_alt = "HNX" if ex_used == "HOSE" else "HOSE"
        overrides[o.ticker] = ex_alt          # tạm học để _limit_price dùng ngay bước giá thay thế
        px_alt = self._limit_price(o, q, cross, extreme=extreme_down)
        if px_alt is None or px_alt == px:
            overrides.pop(o.ticker, None)
            return None
        try:
            oid = self.broker.place_order(o.ticker, qty, o.side, price=px_alt,
                                          cash_only=getattr(o, "cash_only", False),
                                          loan_package_id=getattr(o, "loan_package_id", None),
                                          **(place_kw or {}))
        except Exception:
            overrides.pop(o.ticker, None)     # vẫn lỗi ở exchange thay thế → không phải do tick, bỏ học
            return None
        self._journal("TICK_RETRY_OK", o, oid, qty, px_alt,
                      note=f"'{ex_used}' tick sai ({err}) → thử '{ex_alt}' OK, cache lại cho {o.ticker}")
        return oid, px_alt

    # ------------------------------------------------- P2: pacing theo KL KỲ VỌNG (mặc định TẮT)

    def _expected_vol_frac(self, now):
        """f(t) ∈ [0,1] — tỷ trọng KL luỹ kế KỲ VỌNG tới thời điểm `now` (giờ ICT), nội suy
        tuyến tính trên `expected_volume_curve`. None = KHÔNG dùng được (cấu hình rác) ⇒
        caller fail-safe về hành vi cũ.

        Trước mốc đầu tiên trả 0,0 (KHÔNG phải None): 0 là giá trị ĐÚNG về mặt ngữ nghĩa
        (chưa mở cửa thì KL kỳ vọng bằng 0) và làm `max(cum_vol, expected)` rơi đúng về
        `cum_vol` — tức hành vi cũ, không phải một nhánh lỗi.
        """
        curve = self.cfg.get("expected_volume_curve") or []
        pts = []
        for it in curve:
            try:
                m, f = int(it[0]), float(it[1])
            except (TypeError, ValueError, IndexError):
                return None
            if not (0 <= m <= 24 * 60) or not (0.0 <= f <= 1.0):
                return None
            pts.append((m, f))
        if len(pts) < 2:
            return None
        pts.sort()
        if any(pts[i][1] < pts[i - 1][1] for i in range(1, len(pts))):
            return None      # curve phải đơn điệu không giảm — KL luỹ kế không thể tụt
        t = now.hour * 60 + now.minute
        if t < pts[0][0]:
            # `<` chứ KHÔNG phải `<=`: tại ĐÚNG mốc đầu (09:15 — thời điểm P2 có giá trị nhất)
            # phải trả f của mốc đó, không phải 0. Bug thật, selfcheck C1 bắt được ngay lần chạy
            # đầu; với `<=` thì P2 vô hiệu đúng phút mở cửa liên tục.
            return 0.0
        if t >= pts[-1][0]:
            return pts[-1][1]
        for i in range(1, len(pts)):
            m1, f1 = pts[i]
            if t <= m1:
                m0, f0 = pts[i - 1]
                return f0 if m1 == m0 else f0 + (f1 - f0) * (t - m0) / (m1 - m0)
        return pts[-1][1]

    def _expvol_active(self):
        """True = P2 ĐƯỢC PHÉP đổi KL của lệnh này. Hai điều kiện, cùng semantics với HYBRID
        (`fill_timing_live_gate`, xem `_hybrid_active`): cờ tính năng BẬT **và** không bị cổng
        LIVE chặn. Fail-safe cả hai chiều: cờ thiếu ⇒ TẮT, gate thiếu ⇒ BẬT (paper-only).

        Vì sao là hàm riêng chứ không inline: `_expected_vol_basis` (đường HÀNH ĐỘNG) và
        `_expvol_shadow` (đường ĐO LƯỜNG) phải đọc CÙNG một điều kiện — nếu hai nơi tự đánh giá
        thì shadow có thể ghi số của một chế độ khác với chế độ đang chạy, tức mẫu đối chứng
        nói dối mà không ai thấy (§28: chuẩn hoá giá trị trước khi so, đừng so hai kênh)."""
        return bool(self.cfg.get("expected_volume_pacing_enabled", False)
                    and not (self.cfg.get("expected_volume_pacing_live_gate", True)
                             and self.cfg.get("mode") != "paper"))

    def _expvol_shadow(self, o, adv20_vnd, px, now, day_volume, fleet_filled,
                       floor_allow, ceil_allow):
        """Ghi journal `EXPVOL_SHADOW` — allowance THẬT hôm nay vs allowance mà P2 SẼ cho, ở
        CÙNG lệnh / CÙNG tape / CÙNG thời điểm. Chỉ ghi, **KHÔNG trả về gì và không đổi KL**.

        Chạy khi P2 KHÔNG hoạt động (mọi account live, và cả paper khi cờ tắt) — lúc P2 hoạt
        động thì đường thật đã ghi `EXPVOL_PACING`, ghi thêm ở đây là đếm trùng.

        Bọc try/except TOÀN BỘ và nuốt mọi lỗi: đây là nhánh ĐO LƯỜNG gắn vào `_child_qty`,
        tức đường sinh KL của MỌI lệnh CAPIT/DISCRETIONARY_SPECIAL trên tiền thật. Một
        ZeroDivisionError vì cấu hình clamp rác mà làm hỏng lệnh live là cái giá không tương
        xứng với giá trị của một dòng log (§5: tác dụng phụ ngoài phải an toàn khi bị cắt)."""
        try:
            if not self.cfg.get("expected_volume_pacing_shadow_log", True):
                return
            if now is None or not day_volume or not adv20_vnd or not px:
                return
            key = (o.id, now.strftime("%Y-%m-%d %H:%M"))
            if key in self._expvol_shadow_logged:
                return
            frac = self._expected_vol_frac(now)
            if frac is None:
                return
            c = float(self.cfg["expected_volume_tape_clamp"])
            if not (0.0 < c < 1.0):
                return
            exp_basis = (adv20_vnd / px) * frac
            basis = max(day_volume, exp_basis)
            p2_ceil = int(self.cfg["capit_realized_participation_ceiling"] * basis) - fleet_filled
            p2_clamp = int((c * day_volume - fleet_filled) / (1.0 - c))
            p2_allow = min(floor_allow, p2_ceil, p2_clamp)
            base_allow = min(floor_allow, ceil_allow)
            # Guard nào đang QUYẾT ĐỊNH allowance nền — câu hỏi gate G2 ("ceil có thật sự
            # BINDING không"); P2 chỉ có ý nghĩa ở đúng những slice `bind=ceil`.
            bind = "ceil" if ceil_allow < floor_allow else ("floor" if floor_allow < ceil_allow
                                                            else "tie")
            self._expvol_shadow_logged.add(key)
            self._journal("EXPVOL_SHADOW", o, "", max(0, base_allow), px, note=(
                f"P2 OFF (đối chứng ghép cặp) f({now:%H:%M})={frac:.3f};"
                f"tape={int(day_volume)};fleet_filled={int(fleet_filled)};"
                f"exp_basis={int(exp_basis)};floor_allow={int(floor_allow)};"
                f"base_ceil={int(ceil_allow)};base_allow={int(base_allow)};"
                f"p2_ceil={int(p2_ceil)};p2_clamp={int(p2_clamp)};p2_allow={int(p2_allow)};"
                f"delta={int(p2_allow - base_allow)};bind={bind}"))
        except Exception as e:      # noqa: BLE001 — xem docstring: đo lường KHÔNG được ném lỗi
            try:
                self._journal("EXPVOL_SHADOW_ERR", o, "", "", "", note=f"{type(e).__name__}: {e}")
            except Exception:       # noqa: BLE001 — kể cả ghi log lỗi cũng không được ném
                pass

    def _expected_vol_basis(self, o, adv20_vnd, px, now):
        """KL (cổ phiếu) KỲ VỌNG đã khớp tới `now` = ADV20_cp × f(t). None = P2 KHÔNG áp
        dụng ⇒ mọi thứ giữ nguyên như trước (byte-identical).

        None khi: cờ tắt (MẶC ĐỊNH) · **cổng LIVE chặn** (mode ≠ paper) · `now=None` (đường gọi
        không có thời gian — cùng quy ước với HYBRID) · thiếu ADV20/giá · cấu hình clamp ngoài
        (0,1) · đường cong hỏng.
        Cấu hình clamp được kiểm TẠI ĐÂY dù nó dùng ở `_child_qty`: nới mẫu số mà không có
        trần đuôi là đúng cái mà nghiên cứu bác bỏ (chiếm >50% tape ở 6,9% số phiên) —
        hai vế phải cùng bật hoặc cùng tắt, không được tách.
        """
        if now is None or not self._expvol_active():
            return None
        if not adv20_vnd or not px or adv20_vnd <= 0 or px <= 0:
            return None
        try:
            c = float(self.cfg["expected_volume_tape_clamp"])
        except (KeyError, TypeError, ValueError):
            return None
        if not (0.0 < c < 1.0):
            return None
        frac = self._expected_vol_frac(now)
        if frac is None:
            return None
        basis = (adv20_vnd / px) * frac
        if basis <= 0:
            return None      # trước giờ mở cửa: max(cum_vol, 0) = cum_vol ⇒ trả None cho gọn
        key = (o.id, now.date().isoformat())
        if key not in self._expvol_logged:
            self._expvol_logged.add(key)
            self._journal("EXPVOL_PACING", o, "", int(basis), px,
                          note=(f"P2 ON: mẫu số pacing = max(KL thật, ADV20_cp×f(t)); "
                                f"f({now:%H:%M})={frac:.3f} → KL kỳ vọng {int(basis):,}cp; "
                                f"clamp đuôi {c:.0%} tape thật"))
        return basis

    def _child_qty(self, o, ps, q, px, now=None, exclude_reserved=0):
        """`now=None` (mặc định) ⇒ KHÔNG áp trần HYBRID — hành vi byte-identical với trước.
        Hai call-site thật (`_place_slices`, `_would_be_unchanged`) đều truyền `now` để hai
        đường đi tính ra CÙNG một KL: nếu chỉ một bên áp trần, `_would_be_unchanged` sẽ luôn
        thấy 'khác' và huỷ+đặt lại mỗi chu kỳ (mất ưu tiên FIFO vô ích).

        `exclude_reserved` (>0, chỉ `_would_be_unchanged` dùng): KL của CHÍNH lệnh con sắp bị
        huỷ, đang còn nằm trong `self.shared` dưới dạng reservation. `_would_be_unchanged` hỏi
        "huỷ RỒI đặt lại thì có ra đúng KL cũ không" — mà huỷ thật sẽ `_release_child()` trước,
        tức nhả phần reservation này ra. Không trừ ⇒ đường KIỂM TRA đếm chính lệnh của mình
        như quota của người khác ⇒ khi trần participation là ràng buộc BINDING thì allowance
        tụt đúng bằng KL lệnh đang treo, gần như luôn < 1 lô ⇒ trả 0 ⇒ REFRESH_SKIP KHÔNG BAO
        GIỜ kích được (ca thật DRI 2026-08-10: 15/15 chu kỳ CANCEL_STALE rồi đặt lại y hệt
        giá+KL, mất ưu tiên FIFO vô ích). `0` (mặc định) = hành vi cũ nguyên vẹn cho
        `_place_slices` (lúc nó chạy, lệnh cũ ĐÃ được release thật rồi)."""
        remaining = o.qty - ps["filled"]
        if 0 < remaining < LOT:
            # Cổ phiếu lẻ (<1 lô, vd 10cp dư sau khi bán hết các lô chẵn) — DNSE nhận
            # đặt thẳng qua orderCategory=NORMAL/marketType=STOCK bình thường, KHÔNG
            # cần tham số riêng (verified 2026-07-09: lệnh thật id=172621, TCM 10cp,
            # orderCategory=NORMAL, orderStatus=New — user tự đặt qua app DNSE để xác
            # minh, user sau đó ủy quyền bot tự làm). round_lot() bên dưới chỉ áp cho
            # phần lô chẵn; phần lẻ luôn trả đúng số dư, không làm tròn về 0 (bug cũ:
            # mọi số dư <100 bị làm tròn xuống 0 và không bao giờ đặt được, kẹt vĩnh
            # viễn — xem kb/INCIDENTS.md 2026-07-09).
            return remaining
        by_value = int(self.cfg["max_child_value"] / px) if px else remaining
        qty = min(remaining, by_value)
        adv20_vnd = self._adv20_basis_for(o)
        if adv20_vnd and px:
            # LỆNH ADV20-PACED (CAPIT hoặc DISCRETIONARY_SPECIAL) — hybrid ADV20-floor +
            # realized-ceiling (job Taylor_20260721_053659 cho CAPIT; mở rộng sang
            # DISCRETIONARY_SPECIAL job Taylor_20260727_072910 — cùng lỗi WAIT_QUOTA oan như
            # NCT/TV1). CƠ SỞ pacing đổi từ q.day_volume real-time sang ADV20 causal (median
            # 20 phiên): một phiên mỏng bất thường của tên THỰC CHẤT thanh khoản không còn bị
            # WAIT_QUOTA oan. TRẦN PHỤ = capit_realized_participation_ceiling × KL khớp lũy kế
            # THẬT (dùng chung cho cả 2 book — cùng ngữ nghĩa "không thành đa số một phiên
            # mỏng", không có lý do tách): fleet không bao giờ thành đa số. allowance =
            # min(hai guard) → bị chặn bởi CẢ thanh khoản 20 phiên LẪN tape thật (fleet-level).
            fleet_filled = self.shared.get(o.ticker, 0) - exclude_reserved
            floor_allow = int(self.cfg["max_participation"] * adv20_vnd / px) - fleet_filled
            if q.day_volume:
                # P2 (mặc định TẮT ⇒ exp_basis=None ⇒ byte-identical): mẫu số trần phụ đổi từ
                # "KL ĐÃ khớp" sang max(KL đã khớp, KL KỲ VỌNG tới giờ này). Xem
                # _expected_vol_basis() + config expected_volume_*.
                exp_basis = self._expected_vol_basis(o, adv20_vnd, px, now)
                basis = q.day_volume if exp_basis is None else max(q.day_volume, exp_basis)
                ceil_allow = int(self.cfg["capit_realized_participation_ceiling"]
                                 * basis) - fleet_filled
                allowance = min(floor_allow, ceil_allow)
                if exp_basis is not None:
                    # Trần đuôi TAPE THẬT — chỉ tồn tại khi P2 bật (nó là điều kiện đi kèm của
                    # việc nới mẫu số, không phải một guard độc lập). c=0,5 ⇒ X ≤ V − 2F.
                    c = float(self.cfg["expected_volume_tape_clamp"])
                    clamp_allow = int((c * q.day_volume - fleet_filled) / (1.0 - c))
                    allowance = min(allowance, clamp_allow)
                else:
                    # P2 KHÔNG ăn (live-gate hoặc cờ tắt) ⇒ ghi đối chứng ghép cặp. Log-only:
                    # `allowance` bên trên KHÔNG được đọc lại sau dòng này.
                    self._expvol_shadow(o, adv20_vnd, px, now, q.day_volume, fleet_filled,
                                        floor_allow, ceil_allow)
            else:
                # halt / chưa có tape (Volume=0): chỉ còn ADV20-floor; khan người bán tự
                # giới hạn fill thực (không ai bán → lệnh treo, không đẩy giá — memo Result 2).
                allowance = floor_allow
            if allowance < LOT:
                return 0
            qty = min(qty, allowance)
        elif q.day_volume:   # non-CAPIT (hoặc CAPIT thiếu ADV20 → fail-safe guard cũ):
                             # tổng đã khớp MỌI account ≤ p% KL ngày của mã. GIỮ NGUYÊN.
            fleet_filled = self.shared.get(o.ticker, 0) - exclude_reserved
            allowance = int(self.cfg["max_participation"] * q.day_volume) - fleet_filled
            if allowance < LOT:
                return 0
            qty = min(qty, allowance)
        hyb_cap = self._hybrid_block_cap(o, ps, now) if now is not None else None
        if hyb_cap is not None:      # HYBRID: trải phần còn lại đều trên các block còn lại
            qty = min(qty, hyb_cap)
        qty = round_lot(qty)
        # mảnh cuối < 1 lô sau làm tròn nhưng remaining ≥ 1 lô → đẩy hết remaining nếu nhỏ
        if qty < LOT <= remaining and remaining * (px or 0) <= self.cfg["max_child_value"]:
            # …nhưng KHÔNG được vượt trần HYBRID: nhánh này tồn tại để không kẹt mảnh lẻ,
            # không phải để bỏ qua lịch trải (hết cửa sổ thì hyb_cap=None, mảnh đi trọn).
            qty = round_lot(remaining if hyb_cap is None else min(remaining, hyb_cap))
        return qty

    # ------------------------------------------------------------ child lifecycle

    def _open_child(self, ps):
        for c in ps["children"]:
            if c["status"] == "open":
                return c
        return None

    def _sync_fills(self, updates):
        for o in self.plan.orders:
            ps = self.state["parents"][o.id]
            if ps["done"]:
                continue
            total = 0
            for c in ps["children"]:
                u = updates.get(c["oid"])
                if u is not None:
                    if u.filled_qty > c.get("filled", 0):
                        delta = min(u.filled_qty, c["qty"]) - c.get("filled", 0)
                        c["filled"] = min(u.filled_qty, c["qty"])
                        if c.get("released"):   # fill về muộn sau khi đã nhả quota
                            self.shared[o.ticker] = self.shared.get(o.ticker, 0) + delta
                        self._journal("FILL", o, c["oid"], c["filled"],
                                      u.avg_price or c["price"])
                        # Audit-trail bus event khi mua mã DCF đang RICH+robust (Pha 2 DCF).
                        # Chỉ log — không chặn, không thay đổi execution logic.
                        _dcf = o.dcf_check
                        if (o.side == "buy" and _dcf and
                                _dcf.get("status") == "RICH" and _dcf.get("robust") is True):
                            _publish_bot_event("finding", "dcf-rich-fill", {
                                "ticker": o.ticker, "order_id": o.id,
                                "filled_delta": delta, "child_oid": c["oid"],
                                "dcf_check": _dcf,
                                "dcf_override_reason": o.dcf_override_reason or None,
                            })
                        # Audit-trail bus event khi mua mã có cờ ĐỎ due-diligence (2026-08-03,
                        # case DHD). Chỉ log — không chặn, không thay đổi execution logic; ĐÚNG
                        # cơ chế dcf-rich-fill ngay trên (kể cả khi ĐÃ có override, để đối chiếu
                        # sau: mã nào bị override, lý do gì, kết quả ra sao).
                        _dd = o.dd_check
                        if o.side == "buy" and _dd and _dd.get("has_red_flag") is True:
                            _publish_bot_event("finding", "dd-redflag-fill", {
                                "ticker": o.ticker, "order_id": o.id,
                                "filled_delta": delta, "child_oid": c["oid"],
                                "dd_check": _dd,
                                "dd_override_reason": o.dd_override_reason or None,
                            })
                    if c["status"] == "open" and u.is_dead:
                        c["status"] = "closed"
                        self._release_child(o.ticker, c)
                total += c.get("filled", 0)
            ps["filled"] = min(total, o.qty)
            if ps["filled"] >= o.qty:
                ps["done"] = True
                self._journal("DONE", o, note=f"khớp đủ {o.qty:,}")

    def _ghost_tickers(self, updates):
        """Idempotency guard — 2nd independent defense beyond fcntl.flock (added sau sự cố
        double-buy 2026-07-02: 2 process cùng khớp đủ 1 plan độc lập vì flock lúc đó chưa có).
        flock (bot_execute.py._acquire_account_lock) chặn 2 process CÙNG CHẠY; nhưng nếu process
        bị kill NGAY SAU broker.place_order() thành công nhưng TRƯỚC _save_state() kịp ghi (ví dụ
        OOM-kill/crash/reboot), lệnh đó tồn tại thật ở broker nhưng state.json không biết —
        lần chạy kế tiếp (dù chạy tuần tự, giữ lock đàng hoàng) sẽ đặt lệnh MỚI cho phần "còn
        thiếu" và double-buy lại, DNSE không hỗ trợ client idempotency-key nên không thể nhờ
        broker dedupe hộ.

        Vì vậy: mỗi step() đối chiếu sổ lệnh broker sống (updates = poll_orders(), gồi TOÀN BỘ
        lệnh trong ngày, không chỉ oid đã biết) với oid đã ghi trong state. Mã nào có lệnh
        broker KHÔNG nằm trong state (và lệnh đó có filled>0 hoặc còn sống — lệnh chết/0 fill an
        toàn bỏ qua) → trả về NGAY, KHÔNG tự suy đoán rồi gộp vào state (nguy cơ map sai field
        broker → filled/price sai còn tệ hơn); _place_slices/_atc_sweep phải TẠM DỪNG mã đó và
        báo người thật xử lý — cùng triết lý fail-safe-pause với WAIT_CASH/WAIT_QUOTA.

        UNPAUSE (thủ công, không có auto-resume — đúng chủ đích, human-in-the-loop): mã bị pause
        sẽ đứng cả ngày cho tới khi người thật thêm oid "ma" đó vào state["parents"][id]["children"]
        của mã tương ứng (đối soát bằng dnse_raw_<date>.jsonl hoặc broker.poll_orders() trực tiếp,
        rồi sửa exec_<label>_<date>_state.json tay hoặc script đối soát), sau đó _ghost_tickers sẽ
        không còn thấy oid đó "lạ" nữa ở chu kỳ kế tiếp. Không tự resume vì auto-reconcile rủi ro
        map sai field hơn là mất 1 ngày không mua/bán thêm mã đó."""
        known_oids = {c["oid"] for ps in self.state["parents"].values() for c in ps["children"]}
        plan_tickers = {o.ticker for o in self.plan.orders}
        ghosts = set()
        for oid, u in updates.items():
            if oid in known_oids:
                continue
            if u.filled_qty <= 0 and u.is_dead:
                continue  # chết, chưa khớp gì — không rủi ro tiền/CP, bỏ qua an toàn
            sym = qget(u.raw, "symbol", "instrument", "code") if isinstance(u.raw, dict) else None
            if sym in plan_tickers:
                ghosts.add(sym)
        return ghosts

    def _lever_package_audit(self, updates):
        """Lưới an toàn cho ĐÒN BẨY sleeve CAPIT — bắt đòn bẩy KHÔNG ĐƯỢC CẤP PHÉP.

        VÌ SAO CẦN, khi đã có _ghost_tickers: guard kia trả lời "có lệnh nào ở broker mà state
        không biết không" (chống double-buy) và nó ĐÃ phủ cả lệnh CAPIT vì nó xét theo mã của
        plan. Cái nó KHÔNG trả lời được — và là rủi ro MỚI mà tính năng đòn bẩy mang vào — là
        "lệnh đó đi ra bằng gói vay NÀO". Một lệnh đúng mã, đúng KL, nhưng mang gói 1840 trong
        khi chính sách đang TẮT (hoặc mang nó trên một mã ngoài rổ CAPIT) là đòn bẩy không ai
        duyệt: nợ vay thật, rủi ro margin call thật, mà mọi phép đối soát KL/mã đều PASS.

        Cơ chế: đọc gói vay THẬT trên sổ lệnh broker sống (`loanPackageId` có sẵn trong record
        đơn hàng DNSE — đã kiểm trên data/execution_logs/dnse_raw_*.jsonl) và so với tập mã mà
        cascade plan (trading_bot.plan.apply_capit_lever) đã cấp phép. Mã nào có lệnh mang gói
        đòn bẩy mà KHÔNG được cấp phép → trả về để step() TẠM DỪNG mã đó, y hệt đường xử lý
        ghost order (fail-safe-pause + người thật vào xem), KHÔNG tự huỷ lệnh (huỷ mù còn rủi ro
        hơn: có thể đã khớp một phần, và ta không biết vì sao nó ra như vậy).

        Chiều ngược lại — được cấp phép nhưng broker trả về gói KHÁC — KHÔNG pause: đó là chiều
        an toàn (lệnh chạy không đòn bẩy, xem DNSEBroker._validate_lever_package), chỉ ghi journal.

        Trả (set mã phải tạm dừng, list dict cảnh báo). KHÔNG raise: lỗi đọc/parse coi như không
        thấy gì ở CHÍNH guard này — nhưng poll_orders() hỏng đã được step() xử fail-safe riêng.
        """
        authorized, packages = {}, set()
        for o in self.plan.orders:
            lp = getattr(o, "loan_package_id", None)
            if lp is None:
                continue
            packages.add(str(lp))
            authorized.setdefault(str(lp), set()).add(o.ticker)
        # Sổ "ĐÃ ĐƯỢC CẤP PHÉP" do trading_bot.plan.apply_capit_lever ghi (xem chú thích ở đó).
        # PHẢI hợp vào `authorized`, nếu không lượt chạy 13:00 ICT sẽ dựng sự cố GIẢ: ở lượt
        # đó `lever_live_preflight` gỡ cờ vay khỏi plan (NAV sống đo giữa lúc đang giải ngân
        # thấp hơn cơ sở tối qua là chuyện bình thường), trong khi lệnh gói 1840 của lượt
        # 09:05 vẫn sống trên sổ broker ⇒ vòng lặp trên cho `authorized` RỖNG ⇒ guard này
        # PAUSE cả rổ CAPIT cả buổi chiều và báo "đòn bẩy không ai duyệt" cho đúng những lệnh
        # đã qua cả hai cổng người (arch-reviewer vòng 3 #1).
        #
        # KHÔNG làm yếu guard: sổ chỉ chứa mã mà `apply_capit_lever` đã cấp trong CHÍNH tiến
        # trình này sau khi qua đủ mọi cổng (artifact, chính sách, trần VND, duyệt-ngày). Ca
        # mà guard sinh ra để bắt — lệnh mang gói 1840 trên mã KHÔNG hề được cấp phép — vẫn
        # bị bắt y như cũ, vì mã đó không có trong sổ.
        for lp, tks in (getattr(self.plan, "_lever_authorized", None) or {}).items():
            packages.add(str(lp))
            authorized.setdefault(str(lp), set()).update(tks)
        # Không có lệnh đòn bẩy nào trong plan ⇒ MỌI gói lạ đều đáng ngờ, nhưng ta chỉ biết
        # "lạ" so với gói default account — cái đó là chuyện bình thường của BAL/LAG. Nên khi
        # plan không xin đòn bẩy, guard chỉ soi các gói mà chính sách đòn bẩy CÓ THỂ cấp.
        #
        # HAI nguồn, hợp lại, vì mỗi nguồn tự nó đều có lúc câm:
        #   · artifact `golive_v23_status.json` — chỉ có khoá `capit_lever` SAU khi golive chạy
        #     bằng code mới. Đo thật 2026-08-03: artifact của phiên hôm nay KHÔNG có khoá đó,
        #     nên nếu chỉ dựa vào nó thì lưới an toàn ĐANG TẮT trong production, đúng giai đoạn
        #     tính năng mới vào và rủi ro sai sót cao nhất (arch-reviewer bắt được).
        #   · `data/trading_rules.json` — file chính sách, có mặt từ trước khi golive chạy lần
        #     nào; ngay cả khi `enabled=false` nó vẫn khai gói vay mà chính sách có thể dùng.
        # Đọc CẢ HAI, không "hoặc": một lệnh mang gói 1840 là đáng ngờ bất kể hôm nay golive
        # đã kịp công bố gì. Không đọc được nguồn nào → mới chịu im lặng.
        if not packages:
            # CACHE 1 LẦN/PHIÊN (arch-reviewer vòng 2, #6): guard này chạy mỗi chu kỳ step()
            # trên MỌI account, kể cả ZaloPay cash-only vốn không bao giờ vay. Danh sách gói
            # mà chính sách CÓ THỂ cấp là hằng số trong phiên — mở+parse 2 file JSON mỗi vòng
            # là chi phí thuần. Đọc một lần rồi giữ (kể cả kết quả RỖNG, để không thử lại).
            cached = getattr(self, "_lever_policy_packages", None)
            if cached is None:
                from .config import WORKDIR
                cached = set()
                for _path, _dig in (
                        (os.path.join(WORKDIR, "data", "golive_v23_status.json"),
                         lambda d: (d.get("capit_lever") or {}).get("loan_package_id")),
                        (os.path.join(WORKDIR, "data", "trading_rules.json"),
                         lambda d: (d.get("capit_margin_lever") or {}).get("loan_package_id"))):
                    try:
                        with open(_path, encoding="utf-8") as f:
                            lp = _dig(json.load(f) or {})
                        if lp is not None:
                            cached.add(str(lp))
                    except Exception:
                        continue
                self._lever_policy_packages = cached
            packages = set(cached)
            if not packages:
                return set(), []      # không biết gói đòn bẩy là gì → không phán đoán
        plan_tickers = {o.ticker for o in self.plan.orders}
        pause, warns = set(), []
        for oid, u in updates.items():
            raw = u.raw if isinstance(u.raw, dict) else {}
            lp = qget(raw, "loanPackageId", "loanpackageid", "loan_package_id")
            if lp is None or str(lp) not in packages:
                continue
            # Lệnh ĐÃ CHẾT mà chưa khớp gì → không có nợ vay nào phát sinh, bỏ qua. Đối xứng
            # với _ghost_tickers (dòng ~601). Thiếu dòng này thì một lệnh 1840 bị HUỶ, 0 khớp
            # vẫn treo mã đó cả ngày (arch-reviewer vòng 2, #4 — đã probe).
            if u.filled_qty <= 0 and u.is_dead:
                continue
            # Lệnh BÁN không tạo nợ vay (bán deal gói đòn bẩy là TRẢ nợ). Không rõ side → vẫn soi.
            if str(qget(raw, "side", "orderside") or "").lower() in ("ns", "sell"):
                continue
            sym = qget(raw, "symbol", "instrument", "code")
            if sym is None:
                continue
            if sym in authorized.get(str(lp), set()):
                continue                  # đúng mã đã được cấp phép, đúng gói
            # Chỉ TẠM DỪNG mã có trong plan — pause một mã ta không định giao dịch hôm nay
            # không ngăn được gì (không có lệnh nào để chặn) mà chỉ gây nhiễu. Vẫn CẢNH BÁO
            # để người thật biết có đòn bẩy lạ trên tài khoản.
            if sym in plan_tickers:
                pause.add(sym)
            warns.append({"ticker": sym, "oid": oid, "loan_package_id": lp,
                          "in_plan": sym in plan_tickers,
                          "reason": (f"lệnh broker {oid} trên {sym} mang gói vay ĐÒN BẨY {lp} "
                                     f"nhưng mã này KHÔNG được cấp phép đòn bẩy trong plan hôm "
                                     f"nay (được cấp: {sorted(authorized.get(str(lp), set())) or 'KHÔNG MÃ NÀO'})")})
        return pause, warns

    def _lever_buy_paused(self, o):
        return o.side == "buy" and o.ticker in self.state.get("_lever_paused", {})

    def _would_be_unchanged(self, o, ps, c, now):
        """True nếu huỷ lệnh con `c` ngay bây giờ rồi đặt lại (theo đúng logic _place_slices)
        sẽ cho ra CÙNG giá + KL — khi đó huỷ+đặt-lại là vô nghĩa, chỉ mất ưu tiên FIFO.
        Chỉ áp dụng khi lệnh con chưa khớp gì (an toàn: có fill rồi luôn refresh như cũ).
        Lỗi bất kỳ → False (fail-safe: hành vi cũ, cứ huỷ)."""
        if c.get("filled", 0) != 0:
            return False
        try:
            q = self.broker.get_quote(o.ticker)
            if q is None or not q.ok():
                return False
            extreme_down = self._extreme_regime(o, q, now)
            if o.side == "buy" and (extreme_down or self._floor_guard_buy(o, q)):
                return False  # sẽ EXTREME_PAUSE / EXTREME_FLOOR_GUARD (không đặt gì) — khác hẳn, phải huỷ
            cross, _ = self._decide_cross(o, now, q)
            if extreme_down:
                cross = True
            px = self._limit_price(o, q, cross, extreme=extreme_down)
            if px is None:
                return False
            # Huỷ thật sẽ `_release_child()` TRƯỚC khi `_place_slices` tính KL mới → mô phỏng
            # đúng thứ tự đó, nếu không đường kiểm tra tự đếm mình là quota người khác
            # (xem `_child_qty(exclude_reserved=…)`).
            reserved = 0 if c.get("released") else c["qty"] - c.get("filled", 0)
            qty = self._child_qty(o, ps, q, px, now, exclude_reserved=max(0, reserved))
            if qty < LOT:
                return False
            return px == c["price"] and abs(qty - c["qty"]) < LOT
        except Exception:
            return False

    def _cancel_stale(self, now):
        max_age = self.cfg["slice_interval_min"] * 60
        for o in self.plan.orders:
            ps = self.state["parents"][o.id]
            c = self._open_child(ps)
            if not c:
                continue
            age = (now - dt.datetime.fromisoformat(c["ts"])).total_seconds()
            if age > max_age * self._extreme_slice_mult(o, now):  # ×1.0 khi OFF (byte-identical)
                if self._would_be_unchanged(o, ps, c, now):
                    c["ts"] = now.isoformat(timespec="seconds")  # reset đồng hồ tuổi, GIỮ NGUYÊN lệnh
                    self._journal("REFRESH_SKIP", o, c["oid"], c["qty"], c["price"],
                                  note=f"giá/KL không đổi sau {age/60:.0f}p — giữ FIFO, không huỷ")
                    continue
                try:
                    self.broker.cancel_order(c["oid"])
                    c["status"] = "cancelled"
                    self._release_child(o.ticker, c)
                    self._journal("CANCEL_STALE", o, c["oid"], c["qty"] - c.get("filled", 0),
                                  c["price"], note=f"treo {age/60:.0f}p")
                except Exception as e:
                    self._journal("CANCEL_FAIL", o, c["oid"], note=str(e))

    # ------------------------------------------------------------ gap-adaptive helpers

    def _load_gap_ref_data(self):
        """Load prior_close + rvol_20d for buy tickers from local parquet at startup.
        Fail-safe: missing/stale/invalid data leaves _gap_ref empty (no override fires).
        """
        if not (self.cfg.get("gap_adaptive_enabled", False)
                or self.cfg.get("extreme_regime_enabled", False)
                or self.cfg.get("chase_cap_vol_scale_enabled", False)):
            return
        cache_dir = os.environ.get(
            "BQ_LOCAL_CACHE",
            os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                         "data", "bq_cache"))
        # tav2_bq.ticker (superset, not ticker_prune — this is a pure price lookup for
        # already-selected tickers, no universe/in_universe semantics needed; ticker_prune
        # is TRAP-status for new code, see kb/data_registry/price-volume/ticker_prune.md)
        chunk_dir = os.path.join(cache_dir, "ticker")
        chunk_files = sorted(glob.glob(os.path.join(chunk_dir, "*.parquet")))
        if not chunk_files:
            print(f"[exec:{self.label}] gap_adaptive: no chunks in {chunk_dir} — fail-safe")
            return
        try:
            import pandas as pd
            import pyarrow.parquet as _pq
            tickers = ([o.ticker for o in self.plan.orders]              # EXTREME: cả sell (sell-to-floor)
                       if self.cfg.get("extreme_regime_enabled", False)
                       else [o.ticker for o in self.plan.orders if o.side == "buy"])
            if not tickers:
                return
            today = pd.Timestamp(self.plan.plan_date)
            # ignore_metadata=True bypasses BQ dbdate pandas extension type annotation.
            # Price (giá thô) chỉ dùng để dò seam năm (_drop_year_seam_returns); thiếu cột
            # ⇒ đọc như cũ, không có lớp phòng thủ (không để lớp phụ đánh sập rvol).
            try:
                table = _pq.read_table(chunk_files, columns=["time", "ticker", "Close", "Price"])
            except Exception as e:
                print(f"[exec:{self.label}] gap_adaptive: WARNING không đọc được cột Price "
                      f"({e}) — lớp dò seam năm TẮT, rvol_20d có thể phồng ở ranh giới năm")
                table = _pq.read_table(chunk_files, columns=["time", "ticker", "Close"])
            df = table.to_pandas(ignore_metadata=True)
            df["time"] = pd.to_datetime(df["time"])
            df = df[df["ticker"].isin(set(tickers))]
            df = df[df["time"] < today].sort_values("time")
            for ticker in tickers:
                tk = df[df["ticker"] == ticker].tail(22)  # need 21 prices → 20 returns
                if len(tk) < 2:
                    continue
                # superset (tav2_bq.ticker) includes illiquid names with gappy trading history —
                # ticker_prune used to filter those out implicitly. Without a recency/contiguity
                # check, tail(22) rows spanning months would compute an inflated "rvol_20d" from
                # sparse returns, silently widening the live chase cap instead of falling back to
                # the static cap. Recency: last print not stale vs plan_date. Contiguity: 22 rows
                # should span roughly a trading month, not the accordion of an illiquid name.
                if (today - tk["time"].iloc[-1]).days > 10:
                    continue
                if (tk["time"].iloc[-1] - tk["time"].iloc[0]).days > 40:
                    continue
                prior_close = float(tk["Close"].iloc[-1])
                rets = _drop_year_seam_returns(tk, tk["Close"].pct_change()).dropna()
                if len(rets) < 5:
                    continue
                rvol = float(rets.tail(20).std())
                if rvol > 0:
                    self._gap_ref[ticker] = {"prior_close": prior_close, "rvol_20d": rvol}
        except Exception as e:
            print(f"[exec:{self.label}] gap_adaptive: load error — {e}, fail-safe")

    def _cache_gap_z(self, ticker, q):
        """Compute + cache gap_z for ticker from first post-09:15 quote (once per session).
        None in cache = fail-safe (no override). Absent from cache = not yet computed.
        """
        ref = self._gap_ref.get(ticker)
        if not ref or ref.get("rvol_20d", 0) <= 0:
            self._gap_z_cache[ticker] = None  # no ref → fail-safe
            return
        today_open = q.last or q.ref
        if not today_open or today_open <= 0:
            return  # price not available yet; retry on next call
        prior_close = ref["prior_close"]
        rvol_20d = ref["rvol_20d"]
        gap_raw = today_open / prior_close - 1.0
        if abs(gap_raw) > 0.15:  # corp-action guard
            self._gap_z_cache[ticker] = None
            return
        # Floor guard: open at/near daily limit-down means one-way continuation (legal/regulatory
        # blowup), the OPPOSITE of the mean-reversion this override assumes → fail-safe suppress.
        limit_floor = (q.floor if (q.floor and q.floor > 0)
                       else prior_close * (1 - self.cfg.get("gap_floor_band", 0.07)))
        if today_open <= limit_floor * 1.005:  # within 0.5% of floor → treat as limit-down
            self._gap_z_cache[ticker] = None
            return
        self._gap_z_cache[ticker] = gap_raw / rvol_20d

    # ---------------------------------------------------------- HYBRID fill-timing
    # Lịch HYBRID = trải TWAP BÊN TRONG cửa sổ thuận lợi (thay vì gom 1 điểm). Nguồn số:
    # `mike/agents/Taylor/research/twap_vs_window_execution_20260804.md` §6 — 663 phiên độc
    # lập, nến 15'. BUY 5 block 11:00-13:45: −6,94 bps vs day-VWAP (t=−6,80), sd 26,3 so với
    # 35,5 khi gom @11:15. SELL 4 block 09:15-10:15: +8,89 bps (t=4,64), sd 49,4 so với 59,3
    # khi gom @09:15 — và gom-tại-mở-cửa KHÔNG có edge thực thi, chỉ là cược hướng phiên
    # (±150-168 bps). Vòng khứ hồi giữ 95% edge, cắt 14% độ phân tán.
    # Quy mô ~0,1-0,3%/năm ⇒ VỆ SINH CHI PHÍ, không phải alpha: cơ chế cố ý giữ tối thiểu.
    # CAVEAT mang theo (§8 báo cáo): không đo được impact của chính lệnh ta; KHÔNG có điều
    # kiện tín hiệu (mẫu là mọi ngày của 33 mã, không riêng ngày có tín hiệu LAG/BAL); cache
    # `intraday_full.pkl` stale sau 2026-05-12; giá thực thi là xấp xỉ (H+L+C)/3 của block,
    # KHÔNG phải fill thật; ATC 14:45 bị loại khỏi phép đo (nên `_atc_sweep` giữ nguyên).

    def _hybrid_active(self, o):
        """True khi lịch HYBRID áp cho lệnh này. Cùng bộ cổng của fill-timing:
        HYBRID là một CHẾ ĐỘ CỦA layer fill-timing, không phải layer thứ hai —
        `fill_timing_enabled=False` ⇒ uniform hoàn toàn, cờ hybrid bị bỏ qua (fail-safe:
        tắt master = về hành vi gốc, không có đường nào lọt)."""
        return bool(self.cfg.get("fill_timing_enabled", True)
                    and self.cfg.get("fill_timing_hybrid_enabled", False)
                    and o.urgency != "high"
                    and not (self.cfg.get("fill_timing_live_gate", True)
                             and self.cfg.get("mode") != "paper")
                    and not (self.cfg.get("fill_timing_hybrid_live_gate", True)
                             and self.cfg.get("mode") != "paper"))

    def _gap_override_active(self, o, now):
        """Điều kiện override gap-adaptive (down-gap bất thường ở mở cửa) — hàm THUẦN, tính
        thẳng từ `_gap_z_cache` + giờ, KHÔNG đọc `_last_gap_override`.

        Vì sao không đọc dict đó: `_last_gap_override` CHỈ được làm mới trong `_place_slices`,
        mà `_cancel_stale` chạy TRƯỚC `_place_slices` trong cùng một `step()` ⇒ đọc từ nhánh
        `_would_be_unchanged` sẽ trễ đúng 1 tick. quant-skeptic 2026-08-10 tái lập được: ở
        tick chuyển trạng thái, hai đường tính ra hai KL khác nhau ⇒ huỷ+đặt lại thừa 1 lần.
        Dict vẫn giữ nguyên vai trò cũ: nguồn cho ghi chú journal `GAP_OPEN_OVERRIDE`."""
        if o.side != "buy" or not self.cfg.get("gap_adaptive_enabled", False):
            return False
        gap_z = self._gap_z_cache.get(o.ticker)
        return bool(gap_z is not None and gap_z < _GAP_Z_DOWN_THRESHOLD
                    and dt.time(9, 15) <= now.time() < dt.time(9, 45))

    def _hybrid_bypass(self, o, now):
        """True = TẠM NGƯNG lịch HYBRID cho lệnh này vì một tầng RỦI RO ưu tiên cao hơn đang
        điều khiển tốc độ. HYBRID là tối ưu CHI PHÍ (~0,1-0,3%/năm); mọi tầng rủi ro đều
        thắng nó, không có ngoại lệ.

          • gap-adaptive down-gap ở mở cửa — tốc độ đã được quyết ở tầng trên.
          • EXTREME_DOWN đã armed — lệnh BÁN phải xả theo sổ đang tụt. Thiếu bypass này là
            LỖI THẬT quant-skeptic tái lập 2026-08-10: lệnh bán khẩn trong cửa sổ BÁN
            09:15-10:15 bị chậm nhịp 1,875× và bị trần KL cắt còn ~1/3 phần dư — chậm hơn cả
            hành vi TRƯỚC khi có HYBRID. (Chiều MUA khi EXTREME vốn đã `EXTREME_PAUSE` nên
            bypass không nới thêm gì.)"""
        return self._gap_override_active(o, now) or self._extreme_armed(o, now)

    def _hybrid_sched(self, o, now):
        """(in_block, blocks_left) của lịch HYBRID cho chiều của lệnh `o`.

        in_block    = `now` nằm trong 1 block đã lên lịch [start, start+hybrid_block_min).
        blocks_left = số block CHƯA KẾT THÚC tính từ `now` (kể cả block đang chạy).
                      Trước cửa sổ = toàn bộ; sau cửa sổ = 0.
        Nhãn giờ hỏng → bỏ qua đúng block đó (fail-safe: cấu hình sai chỉ làm lịch thưa hơn,
        không ném lỗi giữa phiên)."""
        blocks = (self.cfg.get("hybrid_buy_blocks") if o.side == "buy"
                  else self.cfg.get("hybrid_sell_blocks")) or []
        width = dt.timedelta(minutes=int(self.cfg.get("hybrid_block_min", 15)))
        t = now.time()
        in_block, left = False, 0
        for s in blocks:
            try:
                bs = _parse_hhmm(s)
            except Exception:
                continue
            be = (dt.datetime.combine(dt.date(2000, 1, 1), bs) + width).time()
            if bs <= t < be:
                in_block = True
            if t < be:
                left += 1
        return in_block, left

    def _hybrid_mult(self, o, now):
        """Interval multiplier của chế độ HYBRID.
        Trong block: nhịp = ĐÚNG 1 slice / block (block_min / slice_interval_min) thay vì
        8 phút mặc định — nếu không, 1 block 15' có thể nuốt 2 slice và lịch trải hỏng.
        Clamp ≥1.0: HYBRID không bao giờ được đặt NHANH hơn cấu hình gốc.
        Ngoài block: dùng lại đúng `fill_timing_outside_mult` của layer (không thêm knob).
        Tầng rủi ro đang điều khiển (`_hybrid_bypass`) ⇒ 1.0, HYBRID không được làm chậm."""
        if self._hybrid_bypass(o, now):
            return 1.0
        in_block, _ = self._hybrid_sched(o, now)
        if not in_block:
            return self.cfg.get("fill_timing_outside_mult", 4.0)
        return max(1.0, int(self.cfg.get("hybrid_block_min", 15))
                   / max(1, int(self.cfg.get("slice_interval_min", 8))))

    def _hybrid_defer(self, o, now):
        """True = HOÃN đặt slice: đang NGOÀI block đã lên lịch mà cửa sổ VẪN CÒN block phía trước.

        Vì sao cần cổng này chứ không chỉ trần KL: diễn tập paper 2026-08-10
        (`exp_hybrid_fill_20260810/paper_rehearsal_hybrid.py`, bản chỉ-có-trần) cho thấy
        `fill_timing_outside_mult` chỉ LÀM CHẬM chứ không DỪNG — lệnh vẫn rỉ ra 09:00/09:32/
        10:04/10:36 và **58% KL lệnh MUA đã đi trước khi cửa sổ 11:00 bắt đầu**, đúng vào
        khung sáng ĐẮT NHẤT (+9 bps, §2 báo cáo); chân BÁN thì lại gom về mở cửa — chính là
        thứ nghiên cứu bác bỏ. Trần KL một mình KHÔNG thực thi được lịch.

        TỰ KẾT THÚC, không bao giờ kẹt hàng: chỉ hoãn khi `blocks_left > 0`. Hết cửa sổ
        (BUY sau 13:45 / SELL sau 10:15) ⇒ luôn False ⇒ phần dư chạy bình thường suốt phần
        còn lại của phiên + `_atc_sweep` cuối phiên (không đổi). Trần hoãn tối đa: BUY ~09:15→
        11:00, SELL ~09:00→09:15.
        Tầng rủi ro đang điều khiển (`_hybrid_bypass`: gap-adaptive HOẶC EXTREME đã armed) ⇒
        KHÔNG hoãn."""
        if not self._hybrid_active(o) or self._hybrid_bypass(o, now):
            return False
        in_blk, left = self._hybrid_sched(o, now)
        return (not in_blk) and left > 0

    def _hybrid_block_cap(self, o, ps, now):
        """Trần KL cho slice này khi HYBRID bật; None = KHÔNG giới hạn (hành vi cũ y nguyên).

        Vì sao phải có trần KL chứ không chỉ đổi interval: checkpoint paper 2026-08-04 (job
        Taylor_20260804_091703) đo được 151/153 lệnh khớp TRỌN trong 1 slice — với lệnh trung
        vị 24,5tr và `max_child_value` 200tr, đổi riêng interval là NO-OP, lệnh vẫn đi hết
        trong 1 lần và không hề được trải. Trần = trải phần CÒN LẠI đều trên số block chưa
        kết thúc: cap = ceil(remaining / blocks_left).

        Ba tính chất cố ý:
          • Tự sửa sai — block nào lỡ (thiếu quote / WAIT_CASH / không ai bán) thì phần dư tự
            dồn sang các block sau; block cuối blocks_left=1 ⇒ hết trần, đi nốt.
          • KHÔNG BAO GIỜ kẹt hàng vì lịch — hết cửa sổ (blocks_left=0) ⇒ None ⇒ phần dư chạy
            tiếp theo nhịp thường (chỉ chậm hơn qua `fill_timing_outside_mult`, như layer gốc).
          • Sàn 1 lô — lệnh nhỏ chia ra dưới 1 lô/block thì trần bằng 1 lô, không tạo lệnh 0.
        Tầng rủi ro đang điều khiển (`_hybrid_bypass`) ⇒ None: KHÔNG cắt KL của lệnh khẩn."""
        if not self._hybrid_active(o) or self._hybrid_bypass(o, now):
            return None
        _, left = self._hybrid_sched(o, now)
        if left <= 1:
            return None
        remaining = o.qty - ps["filled"]
        if remaining <= 0:
            return None
        return max(LOT, -(-remaining // left))   # ceil chia nguyên, tối thiểu 1 lô

    def _fill_timing_base_active(self, o):
        """True khi layer fill-timing (lịch cửa sổ cơ bản) áp cho lệnh này — đúng 3 cổng đầu
        của `_fill_timing_mult`, tách ra để `_fill_lag_due` đọc CÙNG điều kiện (không chép)."""
        return bool(self.cfg.get("fill_timing_enabled", True)
                    and o.urgency != "high"
                    and not (self.cfg.get("fill_timing_live_gate", True)
                             and self.cfg.get("mode") != "paper"))

    def _fill_lag_due(self, o, now):
        """True = parent `o` đã qua HẾT cửa sổ thực thi theo lịch của chính nó ⇒ được tính vào
        cảnh báo `fill_lagging` lúc `now`. Mốc sàn 11:00 (30' trước đóng phiên sáng) như cũ.

        Vì sao không kiểm mọi parent lúc 11:00 (arch-review 2026-11-16, vòng 2): lịch HYBRID
        LIVE HOÃN mọi lệnh MUA tới block 11:00 và trải tới 13:45 (`_hybrid_defer`) ⇒ ngày
        chỉ-mua luôn ~0% lúc 11:00 ⇒ nổ sai theo thiết kế (replay journal thật: 13 ca).
          • HYBRID bật cho lệnh này → due khi `_hybrid_sched` hết block (blocks_left == 0):
            BUY sau 13:45, SELL sau 10:15 (đọc thẳng hybrid_*_blocks, không hardcode).
          • Chỉ fill-timing cơ bản → due sau cuối cửa sổ của chiều đó (buy/sell_window_end).
          • Uniform → due từ 11:00."""
        t = now.time()
        if t < dt.time(11, 0):
            return False
        if self._hybrid_active(o):
            return self._hybrid_sched(o, now)[1] == 0
        if self._fill_timing_base_active(o):
            key = "buy_window_end" if o.side == "buy" else "sell_window_end"
            return t >= _parse_hhmm(self.cfg.get(key, "11:15" if o.side == "buy" else "09:45"))
        return True

    def _fill_timing_mult(self, o, now):
        """Fill-Timing Layer (Layer-3): trả interval multiplier theo cửa sổ tối ưu.
        1.0 = tốc độ bình thường (trong cửa sổ); N = interval × N (ngoài cửa sổ).
        BUY: tập trung 10:45-11:15 (đáy intraday); sáng sớm = slow; chiều = normal.
        SELL: tập trung Open 09:15-09:45 (morning premium); còn lại = slow.
        Khi `fill_timing_hybrid_enabled` bật, hai quy tắc gom-cửa-sổ trên được THAY bằng lịch
        HYBRID trải block (xem `_hybrid_mult`); mọi cổng/hành vi khác giữ nguyên.
        """
        if not self._fill_timing_base_active(o):
            return 1.0
        t = now.time()
        mult = self.cfg.get("fill_timing_outside_mult", 4.0)
        if o.side == "buy":
            # Gap-adaptive override: abnormal DOWN-gap → full speed at open 09:15-09:45
            # Điều kiện override tách ra `_gap_override_active` (hàm thuần) để nhánh
            # `_cancel_stale → _would_be_unchanged` đánh giá được CÙNG một điều kiện mà không
            # phụ thuộc thứ tự gọi trong step(); dict dưới đây chỉ còn nuôi ghi chú journal.
            # Ngoài 09:15-09:45: rơi xuống quy tắc thường như cũ.
            self._last_gap_override.pop(o.ticker, None)
            if self._gap_override_active(o, now):
                self._last_gap_override[o.ticker] = self._gap_z_cache.get(o.ticker)
                return 1.0
            if self._hybrid_active(o):
                # HYBRID thay quy tắc gom-cửa-sổ bên dưới; đặt SAU gap-adaptive để override
                # down-gap (ưu tiên rủi ro) vẫn thắng như trước.
                return self._hybrid_mult(o, now)
            # Phiên chiều (13:00+): morning premium không còn → tốc độ bình thường
            if t >= dt.time(13, 0):
                return 1.0
            ws = _parse_hhmm(self.cfg.get("buy_window_start", "10:45"))
            we = _parse_hhmm(self.cfg.get("buy_window_end", "11:15"))
            return 1.0 if ws <= t < we else mult
        else:  # sell: tập trung ở Open
            if self._hybrid_active(o):
                return self._hybrid_mult(o, now)
            ws = _parse_hhmm(self.cfg.get("sell_window_start", "09:15"))
            we = _parse_hhmm(self.cfg.get("sell_window_end", "09:45"))
            return 1.0 if ws <= t < we else mult

    def _extreme_regime(self, o, q, now):
        """Wrapper memoize theo (ticker, now) quanh `_extreme_regime_raw` — trong 1 chu kỳ step(),
        cả `_would_be_unchanged` (qua _cancel_stale) LẪN `_place_slices` đều cần biết trạng thái
        EXTREME; nếu gọi thẳng hàm mutating bên dưới 2 lần sẽ đếm-đôi bộ đếm 2-poll-confirm (kích
        chỉ sau 1 chu kỳ thay vì 2, phá vỡ debounce chống nhiễu). Chỉ tính THẬT 1 lần/(ticker, now)."""
        key = (o.ticker, now)
        if key not in self._extreme_cache:
            self._extreme_cache[key] = self._extreme_regime_raw(o, q, now)
        return self._extreme_cache[key]

    def _extreme_regime_raw(self, o, q, now):
        """EXTREME_DOWN gate (proposal §3c) — ADDITIVE, gated by extreme_regime_enabled (default OFF
        trong config.DEFAULTS; BẬT theo account qua `overrides` — tính đến 2026-12-05 đang bật trên
        paper `main` và LIVE ZaloPay + SpaceX).

        Trả True chỉ khi mã đang trong nhịp GIẢM bất thường đã xác nhận:
          (i)  last nằm trong extreme_band của SÀN ngày (cận limit-down) — chỉ cần quote, HOẶC
          (ii) r15 giảm mạnh hơn extreme_move_z × rvol_20d (rvol lấy từ _gap_ref nếu đã nạp).
        Cần 2 poll liên tiếp xác nhận mới kích; đã kích thì giữ active extreme_cooldown_min phút
        (debounce nhiễu). Fail-safe: thiếu dữ liệu → False (NORMAL). Không bao giờ raise.
        Gọi qua wrapper `_extreme_regime` — KHÔNG gọi trực tiếp (tránh đếm-đôi, xem docstring trên).
        """
        if not self.cfg.get("extreme_regime_enabled", False):
            return False
        st = self._extreme_state.setdefault(o.ticker, {"n": 0, "until": None})
        if st["until"] and now < dt.datetime.fromisoformat(st["until"]):
            return True                      # đang trong cooldown → giữ active
        try:
            last = q.last or q.ref
            if not last or last <= 0:
                st["n"] = 0
                return False
            trig = False
            floor = q.floor if (q.floor and q.floor > 0) else None
            if floor and last <= floor * (1 + self.cfg.get("extreme_band", 0.03)):
                trig = True                  # (i) cận sàn — trigger backtest đã validate
            if not trig:                     # (ii) nhịp giảm intraday bất thường vs rvol 20d
                ref = self._gap_ref.get(o.ticker)
                rvol = ref.get("rvol_20d") if ref else None
                if rvol and rvol > 0:
                    r = self._r15(o.ticker, now)
                    if r is not None and r < -self.cfg.get("extreme_move_z", 3.0) * rvol:
                        trig = True
            if not trig:
                st["n"] = 0
                return False
            st["n"] += 1
            if st["n"] >= 2:                 # 2-poll confirm → kích + đặt cooldown
                st["until"] = (now + dt.timedelta(
                    minutes=self.cfg.get("extreme_cooldown_min", 15))).isoformat(timespec="seconds")
                return True
            return False
        except Exception:
            return False

    def _floor_guard_buy(self, o, q):
        """Poll-1 floor-proximity BUY guard — đóng lỗ hổng PNJ (job Taylor_20260713_075836):
        2-poll confirm của `_extreme_regime` cố ý trễ 1 lần đánh giá, nhưng slice MUA đầu
        tiên vẫn được đặt trong cửa sổ đó; với NAV nhỏ (lệnh ≤ max_child_value = 1 slice)
        toàn bộ lệnh khớp tại sàn TRƯỚC khi gate arm — và vì đã có open child, gate không
        bao giờ được đánh giá lại cho lệnh đó.

        Guard này STATELESS (chỉ đọc quote hiện tại, không đếm, không cooldown, không đụng
        `_extreme_state`) và CHỈ chặn chiều MUA: cận-sàn là fact cứng từ quote (floor là
        ranh giới tuyệt đối), 1 quote lỗi chỉ làm trễ slice mua 1 chu kỳ (20s–8p) — không
        đặt lệnh sai giá, không kích sell-to-floor. Trigger (ii) 3-sigma (nhiễu thật) vẫn
        giữ nguyên 2-poll qua `_extreme_regime`. Fail-safe: thiếu floor/last → False.
        Gated bởi extreme_regime_enabled — tính đến 2026-12-05 đang bật trên paper `main` và LIVE
        ZaloPay + SpaceX, nên guard này CHẠY trên đường tiền thật."""
        if not self.cfg.get("extreme_regime_enabled", False):
            return False
        try:
            last = q.last or q.ref
            floor = q.floor if (q.floor and q.floor > 0) else None
            return bool(floor and last and last > 0
                        and last <= floor * (1 + self.cfg.get("extreme_band", 0.03)))
        except Exception:
            return False

    def _extreme_armed(self, o, now):
        """EXTREME đã kích và còn trong cooldown. Đọc STATE đã armed, KHÔNG gọi quote lại —
        gọi được từ mọi chỗ, kể cả trước khi có quote. Nguồn duy nhất cho cả
        `_extreme_slice_mult` lẫn cổng bypass của HYBRID (`_hybrid_bypass`)."""
        if not self.cfg.get("extreme_regime_enabled", False):
            return False
        st = self._extreme_state.get(o.ticker)
        try:
            return bool(st and st.get("until")
                        and now < dt.datetime.fromisoformat(st["until"]))
        except Exception:
            return False   # state rác → coi như bình thường (fail-safe, không đổi nhịp)

    def _extreme_slice_mult(self, o, now):
        """1.0 bình thường; extreme_slice_mult khi mã đang active EXTREME (rút ngắn nhịp
        cancel/reprice để đuổi kịp sổ lệnh tụt). Đọc state đã armed, KHÔNG gọi quote lại."""
        return (self.cfg.get("extreme_slice_mult", 0.25)
                if self._extreme_armed(o, now) else 1.0)

    def _count_place_fail(self, ps, o, note, now):
        """Đếm PLACE_FAIL CẤU TRÚC liên tiếp CÙNG một lỗi cho CÙNG parent order; quá
        `PLACE_FAIL_STRUCTURAL_LIMIT` thì DỪNG đặt lệnh mã đó (journal + báo bus).

        Chỉ đếm lỗi CẤU TRÚC (`_place_fail_structural`). Lỗi TẠM THỜI (timeout, mất kết nối,
        rate-limit, 5xx) KHÔNG bao giờ dừng retry và RESET bộ đếm — chuỗi thử lại của nó phải
        giữ nguyên hành vi cũ từng byte. Lỗi cấu trúc KHÁC chuỗi cũ cũng reset: dừng chỉ dành
        cho cùng một lỗi lặp lại y hệt.

        PHẠM VI CỦA CỜ = MỘT TIẾN TRÌNH. `_clear_place_blocks` xoá nó mỗi lần executor khởi
        động lại (kể cả `run_bot.sh` 13:00 resume cùng plan) — cố ý, xem docstring ở đó:
        "sửa nguyên nhân rồi restart" phải hồi phục được.

        BẤT ĐỐI XỨNG CÓ CHỦ Ý ở `_atc_sweep`: nó KHÔNG đọc cờ này, nên một lệnh BÁN bị chặn
        vẫn được thử MỘT lần ở phiên ATC (`atc_remainder_sell=True`, config.py) — lưới an toàn
        cuối cùng, nhưng hệ quả là phần còn lại bị xả trọn trong 1 lệnh ATC thay vì cắt lát.
        Lệnh MUA KHÔNG có lưới này (`atc_remainder_buy=False`) ⇒ mua bị chặn là không thực thi
        trong phiên chạy đó.

        GỠ CHẶN THỦ CÔNG (khi không muốn đợi restart): xoá khoá `place_blocked` của parent
        tương ứng trong `data/execution_logs/state_{label}_{plan_date}.json`, hoặc khởi động
        lại bot — `kb/ops_runbook.md` § PLACE_FAIL_STOPPED.
        """
        if not _place_fail_structural(note):
            ps["place_fail_streak"] = 0
            ps["place_fail_note"] = ""
            return
        if ps.get("place_fail_note") == note:
            ps["place_fail_streak"] = int(ps.get("place_fail_streak") or 0) + 1
        else:
            ps["place_fail_note"] = note
            ps["place_fail_streak"] = 1
        if ps["place_fail_streak"] < PLACE_FAIL_STRUCTURAL_LIMIT or ps.get("place_blocked"):
            return
        ps["place_blocked"] = True
        ps["place_blocked_ts"] = now.isoformat(timespec="seconds")
        reason = (f"{ps['place_fail_streak']} lượt PLACE_FAIL liên tiếp cùng lỗi CẤU TRÚC "
                  f"\"{note}\" — DỪNG đặt lệnh mã này trong TIẾN TRÌNH này (lỗi không tự "
                  f"lành; thử lại chỉ tốn quota API). GỠ: sửa nguyên nhân rồi khởi động lại "
                  f"bot (cờ tự xoá — xem _clear_place_blocks), hoặc xoá khoá 'place_blocked' "
                  f"của parent {o.id} trong state_{self.label}_{self.plan.plan_date}.json. "
                  f"Lệnh BÁN vẫn còn MỘT lần thử ở phiên ATC; lệnh MUA thì không.")
        self._journal("PLACE_FAIL_STOPPED", o, note=reason)
        _publish_bot_event("error", "PLACE_FAIL_STOPPED", {
            "account": self.label, "ticker": o.ticker, "side": o.side,
            "parent_id": o.id, "plan_date": self.plan.plan_date,
            "attempts": ps["place_fail_streak"], "error": note,
            "note": reason,
        })

    def _place_slices(self, now, phase, ghost_tickers=(), positions=None):
        base_interval = self.cfg["slice_interval_min"] * 60
        for o in sorted(self.plan.orders, key=lambda x: x.priority):
            ps = self.state["parents"][o.id]
            if ps["done"] or self._open_child(ps):
                continue
            if o.ticker in ghost_tickers:
                continue  # idempotency guard — xem _ghost_tickers
            if self._lever_buy_paused(o):
                continue
            if ps.get("place_blocked"):
                # Đã dừng vì lỗi CẤU TRÚC lặp lại (xem _place_fail_structural) — không thử
                # lại tới hết phiên/plan này. Bỏ ở ĐÂY (không phải ở chỗ bắt lỗi) để chặn
                # luôn cả phần đo quote/sức mua phía dưới, đúng mục đích tiết kiệm quota API.
                continue
            # Populate gap_z cache before interval decision (gap_adaptive BUY only)
            if (o.side == "buy" and self.cfg.get("gap_adaptive_enabled", False)
                    and o.ticker not in self._gap_z_cache
                    and now.time() >= dt.time(9, 15)):
                q_pre = self.broker.get_quote(o.ticker)
                if q_pre and q_pre.ok():
                    self._cache_gap_z(o.ticker, q_pre)
            interval = base_interval * self._fill_timing_mult(o, now)
            if self._hybrid_defer(o, now):
                # ─── NẠP EXTREME TRƯỚC KHI HOÃN (chống deadlock khởi động) ───────────────
                # `continue` bên dưới chặn luôn đường DUY NHẤT nạp `_extreme_state` (lời gọi
                # `_extreme_regime` ở phía dưới hàm này) — mà `_cancel_stale` chỉ poll lại cho
                # lệnh ĐÃ có con đang mở, thứ mà lệnh bị hoãn không bao giờ có. Hệ quả: bộ đếm
                # 2-poll-confirm không bao giờ tăng ⇒ `_extreme_armed` mãi False ⇒ cổng
                # `_hybrid_bypass` (sinh ra để cứu chính tình huống này) KHÔNG BAO GIỜ mở được
                # trong đúng khoảng hoãn (BÁN 09:00-09:15, MUA 09:00-11:00).
                # quant-skeptic vòng 2 (2026-08-10) tái lập bằng code thật: lệnh BÁN cắm sàn từ
                # mở cửa đặt **0 lệnh** suốt 09:00-09:15 khi bật HYBRID, trong khi bản TRƯỚC
                # HYBRID xả trọn 8000 ngay 09:00 — tức HYBRID làm TỆ HƠN nền cũ đúng vào cửa sổ
                # nguy hiểm nhất (gap-down ở mở cửa). Vòng 1 vá "armed mà không bypass"; lỗ này
                # là "không bao giờ armed được", nặng hơn.
                # An toàn khỏi đếm-đôi: `_extreme_regime` memoize theo (ticker, now) nên poll ở
                # đây và lời gọi ở dưới trong CÙNG chu kỳ chỉ tính 1 lần.
                # THROTTLE (đo thật, không phỏng đoán): không throttle thì mỗi lệnh MUA bị hoãn
                # gọi `get_quote` MỖI chu kỳ 20s suốt 09:15-11:00 — đo được **+359 lời gọi/lệnh**
                # (kế hoạch 10 lệnh: +3.590/phiên) so với 1 lời gọi ở nền trước HYBRID, vì
                # `PHSBroker.get_quote` chỉ cache TTL 3s < `poll_interval_sec`=20. Đây là chi phí
                # THẬT và rơi NGAY khi bật cờ trên paper `main` (account đó đã bật sẵn
                # `extreme_regime_enabled` + `gap_adaptive_enabled` trong `overrides`).
                # Bộ đếm 2-poll-confirm KHÔNG cần độ phân giải 20s: throttle theo TICKER (không
                # theo lệnh — nhiều lệnh cùng mã trong 1 chu kỳ nay chỉ tốn 1 quote) xuống
                # `extreme_defer_poll_sec`=60 ⇒ arm chậm nhất ~2 phút KHI QUOTE CHẠY ĐƯỢC (xem
                # đoạn kế), số lời gọi giảm ~6× (10 lệnh: 3.590 → ~120). Đánh đổi đã cân: trễ ≤2'
                # để phát hiện sập, đổi lấy tải API về đúng bậc độ lớn cũ. Đặt 0 ⇒ tắt throttle.
                # ĐÓNG DẤU THỜI GIAN **CHỈ KHI POLL THÀNH CÔNG** (vá quant-skeptic REFUTED vòng 4,
                # 2026-08-10): `PHSBroker.get_quote` `return None` khi có exception (brokers.py:297
                # — hành vi ĐÃ CÓ SẴN, không phải giả thuyết). Bản trước đóng dấu TRƯỚC khi biết
                # quote có ok không ⇒ 1 lần quote lỗi "tiêu" trọn 60s throttle mà bộ đếm
                # 2-poll-confirm không nhích ⇒ dưới chuỗi lỗi lặp đúng nhịp 60s, lệnh BÁN khẩn kẹt
                # SẠCH cả cửa sổ hoãn — đúng deadlock vòng 2, chỉ khác lối vào. Reviewer tái lập
                # trên code thật: quote lỗi suốt 09:00-09:15 ⇒ 0 lệnh đặt.
                # Vì sao KHÔNG chọn "backoff ngắn hơn (5-10s) cho lần lỗi": `_place_slices` chỉ
                # được gọi mỗi `poll_interval_sec`=20s, nên MỌI backoff <20s cho ra đúng một hành
                # vi "thử lại chu kỳ sau" — chỉ khác là thêm 1 knob làm người đọc tưởng có thể
                # tinh chỉnh. Đóng dấu-khi-thành-công đạt cùng kết quả, ít code hơn, và nói đúng
                # ngữ nghĩa: throttle giãn nhịp POLL ĐÃ ĐO ĐƯỢC GIÁ, không giãn nhịp THỬ.
                # Trần chi phí không đổi: lỗi quote liên tục ⇒ thử lại mỗi chu kỳ = ĐÚNG nhịp nền
                # trước khi có throttle (không tệ hơn), và khi ấy đường đặt lệnh thường cũng đang
                # `NO_QUOTE` — không có tình huống "HYBRID kẹt còn nền chạy được".
                if self.cfg.get("extreme_regime_enabled", False):
                    _gap = self.cfg.get("extreme_defer_poll_sec", 60)
                    _prev = self._extreme_defer_poll.get(o.ticker)
                    if _prev is None or (now - _prev).total_seconds() >= _gap:
                        q_ext = self.broker.get_quote(o.ticker)
                        if q_ext is not None and q_ext.ok():
                            self._extreme_defer_poll[o.ticker] = now
                            self._extreme_regime(o, q_ext, now)
            # Hỏi LẠI: nếu poll trên vừa arm EXTREME thì `_hybrid_bypass` đã mở ⇒ KHÔNG hoãn nữa,
            # rơi xuống đặt lệnh bình thường như thời chưa có HYBRID.
            if self._hybrid_defer(o, now):
                # Ghi journal ĐÚNG 1 LẦN/parent (poll 20s × N lệnh sẽ ngập file nếu ghi mỗi
                # vòng) — đủ để người trực biết vì sao chưa có lệnh nào, không phải im lặng.
                if o.id not in self._hybrid_deferred:
                    self._hybrid_deferred.add(o.id)
                    _in, _left = self._hybrid_sched(o, now)
                    self._journal("HYBRID_DEFER", o, note=(
                        f"lịch HYBRID: ngoài block, còn {_left} block phía trước — chờ block "
                        f"kế tiếp (hết cửa sổ sẽ tự đặt bình thường)"))
                continue
            if ps["last_slice_ts"]:
                since = (now - dt.datetime.fromisoformat(ps["last_slice_ts"])).total_seconds()
                if since < interval and ps["children"] and not self._split_leg_completed(ps):
                    continue
            q = self.broker.get_quote(o.ticker)
            if q is None or not q.ok():
                self._journal("NO_QUOTE", o, note="thiếu quote — thử lại sau")
                continue
            extreme_down = self._extreme_regime(o, q, now)
            if extreme_down and o.side == "buy":
                self._journal("EXTREME_PAUSE", o, note="EXTREME_DOWN → tạm dừng mua, T+1 re-sync")
                continue
            if o.side == "buy" and not extreme_down and self._floor_guard_buy(o, q):
                # đóng cửa sổ poll-1: chặn slice mua NGAY khi quote cận sàn, không chờ
                # 2-poll confirm (xem _floor_guard_buy); _extreme_regime ở trên đã đếm
                # poll này nên nếu cận-sàn là thật, gate sẽ arm bình thường ở poll kế.
                self._journal("EXTREME_FLOOR_GUARD", o,
                              note="quote cận sàn (fact cứng) → chặn slice mua từ poll 1, "
                                   "thử lại chu kỳ sau")
                continue
            blocked = self._rule_a_ref_guard(o, q)
            if blocked is not None:
                reason, ginfo = blocked
                self._journal("RULE_A_REF_BLOCK", o, price=ginfo.get("ceiling_vnd"),
                              note=f"[{ginfo.get('check')}] {reason}")
                key = (o.ticker, ginfo.get("check"))
                if key not in self._rule_a_blocked:
                    self._rule_a_blocked.add(key)
                    _publish_bot_event("error", "RULE_A_REF_PRICE_MISMATCH", {
                        "account": self.label, "plan_date": self.plan.plan_date,
                        "order_id": o.id, "reason": reason, **ginfo})
                continue
            cross, dip_note = self._decide_cross(o, now, q)
            if extreme_down:                 # o.side == "sell" (buy đã pause ở trên)
                cross, dip_note = True, "EXTREME_DOWN sell-to-floor"
            px = self._limit_price(o, q, cross, extreme=extreme_down)
            if px is None:
                hard = self._hard_buy_ceiling(o)
                if hard:
                    # Phân biệt rõ với NO_QUOTE/WAIT_CASH: lỡ phiên vì TRẦN, không phải vì lỗi.
                    self._journal("HARD_CEILING_BLOCK", o, price=hard, note=(
                        f"giá thấp nhất đặt được (sàn {q.floor:,.0f}) > trần {hard:,.0f}đ "
                        f"— KHÔNG đặt lệnh mua, thử lại chu kỳ sau"))
                hard_floor = self._hard_sell_floor(o)
                if hard_floor:
                    self._journal("HARD_FLOOR_BLOCK", o, price=hard_floor, note=(
                        f"giá cao nhất đặt được (trần {q.ceiling or 0:,.0f}) < sàn bán {hard_floor:,.0f}đ "
                        f"— KHÔNG đặt lệnh bán, thử lại chu kỳ sau"))
                continue
            qty = self._child_qty(o, ps, q, px, now)
            if qty <= 0:
                self._journal("WAIT_QUOTA", o, note="hết quota participation/đợi KL")
                continue
            # qty < LOT past this point means _child_qty returned a genuine odd-lot
            # remainder (verified 2026-07-09 to place fine as a normal LO order — see
            # _child_qty) — falls through to the same place_order() call below as any
            # round-lot slice, no special-casing needed.
            if o.side == "sell" and positions is not None:
                # KL "total" có thể gồm cổ phiếu mua chưa qua T+2 (chưa bán được) —
                # broker phân biệt total vs sellable (xem BrokerBase.get_positions).
                # Cap theo sellable thay vì để place_order() tự trả HTTP 400 mỗi slice —
                # tránh lặp vô ích hàng trăm lần/phiên khi lô hàng vẫn đang chờ T+2 về
                # (quan sát 2026-07-06: ~2000 lần PLACE_FAIL "Trade quantity not enough"
                # trên đúng các mã mua T-2 phiên trước, tự hết khi sang phiên chiều T+2).
                sellable = (positions.get(o.ticker) or {}).get("sellable")
                if sellable is not None:
                    # qty<LOT ở đây là cổ phiếu lẻ (xem _child_qty) — so trực tiếp với
                    # sellable thật, KHÔNG round_lot() nó (round_lot(10)=0 sẽ lại zero-
                    # hoá đúng phần lẻ này, tái diễn cùng bug — xem kb/INCIDENTS.md
                    # 2026-07-09).
                    cap = sellable if qty < LOT else round_lot(sellable)
                    if cap < (qty if qty < LOT else LOT):
                        self._journal("WAIT_T2_SETTLEMENT", o, note=(
                            f"chỉ {sellable:,} cp sellable (có thể đang chờ T+2 về) — "
                            f"chưa đặt lệnh bán, thử lại chu kỳ sau"))
                        continue
                    qty = min(qty, cap)
            # Không gói vay nào đủ hàng ⇒ chỉ đặt CHÂN đầu (≤ sellable 1 gói, đúng id gói);
            # có gói đủ ⇒ leg None ⇒ lời gọi place_order byte-identical với trước.
            place_kw, sell_lp = {}, None
            leg = self._sell_split_leg(o, qty)
            if leg is not None:
                qty, sell_lp = leg
                place_kw = {"sell_loan_package_id": sell_lp}
            if o.side == "buy":
                need = qty * px * 1.0025
                if self.broker.get_cash() < need:
                    # availableCash chưa đủ ≠ hết sức mua: broker cộng tiền bán chờ về
                    # (T+0 reuse) vào sức mua ppse TRƯỚC KHI availableCash cập nhật —
                    # xác nhận thực nghiệm 2026-07-07 (ZaloPay: bán MSH 09:42, ppse đủ
                    # tiền lúc 09:56, availableCash vẫn đứng yên; user dự đoán đúng cơ
                    # chế). Hỏi CHÍNH broker trước khi kết luận thiếu tiền; broker không
                    # hỗ trợ/lỗi → None → giữ WAIT_CASH như cũ (fail-safe). Nếu ppse nói
                    # đủ mà thực tế không đủ, place_order sẽ bị broker từ chối → chỉ 1
                    # dòng PLACE_FAIL, không rủi ro tiền.
                    # Đo sức mua bằng ĐÚNG gói vay lệnh này sẽ dùng: lệnh đòn bẩy CAPIT đi ra
                    # bằng gói 1840 (initialRate 0,5 ⇒ sức mua gấp đôi 1841). Hỏi bằng gói
                    # default trong khi đặt bằng 1840 sẽ báo thiếu tiền ở đúng nửa phần vay
                    # (arch-reviewer 2026-08-03 #2) — và WAIT_CASH đó không phân biệt được
                    # với thiếu tiền thật.
                    # Gói vay HIỆU LỰC (đúng cách place_order giải: đòn bẩy chỉ định phải
                    # validate được, còn lại giải gói hợp lệ theo MÃ) — đo bằng gói thô của
                    # lệnh là bug DRI/UPCOM 2026-08-07: lp=None ⇒ ppse hỏi gói default 1841
                    # (mainboard-only) ⇒ reject ⇒ WAIT_CASH vô hạn dù thừa tiền.
                    _eff_lp, _ = _effective_loan_package(o, self.broker)
                    qmax = self.broker.get_max_buy_qty(o.ticker, px, loan_package_id=_eff_lp)
                    if qmax is None or qmax < qty:
                        self._journal("WAIT_CASH", o, qty=qty, price=px,
                                      note="thiếu tiền — chờ lệnh bán khớp"
                                      + (f" (sức mua broker {qmax} cp < {qty})" if qmax is not None else ""))
                        continue
            order_attempt_epoch_ms = int(time.time() * 1000)
            try:
                oid = self.broker.place_order(o.ticker, qty, o.side, price=px,
                                              cash_only=getattr(o, "cash_only", False),
                                              loan_package_id=getattr(o, "loan_package_id", None),
                                              **place_kw)
            except Exception as e:
                retry = self._retry_tick_mismatch(o, q, cross, extreme_down, px, qty, e,
                                                  place_kw)
                if retry is None:
                    self._journal("PLACE_FAIL", o, qty=qty, price=px, note=str(e))
                    self._count_place_fail(ps, o, str(e), now)
                    continue
                oid, px = retry
            child = {"oid": oid, "qty": qty, "price": px, "filled": 0, "status": "open",
                     "ts": now.isoformat(timespec="seconds")}
            if sell_lp is not None:
                child["sell_lp"] = sell_lp     # chỉ chân tách mang khoá ⇒ state cũ y nguyên
            ps["children"].append(child)
            # Đặt lệnh THÀNH CÔNG ⇒ chuỗi lỗi cấu trúc đứt. Không reset thì "Trade quantity not
            # enough" ở các lần chuyển chân tách (đã có chân khớp xen giữa) cộng dồn ⇒ chặn oan.
            ps["place_fail_streak"] = 0
            ps["place_fail_note"] = ""
            self.shared[o.ticker] = self.shared.get(o.ticker, 0) + qty  # reserve quota
            ps["last_slice_ts"] = now.isoformat(timespec="seconds")
            capped = (o.side == "buy" and cross and q.ask and px < q.ask)
            ft_mult = self._fill_timing_mult(o, now)
            gap_note = (f"GAP_OPEN_OVERRIDE gap_z={self._last_gap_override[o.ticker]:.2f}"
                        if o.ticker in self._last_gap_override else "")
            if not self.cfg.get("fill_timing_enabled"):
                ft_note = ""
            elif self._hybrid_active(o):
                # Giữ nguyên chuỗi "ft:in-window" để bộ đếm adherence sẵn có
                # (execution_quality_review.py: contains "ft:" ∧ "in-window") vẫn đọc được
                # phiên HYBRID; phần "hyb:blk" thêm chi tiết trải block để kiểm lịch.
                _in_blk, _blk_left = self._hybrid_sched(o, now)
                ft_note = (f"ft:in-window hyb:blk left={_blk_left}" if _in_blk
                           else f"ft:out×{ft_mult:.0f} hyb")
            else:
                ft_note = ("ft:in-window" if ft_mult == 1.0 else f"ft:out×{ft_mult:.0f}")
            notes = [n for n in (dip_note,
                                 "nằm chờ tại trần đuổi" if capped else "",
                                 gap_note, ft_note,
                                 f"tách gói vay {sell_lp}" if sell_lp is not None else "") if n]
            baseline_note = "; ".join(notes)
            self._journal("PLACE", o, oid, qty, px, note=baseline_note)
            # Idempotency: ghi state NGAY sau khi broker xác nhận đặt lệnh, không đợi hết
            # step() mới lưu — thu hẹp cửa sổ "lệnh đã đặt nhưng state chưa biết" (từ cả
            # 1 chu kỳ đa mã xuống 1 lần ghi JSON) nếu process bị kill giữa chừng.
            self._save_state()
            # Telemetry PHẢI sau state idempotency: không được nới cửa sổ ghost-order chỉ để
            # đổi lấy một observation nghiên cứu. Lỗi telemetry bị nuốt trong hàm.
            self._order_book_shadow(o, q, oid, qty, px, cross, baseline_note,
                                    order_attempt_epoch_ms)

    def _atc_split_skip(self, o, ps, remaining, leg):
        """ATC không đặt được vì không gói vay nào giữ ≥1 lô chẵn. KHÔNG đặt cờ vĩnh viễn
        (positions chỉ là ảnh chụp 1 lần, gói có thể đổi sau khi lệnh khớp): journal ĐÚNG 1 lần
        rồi thử lại ở vòng sau."""
        if ps.get("atc_split_skip_noted"):
            return
        ps["atc_split_skip_noted"] = True
        self._journal("ATC_SPLIT_SKIP", o, note=(
            f"ATC: không gói vay nào giữ ≥1 lô chẵn cho {remaining}cp (chân lớn "
            f"nhất {leg[0]}cp @gói {leg[1]}) — ATC không nhận lô lẻ, chưa quét ATC "
            f"(thử lại vòng sau)"))
        self._save_state()

    def _atc_sweep(self, ghost_tickers=(), positions=None):
        for o in self.plan.orders:
            ps = self.state["parents"][o.id]
            if ps["done"] or ps["atc_sent"] or ps.get("atc_unsupported"):
                continue
            if o.ticker in ghost_tickers:
                continue  # idempotency guard — xem _ghost_tickers
            if self._lever_buy_paused(o):
                continue
            # `place_blocked` CỐ Ý không chặn ở đây: ATC là lần thử CUỐI cho lệnh đã bị dừng
            # vòng slice (xem _count_place_fail). Dấu vết ATC_AFTER_BLOCK được ghi NGAY TRƯỚC
            # lần đặt lệnh thật ở dưới — ghi ở đây là khẳng định "vẫn thử" trước khi đọc
            # `atc_remainder_*`, tức nói sai 45 lượt/phiên cho mọi lệnh MUA bị chặn
            # (atc_remainder_buy=False → `continue` ngay dòng dưới). arch-review R2 F5, §29.
            flag = (self.cfg["atc_remainder_sell"] if o.side == "sell"
                    else self.cfg["atc_remainder_buy"])
            if not flag:
                continue
            # UPCOM không có phiên khớp định kỳ đóng cửa (chỉ HOSE/HNX có ATO/ATC) — DNSE xác
            # nhận thật: HTTP 400 "Invalid ordertype for the exchange" cho MỌI lần gửi order_type=
            # "ATC" trên mã UPCOM, và `_atc_sweep` chạy lại mỗi chu kỳ poll nên lỗi lặp vô hạn tới
            # hết phiên ATC (sự cố SCL/ZaloPay 2026-10-01: 45 lần 14:30:04-14:44:53, 200cp trôi
            # sang phiên sau mà KHÔNG có lệnh nào thay thế). Tra sàn TRƯỚC khi hủy lệnh LO đang mở
            # — UPCOM vẫn khớp liên tục tới hết phiên nên hủy nó để nhường chỗ cho ATC (rồi ATC
            # luôn thất bại) chỉ làm mất đúng cơ hội khớp cuối cùng còn lại.
            #
            # Quote SỐNG có exchange_known=True PHẢI thắng `exchange_override` — override chỉ
            # ghi được HOSE|HNX (`_retry_tick_mismatch`, KHÔNG BAO GIỜ ghi UPCOM) nên tin nó hơn
            # quote sống sẽ bỏ lọt đúng ca một mã UPCOM từng bị tick-mismatch-retry gắn nhầm
            # override="HNX". Quote câm/lỗi/không xác định (exchange_known=False) → rơi về
            # override đã học, rồi fail-open "HOSE" — ATC vẫn được thử như hành vi cũ, không
            # chặn nhầm mã HOSE/HNX vì quote câm.
            try:
                q_ex = self.broker.get_quote(o.ticker)
            except Exception:
                q_ex = None
            if q_ex is not None and getattr(q_ex, "exchange_known", None):
                ex = q_ex.exchange or "HOSE"
            else:
                ex = self.state.get("exchange_override", {}).get(o.ticker) or "HOSE"
            if ex == "UPCOM":
                # Đánh dấu atc_unsupported NGAY ở lần phát hiện ĐẦU TIÊN (cùng cờ với nhánh
                # broker-reject bên dưới — cả hai đều có nghĩa "order_type=ATC không dùng được
                # cho lệnh này") để check đầu vòng lặp (dòng ~2110) `continue` TRƯỚC khi gọi
                # get_quote ở các chu kỳ sau — tránh lặp 45 lần/lệnh/phiên (mỗi get_quote là 2
                # HTTP request, timeout 30s/cái) + 45 dòng UPCOM_SKIP_ATC trùng lặp trong journal.
                ps["atc_unsupported"] = True
                self._journal("UPCOM_SKIP_ATC", o, note=(
                    "UPCOM không hỗ trợ order_type=ATC — bỏ qua quét ATC; LO đang mở (nếu có) vẫn "
                    "chờ khớp tới hết phiên liên tục UPCOM, bot không đặt thêm LO trong pha ATC; "
                    "phần dư chỉ quay lại nếu plan ngày sau sinh lại"))
                self._save_state()  # idempotency: cờ phải sống qua restart, không chỉ qua process
                continue
            if self._hard_buy_ceiling(o):
                # ATC khớp ở GIÁ ĐÓNG CỬA phiên xác định lúc ATC — không đặt được giá,
                # nên KHÔNG có cách nào đảm bảo ≤ trần. Lệnh có trần tuyệt đối chỉ đi
                # đường LO. (atc_remainder_buy mặc định False; guard này để lúc ai đó bật
                # lên thì trần vẫn còn hiệu lực ở MỌI bước, không hở đúng bước cuối phiên.)
                self._journal("HARD_CEILING_SKIP_ATC", o,
                              price=self._hard_buy_ceiling(o),
                              note="lệnh có trần giá tuyệt đối — ATC không đặt được giá, bỏ quét ATC")
                continue
            if self._hard_sell_floor(o):
                # Đối xứng trần mua: ATC khớp giá đóng cửa, không đảm bảo ≥ sàn bán tuyệt đối.
                self._journal("HARD_FLOOR_SKIP_ATC", o, price=self._hard_sell_floor(o),
                              note="lệnh có sàn giá bán tuyệt đối — ATC không đặt được giá, bỏ quét ATC")
                continue
            c = self._open_child(ps)
            _still_open_qty = 0
            if c and o.side == "sell":
                # Quyết định TRƯỚC khi huỷ LO: nếu ATC chắc chắn không đặt được (chân tách < 1 lô
                # chẵn) thì huỷ LO chỉ làm mất cơ hội khớp cuối. LO đang mở KHÔNG giữ
                # tradeQuantity (chỉ giảm khi khớp) ⇒ positions hiện tại đã phản ánh đúng.
                _pre = round_lot(o.qty - ps["filled"])
                _sell = (positions.get(o.ticker) or {}).get("sellable") if positions else None
                if _sell is not None:
                    _pre = min(_pre, round_lot(_sell))
                _pleg = self._sell_split_leg(o, _pre) if _pre >= LOT else None
                if _pleg is not None and _pleg[0] < LOT:
                    self._atc_split_skip(o, ps, _pre, _pleg)
                    continue
            if c:
                try:
                    self.broker.cancel_order(c["oid"])
                    c["status"] = "cancelled"
                    self._release_child(o.ticker, c)
                except Exception as e:
                    # 2026-09-28 (user duyet). TRUOC day: `except Exception: pass` — CAM TUYET DOI,
                    # va luong van chay tiep voi `raw_remaining = o.qty - ps["filled"]`. Cancel that
                    # bai nghia la lenh LO VAN SONG tren so sanh; phan dang treo o do KHONG bi tru,
                    # nen ATC duoc dat cho TOAN BO phan con lai ⇒ LO + ATC cung khop ⇒ **vuot
                    # `o.qty`**. `atc_remainder_sell = True` (config.py:144) ⇒ nhanh nay DANG BAT
                    # chieu BAN. `_ghost_tickers` KHONG che duoc: ca hai oid deu nam trong state,
                    # khong co oid "la" nao.
                    # Sua TOI THIEU, khong dong gi khac trong `_atc_sweep`:
                    #   (1) journal CANCEL_FAIL — kha thi, `cancel_all_open` (:2008+) dung CUNG lenh
                    #       `cancel_order` va da journal dung the;
                    #   (2) TRU phan con song khoi `remaining` ⇒ tong dat ra khong the vuot ke hoach.
                    # Neu phan con song phu kin phan con lai thi `remaining < LOT` ⇒ bo qua ATC luot
                    # nay (bao thu, dung huong).
                    _still_open_qty = max(0, int(c.get("qty") or 0) - int(c.get("filled") or 0))
                    self._journal("CANCEL_FAIL", o, c.get("oid"), _still_open_qty, note=(
                        f"ATC: huy lenh LO that bai ({type(e).__name__}: {e}) — lenh VAN SONG tren"
                        f" so sanh, tru {_still_open_qty}cp dang treo khoi phan quet ATC de khong"
                        f" dat vuot ke hoach"))
            raw_remaining = o.qty - ps["filled"] - _still_open_qty
            remaining = round_lot(raw_remaining)
            if remaining < LOT:
                if 0 < raw_remaining < LOT:
                    # Cổ phiếu lẻ — ATC là loại lệnh phiên đóng cửa CHỈ xác nhận dùng
                    # được cho lô chẵn (lệnh lô lẻ thật verify 2026-07-09 là orderType=
                    # LO, không phải ATC) — KHÔNG đoán ATC cũng hoạt động cho lô lẻ.
                    # _place_slices đã tự đặt LO cho phần lẻ này mỗi chu kỳ trong phiên
                    # thường rồi (xem _child_qty); ATC sweep bỏ qua, để phiên sau tiếp
                    # tục qua đường LO bình thường thay vì thử ATC chưa kiểm chứng.
                    self._journal("ODD_LOT_SKIP_ATC", o, note=(
                        f"ATC: {raw_remaining}cp lẻ — bỏ qua ATC (chưa xác minh ATC cho "
                        f"lô lẻ), tiếp tục đặt qua LO ở phiên sau."))
                continue
            if o.side == "sell" and positions is not None:
                sellable = (positions.get(o.ticker) or {}).get("sellable")
                if sellable is not None:
                    cap = round_lot(sellable)
                    if cap < LOT:
                        self._journal("WAIT_T2_SETTLEMENT", o, note=(
                            f"ATC: chỉ {sellable:,} cp sellable (có thể đang chờ T+2 về) — bỏ qua"))
                        continue
                    remaining = min(remaining, cap)
            # Không gói vay nào đủ `remaining` ⇒ ATC chỉ MỘT chân lô chẵn ở MỘT gói (ATC không
            # nhận lô lẻ, và quét ATC là 1 lệnh/parent — `atc_sent`). Phần ở gói khác KHÔNG được
            # quét ATC hôm nay (bán thiếu, không bao giờ bán vượt hay bị từ chối cả lệnh).
            atc_kw = {}
            leg = self._sell_split_leg(o, remaining)
            if leg is not None:
                if leg[0] < LOT:
                    self._atc_split_skip(o, ps, remaining, leg)
                    continue
                remaining, atc_kw = leg[0], {"sell_loan_package_id": leg[1]}
            if ps.get("place_blocked"):
                # Tới được đây = ATC THẬT SỰ sắp đi ra cho một lệnh đã bị dừng vòng slice.
                self._journal("ATC_AFTER_BLOCK", o, qty=remaining, note=(
                    f"lệnh đang place_blocked ({ps.get('place_fail_note', '')}) — vẫn đặt "
                    f"MỘT lệnh ATC cho {remaining}cp còn lại (lưới an toàn cuối)"))
            try:
                oid = self.broker.place_order(o.ticker, remaining, o.side,
                                              price=None, order_type="ATC",
                                              cash_only=getattr(o, "cash_only", False),
                                              loan_package_id=getattr(o, "loan_package_id", None),
                                              **atc_kw)
                child = {"oid": oid, "qty": remaining, "price": None,
                         "filled": 0, "status": "open",
                         "ts": now_ict().isoformat(timespec="seconds")}
                if atc_kw:
                    child["sell_lp"] = atc_kw["sell_loan_package_id"]
                ps["children"].append(child)
                ps["atc_sent"] = True
                self._journal("ATC", o, oid, remaining, note="quét ATC phần còn lại" + (
                    f" — tách gói vay {atc_kw['sell_loan_package_id']}" if atc_kw else ""))
                self._save_state()  # idempotency: ghi ngay, xem note ở _place_slices
            except Exception as e:
                if self._is_invalid_ordertype(e):
                    # Lưới an toàn PHỤ: nhận diện sàn ở trên đã lọt (quote câm + chưa học
                    # override → fail-open HOSE sai) nhưng broker tự xác nhận order_type không
                    # hợp lệ — đóng đường lặp vô hạn ngay từ lần thử ĐẦU TIÊN, không chờ hết
                    # phiên ATC mới dừng (xem check `ps.get("atc_unsupported")` đầu vòng lặp).
                    ps["atc_unsupported"] = True
                    self._journal("ATC_FAIL", o, note=(
                        f"{e} — order_type=ATC bị sàn từ chối, đánh dấu atc_unsupported để "
                        f"KHÔNG thử lại các chu kỳ sau"))
                else:
                    self._journal("ATC_FAIL", o, note=str(e))

    def cancel_all_open(self, reason):
        for o in self.plan.orders:
            ps = self.state["parents"][o.id]
            c = self._open_child(ps)
            if c:
                try:
                    self.broker.cancel_order(c["oid"])
                    c["status"] = "cancelled"
                    self._release_child(o.ticker, c)
                    self._journal("CANCEL", o, c["oid"], note=reason)
                except Exception as e:
                    if "closed session" in str(e).lower():
                        # Sàn đã đóng ⇒ lệnh vẫn nằm trên sổ sàn và CÓ THỂ đã khớp trong đấu giá
                        # ATC (kết quả công bố sau 14:45). Giữ `open` + đánh dấu để run_session
                        # poll lại, KHÔNG coi là xong (aria-K, ZaloPay VHC 2026-07-10).
                        c["await_atc"] = True
                    self._journal("CANCEL_FAIL", o, c["oid"], note=str(e))

    def _postclose_pending(self):
        """[(order, child)] còn `open` ở parent chưa xong — cùng phạm vi `_sync_fills` đọc."""
        return [(o, c) for o in self.plan.orders
                if not self.state["parents"][o.id]["done"]
                for c in self.state["parents"][o.id]["children"] if c["status"] == "open"]

    # ------------------------------------------------------------ một chu kỳ

    @property
    def all_done(self):
        return all(p["done"] for p in self.state["parents"].values())

    def step(self, now, phase, cont):
        """Một chu kỳ cho account này. → True nếu mọi parent đã xong."""
        ghost_tickers = set()
        try:
            updates = self.broker.poll_orders()
            self._sync_fills(updates)
            ghost_tickers = self._ghost_tickers(updates)
            for t in ghost_tickers - self.state.setdefault("_ghost_warned", {}).keys():
                self.state["_ghost_warned"][t] = now.isoformat(timespec="seconds")
                self._journal("GHOST_ORDER", note=f"{t}: lệnh broker không có trong state — "
                                                   f"TẠM DỪNG mã này, cần người kiểm tra")
                _publish_bot_event("error", "GHOST_ORDER_DETECTED", {
                    "account": self.label, "ticker": t, "plan_date": self.plan.plan_date,
                    "note": "Lệnh tồn tại ở broker nhưng state.json không biết (khả năng crash "
                            "giữa place_order và _save_state). Bot ĐÃ TỰ DỪNG đặt lệnh mới cho "
                            "mã này để tránh double-buy — cần đối soát tay rồi mới cho tiếp tục."
                })
            # Lưới an toàn ĐÒN BẨY CAPIT — gói vay thật trên sổ broker vs tập mã được cấp phép.
            # Cùng đường TẠM DỪNG với ghost order (không tự huỷ lệnh, gọi người thật).
            lever_pause, lever_warns = self._lever_package_audit(updates)
            # Tạm dừng MUA, phải BỀN: lệnh gói lạ bị CANCEL_STALE (0 khớp) thì chu kỳ sau audit
            # không còn thấy nó và bot đặt lại (SpaceX DGC 2026-12-02). Lưu vào state tới HẾT
            # NGÀY hoặc người gỡ. Lệnh BÁN vẫn đi (_lever_buy_paused chỉ chặn mua).
            paused = self.state.setdefault("_lever_paused", {})
            for t in lever_pause - paused.keys():
                paused[t] = now.isoformat(timespec="seconds")
            for w in lever_warns:
                seen = self.state.setdefault("_lever_warned", {})
                if w["ticker"] in seen:
                    continue
                seen[w["ticker"]] = now.isoformat(timespec="seconds")
                self._journal("LEVER_PACKAGE_UNAUTHORIZED", note=w["reason"])
                _publish_bot_event("error", "LEVER_PACKAGE_UNAUTHORIZED", {
                    "account": self.label, "ticker": w["ticker"],
                    "plan_date": self.plan.plan_date, "order_id": w["oid"],
                    "loan_package_id": w["loan_package_id"], "in_plan": w["in_plan"],
                    "note": w["reason"] + " — Bot ĐÃ TỰ DỪNG đặt lệnh MUA mới cho mã này trong HÔM NAY (gỡ: "
                            "kb/ops_runbook.md § LEVER_PACKAGE_UNAUTHORIZED). Đây là "
                            "ĐÒN BẨY KHÔNG ĐƯỢC CẤP PHÉP (nợ vay thật): đối soát ngay với sổ "
                            "lệnh DNSE trước khi cho chạy tiếp."
                })
        except Exception as e:
            # Fail-safe, NOT fail-open: poll_orders() is what the ghost guard depends on to
            # see broker-side state. If it just errored, we have NO visibility this cycle —
            # blindly proceeding with an empty ghost_tickers would silently bypass the guard
            # (quant-skeptic killer objection, verify_finding.sh 2026-07-02). So on a poll
            # failure, block placement for EVERY plan ticker this cycle (same skip path as a
            # confirmed ghost) instead of assuming "no ghosts". _cancel_stale is unaffected
            # (age-based, doesn't need fresh poll data); next cycle's poll retries normally.
            self._journal("POLL_FAIL", note=str(e))
            ghost_tickers = {o.ticker for o in self.plan.orders}
        if self.all_done:
            # Probe harness PAPER: giữ phiên sống thêm để px_hist đủ dài cho `_r15` và để đo
            # band-proximity tại-thời-điểm. Trả False = chưa xong ⇒ `run_session` lặp tiếp,
            # nhưng nhánh này KHÔNG gọi `_place_slices`/`_atc_sweep` nên không có lệnh nào được
            # đặt thêm. Account LIVE: `_probe_linger_active` luôn False ⇒ đường cũ nguyên vẹn.
            if self._probe_linger_active(now, phase):
                try:
                    self._record_prices(now, phase)
                except Exception as e:
                    self._journal("PX_HIST_FAIL", note=str(e))
                self._save_state()
                return False
            self._save_state()
            return True
        try:
            self._record_prices(now, phase)
        except Exception as e:
            self._journal("PX_HIST_FAIL", note=str(e))
        positions = None
        if any(o.side == "sell" for o in self.plan.orders):
            try:
                positions = self.broker.get_positions()
            except Exception as e:
                # Degrade gracefully (not fail-safe-block): sellable-cap is a retry-noise
                # optimization, not a correctness guard like the ghost-order poll above —
                # on failure just fall back to today's existing behavior (attempt the sell,
                # let the broker's own HTTP 400 reject it if not actually sellable yet).
                self._journal("POSITIONS_FAIL", note=str(e))
        if cont:
            self._cancel_stale(now)
            self._place_slices(now, phase, ghost_tickers, positions)
        elif phase == "ATC":
            self._atc_sweep(ghost_tickers, positions)
        self._save_state()
        return self.all_done

    # ------------------------------------------------------------ report

    def write_report(self):
        lines = [f"# Execution report — [{self.label}] {self.plan.plan_date}",
                 f"*Strategy*: {self.plan.strategy} v{self.plan.strategy_version} | "
                 f"*Broker*: {self.broker.name} | "
                 f"*Generated*: {now_ict():%Y-%m-%d %H:%M}", "",
                 "| order | ticker | side | plan qty | filled | % | ref px | avg fill px | children |",
                 "|---|---|---|---:|---:|---:|---:|---:|---:|"]
        tot_plan = tot_fill = 0
        for o in self.plan.orders:
            ps = self.state["parents"][o.id]
            pct = 100.0 * ps["filled"] / o.qty if o.qty else 0
            tot_plan += o.value
            fill_val, avg = _parent_fill_value(o, ps)
            tot_fill += fill_val
            avg_disp = f"{avg:,.0f}" if avg else "-"
            lines.append(f"| {o.id} | {o.ticker} | {o.side} | {o.qty:,} | "
                         f"{ps['filled']:,} | {pct:.0f}% | {o.ref_price:,.0f} | "
                         f"{avg_disp} | {len(ps['children'])} |")
        lines += ["", f"*Plan gross*: {tot_plan/1e6:,.0f}M | "
                      f"*Executed*: {tot_fill/1e6:,.0f}M "
                      f"({100*tot_fill/tot_plan if tot_plan else 0:.0f}%)"]
        with open(self.report_file, "w", encoding="utf-8") as f:
            f.write("\n".join(lines) + "\n")
        print(f"[exec:{self.label}] report → {self.report_file}")
        return tot_plan, tot_fill


# ================================================================ session loop

def _await_postclose_fills(executors, deadline=ATC_POSTCLOSE_DEADLINE,
                           poll_sec=ATC_POSTCLOSE_POLL_SEC):
    """Sau khi vào CLOSED: poll lại sổ lệnh tới khi mọi child còn `open` về trạng thái cuối
    (`OrderUpdate.is_dead`: Filled/Canceled/Rejected/Expired) hoặc tới `deadline` giờ ICT.

    Vì sao: lệnh còn treo khi vào đấu giá ATC (child `_atc_sweep`, hoặc LO chưa khớp — LO cũng
    tham gia ATC) có kết quả công bố SAU 14:45. Trước đây bot poll lần cuối 14:45:05 (lệnh còn
    `New`), huỷ lỗi "closed session" rồi thoát ⇒ ZaloPay 2026-07-10 VHC oid 502431 khớp 600cp
    @57.500 mà state/journal/dnse_raw không bao giờ thấy (Winston aria-I).

    Chỉ chờ khi: hôm nay (ICT) là ngày giao dịch, plan_date == hôm nay, và 14:45 ≤ now < deadline.
    Ngoài cửa sổ (chạy lại tay cuối tuần/lễ/sau deadline — `session_phase` trả CLOSED CẢ NGÀY) ⇒
    journal ATC_POSTCLOSE_SKIP, không chờ: poll của `step()` vừa chạy đã đồng bộ fill.

    Mỗi vòng chỉ ĐỌC: poll_orders() (DNSEBroker tự ghi dnse_raw kind=orders ⇒ EOD leg 2 thấy
    fill) → _sync_fills() (FILL.qty LUỸ KẾ theo child, chỉ ghi khi tăng ⇒ kill giữa chừng rồi chạy
    lại không nhân đôi) → _save_state() (atomic). Không đặt/huỷ lệnh. Có fill mới trong lúc chờ ⇒
    đọc positions + cash 1 lần (ghi dnse_raw MỚI HƠN fill, invariant của daily_nav_snapshot).
    Không child mở (ngày thường) ⇒ return ngay: 0 poll, 0 sleep. Quá hạn ⇒ journal
    ATC_POSTCLOSE_TIMEOUT từng child + 1 bus event/account. BOT_STOP ⇒ ngừng chờ.
    """
    waiting = [e for e in executors if e._postclose_pending()]
    if not waiting:
        return
    start = now_ict()
    today = start.date()
    trading_day = today.weekday() < 5 and not is_holiday(today)
    in_window = SESSIONS_CLOSE <= start.time() < deadline
    for e in list(waiting):
        if not (trading_day and in_window and str(e.plan.plan_date) == today.isoformat()):
            e._journal("ATC_POSTCLOSE_SKIP", note=(
                f"{len(e._postclose_pending())} child còn open nhưng không chờ: ngày giao dịch="
                f"{trading_day}, giờ {start:%H:%M:%S} trong [{SESSIONS_CLOSE:%H:%M}, {deadline:%H:%M})="
                f"{in_window}, plan_date {e.plan.plan_date} == {today}={str(e.plan.plan_date) == today.isoformat()}"))
            waiting.remove(e)
    if not waiting:
        return
    end = dt.datetime.combine(today, deadline)
    seen = {e.label: {} for e in waiting}       # oid -> (status, HH:MM:SS) của poll THÀNH CÔNG gần nhất
    ok_ts = {e.label: None for e in waiting}    # giờ poll thành công gần nhất
    err = {e.label: None for e in waiting}      # lỗi poll gần nhất (nguyên văn)
    filled0 = {e.label: sum(ps["filled"] for ps in e.state["parents"].values()) for e in waiting}
    for e in waiting:
        for o, c in e._postclose_pending():
            e._journal("ATC_POSTCLOSE_WAIT", o, c["oid"], c["qty"],
                       note=f"chờ kết quả ATC tới {deadline:%H:%M} ICT"
                            + (" (huỷ lỗi closed session)" if c.get("await_atc") else ""))
    print(f"[exec] chờ kết quả ATC tới {deadline:%H:%M} ICT: "
          + ", ".join(f"{e.label}={len(e._postclose_pending())} child" for e in waiting))
    aborted = False
    while waiting:
        now = now_ict()
        if os.path.exists(STOP_FILE):
            for e in waiting:
                e._journal("ATC_POSTCLOSE_ABORT", note="BOT_STOP — ngừng chờ kết quả ATC")
            aborted = True
            break
        if now >= end:
            break
        time.sleep(min(poll_sec, (end - now).total_seconds()))
        for e in waiting:
            try:
                updates = e.broker.poll_orders()
                t = now_ict().strftime("%H:%M:%S")
                ok_ts[e.label] = t
                seen[e.label] = {oid: (u.status, t) for oid, u in updates.items()}
                e._sync_fills(updates)
            except Exception as ex:
                err[e.label] = f"{now_ict():%H:%M:%S} {ex}"
                e._journal("POLL_FAIL", note=f"postclose: {ex}")
            e._save_state()
        done = [e for e in waiting if not e._postclose_pending()]
        for e in done:
            e._journal("ATC_POSTCLOSE_DONE",
                       note=f"mọi child về trạng thái cuối sau {(now_ict() - start).seconds}s")
        waiting = [e for e in waiting if e not in done]
    for e in executors:
        if e.label in filled0 and sum(ps["filled"] for ps in e.state["parents"].values()) > filled0[e.label]:
            try:
                e.broker.get_positions()
                e.broker.get_cash()
            except Exception as ex:
                e._journal("POSITIONS_FAIL", note=f"postclose: {ex}")
    if aborted:
        return
    for e in waiting:
        rows = []
        for o, c in e._postclose_pending():
            s = seen[e.label].get(c["oid"])
            if s:
                why = f"poll {s[1]} lệnh vẫn {s[0]}"
            elif ok_ts[e.label]:
                why = f"poll thành công {ok_ts[e.label]} KHÔNG có oid này trong sổ lệnh"
            else:
                why = "chưa poll thành công lần nào sau đóng cửa"
            if err[e.label]:
                why += f"; lỗi poll gần nhất {err[e.label]}"
            rows.append({"order_id": o.id, "ticker": o.ticker, "side": o.side, "oid": c["oid"],
                         "qty": c["qty"], "filled": c.get("filled", 0), "last_seen": why})
            e._journal("ATC_POSTCLOSE_TIMEOUT", o, c["oid"], c["qty"],
                       note=f"quá {deadline:%H:%M} ICT: {why} — đối soát email khớp lệnh")
        if not e.state.get("_atc_postclose_timeout"):
            _publish_bot_event("status", "ATC_POSTCLOSE_TIMEOUT", {
                "account": e.label, "plan_date": e.plan.plan_date, "children": rows,
                "note": f"Quá {deadline:%H:%M} ICT vẫn còn lệnh chưa về trạng thái cuối — state/"
                        "journal CÓ THỂ thiếu fill ATC. Đối soát email khớp lệnh DNSE (EOD leg 3)."})
            # Ghi cờ NGAY SAU lời gọi ngoài (§5): kill đúng giữa 2 dòng ⇒ chạy lại bắn thêm 1 event
            # (at-least-once, chấp nhận — mất cảnh báo tệ hơn trùng cảnh báo).
            e.state["_atc_postclose_timeout"] = now_ict().isoformat(timespec="seconds")
            e._save_state()


def _parent_fill_value(o, ps):
    """(giá trị đã khớp VND, giá khớp TB) của 1 parent — công thức DUY NHẤT, dùng chung
    `write_report` và `_check_fill_lagging`: KL khớp × giá khớp TB của child (child thiếu giá,
    vd ATC, lấy `o.ref_price`)."""
    fills = [c for c in ps["children"] if c.get("filled")]
    avg = (sum(c["filled"] * (c["price"] or o.ref_price) for c in fills) /
           max(1, sum(c["filled"] for c in fills))) if fills else 0
    return ps["filled"] * (avg or o.ref_price), avg


def _check_fill_lagging(executors, phase, now):
    """Cảnh báo bus `fill_lagging` (1 lần/account/phiên): tỷ lệ khớp THEO GIÁ TRỊ < 40% trên
    các parent ĐÃ QUA HẾT cửa sổ thực thi của chính nó (`Executor._fill_lag_due`).

    • Khối lượng kế hoạch lấy từ `plan.orders` — parent state không có `qty` (bản gốc cộng
      `p.get("qty", 0)` ⇒ total=0 ⇒ không bao giờ nổ; code-review 2026-11-15).
    • Chỉ parent CÒN trong plan VÀ đã có trong state (parent mồ côi không có KL kế hoạch).
    • Theo GIÁ TRỊ (`_parent_fill_value`, như `write_report`), không theo số cổ phiếu.
    • Ngày chỉ-mua + HYBRID: lúc 11:00 chưa parent nào due ⇒ im; 13:45 mới tính lệnh mua.
    • Lỗi của 1 account chỉ ghi journal `FILL_LAG_CHECK_ERROR` — cảnh báo phụ trợ KHÔNG bao
      giờ được làm dừng vòng thực thi hay bỏ qua account khác."""
    if phase not in ("MORNING", "AFTERNOON"):
        return
    for e in executors:
        try:
            if e.state.get("_fill_lag_warned"):
                continue
            ps = e.state.get("parents", {})
            due = [o for o in e.plan.orders if o.id in ps and e._fill_lag_due(o, now)]
            total_plan = sum(o.value for o in due)
            total_fill = sum(_parent_fill_value(o, ps[o.id])[0] for o in due)
            fill_rate = total_fill / total_plan if total_plan else 1.0
            if fill_rate < 0.4:
                e.state["_fill_lag_warned"] = True
                _publish_bot_event("status", "fill_lagging", {
                    "account": e.label, "fill_rate_pct": round(fill_rate * 100, 1),
                    "n_due": len(due), "checked_at": f"{now:%H:%M}",
                    "note": f"Chỉ khớp {fill_rate*100:.0f}% giá trị các lệnh đã qua hết cửa sổ "
                            f"thực thi (lúc {now:%H:%M}) — cần chú ý.",
                    "action_hint": "Xem execution_logs để quyết định có chuyển ATC không."
                })
        except Exception as ex:
            try:
                e._journal("FILL_LAG_CHECK_ERROR", note=f"{type(ex).__name__}: {ex}")
            except Exception:
                pass


def run_session(executors, once=False, max_cycles=None, force_phase=None):
    """Vòng lặp xuyên phiên cho 1..N account. Sổ participation dùng chung —
    truyền cùng 1 dict `shared` khi tạo các Executor (run_accounts lo việc này)."""
    poll = min(e.cfg["poll_interval_sec"] for e in executors)
    for e in executors:
        e.seed_shared()
        print(f"[exec:{e.label}] plan {e.plan.plan_date}: {len(e.plan.orders)} lệnh, "
              f"gross {e.plan.gross_value/1e6:,.0f}M — broker={e.broker.name}")
    cycles = 0
    while True:
        cycles += 1
        now = now_ict()  # luôn giờ ICT thật, bất kể TZ của process gọi vào — xem vn_market.py
        phase, cont = (force_phase, force_phase in ("MORNING", "AFTERNOON")) \
            if force_phase else session_phase(now)

        if os.path.exists(STOP_FILE):
            print("[exec] 🛑 BOT_STOP — hủy lệnh treo mọi account và thoát")
            for e in executors:
                e.cancel_all_open("BOT_STOP")
                e._save_state()
            break

        statuses = []
        for e in executors:
            try:
                s = e.step(now, phase, cont)
                e._step_fail_count = 0
                statuses.append(s)
            except Exception as ex:   # 1 account lỗi không kéo chết account khác
                e._journal("STEP_FAIL", note=str(ex))
                e._step_fail_count += 1
                # Escalate to Mike bus after 3 consecutive failures (transient errors are expected)
                if e._step_fail_count == 3:
                    _publish_bot_event("error", "STEP_FAIL", {
                        "account": e.label, "error": str(ex),
                        "consecutive": e._step_fail_count, "phase": phase,
                        "note": "Bot gặp lỗi liên tiếp — cần kiểm tra. Xem execution_logs/."
                    })
                statuses.append(False)
        if all(statuses):
            print("[exec] ✅ tất cả account đã khớp đủ")
            break

        _check_fill_lagging(executors, phase, now)

        if phase == "CLOSED" and not force_phase:
            print("[exec] hết phiên — dừng")
            for e in executors:
                e.cancel_all_open("EOD")
                e._save_state()
            try:
                _await_postclose_fills(executors)
            except Exception as ex:   # chờ ATC là bổ trợ — không được chặn write_report/_reconcile_net_fills
                print(f"[exec] ⚠ lỗi khi chờ kết quả ATC: {ex}")
                for e in executors:
                    try:
                        e._journal("ATC_POSTCLOSE_ERROR", note=str(ex))
                        e._save_state()
                    except Exception:
                        pass
                _publish_bot_event("error", "ATC_POSTCLOSE_ERROR", {
                    "accounts": [e.label for e in executors], "error": str(ex),
                    "note": "Lỗi trong vòng chờ kết quả ATC sau đóng cửa — state/journal CÓ THỂ "
                            "thiếu fill ATC. Đối soát email khớp lệnh DNSE (EOD leg 3)."})
            break

        if once or (max_cycles and cycles >= max_cycles):
            # time-block mode: --once nhưng phase chưa cho đặt lệnh (ATO/PRE/LUNCH)
            # → tiếp tục chờ đến khi cont=True, rồi mới exit sau 1 vòng đặt lệnh.
            # Tránh bot start 9:05 (ATO) rồi exit ngay mà không đặt lệnh nào.
            if once and not cont and phase not in ("CLOSED", "ATC") and not force_phase:
                time.sleep(poll)
                continue
            break
        time.sleep(poll)

    tot_plan = tot_fill = 0
    for e in executors:
        p, f = e.write_report()
        tot_plan += p
        tot_fill += f
    if len(executors) > 1:
        print(f"[exec] FLEET: plan {tot_plan/1e6:,.0f}M | executed {tot_fill/1e6:,.0f}M "
              f"({100*tot_fill/tot_plan if tot_plan else 0:.0f}%) "
              f"trên {len(executors)} account")
