"""GATE CỨNG tầng PLAN — Σ giá trị lệnh MUA phải ≤ SỨC MUA THẬT của broker.

✅ ĐÃ WIRE VÀO PRODUCTION 2026-08-04 (commit bb8583c). `bot_execute.py:536` gọi
`check_plan_funding()` và `action == "BLOCK"` ⇒ `continue`, tức KHÔNG đặt bất kỳ lệnh nào của
account đó. Mọi thay đổi trong file này chạm TIỀN THẬT — cần quant-skeptic trước khi tin.

VÌ SAO CẦN GATE CƠ HỌC (không phải thêm 1 dòng văn xuôi nữa)
────────────────────────────────────────────────────────────
Luật "Σ orders[] ≤ cash thực, tự SHRINK không list-rồi-đợi-tiền" (kb/context_planning_mini.md)
đã TÁI PHẠM 3 LẦN / 15 ngày — 07-23 (đòi rút Trứng vàng ảo), 07-27 (field `funding_required`,
460,7M vs cash 12,4M), 07-28 (văn xuôi "user sẽ nạp 136M", 146,5M vs cash 10,41M). Lần 3 xảy ra
SAU KHI luật đã được cấm bằng văn bản trong chính file context của DollarBill. Cả 3 lần chỉ thoát
nhờ một bước QA thứ hai TÌNH CỜ chạy. Đây đúng loại lỗi mà `kb/coding_guidelines.md` (Enforcement
policy) bắt phải chuyển thành check cơ học: luật này diễn đạt được thuần số học, không cần LLM
phán đoán gì.

TRẠNG THÁI 4 TẦNG TRƯỚC KHI CÓ MODULE NÀY (xác minh 2026-08-04, job Taylor_20260804_133014)
  1. DollarBill (nơi VIẾT plan)  — chỉ VĂN XUÔI trong context_planning_mini.md → đã thủng 3 lần.
  2. `bot_execute.py:_log_plan_buying_power_shadow` — SHADOW WARN_ONLY, `print` + 1 dòng CSV,
     không `return`/`raise`/`continue` nào. Log có ĐÚNG 1 dòng từ trước tới nay.
     (ĐÃ XOÁ 2026-09-27: module này chính là bản ACTIVE mà shadow tích luỹ dữ liệu để quyết,
     nên sau khi wire ở bb8583cc nó chỉ còn ghi một cột `would_block` SAI HỆ THỐNG — 11 cặp
     (ngày, account) ghi `true` mà phiên vẫn khớp lệnh, vì shadow không trừ qty đã khớp lúc
     resume, không cộng JIT-sell credit / shared pot, và đo `pp0Buy` ở gói vay của MỘT lệnh.)
  3. `trading_bot/executor.py:1066` (`get_cash() < need` → `WAIT_CASH`) — per-ORDER, first-come-
     first-served: plan vượt tiền vẫn khớp N lệnh đầu rồi phần còn lại treo. Đó CHÍNH LÀ hành vi
     "list-rồi-đợi-tiền" mà luật cấm, chứ không phải cơ chế chặn nó.
  4. Mafee (`kb/context_execution_mini.md`) — KHÔNG có luật này ở bất kỳ hình thức nào.

VẾ PHẢI = SỨC MUA ĐO ĐƯỢC (`ppse.pp0Buy`), KHÔNG phải cash tĩnh
────────────────────────────────────────────────────────────────
Tôn trọng nguyên vẹn quyết định user 16:16 ICT 2026-07-28: từ chối luật cứng `Σ orders ≤ cash_vnd`
vì hệ CÓ dùng margin. `pp0Buy` là số của CHÍNH broker — đã gồm hạn mức vay của gói đang dùng và
tiền bán chờ về T+0 — nên gate chỉ bắt "vốn CHƯA TỒN TẠI", không cấm đòn bẩy.

Đọc DNSE SỐNG tại THỜI ĐIỂM THỰC THI (coding_guidelines §6 bright-line). KHÔNG dùng bất kỳ con số
cash nào ghi trong plan JSON đêm hôm trước — điều này còn được bảo đảm về mặt cấu trúc: `TradePlan`
KHÔNG có field cash nào cả (`nav_basis` chỉ có NAV). Quan trọng với kiến trúc injector: tranche TV1
trừ tiền lúc 20:30, SAU khi DollarBill viết plan ~19:0x; gate chạy 09:05 sáng hôm sau nên nhìn thấy
số dư SAU injector.

BẪY LỚN NHẤT — SỨC MUA PHỤ THUỘC GÓI VAY, ĐO SAI GÓI = CHẶN OAN CẢ PLAN
──────────────────────────────────────────────────────────────────────
Bằng chứng thật (không phải giả định): dòng DUY NHẤT từng được ghi vào
`data/plan_buying_power_shadow_log.csv` là `2026-07-29,SpaceX,5820000,0,dnse:ppse.pp0Buy@TV1,true`
— tức shadow log nói "would_block". Đó là FALSE POSITIVE:
  • `dnse_raw_2026-07-29.jsonl` 09:15:14 `loan_packages_resolve`: TV1 default=1841, valid_ids=[1122],
    resolved=**1122** (1841 là gói mainboard, KHÔNG hợp lệ cho TV1 trên UPCOM).
  • 09:15:15 `place_order` TV1 100cp @19.600 với `loan_package_id=1122` → DNSE **NHẬN** (id 36241).
  • 13:00:02 shadow log gọi `ppse` **không truyền loan_package_id** → rơi về gói default 1841 →
    `pp0Buy=0`, `qmaxBuy=0`.
Nghĩa là: nếu bật gate naive (một lần query `pp0Buy` bằng gói default) thì ngày 2026-07-29 nó đã
CHẶN OAN TOÀN BỘ plan SpaceX vì một hiện vật đo đạc. Vì vậy module này **giải gói vay ĐÚNG CÁCH
`place_order` sẽ giải** — CẢ HAI nhánh, không chỉ một (`cash_only` → `_resolve_loan_package_id`;
đòn bẩy CAPIT `order.loan_package_id` → `_validate_lever_package`, xem `_effective_loan_package`)
— rồi đo `pp0Buy` theo TỪNG NHÓM gói vay. Lệch nhánh nào cũng hỏng, nhưng hỏng theo hai CHIỀU
ngược nhau: nhánh `cash_only` lệch ⇒ chặn OAN (ca TV1), nhánh đòn bẩy lệch ⇒ đo THỪA sức mua gấp
đôi ⇒ BỎ LỌT đúng thứ gate sinh ra để chặn (quant-skeptic vòng 1, 2026-08-04).

CÔNG THỨC (cập nhật 2026-08-10 — sửa chỗ tín dụng JIT bị chia loãng theo SỐ NHÓM)
────────────────────────────────────────────────────────────────────────────────
  need_g  = Σ_(lệnh mua thuộc nhóm g) qty × ref_price × (1 + FEE_RATE)
  JIT     = Σ_(lệnh BÁN cùng plan, priority < min priority MỌI lệnh mua)
              qty × ref_price × (1 − FEE_RATE)      (xem _jit_sell_credit)
  U_raw   = Σ_g  need_g / pp0Buy_g          ("phần HŨ TIỀN CHUNG bị tiêu thụ")
  POT     = min_g pp0Buy_g                  (hũ chung quy về đơn vị gói ÍT đòn bẩy nhất)
  H       = 1 + JIT_hiệu_lực / POT          ("trần" sau khi tiền bán chạy trước đổ về)
  U       = U_raw / H                       (chuẩn hoá: 1,0 = tiêu thụ ĐÚNG 100%)
  CHẶN khi U > 1.0  (đúng `≤`, hoà đúng bằng sức mua thì KHÔNG chặn)

VÌ SAO `Σ` (không phải `max`) — và vì sao HŨ CHUNG chỉ được đếm MỘT LẦN
  Các gói vay KHÔNG có hũ tiền riêng: `pp0Buy_g = POT × λ_g` với λ_g = 1/initialRate của gói
  (cash-only ⇒ λ=1 ⇒ mọi gói cùng một số). Một lệnh mua need_g tiêu của hũ chung đúng
  `need_g/λ_g`, nên ràng buộc thật là `Σ_g need_g/λ_g ≤ POT + JIT`, tức `Σ_g need_g/pp0Buy_g
  ≤ 1 + JIT/POT`. Đó CHÍNH LÀ công thức trên. `Σ` giữ nguyên tính chất chống-che-giấu-vốn
  (nhóm A vượt sức mua vẫn CHẶN dù nhóm B thừa — xem selfcheck [F], [P6]); đổi sang `max` sẽ
  MỞ một lỗ hổng thật: hai nhóm mỗi nhóm 60% cùng một hũ ⇒ max=0,60 "OK" trong khi plan cần
  120% số tiền đang có.

BUG ĐÃ SỬA (sự cố THẬT ZaloPay 2026-08-10, `kb/incidents/2026-08/2026-08-10-funding-gate-
multipackage-shared-pot-false-block.md`): bản 08-07 đặt hũ chung ĐẦY ĐỦ vào MẪU SỐ của TỪNG
nhóm rồi mới chia JIT theo tỉ lệ — `U = Σ need_g/(POT + JIT×need_g/Σneed)`. Với k nhóm nhu cầu
cân nhau, phép đó làm tín dụng JIT bị chia loãng ĐÚNG k lần (đặt POT=0 sẽ thấy ngay:
`Σ = k×Σneed/JIT` thay vì `Σneed/JIT`), đồng thời `buying_power_vnd` báo ra `Σ pp0Buy_g` =
đếm cùng một hũ k lần. Ca thật: 4 lệnh mua ZaloPay (cash-only) tách 2 nhóm gói vay CÙNG
pp0Buy 5.818.854đ; tỉ lệ tiêu thụ THẬT 92.649.435/(5.818.854+163.862.011) = 54,6% nhưng gate
tính ra 105,6% ⇒ CHẶN OAN sạch plan đã được user duyệt, mất cửa sổ vào lệnh LAG ngày 3/3.
Không lộ trước 08-10 vì mọi phiên trước chỉ có MỘT nhóm (khi đó Σ ≡ max ≡ công thức đúng).

Nhóm đơn (mọi phiên thường lệ) → U = need/(pp0Buy + JIT), đồng nhất TUYỆT ĐỐI với bản cũ
(chứng minh: U_raw/H = (need/bp)/((bp+JIT)/bp) = need/(bp+JIT)). JIT = 0 → U = Σ need_g/pp0Buy_g,
cũng đồng nhất bản cũ. Tức thay đổi 08-10 chỉ chạm ĐÚNG hình dạng "nhiều nhóm VÀ có tín dụng JIT".

POT lấy `min` là CẬN THẬN TRỌNG chứ không phải xấp xỉ tuỳ tiện: pp0Buy ≥ tiền mặt luôn đúng
(λ_g ≥ 1), nên hũ tiền thật ≤ min pp0Buy ⇒ H tính ra ≤ H thật ⇒ gate CHẶT hơn sự thật, không
bao giờ lỏng hơn.

KHI KHÔNG ĐO ĐƯỢC `pp0Buy` (None hoặc ≤0) — KHÔNG chặn theo phản xạ, mà dùng CẬN NGOÀI
────────────────────────────────────────────────────────────────────────────────────────
Fail-closed máy móc ở đây là sai chiều: ca TV1 ở trên chứng minh "không đo được / đo ra 0" xảy ra
trên plan HỢP LỆ, và chặn oan cả plan có phí thật (lỡ deadline vào lệnh LAG T+1/T+2). Đồng thời
không được thả lỏng. Cách xử: so với CẬN NGOÀI không thể giải thích bằng đòn bẩy —
  bound = (availableCash + Σ giá trị lệnh BÁN trong plan) × FALLBACK_LEVERAGE_MULT
  Σ need > bound  →  CHẶN (mức "vốn không tồn tại", đòn bẩy tối đa 2× không thể giải thích nổi)
  ngược lại       →  UNVERIFIED: KHÔNG chặn, nhưng BÁO TO (bus error + Telegram) để người xem.
Đối chiếu 3 mốc THẬT (replay trong selfcheck):
  07-27 SpaceX 460,7M vs cash 12,4M  → bound 37,2M  → CHẶN ✔ (đúng, đây là sự cố thật)
  07-28 SpaceX 146,5M vs cash 10,41M → bound 31,2M  → CHẶN ✔ (đúng, đây là sự cố thật)
  07-29 SpaceX   5,82M vs cash 10,41M → bound 31,2M → KHÔNG chặn ✔ (đúng, đây là false positive)
Lưu ý `pp0Buy == 0` do hết tiền THẬT vẫn bị bắt: lúc đó cash≈0 ⇒ bound≈0 ⇒ Σ need > bound → CHẶN.

TÁC ĐỘNG KHI CHẶN: caller KHÔNG được đặt BẤT KỲ lệnh nào của plan đó (không thực thi một phần —
đó là toàn bộ điểm của gate), báo bus + Telegram, exit ≠ 0. Cùng khuôn `approval_block_reason()`.

Gate này READ-ONLY (mỗi nhóm gói vay 1 lần gọi `ppse`), không side-effect, an toàn với §5.
"""

