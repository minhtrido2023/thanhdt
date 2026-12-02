#!/usr/bin/env python3
"""dd_price_zone_watch.py — mỗi tối: mã DD đang ở đâu so với vùng giá hợp lý trong sổ DD.

User yêu cầu 2026-11-01 22:39 ICT: "Mã nào cuối ngày nằm dưới vùng của mức giá hợp lý 15% thì note vào
trong quá trình tạo plan buổi tối mỗi ngày để tôi biết có nên đưa vào plan không".

User chốt 2026-11-02 23:01 ICT (quy tắc 4, kb/projects/dd-flag-rules-20261102.md): mã có DD mà giá ≤ tâm×(1−15%)
ĐƯỢC XÉT làm ỨNG VIÊN sleeve discretionary (user duyệt từng lần, KHÔNG tự mua). Khối đổi nhãn "ghi chú" →
"ỨNG VIÊN"; danh sách ứng viên xuất ra file máy đọc `data/dd_zone_candidates_latest.json` (schema
CAND_SCHEMA) cho phễu discretionary + bản tin 08:00. Ứng viên GIỮ cờ dưới dạng CẢNH BÁO (BANNED/forensic/
excluded/cờ DD) — không loại (discretionary là ngoại lệ của luật "mã có cờ ⇒ loại"). LOẠI khỏi ứng viên:
mã đang giữ (DNSE positions) và mã user đã chốt không giữ (USER_NO_HOLD, tới khi có DD mới hơn).

KHÔNG đặt lệnh, KHÔNG ghi plan, KHÔNG gọi bot/Notifier. DNSE chỉ-đọc qua
`intraday_price_watch.LiveMarket` (ReadOnlyDNSE: ohlc 1D + positions). Giá cùng ngày KHÔNG lấy từ BQ
(BQ sync 23:45 ICT); BQ chỉ dùng để phát hiện BCTC quý mới hơn DD (dữ liệu lịch sử, trễ ≤1 ngày).

Sổ: `kb/dd_price_zones.json` (append-only; bản dd_date mới nhất của mã thắng; selfcheck số↔nguồn:
`bin/dd_price_zones_selfcheck.py`).

Ngưỡng (MỘT hằng số THRESHOLD_PCT, đổi ở đầu file): VÀO cảnh báo khi giá ≤ tâm × (1 − 15%);
hysteresis: đang bật thì chỉ TẮT khi giá hồi lên > tâm × (1 − 10%). Trạng thái lưu theo (mã, dd_date):
DD mới ⇒ trạng thái trễ làm lại từ đầu.

Dùng:
  dd_price_zone_watch.py run [--asof YYYY-MM-DD  (mặc định: phiên GD đã đóng gần nhất ≤ hôm nay, ICT)] [--report-block] [--no-bq] [--no-positions]
                             [--price-csv F] [--no-state] [--out-dir D]
  --report-block : in khối ngắn cho báo cáo plan (stdout), bảng đầy đủ ghi file <out-dir>/<asof>.md
  --price-csv    : nguồn giá thay DNSE (ticker,date,close[,adv20_vnd]) — chỉ cho ngày quá khứ/khẩn cấp,
                   nguồn được ghi rõ trong khối.
rc: 0 = OK (kể cả có mã lỗi giá — ghi trong khối) · 1 = lỗi đọc sổ/không dựng được khối.
"""
import argparse
import csv
import datetime as dt
import json
import math
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
MIKE = os.path.dirname(HERE)
WC = "/home/trido/thanhdt/WorkingClaude"
sys.path.insert(0, WC)
sys.path.insert(0, HERE)

_ICT = ZoneInfo("Asia/Ho_Chi_Minh")
THRESHOLD_PCT = 15          # VÀO cảnh báo: giá ≤ tâm × (1 − 15%)  — hằng số DUY NHẤT của ngưỡng
RELEASE_PCT = 10            # hysteresis: chỉ TẮT khi giá > cơ sở × (1 − 10%)
DD_ALERT_BASIS = "center"   # cơ sở ngưỡng: "center" (tâm) | "zone_low" (đáy vùng) — hằng số DUY NHẤT, user chọn
PRICE_RATIO_OK = (0.3, 3.0)  # close/price_ref ngoài khoảng này ⇒ nghi sai đơn vị, không báo động
CENTER_KINDS = ("expected_weighted", "base_scenario", "blend", "median", "zone_midpoint", "point")
KEEP_MD_DAYS = 60           # retention data/dd_price_zone/*.md
DD_FLAG_WORKERS = 8         # trần luồng song song của dd_flag_map (mỗi luồng ~1 truy vấn BQ)
CLOSE_READY = dt.time(15, 5)  # trước giờ này bar 1D của hôm nay chưa phải giá đóng cửa
LEDGER = os.path.join(MIKE, "kb", "dd_price_zones.json")
STATE = os.environ.get("DDZ_STATE") or os.path.join(WC, "data", "dd_price_zone_watch_state.json")
OUT_DIR = os.path.join(WC, "data", "dd_price_zone")
NOTE = ("ỨNG VIÊN sleeve discretionary — xét, user duyệt từng lần, KHÔNG tự mua; "
        "không phải tín hiệu mua; không tự đưa vào plan.")
CAND_SCHEMA = "dd_zone_candidates/v1"
CAND_JSON = os.environ.get("DDZ_CANDIDATES") or os.path.join(WC, "data", "dd_zone_candidates_latest.json")
# Mã user ĐÃ CHỐT không giữ — không đưa lại làm ứng viên CHO TỚI KHI có DD mới hơn ngày quyết định
# (dd_date > ngày chốt). Hằng số trong code (có version control), cùng khuôn LAG_USER_EXCLUDED.
USER_NO_HOLD = {
    "TV1": ("2026-11-02", "user chốt 02/11: chưa có biên an toàn, không giữ"),
    "DRI": ("2026-11-02", "user chốt 02/11: giá cao hơn giá hợp lý nhiều, bán hết"),
}
ST_IN, ST_BELOW, ST_ABOVE = "TRONG vùng", "DƯỚI vùng", "TRÊN vùng"
ST_ALERT = f"DƯỚI {'TÂM' if DD_ALERT_BASIS == 'center' else 'ĐÁY VÙNG'} ≥{THRESHOLD_PCT}% (NGƯỠNG CẢNH BÁO)"
ST_FRAME = "CẦN DD/ĐIỀU CHỈNH TÂM (sự kiện quyền sau DD)"
BASIS_VN = {"center": "tâm", "zone_low": "đáy vùng"}

