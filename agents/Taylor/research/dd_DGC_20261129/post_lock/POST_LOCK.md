# DGC r4 — Pha SAU KHOÁ (bước 6), 29/11/2026
Khoá giả định: `calc/LOCK_r4_md5.txt` 13:40:27 ICT (md5 kiểm lại khớp lúc 13:45). Mọi số dưới đây đọc SAU khoá; không sửa giả định đã khoá.

## Giá + thanh khoản (`post_lock/liq_post.py` → `liq_post_out.json`)
- Giá: **30.000 đ** — DNSE `close_price` bảng G1, phiên 27/11/2026 14:45 (phiên gần nhất; 29/11 là Chủ nhật). DNSE `secdef`: `symbolAdminStatusCode = RES` (diện hạn chế), tham chiếu 30.000, trần 32.100, sàn 27.900. Phiên 27/11: KL 283.390, GT 8,5 tỷ.
- ADV (trung vị Price×Volume, `tav2_bq.ticker` cache, lịch sử): ADV250 (25/11/2025–27/11/2026) **69,3 tỷ**, σ250 2,93%; ADV60 **14,7 tỷ**, σ60 1,83%.
- CK thanh khoản (cùng phương pháp r3b, d = σ·√(Q/ADV), Y = 1): 5 tỷ ⇒ 0,79% (ADV250, Q/ADV 7,2%) / 1,07% (ADV60, Q/ADV 34%, ngoài vùng hiệu chỉnh). Cỡ sleeve 10/20/40 triệu: 0,04–0,10%.

| (đ/cp) | Trước CK | Sau CK 5 tỷ (ADV250) | Sau CK 5 tỷ (ADV60) |
|---|---|---|---|
| Tâm | 40.814 | **40.493** | 40.378 |
| P10 / P50 / P90 | 32.463 / 40.422 / 48.824 | **32.208 / 40.104 / 48.440** | 32.117 / 39.991 / 48.303 |
| % trọng số kết cục dưới giá 30.000 | 4,6% | 4,8% | 5,2% |

**Nhãn: DƯỚI vùng** — giá thấp hơn P10 sau CK 6,9%; giá/tâm = 0,741 (< 0,85×tâm = 34.419). So 06/11 (r3b, giá 33.000, DƯỚI mỏng 0,8%): nay DƯỚI rõ hơn, do giá giảm 9,1% và tâm giảm 3,2% (đính chính KTPL).
- Định giá ngược (từ REPORT r3b §3, cùng cấu trúc): giá ≈ kịch bản "xấu + dự phòng vĩnh viễn + khai trường đóng" xảy ra đồng thời. r4: chỉ riêng dự phòng vĩnh viễn chắc chắn ⇒ 35.985 (vẫn trên giá).

## E16 (nội bộ, chỉ hiển thị)
`dd_history_label.py --ticker DGC` (asof panel 2026-11-20): **KHÔNG CHẮC (proxy lệch DD, k=0.27–0.59)** ⚠ LỢI NHUẬN SỤT? (ROE TTM/5Y=0.38). Không làm cổng, không vào luật 0,85×tâm/nhãn/sổ.

## Catalyst (tham khảo, không đổi tâm)
COD Nghi Sơn: chạy thử Q4/2026, vận hành toàn bộ Q1/2027 (NQ HĐQT 34, 15/10). HOSE: diện cảnh báo + hạn chế (RES). BCTC Q4/2026 dự kiến cuối 01/2027; kiểm toán 2026 (UHY) — mốc kiểm chứng ngoại trừ vụ án.

## Vị thế (nội bộ, V8)
DGC ở ZaloPay, trong `excluded_tickers`. Theo V8 chuẩn 2–4% NAV/mã; vị thế hiện hữu vượt trần (số 06/11: ~35% NAV) — quyết định tỷ trọng là của user, không đặt lệnh, không sửa plan/rules.
