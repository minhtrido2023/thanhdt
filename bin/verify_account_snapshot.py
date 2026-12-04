#!/usr/bin/env python3
"""verify_account_snapshot.py --account SpaceX --date YYYY-MM-DD

Tính NAV/vị thế/giá vốn THẬT cho báo cáo — nguồn duy nhất được phép dùng để viết
báo cáo trading (ngày/tuần/tháng). KHÔNG được đọc trực tiếp các field avg_cost/*
trong eod_account_*.json hay bất kỳ file tóm tắt trung gian nào khác cho mục đích
tính lãi/lỗ — những field đó có thể chỉ là giá tham chiếu ước tính (ref_px_approx),
không phải giá khớp thật.

Nguồn sự thật (ưu tiên theo thứ tự):
  1. data/execution_logs/dnse_raw_{date}.jsonl — log thô từ API broker (authoritative:
     averagePrice + fillQuantity do chính DNSE trả về). Dùng để tính giá vốn bình quân
     gia quyền THẬT cho từng mã, dedupe theo order id (giữ bản ghi mới nhất).
  2. data/execution_logs/exec_{account}_{date}_journal.csv — journal FILL event nội bộ,
     dùng làm cross-check độc lập với (1). Nếu 2 nguồn lệch vượt ngưỡng -> cảnh báo,
     KHÔNG âm thầm chọn một bên.
  3. BigQuery tav2_bq.ticker — giá đóng cửa thị trường mới nhất, dùng để mark-to-market.

Quy ước giá vốn: bình quân gia quyền THEO LÔ ĐANG SỐNG (`CostBook`) — bán bớt rút cơ sở giá
vốn theo tỉ lệ (giá bình quân không đổi), vị thế về 0 thì cơ sở về 0 và lô mua lại sau đó
tính riêng. Khớp đúng quy ước `costPrice` của DNSE (đã đối chiếu 21 mã SpaceX + 15 mã
ZaloPay ngày 2026-08-10). Bug LPB 2026-08-10: xem docstring `CostBook`.

Fail-safe: nếu số lượng cổ phiếu tính từ dnse_raw không khớp broker-audited quantities
(khi có file eod_account_{date}.json để đối chiếu), hoặc không tìm thấy dữ liệu nguồn,
script THOÁT với exit != 0 và in cảnh báo rõ ràng — không tự đoán số liệu để báo cáo tiếp.
"""
import argparse
import datetime as _dt
from zoneinfo import ZoneInfo as _ZoneInfo   # §16: neo ICT, xem main() asof-là-hôm-nay
import glob
import json
import os
import subprocess
import sys
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wc_paths  # noqa: E402
import rights_subscription as rights_sub  # noqa: E402 — N1/N4 khai báo quyền mua của user

# gốc cây neo theo marker `wc_env.sh` (wc_paths) — đếm cấp dirname SAI khi script chạy
# từ worktree `mike/agents/wt-*/bin/` (sự cố 2026-09-12, chặn báo cáo nhà đầu tư).
WC_ROOT = wc_paths.find_wc_root(__file__)
EXEC_DIR = os.environ.get("VERIFY_ACCOUNT_EXEC_DIR",
                          os.path.join(WC_ROOT, "data", "execution_logs"))
BQ_PATH_PREFIX = "/home/trido/google-cloud-sdk/bin"
KNOWN_DISCREPANCY_PATH = os.environ.get(
    "VERIFY_ACCOUNT_KNOWN_DISCREPANCIES",
    os.path.join(WC_ROOT, "data", "known_position_discrepancies.json"))


def _load_known_discrepancies(account: str, asof: str) -> dict:
    """Lệch broker-vs-journal ĐÃ ĐƯỢC GIẢI THÍCH và còn hạn, theo {ticker: bản ghi}.

    Vì sao cần: có lệch ĐÚNG THẬT mà không phải lỗi — vd quyền mua MBB 10:1 đăng ký
    2026-08-28, tiền đã trả và journal đã ghi 110cp, nhưng broker chưa ghi có vì cổ phiếu
    mới chưa niêm yết. Không có chỗ nào ghi nhận "đã biết, đang chờ", script kêu WARN +
    rc=1 mỗi ngày ⇒ dòng cảnh báo đó bị đọc như boilerplate, và khi có lệch THẬT sẽ không
    ai phân biệt được (đúng cơ chế đã làm hỏng backup 09-06: lỗi thật chìm trong tiếng ồn).

    Hai chốt an toàn, cả hai đều CỐ Ý:
      · Khớp theo ĐÚNG CẶP SỐ (broker_qty, journal_qty) — kiểm ở call site, không phải ở
        đây. Lệch đổi số = sự kiện khác = kêu lại.
      · `expires_at` BẮT BUỘC. Hết hạn ⇒ bản ghi bị bỏ qua ⇒ WARN trở lại. Một ngoại lệ
        không bao giờ được phép sống vĩnh viễn; nếu tới hạn mà chưa xong thì phải có người
        nhìn lại và gia hạn có chủ đích.

    FAIL-CLOSED: thiếu file, JSON hỏng, thiếu trường ⇒ trả {} ⇒ mọi lệch đều WARN như
    trước. Một file khai báo hỏng KHÔNG bao giờ được phép làm im một cảnh báo.
    """
    try:
        with open(KNOWN_DISCREPANCY_PATH, encoding="utf-8") as f:
            rows = json.load(f).get("discrepancies", [])
    except FileNotFoundError:
        return {}
    except Exception as e:
        print(f"⚠️  Bỏ qua file khai báo lệch ({KNOWN_DISCREPANCY_PATH}): {e} — "
              f"mọi lệch sẽ được báo WARN như bình thường.", file=sys.stderr)
        return {}

    out = {}
    for r in rows:
        try:
            if r["account"] != account:
                continue
            if str(r["expires_at"]) < str(asof):      # ISO date, so chuỗi là đủ và đúng
                continue
            out[r["ticker"]] = {
                "qty_delta": float(r["qty_delta"]),   # journal − broker, xem call site
                "reason": str(r["reason"]),
                "expires_at": str(r["expires_at"]),
            }
        except (KeyError, TypeError, ValueError) as e:
            print(f"⚠️  Bản ghi khai báo lệch thiếu/sai trường ({e}) — bỏ qua bản ghi này, "
                  f"lệch tương ứng sẽ báo WARN.", file=sys.stderr)
    return out

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from corp_actions import load_corp_actions  # noqa: E402


def corp_action_multiplier(ticker, fill_date, asof, actions, key=None):
    """Hệ số nhân KL cho 1 fill ngày `fill_date`, dùng để cộng dồn đúng vào raw_agg/journal_agg.

    Cùng quy tắc thời điểm với LotBook.corp_action_split (park_holdings.py) — lô mua TRƯỚC
    ex_date thì được hưởng quyền (nhân KL) NHƯNG chỉ áp dụng từ ngày báo cáo `asof` đã tới/qua
    ex_date (giá BQ/close_price chỉ phản ánh split TỪ ex_date trở đi — trước đó KL và giá đều
    phải giữ nguyên trạng thái CHƯA chia, khớp đúng giá thị trường thật của ngày đó, xem bug
    2026-08-05 VHM: broker credit KL sớm 1 phiên trước ex_date, nhưng giá BQ/close_price ngày
    đó CHƯA chia — áp multiplier sớm sẽ tạo ra đúng loại lệch mà bug gốc đã gây ra).

    Script này gộp fill theo NGÀY (không giữ lot rời như LotBook) nên không xử lý được ca bán
    xen giữa các lô có ex_date khác nhau của CÙNG mã — chưa gặp thực tế, nếu xảy ra sẽ cần
    nâng cấp lên lot-based giống park_holdings.py.

    `key` = khoá fill; fill CP QUYỀN MUA (rights_subscription) đang CHỜ VSDC ghi nhận tại ex_date của
    sự kiện ⇒ KHÔNG hưởng (N4, legal-vn 22/10) ⇒ bỏ qua sự kiện đó.
    """
    mult = 1.0
    for a in actions:
        if a["ticker"] == ticker and fill_date < a["ex_date"] <= asof \
                and not (key and rights_sub.exempt_from(key, a["ex_date"])):
            mult *= a["qty_multiplier"]
    return mult