# --- A7 (22/11): phân BẬC hiển thị — CHỈ NHÃN, không lọc/xếp hạng/đổi ngưỡng/payload. Mã có cờ KHÔNG bị ẩn (user 03/11).
TIER1_EXIT_SESSIONS = 3          # Bậc 1 cần thoát ≤3 phiên ở tỷ lệ tham gia 10% ADV (luật user 03/11)
POS_NAV_VND = 1.55e9             # GIẢ ĐỊNH: NAV account nhỏ nhất ~1,55 tỷ (số KB, chưa đọc nav_history)
POS_PCT = 0.03                   # GIẢ ĐỊNH: khối lượng vị thế = 3% NAV (chuẩn V8 2–4% NAV; ≈46,5 triệu)
SECTOR_CAP_PCT = 0.09            # Cảnh báo tập trung ngành hẹp ICB4 khi tổng vị thế đang giữ + ứng viên ≥ 9% NAV (dải 8–10%)
# Tỷ lệ tham gia lấy từ trading_bot.due_diligence.ORDER_ADV_WARN (=0,10) lúc chạy; ADV = due_diligence.adv_vnd
# (trung vị 3 tháng × giá thô) — KHÔNG viết lại công thức ADV ở đây.
# Ngành: sổ DD chưa có trường ngành ⇒ bảng ánh xạ tường minh = ICB_Code (bq_cache/ticker) tại 2026-11-20, đo bằng
# due_diligence._icb_code. Nhóm ĐÁ: NNC–MVC–VLB (cùng ICB 2353; SCL cùng mã ICB nhưng không thuộc nhóm đá của user).
# Mã không có trong bảng ⇒ "?".
SECTOR_ICB = {
    "BSR": "0533", "CST": "1771", "CSV": "1357", "DBC": "3573", "DCM": "1357", "DDV": "1357", "DGC": "1357",
    "DRI": "1353", "FPT": "9537", "GAS": "7573", "HHS": "3353", "HPG": "1757", "LLM": "2757", "MBB": "8355",
    "MSB": "8355", "MVC": "2353", "NNC": "2353", "NT2": "7535", "PAT": "1357", "PNJ": "3767", "POW": "7535",
    "PVP": "2779", "PVT": "2773", "QTP": "7535", "SAS": "5379", "SCL": "2353", "SIP": "8633", "SZL": "8633",
    "TCH": "8633", "TTA": "7535", "TV1": "2791", "TV2": "2791", "VCB": "8355", "VCP": "7535", "VGS": "1757",
    "VLB": "2353",
}
STONE_GROUP = {"NNC", "MVC", "VLB"}
_DYNAMIC_ICB_CACHE = {}


def _dynamic_icb():
    """Lazy-load {TICKER: ICB4} từ ticker_1m.parquet cục bộ (offline, cache theo đường dẫn; lỗi trả {})."""
    p = os.environ.get("DDZ_ICB_PARQUET") or os.path.join(WC, "data", "bq_cache", "ticker_1m.parquet")
    if p in _DYNAMIC_ICB_CACHE:
        return _DYNAMIC_ICB_CACHE[p]
    out = {}
    try:
        import pyarrow.parquet as pq
        tbl = pq.read_table(p, columns=["ticker", "ICB_Code"])
        for t, c in zip(tbl["ticker"].to_pylist(), tbl["ICB_Code"].to_pylist()):
            if not t or c is None:
                continue
            try:
                cf = float(c)
            except (TypeError, ValueError):
                continue
            if math.isfinite(cf) and cf > 0:
                out[str(t).strip().upper()] = f"{int(round(cf)):04d}"
    except Exception:  # noqa: BLE001 — fallback an toàn về SECTOR_ICB / '?'
        out = {}
    _DYNAMIC_ICB_CACHE[p] = out
    return out


def sector_of(t):
    """'ICB2353·đá' (nhóm NNC–MVC–VLB) | 'ICB1357' | '?'."""
    tu = t.upper()
    c = SECTOR_ICB.get(tu) or _dynamic_icb().get(tu)
    if not c:
        return "?"
    return f"ICB{c}·đá" if t.upper() in STONE_GROUP else f"ICB{c}"


def _num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool) and v > 0


def adj_center_ok(e):
    """Tâm kỳ vọng điều chỉnh HỢP LỆ (E17, user 24/11): center (tâm base) ∧ center_adj ∧ center_adj_low đều số dương
    ∧ có center_adj_basis + center_adj_md5 ∧ skeptic_final ∈ whitelist (khớp validator sổ). Khớp md5 file basis kiểm LÚC ĐỌC
    ở evaluate() (adj_basis_problem) — lệch/mất ⇒ evaluate bỏ các trường center_adj* khỏi entry ⇒ hàm này trả False."""
    return (_num(e.get("center")) and _num(e.get("center_adj")) and _num(e.get("center_adj_low"))
            and bool(e.get("center_adj_basis")) and bool(e.get("center_adj_md5"))
            and e.get("skeptic_final") in ("CONFIRMED", "FIXED_UNVERIFIED", "REFUTED_OPEN"))


def adj_basis_problem(e, root=None):
    """None nếu entry không khai center_adj* hoặc md5 file center_adj_basis còn khớp; ngược lại lý do (mất file/md5 lệch/đường dẫn thoát root)."""
    if not any(k.startswith("center_adj") for k in e):
        return None
    import hashlib
    base = os.path.realpath(root or MIKE)
    f = os.path.realpath(os.path.join(base, str(e.get("center_adj_basis") or "")))
    if not str(e.get("center_adj_basis") or "") or not (f == base or f.startswith(base + os.sep)):
        return "center_adj_basis thiếu/ngoài root"
    try:
        got = hashlib.md5(open(f, "rb").read()).hexdigest()
    except OSError as x:
        return f"không đọc được center_adj_basis ({x.__class__.__name__})"
    if got != e.get("center_adj_md5"):
        return f"md5 center_adj_basis lệch ({got[:8]}≠{str(e.get('center_adj_md5'))[:8]})"
    return None


def zone_low_eff(e):
    """Đáy vùng DÙNG CHO BẬC 1 = min(zone_low, zone_low×center_adj/center, center_adj_low) khi tâm điều chỉnh hợp lệ — mặc định CHỈ SIẾT
    (phương án A): tâm điều chỉnh cao hơn tâm base KHÔNG nới đáy, TRỪ KHI center_adj_tier_a_up=True (chỉ mục Bậc A đã xác minh)
    — khi đó cho phép dịch hai chiều nhưng không vượt zone_high và center_adj_low. Không hợp lệ ⇒ zone_low."""
    lo = e.get("zone_low")
    if lo is None or not adj_center_ok(e):
        return lo
    if e.get("center_adj_tier_a_up") is True and e["center_adj"] > e["center"]:
        scaled = lo * e["center_adj"] / e["center"]
        hi = e.get("zone_high")
        if _num(hi):
            scaled = min(scaled, hi)
        adj_lo = e["center_adj_low"]
        if adj_lo >= lo:
            scaled = min(scaled, adj_lo)
        return max(lo, scaled)
    return min(lo, lo * e["center_adj"] / e["center"], e["center_adj_low"])


