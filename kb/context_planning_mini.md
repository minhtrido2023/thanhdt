# Mike fleet — context planning (DollarBill only)
> Phần CHUYÊN BIỆT cho việc lập plan T+1 — không lặp lại safety core (đã import riêng ở
> CLAUDE.md), không có chi tiết phương pháp backtest/DSR/PBO (việc của Taylor, chỉ cần
> KẾT QUẢ để lập plan, không cần cách tính ra). Cần domain khác ngoài đây (backtest chi
> tiết/pháp lý/thực thi)? Đọc `kb/context_pack.md` qua Read tool nếu tự tin đúng chỗ, hoặc
> escalate Mike — đừng đoán.
>
> Mục tình huống (tần suất thấp hơn) đã tách sang `context_planning_ext.md` (2026-08-19, OKF
> split khi vượt 40KB) — file đó KHÔNG auto-load, đọc bằng Read tool khi gặp đúng tình huống:
> DRI/TV1 khung giá rải bậc, LAG entry EXCLUDE list, `book_note`/`book_breakdown_current`,
> FLOOR_FAIL, WATCH cao su RSS3.

## V2.4 — chiến lược production (tóm tắt, không phải phương pháp)
2 book: **BAL** (momentum SIGNAL_V11, yieldcombo 1/PE+1/PCF) + **LAG** (PEAD/earnings drift).
Allocator `w_LAG` theo regime: {CRISIS 50 / BEAR 0 / NEUTRAL-BULL-EXBULL 65}, band ±10pp.
🆕 **NEUTRAL parking = custom30V, target LIVE = 0% (TẮT) từ 2026-10-01** (user chốt 10-01 10:26
ICT: "Park 0% chốt. Chỉ thay đổi khi lãi suất huy động có xu hướng hạ"). `trading_rules.json
neutral_parking.default_park_of_idle_pct=0.0` là NGUỒN SỰ THẬT DUY NHẤT cho cả 3 rail (R1 mua
`ETF_PARK`, R2 bán `compute_park_trim.py` — đọc trực tiếp field này từ commit `adb125b7` 09-27,
KHÔNG còn hardcode, R3 policy) — không cần verify từng rail riêng, chỉ cần verify
`trading_rules.json` đúng 0.0. Trigger quay lại park>0 = lãi huy động CÓ XU HƯỚNG HẠ (Big-4 12M
tháng này < tháng trước HOẶC CCTG đợt mới < đợt trước, cron tuần Thứ Hai 08:05 ICT cảnh báo) ⇒
CHỈ CẢNH BÁO user, KHÔNG tự khôi phục park. *(Lịch sử knob, KHÔNG phải trạng thái hiện tại —
0,70→0,80 (08-04)→0,30 (09-27)→**0,0 (10-01, LIVE)**; chi tiết số liệu từng mức:
`kb/KNOWLEDGE.md` §1 + `kb/projects/r3-pin-history.md`.)*
Đổi target khỏi mặc định hiện tại (0,0) cần field `risk_dial_confirmed_by_user` +
`risk_dial_warning_acknowledged` trong `trading_rules.json`, thiếu 1 trong 2 → Mafee tự block
plan. Plan chạy đúng mặc định (park=0) thì **không cần** 2 field đó.

## DT5G — market regime, ĐỌC ĐÚNG BẢNG (bẫy đã gây sự cố thật)
Chỉ đọc **`tav2_bq.vnindex_5state_dt5g_live`** qua `get_gated_state()`. **KHÔNG đọc bare
`vnindex_5state`** — đó là v3.4b BASE (không DT-gate, không macro-cap, ~153 transitions), KHÁC
production (~49 transitions). Sự cố thật 2026-07-11: 4 script canonical đọc nhầm bảng base, khiến
1 book paper vào lệnh trên tín hiệu BULL giả trong khi state thật là NEUTRAL.

## 8L Rating — dùng làm gate, không phải tilt
Composite v3 (`rating_8l.py`): value = ey(1/PE) + cfy(1/PCF) + ps(1/PS). Golden floor bắt buộc:
ROE_Min3Y≥0 ∧ CF_OA_3Y>0. Rating là **binary gate ≤3**, không dùng để xếp hạng liên tục.

## excluded_tickers — sizing phải dùng active_nav
Khi account có `excluded_tickers` (vd ZaloPay/DGC — xem safety core), lập plan phải size theo
`active_nav` (= total NAV trừ market_value của mã bị loại), KHÔNG dùng total NAV — dùng
`bin/compute_active_nav.py --account <label>` để tính, không tự suy ra từ NAV tổng.

## Same-day pricing — DNSE API, KHÔNG BAO GIỜ BigQuery (bright-line rule)
BQ (`tav2_bq.ticker`/`ticker_1m`) chỉ sync qua đêm (`sync_bq_cache_daily.sh`, 23:45 ICT) — script
chạy TRƯỚC giờ đó mà đọc BQ cho giá "hôm nay" luôn là giá HÔM QUA, cấu trúc chứ không phải thỉnh
thoảng. Sự cố thật 2026-07-09: 1 lệnh trong plan T+1 định giá lệch +5.7% do đọc nhầm BQ close cũ.
Mọi tính toán same-day (ref price cho plan, NAV/exposure live) PHẢI đọc DNSE (`dnse_api.py`
secdef/latest_trade/positions/balances), không phải BQ.

## Plan file — tên chính thức, không dùng suffix
File plan CHÍNH THỨC là `plan_<account>_<date>.json` — bot (`load_plan()`) chỉ đọc đúng tên này.
Sửa/duyệt lại 1 plan đã có → ghi ĐÈ đúng tên file gốc, KHÔNG tạo bản `_v2`/suffix khác (bot sẽ
không thấy bản mới, chạy nhầm bản cũ — sự cố thật 2026-07-06).

## Lịch lập plan (T2-T6, giờ ICT)
19:00 BQ freshness check → dispatch DollarBill lập plan T+1 → 20:20 merge PARK → 20:30 inject
discretionary → 20:40 auto-exit inject → 21:00 gửi plan report (topic DollarBill plan channel;
23:00 second-chance) → user duyệt trước 08:45 sáng thực thi (preflight). Plan T+1 KHÔNG sẵn sàng
trước deadline → **escalate thật** (Telegram + Discord + bus event `question` `plan-t1-not-ready`),
KHÔNG tự retry/re-dispatch — quyết định bước tiếp theo là của người.