class CostBook:
    """Giá vốn bình quân gia quyền CỦA LÔ ĐANG SỐNG — reset khi vị thế về 0.

    Quy ước kế toán chuẩn (và đúng quy ước `costPrice` của DNSE): lệnh BÁN rút cơ sở giá
    vốn theo TỈ LỆ tại đúng giá bình quân hiện hành (nên bán bớt KHÔNG làm đổi giá bình
    quân), và khi vị thế về 0 thì cơ sở giá vốn cũng về 0 — lô ĐÃ TẤT TOÁN không được
    trộn vào lô mua lại sau đó.

    Bug 2026-08-10 (LPB/SpaceX, job Taylor_20260810_044215): bản cũ cộng dồn buy_qty/
    buy_value qua MỌI ngày rồi chia một lần (buy_value/buy_qty), không hề biết vị thế đã
    về 0 giữa chừng. LPB mua 900 (01/07) → bán SẠCH 900 (06/07) → mua lại 900 (15/07) ra
    52.583,33 thay vì 51.466,67 (= đúng costPrice broker). Sai cả giá vốn lẫn P&L% của mã.
    """

    def __init__(self, recover_legacy=False):
        self.qty = 0.0      # KL ròng đang nắm giữ (đã nhân hệ số corp-action)
        self.basis = 0.0    # tổng tiền vốn CÒN LẠI của lô đang giữ (VND)
        self.resets = 0     # số lần vị thế về 0 (mỗi lần = 1 lô tất toán, cơ sở về 0)
        self.legacy_reopens = 0  # mua lại sau phần bán legacy không có lịch sử mua
        self.negative_since = None
        self.recover_legacy = recover_legacy

    def buy(self, qty, value, event_date=None):
        # Ca VIB/ZaloPay 2026-08-11: lịch sử trace bắt đầu bằng lệnh bán sạch 9.200cp
        # legacy nên qty=-9.200; lệnh mua mới 200cp sau đó phải mở một lô sống mới ở
        # 14.900, không được cộng thành -9.000 rồi loại khỏi P&L. Chỉ reset ứng viên ở
        # đây; main() bắt buộc đối chiếu book.qty với snapshot broker đúng ngày. Nếu
        # legacy chỉ bán dở (broker còn 700 nhưng lô mới trace được 200), mismatch sẽ
        # fail-closed và mã vẫn bị loại khỏi P&L — không bịa coverage.
        # Chỉ một ngày SAU mới là lô mở lại có thể phân biệt được. Âm rồi mua trong
        # cùng ngày có thể chỉ do modifiedDate không phải fill timestamp (thứ tự xấp
        # xỉ); reset ca đó sẽ làm hỏng VHM/các lệnh khớp chéo trong phiên.
        if (self.recover_legacy and self.qty < 0 and event_date is not None and self.negative_since is not None
                and event_date > self.negative_since):
            self.qty, self.basis = 0.0, 0.0
            self.legacy_reopens += 1
            self.negative_since = None
        self.qty += qty
        self.basis += value

    def sell(self, qty, event_date=None):
        if self.qty > 0:
            self.basis -= self.basis * min(qty, self.qty) / self.qty
        self.qty -= qty
        if abs(self.qty) <= 1e-9:       # vị thế về 0 -> lô tất toán, cơ sở giá vốn về 0
            self.qty, self.basis = 0.0, 0.0
            self.resets += 1
        elif self.qty < 0:              # bán quá KL trace được (vị thế legacy mua trước bot)
            self.basis = 0.0
            if self.negative_since is None:
                self.negative_since = event_date

    @property
    def avg_cost(self):
        return self.basis / self.qty if self.qty > 0 else 0.0


def build_cost_books(events_by_date, asof, corp_actions, recover_legacy=False):
    """{ticker: CostBook} từ các fill ĐÃ SẮP THEO THỜI GIAN.

    Thứ tự thời gian là BẮT BUỘC (không phải chi tiết trang trí): reset-khi-về-0 chỉ đúng
    khi lệnh được áp đúng trình tự thật — cả giữa các ngày lẫn trong cùng một ngày.
    """
    books = defaultdict(lambda: CostBook(recover_legacy=recover_legacy))
    for date in sorted(events_by_date):
        for _ts, _key, tk, side, qty, price in events_by_date[date]:
            m = corp_action_multiplier(tk, date, asof, corp_actions, key=_key)
            if side == "sell":
                books[tk].sell(qty * m, date)
            else:
                books[tk].buy(qty * m, qty * price, date)
    return books


QTY_TOL = 1.0   # <1cp: phần lẻ do nhân hệ số corp-action (vd VIB 47,5 vs broker 47, lẻ trả tiền)


def broker_qty_invariant(book_qty, asof_positions, acks, asof):
    """BẤT BIẾN fail-closed (Bước 0.1, sự cố 2026-12-03): KL sổ dựng lại == KL broker.

    `book_qty` = {ticker: qty sổ dựng lại} cho MỌI mã sổ còn giữ (qty>0) — tính TRƯỚC khi lọc
    giá BQ / candidate, để mã thiếu giá hay lệch candidate không lọt khỏi bất biến.
    Trả list cảnh báo; mọi lệch đều mang tiền tố "WARN qty" ⇒ verified=False.

    - Thiếu bản ghi positions broker ngày asof mà sổ có vị thế ⇒ WARN qty (không kiểm được =
      không được coi là đúng).
    - Lệch đã khai báo còn hạn (`known_position_discrepancies.json`, cùng ngữ nghĩa "raw thiếu
      N cp": broker − sổ == qty_delta) ⇒ INFO, giống call site journal↔raw.
    Trước bản vá chỉ có cross-check dnse_raw↔journal — cả hai cùng thiếu lệnh tay nên khớp nhau
    mà vẫn sai (SCL ma 800/500).
    """
    out = []
    held = {tk: q for tk, q in book_qty.items() if q > 0}
    if asof_positions is None:
        if held:
            out.append(f"WARN qty mismatch vs broker: thiếu bản ghi positions broker ngày {asof} — "
                       f"không kiểm được {len(held)} mã sổ đang giữ ({', '.join(sorted(held))})")
        return out
    for tk in sorted(held):
        q = held[tk]
        bq_ = (asof_positions.get(tk) or {}).get("qty", 0.0)
        if abs(q - bq_) < QTY_TOL:
            continue
        ack = (acks or {}).get(tk)
        # cùng dung sai với bước khớp thường: KL sổ mang phần lẻ corp-action (ZaloPay MBB
        # 32,3 vs broker 52, khai báo 20 — so 1e-6 sẽ WARN giả; arch-review r2).
        if ack and abs((bq_ - q) - ack["qty_delta"]) < QTY_TOL:
            out.append(f"INFO qty mismatch vs broker {tk} ĐÃ KHAI BÁO (hết hiệu lực "
                       f"{ack['expires_at']}): sổ dựng lại={q:.0f} broker={bq_:.0f} — {ack['reason']}")
            continue
        out.append(f"WARN qty mismatch vs broker {tk}: sổ dựng lại={q:.0f} broker={bq_:.0f} "
                   f"— vị thế ma/thiếu lệnh")
    return out


def select_live_book(raw_qty, normal_book, candidate_book, broker_qty):
    """Chọn lô P&L, chỉ promote legacy-reopen khi snapshot khớp tuyệt đối.

    Trả `(book_or_none, qty, recovered, mismatch)`; pure để regression test khóa đúng
    forcing function, không chỉ test CostBook rồi tự giả định main() sẽ dùng đúng.
    """
    if raw_qty > 0:
        return normal_book, raw_qty, False, False
    if broker_qty <= 0 or not candidate_book.legacy_reopens or candidate_book.qty <= 0:
        return normal_book, raw_qty, False, False
    if abs(candidate_book.qty - broker_qty) > 1e-6:
        return None, 0.0, False, True
    return candidate_book, candidate_book.qty, True, False


def aggregate_events(events):
    """{ticker: (net_qty, buy_qty, buy_value)} — gộp cả ngày, KHÔNG theo lô."""
    agg = defaultdict(lambda: [0.0, 0.0, 0.0])
    for _ts, _key, tk, side, qty, price in events:
        if side == "sell":
            agg[tk][0] -= qty
        else:
            agg[tk][0] += qty
            agg[tk][1] += qty
            agg[tk][2] += qty * price
    return {tk: tuple(v) for tk, v in agg.items()}


# (account_no, date) -> [mô tả] bản ghi order_history bị bỏ vì thiếu/mâu thuẫn tag account.
# main() đọc để phát WARN (không im lặng — arch-review r2). Tag hẳn của account KHÁC thì không tính.
TAG_ISSUES = {}


def _utc_z_to_ict_naive(ts):
    """'2026-10-29T07:26:56.36Z' (UTC, modifiedDate DNSE) → '2026-10-29T14:26:56' (ICT naive,
    quy ước ts của journal). Không parse được ⇒ trả nguyên (thứ tự xấp xỉ, không đoán)."""
    try:
        t = _dt.datetime.fromisoformat(str(ts).replace("Z", "+00:00"))
        if t.tzinfo is None:
            return str(ts)
        return t.astimezone(_ZoneInfo("Asia/Ho_Chi_Minh")).strftime("%Y-%m-%dT%H:%M:%S")
    except (ValueError, TypeError):
        return str(ts)


def _norm_order_id(oid):
    """Chuẩn hoá order id giữa 2 kind của dnse_raw.

    `orders`/`place_order` trả id số (vd 78251); `order_history` (lịch sử lệnh, gồm cả lệnh
    user đặt TAY trên app) trả `"YYYYMMDD_<id>"` (vd "20261029_78251") — CÙNG một lệnh. Không
    chuẩn hoá thì cùng 1 fill bị đếm 2 lần (đo thật 2026-10-29: VPB/MCH có ở cả 2 kind).
    """
    s = str(oid)
    if "_" in s:
        s = s.rsplit("_", 1)[1]
    return s


