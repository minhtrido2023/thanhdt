---
kind: project
status: ARCHIVED
title: "knowledge-park-history-20261205"
owner: Mike
updated: 2026-12-05
---

# Lịch sử park + DSR/PBO annex cũ (chuyển nguyên văn từ KNOWLEDGE.md §1, 2026-12-05) — SUPERSEDED

- *(Lịch sử)* NEUTRAL parking: production ở 0,30 (30 mã, cap 0.10, park = 30% của idle pool,
  **2026-09-27→2026-09-30, đã SUPERSEDED bởi park=0 ở trên**) — **+1.06pp CAGR** (23.43% park=30% vs 22.37% park=0; và ở 30% parking làm **TỐT hơn** DD −16,1%→−14,4% + Calmar 1,39→1,63, KHÔNG còn đảo dấu rủi ro như ở 70%). ⚠️ 0,30 vs 0,0 **không phân biệt được bằng dữ liệu** (paired block bootstrap P=0,479) — 0,30 là sở thích rủi ro user chốt. *Số cũ @park 0,7 (SUPERSEDED làm production, giữ làm lịch sử):* **+2.05pp CAGR** (24.42% park=70% vs 22.37% park=0, cùng lệnh pin, đổi đúng 1 biến `PARK_STATES`; self-check 0 VND cả 2 chân). ⚠️ **"+7.4pp Full" SUPERSEDED** — lệnh gốc của số đó KHÔNG tồn tại trong registry (grep chỉ ra 3 chỗ trích dẫn lại); ở chân return LỖI delta là +6,49pp ⇒ **~2/3 của "+7,4pp" là return giả từ tăng trưởng số CP**. ⚠️ **Chiều rủi ro ĐẢO DẤU**: parking làm Sharpe 1.95→1.69, DD −16.1%→−18.8%, Calmar 1.39→1.30 ⇒ parking mua ~2pp CAGR bằng cách làm xấu MỌI chỉ tiêu risk-adjusted. Câu "phần tin cậy nhất" KHÔNG còn đứng trên cơ sở risk-adjusted — **giữ/bỏ/hạ parking là quyết định của user**, Taylor không tự đảo.
- **(30, 0.15) là OVERFIT** — walk-forward bác.
- Bull parking: chỉ bật khi NAV ≥150B. Custom30B bull-sleeve FAIL walk-forward, không hạ NAV threshold.
- **NEUTRAL parking target = 30% của idle pool, ở MỌI mức NAV** — user chốt **2026-09-27 15:48 ICT**
  (`ae81bd47`): `trading_rules.json neutral_parking.default_park_of_idle_pct=0.30` +
  `golive_recommend_v23.py:99 ETF_PARK={3:0.30}`. Căn cứ: lưới 12 mức 27/09 cho **plateau 0-30%**, mọi
  mức ≥40% bị loại ở cả 3 ngưỡng rủi ro (bootstrap DD 5th @0,8 = −32,0% vs @0 = −24,0%).
  🚨 **RAIL BÁN CHƯA ĐỔI**: `mike/bin/compute_park_trim.py:170 PARK_TARGET_F1 = 0.80` là **hardcode**,
  KHÔNG đọc `trading_rules.json` (0 code path đọc field đó) ⇒ hệ đang **mua tới 30% nhưng chỉ trim khi
  vượt 80%**; sổ PARK ~80% pool của SpaceX sẽ không được đưa về 30% cho tới khi rail này được duyệt đổi
  (registry mục (quinquies) §6-§7). *Lịch sử: 0.70 (v2.1) → 0.80 (2026-08-04, v2.3) → 0.30.*
  80% thắng Calmar cả dải trong 3 mức so sánh cùng vintage `universe_pit`/`LAG_ADV_BASIS=price`:
  70%=CAGR 28,86%/Sharpe 1,90/DD−17,8%/Calmar 1,62 · **80%=29,85%/1,87/−18,3%/Calmar 1,63** (đỉnh) ·
  85%=30,51%/1,86/−18,9%/1,62 (nguồn: `agents/Taylor/research/park_wiring_two_options_20260804.md`).
  ⚠️⚠️ **CẢ BA SỐ NÀY SUPERSEDED 2026-09-27** — đo trên chân return LỖI, nên **xếp hạng Calmar
  1,63 vs 1,62 (biên 0,01) mà quyết định 80% dựa vào KHÔNG còn được chứng minh**. Ở pin mới, parking
  làm XẤU Calmar (1,39 park=0 → 1,30 park=70%), tức chiều của cả họ đã đổi. Số chạy lại cho 70/80/85%:
  ĐÃ CHẠY LẠI 2026-09-27 trên main (cùng lệnh pin, đổi đúng 1 biến, self-check 0 VND):
  **0%=22,37/1,95/−16,1/Calmar 1,39 · 70%=24,38/1,69/−18,8/1,30 · 80%=24,66/1,64/−19,8/1,24 ·
  85%=24,57/1,60/−20,5/1,20** ⇒ **Calmar ĐƠN ĐIỆU GIẢM theo park%; "đỉnh Calmar ở 80%" KHÔNG CÒN
  TỒN TẠI.** CAGR vẫn đỉnh ở 80% nhưng chỉ +0,28pp so với 70% trong khi DD xấu thêm 1,0pp.
  ⛔ **`trading_rules.json` v2.3 GIỮ 0.8, KHÔNG tự đổi** — đây là câu hỏi mở cho user (giữ 80% /
  hạ 70% / xét lại parking từ gốc). Chi tiết + caveat: `data/results_registry.md` mục
  "2026-09-27 (bis) ... §7".
  Muốn park≠0.30 (mặc định mới) bắt buộc `risk_dial_override` (2 field: `risk_dial_confirmed_by_user` +
  `risk_dial_warning_acknowledged`) — thiếu 1 trong 2 thì Mafee tự block plan.
  - *Lịch sử (SUPERSEDED bởi 80% ở trên, giữ làm bối cảnh):* quyết định 70% gốc (thay 93.8-94.7%
    go-live không qua backtest) đến từ full 2-book NAV backtest job `Taylor_20260703_130720`
    (quant-skeptic CONFIRMED). Sweep NAV nhỏ 07-09 (`Taylor_20260709_012737`) cũng đo trên baseline
    70% — kết luận "giữ park thấp ở NAV nhỏ" của sweep đó KHÔNG tự động áp cho baseline 80% mới,
    chưa có sweep NAV-nhỏ nào re-run trên F1.


## DSR/PBO annex trước khi có DSR_FAMILY_MANIFEST (SUPERSEDED)
- **DSR/PBO annex (chạy lại 2026-09-27, `dsr_pbo_annex.py`):** **DSR 1.0000** (vẫn ≥0.95 ⇒ KHÔNG red flag), **PBO 0.3993** (cũ 0.2088), ann-SR 1.622 (cũ 1.829). ⚠️ PBO tăng **KHÔNG do bug return** — đo bằng cách chạy annex 2 lần trên CÙNG họ 477 CSV chỉ đổi ledger R3: PBO = 0.3993 ở cả hai (CSCV tính trên ma trận HỌ, không dùng R3 làm đầu vào). Toàn bộ +19pp đến từ **họ trial nở 80 → 477** vì `family_paths()` là glob động ⇒ mỗi backtest R&D mới tự nhập họ. ⇒ **PBO/DSR đã pin KHÔNG tái lập được theo thời gian; muốn so sánh phải pin danh sách file (`family_manifest`) — CHƯA LÀM, chờ user/Mike quyết.** PBO 0.40 còn 0.10 là tới mốc "ưu tiên config robust-trung vị".