import math

# Phí giao dịch thật của SpaceX/ZaloPay tại DNSE = 0,097%/chiều = phí DNSE 0,070% + phí sở HOSE 0,027%
# (đo 2026-09-13 trên 400 fill email khớp lệnh DNSE 01/07→17/08, aria-F1, quant-skeptic CONFIRMED;
# thay 0,075% ghi nhận 2026-07-03). Nguồn chuẩn: mike/bin/dnse_fee_rates.py FEE_RATE_BUY_PCT/_SELL_PCT —
# KHÔNG import được từ trading_bot/ (ranh giới repo) nên hardcode; đồng bộ khoá bằng
# mike/bin/plan_funding_gate_fee_sync_selfcheck.py. UPCOM 0,088% < 0,097% ⇒ dùng HOSE là cận trên, an toàn
# cho gate. Thuế TNCN bán 0,1% KHÔNG nằm trong số này. Đây là phần "fee_est_vnd" trong Σ.
FEE_RATE = 0.00097


def _buy_cost_price(o):
    """Giá TỐI ĐA lệnh mua có thể khớp, để tính tiền cần: `min(ref_price, hard_no_chase_ceiling_vnd)`.

    `ref_price` là giá tham chiếu (vd đóng cửa live) và có thể CAO hơn trần cứng — lệnh LO bị chặn ở trần
    nên không bao giờ tốn quá `qty × trần`. Dùng thẳng `ref_price` ⇒ đòi thừa tiền (ca SCL 28/10: ref 33.300 vs
    trần 32.700 ⇒ gate đòi 1,4tr trong khi cần tối đa 1,2tr). Không có trần hợp lệ (>0) ⇒ `ref_price` y như cũ.
    CHỈ hạ, không bao giờ nâng: trần > ref_price thì vẫn lấy ref_price.
    """
    px = o.ref_price
    ceil = getattr(o, "hard_no_chase_ceiling_vnd", None)
    try:
        ceil = float(ceil)
    except (TypeError, ValueError):
        return px
    return min(px, ceil) if ceil > 0 else px