def dnse_fill_events_tagged(account_no, date):
    """Như `dnse_fill_events` nhưng trả thêm tập id CHỈ thấy trong `order_history`.

    Trả `(events, history_only_ids, err)`. `history_only_ids` = các lệnh không có trong
    `orders`/`place_order` của bot ⇒ ứng viên lệnh NGOÀI BOT (user đặt tay); main() đối
    chiếu thêm với journal trước khi coi là lệnh ngoài bot.

    Sự cố 2026-12-03 (FINAL_PLAN council prod_strat_8l_v22, Bước 0.1): bản cũ bỏ qua hẳn
    kind `order_history` ⇒ lệnh bán tay DRI 21/10 (1.200/600) và SCL 29/10 (800/500) không
    được trừ ⇒ snapshot sinh vị thế ma SCL 800/500, DRI thừa 1.200/600.
    `order_history` để `accountNo` ở cấp payload (từng lệnh `accountNo=None`) ⇒ lọc theo payload.
    """
    path = os.path.join(EXEC_DIR, f"dnse_raw_{date}.jsonl")
    if not os.path.exists(path):
        return None, set(), f"missing dnse_raw_{date}.jsonl"
    latest_by_id = {}
    bot_ids, hist_ids = set(), set()
    TAG_ISSUES.pop((account_no, date), None)
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                rec = json.loads(line)
            except json.JSONDecodeError:
                continue
            kind = rec.get("kind")
            orders = []
            if kind == "orders":
                orders = rec.get("payload", {}).get("orders") or []
            elif kind == "place_order":
                r = rec.get("payload", {}).get("resp") or {}
                if r.get("id") is not None:
                    orders = [r]
            elif kind == "order_history":
                pl = rec.get("payload", {}) or {}
                # File dùng chung 2 account: tag ở cấp bản ghi (`account_no`) hoặc payload
                # (`accountNo`); thiếu cả hai / mâu thuẫn ⇒ KHÔNG đoán (§12).
                tags = {t for t in (rec.get("account_no"), pl.get("accountNo")) if t}
                if account_no and tags != {account_no}:
                    if not tags or (account_no in tags):   # thiếu tag / mâu thuẫn có dính TK này
                        TAG_ISSUES.setdefault((account_no, date), []).append(
                            "thiếu tag account" if not tags else f"tag mâu thuẫn {sorted(tags)}")
                    continue
                # Trang lịch sử có thể chứa lệnh ngày khác ⇒ chỉ nhận lệnh đúng ngày của file
                # (cùng luật `report_v2/data_sources.py`). Thiếu transDate ⇒ giữ (không đoán).
                orders = [x for x in (pl.get("data") or [])
                          if str(x.get("transDate") or date) == str(date)]
            for o in orders:
                oid = o.get("id")
                if oid is None:
                    continue
                if kind != "order_history" and account_no and \
                        o.get("accountNo") not in (None, account_no):
                    continue
                key = _norm_order_id(oid)
                (hist_ids if kind == "order_history" else bot_ids).add(key)
                prev = latest_by_id.get(key)
                # fillQuantity chỉ TĂNG theo thời gian ⇒ giữ bản ghi khớp nhiều nhất (hoà thì
                # bản mới hơn). Lần poll `orders` cuối của bot có thể dừng giữa chừng khớp
                # từng phần, `order_history` cuối ngày khi đó đầy đủ hơn.
                if prev is None or (o.get("fillQuantity") or 0) >= (prev.get("fillQuantity") or 0):
                    latest_by_id[key] = o

    events = []
    for key, o in latest_by_id.items():
        fq = o.get("fillQuantity") or 0
        if fq <= 0:
            continue
        raw_side = str(o.get("side") or "").upper()
        # NS (Normal Sell) = bán; NB (Normal Buy) hoặc side khác chưa gặp -> coi là mua
        side = "sell" if (raw_side.startswith("NS") or raw_side == "SELL") else "buy"
        ts = o.get("modifiedDate") or o.get("createdDate") or ""
        events.append((ts, key, o.get("symbol"), side, float(fq),
                       float(o.get("averagePrice") or o.get("price") or 0)))
    events.sort(key=lambda e: (e[0], str(e[1])))
    return events, hist_ids - bot_ids, None


def dnse_fill_events(account_no, date):
    """Trả về ([(ts, order_id, ticker, side, qty, price)], err) — ĐÃ SẮP THEO THỜI GIAN.

    Nguồn sự thật của giá vốn: `averagePrice`/`fillQuantity` do chính DNSE trả về, dedupe
    theo order id ĐÃ CHUẨN HOÁ (`_norm_order_id`). Đọc cả `orders`/`place_order` (lệnh bot)
    LẪN `order_history` (gồm lệnh user đặt tay) — xem `dnse_fill_events_tagged`.
    Giữ TỪNG fill rời để CostBook áp đúng trình tự mua/bán.

    `ts` = `modifiedDate` (thời điểm bản ghi order mới nhất), KHÔNG phải dấu thời gian khớp
    từng phần — nên thứ tự TRONG ngày là xấp xỉ (đủ tốt: order bán/mua cùng mã trong 1 ngày
    tách nhau hàng phút). Thứ tự GIỮA các ngày luôn chính xác vì tách theo file ngày.
    """
    events, _hist_only, err = dnse_fill_events_tagged(account_no, date)
    return events, err


def external_fill_dates(account_no, start, end):
    """Ngày trong [start, end] có lệnh KHỚP ghi ở `order_history` cho account này.

    Danh sách `--dates` của caller lấy từ journal của bot (`_dates_with_fills`,
    `daily_nav_snapshot.trading_dates_with_fills`) ⇒ ngày user chỉ giao dịch TAY (bot không
    chạy, không có journal — vd 2026-10-21) bị bỏ sót hoàn toàn. main() tự bổ sung các ngày này.
    Lọc rẻ bằng chuỗi trước khi parse JSON (file dnse_raw có thể vài chục MB).
    """
    out = []
    for path in sorted(glob.glob(os.path.join(EXEC_DIR, "dnse_raw_*.jsonl"))):
        d = os.path.basename(path)[len("dnse_raw_"):-len(".jsonl")]
        if len(d) != 10 or d < start or d > end:
            continue
        found = False
        with open(path, encoding="utf-8") as f:
            for line in f:
                if '"order_history"' not in line:
                    continue
                try:
                    rec = json.loads(line)
                except json.JSONDecodeError:
                    continue
                pl = rec.get("payload", {}) or {}
                tags = {t for t in (rec.get("account_no"), pl.get("accountNo")) if t}
                if rec.get("kind") != "order_history":
                    continue
                if tags != {account_no}:
                    if not tags or account_no in tags:
                        TAG_ISSUES.setdefault((account_no, d), []).append(
                            "thiếu tag account" if not tags else f"tag mâu thuẫn {sorted(tags)}")
                    continue
                if any((o.get("fillQuantity") or 0) > 0 and str(o.get("transDate") or d) == d
                       for o in (pl.get("data") or [])):
                    found = True
                    break
        if found:
            out.append(d)
    return out


def broker_positions_from_raw(account_no, asof):
    """Snapshot broker đúng ngày từ bản ghi positions cuối cùng trong dnse_raw.

    Gộp các loan package cùng mã. Đây là neo độc lập bắt buộc trước khi một lô mua
    sau legacy-oversell được coi là coverage đầy đủ cho P&L.

    §corp-action (job Taylor_20260924_064510+_073500, Việc 3) — `marketPrice` giữ giá trị của
    lô loan package MỚI NHẤT khác-None gặp trong `positions[]`, không phải lô ĐẦU TIÊN — ĐỒNG
    BỘ đúng quy ước "latest non-None" mà `DNSEBroker.get_positions()` đã dùng
    (`trading_bot/brokers.py:694-701`, cùng lý do: DNSE trả nhiều dòng/loan-package cho cùng
    mã, `marketPrice` là giá mark chung nên giữ bản mới nhất).

    ⚠️ Đây là vá PHÒNG NGỪA/ĐỒNG BỘ QUY ƯỚC, KHÔNG PHẢI vá một lỗi số đã xảy ra: hàm này đọc
    bản ghi `positions` CUỐI CÙNG của ngày (`latest = rec.get(...)` ghi đè qua từng dòng file,
    xem vòng lặp bên dưới) — tại thời điểm đó các lô THƯỜNG đã HỘI TỤ về cùng giá (đo thật ca
    BID 2026-08-14: bản ghi 21:52:31 cuối ngày, mọi lô đều đã về 35.800/20.000/58.500 — TRÙNG
    với lô ĐẦU, không phải 38.850/59.500 như ở giữa ngày). Quét 83 file `dnse_raw` (2026-06→09)
    cho 0 ca hàm này đổi hành vi thật (arch-review, job Taylor_20260924_073500) — vá này chỉ
    phòng ngừa cho ca TƯƠNG LAI nếu bản ghi cuối ngày chưa kịp hội tụ (broker điều chỉnh trễ
    theo gói vay không nguyên tử, `price_frame.py` §G4), không sửa một con số sai đã quan sát.
    """
    path = os.path.join(EXEC_DIR, f"dnse_raw_{asof}.jsonl")
    if not os.path.exists(path):
        return None
    latest = None
    with open(path, encoding="utf-8") as f:
        for line in f:
            try:
                rec = json.loads(line)
            except (json.JSONDecodeError, UnicodeDecodeError):
                continue
            if rec.get("kind") != "positions":
                continue
            # File dùng chung hai account: thiếu tag cũng không được đoán (§12).
            if rec.get("account_no") != account_no:
                continue
            latest = rec.get("payload", {}).get("positions") or []
    if latest is None:
        return None
    out = {}
    for p in latest:
        qty = float(p.get("openQuantity") or 0)
        if qty <= 0:
            continue
        tk = p.get("symbol")
        row = out.setdefault(tk, {"qty": 0.0, "marketPrice": None})
        row["qty"] += qty
        mp = p.get("marketPrice")
        if mp is not None:
            row["marketPrice"] = mp
    return out


