---
kind: local-file
status: CANONICAL
source: data/forensic_flags.csv
group: rating-8l
note: human-curated, date-aware PIT window [date, cleared_date) -> ép 5/E trong fa_ratings_8l + fail-closed trên mọi reader
writer: con người (ad-hoc khi phát hiện rủi ro forensic / cập nhật review_by hoặc cleared_date khi rà lại)
---

# data/forensic_flags.csv

**Status: CANONICAL (human-curated, fail-closed)**

## Là gì
Registry lưu các trường hợp cảnh báo forensic do con người xác minh (`severity=exclude` hoặc `watch`, theo `flag_type`).
Trong cửa sổ PIT `[date, cleared_date)` cho mỗi dòng `exclude`, mọi downstream (`rating_8l_history.py` → `fa_ratings_8l`, `rating_8l.py`, `custom_basket.py`, `lag_forensic_filter.py`, `capit_select_v2.py`, `mike/bin/dd_price_zone_watch.py`, `mike/bin/discretionary_candidate_funnel.py`) đều chặn / ép `rating=5 / tier='E'`.

## Cột `cleared_date` & quy tắc PIT (Phase 0 — 2026-12-01)
- Cột `cleared_date` (`YYYY-MM-DD`, để trống khi cờ còn hiệu lực; định dạng sai hoặc `cleared_date < date` → fail-closed ném lỗi):
  - **TUYỆT ĐỐI không xoá dòng** khi gỡ cờ sau rà soát. Điền `cleared_date` ngày giải trừ để giữ nguyên giai đoạn `[date, cleared_date)` trong lịch sử backtest as-of và khôi phục rating cơ bản từ `cleared_date` trở đi.
- Trong `rating_8l_history.py`, hàm `rating_8l_core.apply_forensic_history_overrides()` ép **toàn bộ** các dòng BCTC rơi trong `[date, cleared_date)` xuống `rating=5 / tier='E'` (chèn dòng biên `5/E` tại `date` nếu thiếu, và chèn dòng khôi phục tại `cleared_date` theo rating cơ bản ngay trước khi gỡ trừ phi còn cửa sổ `exclude` khác đang mở). Chế độ **fail-closed** qua env `R8L_HIST_FORENSIC_FLAGS` (chỉ được bỏ qua nếu đặt `R8L_HIST_FORENSIC_FLAGS=""` tường minh).

## Ai ghi / cadence rà lại (`review_by`)
- Con người cập nhật khi phát sinh/rà soát cờ; được giám sát hàng tuần qua `mike/bin/forensic_flag_review_check.py`.
- Chu kỳ `review_by`:
  - **`pump_no_moat`**: **6 tháng** (`VVS`, `BFC` gắn `2026-06-20` → `review_by=2026-12-20`) do biến động giá/kỳ vọng hoàn nguyên nhanh.
  - **Các `flag_type` khác** (`rpt_bloated_ar`, `non_operating_profit`, `holding_co_leverage`, `related_party`, `auditor_qualified`, `governance_litigation`): **12 tháng** mặc định.
- Khi cờ tới hạn/quá hạn `review_by`, `forensic_flag_review_check.py` thoát `exit 1` (fail-closed) kèm **checklist rà lại riêng theo `flag_type`** và gắn nhãn **`[ALSO IN BANNED]`** nếu mã đồng thời nằm trong danh sách `BANNED` vĩnh viễn (`PC1`, `VVS`, `KSF`).

## Bẫy
- Date-aware, không hindsight — sửa `date` về quá khứ hoặc xoá dòng đã gỡ thay vì điền `cleared_date` = bơm look-ahead / viết lại lịch sử vào mọi backtest as-of.
- Mọi thay đổi ở registry cần được kiểm tra với `rating_8l_phase0_selfcheck.py` và `mike/bin/forensic_flag_review_selfcheck.py`.