def tier_of(row, dd_flag, adv, pos_vnd, part, max_sessions=TIER1_EXIT_SESSIONS):
    """→ (1|2, [lý do thiếu]). Bậc 1 = giá < zone_low_eff ∧ (skeptic_final==CONFIRMED ∨ có tâm kỳ vọng điều chỉnh hợp lệ — E17)
    ∧ không cờ ∧ thoát ≤max_sessions phiên (pos_vnd / (part×adv)). Thiếu dữ liệu ⇒ Bậc 2 kèm lý do (không im lặng Bậc 1).
    dd_flag = (status,codes,why)|None; adv = (adv_vnd|None, err|None)|None."""
    e, why = row["entry"], []
    lo, c = zone_low_eff(e), row.get("close")
    if c is None or lo is None or not c < lo:
        why.append("giá chưa dưới đáy vùng")
    sk = e.get("skeptic_final")
    if sk != "CONFIRMED" and not adj_center_ok(e):
        why.append(f"skeptic {sk or '?'}")
        why.append("chưa có tâm kỳ vọng điều chỉnh (E17)" if not row.get("adj_note")
                   else f"tâm điều chỉnh bị bỏ: {row['adj_note']}")
    if e.get("audited_fy_missing") is True:   # D5 (user 22/11): thiếu BCTC kiểm toán năm gần nhất ⇒ không vào Bậc 1
        why.append("thiếu BCTC kiểm toán năm gần nhất (D5)")
    fl = [f for f in row.get("flags", []) if not f.startswith("đang giữ")]
    if fl:
        why.append("cờ: " + "; ".join(fl))
    if dd_flag is None:
        why.append("cờ DD chưa kiểm")
    elif dd_flag[0] == "FLAGGED":
        why.append("cờ DD " + ", ".join(dd_flag[1]))
    elif dd_flag[0] != "CLEAN":
        why.append("cờ DD không kết luận")
    if row.get("frame_notes"):
        why.append("sự kiện quyền sau DD (hệ giá lệch)")
    a = adv[0] if adv else None
    if not a or not part:
        why.append("thanh khoản không đo được" + (f" ({adv[1]})" if adv and adv[1] else ""))
    else:
        n = pos_vnd / (part * a)
        if n > max_sessions + 1e-9:        # dung sai float: đúng 3,0 phiên vẫn qua
            why.append(f"thoát {n:.1f} phiên >{max_sessions} (ADV3M {a / 1e9:.2f} tỷ)")
    return (2 if why else 1), why


def apply_tiers(rows, cands, dd_flags, advs, pos_vnd, part):
    """Gắn row['tier'], row['tier_why'] cho dòng đang in ở mục ỨNG VIÊN hoặc 'Dưới đáy vùng'. Không đổi gì khác."""
    cset = {c["ticker"] for c in cands}
    for r in rows:
        r["tier"] = r["tier_why"] = None
        if r["ticker"] in cset or (not r.get("alert") and r.get("zone_status") == ST_BELOW):
            r["tier"], r["tier_why"] = tier_of(r, (dd_flags or {}).get(r["ticker"]), (advs or {}).get(r["ticker"]),
                                               pos_vnd, part)


def _tier_txt(r):
    t = r.get("tier")
    if t is None:
        return ""
    return "BẬC 1" if t == 1 else "BẬC 2 (thiếu: " + "; ".join(r["tier_why"]) + ")"


# ------------------------------------------------------------------ logic thuần (selfcheck)
def latest_entries(ledger, asof=None):
    """{ticker: entry} — bản (dd_date, rev) cao nhất thắng; rev mặc định 1 (đính chính append-only:
    entry mới cùng (mã, dd_date) có rev cao hơn + supersedes). asof ⇒ bỏ DD có dd_date > asof
    (chạy asof quá khứ không dùng DD tương lai). Bằng nhau hoàn toàn thì entry ghi sau thắng."""
    out = {}
    lim = asof.isoformat() if asof is not None else None
    for e in ledger["entries"]:
        if lim is not None and e["dd_date"] > lim:
            continue
        t = e["ticker"].upper()
        k = (e["dd_date"], int(e.get("rev", 1)))
        if t not in out or k >= (out[t]["dd_date"], int(out[t].get("rev", 1))):
            out[t] = e
    return out


def lock_mismatch(entry, root=None):
    """Khoá giả định (user chốt B, 2026-11-08): entry có `assumptions_md5` mà md5 file nguồn hiện tại lệch
    ⇒ trả lý do (None nếu khớp / không khai khoá). Lệch = nguồn DD bị sửa sau khi ghi sổ ⇒ cần rev mới."""
    want = entry.get("assumptions_md5")
    if not want:
        return None
    import hashlib
    f = os.path.join(root or MIKE, entry.get("assumptions_file") or entry["source_file"])
    try:
        got = hashlib.md5(open(f, "rb").read()).hexdigest()
    except OSError as x:
        return f"không đọc được nguồn khoá giả định ({x.__class__.__name__}) ⇒ cần DD/ghi lại"
    if got != want:
        return f"md5 nguồn DD lệch khoá giả định ({got[:8]}≠{want[:8]}) ⇒ nguồn bị sửa sau khi ghi sổ, cần rev mới"
    return None


def alert_base(entry, basis=None):
    """Giá cơ sở của ngưỡng theo DD_ALERT_BASIS (None nếu sổ không có)."""
    return entry.get(basis or DD_ALERT_BASIS)


def _q_key(q):
    """'2026Q3' → (2026, 3); hỏng ⇒ None."""
    try:
        y, n = str(q).upper().split("Q")
        return int(y), int(n)
    except (ValueError, AttributeError):
        return None


def expiry_of(entry, asof, newer_releases):
    """→ (expired: bool, lý do). newer_releases = {ticker: [(quarter, release_date)]} đọc PIT;
    None = không kiểm được ⇒ chỉ dùng expires_on lưu trong sổ."""
    t = entry["ticker"].upper()
    base = _q_key(entry.get("bctc_quarter"))
    if newer_releases is not None and base is not None:
        for q, rd in newer_releases.get(t, []):
            k = _q_key(q)
            if k is not None and k > base and rd is not None and rd <= asof:
                return True, f"BCTC {q} đã công bố {rd:%d/%m/%Y} (mới hơn DD {entry['bctc_quarter']}) ⇒ cần DD lại"
    exp = dt.date.fromisoformat(entry["expires_on"])
    if asof >= exp:
        return True, f"quá hạn DD ({exp:%d/%m/%Y}) ⇒ cần DD lại"
    return False, ""


def classify(price, entry, prev_alert, thr=THRESHOLD_PCT, rel=RELEASE_PCT, basis=None):
    """→ dict(zone_status, alert, new_alert, pct_center, pct_low). So sánh bằng số nguyên (×100)
    để biên −15,0% đúng tuyệt đối, không lệch vì float."""
    low, c, high = entry.get("zone_low"), entry.get("center"), entry.get("zone_high")
    p = int(round(price))
    if low is not None and p < low:
        zs = ST_BELOW
    elif high is not None and p > high:
        zs = ST_ABOVE
    elif low is not None and high is not None:
        zs = ST_IN
    else:
        zs = "— (sổ không có vùng)"
    alert = False
    b = alert_base(entry, basis)
    if b is not None:
        if prev_alert:
            alert = p * 100 <= b * (100 - rel)          # giữ tới khi hồi > −10%
        else:
            alert = p * 100 <= b * (100 - thr)          # vào ở ≤ −15%
    return {"zone_status": zs, "alert": alert, "new_alert": alert and not prev_alert,
            "hold_band": alert and prev_alert and p * 100 > b * (100 - thr),
            "pct_center": (p / c - 1) * 100 if c else None,
            "pct_low": (p / low - 1) * 100 if low else None}


def prev_state(state, ticker, dd_date, asof, basis=None):
    """Trạng thái cảnh báo của PHIÊN TRƯỚC asof (cùng dd_date). Không có ⇒ False."""
    days = sorted(d for d in (state.get("days") or {}) if d < asof.isoformat())
    for d in reversed(days):
        rec = state["days"][d].get(ticker)
        if rec is not None:
            same = rec.get("dd_date") == dd_date and rec.get("basis", "center") == (basis or DD_ALERT_BASIS)
            return bool(rec.get("alert")) if same else False
    return False


