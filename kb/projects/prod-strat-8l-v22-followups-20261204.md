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
| F5 | Thẻ FPT: sổ giá DD rev2 03/12 đổi tâm 57.312 → 52.766 ⇒ `thesis_cards_selfcheck` đỏ 4 mục (có từ trước 04/12) — cần thẻ FPT rev+1 hoặc `dd_ref.stale_reason` (quyết định nội dung, trình user/điều phối viên) | Mike/Taylor | trước mốc FPT-M3..M6 10/12 | mở |
| F6 | Bước 0.3: sửa docstring/mô tả `regime_size` (`golive_recommend_v23.py:19,1669`) cho đúng khi tiện chạm file — điều phối viên chốt (a) giữ code | Mike | khi chạm file | mở |
| F7 | Gỡ 2 dòng cron ONE-SHOT `lag_dd_zone_review_20261215/refresh.py` sau 15/12 | Mike | 2026-12-16 | mở |
