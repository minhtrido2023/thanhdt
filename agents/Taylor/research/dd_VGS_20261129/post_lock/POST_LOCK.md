# VGS r3 — Pha SAU KHOÁ (bước 6), 29/11/2026
Khoá giả định: `calc/LOCK_r3_md5.txt` 14:33:16 ICT (md5 kiểm lại khớp). Mọi số dưới đây đọc SAU khoá (`post_lock/post_lock.py` → `post_lock_out.json`); không sửa giả định đã khoá.

## Giá + thanh khoản
- Giá: **18.700 đ** — DNSE `close_price` G1 phiên 27/11/2026 14:45 (29/11 Chủ nhật). `secdef`: NRM (bình thường), tham chiếu 18.700, trần 20.500, sàn 16.900. Phiên 27/11: KL 28.320 cp, GT 0,52 tỷ.
- ADV (trung vị Price×Volume, `bq_cache/ticker`, 25/11/2025–27/11/2026): ADV250 **6,13 tỷ** (σ 2,41%) · ADV60 **4,68 tỷ** (σ 2,81%) · ADV20 7,72 tỷ.
- CK thanh khoản d = σ·√(Q/ADV) (cùng phương pháp r2): 1 tỷ ⇒ 0,97% (ADV250; Q/ADV 16%, ~1,6 phiên @10%) / 1,30% (ADV60); 0,5 tỷ ⇒ 0,69% / 0,92%; 40 triệu ⇒ 0,19% / 0,26%.

| (đ/cp) | Trước CK | Sau CK 1 tỷ (ADV250, cỡ ghi sổ — liên tục r2) | Sau CK 1 tỷ (ADV60) |
|---|---|---|---|
| Tâm | 25.768 | **25.517** | 25.434 |
| P10 / P50 / P90 | 18.866 / 27.586 / 33.511 | **18.682 / 27.318 / 33.184** | 18.621 / 27.228 / 33.076 |
| % trọng số kết cục dưới giá 18.700 | 11,3% | 18,8% | 18,8% |

**Nhãn: TRONG vùng, sát đáy** — giá cao hơn P10 sau CK chỉ 0,1% (ADV250) / 0,4% (ADV60) ⇒ nhãn MONG MANH (r2: DƯỚI mong manh, 0,5% dưới P10 ở giá 19.300). Giá/tâm sau CK = **0,733**; luật 4 (giá ≤ 0,85×tâm = 21.690) **đạt**. So 10/11: giá −3,1% (19.300 → 18.700), tâm sau CK −3,8% (26.526 → 25.517), P10 sau CK −3,7% (19.393 → 18.682).

## Định giá ngược (cùng cấu trúc, chỉ đổi r)
- r ngầm định để tâm (trước CK) = giá: **22,1%** (r2: 22,7%), so với r luật 13,5%.
- Lõi (sau luồng KTPL) + tiền ròng + NCI = 13.510 đ/cp < giá ⇒ giá đang trả 5.190 đ/cp cho liên kết + dự án đô thị, tức **~42%** giá trị có trọng số của hai khối này (12.258 đ/cp).
- Nếu coi liên kết + dự án = 0, giá hàm ý LN lõi bền ~167 tỷ/năm (đã gồm KTPL) — cao hơn LN lõi cơ sở 129,4 tỷ, gần LN lõi TTM ~160 tỷ.

## Trụ cột 3 — tham chiếu V_mkt cùng ICB (display-only; mẫu nhỏ)
Peer ICB4 1757 (Thép) lọc thanh khoản GT trung vị 1T ≥ 1 tỷ: HPG, HSG, NKG, POM, SHI, TVN (`ticker_1m` 27/11; n P/E dương = 4, n P/B = 5). ICB3 1750 thêm CLI.

| Cách | ICB4 | ICB3 |
|---|---|---|
| P/B trung vị × BVPS 23.297 | 0,73× ⇒ **17.104** | 0,93× ⇒ 21.637 |
| P/E trung vị × EPS chuẩn hoá 3.028 (lõi cơ sở + liên kết bq 3 mốc) | 9,5× ⇒ **28.875** | 9,4× ⇒ 28.596 |
| P/E trung vị × EPS TTM 4.498 (gồm liên kết đỉnh chu kỳ) | 9,5× ⇒ 42.898 | 9,4× ⇒ 42.483 |

VGS tại giá: P/B 0,80× · P/E TTM 4,2× · P/E chuẩn hoá 6,2×. Đọc: thị trường định giá VGS sát chuẩn P/B ngành (tức như một nhà sản xuất thép ROE thấp), không trả cho phần lãi liên kết/ dự án. V_mkt chỉ tham chiếu; KHÔNG đổi tâm/nhãn (mẫu peer 4–5 mã, mô hình kinh doanh khác — HPG tích hợp).

## E16 (nội bộ, chỉ hiển thị)
`dd_history_label.py --ticker VGS` (panel asof 2026-11-20): **KHÔNG CHẮC (rẻ…trung tính)** — phân vị [fade 45, hold 27], 120 tháng, N hiệu dụng ≈ 7,0 — ⚠ **ĐỈNH LỢI NHUẬN? (ROE TTM/5Y = 1,50)**. Không làm cổng, không vào luật 0,85×tâm/nhãn/sổ.

## Sàn bảo vệ (Trụ cột 2)
Sổ sách 23.297 đ/cp (giá = 0,80× sổ); sổ sau cắt 30% liên kết + dự án 20.093; cổ tức tiền mặt không đều (2019 7%, 2020 10%, 2021–2024 bằng cổ phiếu, 2025 10% = 1.000 đ ⇒ lợi suất 5,3% tại giá). Sàn cổ tức yếu; sàn chính là sổ sách.

## Catalyst (tham khảo, không đổi tâm)
BCTC Q4/2026 (~30/01/2027, lãi liên kết + biên lõi); quyết định giá đất 21,44 ha / gia hạn dự án; mở bán NOXH Kira Home (sau điều chỉnh 1/500); kiểm toán FY2026 (AASC). Không có sự kiện quyền mới tới 29/11 (A4: Close/Price = 1,0 suốt 10–27/11; 61.524.155 cp).

## Vị thế (nội bộ, V8)
VGS là ngoại lệ 5% NAV đã duyệt riêng (V8); chuẩn mới 2–4% NAV. Thanh khoản: 1 tỷ ≈ 16–21% ADV ⇒ cỡ thực thi ≤0,5–1 tỷ/phiên. Không đặt lệnh, không sửa plan/rules.
