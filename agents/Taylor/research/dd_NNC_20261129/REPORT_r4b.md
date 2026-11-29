# NNC (CTCP Đá Núi Nhỏ) — DD cập nhật 29/11/2026, rev r4b (sau phản biện r1)
Nền: `REPORT.md` (r4 mù giá, khoá 14:43 ICT `calc/LOCK_r4_md5.txt`) — mọi mục không nhắc dưới đây giữ nguyên như r4. Đính chính: `calc/model_r4b.py` → `calc/model_r4b_out.json`. Sau khoá: `post_lock/POST_LOCK.md`.

## 1. Kết quả r4b
| (đ/cp) | Trước CK | Sau CK 5 tỷ (ADV250, 3,70%) |
|---|---|---|
| **Tâm kỳ vọng trọng số r4b** | **57.525** | **55.394** |
| P10 / P50 / P90 | 29.107 / 55.510 / 89.767 | **28.029 / 53.454 / 86.442** |

Tâm @ Ke 12,3% (cùng mô hình, chỉ đổi r): 59.783 đ/cp trước CK (+3,93% so với tâm base); Ke 13,4%: 57.703 (+0,31%).
r = 13,5% (V1: lãi huy động 12T hiệu dụng 7,40% = neo 03/11, CCTG 12M 02/11). Độ nhạy: ±50bp −1,51% / +1,58%; ±100bp −2,96% / +3,24%.
- Sau khoá: giá DNSE **44.750** (27/11) nằm **TRONG vùng** [28.029; 86.442]; giá/tâm = 0,808 (< 0,85×tâm = 47.085 ⇒ luật 4 ĐẠT); 31,3% trọng số kết cục dưới giá.
- So sổ rev7 (r3, 61.273 sau CK): **−9,6%**. Dịch so với bản skeptic đã đọc (r4): +2,16% (≤5%), nhãn không đổi ⇒ xác nhận cơ học, nhãn `FIXED_UNVERIFIED`.

## 2. Cầu nối r3 → r4 → r4b (trước CK)
| Bước | Mean | Δ | Bậc |
|---|---|---|---|
| r3 khoá (control tái lập) | 63.591 | — | — |
| Trích quỹ k = 10% LNST (NQ ĐHĐCĐ 2026: KTPL 5 + thù lao 2,5 + thưởng 2,5) | 59.397 | −4.194 | A |
| QĐ 8284 truy thu + phạt thuế −5,669 tỷ | 59.126 | −271 | A |
| Capex duy trì > KH, G {5/10/15} (r4) | 55.863 | −3.262 | B → **bị bác** |
| LNST Q4/2026 {55/69,3/88} | 56.311 | +447 | B |
| **E-1** G dựng lại {0/2/5} (bỏ đếm hai lần phân bổ trả trước) | 58.839 | +2.528 | B |
| **E-2** Dây chuyền NHC còn lại −27,5 tỷ (NQ ĐHĐCĐ ≤52, đã ghi 24,50) | **57.525** | −1.314 | A |

