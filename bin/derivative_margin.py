#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Tài sản tiểu khoản PHÁI SINH trong NAV — một nguồn công thức cho mọi consumer NAV.

VÌ SAO (job Taylor_20261117_092943): 17/11/2026 user nộp 4.999.059đ ký quỹ phái sinh vào SpaceX
(sleeve ORB, kb/projects/orb-futures-sleeve-20261116.md §7). Tiền đó RỜI `balances.stock.totalCash`
sang `balances.derivative` ⇒ NAV cũ (cổ phiếu + totalCash − totalDebt + egg) tụt đúng bằng số ký
quỹ dù tiền vẫn là của tài khoản.

ĐÃ XÁC MINH (probe read-only 17/11 ~17:00 ICT, agents/Taylor/research/nav_deriv_20261117/probe_1700.json):
  · SpaceX: `derivative.remainSecure` = 4.999.059 = 5.000.000 chuyển vào − 941 còn ở tiền cơ sở
    (`stock.totalCash` 1.640 → 2.581, +941); usedSecure = pendingSecure = holdTaxAndFee =
    totalLoanDebt = pendingDepositWithdraw = 0; positions(marketType=DERIVATIVE) rỗng.
  ⇒ KHI KHÔNG CÓ VỊ THẾ và mọi field khác = 0: tài sản phái sinh = `remainSecure` (khớp tới đồng).

PHIÊN LIVE ĐẦU 30/11/2026 (kb/projects/orb-futures-sleeve-20261116.md §11): remain + used = tổng
nộp ở mọi lần đo ⇒ `usedSecure` NẰM NGOÀI remain. Sau khi đóng lỗ: used 1.052.437 = lỗ đóng
1.010.000 + 42.437 (phí/thuế — chưa đối chiếu sao kê); positions trả dòng `status=CLOSED,
openQuantity=0`. SUY LUẬN (chưa thấy ngày thanh toán): used lúc đó là khoản sẽ bị trừ ⇒ tài sản =
remain. Chỉ áp khi used được GIẢI THÍCH bằng lỗ đóng trong ngày + phí (trần FEE_CAP_PER_CONTRACT).

CHƯA XÁC MINH: `pendingSecure`, `holdTaxAndFee`, `totalLoanDebt`, `pendingDepositWithdraw`; đóng
LÃI (khoản lãi chờ nhận nằm ở đâu?); định giá vị thế MỞ.
⇒ FAIL-CLOSED: field chưa xác minh ≠ 0, vị thế mở / dòng không chứng minh được đã đóng, đóng lãi
trong ngày, used không giải thích được, hoặc không đọc được vị thế khi cần ⇒ trả LÝ DO từ chối;
caller KHÔNG ghi NAV (không đoán công thức cộng).
Xác minh xong field nào thì chuyển nó từ UNVERIFIED_FIELDS sang công thức, kèm bằng chứng probe.