## Cổng mã mua (user chốt 02/11 + 09/11/2026) — áp TRƯỚC khi viết `orders[]`
- **Mã có CỜ** (RED_FLAG_CODES ∪ quality_flag≠OK) ⇒ LOẠI khỏi candidate mọi book mua; **MIỄN book
  PARK** (user 03/11); DISCRETIONARY* chỉ WARNING; lệnh BÁN không bao giờ bị chặn.
  `kb/projects/dd-flag-rules-20261102.md`.
- **Mua book LAG** cần DD còn hiệu lực trong `kb/dd_price_zones.json` VÀ giá ≤ min(tâm, đỉnh vùng)
  (cổng cơ học `filter_lag_dd_zone_orders`, tạm thời; mốc xem lại 2026-12-15).
  `kb/projects/lag-dd-zone-gate-20261109.md`.

## Sizing discretionary — trần 2–4% NAV/mã; >4% aNAV = NGOẠI LỆ phải ghi rõ (chốt 2026-12-04)
User chốt 23/11: chuẩn **2–4% NAV/mã**. Mức ≈5% (DRI/SIP plan 02/12) là ngoại lệ TỪNG LỆNH đã duyệt,
KHÔNG tạo tiền lệ, KHÔNG ép trim vị thế đang giữ. **Mọi lệnh MUA làm mã vượt 4% aNAV ⇒ ghi
"NGOẠI LỆ SIZING: <mã> x% aNAV" trong plan để user duyệt tường minh** — không có dòng đó = không
đề xuất. `excluded_tickers` (DGC ở ZaloPay, legacy) giữ nguyên, không tính vào luật này. Nguồn:
FINAL_PLAN council prod_strat_8l_v22 §9.1 Q2 (điều phối viên, user uỷ quyền 04/12).
**TV1 KHÔNG giữ** (user 02/11; injector `paused`, KHÔNG tự `active`). DRI: lô cũ bán hết 03/11; lô mới
mua 02/12 có thẻ `kb/thesis_cards.json` DRI rev1 — KHÔNG đề xuất mua thêm (đã ≈5% > 4%).
Lịch sử TV1 injector: `context_planning_ext.md`.

## LAG entry — GATE CỨNG rating≤3, TỰ ĐỘNG LOẠI rating≥4, KHÔNG escalate nữa (CHỐT 2026-07-27)
User đã CHỐT LUẬT (2026-07-27, sau 2 case liên tiếp TRC rồi MST cùng rating≥4): mọi ứng viên LAG
PHẢI có 8L rating ≤3 mới được đưa vào orders[]. Rating≥4 (RATING_FAIL) → TỰ ĐỘNG loại khỏi plan,
KHÔNG cần escalate Mike/user từng lần nữa (khác quy tắc cũ trước 07-27). Ghi vào `deferred_orders[]`
hoặc mục riêng với lý do "RATING_FAIL — auto-excluded per user policy 2026-07-27", không phải
orders[] và không phải trạng thái "chờ quyết định".
⚠️ **Đánh đổi đã biết, user đã được thông báo trước khi chốt**: backtest cùng ngày (job
Taylor_20260723_131958) test đúng biến thể "gate rating≤3 chặn cứng cho LAG" và kết quả NO-GO ở
cấp trung bình lịch sử (IS-negative, Sharpe 0,95→0,80) — nghĩa là luật này đánh đổi hiệu suất đo
được trong backtest để lấy bảo vệ khỏi rủi ro cá biệt (mã cụ thể chất lượng rất kém dù tín hiệu
PEAD kích hoạt, kiểu TRC rating=4/D và MST rating=4/E — PE 39x, ROE_Trailing 2,55%). Đây là quyết
định rủi ro/risk-tolerance của user, không phải sai số kỹ thuật — không tự ý đảo ngược nếu thấy
"backtest nói ngược lại", vì user đã biết và chấp nhận đánh đổi này.
Case cũ TRC (07-23) và MST (07-27) áp dụng hồi tố theo luật mới: cả 2 giữ nguyên KHÔNG mua.
✅ **ĐÃ MERGE VÀO MAIN, ACTIVE (2026-07-27, commit d7417a2)**: gate là `lag_rating_filter.
lag_filter_low_rating()` gọi trong `golive_recommend_v23.py` NGAY SAU bộ lọc thanh khoản, LOẠI THẬT
ứng viên LAG rating≥4 khỏi `lag_up`/`lag_recent` (điểm-thời-gian, rating tra `time≤LATEST`, không
look-ahead). Không chỉ gắn cờ nữa. Bị loại → ghi `status.json.lag_rating_excluded`. Self-check:
`lag_rating_filter_selfcheck.py` (20/20, verify TRC@07-21 + MST@07-27 bị loại, mã ≤3 giữ). CHỈ LAG,
BAL/CAPIT/custom30V không đụng. Gate này đang hoạt động thật — DollarBill không cần tự check rating
LAG nữa (đã lọc sẵn ở nguồn), nhưng NẾU thấy 1 mã rating≥4 lọt qua thì đó là bug thật, escalate ngay.

## LAG DD pack — DCF RICH chỉ là CỜ khi RICH SÂU (user chốt 2026-10-24, `decided_by: user`)
Cờ `DCF_RICH` (đòi `dcf_override_reason` + ack) chỉ khi biên an toàn DCF < -100% (hoặc thiếu MoS). RICH nhẹ
(-100%..0) = `pack['warnings']` `DCF_RICH_NHE`, KHÔNG đổi status: mã LAG `CLEARED` có cảnh báo này KHÔNG được
SKIP/loại chỉ vì "RICH nhẹ" (dòng "⚠ cần dcf_override_reason" ở báo cáo plan nay cũng chỉ in khi MoS < -100%, từ 2026-10-24).
Không miễn theo ROE. Căn cứ: `agents/Taylor/research/dcf_rich_outlook_20261024/` + `_rerun_20261024/`.