# Cận ngoài khi không đo được pp0Buy: bội số của (cash + tiền bán trong plan). Đòn bẩy tối đa
# thực tế của account margin là 2× vốn tự có (initialRate 0,5) ⇒ 3,0 để lại ~50% biên an toàn,
# đủ rộng để không chặn oan, đủ chặt để bắt cả 3 sự cố thật (14×–37×).
FALLBACK_LEVERAGE_MULT = 3.0

# Sai số dấu phẩy động khi so U với 1,0 — bảo đảm "hoà đúng bằng sức mua" KHÔNG bị chặn (`≤`).
_EPS = 1e-9


_MARGIN_BLOCKED = "blocked:margin_not_approved"


def _account_default_package(broker):
    """Gói vay mặc định của account — ĐÚNG giá trị `DNSEBroker._validate_lever_package` trả về
    khi gói chỉ định không dùng được (`DNSEBroker._account_default_lp()`: gói profile, không thì
    gói credentials). KHÔNG đọc thẳng `broker.client.loan_package_id`: client dùng chung giữa
    các account cùng credentials (cq-20260913 #1) ⇒ SpaceX sẽ đo bằng gói credentials 1258
    trong khi lệnh đi ra bằng 1841. Broker không có hàm đó (paper/test) ⇒ đọc client như cũ."""
    fn = getattr(broker, "_account_default_lp", None)
    if callable(fn):
        return fn()
    return getattr(getattr(broker, "client", None), "loan_package_id", None)