def true_fills_from_dnse_raw(account_no, date):
    """Trả về {ticker: (net_qty, buy_qty, buy_value)} từ log thô broker cho 1 ngày.

    net_qty = buy_qty - sell_qty (KL thật đang nắm giữ, để đối chiếu snapshot broker).
    buy_qty/buy_value CHỈ tính từ lệnh MUA — giá vốn bình quân gia quyền không đổi khi
    bán bớt (weighted-average costing chuẩn kế toán), nên KHÔNG được trộn giá bán vào.
    Bug 2026-07-06 (kb/INCIDENTS.md): bản cũ cộng dồn fillQuantity bất kể side, nên ngày
    có lệnh BÁN (trim 07-06) bị CỘNG thêm thay vì TRỪ, gây báo lệch số lượng giả.

    ⚠️ buy_qty/buy_value ở đây là TỔNG CẢ ĐỜI, KHÔNG theo lô — chia ra được giá vốn ĐÚNG
    chỉ khi vị thế chưa từng về 0. Giá vốn dùng cho báo cáo lấy từ `CostBook`/
    `build_cost_books()` (reset khi vị thế về 0), không lấy từ đây (bug LPB 2026-08-10).
    """
    events, err = dnse_fill_events(account_no, date)
    if events is None:
        return None, err
    return aggregate_events(events), None


def journal_fill_events(account, date):
    """Trả về ([(ts, child_oid, ticker, side, qty, price)], err) — ĐÃ SẮP THEO THỜI GIAN.

    Bản event-level của `true_fills_from_journal()` (xem docstring dưới về việc `qty` là
    LŨY KẾ theo child_oid nên chỉ được giữ dòng CUỐI mỗi child).
    """
    path = os.path.join(EXEC_DIR, f"exec_{account}_{date}_journal.csv")
    if not os.path.exists(path):
        return None, f"missing exec_{account}_{date}_journal.csv"
    import csv
    latest_by_child = {}  # child_oid -> (ts, ticker, side, cumulative_qty, price)
    with open(path, encoding="utf-8") as f:
        for row in csv.DictReader(f):
            if row.get("event") != "FILL":
                continue
            child_oid = row.get("child_oid")
            ts = row.get("ts", "")
            prev = latest_by_child.get(child_oid)
            if prev is None or ts >= prev[0]:
                latest_by_child[child_oid] = (
                    ts, row.get("ticker"), str(row.get("side") or "").lower(),
                    float(row.get("qty") or 0), float(row.get("price") or 0))
    events = [(ts, oid, tk, "sell" if side == "sell" else "buy", qty, price)
              for oid, (ts, tk, side, qty, price) in latest_by_child.items()]
    events.sort(key=lambda e: (e[0], str(e[1])))
    return events, None


def true_fills_from_journal(account, date):
    """Cross-check độc lập từ journal CSV nội bộ (event=FILL). Cùng nguyên tắc net_qty
    (buy trừ sell) + cost basis chỉ từ buy như true_fills_from_dnse_raw() ở trên.

    QUAN TRỌNG: Executor._sync_fills ghi `qty` = c["filled"] LŨY KẾ của child order tại
    thời điểm đó (executor.py dòng ~386), KHÔNG PHẢI phần fill tăng thêm — 1 child có thể
    xuất hiện nhiều dòng FILL khi khớp từng phần (vd 600 rồi 2100 lũy kế, không phải 600+2100).
    Cộng dồn hết mọi dòng sẽ đếm trùng. Bug 2026-07-06 (kb/INCIDENTS.md): HDB báo lệch vì
    cộng cả dòng lũy kế trung gian lẫn dòng cuối. Fix: chỉ giữ dòng CUỐI (theo ts) mỗi
    child_oid, rồi mới cộng qua các child_oid khác nhau — giống hệt cách
    true_fills_from_dnse_raw() dùng latest_by_id cho cùng lý do.

    ⚠️ Cùng giới hạn với true_fills_from_dnse_raw(): buy_qty/buy_value là TỔNG CẢ ĐỜI,
    không theo lô — giá vốn dùng cho báo cáo lấy từ `build_cost_books()`.
    """
    events, err = journal_fill_events(account, date)
    if events is None:
        return None, err
    return aggregate_events(events), None


def bq_close_sql(tickers, as_of_date):
    """Giá Close của phiên MỚI NHẤT (≤ as_of_date) THEO TỪNG MÃ.

    Trước 2026-09-13 ngày giá = MAX(time) của mã đầu alphabet, áp cho cả danh mục ⇒ mã đó
    ngừng giao dịch/thiếu dòng thì mọi mã khác cũng lấy giá cũ (hoặc mất giá). Cùng bản vá
    compute_active_nav.bq_close_sql (c9edd4c6); chép chứ không import vì compute_active_nav
    import ngược module này.
    """
    tick_list = ",".join(f"'{t}'" for t in sorted(tickers))
    return f"""
    SELECT t.ticker, t.Close, CAST(t.time AS STRING) AS time
    FROM tav2_bq.ticker AS t
    WHERE t.ticker IN ({tick_list}) AND t.time <= '{as_of_date}'
    QUALIFY ROW_NUMBER() OVER (PARTITION BY t.ticker ORDER BY t.time DESC) = 1
    """


def parse_close_rows(rows):
    """rows BQ → ({tk: Close}, {tk: ngày giá} của các mã có ngày giá CŨ HƠN ngày mới nhất
    trong danh mục, ngày mới nhất). Mã tụt ngày không bị bỏ — chỉ bị gọi tên."""
    prices = {r["ticker"]: float(r["Close"]) for r in rows}
    dates = {r["ticker"]: str(r["time"]) for r in rows}
    newest = max(dates.values()) if dates else None
    lagging = {tk: d for tk, d in sorted(dates.items()) if d != newest}
    return prices, lagging, newest


def bq_close_prices(tickers, as_of_date):
    env = dict(os.environ)
    env["PATH"] = BQ_PATH_PREFIX + ":" + env.get("PATH", "")
    sql = bq_close_sql(tickers, as_of_date)
    cmd = ["bq", "query", "--use_legacy_sql=false",
           "--project_id=lithe-record-440915-m9", "--format=json",
           "--max_rows=5000", sql]
    out = subprocess.run(cmd, capture_output=True, text=True, env=env)
    if out.returncode != 0:
        # `bq` ghi lỗi ra STDOUT chứ không phải stderr (kb/incidents/2026-08/
        # 2026-08-29-bq-error-on-stdout-empty-diagnosis.md) — chỉ đọc stderr thì
        # người vận hành nhận chuỗi RỖNG. Không đổi luồng, chỉ đổi chuỗi chẩn đoán.
        return None, (out.stderr.strip() or out.stdout.strip())
    prices, lagging, newest = parse_close_rows(json.loads(out.stdout))
    if lagging:
        print(f"⚠️ BQ: các mã có phiên giá cũ hơn {newest} (dùng giá phiên gần nhất của CHÍNH "
              f"mã đó — kiểm tra ngừng giao dịch/thiếu dòng): {lagging}", file=sys.stderr)
    return prices, None


def today_ict_iso():
    """Ngày HÔM NAY theo giờ ICT, ISO. Seam để test được — KHÔNG inline lại biểu thức này.

    §16: `_dt.date.today()` trần đọc TZ của process. Dưới `TZ=UTC` (cron không export TZ,
    container) khoảng 00:00–07:00 ICT nó trả NGÀY HÔM TRƯỚC ⇒ công tắc "asof là hôm nay" ở
    `main()` TẮT oan, và báo cáo mark-to-market dùng giá BQ của phiên T-1 thay vì giá DNSE hôm
    nay — IM LẶNG (dòng WARN "dùng giá BQ" phía dưới dành cho ca KHÁC nên không tố giác được).
    `dnse_close_prices()` ngay dưới đã neo ICT đúng bằng ZoneInfo từ trước; hai bên PHẢI cùng
    một định nghĩa "hôm nay", nếu không thì overlay giá chạy trên một ngày mà bộ lọc bên trong
    lại coi là ngày khác. Phát hiện: code-quality-weekly 2026-09-27.
    """
    return _dt.datetime.now(_ZoneInfo("Asia/Ho_Chi_Minh")).date().isoformat()


