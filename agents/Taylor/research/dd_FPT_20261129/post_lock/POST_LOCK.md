# FPT r4 — Pha SAU KHOÁ (bước 6), 29/11/2026
Khoá giả định: `calc/LOCK_r4_md5.txt` 14:41:04 ICT; Taylor chạy lại `model_r4.py` → `model_r4_out.json` trùng md5 `9147e2ce…`; reconcile `--strict` 0 · assumptions lint `--strict` 0. Mọi số dưới đây đọc SAU khoá (`post_lock/post_lock.py` → `post_lock_out.json`); không sửa giả định.

## Giá + thanh khoản
- Giá **44.600 đ** — DNSE `close_price` G1 phiên 27/11/2026 (đã qua GDKHQ cổ tức 1.000 đ; tham chiếu 30/11 = 44,6; diện NRM). Raw: `post_lock/dnse_fpt_raw_20261129.json`.
- ADV (trung vị Price×Volume, `tav2_bq.ticker` cache 25/11/2025–27/11/2026): ADV250 **558,5 tỷ**, σ250 2,01%; ADV60 409,9 tỷ, σ60 1,96%.
- CK thanh khoản (cùng phương pháp r3, d = σ·√(Q/ADV250)): 5 tỷ ⇒ **0,19%** (Q/ADV 0,9%); ADV60 0,22%. Cỡ sleeve 10–40 triệu ≤ 0,02%.

| (đ/cp) | Trước CK | Sau CK 5 tỷ |
|---|---|---|
| Tâm r4 | 51.113 | **51.016** |
| P10 / P50 / P90 (n = 1.080) | 40.136 / 51.839 / 61.122 | **40.060 / 51.740 / 61.006** |
| % trọng số kết cục dưới giá 44.600 | | 25,0% |

**Nhãn: TRONG vùng** — giá/tâm = **0,874**; luật 0,85×tâm = 43.364 ⇒ giá cao hơn ngưỡng 2,9% (chưa đạt). So sổ rev5 (tâm 57.312 còn quyền cổ tức; cùng cơ sở sau GDKHQ = 56.312): tâm mới **−9,4%**.

## Tham chiếu thị trường V_mkt (Trụ cột 3; tham khảo, không đổi tâm)
EPS TTM cổ đông mẹ = (7.778,1 + 2.509,5)/1.885,73 = 5.456 đ; BVPS 22.736 đ. P/E trailing trung vị peer (`ticker_1m` 27/11, loại FPT):
| Nhóm | Peer | P/E trung vị | V_mkt (P/E) |
|---|---|---|---|
| ICB4 9537 | ICT, ITD, SBD | 6,93 | 37.808 |
| ICB3 953 | CMG, ICT, ITD, SBD, SGT | 9,54 | 52.067 |
| ICB2 95 | 9 mã (CMG, ELC, …) | 9,54 | 52.067 |
Caveat: peer là doanh nghiệp nhỏ, thanh khoản thấp (tổng GT 1M nhóm ICB3 ~5 tỷ so với FPT ~517 tỷ) ⇒ tham chiếu YẾU; không có peer IT-services khu vực có ngày (G8). P/B peer (~0,73) không so được với ROE của FPT ⇒ không dùng.

## Định giá ngược (giá 44.600 = tâm khi …, mô hình r4, các trục khác giữ)
- r ≈ **16,9%** (lãi huy động 12T ngầm định ≈ 10,8% so 7,40% hiện tại); hoặc
- RONIC 5 năm bị chặn ở **13,1% ≈ Ke** (thị trường coi tăng trưởng 5 năm không tạo giá trị); hoặc
- g CƠ SỞ 5 năm ≈ **2,7%** (tại tham số trung tâm) so 9% base và +13,3% LNST mẹ 9T/2026; hoặc
- trọng số XẤU > 0,55 (ngay cả XẤU 0,55/CƠ SỞ 0,45/TỐT 0 tâm vẫn 45.966 > giá; XẤU = 1 ⇒ 41.176).

## Sàn bảo vệ (Trụ cột 2)
Tiền ròng sau cổ tức + quỹ KTPL − CĐKKS ≈ (12.232,5 − 1.885,7 − 1.476,9 − 1.165,8)/1,8857 ≈ 4.086 đ/cp; cộng phần FTEL+FRT theo thị giá 27/11 (18.215 + 12.150 tỷ) ≈ 16.103 đ/cp ⇒ ~20.189 đ/cp (45% giá) là tài sản tài chính/niêm yết, chưa tính lõi CNTT. Cổ tức tiền: 2.000 đ/cp năm 2025; 2026 tối đa 20% (đã tạm ứng 1.000) ⇒ lợi suất ≈ 4,5% trên giá.

## E16 (nội bộ, chỉ hiển thị)
`dd_history_label.py --ticker FPT` (panel 2026-11-20): **KHÔNG CHẮC (N hiệu dụng thấp, 2.46)**, phân vị [fade 3, hold 2]. Không cờ đỉnh/sụt. Không làm cổng, không vào luật 0,85×tâm/nhãn/sổ.

## Catalyst (tham khảo)
FTEL: cổ tức 2.000 đ + thưởng 100:15 chốt 10/12 (FPT nhận ~674,6 tỷ tiền). BCTC Q4/2026 cuối 01/2027; kiểm toán 2026 PwC. KQKD 10T: LNST mẹ 8.836 tỷ.

## Vị thế (nội bộ, V8)
FPT là vị thế discretionary đang giữ, ngoại lệ 5% NAV đã duyệt riêng (05/11); không đề xuất đổi sizing; không đặt lệnh, không sửa plan/rules.
