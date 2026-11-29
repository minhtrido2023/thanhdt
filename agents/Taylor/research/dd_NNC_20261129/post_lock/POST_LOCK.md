# NNC r4 — Pha SAU KHOÁ (bước 6), 29/11/2026
Khoá giả định: `calc/LOCK_r4_md5.txt` 14:43 ICT (md5 kiểm lại khớp trước khi đọc giá). Mọi số dưới đây đọc SAU khoá; không sửa giả định.

## Giá + thanh khoản (`post_lock/liq_post.py` → `liq_post_out.json`)
- Giá: **44.750 đ** — DNSE `close_price` G1 phiên 27/11/2026 14:45 (29/11 Chủ nhật). `secdef`: tham chiếu 44.750, NRM (không cảnh báo/hạn chế).
- ADV (trung vị Price×Volume, BQ `ticker` cache 25/11/2025–27/11/2026, 250 phiên): ADV250 **2,02 tỷ**, σ250 2,36%; ADV60 **1,68 tỷ**, σ60 2,06%.
- CK thanh khoản d = σ·√(Q/ADV), Y=1 (cùng phương pháp đợt 29/11): Q 5 tỷ ⇒ **3,70%** (ADV250, Q/ADV 2,47×) / 3,55% (ADV60). Cỡ sleeve 10–40 triệu: 0,16–0,33%.

| (đ/cp) | Trước CK | Sau CK 5 tỷ (ADV250) |
|---|---|---|
| Tâm | 56.311 | **54.225** |
| P10 / P50 / P90 | 27.861 / 54.277 / 88.361 | **26.829 / 52.267 / 85.088** |
| % trọng số kết cục dưới giá 44.750 | 30,5% | 33,2% |

**Nhãn: TRONG vùng.** Giá/tâm (sau CK) = **0,825** < 0,85 ⇒ luật 4 ĐẠT (0,85 × 54.225 = 46.091). So r3 (06/11, giá 47.200, tâm 61.273): tâm −11,5% (đính chính trích quỹ 10%, capex duy trì > khấu hao, phạt thuế); giá −5,2%.

## Định giá ngược (cùng mô hình khoá, ô trung tâm G=10, Q4=69,3; trước CK)
- Theo nhánh trạng thái ngành: STRUCTURAL 78.257 · ADMIN_GATED 52.738 · **CYCLICAL 48.227**. Giá 44.750 (≈46.470 trước CK) **thấp hơn cả nhánh CYCLICAL (100% biên về TB chu kỳ từ 2028)** ~3,6%.
- Giá ≈ tâm khi cộng dồn: CYCLICAL 100% + capex duy trì vượt 15–20 tỷ/năm (G_20: −5,8%) — hoặc Tam Lập vượt dự toán ~30% (46.131, bậc C).
- Phân vị: giá nằm ở ~33% trọng số kết cục (sau CK).

## Trụ cột 3 — V_mkt cùng ICB (`post_lock/vmkt.py` → `vmkt_out.json`, DISPLAY-ONLY)
ticker_1m 27/11; peer PE>0, PB>0, GTGD trung vị 1T ≥ 1 tỷ.
| Nhóm | n | P/E trung vị | P/B trung vị | V theo P/E × EPS TTM 9.761 | V theo P/E × EPS chuẩn hoá 5.245 (ROE5Y 17,5% × BVPS) | V theo P/B × BVPS 29.915 |
|---|---|---|---|---|---|---|
| ICB4 2353 (VLXD; gồm KSB, VLB là mỏ đá) | 9 | 9,26 | 1,37 | 90.344 | **48.551** | **41.029** |
| ICB3 235x | 28 | 9,39 | 0,77 | 91.645 | 49.250 | 23.142 |
Bản thân: P/E TTM 4,58, P/B 1,50. Đọc: EPS TTM ở đỉnh (E16: ROE TTM/5Y = 1,86) nên V theo P/E TTM KHÔNG dùng làm neo; neo thị trường hợp lý = P/E chuẩn hoá ~48,6k và P/B ~41,0k (ICB4) ⇒ dải tham chiếu 41–49k, giá nằm giữa dải. ICB3 lẫn xây lắp/nhựa (P/B 0,77) — kém so sánh, chỉ ghi.

## E16 (nội bộ, chỉ hiển thị)
`dd_history_label.py --ticker NNC` (panel 2026-11-20): **KHÔNG CHẮC (N hiệu dụng thấp, 1.81)** ⚠ ĐỈNH LỢI NHUẬN? (ROE TTM/5Y=1.86). Không làm cổng, không vào luật 0,85×tâm/nhãn/sổ.

## Catalyst (tham khảo, không đổi tâm)
BCTC Q4/2026 (dự kiến cuối 01/2027); kiểm toán 2026 (AASCs); NQ ĐHĐCĐ 2027 (tỷ lệ trích quỹ, cổ tức); giấy phép/COD Tam Lập 1 khu II (TMĐT 710 tỷ, 11,24 tr m³); hạn nộp QĐ 8284 (10 ngày từ 20/11). accS/hi52: chưa tính (không có công cụ chuẩn trong phiên).

## Vị thế (nội bộ, V8)
NNC là ngoại lệ 5% NAV đã duyệt riêng (05/11); chuẩn V8 2–4% NAV. Không đề xuất đổi sizing; không đặt lệnh, không sửa plan/rules.
