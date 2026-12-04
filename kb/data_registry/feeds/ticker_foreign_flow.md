---
kind: bigquery-table
status: TRAP
source: lithe-record-440915-m9.tav2_bq.ticker_foreign_flow
group: feeds
writer: bq_admin (ngoài repo fleet) — suy ra từ kb/projects/bq-admin-data-gap-request-20261119.md mục 1 + không có writer trong bin/, script gốc, crontab; KHÔNG đọc được job history (thiếu bigquery.jobs.listAll)
owner: Winston
updated: 2026-12-05
verified_at: 2026-12-04 (bq query thật, job Winston_20261204_012044)
---

# `tav2_bq.ticker_foreign_flow`

**Status: TRAP — CHƯA có lịch nạp hằng ngày.** Cập nhật 2026-12-05: bq_admin đã nạp bù, `MAX(time)`=2026-12-03 (9 phiên từ 11-20); trước đó đứng ở 11-20 (đo 12-04, số bên dưới). Không dùng cho tín hiệu live/shadow "hiện tại"; lịch sử dùng được cho research, phải qua các bẫy dưới.

## Đo thật 2026-12-04
- 3.187.218 dòng, 2000-07-28 → 2026-11-20; khoá (ticker, time) không trùng. Partition THÁNG theo `time`, cluster `ticker`.
- Phiên 2026-11-20: 885 mã; phủ `universe_pit` (in_universe) 334/338. 911 mã toàn lịch sử.

## Bẫy
- Nạp MỘT LƯỢT, chưa thấy lịch hằng ngày: `ingested_at` của mọi dòng là cùng một thời điểm 2026-11-22; `lastModifiedTime` = `creationTime` 2026-11-22.
- `fetched_at` 2026-11-18 → 2026-11-22 là ngày backfill, KHÔNG phải ngày công bố — không dùng làm mốc PIT.
- Không có dòng cấp chỉ số VNINDEX/VN30.
- Tiêu chí nghiệm thu lịch sử 2014–2018 chưa đạt: 71,9% mã có ≥900 phiên (yêu cầu ≥80%).

## Freshness
Chưa có check trong `bin/bq_freshness_check.sh`. Diff đề xuất: `agents/Winston/research/l2_flow_stale_20261204/bq_freshness_flow.diff` (chỉ áp sau khi writer có lịch hằng ngày).

↩ [Về index nhóm](index.md)