def frame_check(entry, events, asof):
    """Sự kiện quyền GIỮA DD và asof (exright_date ∈ (dd_date, asof]) ⇒ giá đóng cửa đã sang hệ giá
    mới còn tâm sổ ở hệ giá cũ. → (notes, block). block=True với chia tách/cổ phiếu thưởng/ISS có điều
    chỉnh giá (so % với tâm CHƯA điều chỉnh là SAI hệ) ⇒ KHÔNG gắn nhãn ngưỡng cảnh báo; cổ tức tiền
    chỉ ghi chú (hệ giá lệch nhỏ). events=None ⇒ không kiểm được (caller tự gắn cờ)."""
    import corp_action_lib as cal
    notes, block = [], False
    for ev in events or []:
        xd = str(ev.get("exright_date") or "")[:10]
        if not (entry["dd_date"] < xd <= asof.isoformat()):
            continue
        d, m = xd[8:10], xd[5:7]
        if ev.get("event_code") == "DIV":
            v = ev.get("value_per_share")
            vs = f" {float(v):,.0f}đ".replace(",", ".") if v not in (None, "") else ""
            notes.append(f"cổ tức tiền{vs} ex {d}/{m}: hệ giá sổ trước ex, % so tâm CHƯA điều chỉnh")
        elif ev.get("event_code") == "ISS" and cal.is_price_adjusting(ev):
            notes.append(f"{ev.get('issue_method_name_vi') or 'ISS'} ex {d}/{m}: hệ giá sổ trước ex, "
                         f"% so tâm CHƯA điều chỉnh ⇒ cần DD/điều chỉnh tâm")
            block = True
    return notes, block


def unit_check(close, entry):
    """close/price_ref ngoài PRICE_RATIO_OK ⇒ nghi sai đơn vị (mã đó lỗi, không báo động)."""
    pr = entry.get("price_ref")
    if close is None or not pr:
        return None
    r = close / pr
    if not (PRICE_RATIO_OK[0] <= r <= PRICE_RATIO_OK[1]):
        return f"nghi sai đơn vị: giá {close:,.0f} vs price_ref sổ {pr:,.0f} (×{r:.2g})".replace(",", ".")
    return None


def evaluate(ledger, asof, prices, flags, newer_releases, state, thr=THRESHOLD_PCT, rel=RELEASE_PCT,
             corp=None, basis=None):
    """prices = {ticker: {"close":, "adv20":, "err":}} ; flags = {ticker: [cờ]} ; corp = {ticker: [event]}|None.
    → (rows, expired, new_state_for_day)."""
    rows, expired, day = [], [], {}
    basis = basis or DD_ALERT_BASIS
    for t, e in sorted(latest_entries(ledger, asof).items()):
        is_exp, why = expiry_of(e, asof, newer_releases)
        lm = lock_mismatch(e)
        if lm:
            is_exp, why = True, lm
        adj_note = None
        if not is_exp:
            adj_note = adj_basis_problem(e)
            if adj_note:                 # basis mất/lệch ⇒ bỏ tâm điều chỉnh, về cổng nhãn cũ (fail-closed), kèm lý do ở Bậc 2
                e = {k: v for k, v in e.items() if not k.startswith("center_adj")}
        if is_exp:
            expired.append({"ticker": t, "dd_date": e["dd_date"], "why": why, "flags": flags.get(t, [])})
            continue
        pr = dict(prices.get(t) or {})
        uerr = unit_check(pr.get("close"), e)
        if uerr:
            pr.update(close=None, adv20=None, err=uerr)
        row = {"ticker": t, "entry": e, "close": pr.get("close"), "adv20": pr.get("adv20"),
               "err": pr.get("err"), "flags": list(flags.get(t, [])), "frame_notes": [], "frame_block": False}
        if adj_note:
            row["adj_note"] = adj_note
        if corp is not None:
            row["frame_notes"], row["frame_block"] = frame_check(e, corp.get(t), asof)
        if pr.get("close") is not None:
            pa = prev_state(state, t, e["dd_date"], asof, basis)
            row.update(classify(pr["close"], e, pa, thr, rel, basis))
            row["prev_alert"] = pa
            if row["frame_block"]:       # sai hệ giá ⇒ không nhãn cảnh báo, không nuôi trạng thái trễ
                row.update(alert=False, new_alert=False, hold_band=False, zone_status=ST_FRAME)
            day[t] = {"dd_date": e["dd_date"], "alert": row["alert"], "basis": basis, "close": int(round(pr["close"]))}
        rows.append(row)
    return rows, expired, day


def _f(x):
    return "—" if x is None else f"{x:,.0f}".replace(",", ".")


def _pct(x):
    return "—" if x is None else f"{x:+.1f}%".replace(".", ",")


def _adv(x):
    return "—" if x is None else f"{x / 1e9:.2f}".replace(".", ",")


def _label(r):
    if r.get("err"):
        return f"KHÔNG CÓ GIÁ ({r['err']})"
    if r.get("frame_block"):
        return ST_FRAME
    if r.get("alert"):
        s = ST_ALERT + (" 🆕 VỪA VÀO" if r.get("new_alert") else "")
        return s + (" (giữ do trễ: chưa hồi > −10%)" if r.get("hold_band") else "")
    return r["zone_status"]


CENTER_BELOW_LOW = "tâm nằm dưới đáy vùng cơ sở: tâm là kỳ vọng gồm kịch bản xấu"


def _sk(e):
    """Nhãn hiển thị: vòng skeptic cuối + số rev (A2, chỉ in thêm; không dùng để lọc/xếp hạng)."""
    return f"skeptic {e.get('skeptic_final') or '?'} r{e.get('rev', 1)}"


def _center_note(e):
    """Nit: tâm < đáy vùng (vd FPT: kỳ vọng trọng số 54,8k < đáy 55,0k) ⇒ nói rõ + ghi chú sổ (field notes)."""
    c, lo = e.get("center"), e.get("zone_low")
    parts = []
    if c is not None and lo is not None and c < lo:
        parts.append(CENTER_BELOW_LOW)
    if e.get("notes"):
        parts.append(f"sổ: {e['notes']}")
    return "; ".join(parts)


def _lvl(e):
    b = alert_base(e)
    return int(b * (100 - THRESHOLD_PCT) / 100) if b else None


def _checked(rows):
    ok = [r for r in rows if r.get("close") is not None]
    return len(ok), len(rows)


def _dd_flag_warns(t, dd_flags):
    df = (dd_flags or {}).get(t)
    if df is None:
        return ["⚠️ cờ DD (chất lượng/🔴) chưa kiểm"]
    if df[0] == "FLAGGED":
        return [f"⚠ cờ DD {', '.join(df[1])} (sleeve discretionary: chỉ cảnh báo)"]
    if df[0] == "UNKNOWN":
        return [f"⚠️ cờ DD không kết luận được: {df[2]}"]
    return []