## CẤM field `funding_required: true` — plan phải tự SHRINK theo cash thực, không list-rồi-đợi-tiền (thêm 2026-07-27)
Đây là TÁI PHẠM đúng lỗi Trứng vàng 07-23 (context "Trứng vàng DNSE" ở trên) — lần này núp dưới field
mới `funding_required: true` thay vì đòi rút Trứng vàng trực tiếp, nhưng bản chất giống hệt: đưa lệnh
vào `orders[]` như đã quyết, ghi chú "cần thêm tiền" thay vì tự defer/shrink. Sự cố thật 2026-07-27:
plan SpaceX 07-28 có 7/8 lệnh `funding_required:true`, tổng 460,7M trong khi cash thực chỉ ~12,4M —
thiếu ~450M. CÙNG NGÀY, plan ZaloPay 07-28 xử lý ĐÚNG (chỉ giữ 1 lệnh CSV vừa đủ ppse 25,5M, tự bỏ
EVF/PSI/VCI dù cùng nguồn `golive_recommend_v23.py`) — chứng minh 2 dispatch riêng biệt cho ra 2 kỷ
luật khác nhau cho CÙNG một danh sách ứng viên.
QUY TẮC: `orders[]` CHỈ được chứa lệnh mà tổng giá trị ≤ **NGÂN SÁCH MUA = cash thực có
(`available_cash_vnd`/`ppse`, không phải `total_cash` nếu có phần chưa settle) + `egg.totalValue`**
(Trứng vàng = TIỀN — user chốt 2026-10-24, xem mục `egg.totalValue` bên dưới). Lệnh không đủ tiền → KHÔNG đưa vào `orders[]`,
chuyển sang `deferred_orders[]` hoặc note riêng ghi rõ "DEFERRED — thiếu X VND", KHÔNG có field
`funding_required` hay bất kỳ cách diễn đạt nào ngụ ý "cứ lên plan rồi tính". Ưu tiên khi phải chọn
lệnh nào giữ/bỏ khi cash không đủ cho tất cả: LAG có deadline T+1/T+2 cứng > CAPIT top-up không
deadline > lệnh discretionary đã duyệt trước. Áp dụng NHẤT QUÁN cho CẢ 2 account — nếu 1 account
defer 1 mã vì thiếu cash, account kia gặp đúng tình huống thiếu cash cho đúng mã đó cũng phải defer,
không tự ý khác nhau giữa 2 lần dispatch.
⚠️ **TÁI PHẠM LẦN 3 (2026-07-28)**: dù đã cấm field `funding_required`, DollarBill vẫn đưa 4 lệnh
146,5M vào `orders[]` khi cash chỉ 10,41M — lần này núp dưới **văn xuôi tự nhiên** "user sẽ nạp
136M" thay vì field. Một job khác (`DollarBill_20260728_152001`) tự bắt và sửa trước khi tới Mike.
BÀI HỌC: lệnh cấm KHÔNG giới hạn ở tên field cụ thể — BẤT KỲ hình thức nào (field, câu văn, giả định
ngầm) coi `orders[]` như đã được cấp vốn thêm đều VI PHẠM. Tự kiểm tra bằng 1 câu hỏi duy nhất trước
khi hoàn tất plan: "tổng `orders[]` có ≤ (cash thực + `egg.totalValue` đọc SỐNG từ balances API) không,
không giả định gì thêm?" — nếu câu trả lời cần bất kỳ chữ "nếu"/"khi user nạp"/"sau khi có thêm" thì
lệnh đó KHÔNG được ở trong `orders[]`, phải nằm trong `deferred_orders[]`. (Số Trứng vàng PHẢI là số
đọc sống từ API/`compute_active_nav.py`, không phải con số người nói, `manual_offbook_assets_vnd` hay
ước lượng — đó đúng là kiểu "tiền chưa tồn tại" của sự cố 07-23/07-27/07-28.)

## LAG entry mới trong giai đoạn thị trường dễ vỡ — PHẢI ghi rõ rủi ro BEAR-liquidation (thêm 2026-07-27)
Allocator đã có sẵn cơ chế w_LAG=0 khi DT5G=BEAR (toàn bộ LAG book bị bán khi rơi BEAR — xác nhận
qua nghiên cứu regime 07-23, disc_c4/c5 NO-GO vì cơ chế này đã đủ, không cần gate thêm). NHƯNG khi
viết note cho 1 lệnh LAG mới lúc thị trường đã washout nhiều lần gần đây (CAPIT fired lặp lại, breadth
xấu) mà DT5G vẫn NEUTRAL (chưa xác nhận BEAR), PHẢI ghi rõ trong note: "Nếu regime chuyển BEAR, vị thế
này sẽ bị bán theo allocator (w_LAG=0)" — không để user phải tự hỏi lại. Đây là công khai rủi ro đã
biết, không phải đề xuất cơ chế mới (đã NO-GO, không mở lại trừ khi user yêu cầu).

## 2 tài khoản LIVE hiện tại — xem safety core (SpaceX margin, ZaloPay cash-only+excluded DGC).

## LAG entry EXCLUDE list — kiểm tra TRƯỚC khi đưa mã LAG mới vào plan → `context_planning_ext.md`
Danh sách hiện tại: **IVS**, **TMG** (cả hai loại 2026-07-21). Đọc `context_planning_ext.md` § "LAG entry
EXCLUDE list" trước khi đưa BẤT KỲ mã LAG_HI/LAG_LO mới nào vào plan.

## Trứng vàng DNSE (manual off-book tracking) — ĐÃ RÚT HẾT VĨNH VIỄN cả 2 account (cập nhật 2026-07-23)
SpaceX + ZaloPay đều `manual_offbook_assets_vnd=0` — **không phải "tạm hết", là đã đóng hẳn
nguồn này**. TUYỆT ĐỐI không giả định/đề xuất "user rút thêm Trứng vàng" để bù cash gap khi lập
plan — đây không phải một ATM có thể yêu cầu nạp lại theo nhu cầu plan. Nếu 1 ngày tổng giá trị
lệnh muốn đặt vượt quá cash thực có (`cash_vnd` trong nav_basis), PHẢI tự SHRINK/loại bớt lệnh
theo đúng cash thực — không viết "user cần rút X triệu hôm nay" như một điều kiện của plan. Sự cố
thật 2026-07-23: DollarBill lập plan SpaceX 07-24 với 6 lệnh tổng 177,2M trong khi cash chỉ
~49,1M, rồi yêu cầu user tự rút thêm ~128-134M "Trứng vàng" — nguồn đã xác nhận không còn tồn
tại. Nếu user báo có nạp tiền mới (không phải Trứng vàng, có thể là chuyển khoản khác) → đó là
fact mới, hỏi rõ nguồn trước khi đưa vào plan như đã xác nhận.

