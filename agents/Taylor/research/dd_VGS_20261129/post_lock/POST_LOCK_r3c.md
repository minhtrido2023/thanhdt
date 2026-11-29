# VGS r3c — Pha SAU KHOÁ (bước 6, áp cho mô hình r3c), 29/11/2026
Khoá: `calc/LOCK_r3c_md5.txt` (14:53 ICT). Số đọc SAU khoá từ `post_lock/post_lock_r3c.py` → `post_lock_out_r3c.json`; không sửa giả định đã khoá. Giá/ADV/peer giữ nguyên nguồn của `POST_LOCK.md` (r3).

## Giá + vùng sau CK
- Giá: **18.700 đ** — DNSE close_price phiên 27/11/2026 (secdef NRM). ADV250 6,13 tỷ · ADV60 4,68 tỷ.

| (đ/cp) | Trước CK | Sau CK 1 tỷ (ADV250, cỡ ghi sổ) | Sau CK 1 tỷ (ADV60) |
|---|---|---|---|
| Tâm | 27.474 | **27.206** | 27.117 |
| P10 / P50 / P90 | 20.826 / 29.546 / 35.471 | **20.623 / 29.259 / 35.126** | 20.556 / 29.163 / 35.010 |
| % trọng số kết cục dưới giá 18.700 | — | 11,2% | 11,2% |

- Sau khoá: giá DNSE **18.700** (27/11) < P10 sau CK 20.623 ⇒ **DƯỚI vùng** (thấp hơn P10 9,3%; giá/tâm sau CK = 0,687; luật 4: giá ≤ 0,85×tâm = 23.125 **đạt**).
- So r3 (khoá 14:33): nhãn r3 TRONG vùng sát đáy (P10 sau CK 18.682) → r3c DƯỚI vùng do đính chính skeptic r1 (tài sản dự án ngoài XDCB, +1.868 trước CK) và r2 (dự phòng phải trả −163). Không giả định nào đổi theo giá.

## Định giá ngược
- r ngầm định để tâm trước CK = giá: **26,2%** (r luật 13,5%).
- Lõi (sau luồng KTPL) + tiền ròng + NCI = 13.348 đ/cp < giá ⇒ giá trả 5.352 đ/cp cho liên kết (6.517) + dự án đô thị (7.609), tức **38%** giá trị có trọng số hai khối.
- Nếu liên kết + dự án = 0, giá hàm ý LN lõi bền ~168 tỷ/năm (LN lõi cơ sở 129,4).

## Trụ cột 3 — V_mkt cùng ICB (display-only, mẫu nhỏ)
Peer ICB4 1757: HPG, HSG, NKG, POM, SHI, TVN (`ticker_1m` 27/11, GT trung vị 1T ≥ 1 tỷ); ICB3 1750 thêm CLI.

| Cách | ICB4 | ICB3 |
|---|---|---|
| P/B trung vị × BVPS 23.297 | 0,73× ⇒ **17.104** | 0,93× ⇒ 21.637 |
| P/E trung vị × EPS chuẩn hoá 3.028 | 9,5× ⇒ **28.875** | 9,4× ⇒ 28.596 |
| P/E trung vị × EPS TTM 4.498 (gồm liên kết đỉnh chu kỳ) | 42.898 | 42.483 |

VGS tại giá: P/B 0,80× · P/E TTM 4,2× · P/E chuẩn hoá 6,2×. Không đổi tâm/nhãn.

## Sàn bảo vệ / E16 / sự kiện quyền
- Sổ sách 23.297 đ/cp (giá = 0,80× sổ); sổ sau cắt 30% liên kết + dự án (r3c) 19.456; cổ tức tiền 2025 1.000 đ ⇒ lợi suất 5,3% tại giá; cổ tức không đều ⇒ sàn chính là sổ sách.
- E16 (nội bộ, display-only): KHÔNG CHẮC (rẻ…trung tính) ⚠ ĐỈNH LỢI NHUẬN? (ROE TTM/5Y = 1,50) — không đổi so với `POST_LOCK.md`.
- A4: không có sự kiện quyền 10–27/11 (Close/Price = 1,0; 61.524.155 cp) ⇒ tâm/vùng/giá cùng cơ sở.