def dnse_close_prices(tickers, with_source=False):
    """Giá tham chiếu ĐÚNG PHIÊN của từng mã qua API DNSE (đơn vị nghìn đồng → VND).

    Chỉ dùng khi --asof LÀ HÔM NAY: bug 2026-07-06 xảy ra khi EOD còn chạy 15:00,
    trước BQ sync đêm (23:45), nên BQ CHƯA CÓ giá đóng cửa hôm đó — bq_close_prices()
    lặng lẽ rơi về giá của ngày giao dịch gần nhất trước đó
    (2026-07-06: rơi về 07-03, lệch ~4.79tr VND cho SpaceX). Bug phát hiện 2026-07-06
    khi user đối chiếu bảng giá với app thật — field positions().marketPrice CŨNG sai
    (không phải giá ATC) nên không dùng; verify_finding: close_price()/latest_trade()
    boardId=G1 khớp 100% với nhau và khớp chính xác tới đồng với ảnh chụp app DNSE.
    EOD hiện chạy 19:10, sau ticker ingest (~17:2x) và daily_refresh (18:30), nên BQ
    thường đã có dòng hôm nay; vẫn overlay DNSE ở main() khi asof == today để lấy đúng
    G1 close/giá tham chiếu thật của phiên hiện tại.

    ⚠️ CÁI BẪY THỨ HAI, NGƯỢC CHIỀU CÁI TRÊN (vá 2026-08-11, job Taylor_20260810_183618):
    `close_price` G1 là giá đóng cửa của PHIÊN GẦN NHẤT ĐÃ XONG. Khi hàm này chạy TRƯỚC
    khi phiên hôm nay đóng (tiền phiên 01:30, hay trong phiên 10:00), giá đó thuộc phiên
    TRƯỚC — và với một mã đang GIAO DỊCH KHÔNG HƯỞNG QUYỀN hôm nay, giá phiên trước là giá
    CHƯA điều chỉnh, trong khi `openQuantity` của broker thì ĐÃ điều chỉnh. Nhân giá cũ với
    số lượng mới = thổi phồng NAV. Ca thật MBB 2026-08-11 (cổ tức CP 15% + quyền mua 10:1
    giá 10.000đ): G1 close 24.250 (phiên 08-10) vs giá tham chiếu thật hôm nay 20.200 ⇒
    riêng MBB thổi phồng (24.250−20.200) × 1.265 = **+5.123.250đ**; cộng SCL (+150.000) và
    TV1 (−40.000) ra khoảng lệch TỔNG **+5.013.250đ** ≈ +0,5% NAV mà user bắt được bằng ảnh
    chụp app. (Hai con số khác nhau và đều đúng — đừng lẫn: 5.123.250 là của riêng MBB.)

    Vì vậy: nếu giá G1 KHÔNG PHẢI của phiên hôm nay, giải giá THUỘC PHIÊN HÔM NAY qua
    `_today_session_price()`. Đây là lời giải TỔNG QUÁT: nó không cần biết mã nào có sự
    kiện gì, chỉ cần biết "giá đang cầm thuộc phiên nào". Nó cũng vá luôn UPCOM, nơi giá
    tham chiếu = giá BÌNH QUÂN phiên trước chứ không phải giá đóng cửa (TV1 08-11: close
    19.800 nhưng basicPrice 19.700 — app DNSE hiện 19.700).

    ⚠️ HAI CỬA SỔ, KHÔNG PHẢI MỘT (quant-skeptic phá được phạm vi bản vá đầu, vá nốt cùng
    job). `close_price()` hỏng theo HAI kiểu khác nhau tuỳ giờ chạy:
      · TIỀN PHIÊN (00:00–09:00): G1 trả `closePrice` phiên TRƯỚC, khác 0 ⇒ bắt bằng cách so
        `time` của chính entry G1 với hôm nay.
      · GIỮA PHIÊN (09:00–14:45): G1 trả `closePrice=0` ở MỌI board (phiên chưa đóng) ⇒
        entry G1 rơi khỏi bộ lọc, mã BIẾN MẤT khỏi kết quả, và caller
        (`compute_active_nav.resolve_prices`) rơi về BQ T-1 CHƯA điều chỉnh × qty ĐÃ điều
        chỉnh = TÁI LẬP NGUYÊN VẸN cùng khoản thổi phồng, chỉ khác nhãn `bq_close_stale`.
        Đây đúng là khung DollarBill hay chạy (sự cố 2026-08-07 11:5x, `retro-2026-08-07`
        §6 — gốc lỗi đã biết từ 08-07 mà chưa ai vá) và ex-date làm nó nặng gấp bội: 08-07
        lệch 1,13% NAV, MBB hôm nay lệch 20,0% trên một mã.
    Cả hai cửa sổ giờ đi chung một đường: G1 không thuộc phiên hôm nay (thiếu HOẶC cũ) ⇒
    `_today_session_price()`.

    KHÔNG đổi hành vi ở đường chạy chính EOD 19:10: lúc đó G1 close ĐÃ thuộc phiên hôm
    nay ⇒ nhánh mới không kích hoạt, giá vẫn là giá ATC thật như cũ.

    `with_source=True` ⇒ trả (prices, sources) với sources[tk] ∈ {'dnse_g1_today',
    'dnse_trade_today', 'dnse_secdef_basic'} để consumer ghi provenance trung thực thay vì
    khai khống 'dnse_g1'.
    """
    sys.path.insert(0, WC_ROOT)
    from trading_bot.brokers import get_dnse_client
    client = get_dnse_client()
    from zoneinfo import ZoneInfo
    today = _dt.datetime.now(ZoneInfo("Asia/Ho_Chi_Minh")).date().isoformat()   # §16
    prices, sources, substituted = {}, {}, []
    for tk in tickers:
        try:
            r = client.close_price(tk)
        except Exception:
            continue
        entries = (r or {}).get("prices") or []
        g1 = next((e for e in entries
                   if e.get("boardId") == "G1" and e.get("closePrice")), None)
        px, src = ((float(g1["closePrice"]) * 1000, "dnse_g1_today") if g1 else (None, None))
        # `time` dạng "2026-08-10 14:45:03.261" (giờ ICT của sàn). Thiếu/không parse được ⇒
        # GIỮ giá G1 (fail-safe về hành vi cũ, đã chạy đúng suốt), không đoán sang nhánh mới.
        g1_day = str((g1 or {}).get("time") or "")[:10].replace("/", "-")
        # g1 THIẾU = giữa phiên (closePrice=0 mọi board); g1_day < today = tiền phiên.
        if g1 is None or (g1_day and g1_day < today):
            alt_px, alt_src = _today_session_price(client, tk, today)
            if alt_px:
                if px is not None and abs(alt_px - px) > 0.5:
                    substituted.append(f"{tk} {px:,.0f}→{alt_px:,.0f} "
                                       f"(G1 close phiên {g1_day}, thay bằng {alt_src})")
                px, src = alt_px, alt_src
        # Không giải được giá phiên hôm nay VÀ không có G1 nào để giữ ⇒ bỏ qua, caller tự
        # rơi về BQ và gắn nhãn `bq_close_stale` (trung thực về provenance, như cũ).
        if px is None:
            continue
        prices[tk], sources[tk] = px, src
    if substituted:
        print(f"ℹ️ giá thuộc phiên HÔM NAY thay cho giá đóng cửa phiên trước — thường là mã "
              f"đang giao dịch không hưởng quyền: {'; '.join(substituted)}", file=sys.stderr)
    return (prices, sources) if with_source else prices


def _today_session_price(client, ticker, today):
    """Giá THUỘC PHIÊN `today` của một mã → (px_vnd, source) hoặc (None, None).

    Thứ tự ưu tiên, và LÝ DO của thứ tự đó:
      1. `latest_trade` G1 `matchPrice` — mark SỐNG, cùng vintage với `openQuantity`, đúng
         bright-line §6 (same-day: DNSE, never BQ). Đây cũng chính là hướng DollarBill đề
         xuất cho Taylor trong finding 2026-08-07 ("nên fallback sang latest_trade, KHÔNG
         phải BQ").
      2. `secdef.basicPrice` — giá tham chiếu CHÍNH THỨC của sàn cho phiên hiện tại, đã gồm
         mọi điều chỉnh corp action. Dùng khi mã CHƯA khớp lệnh nào trong phiên (đầu phiên,
         mã kém thanh khoản) và cả trước giờ mở cửa, lúc (1) về mặt định nghĩa không tồn tại.

    ⚠️ CỔNG VINTAGE TRÊN `latest_trade` LÀ BẮT BUỘC, KHÔNG PHẢI PHÒNG XA: ngoài giờ giao
    dịch endpoint này trả khớp lệnh của PHIÊN TRƯỚC, tức giá CHƯA điều chỉnh — đo thật lúc
    02:2x ICT 2026-08-11, MBB trả `matchPrice=24,25 / time=2026-08-10 14:45:03.260` đúng
    bằng con số sai mà cả bản vá này sinh ra để loại bỏ. Bỏ cổng `time == today` là tự tay
    dựng lại bug qua một cửa khác.

    Mọi lỗi mạng/thiếu trường ⇒ (None, None) để caller giữ hành vi cũ; hàm này chỉ được phép
    LÀM TỐT HƠN, không được phép làm hỏng đường đang chạy."""
    try:
        r = client.latest_trade(ticker)
    except Exception:
        r = None
    trades = (r or {}).get("trades") or []
    t = next((e for e in trades
              if e.get("boardId") == "G1" and (e.get("matchPrice") or 0) > 0), None)
    if t and str(t.get("time") or "")[:10].replace("/", "-") == today:
        return float(t["matchPrice"]) * 1000, "dnse_trade_today"
    basic = _secdef_basic_price(client, ticker)
    if basic and basic > 0:
        return basic, "dnse_secdef_basic"
    return None, None