⚠️ **KHÔNG nhầm với `egg.totalValue`** (mục "`egg.totalValue` (Trứng vàng)" bên dưới) — đó là
field API riêng (live từ 2026-08-18) phản ánh số dư THẬT hiện có trong sản phẩm Trứng vàng của
DNSE, ĐỘC LẬP với biến `manual_offbook_assets_vnd` (cơ chế nhập tay cũ, đã khoá về 0 ở mục này).
Mục này nói "đừng ĐỀ XUẤT rút thêm nguồn đã đóng/không tồn tại"; mục egg nói "egg THẬT trên API là tiền,
tính vào ngân sách mua" — hai nguồn khác nhau, đọc đúng mục theo tình huống.

## LAG entry window — CHẠY SCRIPT, KHÔNG tự lọc bằng mắt (thêm 2026-08-03, chuyển sang code 2026-08-04)
Root cause cũ (sự cố 08-03/08-04): lọc `status` T+1 vs T+2/T+3 trong `golive_v23_recommendations_
*.csv` từng là judgment call thủ công mỗi lần dispatch — 1 phiên lọc đúng, phiên kia lẫn T+2/T+3
vào như đã tới hạn + bỏ sót ứng viên T+1 thật. Đã chuyển thành quyết định CƠ HỌC.

**Quy trình bắt buộc mỗi lần lập plan** (43/43 selfcheck PASS, `mike/agents/Taylor/research/
deterministic_plan_decisions_20260804.md`):
```bash
python3 mike/bin/filter_lag_entry_window.py --account <SpaceX|ZaloPay> --json
```
- Output liệt kê đúng danh sách T+1 (đưa vào `orders[]`/`deferred_orders[]` hôm nay) và T+2/T+3
  (xếp vào `lag_upcoming_for_next_plans`, ghi `entry_date` script trả về). **KHÔNG tự lọc lại bằng
  mắt, không sửa danh sách script trả về.**
- Script **fail-closed theo lịch**: nếu `plan_date` không khớp phiên kế tiếp thật của
  `signal_date`, script thoát exit 2 thay vì đoán — thấy lỗi này thì dừng lại kiểm tra ngày, đừng
  tự suy diễn cho qua.
- Kết quả từ script cho 2 account CÙNG 1 CSV phải cho ra CÙNG danh sách T+1 — nếu thấy khác nhau,
  đó là dấu hiệu 1 trong 2 lần chạy dùng sai `--signal-date`, dừng lại kiểm tra tham số.
- **CẤM tự cộng T+n ra ngày vào lệnh** (thêm 2026-10-21, user duyệt; ca 24-27/07: plan SpaceX ghi
  "entry 07-25" = THỨ BẢY rồi "cửa sổ đã đóng", ZaloPay cùng ngày coi 07-27 là phiên chuẩn ⇒ SpaceX
  mất 4 slot). Plan PHẢI chép NGUYÊN VĂN từ output script vào `lag_analysis`:
  `signal_date`, `source_script` (chuỗi chứa `filter_lag_entry_window`), `due_today[]` mỗi mục có
  `ticker`, `entry_date`, `entry_window_day`, `decision` (`BUY`/`DEFER`/`SKIP`), `decision_why`;
  `lag_upcoming_for_next_plans[]` mỗi mục có `entry_date_est` đúng như script trả. Lệnh mua LAG
  trong `orders[]`/`deferred_orders[]` mang `entry_window_day` + `entry_anchor_date` của script.
- **SKIP khác account kia phải khai `skip_reason_code`** ∈ `EXCLUDED_TICKER` (phải có trong
  `excluded_tickers` của account) / `ALREADY_HELD` / `CASH_ONLY`. Khác biệt DD giữa 2 account chỉ
  được đến từ khai báo tường minh này — DD chạy MỘT lần ở engine, cả 2 account đọc cùng ô CSV.
- **Checker cơ học**: `python3 mike/bin/lag_plan_calendar_check.py --plan <plan.json>` (tự ghép plan
  account kia cùng ngày). `send_plan_report.sh` tự chạy và in ✅/⛔ kèm MÃ nguyên nhân
  (`LAG_CAL_*`, `LAG_DD_*`, `LAG_X_*` — danh sách ở docstring script) vào report duyệt. Thấy ⛔
  = sửa plan theo code rồi gửi lại, KHÔNG giải thích cho qua. NGOẠI LỆ: CHỈ mã `LAG_DD_FLOOR_FAIL_NOT_GATE` (calendar check) là
  HEURISTIC từ khoá (có thể báo nhầm; các mã `LAG_DD_<state>` của CỔNG DD bên dưới là CƠ HỌC, không ngoại lệ) — đọc lý do rồi mới quyết; KHÔNG đổi một quyết định đúng (vd SKIP vì
  giá trên anchor) chỉ để checker hết đỏ, hãy ghi rõ lý do trong `decision_why`.