def _effective_loan_package(order, broker):
    """Gói vay lệnh này THỰC SỰ sẽ đi ra bằng — giải ĐÚNG cách `DNSEBroker.place_order` giải.

    Sai lệch ở đây chính là nguồn false positive duy nhất từng quan sát được (ca TV1 07-29,
    xem docstring module). Trả (loan_package_id | None, nguồn_để_log).

    HAI nhánh, KHÔNG phải một (quant-skeptic vòng 1, 2026-08-04 — bản đầu chỉ giải đúng nhánh
    `cash_only`, nhánh đòn bẩy CAPIT tin thẳng id mà lệnh khai báo):
      • `order.loan_package_id` (đòn bẩy CAPIT do `apply_capit_lever` cấp) — `place_order`
        KHÔNG tin thẳng id này. `brokers.py:629-644` gọi `_validate_lever_package(symbol, want)`
        trước; gói không hợp lệ cho MÃ ĐÓ (hoặc không kiểm được) ⇒ lệnh đi ra bằng gói DEFAULT
        account, tức KHÔNG có đòn bẩy. Gói 1840 có initialRate 0,5 ⇒ sức mua GẤP ĐÔI gói 1841:
        đo bằng gói khai báo trong khi lệnh khớp bằng gói nhỏ hơn = đo THỪA sức mua đúng gấp
        đôi ⇒ gate bỏ lọt chính hành vi "list-rồi-đợi-tiền" nó sinh ra để ngăn.
      • KHÔNG có đòn bẩy chỉ định — `_resolve_loan_package_id(ticker)` (ca TV1/DRI trên UPCOM;
        từ 2026-08-07 áp cho MỌI lệnh, không chỉ `cash_only` — đúng như `place_order` nay giải).
    Cả hai hàm broker đều cache theo (symbol[, want]) trong phiên ⇒ giá trị gate đo và giá trị
    `place_order` dùng KHÔNG THỂ lệch nhau.
    """
    lp = getattr(order, "loan_package_id", None)
    if lp is not None:
        fn = getattr(broker, "_validate_lever_package", None)
        if callable(fn):
            try:
                eff, ok, _note = fn(order.ticker, lp)
                return eff, ("lever:validated" if ok else "lever:invalid→account_default")
            except Exception:
                pass
        # Không kiểm được (broker không hỗ trợ, hoặc hàm lỗi bất thường — bản thân
        # `_validate_lever_package` đã tự nuốt mọi lỗi mạng và trả gói default). KHÔNG được
        # giả định đòn bẩy áp được: đo bằng gói default cho sức mua NHỎ HƠN — cùng chiều
        # fail-safe với chính `place_order` (thà chặn/under-deploy còn hơn vay vượt mức).
        return _account_default_package(broker), "lever:unvalidated→account_default"
    # side=="sell" (không đòn bẩy chỉ định) — `place_order` KHÔNG resolve theo mã cho lệnh
    # bán (vá 2026-08-10, ca ZaloPay PARK: resolve theo mã ép DNSE tìm deal đúng gói vay,
    # deal PARK/vị thế cũ không nằm trong gói đó → HTTP 400 "deal not found"). Gate phải
    # giải y hệt place_order, kể cả khi hiện tại mọi caller đã lọc buy-only trước khi tới
    # đây — nếu sau này có caller mới đưa lệnh bán vào, guard này chặn nó lặp lại đúng bug.
    if getattr(order, "side", None) != "buy":
        return None, "sell:no-resolve"
    fn = getattr(broker, "_resolve_loan_package_id", None)
    if callable(fn):
        try:
            # Cùng hàm, cùng cache theo symbol trong phiên → không thể lệch với place_order.
            # KHÔNG còn điều kiện `cash_only` (sửa 2026-08-07, ca DRI/UPCOM): `place_order`
            # nay giải gói theo MÃ cho MỌI lệnh MUA không có đòn bẩy chỉ định, nên gate phải
            # giải y hệt — lệch chính là nguồn false positive mà docstring module cảnh báo.
            return fn(order.ticker), "resolved:symbol"
        except Exception as ex:
            if str(ex).startswith("MARGIN_NOT_APPROVED"):
                return None, _MARGIN_BLOCKED
    return None, "account_default"


def _order_priority(o):
    """`Order.priority` (trading_bot/plan.py:26 — NHỎ = làm trước, sell=1, buy theo weight).

    Mặc định 5 = ĐÚNG default của dataclass `Order`. Hệ quả cố ý: lệnh KHÔNG khai priority thì
    mua lẫn bán đều =5, mà điều kiện tín dụng là `<` NGHIÊM NGẶT ⇒ 5 < 5 sai ⇒ KHÔNG cấp tín
    dụng. Tức plan không khai thứ tự giữ NGUYÊN hành vi cũ (fail-safe), không tự nới.
    """
    try:
        return int(getattr(o, "priority", 5))
    except (TypeError, ValueError):
        return 5