def _secdef_basic_price(client, ticker):
    """`basicPrice` (nghìn đồng → VND) từ secdef — giá tham chiếu sàn công bố cho phiên hiện
    tại. Mọi boardId trả CÙNG một giá trị (kiểm 2026-08-11: MBB 7/7 board đều 20,2) nên ưu
    tiên G1 rồi lấy bất kỳ entry nào có số dương. Lỗi mạng/thiếu trường ⇒ None để caller giữ
    giá G1 cũ; hàm này chỉ được phép LÀM TỐT HƠN, không được phép làm hỏng đường đang chạy."""
    try:
        sd = client.secdef(ticker)
    except Exception:
        return None
    entries = [e for e in (sd or []) if isinstance(e, dict) and (e.get("basicPrice") or 0) > 0]
    if not entries:
        return None
    g1 = next((e for e in entries if e.get("boardId") == "G1"), entries[0])
    return float(g1["basicPrice"]) * 1000


def pnl_coverage_warnings(covered_tickers, live_positions):
    """So vị thế broker THẬT vs các mã trace được fill history → cảnh báo RÕ RÀNG cho
    từng vị thế legacy bị loại khỏi P&L (audit Taylor_20260711_031821 F6).

    Script này tính cost-basis/P&L CHỈ từ fill history (dnse_raw + journal) — account
    có vị thế mua từ TRƯỚC khi bot quản lý (ZaloPay: DGC/VPB/VIB/VHC/TCM/TLG/MSH) không
    có fill nào nên bị bỏ qua. Trước đây bỏ qua IM LẶNG — bẫy cho weekly/monthly report
    ZaloPay đầu tiên: P&L đọc như thể phủ 100% holdings trong khi thiếu cả nghìn tỷ vị
    thế legacy (coding_guidelines §7.4). Bài toán TÍNH P&L cho legacy là việc riêng về
    sau; việc của hàm này là không cho phép thiếu-mà-không-nói.

    Trả về (warnings: [str], legacy_tickers: [str]). Pure function để selfcheck được.
    """
    if live_positions is None:
        return (["WARN không đọc được positions broker — KHÔNG xác minh được P&L "
                 "coverage (vị thế legacy không fill history có thể đang bị bỏ sót "
                 "khỏi P&L mà không ai biết)"], [])
    covered = set(covered_tickers)
    legacy = [tk for tk in sorted(live_positions) if tk not in covered]
    warns = [f"WARN position {tk} excluded from P&L — no fill history (legacy); "
             f"tổng P&L bên dưới KHÔNG bao gồm mã này" for tk in legacy]
    return warns, legacy


def _dates_with_fills(account, upto_date):
    """Trùng logic trading_dates_with_fills() trong daily_nav_snapshot.py — duplicate nhỏ có
    chủ đích, KHÔNG import cross-module (daily_nav_snapshot.py đã import ngược lại module này
    ở function level — import module-level 2 chiều sẽ vòng)."""
    dates = []
    for path in sorted(glob.glob(os.path.join(EXEC_DIR, f"exec_{account}_*_journal.csv"))):
        base = os.path.basename(path)
        date = base[len(f"exec_{account}_"):-len("_journal.csv")]
        if date <= upto_date:
            dates.append(date)
    return dates