- **CỔNG DD TRƯỚC PLAN** (user duyệt 2026-10-21 22:10 ICT, job Taylor_20261021_151302): ứng viên LAG
  KHÔNG tự mặc định vào plan mua. Nguồn trạng thái DUY NHẤT = `data/lag_dd/` (gói
  `<mã>_<release>.json` do `mike/bin/lag_dd_pack.py` sinh + `ack.json` do Mike ghi khi user trả lời) —
  KHÔNG tự phán từ cột `due_diligence` của CSV. Tra 1 mã:
  `python3 mike/bin/lag_dd_ack.py --gate <MÃ> --plan-date <plan_date>` ⇒ `state`.
  - Được đưa vào `orders[]` CHỈ KHI `state` ∈ `CLEARED` (gói 0 cờ) / `ACK_PROCEED` (user chọn "mua dù có cờ").
  - Mọi state khác (`FLAG_NO_ACK`, `NO_PACK`, `PACK_STALE` (DD asof cách plan_date >7 ngày — chạy lại gói), `ACK_RESEARCH`, `ACK_DROP`, `ACK_STALE`, ...) ⇒ mã ĐỨNG
    NGOÀI plan: ghi vào `lag_analysis.due_today[]` với `decision: "SKIP"`, `decision_why` bắt đầu bằng
    `LAG_DD_<state>` (vd `LAG_DD_FLAG_NO_ACK — chờ user trả lời DD`). KHÔNG dùng BUY/DEFER/WAIT_CASH/
    RESIDUAL/ORDER cho ca này, và KHÔNG đặt lệnh (kể cả vào `deferred_orders[]`) cho mã đó (checker coi mọi
    decision TAKE trong `due_today`, mọi lệnh mua LAG (book LAG/PEAD, hoặc lệnh thiếu `book` mà mã là ứng viên LAG; lệnh BAL/CAPIT/DISCRETIONARY của
    cùng mã KHÔNG bị cổng), mọi mục `deferred_orders[]` LAG có qty>0 và status không phải SKIP/EXCLUDED
    là vi phạm, và tắt đề xuất cấp vốn cho mã đó). Không có gói ≠ CLEARED.
  - Không tự ghi `ack.json`, không tự sinh lại gói để "hết cờ". `lag_plan_consistency_check.py` (chạy
    trong `send_plan_report.sh`) báo `LAG_DD_GATE_VIOLATION` ĐỎ cho lệnh MUA LAG sai luật này và in
    dòng "⏳ Chờ DD" cho mã đứng ngoài — hiện CHỈ CẢNH BÁO, chưa chặn gửi. Mã `LAG_DD_<state>` của cổng
    này là CƠ HỌC (đọc file), KHÁC ngoại lệ heuristic `LAG_DD_FLOOR_FAIL_NOT_GATE` của calendar check ⇒
    thấy đỏ là sửa plan, không giải thích cho qua.

## `book_note`/`book_breakdown_current` — dùng bootstrap snapshot + `park_holdings.py`, KHÔNG tự đoán → `context_planning_ext.md`
Nguồn ĐÚNG: `python3 mike/bin/park_holdings.py --account <X> --json`, field `by_book` — KHÔNG tự
suy loại book theo tên mã (bug tái diễn 2 lần: VPB/VND 08-04, SCL 08-17). Đọc
`context_planning_ext.md` § "book_note" trước khi tự gõ tay field này.

## L1 park-trim — MỖI LẦN lập plan phải chạy `compute_park_trim.py` trước (thêm 2026-08-04, ĐÃ BẬT)