def _jit_sell_credit(plan, buys, remaining_qty=None):
    """Tiền lệnh BÁN CÙNG PLAN chắc chắn được giải phóng TRƯỚC mọi lệnh mua (net phí).

    VÌ SAO CẦN (lỗ hổng thật, ZaloPay 2026-08-07): cơ chế L2 JIT-unpark (LIVE từ 2026-08-06)
    cho DollarBill tính lệnh BÁN PARK ĐỂ tự cấp vốn cho lệnh mua trong CÙNG plan. Nhánh (1) chỉ
    đo `pp0Buy` TẠI thời điểm gate chạy — chưa lệnh bán nào khớp ⇒ plan TỰ CẤP VỐN ĐỦ vẫn bị
    CHẶN sạch. Thực tế 2026-08-07: 8 lệnh bán PARK (priority 0, Σ 98,68tr) + 1 lệnh mua DRI
    (priority 1, 23,60tr) → BLOCK, 0 lệnh được đặt cả ngày.

    ĐIỀU KIỆN THỨ TỰ LÀ CỨNG — chỉ tính lệnh bán có priority NHỎ HƠN NGHIÊM NGẶT priority NHỎ
    NHẤT trong TOÀN BỘ lệnh mua của plan. `executor._place_slices` duyệt
    `sorted(plan.orders, key=priority)` nên bán priority thấp hơn thật sự đi trước MỌI lệnh mua.
    Lấy `min` trên toàn plan (không phải per-group/per-order) là chủ ý: bảo đảm mỗi đồng tín
    dụng đi trước MỌI lệnh mua sẽ tiêu nó, và mỗi lệnh bán chỉ được đếm ĐÚNG MỘT LẦN vào một
    hũ chung — tính per-group sẽ đếm cùng một lệnh bán cho nhiều nhóm (double-count tiền thật).
    Bán priority BẰNG hoặc LỚN HƠN ⇒ chưa giải phóng gì lúc lệnh mua chạy ⇒ cộng vào chính là
    tái lập bug "list lệnh rồi đợi tiền" mà module này sinh ra để chặn (3 sự cố/15 ngày).

    NET PHÍ, KHÔNG haircut thêm: `(1 - FEE_RATE)` là số học chắc chắn (phí bán 0,097% chắc chắn
    bị trừ), không phải đệm rủi ro. KHÔNG thêm haircut cho rủi ro khớp lệnh vì (a) không có dữ
    liệu neo hệ số ⇒ sẽ là tham số bịa, (b) lệnh bán không khớp KHÔNG gây thấu chi: tầng 3
    (`executor.py` `get_cash() < need` → `WAIT_CASH`, retry chu kỳ sau) vẫn nguyên vẹn, hậu quả
    là lệnh mua chờ chứ không phải mua bằng tiền không có. Chặt hơn nhánh (3) đang chấp nhận
    (nhánh (3) cộng 100% GỘP), nên không nới lỏng gì so với mức rủi ro module đã chấp nhận.
    """
    min_buy_prio = min(_order_priority(o) for o in buys)
    sells = [o for o in plan.orders
             if str(o.side or "").lower() == "sell" and _order_priority(o) < min_buy_prio]
    # Khi resume, pp0Buy đã gồm tiền từ SELL đã khớp. Chỉ SELL còn lại mới là tín dụng T+0
    # chưa phản ánh trong số broker trả về; cộng lại phần đã khớp sẽ nới gate hai lần.
    gross = sum((remaining_qty or {}).get(str(o.id), o.qty) * o.ref_price for o in sells)
    return gross * (1.0 - FEE_RATE), len(sells), min_buy_prio


def _remaining_quantities(plan, execution_state):
    """Trả qty còn lại chỉ khi state chứng minh được đầy đủ cùng phiên.

    State hỏng, sai ngày, thiếu parent, hoặc filled ngoài biên đều quay về qty gốc. Đây là
    chiều fail-closed: không state nào có thể làm gate lỏng nếu không kiểm được.

    NGOÀI `filled` (đã khớp), còn trừ phần đang bị GIỮ Ở BROKER qua các `children` có
    `status == "open"` và chưa `released` — broker đã trừ khoản này khỏi pp0Buy ngay khi đặt
    lệnh (kể cả chưa khớp đồng nào), nên nếu gate vẫn tính lại phần đó vào "nhu cầu" thì đếm
    2 lần (sự cố 2026-09-17, ZaloPay: child oid 257461 100cp@62.000 status=open filled=0 —
    broker giữ đúng 6.206.014đ = 100×62.000×(1+FEE_RATE), nhưng nhu cầu vẫn cộng nguyên phần
    đó). Đây là biến thể của sự cố 2026-08-11 (fix 911f12bb chỉ trừ `filled`, chưa trừ open
    child). `children` thiếu/không phải list ⇒ coi như 0 reservation (tương thích state cũ
    trước khi field này tồn tại — KHÔNG làm gate lỏng hơn, chỉ là filled vẫn được trừ như cũ).
    """
    original = {str(o.id): o.qty for o in plan.orders}
    if not isinstance(execution_state, dict):
        return original, False, "không có state hợp lệ"
    if execution_state.get("plan_date") != plan.plan_date:
        return original, False, "state khác ngày plan"
    parents = execution_state.get("parents")
    if not isinstance(parents, dict):
        return original, False, "state thiếu parents"
    remaining = {}
    for o in plan.orders:
        parent = parents.get(str(o.id))
        filled = parent.get("filled") if isinstance(parent, dict) else None
        if isinstance(filled, bool) or not isinstance(filled, (int, float)):
            return original, False, f"state filled không hợp lệ ở {o.id}"
        if not (math.isfinite(filled) and 0 <= filled <= o.qty):
            return original, False, f"state filled ngoài biên ở {o.id}"
        reserved_open = 0.0
        children = parent.get("children") if isinstance(parent, dict) else None
        if isinstance(children, list):
            for c in children:
                if not isinstance(c, dict):
                    return original, False, f"state children hỏng ở {o.id}"
                if c.get("status") != "open" or c.get("released"):
                    continue
                c_qty, c_filled = c.get("qty"), c.get("filled", 0)
                if isinstance(c_qty, bool) or not isinstance(c_qty, (int, float)) or \
                   isinstance(c_filled, bool) or not isinstance(c_filled, (int, float)):
                    return original, False, f"state child qty/filled không hợp lệ ở {o.id}"
                reserved_open += max(0.0, c_qty - c_filled)
        rem = o.qty - filled - reserved_open
        if not (math.isfinite(rem) and 0 <= rem <= o.qty):
            return original, False, f"remaining ngoài biên ở {o.id} (open-child reservation không khớp)"
        remaining[str(o.id)] = rem
    return remaining, True, "state cùng phiên, filled + open-child reservation đã kiểm"


