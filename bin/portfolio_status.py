#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""portfolio_status.py --account SpaceX --date YYYY-MM-DD

In ra (stdout) một khối markdown "TÌNH TRẠNG DANH MỤC" cho EOD trading report — góc nhìn
portfolio-manager: cơ cấu theo sleeve (BAL/PARK/LAG/CAPIT/DISCRETIONARY/Trứng vàng/Cash),
lãi/lỗ chưa hiện thực từng sleeve, và corp-action sắp tới trên mã đang giữ.

Nguồn dữ liệu (đọc, KHÔNG ghi gì):
  - `data/golive_v23_status.json` — regime DT5G, park roster size, CAPIT basket.
  - `data/execution_logs/dnse_raw_{date}.jsonl` — vị thế + costPrice broker-native (kind=positions,
    lọc accountNo — §12).
  - `data/execution_logs/nav_history_{account}.csv` — NAV/mtm_stock/cash/margin_debt/egg_assets,
    qua `nav_period_returns.load_nav_history()` (không tự tính lại).
  - `data/execution_logs/exec_{account}_*_journal.csv` cột `book` (BAL/PARK/LAG/DISCRETIONARY_SPECIAL)
    trên dòng FILL — nguồn sleeve-attribution CHÍNH, vì đây là nhãn engine tự gắn lúc đặt lệnh.
  - `data/custom30v_8l_publish_CAND_*.csv` — fallback sleeve PARK cho mã KHÔNG có journal (ví dụ
    journal cũ đã bị dọn/rotate) — dùng batch `rebal_date` MỚI NHẤT.
  - `nav_exdate_forecast.build_report()` — corp-action ≤7 phiên tới trên mã đang giữ.

Sleeve còn lại KHÔNG xác định được (không có journal FILL, không trong PARK roster hiện hành)
mặc định về BAL (momentum/yieldcombo — sleeve nền của V2.4) — không suy diễn LAG/CAPIT/DISCRETIONARY
nếu không có bằng chứng trực tiếp.

Lãi/lỗ từng mã (và tổng từng sleeve) lấy từ CÔNG CỤ §21 — `report_return_gate.position_returns()`,
đúng hàm mà cổng tỉ suất dùng làm kỳ vọng: giá vốn THÔ (costPrice broker + phần broker đã trừ), cổ
tức RÒNG quy về KL đang giữ ở tử số, giá đóng cửa thô của phiên. File này KHÔNG tự tính tỉ suất
(trước 2026-10-10 nó tính `(marketPrice − costPrice)/costPrice` — giá vốn đã bị broker trừ cổ tức,
không cộng cổ tức — và khối này được nhúng nguyên văn vào báo cáo NGÀY gửi đi: DRI +28,0% thay vì
+29,31%, SAB −2,6% thay vì −4,53%; K1). Mã mà công cụ KHÔNG cấp được tỉ suất thì KHÔNG in tỉ suất,
in lý do ngắn (`RETURN_UNAVAILABLE`) — không rơi về `costPrice`. `avg_cost` của
`broker_positions_with_cost()` chỉ còn MỘT chỗ dùng trong `build_output`: đo khoảng cách tới ngưỡng
cắt lỗ TỰ ĐỘNG của sleeve BAL trên đúng cơ sở lệnh đó dùng (`AUTO_STOP_SLEEVES`,
`broker_basis_pct`) — in thành câu riêng có ghi cơ sở, không bao giờ thành tỉ suất của mã.