def build_candidates(rows, held, dd_flags):
    """→ (candidates, excluded). Ứng viên = dòng đang CẢNH BÁO (giá ≤ tâm −15%, trễ tắt −10%) và không bị
    chặn hệ giá; LOẠI: user đã chốt không giữ (USER_NO_HOLD, DD chưa mới hơn ngày chốt) + đang giữ.
    held = {"held": {t: [label]}, "err": [label]} ; dd_flags = {t: (status, codes, why)} | None.
    Cờ KHÔNG loại — đi kèm dưới dạng warnings (sleeve discretionary: cờ = cảnh báo)."""
    cands, excl = [], []
    for r in rows:
        if not r.get("alert") or r.get("frame_block"):
            continue
        t, e = r["ticker"], r["entry"]
        nh = USER_NO_HOLD.get(t)
        if nh and e["dd_date"] <= nh[0]:
            excl.append({"ticker": t, "why": f"đã có quyết định không giữ ({nh[1]})"})
            continue
        warns = [f for f in r["flags"] if not f.startswith("đang giữ")] + list(r.get("frame_notes", []))
        if held["held"].get(t):
            # chỉ THÊM trường để hiển thị — mã đang giữ vẫn KHÔNG phải ứng viên
            excl.append({"ticker": t, "why": "đang giữ " + ", ".join(held["held"][t]),
                         "close": r["close"], "center": e.get("center"), "zone_low": e.get("zone_low"),
                         "zone_high": e.get("zone_high"), "pct_center": r.get("pct_center"),
                         "pct_low": r.get("pct_low"), "hold_band": bool(r.get("hold_band")), "dd_date": e["dd_date"], "review": _sk(e),
                         "warnings": warns + _dd_flag_warns(t, dd_flags)})
            continue
        if held["err"]:
            warns.append(f"⚠️ chưa kiểm được vị thế ({', '.join(held['err'])}) — có thể đang giữ")
        df = (dd_flags or {}).get(t)
        warns += _dd_flag_warns(t, dd_flags)
        cands.append({"ticker": t, "close": r["close"], "center": e.get("center"),
                      "center_kind": e.get("center_kind"), "zone_low": e.get("zone_low"),
                      "zone_high": e.get("zone_high"), "pct_center": r.get("pct_center"),
                      "level_threshold": _lvl(e), "new_alert": bool(r.get("new_alert")),
                      "hold_band": bool(r.get("hold_band")), "adv20": r.get("adv20"),
                      "dd_date": e["dd_date"], "dd_rev": int(e.get("rev", 1)),
                      "source_file": e.get("source_file"),
                      "dd_flag_status": df[0] if df else None, "dd_flag_codes": list(df[1]) if df else [],
                      "warnings": warns})
    return cands, excl


def adv3m_map(tickers, asof):
    """{t: (adv_vnd|None, err|None)} qua trading_bot.due_diligence.adv_vnd; thêm part = ORDER_ADV_WARN (None nếu không nạp được)."""
    try:
        from trading_bot import due_diligence as ddm
    except Exception as e:  # noqa: BLE001
        return {t: (None, f"không nạp được due_diligence ({type(e).__name__})") for t in tickers}, None
    out = {}
    for t in tickers:
        try:
            a, _d, err = ddm.adv_vnd(t, asof.isoformat())
        except Exception as e:  # noqa: BLE001
            a, err = None, type(e).__name__
        out[t] = (a, err)
    return out, getattr(ddm, "ORDER_ADV_WARN", None)


def dd_flag_map(tickers, asof):
    """{t: (status, codes, why)} qua trading_bot.due_diligence.dd_flag_verdict (định nghĩa "cờ" DUY NHẤT,
    luật 02/11 — không tính lại ở đây). Thiếu hàm/lỗi ⇒ UNKNOWN có lý do, không im lặng CLEAN."""
    try:
        from trading_bot import due_diligence as ddm
        verdict = getattr(ddm, "dd_flag_verdict", None)
        if verdict is None:
            return {t: ("UNKNOWN", [], "due_diligence chưa có dd_flag_verdict (cần merge nhánh cổng cờ DD)")
                    for t in tickers}
    except Exception as e:  # noqa: BLE001
        return {t: ("UNKNOWN", [], f"không nạp được due_diligence ({type(e).__name__})") for t in tickers}

    def one(t):
        try:
            return verdict(ddm.run_due_diligence(
                t, "DISCRETIONARY", {"asof": asof.isoformat(), "skip_dcf": True, "skip_corp_flags": True},
                as_dict=True))
        except Exception as e:  # noqa: BLE001
            return ("UNKNOWN", [], f"{type(e).__name__}")
    # Mỗi mã = 1 truy vấn BQ universe_pit (~1s, đo 20/11) ⇒ tuần tự 11 mã ≈ 11-13s. Mất credential: từ
    # 20/11 (45e87fee5) due_diligence._bq_client cache LỖI 300s + precheck ADC ⇒ cả lượt ≈ 6s, 0 lần dò
    # GCE metadata (trước đó ≈ 12s/mã ≈ 2m20). Mã đầu chạy TUẦN TỰ để nạp cache parquet + BQ client
    # dùng chung của due_diligence đúng 1 lần; các mã còn lại song song có giới hạn.
    tickers = list(tickers)
    out = {}
    if tickers:
        out[tickers[0]] = one(tickers[0])
    rest = tickers[1:]
    if rest:
        with ThreadPoolExecutor(max_workers=min(DD_FLAG_WORKERS, len(rest))) as ex:
            out.update(zip(rest, ex.map(one, rest)))
    return out


def candidates_payload(cands, excl, rows, expired, asof, src, now):
    n, m = _checked(rows)
    return {"schema": CAND_SCHEMA, "asof": asof.isoformat(), "generated_at": now.isoformat(timespec="seconds"),
            "rule": f"giá ≤ {BASIS_VN[DD_ALERT_BASIS]}×(1−{THRESHOLD_PCT}%) (trễ: tắt khi > −{RELEASE_PCT}%)",
            "label": NOTE, "no_orders": True, "price_source": src, "checked": n, "total": m,
            "candidates": cands, "excluded": excl,
            "not_checked": [{"ticker": r["ticker"], "err": r.get("err")} for r in rows if r.get("close") is None],
            "expired": [x["ticker"] for x in expired]}


def write_candidates(path, payload):
    """Ghi atomic; KHÔNG ghi đè bằng asof CŨ hơn file hiện có (chạy --asof quá khứ không làm lùi bản tin)."""
    cur = _read_json(path, {})
    if cur.get("schema") == CAND_SCHEMA and str(cur.get("asof", "")) > payload["asof"]:
        return False
    _atomic_write(path, json.dumps(payload, ensure_ascii=False, indent=1))
    return True