def _add_resting_sells(plan, remaining, execution_state, broker):
    """Trả lại vào qty bán phần CHƯA KHỚP của lệnh con bán đang treo.

    `_remaining_quantities` trừ cả lệnh con open — đúng cho MUA (broker đã giữ tiền, pp0Buy đã
    trừ), sai cho BÁN: pp0Buy chỉ cộng phần ĐÃ KHỚP, phần treo không nằm ở đâu cả ⇒ chặn oan
    (ZaloPay 2026-12-02). KL khớp phải lấy từ BROKER (state có thể trễ, cộng theo state sẽ đếm
    tiền hai lần). Không đọc được / không thấy oid ⇒ giữ cách cũ (không cộng).
    """
    try:
        sells = [o for o in plan.orders if str(o.side or "").lower() == "sell"]
        open_children = {
            str(o.id): [c for c in (execution_state["parents"][str(o.id)].get("children") or [])
                        if c.get("status") == "open" and not c.get("released")]
            for o in sells}
        if not any(open_children.values()):
            return remaining
        updates = broker.poll_orders()
        out = dict(remaining)
        for o in sells:
            for c in open_children[str(o.id)]:
                u = updates.get(c.get("oid"))
                if u is None:
                    continue
                broker_filled = u.filled_qty
                if not c.get("filled", 0) <= broker_filled <= c["qty"]:
                    continue
                out[str(o.id)] += c["qty"] - broker_filled
        return out
    except Exception as ex:  # fail-closed: gate được gọi KHÔNG có try ở bot_execute
        print(f"[funding-gate] ⚠ không cộng được phần bán đang treo ({type(ex).__name__}: {ex})")
        return remaining