Định dạng dòng `MÃ <giá trị>M, ±x.xx%` là HỢP ĐỒNG với `report_return_gate.POSBIT_RE` (cổng đọc
đúng dạng đó để kiểm) — selfcheck ghim hai phía với nhau; đổi định dạng phải đổi cả hai.
"""
import argparse
import contextlib
import csv
import datetime as _dt
import glob
import json
import os
import re
import sys
from collections import Counter, defaultdict

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HERE)
import wc_paths  # noqa: E402

WC_ROOT = wc_paths.find_wc_root(__file__)
EXEC_DIR = os.path.join(WC_ROOT, "data", "execution_logs")

ACCOUNT_NO_BY_LABEL = {"SpaceX": "0002023347", "ZaloPay": "0001743768"}

SLEEVE_ORDER = ["BAL", "PARK", "LAG", "CAPIT", "DISCRETIONARY_SPECIAL"]
SLEEVE_LABEL = {
    "BAL": "BAL",
    "PARK": "PARK custom30V",
    "LAG": "LAG",
    "CAPIT": "CAPIT",
    "DISCRETIONARY_SPECIAL": "Discretionary",
}
SLEEVE_NOTE = {
    "BAL": "Momentum V11 + yieldcombo",
    "PARK": None,  # gắn động (rebal date) ở build_output()
    "LAG": "PEAD/earnings drift",
    "CAPIT": "Bear-washout overflow",
    "DISCRETIONARY_SPECIAL": "Fear-buy/special situation",
}

RECS_DIR = os.path.join(WC_ROOT, "deploy_golive_dt5g_v4", "out")

# Cửa thoát LAG (PEAD/earnings-drift): mốc CỐ ĐỊNH T+25 phiên sau ngày entry — khớp
# ĐÚNG backtest pin (`pt_v23_audit_2014.py:2060,2062`: `hold_days=25`,
# `hold_days_by_tier={t: 25 for t in _LAG_BASE_TIERS}`). Trước 2026-09-30 file này ghi khoảng
# T+14..T+20 — KHÔNG khớp bất kỳ số nào trong backtest đã pin, chỉnh theo chỉ đạo user
# (job Taylor_20260930_080814) sau khi capit_episode.py lộ cùng lớp lệch backtest/live.
LAG_EXIT_SESSIONS_FIXED = 25

# Ngưỡng stop-loss xử lý theo sleeve (không có nghĩa là "ngưỡng cứng đã lập trình ở nơi khác" —
# đây là số kỷ luật V2.4 tham chiếu, dùng để cảnh báo GẦN ngưỡng). PARK cố tình KHÔNG có trong
# bảng này: rebalance định kỳ là cơ chế rủi ro của PARK, không phải stop-loss theo drawdown.
# ⚠️ LAG CỐ Ý KHÔNG có trong bảng: backtest pin (`pt_v23_audit_2014.py:2060`) dùng
# `stop_loss=-0.99` cho LAG — MIỄN stop-loss theo drawdown, exit LAG chỉ theo mốc phiên cố định
# ở trên. Bảng cũ từng ghi "LAG": 15.0 như thể đó là số từ backtest — SAI, không có nguồn nào.
# Nếu sau này muốn thêm 1 ngưỡng an toàn RIÊNG cho live (khác backtest), phải ghi rõ trong
# comment đây là "kỷ luật live BỔ SUNG", không được gắn vào backtest.
# ⚠️ DISCRETIONARY_SPECIAL CỐ Ý KHÔNG có trong bảng (user chốt 22/11/2026 23:28, `decided_by: user`, câu 3):
# sleeve discretionary KHÔNG có "ngưỡng xử lý −20%" — thoát do user quyết, không có ngưỡng cứng nào để đếm
# khoảng cách (HIỆN TẠI `data/discretionary_exit_rules.json` có positions=[]; nếu sau này thêm lại entry, báo cáo vẫn KHÔNG
# hiển thị khoảng cách — chỉ lệnh auto-exit đề xuất). Dòng "còn Xpp đến ngưỡng xử lý (−20%)" trong báo cáo (gửi NĐT ngoài) bị gỡ. Book khác giữ nguyên.
# Hệ quả: `risk_warning` trả None, không vào vùng đỏ/"Cờ theo dõi", không vào cờ "không đánh giá được khoảng cách".
STOP_LOSS_PCT_BY_SLEEVE = {
    "BAL": 20.0,
    "CAPIT": 20.0,
}
RISK_WARN_DISPLAY_FLOOR_PCT = 15.0  # bắt đầu in cảnh báo từ mức lỗ này
RISK_WARN_RED_ZONE_PCT = 18.0  # đưa vào "Cờ theo dõi" từ mức lỗ này
# Sleeve có lệnh cắt lỗ TỰ ĐỘNG (`auto_exit_inject._bal_stop_loss_candidates`). Lệnh đó quyết trên
# `marketPrice / avg_cost − 1` của sổ broker — KHÔNG phải tỉ suất §21 (giá đóng cửa, giá vốn thô,
# cộng cổ tức). Khoảng cách tới ngưỡng của các sleeve này phải đo trên ĐÚNG cơ sở của lệnh
# (`broker_basis_pct`): đo trên tỉ suất §21 thì mã có cổ tức d trên giá vốn thô C in "còn
# ≈ 0,15·d/C pp" đúng lúc lệnh bán đã tự chèn (arch-review 53b48b76, F2; số thật TPB SpaceX
# 07/10: −16,70% cơ sở broker vs −16,40% §21). Sleeve khác trong `STOP_LOSS_PCT_BY_SLEEVE` không
# có lệnh tự động nào ⇒ ngưỡng của chúng vẫn đo trên tỉ suất công bố.
AUTO_STOP_SLEEVES = frozenset({"BAL"})


def _read_json(path, default=None):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return default


def account_no_for(account):
    """account_no broker cho `account` — tra `trading_bot.config.load_accounts()` trước
    (nguồn thật), fallback map tĩnh nếu config không load được (đọc-chỉ-đọc, không phải
    con đường ghi tiền nên fallback tĩnh chấp nhận được cho dashboard này)."""
    try:
        sys.path.insert(0, WC_ROOT)
        from trading_bot.config import load_accounts, load_config
        match = next((p for p in load_accounts(load_config()) if p["label"] == account), None)
        if match and match.get("account_id"):
            return match["account_id"]
    except Exception:
        pass
    return ACCOUNT_NO_BY_LABEL.get(account)


def broker_positions_with_cost(account_no, asof):
    """{ticker: {qty, marketPrice, avg_cost, sellable}} từ bản ghi `positions` CUỐI CÙNG trong
    dnse_raw_{asof}.jsonl — gộp nhiều loan-package cùng mã (qty cộng dồn, costPrice bình
    quân gia quyền theo qty, marketPrice giữ giá trị của lô cuối cùng khác-None gặp trong
    file, `sellable` cộng dồn `tradeQuantity` — phần ĐÃ SETTLE T+2, dùng để chặn Σ lệnh SELL
    nhiều book cùng mã vượt KL khớp được thật, mirror cách `park_holdings.read_broker_snapshot`
    đọc cùng field từ cùng file — cùng quy ước `verify_account_snapshot.broker_positions_from_raw`).
    FAIL-SAFE (quant-skeptic 2026-09-30): nếu BẤT KỲ lô nào của 1 mã thiếu `costPrice`,
    `avg_cost` của mã đó trả về `None` thay vì âm thầm tính thiếu-trọng-số trên phần qty còn
    lại — tránh làm SAI (thấp hơn thực tế) mức lỗ dùng cho quyết định stop-loss."""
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
            if rec.get("account_no") != account_no:  # §12: file dùng chung nhiều account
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
        row = out.setdefault(
            tk, {"qty": 0.0, "marketPrice": None, "sellable": 0,
                 "_cost_wsum": 0.0, "_cost_incomplete": False})
        row["qty"] += qty
        row["sellable"] += int(p.get("tradeQuantity") or 0)
        cp = p.get("costPrice")
        if cp is not None:
            row["_cost_wsum"] += qty * float(cp)
        else:
            row["_cost_incomplete"] = True
        mp = p.get("marketPrice")
        if mp is not None:
            row["marketPrice"] = mp
    for tk, row in out.items():
        if row["_cost_incomplete"] or not row["qty"]:
            row["avg_cost"] = None
        else:
            row["avg_cost"] = row["_cost_wsum"] / row["qty"]
        del row["_cost_wsum"]
        del row["_cost_incomplete"]
    return out


def sleeve_map_from_journal(account):
    """{ticker: book} — nhãn book PHỔ BIẾN NHẤT trên các dòng FILL trong TOÀN BỘ journal
    `exec_{account}_*_journal.csv` còn trên đĩa. Rỗng nếu không đọc được file nào (không phải
    lỗi — journal cũ có thể đã bị dọn/rotate, caller fallback qua PARK roster)."""
    votes = defaultdict(Counter)
    for fn in sorted(glob.glob(os.path.join(EXEC_DIR, f"exec_{account}_*_journal.csv"))):
        try:
            with open(fn, encoding="utf-8") as f:
                for row in csv.DictReader(f):
                    if row.get("event") != "FILL":
                        continue
                    tk, bk = row.get("ticker"), row.get("book")
                    if tk and bk:
                        votes[tk][bk] += 1
        except (OSError, csv.Error):
            continue
    return {tk: c.most_common(1)[0][0] for tk, c in votes.items()}


def ledger_book_split(account, date):
    """`(split, unverified, err)` — phân rã vị thế THEO SỔ LÔ (`park_holdings` lots, FIFO theo lô,
    đã tính BOOK_TRANSFER): `split` = {mã: {book: qty}} (mọi book, kể cả book kỹ thuật
    CORP_ACTION/EXCLUDED), `unverified` = set mã sổ lô tự khai KHÔNG tin được (reconcile lệch…).
    Sổ lô không dựng được ⇒ `(None, set(), lý do thật)`. stdout của bước kết nối broker chuyển
    sang stderr (stdout script này là NỘI DUNG báo cáo) — cùng khuôn `lag_lots_for_display`."""
    sys.path.insert(0, _HERE)
    try:
        from park_holdings import park_holdings
        with contextlib.redirect_stdout(sys.stderr):
            h = park_holdings(account, asof=date, need_price=False)
    except SystemExit as exc:
        return None, set(), str(exc)
    except Exception as exc:                                    # noqa: BLE001
        return None, set(), f"park_holdings lỗi: {type(exc).__name__}: {exc}"
    split = defaultdict(lambda: defaultdict(int))
    for lot in h["lots"]:
        if lot["qty"] > 0:
            split[lot["ticker"]][lot["book"]] += lot["qty"]
    return {tk: dict(b) for tk, b in split.items()}, set(h.get("unverified_tickers") or []), None


def sleeve_parts(ticker, qty, split, unverified, ledger_err, journal_sleeve, park_tickers, capit_tickers):
    """`([(sleeve, qty_phần)], lý_do_fallback | None)` — mã nằm lẫn sổ ⇒ MỖI sổ một phần đúng theo
    sổ lô (không bầu chọn). Phần thuộc book KHÔNG phải sleeve hiển thị (CORP_ACTION/EXCLUDED…)
    xếp theo `classify_sleeve` như trước. Fallback TOÀN MÃ về `classify_sleeve` (cách cũ: nhãn FILL
    phổ biến nhất) CHỈ khi sổ lô không dựng được / mã unverified / thiếu mã / lệch số lượng broker
    — kèm lý do thật (§29) để caller nói ra."""
    old = classify_sleeve(ticker, journal_sleeve, park_tickers, capit_tickers)
    if split is None:
        return [(old, qty)], f"sổ lô không dựng được: {ledger_err}"
    if ticker in unverified:
        return [(old, qty)], "sổ lô đánh dấu unverified (reconcile lệch broker/corp-action chưa xử lý)"
    books = split.get(ticker)
    if not books:
        return [(old, qty)], "sổ lô không có mã này"
    if abs(sum(books.values()) - qty) > 1e-6:
        return [(old, qty)], f"sổ lô {sum(books.values())}cp ≠ broker {qty:g}cp"
    parts = [(sl, books[sl]) for sl in SLEEVE_ORDER if books.get(sl)]
    rest = sum(q for b, q in books.items() if b not in SLEEVE_LABEL)
    if rest:   # book kỹ thuật: giữ cách phân loại cũ cho đúng phần đó
        parts = [(sl, q + rest) if sl == old else (sl, q) for sl, q in parts]
        if not any(sl == old for sl, _ in parts):
            parts.append((old, rest))
    if abs(sum(q for _, q in parts) - qty) > 1e-6:   # bất biến: không để mất/thừa cp khỏi báo cáo
        why = f"Σ phần {sum(q for _, q in parts):g}cp ≠ broker {qty:g}cp (bug tách sleeve)"
        print(f"portfolio_status: {ticker}: {why} ⇒ quay về classify_sleeve toàn mã", file=sys.stderr)
        return [(old, qty)], why
    return parts, None


def current_park_basket():
    """(set(ticker), rebal_date str|None) — batch rebal MỚI NHẤT trong
    `custom30v_8l_publish_CAND_*.csv` (glob, giữ file mtime mới nhất nếu có nhiều bản)."""
    cands = sorted(glob.glob(os.path.join(WC_ROOT, "data", "custom30v_8l_publish_CAND_*.csv")),
                    key=os.path.getmtime, reverse=True)
    if not cands:
        return set(), None
    path = cands[0]
    rows_by_rebal = defaultdict(list)
    latest_rebal = None
    try:
        with open(path, encoding="utf-8") as f:
            for row in csv.DictReader(f):
                rd = row.get("rebal_date")
                if not rd:
                    continue
                rows_by_rebal[rd].append(row["ticker"])
                if latest_rebal is None or rd > latest_rebal:
                    latest_rebal = rd
    except (OSError, csv.Error):
        return set(), None
    if latest_rebal is None:
        return set(), None
    return set(rows_by_rebal[latest_rebal]), latest_rebal


def _next_trading_day_fn():
    """`trading_bot.vn_market.next_trading_day` hoặc None nếu import lỗi (fail-soft — caller
    bỏ qua phần tính phiên thay vì crash cả report)."""
    try:
        sys.path.insert(0, WC_ROOT)
        from trading_bot.vn_market import next_trading_day
        return next_trading_day
    except Exception:
        return None


def count_trading_days(start, asof):
    """Số phiên giao dịch TỪ SAU `start` ĐẾN `asof` (cả hai `datetime.date`), dùng
    `next_trading_day` (đã trừ T7/CN + `is_holiday` — §16 RULE 2, không tự đếm lịch tay).
    None nếu không import được `trading_bot.vn_market`."""
    next_trading_day = _next_trading_day_fn()
    if next_trading_day is None:
        return None
    if asof <= start:
        return 0
    d, n = start, 0
    while d < asof:
        d = next_trading_day(d)
        n += 1
    return n


def _first_fill_dates(account, book_label):
    """{ticker: 'YYYY-MM-DD'} ngày FILL mua ĐẦU TIÊN gắn nhãn book=`book_label`."""
    first = {}
    for fn in sorted(glob.glob(os.path.join(EXEC_DIR, f"exec_{account}_*_journal.csv"))):
        try:
            with open(fn, encoding="utf-8") as f:
                for row in csv.DictReader(f):
                    if row.get("event") != "FILL" or row.get("book") != book_label:
                        continue
                    if (row.get("side") or "").lower() != "buy":
                        continue
                    tk, ts = row.get("ticker"), row.get("ts")
                    if not tk or not ts:
                        continue
                    d = ts[:10]
                    if tk not in first or d < first[tk]:
                        first[tk] = d
        except (OSError, csv.Error):
            continue
    return first


def disc_entry_dates(account):
    """{ticker: 'YYYY-MM-DD'} ngày FILL mua ĐẦU TIÊN gắn nhãn book=DISCRETIONARY_SPECIAL.
    ⚠️ CÙNG LỚP LỖI đã sửa cho LAG (job Taylor_20261028_162413): FILL đầu tiên của MỌI journal —
    bỏ sót lô mua trước khi journal có cột `book` (SpaceX TV1: journal 08-11, sổ lô 07-28) và không
    reset khi thoát hẳn rồi vào lại. CHƯA chuyển sang sổ lô vì: chỉ HIỂN THỊ (không lệnh tự động
    nào đọc), và DRI đang unverified trong sổ lô ở cả 2 account ⇒ chuyển sẽ mất hẳn ngày vào."""
    return _first_fill_dates(account, "DISCRETIONARY_SPECIAL")


ORPHAN_PREFIX = "MỒ CÔI:"


def book_lot_snapshot(account, book_label, asof=None, plan_dir=None, exec_dir=None,
                      price_fn=None, corp_actions=None, broker=None):
    """{ticker: {'qty': int, 'entry_date': 'YYYY-MM-DD', 'lots': [{'qty', 'entry_date',
    ('rights_subscription')}]}} cho các lô ĐANG GIỮ gắn book=`book_label` — `qty` = TỔNG, `entry_date`
    = MIN các lô (giữ cho caller cũ); quyết định theo HẠN phải đọc `lots` từng lô,
    dựng qua `park_holdings()` (bootstrap ngày 0 đã duyệt + FIFO replay theo LÔ) thay vì chỉ quét
    journal như `_first_fill_dates` — khác biệt mấu chốt:
      1. PHỦ ĐƯỢC vị thế mua TRƯỚC khi journal có cột `book` (P0 book-tagging, `executor.py`
         `_journal()`, 2026-08-04) — `_first_fill_dates` (lag_entry_dates cũ, đã gỡ) chỉ đọc journal nên BỎ
         SÓT mọi lô mua trước mốc đó (sự cố thật: CSV/ZaloPay mua 2026-07-28 book=LAG không bao
         giờ được `auto_exit_inject.py` thấy, 44 phiên vẫn chưa tới hạn T+25 trên giấy).
      2. TÁCH ĐÚNG mã nằm lẫn NHIỀU book cùng lúc (vd VPB/ZaloPay: lô 700cp LAG_LO 2026-07-27 +
         lô 1.100cp PARK legacy 2025-11-20, CÙNG MÃ) — `qty` trả về ở đây là phần LAG/BAL/... mà
         `book_label` đang hỏi, KHÔNG phải tổng vị thế broker của mã đó (tổng mới là thứ
         `_lag_bal_candidates` cũ vẫn dùng — sai với mọi mã mixed-book).

    `plan_dir`/`exec_dir`/`price_fn`/`corp_actions`/`broker` chỉ dành cho selfcheck bơm sandbox
    (mirror `compute_park_trim.compute_trim()`'s `*_override`) — production để None (dùng đúng
    `WC_ROOT` thật của `park_holdings.py`). Gọi `park_holdings(need_price=False)` — hàm này chỉ
    đọc `qty`/`entry_date`, không đọc `market_price`/`mv_vnd`, nên KHÔNG được để một mã thiếu giá
    đóng cửa (`resolve_close_prices` fail-closed TOÀN LƯỢT) chặn luôn mọi exit LAG/BAL của CẢ book.

    Trả `(lots, ok, reason, blocked)`.
    `ok=False` ⇒ `park_holdings()` tự nó lỗi KẾT CẤU (thiếu bootstrap, lỗi đọc broker/network...) —
    KHÔNG có sổ lô nào dùng được cho book này, caller PHẢI fail-safe TOÀN BỘ `book_label` (mirror
    `compute_park_trim.py` Cổng 0). `lots`/`blocked` rỗng trong ca này.
    `ok=True` ⇒ sổ lô dựng được; `lots` chỉ gồm các mã KHÔNG bị loại. `blocked` = {ticker: lý do}
    cho các mã THUỘC `book_label`, đang có qty>0 trong sổ, nhưng bị loại khỏi `lots` vì nằm trong
    `unverified_tickers` của `park_holdings` (reconcile lệch broker — vd SpaceX TPB ledger 200 vs
    broker 230, bán không tag book, lệch FIFO, corp-action chưa xử lý, excluded bất biến...).
    **Fail-safe Ở MỨC TỪNG MÃ, KHÔNG phải cả book** (arch-review vòng 2, job
    Taylor_20261001_132424): số lượng bán theo một mã không phụ thuộc trạng thái đối soát của mã
    khác — mã lệch/unverified bị CHẶN RIÊNG nó (ghi vào `blocked`), các mã còn lại trong CÙNG book
    vẫn ra `lots` bình thường. Caller PHẢI hiện `blocked` ra cho người (§29) — không được lặng lẽ
    bỏ qua candidate bị chặn.
    """
    sys.path.insert(0, _HERE)
    kwargs = {"broker": broker, "corp_actions": corp_actions, "price_fn": price_fn}
    if plan_dir is not None:
        kwargs["plan_dir"] = plan_dir
    if exec_dir is not None:
        kwargs["exec_dir"] = exec_dir
    try:
        from park_holdings import park_holdings
        h = park_holdings(account, asof=asof, need_price=False, **kwargs)
    except SystemExit as exc:
        return {}, False, str(exc), {}
    except Exception as exc:  # lỗi broker/network khác — fail-safe, không đoán (§5/§29)
        return {}, False, f"park_holdings lỗi: {exc}", {}
    mismatch_reason = {
        m["ticker"]: f"reconcile lệch broker: sổ lô={m['ledger_qty']} broker={m['broker_qty']}"
        for m in h["reconcile"]["mismatches"]}
    warnings = h.get("warnings") or []

    def _reason_for(tk):
        if tk in mismatch_reason:
            return mismatch_reason[tk]
        # \b ranh giới TỪ, không phải substring thô — "AAA" không được khớp nhầm cảnh báo của
        # "AAAB"/"BAAAB" (arch-review vòng 3). re.escape vì ticker có thể chứa ký tự đặc biệt.
        pat = re.compile(r"\b" + re.escape(tk) + r"\b")
        for w in warnings:
            if pat.search(w):
                return w
        return "unverified (park_holdings không nêu rõ lý do cụ thể cho mã này — xem warnings)"

    unverified = set(h.get("unverified_tickers") or [])
    out, blocked = {}, {}
    for lot in h["lots"]:
        if lot["book"] != book_label or lot["qty"] <= 0:
            continue
        tk = lot["ticker"]
        if tk in unverified:
            blocked.setdefault(tk, _reason_for(tk))
            continue
        d = out.setdefault(tk, {"qty": 0, "entry_date": lot["entry_date"], "lots": []})
        d["qty"] += lot["qty"]
        # Lô-1-1 (job Taylor_20261028_162413): `qty`/`entry_date` gộp (tổng / MIN) KHÔNG dùng để
        # quyết định exit theo hạn — ca ZaloPay VPB 282cp@07-27 + 900cp@10-26/27 bị bán 700 thay vì
        # 282. Quyết định theo hạn phải đọc `lots` (mỗi lô giữ qty + entry_date riêng).
        one = {"qty": lot["qty"], "entry_date": lot["entry_date"]}
        if lot.get("rights_subscription"):
            one["rights_subscription"] = dict(lot["rights_subscription"])
        d["lots"].append(one)
        if lot.get("rights_subscription"):
            # N1: phần CP quyền mua user khai — có thể CHƯA niêm yết/chưa bán được (auto_exit tách
            # phần khoá thay vì báo cắt-sellable mỗi tối). Chỉ thêm key khi có ⇒ output cũ y nguyên.
            d["rights_qty"] = d.get("rights_qty", 0) + lot["qty"]
            # B1 vòng 2: kèm ngày credit/niêm yết từng lô ⇒ auto_exit chỉ khoá phần CHƯA niêm yết, có hạn.
            d.setdefault("rights_lots", []).append(dict(lot["rights_subscription"], qty=lot["qty"]))
        if lot["entry_date"] < d["entry_date"]:
            d["entry_date"] = lot["entry_date"]
    # X2 (audit lag_rights_audit_20261022 F2): MỒ CÔI = broker có, sổ lô = 0 ở MỌI book (vd CP
    # quyền mua/thưởng về SAU khi lô gốc đã bán) ⇒ không book nào "sở hữu" để exit. Trả về cho MỌI
    # `book_label` cùng một câu (caller dedup theo (ticker, reason)) — §29: không được im lặng.
    for m in h["reconcile"]["mismatches"]:
        if m["ledger_qty"] == 0 and m["broker_qty"] > 0:
            blocked.setdefault(m["ticker"], f"{ORPHAN_PREFIX} broker {m['broker_qty']}cp, sổ lô = 0 ở mọi "
                                            f"book (CP quyền/thưởng về sau khi lô gốc đã bán?) — không book "
                                            f"nào sở hữu ⇒ KHÔNG exit tự động; cần người gán book/xử lý")
    return out, True, None, blocked


# CAPIT: mốc CỐ ĐỊNH T+60 phiên (`CAPIT_HOLD=60`, `pt_v22_dt5g.py:123` +
# `pt_v23_audit_2014.py:752`/`lag_dnpr_harness.py:484`) — chỉ tồn tại ở BACKTEST/PAPER trước
# 2026-09-30 (capit_episode.py: "đường LIVE không có dòng code nào bán vị thế CAPIT — exit do
# NGƯỜI quyết"). Nay wire CẢNH BÁO ở đây khớp đúng mốc đó (auto-sell thật nằm ở
# `mike/bin/auto_exit_inject.py`, chèn vào plan T+1 để user duyệt — KHÔNG tự bán thẳng).
CAPIT_EXIT_SESSIONS_FIXED = 60
CAPIT_EXIT_REMINDER_SESSIONS = 55


def capit_exit_hint(sessions_held):
    """Text cửa thoát CAPIT theo `sessions_held` (đọc từ `capit_sessions_held` trong status
    JSON, do `capit_episode.py` ghi), hoặc None nếu không có episode mở / thiếu số phiên."""
    if sessions_held is None:
        return None
    if sessions_held >= CAPIT_EXIT_SESSIONS_FIXED:
        return (f"ĐÃ QUA hạn cố định T+{CAPIT_EXIT_SESSIONS_FIXED} ({sessions_held} phiên) "
                f"— tới hạn thoát toàn bộ rổ")
    if sessions_held >= CAPIT_EXIT_REMINDER_SESSIONS:
        remaining = CAPIT_EXIT_SESSIONS_FIXED - sessions_held
        return f"còn {remaining} phiên tới hạn cố định T+{CAPIT_EXIT_SESSIONS_FIXED} — sắp tới hạn"
    remaining = CAPIT_EXIT_SESSIONS_FIXED - sessions_held
    return f"còn {remaining} phiên tới hạn cố định T+{CAPIT_EXIT_SESSIONS_FIXED}"


def lag_lots_for_display(account, date):
    """`(lots, blocked, err)` sổ lô book LAG (`book_lot_snapshot`) cho dòng EOD. stdout của bước
    kết nối DNSE (park_holdings đọc broker LIVE khi `date` = hôm nay) chuyển sang stderr — stdout
    của script này là NỘI DUNG báo cáo. `err` = lý do thật khi sổ lô không dựng được (§29)."""
    with contextlib.redirect_stdout(sys.stderr):
        lots, ok, reason, blocked = book_lot_snapshot(account, "LAG", asof=date)
    return lots, blocked, (None if ok else (reason or "không rõ lý do"))


def lag_exit_hint(ticker, lag_lots, asof_date):
    """Text cửa thoát LAG (mốc CỐ ĐỊNH T+25 phiên — khớp backtest pin) cho `ticker` THEO TỪNG LÔ
    của sổ lô (`lag_lots` = `book_lot_snapshot(account, "LAG")[0]`), hoặc None nếu mã không có lô
    LAG / không tính được phiên (fail-soft). Trước job Taylor_20261028_162413 lấy FILL mua LAG ĐẦU
    TIÊN trong MỌI journal ⇒ sai cả 2 chiều: SCL thoát hẳn 30/09-02/10 rồi vào lại 26/10 vẫn báo
    "54 phiên từ 08-10"; VPB có lô 282cp từ 07-27 lại báo "vào 10-26". Lô lệch hạn ⇒ in theo nhóm
    (nhóm đã qua T+25 / nhóm chưa tới hạn), khớp đúng phần `auto_exit_inject` sẽ bán."""
    lot = lag_lots.get(ticker)
    if not lot:
        return None
    try:
        asof = _dt.date.fromisoformat(asof_date)
    except ValueError:
        return None
    groups = []  # (entry_date, qty, sessions)
    for one in lot.get("lots") or []:
        try:
            entry = _dt.date.fromisoformat(one["entry_date"])
        except (KeyError, TypeError, ValueError):
            return f"⚠️ ngày vào lô lỗi ({one.get('entry_date')!r}) — không tính được hạn T+{LAG_EXIT_SESSIONS_FIXED}"
        sessions = count_trading_days(entry, asof)
        if sessions is None:
            return None
        groups.append((one["entry_date"], int(one.get("qty") or 0), sessions))
    if not groups:
        return None
    due = [g for g in groups if g[2] >= LAG_EXIT_SESSIONS_FIXED]
    pend = [g for g in groups if g[2] < LAG_EXIT_SESSIONS_FIXED]

    def _due_txt(gs):
        return (f"ĐÃ QUA hạn cố định T+{LAG_EXIT_SESSIONS_FIXED} ({max(g[2] for g in gs)} phiên từ "
                f"{min(g[0] for g in gs)}) — tới hạn thoát")

    def _pend_txt(gs):
        dates = sorted({g[0] for g in gs})
        remaining = LAG_EXIT_SESSIONS_FIXED - max(g[2] for g in gs)
        if len(dates) == 1:
            return f"vào {dates[0]}, còn {remaining} phiên tới hạn cố định T+{LAG_EXIT_SESSIONS_FIXED}"
        return (f"vào {', '.join(dates)}, lô sớm nhất còn {remaining} phiên tới hạn cố định "
                f"T+{LAG_EXIT_SESSIONS_FIXED}")

    if not pend:
        return _due_txt(due)
    if not due:
        return _pend_txt(pend)
    return (f"{sum(g[1] for g in due)}cp {_due_txt(due)}; "
            f"{sum(g[1] for g in pend)}cp {_pend_txt(pend)}")


def latest_recs_csv():
    """(date_str, path) file `golive_v23_recommendations_YYYY-MM-DD.csv` MỚI NHẤT theo TÊN
    FILE (không phải mtime — tên file mang ngày signal thật, mtime có thể trễ nếu regenerate).
    (None, None) nếu thư mục rỗng/không tồn tại."""
    dated = []
    for p in glob.glob(os.path.join(RECS_DIR, "golive_v23_recommendations_*.csv")):
        base = os.path.basename(p)
        stem = base[len("golive_v23_recommendations_"):-len(".csv")]
        if len(stem) == 10:
            dated.append((stem, p))
    if not dated:
        return None, None
    dated.sort()
    return dated[-1]


def load_recs(path):
    """book -> {ticker: status} từ 1 file recommendations (cột thật: book/ticker/status —
    KHÔNG có cột 'signal_FULL_SIZE'; status BAL = 'FULL'/'HALF_SIZE')."""
    out = defaultdict(dict)
    try:
        with open(path, encoding="utf-8") as f:
            for row in csv.DictReader(f):
                bk, tk = row.get("book"), row.get("ticker")
                if bk and tk:
                    out[bk][tk] = row.get("status")
    except (OSError, csv.Error):
        return {}
    return out


def bal_exit_hint(ticker, bal_recs):
    """Ghi chú tín hiệu BAL cho `ticker` từ file recommendations MỚI NHẤT.
    ⚠️ File này là danh sách CANDIDATE MỚI mỗi ngày (top momentum re-rank, không phải "roster
    đang mở"), nên KHÔNG suy ra "tín hiệu đã kết thúc" chỉ vì vắng mặt 1 ngày — chỉ báo sự kiện
    quan sát được (§29: không đoán nguyên nhân chưa có bằng chứng)."""
    if not bal_recs:
        return None
    st = bal_recs.get(ticker)
    if st:
        return f"tín hiệu hôm nay: {st}"
    return "không có tín hiệu mới hôm nay"


def park_next_rebal_estimate(asof_date_str):
    """Ước tính ngày rebal PARK kế tiếp: đầu tuần (né T7/CN) của tháng đầu quý VN (3/6/9/12)
    kế tiếp SAU `asof_date_str`. Chỉ tham khảo, KHÔNG phải lịch chính thức."""
    try:
        asof = _dt.date.fromisoformat(asof_date_str)
    except ValueError:
        return None
    quarters = (3, 6, 9, 12)
    year = asof.year
    next_q_month = next((q for q in quarters if q > asof.month), None)
    if next_q_month is None:
        next_q_month, year = 3, year + 1
    d = _dt.date(year, next_q_month, 1)
    while d.weekday() >= 5:
        d += _dt.timedelta(days=1)
    return d.isoformat(), next_q_month // 3


def classify_sleeve(ticker, journal_sleeve, park_tickers, capit_tickers):
    if ticker in journal_sleeve:
        bk = journal_sleeve[ticker]
        if bk in SLEEVE_LABEL:
            return bk
        if bk == "CORP_ACTION":  # nhãn kỹ thuật của lệnh phái sinh từ corp-action, không phải sleeve riêng
            pass
        else:
            return "BAL"
    if ticker in capit_tickers:
        return "CAPIT"
    if ticker in park_tickers:
        return "PARK"
    return "BAL"


# Lý do NGẮN in trong báo cáo khi công cụ §21 không cấp tỉ suất cho một mã — viết cho người đọc
# báo cáo (SpaceX là báo cáo gửi nhà đầu tư). Lý do THẬT, đầy đủ (bước sổ nào, sự kiện nào) đi ra
# stderr ⇒ log cron, và cổng tỉ suất in lại nó khi chạy.
RETURN_UNAVAILABLE = {
    "blocked": "chưa đối soát xong cổ tức/giá vốn với sổ công ty chứng khoán",
    "no_price": "chưa có giá đóng cửa đã xác minh của phiên",
    "no_cost": "sổ công ty chứng khoán không ghi giá vốn",
    "absent": "công cụ tỉ suất không thấy vị thế này trong sổ cuối ngày",
    "error": "công cụ tỉ suất không chạy được ở lượt này",
}


# Viết cho người đọc báo cáo (bản SpaceX gửi nhà đầu tư): không tên hệ thống nội bộ, không mã cổ
# phiếu, không "±x%" nào (cổng tỉ suất sẽ đọc nó thành tỉ suất công bố).
PRICE_BASIS_NOTE = ("ⓘ Tỉ suất từng mã tính trên giá đóng cửa của phiên, đã cộng cổ tức tiền mặt "
                    "sau thuế; cột giá trị tính trên giá do công ty chứng khoán ghi cuối ngày. Hai "
                    "giá có thể lệch nhau ở mã giao dịch trên UPCOM, nên giá trị và tỉ suất của "
                    "cùng một mã không quy đổi trực tiếp sang nhau.")


def section21_returns(account, date):
    """{mã: dòng `position_returns`} — tỉ suất §21 của từng vị thế, từ ĐÚNG hàm cổng dùng.

    Import muộn: `report_return_gate` kéo theo `dividend_adjusted_return` (đọc secrets/BQ) — các
    caller chỉ cần `broker_positions_with_cost`/`book_lot_snapshot` không phải trả giá đó. Mọi thứ
    công cụ in ra stdout bị đẩy sang stderr: stdout của file này là NỘI DUNG báo cáo."""
    with contextlib.redirect_stdout(sys.stderr):
        import report_return_gate as rrg
        return rrg.position_returns(account, date)["positions"]


def broker_basis_pct(p):
    """% lãi/lỗ của một vị thế trên CƠ SỞ của lệnh cắt lỗ tự động: `marketPrice / avg_cost − 1`,
    cùng phép tính và cùng điều kiện hợp lệ với `auto_exit_inject._bal_stop_loss_candidates`
    (thiếu/≤ 0 một trong hai ⇒ lệnh tự động KHÔNG tính ⇒ ở đây None). Chỉ dùng để đo khoảng cách
    tới ngưỡng — KHÔNG phải tỉ suất công bố (đó là số §21)."""
    avg_cost, market_price = p.get("avg_cost"), p.get("marketPrice")
    if not avg_cost or avg_cost <= 0 or not market_price or market_price <= 0:
        return None
    return (market_price / avg_cost - 1.0) * 100.0


def risk_warning(sleeve, pnl_pct):
    """(emoji, text)|None — cảnh báo gần ngưỡng xử lý cho 1 position, hoặc None nếu sleeve
    không có ngưỡng (PARK) / lỗ chưa tới RISK_WARN_DISPLAY_FLOOR_PCT.

    `pnl_pct` do NGƯỜI GỌI chọn đúng cơ sở: `broker_basis_pct` cho sleeve trong
    `AUTO_STOP_SLEEVES`, tỉ suất §21 cho sleeve còn lại. Câu của sleeve có lệnh tự động nói rõ cơ
    sở và CỐ Ý không chứa "±x%" nào: cổng tỉ suất đọc "MÃ … ±x%" là một tỉ suất công bố của mã
    đó (`PROSE_RE`, `_near_signed_pct`) và sẽ đem so với số §21."""
    threshold = STOP_LOSS_PCT_BY_SLEEVE.get(sleeve)
    if threshold is None or pnl_pct is None or pnl_pct > -RISK_WARN_DISPLAY_FLOOR_PCT:
        return None
    dd = abs(pnl_pct)
    remaining = max(threshold - dd, 0.0)
    emoji = "🔴" if dd >= RISK_WARN_RED_ZONE_PCT else "⚠️"
    if sleeve in AUTO_STOP_SLEEVES:
        return emoji, (f"{emoji} còn {remaining:.1f}pp đến ngưỡng cắt lỗ tự động (lỗ "
                       f"{threshold:.0f}% trên giá vốn sổ công ty chứng khoán; hiện lỗ {dd:.1f}%)")
    return emoji, f"{emoji} còn {remaining:.1f}pp đến ngưỡng xử lý (−{threshold:.0f}%)"


def load_nav_row(account, date):
    """Dòng nav_history {account} đúng `date` (hoặc gần nhất TRƯỚC nếu hôm nay chưa có),
    và dòng NGAY TRƯỚC nó — đọc trực tiếp `nav_history_{account}.csv` vì cần cột
    `cash`/`egg_assets` mà `nav_period_returns.load_nav_history()` không expose (nó chỉ
    trả (date, nav) cho tính TWR)."""
    path = os.path.join(EXEC_DIR, f"nav_history_{account}.csv")
    if not os.path.exists(path):
        return None, None
    rows = []
    with open(path, encoding="utf-8") as f:
        for rec in csv.DictReader(f):
            if not rec.get("date") or not rec.get("nav"):
                continue
            row = dict(rec)
            row["date"] = _dt.date.fromisoformat(rec["date"])
            row["nav"] = float(rec["nav"])
            for k in ("cash", "egg_assets", "derivative_assets"):
                row[k] = float(rec[k]) if rec.get(k) not in (None, "") else 0.0
            rows.append(row)
    rows.sort(key=lambda r: r["date"])
    if not rows:
        return None, None
    d = _dt.date.fromisoformat(date)
    on_or_before = [r for r in rows if r["date"] <= d]
    if not on_or_before:
        return None, None
    today_row = on_or_before[-1]
    prior_row = on_or_before[-2] if len(on_or_before) >= 2 else None
    return today_row, prior_row


def _cash_div_impact(vps_raw):
    """Producer (corp_action_daily) lưu value_per_share dạng CHUỖI ('1500.0') — ép float như
    nav_exdate_forecast; rỗng/không parse được ⇒ nói thẳng 'chưa rõ mức', không crash cả mục."""
    try:
        vps = float(vps_raw) if vps_raw not in (None, "") else None
    except (TypeError, ValueError):
        vps = None
    return f"{vps:,.0f}đ/cp cổ tức tiền mặt" if vps is not None else "cổ tức tiền mặt (chưa rõ mức)"


def build_output(account, date, returns_fn=None, lag_lots_fn=None, ledger_split_fn=None):
    """`returns_fn(account, date) -> {mã: dòng position_returns}`; bỏ trống = công cụ §21 thật
    (`section21_returns`). `lag_lots_fn(account, date) -> (lots, blocked, err)`; bỏ trống =
    `lag_lots_for_display` (sổ lô thật). `ledger_split_fn(account, date) -> (split, unverified, err)`;
    bỏ trống = `ledger_book_split`. Ba tham số chỉ để selfcheck chạy offline."""
    lines = []
    status = _read_json(os.path.join(WC_ROOT, "data", "golive_v23_status.json"), {}) or {}
    state_name = status.get("state_name", "?")

    today_row, _prior_row = load_nav_row(account, date)
    if today_row is None:
        return None  # không có NAV — caller in cảnh báo, không crash

    nav = today_row["nav"]
    # Cả hai phần trăm của đầu mục lấy từ MỘT nguồn — tỉ suất giá đơn vị quỹ (đã khử nạp/rút),
    # đúng hàm mà báo cáo tuần/tháng dùng. Trước 2026-10-11 "Hôm nay" là tỉ số NAV thô (nạp tiền
    # thành "lãi"), và lỗi của nguồn bị nuốt bằng `except: pass`.
    day_chg_pct = inception_pct = None
    try:
        from nav_period_returns import load_inception, load_nav_history, compute_period_returns
        result = compute_period_returns(account, _dt.date.fromisoformat(date),
                                         load_nav_history(account, EXEC_DIR), load_inception(account))
        inception_pct = result["inception"]["return_pct"]
        day_chg_pct = (result["day"]["unit_price_ratio"] - 1) * 100 if result["day"] else None
        for f in result["pending_flows"]:
            print(f"portfolio_status: dòng tiền đã khai {f['date']} {f['amount_vnd']:+,.0f} VND "
                  f"({account}) chưa nằm trong tỉ suất nào — {f['reason']}", file=sys.stderr)
    except Exception as exc:                                    # noqa: BLE001
        print(f"portfolio_status: KHÔNG tính được tỉ suất NAV ({account} {date}) — in '?' thay "
              f"cho phần trăm: {type(exc).__name__}: {exc}", file=sys.stderr)

    account_no = account_no_for(account)
    positions = broker_positions_with_cost(account_no, date) if account_no else None
    # None = KHÔNG ĐỌC ĐƯỢC vị thế (thiếu dnse_raw_{date}.jsonl / không có bản ghi positions của
    # account / account không map được số TK) — KHÁC {} = đọc được và không giữ mã nào. Trước
    # 2026-11-29 (code-quality cq-2026-11-29, :747) None bị gộp thành {} ⇒ bảng chỉ còn Trứng
    # vàng + Cash và mục corp action khẳng định "không có" mà không ai biết là chưa đọc được.
    positions_unknown = positions is None
    if positions_unknown:
        why = (f"không có bản ghi positions cho TK {account_no} ngày {date} (dnse_raw)"
               if account_no else f"không map được số tài khoản cho {account}")
        print(f"portfolio_status: KHÔNG đọc được vị thế ({account} {date}) — {why}; báo cáo ghi "
              f"rõ 'chưa đọc được vị thế', không coi là không giữ cổ phiếu", file=sys.stderr)
        positions = {}

    journal_sleeve = sleeve_map_from_journal(account)
    park_tickers, park_rebal_date = current_park_basket()
    capit_tickers = set(status.get("capit_episode_basket") or [])

    # Tỉ suất từng mã: MỘT nguồn — công cụ §21. Lỗi công cụ ⇒ không mã nào có tỉ suất (nói rõ),
    # KHÔNG tự tính thay.
    ret_rows, ret_err = {}, None
    if positions:
        try:
            ret_rows = (returns_fn or section21_returns)(account, date)
        except Exception as exc:
            ret_err = f"{type(exc).__name__}: {exc}"
            print(f"portfolio_status: công cụ tỉ suất §21 lỗi ({account} {date}) — không in tỉ suất "
                  f"mã nào: {ret_err}", file=sys.stderr)
    ret_pl = {}   # mã -> (lãi/lỗ ròng VND, tổng giá vốn THÔ) — để cộng tổng sleeve
    no_ret = {}   # mã -> khoá RETURN_UNAVAILABLE
    broker_pct = {tk: broker_basis_pct(p) for tk, p in positions.items()}   # cơ sở lệnh tự động

    sleeves = defaultdict(list)  # sleeve -> [(ticker, qty, mkt_value, pnl_pct)] — qty/giá trị = PHẦN của sổ đó
    pl_by_part = {}   # (sleeve, mã) -> (lãi/lỗ, giá vốn THÔ) của PHẦN đó = ret_pl[mã] × qty_phần/qty_mã
    split_tickers = set()   # mã nằm lẫn ≥2 sleeve — dòng chi tiết ghi thêm số cp của phần
    # Phân loại theo SỔ LÔ (không bầu chọn nhãn FILL). Chỉ đổi CÁCH XẾP mã vào sleeve: tổng giá trị
    # từng mã, NAV, tỉ suất từng mã không đổi (phần = qty_phần × cùng marketPrice).
    ledger_split, ledger_unverified, ledger_err = (ledger_split_fn or ledger_book_split)(account, date)
    if ledger_split is None:
        print(f"portfolio_status: sổ lô không dựng được ({account} {date}) — phân loại sleeve theo "
              f"nhãn FILL phổ biến nhất (cách cũ, kém chính xác với mã nằm lẫn sổ): {ledger_err}",
              file=sys.stderr)
    for tk, p in positions.items():
        mkt_value = (p["qty"] * p["marketPrice"]) if p.get("marketPrice") else None
        pnl_pct = None
        r = ret_rows.get(tk)
        if ret_err:
            no_ret[tk] = "error"
        elif r is None:
            no_ret[tk] = "absent"
        elif r.get("why"):
            no_ret[tk] = r.get("code") if r.get("code") in RETURN_UNAVAILABLE else "blocked"
            print(f"portfolio_status: {tk} ({account} {date}) không có tỉ suất §21: "
                  + " | ".join(r["why"]), file=sys.stderr)
        else:
            pnl_pct = r["pct"]
            ret_pl[tk] = (r["pl"], r["qty"] * r["raw_cost"])
        parts, fb = sleeve_parts(tk, p["qty"], ledger_split, ledger_unverified, ledger_err,
                                 journal_sleeve, park_tickers, capit_tickers)
        if fb and ledger_split is not None:
            print(f"portfolio_status: {tk} ({account} {date}) phân loại sleeve theo nhãn FILL "
                  f"(cách cũ): {fb}", file=sys.stderr)
        if len(parts) > 1:
            split_tickers.add(tk)
        for sleeve, q in parts:
            frac = q / p["qty"]
            sleeves[sleeve].append((tk, q, mkt_value * frac if mkt_value is not None else None, pnl_pct))
            if tk in ret_pl:
                pl_by_part[(sleeve, tk)] = (ret_pl[tk][0] * frac, ret_pl[tk][1] * frac)

    cash = today_row.get("cash") or 0
    egg = today_row.get("egg_assets") or 0
    deriv = today_row.get("derivative_assets") or 0
    held = set(positions.keys())

    recs_date, recs_path = latest_recs_csv()
    recs_by_book = load_recs(recs_path) if recs_path else {}
    bal_recs = recs_by_book.get("BAL", {})
    # LAG: hạn T+25 đọc SỔ LÔ (từng lô), không đọc FILL đầu tiên của journal. Chỉ dựng khi có
    # sleeve LAG (sổ lô gọi broker). DISCRETIONARY_SPECIAL vẫn đọc journal — chỉ hiển thị, không
    # lệnh tự động (xem ghi chú `disc_entry_dates`).
    lag_lots, lag_blocked, lag_err = ({}, {}, None)
    if sleeves.get("LAG"):
        try:
            lag_lots, lag_blocked, lag_err = (lag_lots_fn or lag_lots_for_display)(account, date)
        except Exception as exc:                                # noqa: BLE001
            lag_err = f"{type(exc).__name__}: {exc}"
        if lag_err:
            print(f"portfolio_status: sổ lô LAG không dựng được ({account} {date}) — không tính "
                  f"hạn T+{LAG_EXIT_SESSIONS_FIXED}: {lag_err}", file=sys.stderr)
    disc_entries = disc_entry_dates(account)

    dt_gate_line = value_radar_line = None
    try:
        sys.path.insert(0, WC_ROOT)
        from dna_report import build_dt_gate_line, build_value_radar_line
        dt_gate_line = build_dt_gate_line(html=False)
        value_radar_line = build_value_radar_line(html=False)
    except Exception:
        pass

    # ---------------- header ----------------
    # today_row là dòng KHỚP `date` HOẶC gần nhất TRƯỚC nếu hôm nay chưa có (load_nav_row, fail-
    # open có chủ đích — không crash khi daily_nav_snapshot.py chưa chạy). eod_trading_report.sh
    # gọi portfolio_status.py (khối này) TRƯỚC khi tự gọi daily_nav_snapshot.py cho mục 💰 NAV ở
    # cuối report cùng lần chạy — nên tại đây `nav_history_{account}.csv` thường CHƯA có dòng hôm
    # nay. Trước đây gán thẳng "NAV: X | Hôm nay: Y%" mà không kiểm `today_row["date"]` có khớp
    # `date` hay không ⇒ hiện NAV/% đổi của NGÀY HÔM TRƯỚC nhưng dán nhãn "hôm nay", mâu thuẫn với
    # số 💰 NAV chính xác ở cuối CÙNG report (user phát hiện 2026-09-30, ca ZaloPay: đầu báo cáo
    # 965.3M/+0.36%, cuối báo cáo 958.666.279đ/-0.68% — hai nguồn KHÁC ngày, không phải 2 số sai).
    nav_stale = today_row["date"].isoformat() != date
    hdr_day = f"{day_chg_pct:+.2f}%" if day_chg_pct is not None else "?"
    hdr_incep = f"{inception_pct:+.2f}%" if inception_pct is not None else "?"
    lines.append("─────────────────────────────────────────────────")
    lines.append(f"📋 **TÌNH TRẠNG DANH MỤC — {account} ({date})**")
    lines.append(f"Chiến lược: **V2.4** | Regime: **{state_name}** (DT5G) | "
                 f"Park target: **{status.get('etf_park_frac', 0) * 100:.0f}%** idle cash")
    if nav_stale:
        lines.append(
            f"⚠️ NAV hôm nay ({date}) CHƯA có trong nav_history_{account}.csv lúc chạy mục này — "
            f"hiện NAV gần nhất ({today_row['date'].isoformat()}): **{nav / 1e6:,.1f}M**, đổi so "
            f"với ngày trước đó **{hdr_day}** (KHÔNG PHẢI thay đổi của hôm nay). Số NAV chính thức "
            f"hôm nay xem mục 💰 NAV cuối report (daily_nav_snapshot.py, chạy sau mục này)."
        )
    else:
        lines.append(f"NAV: **{nav / 1e6:,.1f}M** | Hôm nay: **{hdr_day}** | "
                     f"Từ khi bắt đầu hoạt động: **{hdr_incep}**")
    if dt_gate_line:
        lines.append(dt_gate_line)
    if value_radar_line:
        lines.append(value_radar_line.splitlines()[0])  # chỉ dòng chính, bỏ dòng chú thích phụ
    lines.append("─────────────────────────────────────────────────")
    lines.append("")

    # ---------------- sleeve table ----------------
    lines.append("**Cơ cấu danh mục**")
    lines.append("")
    lines.append("| Sleeve | Giá trị | % NAV | Lãi/Lỗ CK | Ghi chú |")
    lines.append("|--------|--------:|------:|----------:|---------|")
    for sleeve in SLEEVE_ORDER:
        rows = sleeves.get(sleeve) or []
        if not rows:
            continue
        tot_value = sum(v for _, _, v, _ in rows if v is not None)
        # Tổng sleeve = Σ lãi/lỗ ròng ÷ Σ giá vốn THÔ của CHÍNH các số §21 từng mã. Thiếu một mã
        # thì không có tổng: một tổng tính trên phần còn lại mang nhãn cả sleeve là số sai.
        den = sum(pl_by_part[(sleeve, tk)][1] for tk, *_ in rows if (sleeve, tk) in pl_by_part)
        if den and all((sleeve, tk) in pl_by_part for tk, *_ in rows):
            pnl_txt = f"{sum(pl_by_part[(sleeve, tk)][0] for tk, *_ in rows) / den * 100:+.1f}%"
        else:
            pnl_txt = "—"
        split_in_sleeve = sorted(tk for tk, *_ in rows if tk in split_tickers)
        if split_in_sleeve and pnl_txt != "—":
            pnl_txt = "≈" + pnl_txt   # không phải số chính xác: có phần mã tách theo giá vốn bình quân toàn mã
        pct_nav = f"{tot_value / nav * 100:.1f}%" if nav else "—"
        note = SLEEVE_NOTE.get(sleeve) or ""
        if sleeve == "PARK":
            if park_rebal_date:
                next_est = park_next_rebal_estimate(date)
                note = f"Rebal gần nhất: {park_rebal_date}"
                if next_est:
                    next_date, q = next_est
                    note += f" | kế tiếp: ~{next_date} (ước tính Q{q})"
            else:
                note = "custom30V"
        if split_in_sleeve:
            note = (note + "; " if note else "") + (
                f"≈ vì {', '.join(split_in_sleeve)} nằm lẫn nhiều sổ: phần của mã tính theo giá vốn bình quân "
                "toàn mã × tỉ lệ cp, không phải giá vốn riêng từng lô")
        lines.append(f"| {SLEEVE_LABEL[sleeve]} ({len(rows)} mã) | {tot_value / 1e6:,.1f}M | "
                     f"{pct_nav} | {pnl_txt} | {note} |")
    egg_pct = f"{egg / nav * 100:.1f}%" if nav else "—"
    lines.append(f"| Trứng vàng | {egg / 1e6:,.1f}M | {egg_pct} | — | DNSE bond-like (off-book) |")
    if deriv:
        lines.append(f"| Ký quỹ phái sinh (ORB) | {deriv / 1e6:,.1f}M | "
                     f"{deriv / nav * 100:.1f}% | — | tiền ký quỹ, không mua cổ phiếu |" if nav else
                     f"| Ký quỹ phái sinh (ORB) | {deriv / 1e6:,.1f}M | — | — | tiền ký quỹ |")
    cash_pct = f"{cash / nav * 100:.1f}%" if nav else "—"
    lines.append(f"| Cash | {cash / 1e6:,.1f}M | {cash_pct} | 0% | Idle |")
    lines.append("")
    if positions_unknown:
        lines.append("⚠️ Chưa đọc được vị thế cổ phiếu từ công ty chứng khoán cho ngày này — bảng trên "
                     "KHÔNG gồm phần cổ phiếu, không có nghĩa là danh mục không giữ cổ phiếu.")
        lines.append("")
    if ledger_split is None:
        lines.append("ⓘ Chưa dựng được sổ lô nên phân nhóm sleeve ở trên theo nhãn lệnh phổ biến nhất "
                     "của từng mã; mã nằm lẫn nhiều sleeve có thể bị xếp gộp vào một nhóm. Tổng giá trị "
                     "và NAV không đổi.")
        lines.append("")

    # ---------------- per-sleeve detail ----------------
    if positions:
        # Một dòng vị thế dùng HAI giá (arch-review 53b48b76, F3): giá trị = KL × `marketPrice`
        # broker (khớp NAV và số dư công ty chứng khoán hiện cho khách), tỉ suất = giá ĐÓNG CỬA
        # (`marketPrice` không phải giá ATC — `report_return_gate.broker_positions`). Lệch đo
        # 01→09/10/2026 trên UPCOM: DRI −1,80…+1,29%, TV1 −0,52…+2,58%, SCL +1,40%; HOSE khớp.
        # Giữ hai giá (mỗi cột đúng với mục đích của nó) và nói ra, không lặng lẽ trộn.
        lines.append(PRICE_BASIS_NOTE)
        lines.append("")
    red_zone = []  # [(sleeve, ticker, % trên cơ sở của ngưỡng, remaining_pp)]
    for sleeve in SLEEVE_ORDER:
        rows = sleeves.get(sleeve) or []
        if not rows:
            continue
        rows_sorted = sorted(rows, key=lambda r: -(r[2] or 0))
        lines.append(f"**Chi tiết {SLEEVE_LABEL[sleeve]} ({len(rows)} mã)**")
        bits = []
        for tk, qty, v, pp in rows_sorted:
            v_txt = f"{v / 1e6:,.1f}M" if v is not None else "?"
            pp_txt = f", {pp:+.2f}%" if pp is not None else " (chưa có tỉ suất)"
            extra = []
            if tk in split_tickers:
                # SAU "MÃ giá_trị, ±x%" — cổng tỉ suất (`report_return_gate.POSBIT_RE`) đọc dòng vị
                # thế theo dạng đó; chèn "(…cp)" giữa mã và giá trị sẽ khiến cổng không đọc được.
                extra.append(f"phần {qty:,.0f}cp trong sổ này (mã nằm lẫn nhiều sổ; tỉ suất là của TOÀN MÃ "
                             "theo giá vốn bình quân, không phải riêng phần này)")
            if sleeve == "LAG":
                if lag_err:
                    h = f"⚠️ sổ lô LAG không dựng được — không tính được hạn T+{LAG_EXIT_SESSIONS_FIXED}"
                elif tk in lag_blocked:
                    h = f"⚠️ sổ lô chặn mã này ({lag_blocked[tk]}) — không tính được hạn T+{LAG_EXIT_SESSIONS_FIXED}"
                else:
                    h = lag_exit_hint(tk, lag_lots, date)
                if h:
                    extra.append(h)
            elif sleeve == "BAL":
                h = bal_exit_hint(tk, bal_recs)
                if h:
                    extra.append(h)
            elif sleeve == "CAPIT":
                h = capit_exit_hint(status.get("capit_sessions_held"))
                extra.append(h or "episode CAPIT không xác định số phiên đã giữ")
            elif sleeve == "DISCRETIONARY_SPECIAL":
                entry_str = disc_entries.get(tk)
                if entry_str:
                    sessions = count_trading_days(_dt.date.fromisoformat(entry_str),
                                                   _dt.date.fromisoformat(date))
                    sess_txt = f"{sessions} phiên từ {entry_str}" if sessions is not None else f"từ {entry_str}"
                else:
                    sess_txt = "ngày vào không rõ"
                extra.append(f"⚠️ {sess_txt} — chờ ý kiến PM về exit")
            # Khoảng cách tới ngưỡng: sleeve có lệnh cắt lỗ tự động đo trên cơ sở của lệnh (sổ
            # broker) — có số cả khi công cụ §21 không cấp tỉ suất; sleeve khác đo trên số §21.
            basis_pp = broker_pct[tk] if sleeve in AUTO_STOP_SLEEVES else pp
            rw = risk_warning(sleeve, basis_pp)
            if rw:
                emoji, rw_txt = rw
                extra.append(rw_txt)
                if emoji == "🔴":
                    threshold = STOP_LOSS_PCT_BY_SLEEVE[sleeve]
                    red_zone.append((sleeve, tk, basis_pp, max(threshold - abs(basis_pp), 0.0)))
            bit = f"{tk} {v_txt}{pp_txt}"
            if extra:
                bit += " — " + "; ".join(extra)
            bits.append(bit)
        lines.append("  " + " · ".join(bits))
        by_reason = defaultdict(list)
        for tk, *_ in rows_sorted:
            if tk in no_ret:
                by_reason[no_ret[tk]].append(tk)
        for code, tks in by_reason.items():
            lines.append(f"  ⓘ Chưa có tỉ suất ({', '.join(tks)}): {RETURN_UNAVAILABLE[code]} — "
                         "không công bố số chưa kiểm.")
        lines.append("")
        if sleeve == "BAL" and bal_recs:
            candidates = [tk for tk, st in sorted(bal_recs.items())
                          if st == "FULL" and tk not in held][:5]
            if candidates:
                lines.append(f"  Ứng viên BAL chờ vào: {', '.join(candidates)} "
                             f"(xem recommendations {recs_date})")
                lines.append("")

    # ---------------- corp action ----------------
    lines.append("**Corp Action — 7 ngày tới** (mã đang giữ)")
    events, ca_err = [], None
    try:
        sys.path.insert(0, _HERE)
        from nav_exdate_forecast import build_report, classify
        _lines, _snap, events = build_report(asof=date, days_ahead_max=7)
    except Exception as exc:                                    # noqa: BLE001
        # §29 (cq-2026-11-29, :1011): trước đây nuốt lỗi rồi in "Không có corp action" — báo cáo
        # (kể cả bản gửi nhà đầu tư) khẳng định không có sự kiện trong khi chưa hề tra được.
        events, ca_err = [], f"{type(exc).__name__}: {exc}"
        print(f"portfolio_status: KHÔNG tra được corp action ({account} {date}) — báo cáo ghi "
              f"'chưa kiểm được', không ghi 'không có': {ca_err}", file=sys.stderr)
    mine = [e for e in events if e.get("ticker") in held]
    if mine:
        lines.append("| Mã | Sự kiện | Ngày | Tác động dự kiến |")
        lines.append("|----|---------|------|-------------------|")
        for e in sorted(mine, key=lambda x: x["date"]):
            kind = classify(e)
            if kind == "CASH_DIV":
                impact = _cash_div_impact(e.get("value_per_share"))
            elif kind == "SHARE_EVENT":
                ratio = e.get("exercise_ratio")
                impact = f"{e.get('event_code')}, tỉ lệ {float(ratio) * 100:.2f}%" if ratio else e.get("event_code", "?")
            else:
                impact = e.get("title") or e.get("event_code", "—")
            lines.append(f"| {e['ticker']} | {e.get('event_code', '?')} | {e['date']} | {impact} |")
    elif ca_err:
        lines.append("⚠️ Chưa kiểm được corp action 7 ngày tới (lỗi tra cứu dữ liệu sự kiện) — "
                     "không có nghĩa là không có sự kiện.")
    elif positions_unknown:
        lines.append("⚠️ Chưa kiểm được corp action trên mã đang giữ: chưa đọc được danh sách vị thế.")
    else:
        lines.append("Không có corp action trong 7 ngày tới trên mã đang giữ.")
    lines.append("")

    # ---------------- flags ----------------
    flags = []
    if park_rebal_date:
        park_next = park_next_rebal_estimate(date)
        next_txt = f", kế tiếp ~{park_next[0]} (ước tính)" if park_next else ", rebal kế tiếp chưa xác định"
        flags.append(f"PARK: rổ hiện hành chốt {park_rebal_date} (chu kỳ ~quý{next_txt}).")
    if sleeves.get("LAG"):
        flags.append(f"LAG: đang giữ {len(sleeves['LAG'])} mã PEAD/earnings-drift, theo dõi cửa sổ thoát.")
    if sleeves.get("DISCRETIONARY_SPECIAL"):
        disc_bits = []
        for tk, *_ in sleeves["DISCRETIONARY_SPECIAL"]:
            entry_str = disc_entries.get(tk)
            if entry_str:
                sessions = count_trading_days(_dt.date.fromisoformat(entry_str),
                                               _dt.date.fromisoformat(date))
                disc_bits.append(f"{tk} ({sessions}p)" if sessions is not None else f"{tk} (từ {entry_str})")
            else:
                disc_bits.append(tk)
        flags.append(f"⚠️ Discretionary: {', '.join(sorted(disc_bits))} — chờ ý kiến PM về exit")
    if sleeves.get("CAPIT"):
        capit_h = capit_exit_hint(status.get("capit_sessions_held"))
        flags.append(f"CAPIT: {len(sleeves['CAPIT'])} mã đang trong episode overflow"
                     f"{' — ' + capit_h if capit_h else ''}.")
    n_lag_upcoming = status.get("n_lag_upcoming") or 0
    if n_lag_upcoming:
        flags.append(f"LAG: {n_lag_upcoming} candidate đang trong cửa sổ upcoming (chưa vào lệnh).")
    stop_blind = sorted(set(tk for sl, rows in sleeves.items()
                        if sl in STOP_LOSS_PCT_BY_SLEEVE and sl not in AUTO_STOP_SLEEVES
                        for tk, *_ in rows if tk in no_ret))
    if stop_blind:
        flags.append(f"⚠️ Chưa có tỉ suất nên KHÔNG đánh giá được khoảng cách tới ngưỡng xử lý: "
                     f"{', '.join(stop_blind)}.")
    auto_blind = sorted(tk for sl, rows in sleeves.items() if sl in AUTO_STOP_SLEEVES
                        for tk, *_ in rows if broker_pct[tk] is None)
    if auto_blind:
        flags.append(f"⚠️ Sổ công ty chứng khoán thiếu giá vốn hoặc giá nên KHÔNG đánh giá được "
                     f"khoảng cách tới ngưỡng cắt lỗ tự động: {', '.join(auto_blind)}.")
    for sleeve, tk, pp, remaining in red_zone:
        if sleeve in AUTO_STOP_SLEEVES:
            # không in "MÃ ±x%": số này đo trên sổ broker, không phải tỉ suất §21 cổng kiểm
            flags.append(f"🔴 {tk} ({SLEEVE_LABEL[sleeve]}): lỗ {abs(pp):.1f}% trên giá vốn sổ công "
                         f"ty chứng khoán, còn {remaining:.1f}pp đến ngưỡng cắt lỗ tự động — cân "
                         "nhắc xử lý sớm")
            continue
        flags.append(f"🔴 {tk} {pp:+.2f}% ({SLEEVE_LABEL[sleeve]}): còn {remaining:.1f}pp → "
                     "ngưỡng, cân nhắc xử lý sớm")
    if flags:
        lines.append("**Cờ theo dõi**")
        for f in flags:
            lines.append(f"- {f}")
        lines.append("")

    return "\n".join(lines).rstrip() + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--account", required=True, choices=["SpaceX", "ZaloPay"])
    ap.add_argument("--date", required=True, help="YYYY-MM-DD")
    ap.add_argument("--selfcheck", action="store_true")
    args = ap.parse_args()

    if args.selfcheck:
        import portfolio_status_selfcheck
        return portfolio_status_selfcheck.run()

    out = build_output(args.account, args.date)
    if out is None:
        print(f"⚠️ portfolio_status: không có NAV cho {args.account} {args.date}", file=sys.stderr)
        return 1
    sys.stdout.write(out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