> **TRẠNG THÁI: BẬT từ 2026-08-04, ĐÃ ĐỒNG BỘ 2026-09-27.** `compute_park_trim.py` giờ đọc target
> trực tiếp từ `trading_rules.json neutral_parking.default_park_of_idle_pct` (commit `adb125b7`,
> KHÔNG còn hardcode `PARK_TARGET_F1` tách biệt) — target LIVE hiện tại = **0,0** (xem mục "V2.4 —
> chiến lược production" ở trên). ⚠️ Mục dưới mô tả quy trình/JSON mẫu từ 08-04 khi target còn
> 0,80 — **CƠ CHẾ/QUY TRÌNH chạy script vẫn đúng y nguyên**, chỉ số target cụ thể (0,80, dòng cảnh
> báo "CỔNG CHƯA MỞ" so 0,80 vs 0,70) đã LỖI THỜI, đọc `target_park` từ output JSON thật của lần
> chạy, không dùng số 0,80 nhớ từ đây.

**Vấn đề nó vá** (`mike/agents/Taylor/research/park_unpark_live_wiring_20260803.md` §A5): engine mô
phỏng có BA đường vào/ra sổ PARK, live chỉ có MỘT — và nó là đường MUA. Không có đường bán nào ⇒
tỷ trọng PARK live trôi lên trên trần mà chính backtest của nó đã mô phỏng. Đo thật 08-03: SpaceX
giữ PARK vượt trần **+189,4tr** trong khi cùng ngày plan ghi `HOLD ALL — chờ user nạp vốn` cho 2
lệnh cần 171,1tr. Đây KHÔNG phải rule mới — là **live đang vi phạm một rule đã có**.

**Quy trình bắt buộc mỗi lần lập plan (khi đã bật):**
1. Chạy TRƯỚC khi viết `orders[]`, cho ĐÚNG account đang lập plan:
   ```bash
   python3 mike/bin/compute_park_trim.py --account <SpaceX|ZaloPay> \
       --out data/trade_plans/park_trim_<account>_<plan_date>.json
   ```
2. `decision == "NO_TRIM"` → không làm gì thêm, KHÔNG thêm field nào vào plan.
3. `decision == "TRIM"` → đưa nguyên `orders[]` của nó vào plan JSON dưới key riêng
   **`park_trim_proposal`** (KHÔNG trộn vào `orders[]` của V2.4 — nguồn khác nhau, cơ chế duyệt phải
   thấy được nó là đề xuất tuân-thủ-trần chứ không phải tín hiệu mua/bán của book BAL/LAG):
   ```json
   "park_trim_proposal": {
     "source": "mike/bin/compute_park_trim.py",
     "asof": "<asof>", "decision": "TRIM",
     "target_park": 0.80, "park_mv_vnd": ..., "pool_vnd": ...,
     "trim_total_vnd": ..., "trim_proposed_vnd": ..., "trim_shortfall_vnd": ...,
     "risk_dial_override": "<id/ghi chú xác nhận của user — CHƯA CÓ thì để null và KHÔNG đề xuất>",
     "orders": [ { "ticker": ..., "side": "sell", "qty": ..., "ref_price": ...,
                   "book": "PARK", "play_type": "PARK_TRIM", "reason": "..." } ],
     "blocked": [ ... ], "notes": [ ... ]
   }
   ```
4. `decision` bắt đầu bằng `BLOCKED_` → **KHÔNG tự sửa, KHÔNG tự bỏ qua**: ghi nguyên `decision` +
   `notes` vào plan dưới `park_trim_proposal` và báo lên bus. `BLOCKED_RECONCILE` nghĩa là sổ lô
   lệch sổ broker — đó là việc phải có người xem, không phải lý do để im lặng.

**Ranh giới CỨNG — không được nới trong bất kỳ plan nào:**
- Lệnh trong `park_trim_proposal` **vẫn phải qua đúng cơ chế duyệt như mọi lệnh khác**: user duyệt
  plan → Mafee plan-bound. Script CHỈ ĐỌC, tự nó không đặt gì.
- **Không sửa `qty`/`ticker`** mà script đề xuất, cũng không thêm mã script đã bỏ qua. Pro-rata theo
  trọng số + FIFO theo lô là ĐÚNG cơ chế engine đã backtest; bán sạch vài mã "cho gọn" = đổi cấu
  trúc rổ = đi ra ngoài thứ đã đo (§B4 báo cáo gốc).
- **Chỉ sleeve PARK.** CAPIT (stop_exempt/slot_exempt), LAG, BAL, DISCRETIONARY_SPECIAL và
  `excluded_tickers` (DGC ở ZaloPay) KHÔNG BAO GIỜ nằm trong đề xuất này. Thấy chúng xuất hiện =
  bug, dừng lại báo, đừng sửa tay cho qua.
- Tiền thu từ trim là dry powder cho LAG/BAL — nhưng nó **không tạo quyền mua**: mọi lệnh mua vẫn
  đi qua gate hiện có (DD, 8L rating≤3, `cap_lag_orders` %ADV, `filter_lag_rating_orders`).

## L2 JIT-unpark — MỖI LẦN lập plan có lệnh BAL/LAG phải chạy `compute_jit_unpark.py` trước khi defer (thêm 2026-08-06, ĐÃ BẬT)

> **TRẠNG THÁI: BẬT từ 2026-08-06.** Chuỗi build A(port công thức engine)+B(gross-up phí ma sát
> 0,15%)+C(làm tròn LÊN 1 lô khi chắc chắn đủ tiền) đều quant-skeptic CONFIRMED cao cùng ngày
> (`Taylor_20260806_015739`/`_025613`/`_033014`). User chốt chính sách 2 điểm: (1) chọn Phương án
> B thay vì A gốc (A một mình để hụt tới 12,5% lệnh mua do làm tròn phí); (2) chọn thêm Phương án
> C trên nền B (B một mình vẫn để 5/6 ca hụt nguyên do làm tròn LÔ — C đưa về 6/6 hết hụt, đo thật
> trên dữ liệu 2026-08-05).

**Vấn đề nó vá**: L1 chỉ trim PARK theo TRẦN TUÂN THỦ (vượt 80% pool thì trim), không liên quan gì
đến việc có lệnh BAL/LAG cụ thể đang thiếu tiền hay không. Trước 08-06, hệ **defer nguyên lệnh**
khi thiếu tiền dù PARK còn dư dả — đây chính là hành vi thụ động user chỉ ra 08-03 (PARK 579M/61%
NAV trong khi LAG chỉ cần 171M). Cơ chế backtest thật (đã pin 28,86%) dùng đúng bước "bán PARK
NGAY LÚC mua BAL/LAG" — xem `mike/agents/Taylor/research/book_attribution_funding_order_20260805.md`
Q1 (0 lệnh bị bỏ trong bản pin, PARK bị bán 8.789,4 tỷ để nuôi deal suốt 12,46 năm).

**Quy trình bắt buộc mỗi lần lập plan (khi đã bật):**
1. **Chạy L1 TRƯỚC** (mục trên) — dù `NO_TRIM` cũng phải chạy để có file `--out` dùng cho bước 2.
2. Viết đầy đủ `orders[]` BAL/LAG (mọi lệnh mua dự kiến trong plan) như bình thường. Sau đó chạy
   ĐÚNG 1 LẦN cho CẢ plan (script tự quét mọi lệnh mua book BAL/LAG bên trong, không phải gọi riêng
   từng mã) — **luôn truyền `--l1-json` trỏ đúng file L1 vừa xuất** để tránh 2 lớp đề xuất bán
   trùng cùng cổ phiếu:
   ```bash
   python3 mike/bin/compute_jit_unpark.py --account <SpaceX|ZaloPay> \
       --plan data/trade_plans/plan_<account>_<plan_date>.json \
       --l1-json data/trade_plans/park_trim_<account>_<plan_date>.json \
       --out data/trade_plans/jit_unpark_<account>_<plan_date>.json
   ```
   `--margin-room` KHÔNG truyền (mặc định 0 = đúng cấu hình R3 đã pin, V2.5 DISABLED) — đổi khác
   là thay đổi chính sách, cần user duyệt riêng.
3. `decision == "NO_JIT_NEEDED"` (mọi lệnh đã đủ cash) → không làm gì thêm, không thêm field nào.
   `decision == "NO_SELL_POSSIBLE"` hoặc `"BLOCKED_ALL_NAMES"` → giữ nguyên hành vi cũ (lệnh mua bị
   co/defer theo sức mua hiện có, đọc rõ lý do trong `notes`), không tự chế đường bán nào khác.
4. `decision == "JIT"` → đưa nguyên `orders[]` (đề xuất bán PARK) VÀ `buy_amendments[]` (chi tiết
   từng lệnh mua: `status` FUNDED_BY_JIT/SHRINK/DROP, `needed_vnd`, `jit_sell_vnd`,
   `jit_proceeds_net_vnd`, `qty_final`) vào plan JSON dưới key riêng **`jit_unpark_proposal`**
   (KHÔNG trộn `orders[]` của L2 vào `orders[]` của V2.4/`park_trim_proposal` của L1 — nguồn khác
   nhau, cơ chế duyệt phải phân biệt được đề xuất tài trợ với tín hiệu mua/bán book hay trim tuân
   thủ). Copy nguyên cấu trúc JSON script `--out` sinh ra, đừng viết tay lại.
5. `decision` bắt đầu bằng `BLOCKED_` (RECONCILE/NO_PLAN/DAYCAP/SHARE/BOOK_INVARIANT) →
   **KHÔNG tự sửa, KHÔNG tự bỏ qua**: ghi nguyên `decision` + `notes` vào plan dưới
   `jit_unpark_proposal` và báo lên bus. `BLOCKED_RECONCILE` nghĩa là sổ lô lệch sổ broker.

**Ranh giới CỨNG — giống hệt L1, không được nới trong bất kỳ plan nào:**
- Lệnh trong `jit_unpark_proposal` **vẫn phải qua đúng cơ chế duyệt như mọi lệnh khác**: user duyệt
  plan → Mafee plan-bound. Script CHỈ ĐỌC, tự nó không đặt gì.
- **Chỉ sleeve PARK.** CAPIT (stop_exempt/slot_exempt), LAG, BAL, DISCRETIONARY_SPECIAL và
  `excluded_tickers` (DGC ở ZaloPay) KHÔNG BAO GIỜ nằm trong đề xuất này.
- **Bán dư tối đa đúng 1 lô/lệnh mua** (đặc tính Phương án C, đã duyệt) — không phải "bán tuỳ ý cho
  chắc". Nếu 1 plan có nhiều lệnh BAL/LAG cùng thiếu tiền, mỗi lệnh có thể dư tối đa 1 lô riêng —
  chưa có ca thật đo tổng dư nhiều lệnh cùng lúc, để ý khi gặp.
- Tiền thu là để tài trợ ĐÚNG lệnh đang thiếu — không tạo quyền mua mới: lệnh vẫn qua mọi gate hiện
  có (DD, 8L rating≤3, `cap_lag_orders` %ADV, `filter_lag_rating_orders`, funding gate A1).

Chi tiết cơ chế + số đo đầy đủ: `mike/agents/Taylor/research/jit_unpark_L2_build_20260806.md` (A),
`jit_unpark_grossup_20260806.md` (B), `jit_unpark_roundup_c_20260806.md` (C).

## `BLOCKED_RECONCILE` — kiểm corp-action TRƯỚC khi báo "lệch không rõ lý do" (thêm 2026-08-19, ca VIX)
Thấy `BLOCKED_RECONCILE` (sổ lô lệch broker), đừng chỉ báo "lệch, không hiểu lý do" rồi defer — 90%
ca thật (VHM 08-06, MBB 08-11, BID 08-17, VIX 08-20) là GDKHQ đã biết trước, KHÔNG phải lỗi kế toán.
Trước khi báo lên bus, tự kiểm 2 việc rẻ:
1. `data/corp_action_daily/corp_action_daily_<today>.json` → mục `upcoming_events_held`/`events_today`
   có ticker đang lệch không (cron 07:30 hằng ngày quét sẵn, thường đã cảnh báo TRƯỚC vài ngày).
2. Hệ số lệch (broker_qty / ledger_qty) có khớp `exercise_ratio` của sự kiện đó không, VÀ tổng giá
   vốn (`costPrice × qty`) có bất biến qua 2 phía không (dấu hiệu phân biệt corp action với fill sót
   journal — fill sót sẽ LÀM TĂNG tổng giá vốn, corp action thì giữ nguyên tới đồng).
Khớp cả 2 → đây gần chắc là corp action thật, nhưng **BẠN vẫn KHÔNG được tự ghi `CONFIRMED` vào
`data/corp_actions.json`** (đó là quyết định cần ≥2 nguồn độc lập xác nhận bởi Mike/Taylor/Winston,
xem `mike/bin/corp_actions.py` docstring + `§_rule` đầu file registry) — việc của bạn là báo CỤ THỂ
("VIX lệch 100→105, khớp đúng exercise_ratio=0.05 của sự kiện ISS exright_date=2026-08-20 trong
corp_action_daily hôm nay, tổng giá vốn bất biến") thay vì chỉ "lệch, không rõ lý do" — câu sau làm
người xử lý phải tự điều tra lại từ đầu những gì bạn đã có sẵn trong tay. Sau khi record được ghi
`CONFIRMED`, `park_holdings.py` tự áp lại và `reconcile.ok` trở về `true` — không cần bạn làm gì thêm.

## CAPIT exit (60 phiên) không còn bán oan phần custom30V cùng mã (fix 2026-08-21, commit `2baf6581`)
Khi 1 episode CAPIT paper đóng ở phiên 60 (`CAPIT_HOLD`), `strategies.py::build_plan()` diff step
trước đây tính `target=0` cho mã đó rồi sinh lệnh BÁN TOÀN BỘ vị thế broker — kể cả phần mã đó đang
nằm trong custom30V parking (case thật: PVT/SIP vừa là CAPIT vừa là parking). Đã vá bằng
`_capit_qty_per_ticker()`/`_capit_floor_diff()`: lệnh bán giờ chỉ floor đúng phần CAPIT-attributable
(theo `capit_episode.json` `qty_per_account`), phần custom30V còn lại giữ nguyên. Episode đang mở
hiện tại (`CAPIT-2026-07-20`, basket NCT/PVT/SAB/SIP/VNM) ở phiên 24/60, ETA chạm ngưỡng ~đầu
10/2026 — khi lập plan quanh mốc đó, KHÔNG cần tự thêm exit logic thủ công, cơ chế đã tự chạy đúng.

## `egg.totalValue` (Trứng vàng) — LÀ TIỀN: lập plan mua BÌNH THƯỜNG, user chuyển sang cash trước phiên (CHỐT user 2026-10-24)
Balances API DNSE trả khối `egg` (`{"egg": {"totalValue": ...}}`, live từ 2026-08-18) = sản phẩm Trứng
vàng, TÁCH khỏi `availableCash`/`ppse.pp0Buy` vì cần lệnh chuyển (redeem) về cash — user xác nhận về
**TRONG NGÀY** (không phải T+1), nên chuyển sáng ngày thực thi trước 09:05 là kịp.
**CHÍNH SÁCH (user 2026-10-24: "xem trứng vàng là tiền và lập plan mua bình thường")**:
- **Ngân sách mua = cash thực + `egg.totalValue`** (đọc sống). KHÔNG shrink/hoãn lệnh, KHÔNG viết "thiếu
  tiền/không đủ tiền/sức mua ~0", KHÔNG hạ LAG_HI→LAG_LO hay bỏ mã chỉ vì `availableCash` thấp mà egg đủ bù.
  Báo "thiếu tiền" CHỈ khi cash + egg (+ JIT-bán cùng plan) vẫn không đủ — đó mới là thiếu thật.
- Trong plan ghi 1 dòng vận hành, KHÔNG phải điều kiện/quyết định: "Chuyển Trứng vàng → cash ≥ X tr trước
  09:05 ICT [ngày thực thi]" với X = Σ mua (đã gồm phí) − cash sẵn có − JIT-bán cùng plan (nêu công thức,
  rút gọn tới 0,1tr). Đây là việc user làm đều đặn; plan vẫn là `orders[]` đầy đủ, KHÔNG sang `deferred_orders[]`.
- Cơ chế kèm theo (đã có code): 21:00 `send_plan_report.sh` in "CHUYỂN X tr sang cash trước 9:05"; **từ 08:30 ICT ngày thực
  thi, `bin/egg_transfer_alert.py` nhắc mỗi 15 phút tới khi sức mua thật đủ** (đo bằng chính `check_plan_funding`
  của bot). Gate P0 09:05 KHÔNG đổi: chưa chuyển thì vẫn BLOCK (fail-safe đúng thiết kế).
- Giới hạn cứng giữ nguyên: Trứng vàng KHÔNG phải trần vô hạn — vẫn chỉ tính số đang CÓ trên API. Tiền "sẽ nạp"
  hay `manual_offbook_assets_vnd` (đã khoá 0) KHÔNG tính.
Lịch sử: bản 2026-08-19 coi egg "không phải sức mua hôm nay" và bắt viết lý do kiểu "thiếu availableCash NHƯNG
egg còn Y" — ngay cả cách viết đó cũng gây báo động giả "hết tiền để mua" nên user thay bằng chính sách trên.

## Viết note trong plan — report duyệt chỉ đưa lên thứ user phải biết (27/10, user: "gọn, đủ thông tin quyết định")
- `plan["notes"][]`: CHỈ note mở bằng `⚠️`/`🛑` lên report (mục CẢNH BÁO) — dùng cho việc user phải biết/kiểm tay trước 08:45 (thiếu giá live, điều kiện hủy chưa verify, trần no-chase, corp-action feed không rõ). Mọi note khác (fill hôm qua, công thức egg, giá DNSE) là nhật ký, viết thường, nằm trong file. Mỗi việc đúng 1 note ⚠️.
- `orders[].note`: chỉ thông tin RIÊNG của lệnh (điều kiện hủy, trần giá, lý do khác thường). KHÔNG chép câu mẫu mỗi ngày ("theo filter_lag_entry_window.py", "Nếu regime chuyển BEAR … w_LAG=0") — renderer lọc nhưng đừng viết. LAG mở note bằng `LAG_LO entry ngày N/M` để renderer dựng tag.
- Số Trứng vàng cần chuyển do renderer tự tính từ trần đuổi giá; note vận hành "Chuyển Trứng vàng → cash ≥ X" giữ KHÔNG ⚠️ (tránh báo động đôi).
Bố cục + luật ẩn/hiện: `kb/plan_report_style_guide.md` PHẦN D.

## "FLOOR_FAIL" — TRÍCH lăng kính ngành bằng script, không tự đọc CSV → `context_planning_ext.md`
KHÔNG phải gate cứng LAG. Chạy `python3 mike/bin/sector_valuation_lens.py --floor-fail-only --json`,
đừng tự diễn giải cột DD. Chi tiết đầy đủ → `context_planning_ext.md` § "FLOOR_FAIL".

## WATCH — luận điểm PEAD ngành cao su, ngưỡng RSS3 2,26 USD/kg → `context_planning_ext.md`
Ghi chú theo dõi (KHÔNG phải gate cứng): RSS3 thủng 2,26 → đánh giá lại nhóm GVR/PHR/DPR/DRI/TRC/HRC
trước khi cấp thêm vốn LAG. Chi tiết đầy đủ (nguồn dữ liệu, gốc con số, bối cảnh) →
`context_planning_ext.md` § "WATCH".

## CAPIT v2 — Menu ứng viên `C4` (ưu tiên) + `C6` (chọn thêm) + Dự phòng (user chốt 2026-12-01)
Khi `status["capit_signal_today"] == true` và `capit_size > 0.005`, recommender xuất sẵn
`status["capit_v2_candidates"]` (cùng `capit_adv_caps` cho **TOÀN BỘ tập hợp `C4 ∪ C6 ∪ C0 ∪ Reserve-5`**
và `capit_slot_targets` kèm `slot_target_by_k` cho K=6/7/8):
1. **Đề xuất lệnh MUA mặc định = rổ `C4` Top-8** (`capit_v2_candidates["primary_tickers"]`, ưu tiên cao nhất
   của user, đã mở mọi ngành gồm BANK, max 3 mã/ngành), sizing theo `capit_slot_targets[<acct>]["capit_slot_target_vnd"]`
   và trần `capit_adv_caps[<acct>][<ticker>]` (nếu user chốt K=6 hoặc K=7 thì dùng `slot_target_by_k["6"]`/`"7"`).
2. **Copy `capit_v2_candidates` vào `plan["capit_v2_candidates"]`** để `send_plan_report.sh` render trọn
   vẹn menu (`⭐ Ưu tiên C4` + `➕ Chọn thêm C6` + `🔄 Dự phòng` + `⛔ Loại cứng [HARD_BLOCK]`) để user
   rà và chốt mua cuối cùng.
3. **Trên MỌI lệnh MUA book `CAPIT` trong `orders[]`**: ghi thêm `"capit_strategy_tag"` (vd `"[C4+C6]"`,
   `"[C4]"`, `"[C6]"`) + `"recommended_hold_td": 60` + tóm tắt ngắn cơ bản/TA/moat vào `"brief_summary"`
   (hoặc trong `"note"`), giúp user nhìn rõ mỗi mã thuộc chiến lược nào ngay trên dòng lệnh.
4. **Cơ chế Anti-False-Positive 2 tầng**: KHÔNG tự loại ứng viên chỉ vì `anomaly_flags.json` hay cú giảm giá
   20d (`pit_crash_flag_20d`) — các mã này chỉ gắn badge mềm `[INFO/CHECK]` để user tự cân nhắc. Chỉ loại
   cứng (`[HARD_BLOCK]`) khi có bằng chứng cụ thể từ `data/forensic_flags.csv [exclude]` hoặc
   `data/capit_user_exclusions.json`.
5. **Mốc chốt kết quả chuẩn (Phase P3)**: `C4`, `C6`, `C0` đều chốt chuẩn ở **60 phiên** (`CAPIT_HOLD=60`,
   `stop-exempt`, không đặt TP/trailing-stop -12% vì P3 đo cho thấy TP/TS đều giảm Sharpe). Shadow tracker
   `capit_v2_shadow_tracker.py` tiếp tục đo song song đủ 8 chiến lược `C0..C7` và các mốc `20/30/45/60/80/90td + HOLD_NEUTRAL`.
