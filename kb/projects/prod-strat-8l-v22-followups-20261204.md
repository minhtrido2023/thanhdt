---
kind: project
owner: Mike
status: "open"
updated: 2026-12-04
title: "Backlog follow-up FINAL_PLAN council prod_strat_8l_v22 — hạn ≤ 2027-01-15"
---
# Backlog follow-up — FINAL_PLAN council prod_strat_8l_v22 (điều phối viên duyệt 04/12/2026)

Hạn chung: **≤ 2027-01-15** (trước khi khai báo lệch MBB hết hạn 2027-01-31). Plan: `agents/Mike/council/prod_strat_8l_v22_20261203/FINAL_PLAN.md` §9.

| # | Việc | Owner | Hạn | Trạng thái |
|---|---|---|---|---|
| F1 | `broker_qty_invariant()` kiểm CHIỀU NGƯỢC: broker giữ ≥1cp mà sổ = 0 (lệnh MUA tay khi cron `collect_order_history` lỡ) — bổ sung hoặc chứng minh nhánh legacy/coverage đã phủ, ghi docstring | Mike | 2027-01-15 | mở |
| F2 | Helper khử trùng journal-rights DÙNG CHUNG (park_holdings._fill_deltas, daily_nav_snapshot.net_fills_between, exdate_frame.net_fills_journal_and_broker, verify) + selfcheck park_holdings ⇒ rồi mới chuyển MBB sang `rights_subscription` (nháp: `exec/deferred/rights_subscriptions_MBB.json`), gỡ khai báo lệch | Mike/Taylor | 2027-01-15 | mở |
| F3 | `mbb_rights_tradeable_watch.py:64` nhắc theo hạn mới 2027-01-31 (đang ghi 30/11, `stale_alerted` một lần) | Mike | 2027-01-15 | mở |
| F4 | Bộ đếm "phiên giữ" báo cáo ngày ZaloPay không reset sau khi bán hết (DRI "78 phiên từ 11/08") ⇒ nhắc "chờ ý kiến PM về exit" sai | Mike | 2027-01-15 | mở |
| F5 | Thẻ FPT: sổ giá DD rev2 03/12 đổi tâm 57.312 → 52.766 ⇒ `thesis_cards_selfcheck` đỏ 4 mục (có từ trước 04/12) — cần thẻ FPT rev+1 hoặc `dd_ref.stale_reason` (quyết định nội dung, trình user/điều phối viên) | Mike/Taylor | trước mốc FPT-M3..M6 10/12 | **XONG 04/12** — FPT rev4 (dd_ref 03/12 rev2 CONFIRMED + chấm M1/M2), VGS rev5 (dd_ref rev9 CONFIRMED), NNC rev4 (`stale_reason`: rev8 FIXED_UNVERIFIED); 2 selfcheck thẻ hết phụ thuộc trạng thái sống ⇒ 100% PASS 3 TZ |
| F6 | Bước 0.3: sửa docstring/mô tả `regime_size` (`golive_recommend_v23.py:19,1669`) cho đúng khi tiện chạm file — điều phối viên chốt (a) giữ code | Mike | khi chạm file | mở |
| F7 | Gỡ 2 dòng cron ONE-SHOT `lag_dd_zone_review_20261215/refresh.py` sau 15/12 | Mike | 2026-12-16 | mở |
| F8 | Bước 2.1a: `mike/data/bank_aq_quarterly_2026Q3.csv` (sha Đợt 2 `8c5fc833…`, 24 mã IU) **quant-skeptic CONFIRMED vòng 2** (04/12). TRƯỚC khi nối bất kỳ consumer nào: làm 5 việc phía consumer trong registry `kb/data_registry/fundamentals/bank_aq_quarterly_2026q3.md` (NIM fallback/loại trục đồng đều p4:409-411, BANK_AQ_STALE theo bank_quarter p4:600, p6:512 tail(1), nhãn nguồn lag_dd_pack:308 — R1 arch-reviewer). Đợt 2 (điều phối viên chốt 04/12) = **6 mã IU BANK còn lại của 24 mã IU (gồm PCB)**, KHÔNG OCR 3 mã ngoài IU trừ khi có lý do kỹ thuật | Taylor (+arch-reviewer) | trước khi chuyển consumer | **phần 1 XONG 04/12** — consumer `lag_dd_pack` merge main `dab4945dc` (data+registry `e5522ae94` trước), arch-reviewer r3 CONFIRMED, selfcheck main 74/74 mutant ×TZ + snapshot ALL_PASS. CÒN: phần 2 Pillar2 (p4:409-411 NIM, p4:600 stale, p6:512) = đề xuất `agents/Taylor/research/bank_aq_ocr_2026q3/F8_PART2_PILLAR2_PROPOSAL.md`, chưa làm. Nit r3 (không chặn): `lag_dd_pack.py:374` `_q_end(*yq) > today` nên `>=` (chỉ ngày cuối quý, fallback an toàn); quyền 0600 từ `mkstemp` của build; `BASE` hardcode trong build script |
| F9 | Lưu ý quant-skeptic r2 (không chặn): đối chiếu STB (dự phòng −9,3T) và EIB (dư nợ −19%) với thuyết minh biến động dự phòng/cho vay trước khi đọc là tín hiệu tín dụng; tuỳ chọn back-verify SHB 2025Q3/2026Q1 để xác nhận luật vintage FiinPro | Taylor | 2027-01-15 | mở |
| F10 | NNC: khi skeptic chốt sổ giá rev8 (tâm 55.394) CONFIRMED ⇒ lập NNC rev5 đồng bộ `dd_ref`, bỏ `stale_reason` | Taylor/Mike | khi có verdict | mở |
| F11 | Bom hẹn giờ `WorkingClaude/sync_bq_cache.py:97,120,139,153` `chunk_years: list(range(2013, 2028))` (bảng LÕI) ⇒ từ 01/2028 cache lõi ngừng tải năm mới (Winston phát hiện khi làm 1A.1; bảng flow optional đã tính theo năm hiện tại +1). Đổi sang năm động như nhánh flow, kèm selfcheck mốc 2028-01-02; chạm cache bot ⇒ arch-reviewer | Winston | trước 2027-12-01 | mở |
| F12 | `WorkingClaude/trading_bot/vn_market.py::is_holiday` THIẾU Tết 2026 (7 ngày) và 2027 (3 ngày) — arch-reviewer 1A.2 r2 phát hiện 04/12. ĐƯỜNG TIỀN (lịch bot giao dịch) ⇒ mở việc riêng, sửa + selfcheck ngày Tết, arch-reviewer + user duyệt; 1A.2 đã né bằng lịch phiên QUAN SÁT từ bq_cache, không sửa vn_market | Winston/Taylor (+arch-reviewer) | trước Tết 2027 (~2027-01-25) | mở |
| F13 | Bước 2.1b ĐÃ ÁP 04/12 14:11 ICT bằng CACHE VCI (VCI `Company` lỗi KeyError('data')) — user: "ưu tiên VCI thật, cache dùng tạm". Khi VCI hồi: chạy `apply_bank_lens_q3.py` (dry-run → so file prod hiện tại thay vì wd_B; cần sửa preflight sha vì prod đã là bản B), kiểm `loanG_basis = 2025-Q4->2026-Q3` + PB sống (hiện PB mang từ lens 08-28), áp NGOÀI 18:30–20:00. Registry `kb/data_registry/rating-8l/bank_lens_v3.md` mục REFRESH 2026-12-04 | Taylor/Mike | trước mùa BCTC Q4 (~2027-01-20) | mở |