def render_table(rows, expired, asof, src):
    bv = BASIS_VN[DD_ALERT_BASIS]
    n, m = _checked(rows)
    L = [f"# Mã DD so với vùng giá hợp lý — đóng cửa {asof:%d/%m/%Y}", "",
         f"> {NOTE}", f"> Giá: {src}. Cơ sở ngưỡng: {bv}. Ngưỡng: ≤ {bv}×(1−{THRESHOLD_PCT}%) bật, tắt khi > {bv}×(1−{RELEASE_PCT}%).",
         f"> KIỂM ĐƯỢC {n}/{m} mã.", "",
         f"| Mã | Ngành | DD | Giá | Vùng | Tâm (loại) | % so tâm | % so đáy | Mức −{THRESHOLD_PCT}% {bv} | Trạng thái | Bậc | ADV20 (tỷ) | Cờ / ghi chú |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        e = r["entry"]
        z = f"{_f(e.get('zone_low'))}–{_f(e.get('zone_high'))}" if e.get("zone_low") else "—"
        ck = f" ({e['center_kind']})" if e.get("center_kind") else ""
        L.append(f"| {r['ticker']} | {sector_of(r['ticker'])} | {e['dd_date']} ({_sk(e)}) | {_f(r.get('close'))} | {z} | {_f(e.get('center'))}{ck} | "
                 f"{_pct(r.get('pct_center'))} | {_pct(r.get('pct_low'))} | {_f(_lvl(e))} | {_label(r)} | "
                 f"{_tier_txt(r) or '—'} | {_adv(r.get('adv20'))} | "
                 f"{'; '.join(r['flags'] + r.get('frame_notes', []) + ([_center_note(e)] if _center_note(e) else [])) or ''} |")
    if expired:
        L += ["", "**DD hết hạn — cần DD lại (KHÔNG báo như mức giá hiện hành):**"]
        L += [f"- {x['ticker']} (DD {x['dd_date']}): {x['why']}" for x in expired]
    return "\n".join(L) + "\n"


def sector_concentration_warnings(rows, held=None, cands=None, cap_pct=SECTOR_CAP_PCT, pos_pct=POS_PCT):
    """Cảnh báo tập trung ngành hẹp ICB4 (8–10% NAV): gộp mã đang giữ + ứng viên theo sector_of (bỏ '?')."""
    held_t = {t.upper() for t in ((held or {}).get("held") or {})}
    cand_t = {c["ticker"].upper() for c in (cands or [])}
    groups = {}
    for t in sorted(held_t | cand_t):
        sec = sector_of(t)
        if sec == "?":
            continue
        groups.setdefault(sec, []).append(t)
    out = []
    for sec, ts in sorted(groups.items()):
        if len(ts) * pos_pct >= cap_pct - 1e-9:
            h_n = sum(1 for t in ts if t in held_t)
            c_n = sum(1 for t in ts if t in cand_t)
            out.append(
                f"⚠️ Tập trung ngành {sec}: {len(ts)} mã ({', '.join(ts)}; giữ {h_n}, ứng viên {c_n}) "
                f"≈ {len(ts) * pos_pct * 100:.0f}% NAV ≥ trần {cap_pct * 100:.0f}% (chỉ cảnh báo)"
            )
    return out


def render_block(rows, expired, asof, src, table_path, cands=None, excl=None, held=None):
    """Khối NGẮN cho báo cáo plan / Discord. KHÔNG bao giờ khẳng định 'không mã nào' khi có mã không kiểm được.
    cands/excl (build_candidates) ⇒ mục cảnh báo chỉ liệt kê ỨNG VIÊN + cờ cảnh báo, mã bị loại nêu riêng."""
    bv = BASIS_VN[DD_ALERT_BASIS]
    n, m = _checked(rows)
    cov = f"KIỂM ĐƯỢC {n}/{m} mã" if n else "KHÔNG KIỂM ĐƯỢC"
    L = [f"📌 **Sổ DD vs giá đóng cửa** (ứng viên khi giá ≤ {bv} −{THRESHOLD_PCT}%; đóng cửa {asof:%d/%m}, {src}) — {cov}. {NOTE}"]
    al = [r for r in rows if r.get("alert")]
    cmap = {c["ticker"]: c for c in cands} if cands is not None else None
    below = [r for r in rows if not r.get("alert") and r.get("zone_status") == ST_BELOW]
    framed = [r for r in rows if r.get("frame_block")]

    def line(r):
        e = r["entry"]
        notes = r["flags"] + r.get("frame_notes", [])
        if e.get("center") is not None and e.get("zone_low") is not None and e["center"] < e["zone_low"]:
            notes = notes + [CENTER_BELOW_LOW]
        if cmap is not None and r["ticker"] in cmap:
            notes = [x for x in cmap[r["ticker"]]["warnings"] if x not in notes] + notes
        fl = f" · {'; '.join(notes)}" if notes else ""
        adv = "" if r.get("adv20") is None else f" · ADV20 {r['adv20'] / 1e9:.1f} tỷ".replace(".", ",")
        tt = f" · ngành {sector_of(r['ticker'])}" + (f" · {_tier_txt(r)}" if r.get("tier") is not None else "")
        return (f"  • {r['ticker']} {_f(r['close'])} — {_label(r)}; tâm {_f(e.get('center'))} ({_pct(r.get('pct_center'))})"
                f", vùng {_f(e.get('zone_low'))}–{_f(e.get('zone_high'))} ({_pct(r.get('pct_low'))} so đáy)"
                f"{adv}{fl} · DD {e['dd_date']} · {_sk(e)}{tt}")
    shown = al if cmap is None else [r for r in al if r["ticker"] in cmap]
    if shown:
        L.append(f"  ỨNG VIÊN (dưới {bv} ≥{THRESHOLD_PCT}%; cờ = CẢNH BÁO, không loại):")
        L += [line(r) for r in sorted(shown, key=lambda r: (not r.get("new_alert"), r["pct_center"] if r.get("pct_center") is not None else 0))]
    if excl:
        L.append(f"  Dưới {bv} ≥{THRESHOLD_PCT}% nhưng KHÔNG xét: " + "; ".join(f"{x['ticker']} ({x['why']})" for x in excl))
    if al:
        pass                                    # đã liệt kê ứng viên / mã không xét ở trên
    elif n == m and m:
        L.append(f"  Không mã nào dưới {bv} ≥{THRESHOLD_PCT}% (đã kiểm {n}/{m}).")
    elif n:
        L.append(f"  Trong {n}/{m} mã kiểm được: không mã nào dưới {bv} ≥{THRESHOLD_PCT}%.")
    else:
        L.append(f"  ⚠️ Không có giá đóng cửa của mã nào — KHÔNG kết luận được mã nào dưới {bv} ≥{THRESHOLD_PCT}%.")
    if framed:
        L.append("  Sự kiện quyền sau DD — cần DD/điều chỉnh tâm (không gắn nhãn ngưỡng):")
        L += [line(r) for r in framed]
    if below:
        L.append("  Dưới đáy vùng (chưa tới ngưỡng):")
        L += [line(r) for r in below]
    rest = [r for r in rows if r not in al and r not in below and r not in framed]
    n_in = sum(r.get("zone_status") == ST_IN for r in rest)
    n_up = sum(r.get("zone_status") == ST_ABOVE for r in rest)
    n_nz = [r["ticker"] for r in rest if r.get("close") is not None and r.get("zone_status", "").startswith("—")]
    n_err = [f"{r['ticker']} ({r['err']})" for r in rest if r.get("err")]
    tail = f"  Còn lại: {n_in} trong vùng, {n_up} trên vùng"
    if n_nz:
        tail += f", {len(n_nz)} sổ không có vùng ({', '.join(n_nz)})"
    if n_err:
        tail += f"; ⚠️ không kiểm được giá: {', '.join(n_err)}"
    L.append(tail + ".")
    cn = [f"{r['ticker']}: {'; '.join(r['frame_notes'])}" for r in rest + al + below if r.get("frame_notes") and not r.get("frame_block")]
    if cn:
        L.append("  Ghi chú hệ giá (cổ tức tiền sau DD): " + " | ".join(cn))
    if expired:
        L.append("  Cần DD lại (BCTC mới hơn/quá hạn): " + ", ".join(x["ticker"] for x in expired) + ".")
    sw = sector_concentration_warnings(rows, held=held, cands=cands)
    if sw:
        L.append("  Cảnh báo tập trung ngành (8–10% NAV / nhóm ICB4):")
        L += [f"  • {w}" for w in sw]
    L.append(f"  Bảng đầy đủ: {table_path}")
    return "\n".join(L)


# ------------------------------------------------------------------ I/O
def _read_json(path, default):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return default


def _atomic_write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = f"{path}.tmp.{os.getpid()}"
    with open(tmp, "w", encoding="utf-8") as f:
        f.write(text)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, path)