KHÔNG dùng cho mẫu số sizing cổ phiếu (`compute_active_nav.py`) — tiền ký quỹ bị ràng buộc cho
sleeve ORB, không mua được cổ phiếu (xem docstring compute_active_nav §derivative).
"""
import json
import math
import os
import sys
from datetime import datetime, timedelta, timezone

VERIFIED_FIELD = "remainSecure"
USED_FIELD = "usedSecure"
UNVERIFIED_FIELDS = ("pendingSecure", "holdTaxAndFee", "totalLoanDebt", "pendingDepositWithdraw")
CONTRACT_MULTIPLIER = 100_000          # VN30F: đồng/điểm
FEE_CAP_PER_CONTRACT = 100_000         # trần phí+thuế 1 vòng/HĐ; đo 30/11: 42.437đ
ORB_FEE_ROUNDTRIP_EST = 42_437         # phí+thuế 1 vòng/HĐ: đo MỘT lần 30/11, chưa đối chiếu sao kê
ICT = timezone(timedelta(hours=7))


def _num(block, key):
    v = block.get(key)
    if v is None:
        return 0.0
    try:
        f = float(v)
    except (TypeError, ValueError):
        raise ValueError(f"derivative.{key}={v!r} không phải số")
    if not math.isfinite(f):
        raise ValueError(f"derivative.{key}={v!r} không hữu hạn")
    return f


def _is_closed(row):
    """Chỉ True khi dòng CHỨNG MINH được đã đóng (status CLOSED và openQuantity == 0)."""
    try:
        return str(row["status"]).upper() == "CLOSED" and float(row["openQuantity"]) == 0
    except (KeyError, TypeError, ValueError):
        return False


def _closed_today(row, today):
    """Dòng đóng thuộc ngày `today` (ICT)? Thiếu/hỏng modifiedDate ⇒ coi là hôm nay (không bỏ qua)."""
    try:
        t = datetime.fromisoformat(str(row["modifiedDate"])[:19]).replace(tzinfo=timezone.utc)
    except (KeyError, ValueError):
        return True
    return t.astimezone(ICT).date() >= today


def _realized(rows):
    """→ (lãi/lỗ gộp VND, số HĐ đã đóng) của các dòng đã đóng. ValueError nếu không tính được."""
    pnl, qty = 0.0, 0.0
    for p in rows:
        sign = {"NB": 1, "NS": -1}.get(p.get("side"))      # NB đã thấy (long); NS giả định = short
        try:
            q, cost, close = (float(p[k]) for k in
                              ("closedQuantity", "costPrice", "averageClosePrice"))
            overnight = float(p.get("overNightQuantity") or 0)
        except (KeyError, TypeError, ValueError):
            raise ValueError(f"dòng đã đóng thiếu/hỏng giá hoặc khối lượng: {p!r}")
        if sign is None or overnight != 0 or not all(map(math.isfinite, (q, cost, close))) \
                or min(q, cost, close) <= 0:
            raise ValueError(f"dòng đã đóng không tính được lãi/lỗ trong ngày: {p!r}")
        pnl += sign * (close - cost) * q * CONTRACT_MULTIPLIER
        qty += q
    return pnl, qty


def _ict_naive(utc_text):
    """'2026-11-30T07:29:03.29Z' (UTC) → datetime ICT không tz. ValueError nếu hỏng."""
    t = datetime.fromisoformat(str(utc_text)[:19]).replace(tzinfo=timezone.utc)
    return t.astimezone(ICT).replace(tzinfo=None)


def _balance_after_close(rows, balance_ts):
    """Lý do từ chối nếu balance KHÔNG chứng minh được là chụp SAU mọi lần đóng; None nếu ổn."""
    try:
        bal = datetime.fromisoformat(str(balance_ts)[:19])      # dnse_raw ghi giờ ICT
        closed = max(_ict_naive(p["modifiedDate"]) for p in rows)
    except (KeyError, ValueError):
        return f"không so được giờ balance ({balance_ts!r}) với giờ đóng vị thế"
    if bal <= closed:
        return (f"bản balance ({bal.isoformat()}) CŨ HƠN lần đóng vị thế ({closed.isoformat()} ICT)"
                f" — remainSecure chưa trừ lỗ/phí; lấy balance mới hơn")
    return None


def orb_raw_evidence(balance_ts, account_no, orb_dir=None):
    """Bằng chứng ORB của ngày balance cho đường KHÔNG đọc được vị thế live (backfill/reconcile).

    → (có_đặt_lệnh, positions|None). positions = bản chụp cuối SAU lệnh cuối trong
    data/orb_futures/orb_futures_raw_<ngày>.jsonl. Chỉ thấy lệnh của bot ORB, không thấy lệnh tay.
    """
    if orb_dir is None:
        import wc_paths
        orb_dir = os.path.join(wc_paths.find_wc_root(os.path.abspath(__file__)), "data", "orb_futures")
    path = os.path.join(orb_dir, f"orb_futures_raw_{str(balance_ts)[:10]}.jsonl")
    if not os.path.exists(path):
        return False, None
    traded, pos = False, None
    with open(path, encoding="utf-8") as f:
        for line in f:
            try:
                rec = json.loads(line)
            except ValueError:
                traded, pos = True, None        # dòng hỏng có thể là lệnh ⇒ bỏ bản chụp trước nó
                continue
            if str(rec.get("account_no")) != str(account_no) or rec.get("mode") != "LIVE":
                continue
            if rec.get("kind") == "place_order":
                traded, pos = True, None
            elif isinstance((rec.get("payload") or {}).get("positions"), list):
                pos = rec["payload"]["positions"]
    return traded, pos


def raw_gate(payload, balance_ts, account_no, orb_dir=None):
    """Cổng backfill --from-raw và reconcile: ngày ORB có lệnh ⇒ BẮT BUỘC có bản chụp vị thế."""
    if not (payload or {}).get("derivative"):
        return 0.0, None
    traded, pos = orb_raw_evidence(balance_ts, account_no, orb_dir)
    return derivative_assets(payload, pos if traded else None, positions_required=traded,
                             balance_ts=balance_ts)


def orb_realized(account_no, snap0, snap1, orb_dir):
    """Lãi/lỗ ĐÃ CHỐT của lệnh bot ORB khớp trong (snap0, snap1] — datetime ICT không tz.

    → None nếu không có lệnh khớp LIVE; ngược lại {"flat", "pnl_gross", "contracts", "fee_est"}.
    flat=False (mua ≠ bán, lệnh khớp không biết chiều/giá, hoặc có dòng raw không đọc được)
    ⇒ pnl/fee = None, caller KHÔNG cộng.
    Nguồn: data/orb_futures/orb_futures_raw_<ngày>.jsonl — không thấy lệnh tay. Phí là ƯỚC TÍNH.
    """
    sides, fills, unreadable = {}, {}, False
    day = snap0.date()
    while day <= snap1.date():
        path = os.path.join(orb_dir, f"orb_futures_raw_{day.isoformat()}.jsonl")
        day += timedelta(days=1)
        if not os.path.exists(path):
            continue
        with open(path, encoding="utf-8", errors="replace") as f:
            for line in f:
                try:
                    rec = json.loads(line)
                    if str(rec.get("account_no")) != str(account_no) or rec.get("mode") != "LIVE":
                        continue
                    p = rec.get("payload") or {}
                    date = str(rec.get("ts"))[:10]
                    if rec.get("kind") == "place_order":
                        sides[date, str((p.get("resp") or {}).get("id"))] = p.get("side")
                    elif rec.get("kind") == "order_detail" and float(p.get("filled") or 0) > 0:
                        # `filled`/`avg` LUỸ KẾ ⇒ giữ bản cuối mỗi lệnh, mốc = lần đầu thấy khớp.
                        key = date, str(p.get("oid"))
                        ts = (fills[key][2] if key in fills
                              else datetime.fromisoformat(str(rec["ts"])[:19]))
                        # Bot ghi avg=null khi broker không trả giá khớp ⇒ 0 = chưa biết giá.
                        fills[key] = float(p["filled"]), float(p.get("avg") or 0), ts
                except (ValueError, TypeError, AttributeError, KeyError):
                    unreadable = True       # không biết dòng đó là gì ⇒ không dám chốt lãi/lỗ
    unknown = {"flat": False, "pnl_gross": None, "contracts": None, "fee_est": None}
    if unreadable:
        return unknown
    inside = [(sides.get(k), q, px) for k, (q, px, ts) in fills.items() if snap0 < ts <= snap1]
    if not inside:
        return None
    buy = sum(q for s, q, _ in inside if s == "buy")
    sell = sum(q for s, q, _ in inside if s == "sell")
    if buy != sell or any(s not in ("buy", "sell") or px <= 0 for s, _, px in inside):
        return unknown
    pnl = sum((px if s == "sell" else -px) * q for s, q, px in inside) * CONTRACT_MULTIPLIER
    return {"flat": True, "pnl_gross": round(pnl), "contracts": sell,
            "fee_est": round(sell * ORB_FEE_ROUNDTRIP_EST)}


def derivative_assets(payload, positions=None, positions_required=True, balance_ts=None):
    """→ (VND, None) nếu tin được; (None, lý_do) nếu phải chặn ghi NAV.

    `payload`: payload bản ghi `balances` (dict có `stock`/`derivative`/`egg`).
    `positions`: list vị thế DERIVATIVE đọc từ broker; None = KHÔNG đọc được/không có.
    `positions_required`: True (đường live) ⇒ đang có ký quỹ mà positions=None là chặn.
      False chỉ dùng cho backfill `--from-raw` (dòng đó đã gắn nav_is_estimate=True) và reconcile
      lịch sử — khi đó dựa vào usedSecure==0 (có vị thế thì used > 0, đo 30/11). used ≠ 0 mà
      không có positions ⇒ LUÔN chặn.
    `balance_ts`: giờ ICT của bản balance. Ngày của nó dùng để lọc dòng đã đóng; có dòng đóng
      trong ngày thì balance phải MỚI HƠN lần đóng, thiếu balance_ts ⇒ chặn.
    Block `derivative` vắng (raw cũ) ⇒ (0, None): đúng hành vi trước khi có sleeve.
    """
    block = (payload or {}).get("derivative")
    if not block:
        return 0.0, None
    if not isinstance(block, dict):
        return None, f"block derivative không phải object: {block!r}"
    try:
        remain = _num(block, VERIFIED_FIELD)
        used = _num(block, USED_FIELD)
        nonzero = {k: _num(block, k) for k in UNVERIFIED_FIELDS if _num(block, k) != 0}
    except ValueError as e:
        return None, str(e)
    if nonzero:
        return None, ("block derivative có field CHƯA XÁC MINH ý nghĩa ≠ 0: "
                      + ", ".join(f"{k}={v:,.0f}" for k, v in nonzero.items())
                      + f" (remainSecure={remain:,.0f}) — không đoán công thức cộng; probe "
                        "balances+positions DERIVATIVE rồi cập nhật derivative_margin.py")
    if remain < 0:
        return None, f"derivative.remainSecure âm ({remain:,.0f})"
    if used < 0:
        return None, f"derivative.usedSecure âm ({used:,.0f})"
    open_rows = [p for p in positions or [] if not _is_closed(p)]
    if open_rows:
        return None, (f"có {len(open_rows)} vị thế phái sinh MỞ nhưng chưa có field lãi/lỗ chưa "
                      f"thực hiện đã xác minh — không định giá được NAV phái sinh")
    if positions is None and remain > 0 and positions_required:
        return None, (f"đang có ký quỹ phái sinh {remain:,.0f}đ nhưng KHÔNG đọc được vị thế "
                      f"DERIVATIVE — không chứng minh được tài khoản phái sinh đang phẳng")
    try:
        day = (datetime.fromisoformat(str(balance_ts)[:19]).date() if balance_ts
               else datetime.now(ICT).date())
        rows = [p for p in positions or [] if _closed_today(p, day)]
        pnl, qty = _realized(rows)
        wins = sum(_realized([p])[0] > 0 for p in rows)
    except ValueError as e:
        return None, str(e)
    if rows:
        stale = _balance_after_close(rows, balance_ts)
        if stale:
            return None, stale
    if wins:
        return None, (f"có {wins} lệnh đóng LÃI trong ngày — CHƯA XÁC MINH khoản lãi chờ nhận nằm "
                      f"ở đâu (remainSecure={remain:,.0f}, usedSecure={used:,.0f})")
    if used != 0 and not (qty > 0 and -pnl <= used <= -pnl + qty * FEE_CAP_PER_CONTRACT):
        return None, (f"usedSecure={used:,.0f} không giải thích được bằng lỗ đóng trong ngày "
                      f"{abs(pnl):,.0f}đ + phí ({qty:g} HĐ) — CHƯA XÁC MINH (remainSecure={remain:,.0f})")
    return remain, None


def read_derivative_positions(client, account_no):
    """Vị thế DERIVATIVE từ DNSE (read-only). → list, hoặc None nếu lỗi (caller fail-closed)."""
    try:
        r = client.positions(account_no, market_type="DERIVATIVE")
    except Exception as e:
        # §29: caller chỉ nhận None (fail-closed) — in lý do thật ra stderr để dấu vết không mất.
        print(f"[derivative_margin] read_derivative_positions lỗi: {type(e).__name__}: {e}",
              file=sys.stderr)
        return None
    if isinstance(r, dict) and isinstance(r.get("positions"), list):
        return r["positions"]
    return None


def live_gate(payload, read_positions, from_raw, balance_ts=None, account_no=None, orb_dir=None):
    """Cổng đường LIVE (daily_nav_snapshot): → (VND, None) hoặc (None, lý_do) ⇒ caller rc=2.

    `read_positions`: callable không đối số → list/None (chỉ gọi khi KHÔNG from_raw và block
    derivative có field ≠ 0). from_raw (backfill) ⇒ không đọc vị thế live, đi qua `raw_gate`.
    """
    if from_raw:
        return raw_gate(payload, balance_ts, account_no, orb_dir)
    pos = None
    block = (payload or {}).get("derivative") or {}
    if any(
            block.get(k) for k in (VERIFIED_FIELD, USED_FIELD) + UNVERIFIED_FIELDS):
        pos = read_positions()
    return derivative_assets(payload, pos, balance_ts=balance_ts)