def legacy_majority_guard(legacy_tickers, live_positions, dates_arg, account, asof_date):
    """Phát hiện dấu hiệu `--dates` truyền vào quá hẹp: đa số vị thế live đang bị gắn nhãn
    "legacy" và loại khỏi P&L. Bug thật đã xảy ra: caller truyền --dates=<1 ngày duy nhất>
    (thay vì full fill history) => MỌI vị thế bị coi là legacy, cost-basis toàn account = 0
    trong khi pipeline sản xuất daily_nav_snapshot.py không dính vì nó tự glob toàn bộ journal
    qua trading_dates_with_fills(). Guard này KHÔNG đổi behavior (vẫn exclude legacy khỏi
    P&L) — chỉ làm sai sót invocation không thể trôi qua âm thầm.

    Trả về warning string (kèm gợi ý lệnh đúng) hoặc None nếu không có dấu hiệu. Pure ngoại
    trừ 1 lần glob() để gợi ý ngày thật — tách khỏi pnl_coverage_warnings() để hàm đó giữ
    nguyên ý nghĩa "cảnh báo per-ticker".
    """
    if not live_positions:
        return None
    n_legacy = len(legacy_tickers)
    n_total = len(live_positions)
    if n_legacy == 0 or (n_legacy / n_total < 0.5 and n_legacy < 3):
        return None
    full_dates = _dates_with_fills(account, asof_date)
    if full_dates:
        suggestion = (f"trading_dates_with_fills() (daily_nav_snapshot.py) tìm thấy "
                      f"{len(full_dates)} ngày có journal cho {account} tính tới {asof_date}: "
                      f"{','.join(full_dates)}")
        example_dates = ",".join(full_dates)
    else:
        suggestion = (f"không tìm thấy file exec_{account}_*_journal.csv nào trong {EXEC_DIR} "
                      f"tính tới {asof_date} — account có thể thật sự chưa có fill nào qua bot "
                      f"(mọi vị thế đều legacy, không phải lỗi invocation)")
        example_dates = "<toàn bộ ngày có journal, xem trading_dates_with_fills()>"
    n_dates_passed = len(dates_arg.split(","))
    return (
        f"🚨 LEGACY-MAJORITY GUARD: {n_legacy}/{n_total} vị thế live bị gắn nhãn \"no fill "
        f"history (legacy)\" và bị loại khỏi P&L — kết quả cost-basis/P&L bên dưới có thể "
        f"KHÔNG đáng tin.\n"
        f"   Nghi ngờ: --dates=\"{dates_arg}\" chỉ truyền {n_dates_passed} ngày — quá hẹp so "
        f"với lịch sử fill thật?\n"
        f"   Gợi ý: {suggestion}\n"
        f"   Lệnh đúng ví dụ: python3 verify_account_snapshot.py --account {account} "
        f"--dates \"{example_dates}\" --asof {asof_date} ..."
    )


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--account", required=True)
    ap.add_argument("--account-no", default=None,
                     help="broker account number to filter dnse_raw orders — nếu bỏ trống, "
                          "tự tra secrets/trading_bot_accounts.json theo --account (BẮT BUỘC "
                          "phải lọc: dnse_raw_{date}.jsonl dùng CHUNG cho mọi account cùng "
                          "ngày, xem incident 2026-07-19 job Taylor_20260719_055139 — chạy tay "
                          "thiếu account-no từng trộn fill 2 account).")
    ap.add_argument("--dates", required=True,
                     help="comma-separated trading dates with fills, e.g. 2026-07-01,2026-07-02")
    ap.add_argument("--asof", required=True, help="mark-to-market date (BQ close price)")
    ap.add_argument("--broker-snapshot", default=None,
                     help="optional eod_account_{date}.json path to cross-check quantities")
    ap.add_argument("--out", default=None)
    ap.add_argument("--tolerance-pct", type=float, default=0.5,
                     help="max %% diff allowed between dnse_raw and journal cost basis before warning")
    args = ap.parse_args()

    if not args.account_no:
        sys.path.insert(0, WC_ROOT)
        from trading_bot.config import load_config, load_accounts
        _match = next((p for p in load_accounts(load_config()) if p["label"] == args.account), None)
        args.account_no = _match.get("account_id") if _match else None
        if not args.account_no:
            print(f"XÁC MINH THẤT BẠI — không tự tra được account_id cho '{args.account}' trong "
                  f"trading_bot_accounts.json và --account-no cũng không được truyền. dnse_raw "
                  f"dùng chung cho mọi account cùng ngày — KHÔNG được chạy thiếu bộ lọc account "
                  f"(nguy cơ trộn fill account khác).", file=sys.stderr)
            sys.exit(4)

    # sắp theo thứ tự thời gian: CostBook chạy theo trình tự mua/bán thật, truyền --dates
    # lộn xộn mà không sắp sẽ cho giá vốn sai (reset-khi-về-0 phụ thuộc trình tự).
    dates = sorted({d.strip() for d in args.dates.split(",") if d.strip()})
    warnings = []
    # Ngày user chỉ giao dịch TAY (không có journal bot) không nằm trong --dates của caller
    # (lấy từ journal) ⇒ tự bổ sung từ `order_history` (sự cố 2026-12-03, Bước 0.1).
    external_dates = set()
    if dates:
        for d in external_fill_dates(args.account_no, dates[0], args.asof):
            if d not in dates:
                external_dates.add(d)
                warnings.append(f"INFO ngày {d}: có lệnh khớp ngoài bot (order_history) nhưng "
                                f"không có trong --dates — tự bổ sung")
        dates = sorted(set(dates) | external_dates)

    corp_actions = load_corp_actions()

    # Quyền mua đã khai trong rights_subscription (nguồn chuẩn duy nhất) ⇒ dòng journal TAY cũ kiểu
    # `MBB-RIGHTS-SPACEX-2026-08-28` (ghi trước khi có sổ khai báo) là BẢN SAO của cùng lô — bỏ
    # khỏi journal để không đếm 2 lần (journal 175+110=285 vs broker 175, đo 04/12/2026).
    rights_declared = defaultdict(list)   # ticker -> [qty khai báo]
    for _d, _evs in rights_sub.fill_events(args.account, upto=args.asof,
                                           account_no=args.account_no).items():
        for _ev in _evs:
            rights_declared[_ev[2]].append(float(_ev[4]))

    raw_agg = defaultdict(lambda: [0.0, 0.0, 0.0])      # ticker -> [net_qty, buy_qty, buy_value]
    journal_agg = defaultdict(lambda: [0.0, 0.0, 0.0])
    raw_events, journal_events = {}, {}
    for date in dates:
        rev, hist_only_ids, err = dnse_fill_events_tagged(args.account_no, date)
        if rev is None:
            warnings.append(f"FATAL: {err} — không có nguồn broker thật cho {date}")
            continue
        raw_events[date] = rev
        for tk, (nq, bq, bv) in aggregate_events(rev).items():
            m = corp_action_multiplier(tk, date, args.asof, corp_actions)
            raw_agg[tk][0] += nq * m
            raw_agg[tk][1] += bq * m
            raw_agg[tk][2] += bv   # tổng giá trị đã mua KHÔNG đổi khi nhân KL/chia giá vốn

        jev, jerr = journal_fill_events(args.account, date)
        if jev is None:
            if date not in external_dates:
                warnings.append(f"WARN: {jerr} — bỏ qua cross-check journal cho {date}")
            jev = []
        _kept = []
        for e in jev:
            _q = rights_declared.get(e[2]) or []
            if (str(e[1]).upper().startswith(f"{e[2]}-RIGHTS") and e[3] == "buy"
                    and any(abs(e[4] - x) < 1e-6 for x in _q)):
                _q.remove(next(x for x in _q if abs(e[4] - x) < 1e-6))
                warnings.append(f"INFO {e[2]}: dòng journal tay {e[1]} ({e[4]:,.0f}cp) đã thay bằng "
                                f"khai báo rights_subscription — bỏ khỏi journal, không đếm 2 lần")
                continue
            _kept.append(e)
        jev = _kept
        # Lệnh NGOÀI BOT = chỉ có trong `order_history` VÀ id không có trong journal bot.
        # Journal không bao giờ biết lệnh user đặt tay ⇒ cộng vào CẢ HAI nguồn (cùng cách
        # với quyền mua bên dưới); kiểm độc lập bằng KL broker (bất biến cuối main()).
        journal_ids = {str(e[1]) for e in jev}
        # ts lệnh broker là UTC 'Z'; journal là ICT naive ⇒ đổi trước khi trộn/sắp (arch-review r2).
        ext = [(_utc_z_to_ict_naive(e[0]),) + tuple(e[1:]) for e in rev
               if str(e[1]) in hist_only_ids and str(e[1]) not in journal_ids]
        for e in ext:
            warnings.append(f"INFO {e[2]}: lệnh ngoài bot (order_history) ngày {date} — "
                            f"{e[3]} {e[4]:,.0f}cp @{e[5]:,.0f} (id {e[1]})")
        jev = sorted(list(jev) + ext, key=lambda e: (e[0], str(e[1])))
        if jev:
            journal_events[date] = jev
            for tk, (nq, bq, bv) in aggregate_events(jev).items():
                m = corp_action_multiplier(tk, date, args.asof, corp_actions)
                journal_agg[tk][0] += nq * m
                journal_agg[tk][1] += bq * m
                journal_agg[tk][2] += bv

    for (_acc, _d), _iss in sorted(TAG_ISSUES.items()):
        # mọi ngày trong cửa sổ [dates[0], asof] (kể cả ngày CHỈ có bản ghi thiếu tag, không vào
        # dates) — arch-review r3: lọc `_d in dates` nuốt mất cảnh báo đúng ngày cần nhất.
        if _acc == args.account_no and dates and dates[0] <= _d <= args.asof:
            warnings.append(f"WARN: dnse_raw_{_d} có {len(_iss)} bản ghi order_history bị bỏ "
                            f"({'; '.join(sorted(set(_iss)))}) — lệnh tay có thể bị thiếu")

    # N1: CP quyền mua USER đã khai (rights_subscription.py) — không có lệnh sàn ở CẢ 2 nguồn, nên
    # cộng vào CẢ HAI (không phải cross-check journal↔dnse_raw); kiểm độc lập bằng KL broker bên dưới.
    rights_tickers = set()
    for date, evs in sorted(rights_sub.fill_events(args.account, upto=args.asof,
                                                   account_no=args.account_no).items()):
        for ev in evs:
            tk, q, px = ev[2], ev[4], ev[5]
            m = corp_action_multiplier(tk, date, args.asof, corp_actions, key=ev[1])
            for agg, events in ((raw_agg, raw_events), (journal_agg, journal_events)):
                agg[tk][0] += q * m
                agg[tk][1] += q * m
                agg[tk][2] += q * px
                events.setdefault(date, []).append(ev)
                events[date].sort(key=lambda e: (e[0], str(e[1])))
            rights_tickers.add(tk)
            warnings.append(f"INFO {tk}: +{q:,.0f}cp quyền mua @{px:,.0f} ngày {date} (khai báo user "
                            f"{ev[1]}) — vào giá vốn bình quân, phí 0")

    # Giá vốn CHÍNH THỨC: bình quân gia quyền theo LÔ ĐANG SỐNG (reset khi vị thế về 0).
    # KHÔNG dùng raw_agg[buy_value]/raw_agg[buy_qty] — xem CostBook (bug LPB 2026-08-10).
    raw_books = build_cost_books(raw_events, args.asof, corp_actions)
    journal_books = build_cost_books(journal_events, args.asof, corp_actions)
    # Candidate riêng; không thay semantics CostBook chuẩn cho VHM/các mã có thứ tự fill
    # nội ngày xấp xỉ. Chỉ promote candidate ở vòng positions khi raw net<=0, broker đang
    # giữ >0 và candidate khớp snapshot đúng ngày.
    raw_reopen_books = build_cost_books(raw_events, args.asof, corp_actions, recover_legacy=True)

    if any(w.startswith("FATAL") for w in warnings):
        print("XÁC MINH THẤT BẠI — không đủ dữ liệu nguồn broker thật:", file=sys.stderr)
        for w in warnings:
            print(" -", w, file=sys.stderr)
        sys.exit(2)

    # cross-check dnse_raw vs journal (2 nguồn độc lập) — so KL NET (mua-bán), giá vốn chỉ từ mua
    acks = _load_known_discrepancies(args.account, args.asof)
    acked_tickers = set()
    for tk in set(raw_agg) | set(journal_agg):
        rq = raw_agg.get(tk, (0, 0, 0))[0]
        jq = journal_agg.get(tk, (0, 0, 0))[0]
        if rq == 0 and jq == 0:
            continue
        if abs(rq - jq) > 1e-6:
            ack = acks.get(tk)
            # Khớp theo ĐỘ LỆCH (journal − broker), KHÔNG theo cặp số tuyệt đối. Cái được
            # giải thích là "N cổ phiếu quyền mua đã trả tiền, broker chưa ghi có" — mệnh
            # đề đó dự đoán đúng ĐÚNG MỘT thứ: hiệu = +N. Vị thế tuyệt đối thì đổi mỗi lần
            # mua/bán bình thường (đo thật 2026-09-09: ZaloPay 232→632 sau khi khai báo
            # 08-28), nên khoá theo cặp tuyệt đối sẽ tự hết tác dụng ngay lần giao dịch kế
            # và cảnh báo giả quay lại — đúng thứ ta đang đi dẹp.
            # Hiệu đổi sang số khác = sự kiện KHÁC ⇒ vẫn WARN như thường.
            if ack and abs(ack["qty_delta"] - (jq - rq)) < 1e-6:
                warnings.append(
                    f"INFO qty mismatch {tk} ĐÃ KHAI BÁO (hết hiệu lực {ack['expires_at']}): "
                    f"dnse_raw={rq:.0f} journal={jq:.0f} — {ack['reason']}")
                acked_tickers.add(tk)
            else:
                warnings.append(f"WARN qty mismatch {tk}: dnse_raw={rq:.0f} journal={jq:.0f}")
        # so giá vốn theo cùng quy ước lô-đang-sống ở CẢ 2 nguồn (so 2 quy ước khác nhau
        # sẽ đẻ ra cảnh báo giả ở đúng những mã đã tất toán rồi mua lại, vd LPB)
        r_avg = raw_books[tk].avg_cost if tk in raw_books else 0
        j_avg = journal_books[tk].avg_cost if tk in journal_books else 0
        if r_avg and j_avg:
            diff_pct = abs(r_avg - j_avg) / r_avg * 100
            if diff_pct > args.tolerance_pct:
                # Lệch giá vốn ở mã đã khai báo lệch SỐ LƯỢNG là HỆ QUẢ số học của chính
                # nó (cùng tổng tiền chia cho 2 số lượng khác nhau), không phải phát hiện
                # thứ hai độc lập — kêu riêng chỉ nhân đôi tiếng ồn cho cùng một sự việc.
                _lvl = "INFO" if tk in acked_tickers else "WARN"
                _sfx = " (hệ quả của lệch SL đã khai báo)" if tk in acked_tickers else ""
                warnings.append(
                    f"{_lvl} cost mismatch {tk}: dnse_raw_avg={r_avg:,.0f} "
                    f"journal_avg={j_avg:,.0f} (diff {diff_pct:.2f}%%){_sfx}")

    # cross-check quantities vs an independently-audited broker snapshot, if given
    if args.broker_snapshot and os.path.exists(args.broker_snapshot):
        snap = json.load(open(args.broker_snapshot, encoding="utf-8"))
        snap_qty = {p["ticker"]: p["qty"] for p in snap.get("positions", [])}
        for tk, q in snap_qty.items():
            rq = raw_agg.get(tk, (0, 0, 0))[0]
            if abs(rq - q) > 1e-6:
                warnings.append(
                    f"WARN reconstructed qty vs broker-snapshot {tk}: book={rq:.0f} snapshot={q:.0f}")

    # Neo snapshot đúng ngày cho mọi lần chạy, không chỉ khi caller nhớ truyền --broker-snapshot.
    asof_positions = broker_positions_from_raw(args.account_no, args.asof)
    if asof_positions is None:
        warnings.append(f"WARN missing broker positions snapshot for {args.asof} — "
                        "không được promote lô legacy-reopen vào P&L")

    # N1: mã có khai báo quyền mua ⇒ KL dựng lại PHẢI = KL broker (nguồn độc lập thứ 3). Lệch (khai
    # sai số / sai ngày, hoặc broker chưa ghi có) ⇒ WARN qty ⇒ verified=False (fail-closed).
    for tk in sorted(rights_tickers):
        if asof_positions is None:
            warnings.append(f"WARN qty mismatch {tk}: có khai báo quyền mua nhưng thiếu vị thế broker "
                            f"{args.asof} để kiểm")
            continue
        bq_ = (asof_positions.get(tk) or {}).get("qty", 0.0)
        if abs(raw_agg[tk][0] - bq_) >= QTY_TOL:   # phần lẻ corp-action (ZaloPay MBB 52,3 vs 52)
            warnings.append(f"WARN qty mismatch {tk}: lệnh khớp + khai báo quyền mua = "
                            f"{raw_agg[tk][0]:.0f} ≠ broker {bq_:.0f} — kiểm khai báo rights_subscription")

    tickers = sorted(raw_agg.keys())
    if not tickers:
        prices, price_source = {}, {}
    else:
        prices, perr = bq_close_prices(tickers, args.asof)
        if prices is None:
            print(f"XÁC MINH THẤT BẠI — không lấy được giá BQ: {perr}", file=sys.stderr)
            sys.exit(3)
        price_source = {tk: "bq_close" for tk in prices}
    if tickers and args.asof == today_ict_iso():
        dnse_prices = dnse_close_prices(tickers)
        for tk, px in dnse_prices.items():
            prices[tk] = px
            price_source[tk] = "dnse_atc_g1"
        missing_today = [tk for tk in tickers if price_source.get(tk) != "dnse_atc_g1"]
        if missing_today:
            warnings.append(
                f"WARN dùng giá BQ (BQ live có thể thiếu phiên hôm nay nếu ticker ingest "
                f"chưa xong/gặp lỗi) thay vì "
                f"giá ATC DNSE hôm nay cho: {missing_today}")

    # Bất biến KL broker trên MỌI mã sổ còn giữ, TRƯỚC khi lọc giá/candidate (arch-review r1).
    book_qty = {}
    for tk in tickers:
        _b, _q, _rec, _mm = select_live_book(raw_agg[tk][0], raw_books[tk], raw_reopen_books[tk],
                                             (asof_positions or {}).get(tk, {}).get("qty", 0.0))
        if not _mm:
            book_qty[tk] = _q
    warnings.extend(broker_qty_invariant(book_qty, asof_positions, acks, args.asof))

    positions = []
    total_cost = total_mtm = 0.0
    for tk in tickers:
        book = raw_books[tk]
        qty = raw_agg[tk][0]
        broker_qty = (asof_positions or {}).get(tk, {}).get("qty", 0.0)
        candidate = raw_reopen_books[tk]
        book, qty, recovered, mismatch = select_live_book(qty, book, candidate, broker_qty)
        if mismatch:
            warnings.append(
                # CỐ Ý không mang tiền tố "WARN qty": mã bị LOẠI khỏi P&L (không phải vị thế ma —
                # không hiện trong positions) và đã làm pnl_coverage_complete=False. Đổi sang
                # "WARN qty" (r1) sinh 45 ngày verified=False giả cho lô lẻ VPB ZaloPay (replay
                # 01/09→03/12, r3) mà không thêm thông tin nào.
                f"WARN reconstructed qty vs broker {tk}: candidate={candidate.qty:.0f} "
                f"snapshot={broker_qty:.0f} — loại khỏi P&L (coverage chưa đầy đủ)")
            continue
        if qty <= 0:
            continue  # đã bán hết (net_qty<=0) -> không còn nắm giữ, bỏ khỏi báo cáo vị thế
        cost = book.avg_cost  # bình quân gia quyền của LÔ ĐANG SỐNG (reset khi về 0)
        if book.resets:
            warnings.append(
                f"INFO {tk}: vị thế đã về 0 {book.resets} lần rồi mua lại — giá vốn tính "
                f"lại từ lô mới ({cost:,.2f}), KHÔNG trộn lô đã tất toán")
        if recovered:
            warnings.append(
                f"INFO {tk}: mở lô mới sau {book.legacy_reopens} chuỗi bán legacy; "
                f"book.qty={qty:.0f} khớp snapshot broker — giá vốn lô mới {cost:,.2f}")
        px = prices.get(tk)
        if px is None:
            warnings.append(f"WARN no BQ price for {tk} as of {args.asof}")
            continue
        cv, mv = qty * cost, qty * px
        total_cost += cv
        total_mtm += mv
        positions.append({"ticker": tk, "qty": qty, "true_avg_cost": round(cost, 1),
                           "cost_basis_lot_resets": book.resets,
                           "mtm_price": px, "mtm_price_source": price_source.get(tk, "bq_close"),
                           "cost_value": cv, "mtm_value": mv,
                           "unrealized_pnl": mv - cv,
                           "unrealized_pnl_pct": (mv - cv) / cv * 100 if cv else 0})

    # P&L coverage vs vị thế broker THẬT (F6): mã đang nắm giữ mà không trace được fill
    # history (legacy, mua trước khi bot quản lý) trước đây bị bỏ qua ÂM THẦM khỏi P&L —
    # giờ log rõ từng mã + gắn cờ pnl_coverage_complete để report sau này không đọc nhầm
    # P&L partial thành P&L toàn account. Reuse broker_positions của daily_nav_snapshot
    # (import trong hàm — daily_nav_snapshot import ngược lại module này cũng ở function
    # level nên không tạo vòng import).
    live_pos = asof_positions
    cov_warns, legacy_tickers = pnl_coverage_warnings(
        [p["ticker"] for p in positions], live_pos)
    warnings.extend(cov_warns)
    for w in cov_warns:
        print(f"⚠️ {w}", file=sys.stderr)

    guard_warn = legacy_majority_guard(legacy_tickers, live_pos, ",".join(dates), args.account,
                                        args.asof)
    if guard_warn:
        warnings.append(guard_warn)
        print(guard_warn, file=sys.stderr)

    result = {
        "account": args.account,
        "dates_included": dates,
        "asof": args.asof,
        "source": "dnse_raw (broker-native averagePrice/fillQuantity), cross-checked vs journal FILL events",
        "verified": not any(w.startswith("WARN qty") for w in warnings),
        "pnl_coverage_complete": (live_pos is not None and not legacy_tickers),
        "legacy_positions_excluded_from_pnl": legacy_tickers,
        "warnings": warnings,
        "positions": sorted(positions, key=lambda p: -p["unrealized_pnl"]),
        "total_cost_value": total_cost,
        "total_mtm_value": total_mtm,
        "total_unrealized_pnl": total_mtm - total_cost,
    }

    out_path = args.out or os.path.join(
        EXEC_DIR, f"verified_snapshot_{args.account}_{args.asof}.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2, ensure_ascii=False)

    print(f"== Verified snapshot: {args.account} as of {args.asof} ==")
    print(f"Nguồn: {result['source']}")
    print(f"Verified (không có lệch số lượng giữa broker vs journal): {result['verified']}")
    if warnings:
        print(f"\n⚠️  {len(warnings)} cảnh báo:")
        for w in warnings:
            print(" -", w)
    print()
    for p in result["positions"]:
        print(f"{p['ticker']:6s} qty={p['qty']:7.0f} true_cost={p['true_avg_cost']:>10,.0f} "
              f"mtm_px={p['mtm_price']:>9,.0f} PnL={p['unrealized_pnl']:>+14,.0f} "
              f"({p['unrealized_pnl_pct']:+.2f}%)")
    print()
    print(f"TOTAL cost basis (true): {total_cost:>16,.0f}")
    print(f"TOTAL mark-to-market:    {total_mtm:>16,.0f}")
    print(f"Unrealized P&L:          {total_mtm-total_cost:>+16,.0f}")
    print(f"\nGhi ra: {out_path}")

    if not result["verified"]:
        print("\n❌ CÓ LỆCH SỐ LƯỢNG GIỮA 2 NGUỒN ĐỘC LẬP — KHÔNG dùng số liệu này để viết báo cáo "
              "cho đến khi điều tra rõ nguyên nhân.", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