def _is_trading_day(d, is_holiday):
    return d.weekday() < 5 and not is_holiday(d)


def default_asof(now, is_holiday=None):
    """Phiên giao dịch ĐÃ ĐÓNG gần nhất tại thời điểm now (ICT). → (asof, ghi_chú).
    Hôm nay là phiên GD: ≥15:05 ⇒ hôm nay; 09:00–15:05 ⇒ hôm nay nhưng chưa đóng (guard 'chưa đóng cửa' ở run());
    <09:00 (kể cả sau nửa đêm của plan tối) ⇒ phiên GD trước đó. CN/T7/ngày lễ ⇒ phiên GD cuối trước đó.
    is_holiday lỗi ⇒ chỉ loại T7/CN và ghi chú (không im lặng)."""
    note = ""
    if is_holiday is None:
        try:
            from trading_bot.vn_market import is_holiday as _ih
            is_holiday = _ih
        except Exception as e:  # noqa: BLE001
            is_holiday, note = (lambda d: False), f"⚠️ không đọc được lịch lễ ({type(e).__name__}) — chỉ loại T7/CN"
    d = now.date()
    if _is_trading_day(d, is_holiday) and now.time() < dt.time(9, 0):
        d -= dt.timedelta(days=1)
    while not _is_trading_day(d, is_holiday):
        d -= dt.timedelta(days=1)
    return d, note


def corp_events(tickers, ledger_entries, asof):
    """{ticker: [event]} từ corp_action_lib.pricing_events (gồm 'announced') trong (min dd_date, asof].
    Lỗi ⇒ None (caller gắn cờ 'chưa kiểm được' — không suy 'không có sự kiện')."""
    try:
        import corp_action_lib as cal
        since = min(e["dd_date"] for e in ledger_entries.values())
        ev = cal.pricing_events(tickers, since=since, until=asof.isoformat())
        out = {}
        for r in ev:
            out.setdefault(r["ticker"].upper(), []).append(r)
        return out
    except Exception as e:  # noqa: BLE001
        print(f"[ddz] ⚠ corp-action: {type(e).__name__}: {e}", file=sys.stderr)
        return None


def prune_md(out_dir, today, keep_days=KEEP_MD_DAYS):
    """Xoá <out_dir>/YYYY-MM-DD.md cũ hơn keep_days (chỉ file khớp mẫu ngày)."""
    try:
        for f in os.listdir(out_dir):
            if len(f) == 13 and f.endswith(".md"):
                try:
                    d = dt.date.fromisoformat(f[:10])
                except ValueError:
                    continue
                if (today - d).days > keep_days:
                    os.remove(os.path.join(out_dir, f))
    except OSError:
        pass


def dnse_prices(tickers, asof, market):
    """{t: {close, adv20, err}} — close = bar 1D có NGÀY == asof (không lấy phiên khác thay thế)."""
    out = {}
    a = int(dt.datetime.combine(asof - dt.timedelta(days=45), dt.time(0), _ICT).timestamp())
    b = int(dt.datetime.combine(asof + dt.timedelta(days=1), dt.time(0), _ICT).timestamp())
    for t in tickers:
        try:
            r = market.ro.ohlc(t, resolution="1D", **{"from": a, "to": b})
            bars = [(dt.datetime.fromtimestamp(x, _ICT).date(), r["c"][i] * 1000, r["v"][i])
                    for i, x in enumerate(r.get("t", []))]
            out[t] = bars_to_price(bars, asof)
        except Exception as e:  # noqa: BLE001 — một mã lỗi không làm hỏng cả khối
            out[t] = {"close": None, "adv20": None, "err": f"DNSE {type(e).__name__}"}
    return out


def bars_to_price(bars, asof):
    bars = sorted(b for b in bars if b[0] <= asof)
    if not bars or bars[-1][0] != asof:
        last = f"; bar cuối {bars[-1][0]:%d/%m}" if bars else ""
        return {"close": None, "adv20": None, "err": f"không có bar đóng cửa {asof:%d/%m}{last}"}
    win = bars[-20:]
    adv = sum(c * v for _, c, v in win) / len(win) if len(win) >= 10 else None
    return {"close": float(bars[-1][1]), "adv20": adv, "err": None}


def csv_prices(path, tickers, asof):
    out = {t: {"close": None, "adv20": None, "err": f"CSV không có dòng {asof:%d/%m}"} for t in tickers}
    with open(path, encoding="utf-8") as f:
        for r in csv.DictReader(f):
            t = r["ticker"].upper()
            if t in out and r["date"] == asof.isoformat():
                adv = r.get("adv20_vnd")
                out[t] = {"close": float(r["close"]), "adv20": float(adv) if adv not in (None, "") else None, "err": None}
    return out


def bq_newer_releases(tickers, quarters):
    """{t: [(quarter, release_date)]} cho quý > quý DD. Lỗi ⇒ None (không suy 'chưa có BCTC mới')."""
    lo = min(quarters)
    tl = ",".join(f"'{t}'" for t in tickers)
    sql = ("SELECT ticker, quarter, CAST(Release_Date AS STRING) rd FROM tav2_bq.ticker_financial AS f "
           f"WHERE ticker IN ({tl}) AND quarter > '{lo}' AND Release_Date IS NOT NULL")
    cmd = (f". {WC}/wc_env.sh && bq query --use_legacy_sql=false --format=json --max_rows=10000 "
           f"--project_id=lithe-record-440915-m9 \"{sql}\"")
    try:
        p = subprocess.run(["bash", "-c", cmd], capture_output=True, text=True, timeout=40)
        rows = json.loads(p.stdout)
        out = {}
        for r in rows:
            out.setdefault(r["ticker"].upper(), []).append((r["quarter"], dt.date.fromisoformat(r["rd"][:10])))
        return out
    except Exception as e:  # noqa: BLE001
        print(f"[ddz] ⚠ BQ BCTC mới: {type(e).__name__}: {e} — chỉ dùng expires_on trong sổ", file=sys.stderr)
        return None


