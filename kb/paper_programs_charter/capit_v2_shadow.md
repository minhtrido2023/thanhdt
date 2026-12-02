# Charter — CAPIT v2 Multi-Variant Shadow (C0..C7, multi-horizon 20..90td) (`capit_v2_shadow`)

> File TỰ SINH từ `mike/kb/paper_programs_registry.json` bởi
> `mike/bin/paper_programs_daily_report.py`. **Đừng sửa tay** — sửa registry rồi chạy lại
> report. Đây là nơi giữ mục đích/phương pháp/tiêu chí nghiệm thu ĐẦY ĐỦ để báo cáo hàng
> ngày chỉ link tới, không paste lại mỗi ngày. (registry v3)

- **Người phụ trách (owner):** Taylor
- **Trạng thái:** active
- **Bắt đầu:** 2026-11-26 · **Kết thúc dự kiến:** mở (event-anchored)

## 🎯 Mục đích

n/a

## 📅 Nghiệm thu / mốc kết thúc

EVENT-DRIVEN — đánh giá tích lũy sau ≥3 episode washout forward (~6–12 tháng) trên toàn bộ 8 chiến lược C0..C7 và các mốc chốt 20/30/45/60/80/90td + NEUTRAL.

## ✅ Tiêu chí GO/NO-GO

- ✅ (pass) Đóng băng rổ PIT cho cả 8 biến thể C0..C7 ngay khi br_pit >= 0.31 (khớp P2 PREREG_P2_LOCKED.md5, không hindsight) — Bootstrap sạch từ episode CAPIT-2026-11-26 (8/8 biến thể khớp PIT 2026-11-26, vào Open 2026-11-27, MTM tới 2026-11-30). Selfcheck capit_v2_shadow_tracker_selfcheck.py 11/11 PASS.
- ⏳ (pending) Theo dõi forward NAV C4 & C6 vs C0 qua trọn chu kỳ 60td và ghi đủ checkpoint 20/30/45/60/80/90td + HOLD_NEUTRAL

## ℹ️ Ghi chú vận hành

Độc lập hoàn toàn với capitulation_shadow (pt_capitulation_shadow.py) và live capit_episode.json. Chạy 00:25 ICT T3-T7 (17:25 UTC T2-T6), sau c1_shadow_paper.py 00:20 ICT và BQ sync 23:45.

## 🔍 Nguồn dữ liệu kiểm chứng

- `data/capit_v2_shadow_state.json`
- `data/capit_v2_shadow_daily.csv + variants_daily.csv + baskets.csv + checkpoints.csv (capit_v2_shadow_tracker.py)`