def check_plan_funding(plan, broker, account_mode, execution_state=None):
    """Verdict cấp PLAN. KHÔNG tự chặn gì — caller đọc `action` và quyết định.

    Trả dict:
      action  : "OK" | "BLOCK" | "UNVERIFIED" | "SKIPPED"
      reason  : chuỗi giải thích (đủ để đưa thẳng vào alert Telegram/bus)
      need_vnd, buying_power_vnd, utilization, groups[], fallback_bound_vnd
    """
    if str(account_mode or "").lower() != "live":
        return {"action": "SKIPPED", "reason": f"mode={account_mode} (không phải live) — "
                f"`ppse` là khái niệm của broker thật, paper/backtest không có",
                "need_vnd": 0.0, "buying_power_vnd": None, "utilization": None,
                "groups": [], "fallback_bound_vnd": None}

    remaining_qty, state_used, state_note = _remaining_quantities(plan, execution_state)
    buys = [o for o in plan.orders
            if str(o.side or "").lower() == "buy" and remaining_qty[str(o.id)] > 0]
    if not buys:
        return {"action": "SKIPPED", "reason": "plan không có lệnh MUA — không có gì để cấp vốn",
                "need_vnd": 0.0, "buying_power_vnd": None, "utilization": None,
                "groups": [], "fallback_bound_vnd": None, "state_used": state_used,
                "state_note": state_note}

    # ── gom lệnh mua theo gói vay hiệu lực ────────────────────────────────────────────────
    groups = {}
    original_need = 0.0
    margin_blocked = []     # lệnh sẽ KHÔNG BAO GIỜ được đặt ⇒ không đòi tiền cho nó
    for o in buys:
        lp, src = _effective_loan_package(o, broker)
        if src == _MARGIN_BLOCKED:
            margin_blocked.append(o.ticker)
            continue
        g = groups.setdefault(str(lp), {"lp": lp, "src": src, "orders": [], "need": 0.0})
        g["orders"].append(o)
        g["need"] += remaining_qty[str(o.id)] * _buy_cost_price(o) * (1.0 + FEE_RATE)
        original_need += o.qty * _buy_cost_price(o) * (1.0 + FEE_RATE)

    total_need = sum(g["need"] for g in groups.values())
    if margin_blocked:
        print(f"[funding-gate] ⚠ MARGIN_NOT_APPROVED {margin_blocked}: không có gói tiền mặt, "
              f"bot sẽ không đặt — loại khỏi nhu cầu vốn")
    if not groups:
        return {"action": "SKIPPED", "need_vnd": 0.0, "buying_power_vnd": None,
                "utilization": None, "groups": [], "fallback_bound_vnd": None,
                "state_used": state_used, "state_note": state_note,
                "margin_blocked": margin_blocked,
                "reason": f"mọi lệnh MUA còn lại bị MARGIN_NOT_APPROVED: {margin_blocked}"}

    # ── đo pp0Buy từng nhóm, bằng ĐÚNG gói vay của nhóm đó ────────────────────────────────
    raw_util = 0.0          # Σ_g need_g/pp0Buy_g = phần HŨ CHUNG bị tiêu thụ (chưa tính JIT)
    measured_need = 0.0     # Σ need của các nhóm ĐO ĐƯỢC (dùng để chiết khấu JIT, xem dưới)
    pots = []               # pp0Buy của các nhóm đo được → POT = min
    unmeasured = []
    out_groups = []
    for key, g in sorted(groups.items()):
        probe = max(g["orders"], key=lambda o: o.qty * o.ref_price)
        bp = err = None
        try:
            bp = broker.get_buying_power(probe.ticker, int(probe.ref_price),
                                         loan_package_id=g["lp"])
        except Exception as ex:
            err = type(ex).__name__
        rec = {"loan_package_id": g["lp"], "package_source": g["src"],
               "n_orders": len(g["orders"]), "need_vnd": g["need"],
               "probe_ticker": probe.ticker, "probe_price": probe.ref_price,
               "buying_power_vnd": bp, "error": err}
        if bp is not None and bp > 0:
            # Tỉ lệ tiêu thụ HŨ CHUNG của riêng nhóm này. Cộng lại (KHÔNG lấy max) giữ nguyên
            # tính chất chống-che-giấu-vốn: nhóm A need 100tr/bp 10tr (10,0) + nhóm B need 1tr/
            # bp 1.000tr (0,001) → Σ 10,001 ⇒ CHẶN, sức mua thừa của B KHÔNG gánh hộ A.
            rec["utilization"] = g["need"] / bp
            raw_util += rec["utilization"]
            measured_need += g["need"]
            pots.append(bp)
        else:
            rec["utilization"] = None
            unmeasured.append(rec)
        out_groups.append(rec)

    # Tính SAU khi đo pp0Buy: phần khớp xen giữa hai lần đọc chỉ làm tín dụng NHỎ đi.
    sell_qty = (_add_resting_sells(plan, remaining_qty, execution_state, broker)
                if state_used else remaining_qty)
    jit_credit, n_jit_sells, min_buy_prio = _jit_sell_credit(plan, buys, sell_qty)

    # HŨ CHUNG chỉ được đếm MỘT LẦN (bug 2026-08-10: `Σ pp0Buy_g` đếm cùng một hũ k lần —
    # ZaloPay cash-only báo ra 11.637.708đ = 5.818.854 × 2). `min` là cận thận trọng: pp0Buy ≥
    # tiền mặt luôn đúng, nên hũ thật ≤ min pp0Buy ⇒ H tính ra ≤ H thật ⇒ không bao giờ lỏng hơn.
    shared_pot = min(pots) if pots else None
    measured_bp = shared_pot if shared_pot else 0.0

    # JIT chỉ được quy đổi cho phần nhu cầu ĐO ĐƯỢC. Nhóm không đo được không nằm trong
    # `raw_util`, nên nếu cấp toàn bộ JIT cho phần đo được thì gate sẽ lỏng đúng phần đó ⇒
    # chiết khấu theo tỉ trọng nhu cầu đo được (mọi nhóm đo được ⇒ hệ số = 1,0, không đổi gì).
    # Cộng 1:1, KHÔNG nhân đòn bẩy: tiền bán về là tiền mặt, quy ra sức mua của gói vay còn
    # ≥ 1× nữa, nên 1× là cận dưới an toàn (giữ nguyên lập luận bản 08-07).
    jit_effective = jit_credit * (measured_need / total_need) if total_need > 0 else 0.0
    headroom = 1.0 + (jit_effective / shared_pot) if shared_pot else 1.0
    measured_util = raw_util / headroom if pots else 0.0

    pot_note = ("" if len(pots) <= 1 else
                f" [hũ chung {shared_pot:,.0f}đ = min pp0Buy của {len(pots)} nhóm gói vay: "
                + ", ".join(f"{r['loan_package_id']}={r['buying_power_vnd']:,.0f}"
                            for r in out_groups if r["buying_power_vnd"]) + "]")
    jit_note = ("" if jit_effective <= 0 else
                f" + tín dụng JIT {jit_effective:,.0f}đ từ {n_jit_sells} lệnh BÁN cùng plan chạy "
                f"trước (priority < {min_buy_prio}, đã trừ phí {FEE_RATE*100:g}%)") + pot_note

    # ── (1) nhóm đo được đã vượt sức mua → CHẶN, không cần xét gì thêm ────────────────────
    if measured_util > 1.0 + _EPS:
        return {"action": "BLOCK", "groups": out_groups, "need_vnd": total_need,
                "buying_power_vnd": measured_bp, "utilization": measured_util,
                "fallback_bound_vnd": None, "jit_sell_credit_vnd": jit_credit,
                "jit_credit_effective_vnd": jit_effective, "shared_pot_vnd": shared_pot,
                "raw_utilization": raw_util, "headroom_ratio": headroom,
                "jit_sell_orders": n_jit_sells, "min_buy_priority": min_buy_prio,
                "state_used": state_used, "state_note": state_note,
                "reason": (f"Σ lệnh MUA còn lại {total_need:,.0f}đ VƯỢT sức mua thật của broker "
                           f"{measured_bp:,.0f}đ (pp0Buy, đã gồm hạn mức vay + tiền bán chờ về "
                           f"T+0){jit_note} — tiêu thụ {measured_util*100:.1f}% sức mua. Plan "
                           f"đang chứa lệnh dựa trên vốn CHƯA TỒN TẠI. Nếu phần thiếu là tiền còn "
                           f"nằm trong Trứng vàng: CHUYỂN Trứng vàng → cash rồi chạy lại run_bot.sh "
                           f"(Trứng vàng là tiền, chính sách 2026-10-24). Nếu cash + Trứng vàng vẫn "
                           f"không đủ: theo luật context_planning_mini.md phần thiếu phải nằm ở "
                           f"deferred_orders[], KHÔNG phải orders[].")}

    # ── (2) mọi nhóm đo được và không vượt → OK ───────────────────────────────────────────
    if not unmeasured:
        return {"action": "OK", "groups": out_groups, "need_vnd": total_need,
                "buying_power_vnd": measured_bp, "utilization": measured_util,
                "fallback_bound_vnd": None, "jit_sell_credit_vnd": jit_credit,
                "jit_credit_effective_vnd": jit_effective, "shared_pot_vnd": shared_pot,
                "raw_utilization": raw_util, "headroom_ratio": headroom,
                "jit_sell_orders": n_jit_sells, "min_buy_priority": min_buy_prio,
                "state_used": state_used, "state_note": state_note,
                "reason": (f"Σ lệnh MUA còn lại {total_need:,.0f}đ ≤ sức mua {measured_bp:,.0f}đ"
                           f"{jit_note} ({measured_util*100:.1f}%)")}

    # ── (3) có nhóm không đo được → cận ngoài, chỉ chặn mức "vốn không tồn tại" ───────────
    try:
        cash = float(broker.get_cash() or 0.0)
    except Exception:
        cash = 0.0
    sell_value = sum(o.qty * o.ref_price for o in plan.orders
                     if str(o.side or "").lower() == "sell")
    bound = (cash + sell_value) * FALLBACK_LEVERAGE_MULT
    lps = ", ".join(str(r["loan_package_id"]) for r in unmeasured)
    common = (f"KHÔNG đo được pp0Buy cho {len(unmeasured)}/{len(out_groups)} nhóm gói vay "
              f"({lps}); cận ngoài = (cash {cash:,.0f}đ + lệnh bán {sell_value:,.0f}đ) × "
              f"{FALLBACK_LEVERAGE_MULT:g} = {bound:,.0f}đ")
    if total_need > bound:
        return {"action": "BLOCK", "groups": out_groups, "need_vnd": total_need,
                "buying_power_vnd": measured_bp if measured_bp else None,
                "utilization": measured_util, "fallback_bound_vnd": bound,
                "jit_sell_credit_vnd": jit_credit, "jit_credit_effective_vnd": jit_effective,
                "shared_pot_vnd": shared_pot, "raw_utilization": raw_util,
                "headroom_ratio": headroom, "jit_sell_orders": n_jit_sells,
                "min_buy_priority": min_buy_prio,
                "state_used": state_used, "state_note": state_note,
                "reason": (f"Σ lệnh MUA còn lại {total_need:,.0f}đ VƯỢT cả cận ngoài — {common}. "
                           f"Đòn bẩy tối đa 2× không giải thích được mức này ⇒ plan chứa lệnh "
                           f"dựa trên vốn CHƯA TỒN TẠI.")}
    return {"action": "UNVERIFIED", "groups": out_groups, "need_vnd": total_need,
            "buying_power_vnd": measured_bp if measured_bp else None,
            "utilization": measured_util, "fallback_bound_vnd": bound,
            "jit_sell_credit_vnd": jit_credit, "jit_credit_effective_vnd": jit_effective,
            "shared_pot_vnd": shared_pot, "raw_utilization": raw_util,
            "headroom_ratio": headroom, "jit_sell_orders": n_jit_sells,
            "min_buy_priority": min_buy_prio,
            "state_used": state_used, "state_note": state_note,
            "reason": (f"Σ lệnh MUA còn lại {total_need:,.0f}đ nằm trong cận ngoài nhưng CHƯA xác minh "
                       f"được bằng sức mua thật — {common}. KHÔNG chặn (ca TV1 2026-07-29 chứng "
                       f"minh đo-không-được xảy ra trên plan hợp lệ), nhưng cần người xem.")}