def static_flags(tickers, asof):
    """BANNED + forensic exclude (ngày cờ ≤ asof). Lỗi đọc ⇒ cờ '⚠️ không kiểm được …', không bỏ qua câm."""
    fl = {t: [] for t in tickers}
    try:
        from lag_forensic_filter import BANNED, _load_forensic_excludes
        for t in tickers:
            if t in BANNED:
                fl[t].append("BANNED")
        fx = _load_forensic_excludes(os.path.join(WC, "data", "forensic_flags.csv"), asof=asof)
        for t, d in fx.items():
            if t in fl and d.date() <= asof:
                fl[t].append(f"forensic exclude ({d.date():%d/%m/%Y})")
    except Exception as e:  # noqa: BLE001
        for t in tickers:
            fl[t].append(f"⚠️ không kiểm được BANNED/forensic ({type(e).__name__})")
    return fl


def account_flags(tickers, market, fl, held=None):
    """Đang giữ (DNSE positions, chỉ-đọc, lọc account §12 trong LiveMarket.positions) + excluded_tickers.
    held (tuỳ chọn) = {"held": {t: [label]}, "err": [label]} — bản có cấu trúc cho build_candidates."""
    from intraday_price_watch import load_accounts
    for a in load_accounts():
        for t in tickers:
            if t in a["excluded"]:
                fl[t].append(f"excluded_tickers {a['label']}")
        try:
            pos = market.positions(a["account_id"])
            for t in tickers:
                if (pos.get(t) or {}).get("qty"):
                    fl[t].append(f"đang giữ {a['label']} {pos[t]['qty']:,}".replace(",", "."))
                    if held is not None:
                        held["held"].setdefault(t, []).append(a["label"])
        except Exception as e:  # noqa: BLE001
            for t in tickers:
                fl[t].append(f"⚠️ không đọc được vị thế {a['label']} ({type(e).__name__})")
            if held is not None:
                held["err"].append(a["label"])
    return fl


def run(args, now=None):
    now = now or dt.datetime.now(_ICT)
    asof_note = ""
    if args.asof:
        asof = dt.date.fromisoformat(args.asof)
    else:
        asof, asof_note = default_asof(now)
    ledger = json.load(open(args.ledger, encoding="utf-8"))
    ents = latest_entries(ledger, asof)
    tickers = sorted(ents)
    market = None
    if args.price_csv:
        prices, src = csv_prices(args.price_csv, tickers, asof), f"CSV {os.path.basename(args.price_csv)}"
    elif asof == now.date() and now.time() < CLOSE_READY:
        prices = {t: {"close": None, "adv20": None, "err": "chưa đóng cửa"} for t in tickers}
        src = "DNSE — chưa đóng cửa, chưa có giá"
    else:
        from intraday_price_watch import LiveMarket
        market = LiveMarket()
        prices, src = dnse_prices(tickers, asof, market), "DNSE ohlc 1D"
    flags = static_flags(tickers, asof)
    held = {"held": {}, "err": ["--no-positions"] if args.no_positions else []}
    if not args.no_positions:
        try:
            if market is None:
                from intraday_price_watch import LiveMarket
                market = LiveMarket()
            account_flags(tickers, market, flags, held)
        except Exception as e:  # noqa: BLE001
            for t in tickers:
                flags[t].append(f"⚠️ không kiểm được vị thế/excluded ({type(e).__name__})")
            held["err"].append(f"vị thế ({type(e).__name__})")
    newer = None if args.no_bq else bq_newer_releases(tickers, [e["bctc_quarter"] for e in ents.values()])
    corp = None if args.no_bq else corp_events(tickers, ents, asof) if ents else {}
    state = _read_json(args.state, {}) if not args.no_state else {}
    rows, expired, day = evaluate(ledger, asof, prices, flags, newer, state, corp=corp)
    if newer is None and not args.no_bq:
        src += "; ⚠️ chưa kiểm được BCTC mới (BQ lỗi) — hạn DD theo sổ"
    if corp is None and not args.no_bq:
        src += "; ⚠️ chưa kiểm được sự kiện quyền (corp-action lỗi) — % so tâm có thể lệch hệ giá"
    if asof_note:
        src += f"; {asof_note}"
    os.makedirs(args.out_dir, exist_ok=True)
    alert_t = [r["ticker"] for r in rows if r.get("alert") and not r.get("frame_block")]
    dflags = None if (args.no_bq or not alert_t) else dd_flag_map(alert_t, asof)
    cands, excl = build_candidates(rows, held, dflags)
    # A7: bậc hiển thị. Cờ DD của mã "dưới đáy vùng" chưa-cảnh-báo tính riêng (không đổi dflags dùng cho ứng viên).
    below_t = [r["ticker"] for r in rows if not r.get("alert") and r.get("zone_status") == ST_BELOW]
    tflags = dict(dflags or {})
    if below_t and not args.no_bq:
        tflags.update(dd_flag_map(below_t, asof))
    tier_t = sorted({c["ticker"] for c in cands} | set(below_t))
    advs, part = adv3m_map(tier_t, asof) if tier_t else ({}, None)
    apply_tiers(rows, cands, tflags if not args.no_bq else None, advs, POS_NAV_VND * POS_PCT, part)
    cjson = getattr(args, "candidates_json", None)
    if cjson is None:
        # Mặc định CHỈ ghi file máy đọc khi là lượt chạy THẬT: --no-state (thử/selfcheck) hoặc
        # --price-csv (ngày quá khứ/khẩn cấp) KHÔNG được đè file ứng viên mà bản tin 08:00 đọc
        # (arch-review 2026-11-02). Muốn ghi trong 2 chế độ đó ⇒ truyền --candidates-json PATH.
        cjson = None if (args.no_state or args.price_csv) else CAND_JSON
    if cjson:
        write_candidates(cjson, candidates_payload(cands, excl, rows, expired, asof, src, now))
    tpath = os.path.join(args.out_dir, f"{asof.isoformat()}.md")
    _atomic_write(tpath, render_table(rows, expired, asof, src))
    prune_md(args.out_dir, now.date())
    if not args.no_state and day:
        state.setdefault("days", {})[asof.isoformat()] = day
        for d in sorted(state["days"])[:-60]:          # giữ 60 phiên gần nhất
            del state["days"][d]
        _atomic_write(args.state, json.dumps(state, ensure_ascii=False, indent=1))
    print(render_block(rows, expired, asof, src, tpath, cands, excl, held=held) if args.report_block
          else open(tpath, encoding="utf-8").read())
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    rp = sub.add_parser("run")
    rp.add_argument("--asof")
    rp.add_argument("--ledger", default=LEDGER)
    rp.add_argument("--state", default=STATE)
    rp.add_argument("--out-dir", default=OUT_DIR)
    rp.add_argument("--price-csv")
    rp.add_argument("--report-block", action="store_true")
    rp.add_argument("--no-bq", action="store_true")
    rp.add_argument("--no-positions", action="store_true")
    rp.add_argument("--no-state", action="store_true")
    rp.add_argument("--candidates-json", default=None,
                    help="file ứng viên máy đọc (phễu discretionary + bản tin 08:00); '' = không ghi; "
                         "bỏ trống ⇒ $DDZ_CANDIDATES/data/dd_zone_candidates_latest.json, TRỪ KHI "
                         "--no-state hoặc --price-csv (khi đó không ghi)")
    a = ap.parse_args(argv)
    try:
        return run(a)
    except Exception as e:  # noqa: BLE001 — caller (send_plan_report) in 1 dòng cảnh báo, không chặn plan
        print(f"[ddz] LỖI: {type(e).__name__}: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