## 3. Phụ lục E — đính chính theo skeptic r1 (`skeptic/r1.json`: model_integrity REFUTED · disclosure_gap_tier MEDIUM)
- **E-1 (chấp nhận).** Dòng 21 LCTT gồm cả tài sản dài hạn khác (chi phí trả trước); phân bổ trả trước đã vào giá vốn (2025: 11.106.609.078, BCTC KT 2025 tr.51; Q3/2026 ~3,48 tỷ/quý). 9T/2026: capex ngoài Tam Lập/NHC 23,05 vs KH 15,34 + phân bổ ~10,4 (ước lượng) ⇒ vượt ≈ 0. G mới {0/2/5} w {0,25/0,5/0,25} (B, hai chiều). G=10 cũ còn là độ nhạy (−4,4%).
- **E-2 (chấp nhận).** NQ ĐHĐCĐ 17/04/2026 duyệt mua 2 dây chuyền của NHC theo giá sổ ≤52,0 tỷ; đã ghi nhận 24,50 tỷ vào XDCB ⇒ còn ≈27,5 tỷ (trần). Mũi Tàu chặn công suất theo giấy phép ⇒ thay thế/duy trì, không NPV0 ⇒ trừ một lần. Nếu không mua: +2,3%.
- **E-3 (ghi rõ, không vào base).** k trên lãi tiền gửi: mô hình giữ tiền ròng theo sổ và không ghi giá trị lãi tương lai, nên trừ k×lãi là lệch một chiều ⇒ độ nhạy C: −404 đ/cp (−0,7%, lãi 5% là ước lượng).
- **E-4 (ghi nhận).** Chênh 13,30 tỷ (7.10 vs 6.20.1 BCTC 2025) ≈ tổng trích quỹ 2025 (7,39+2,96+2,96 = 13,31) ⇒ là bút toán trích quỹ; không đổi giá trị (tồn quỹ 323 = 16,78 đã trừ).
- Đã kiểm khớp (skeptic tự tính lại): hệ số cổ phần chéo 1,047; cầu VCSH 655,732; tiền ròng 256,248; nợ vay 74,89; cơ sở 21,92 tr cp (dự thảo cổ tức cổ phiếu 50% và ESOP KHÔNG được ĐHĐCĐ thông qua).

## 4. Ba trụ cột (cho báo cáo NĐT)
1. **Tâm + vùng**: 55.394 đ/cp (sau CK), vùng P10–P90 28.029–86.442; E15 @ Ke 12,3%: 57.569 sau CK (+3,93%).
2. **Sàn bảo vệ**: tiền ròng sau nghĩa vụ 256,2 tỷ (tiền 25,47 + tiền gửi 322,44 − vay 74,89 − quỹ KTPL 16,78) ≈ 11.690 đ/cp; thêm 10,3% MVC và XDCB Tam Lập theo sổ. Cổ tức tiền 2025: 1.000 đ/cp (đã chi 15/09/2026).
3. **V_mkt** (`post_lock/vmkt_out.json`): ICB4 2353 (n=9) P/E trung vị 9,26 × EPS chuẩn hoá 5.245 = 48.551; P/B 1,37 × BVPS 29.915 = 41.029 ⇒ dải 41–49k; P/E × EPS TTM (đỉnh) 90.344 không dùng làm neo. **Định giá ngược**: giá 44.750 thấp hơn cả nhánh CYCLICAL (48.227 trước CK, ô tâm r4) — giá ngụ ý biên về trung bình chu kỳ từ 2028 cộng thêm một bất lợi (capex/Tam Lập).

## 5. Hạng mục phản biện 24/11 — kết quả
Đóng: trích quỹ hằng năm (A, 10%); capex duy trì (B, đã tách phân bổ trả trước); truy thu Núi Nhỏ (A, dự phòng đủ); trần chu kỳ chân MVC (A, kiểm code `calc/check_mvc_cap_patch.py`: 204.408 lời gọi của MVC đi qua bản vá ⇒ không còn lỗi); tiền gửi 322,44 (A); pháp lý sau 05/11 (QĐ 8284 −5,669 tỷ vào base). Mở (có dải): LNST Q4/2026; trữ lượng Mũi Tàu; GP/tiền cấp quyền Tam Lập (C).

## 6. E16 (nội bộ)
KHÔNG CHẮC (N hiệu dụng thấp, 1.81) ⚠ ĐỈNH LỢI NHUẬN? (ROE TTM/5Y=1.86).

## 7. Điểm yếu
G và LNST Q4 là phán đoán bậc B; trọng số 3 trạng thái ngành (Bobby) là [UL]; Tam Lập (TMĐT 710 tỷ, vay ≤500) là đòn bẩy lớn nhất ngoài base (±9% mỗi 15% chênh dự toán); BCTC riêng, Q3 chưa soát xét; số đọc từ ảnh scan.