def funding_block_reason(plan, broker, account_mode):
    """Bọc mỏng theo khuôn `approval_block_reason()`: None = cho chạy, chuỗi = lý do CHẶN.

    ⚠️ 0 CALLER PRODUCTION (kiểm kê 2026-09-27, code-quality-weekly): chỉ
    `plan_funding_gate_selfcheck.py` gọi. Đường thực thi thật dùng `check_plan_funding()`
    TRỰC TIẾP ở `bot_execute.py` để truyền được `execution_state`.

    ⚠️ ĐỪNG THÊM CALLER MÀ KHÔNG SỬA SIGNATURE TRƯỚC. Hàm này KHÔNG nhận `execution_state`, nên
    nó gọi `check_plan_funding(plan, broker, account_mode)` với `execution_state=None` ⇒
    `_remaining_quantities()` trả TOÀN BỘ qty của plan chứ không phải phần CÒN LẠI. Lúc RESUME
    (bot chạy lần 2 trong cùng phiên sau khi một phần đã khớp / còn child order đang mở) nó ĐẾM
    KÉP: yêu cầu tiền cho cả phần đã mua xong ⇒ BLOCK một plan hợp lệ, hoặc ngược lại làm lệch
    utilization. Đây ĐÚNG lớp bug đã cắn 2026-08-11 và 2026-09-17 (xem coding_guidelines §27:
    "lệnh đã đặt ≠ lệnh đã khớp").

    Cần một wrapper trả-lý-do ở call-site mới ⇒ thêm tham số `execution_state=None` và BẮT BUỘC
    truyền nó xuống, đừng dựa vào mặc định. `plan_funding_gate_selfcheck.py` có assertion ghim
    "0 caller production" — thêm caller sẽ làm nó FAIL, đó là chủ đích để buộc đọc đoạn này.
    """
    v = check_plan_funding(plan, broker, account_mode)
    return v["reason"] if v["action"] == "BLOCK" else None
