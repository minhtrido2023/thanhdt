# DGC r5b: sửa cơ học trên r5 (job Taylor_20261129_163234, user duyệt 29/11 23:31 ICT)

Mốc dữ liệu 30/09/2026, as-of 29/11. r = 13,5%, g = 3% giữ nguyên. Định giá mù giá; giá chỉ để gắn nhãn sau khoá. Pháp lý chỉ WARNING. Bản này **chưa qua phản biện riêng** (skeptic r2 đọc r5) và **chưa ghi sổ**.
Tái lập (từ `dd_DGC_20261129/`): `DD_R_ASOF=2026-11-29 /home/trido/thanhdt/wc_venv/bin/python rev_r5b/model_r5b.py` → `rev_r5b/model_r5b_out.json`. Model import `rev_r5/model_r5.py`, không sửa file vòng trước.
Selfcheck: tắt thay đổi tái lập **45.078** (r5) và **40.127** (sổ rev5), cả hai khớp đủ 810/810 kết cục.

## 1. Kết quả

| | r5 | **r5b** |
|---|---|---|
| Tâm sau CK 0,79% | 45.078 | **44.166 (−913, −2,0%)** |
| P10 / P50 / P90 sau CK | 36.960 / 45.040 / 53.106 | **36.423 / 44.101 / 51.844** |
| Tâm trước CK | 45.436 | 44.516 |

Tâm @ Ke 12,3% (cùng mô hình, chỉ đổi r): 46.815 đ/cp (+6,0% so với tâm base). Ke 13,4%: 44.351.
Theo r (sau CK): −100bp 46.335 (+4,9%) · −50bp 45.200 (+2,3%) · +50bp 43.169 (−2,3%) · +100bp 42.257 (−4,3%).
So với lịch sử 10 năm của chính mã (chỉ hiển thị, asof 20/11): KHÔNG CHẮC (proxy lệch DD, k=0,26–0,57), cờ LỢI NHUẬN SỤT (ROE TTM/5Y = 0,38).

## 2. Cầu 45.078 → 44.166 (sau CK, cộng dồn)

| Bước | Tâm | Δ |
|---|---|---|
| r5 | 45.078 | |
| (1) Bỏ bước tăng biên 2028 thừa kế từ r7 | 44.056 | −1.023 |
| (2) Nghi Sơn sở hữu 100% (không trừ phần cổ đông thiểu số) | **44.166** | +110 |
| (3) Thuế dài hạn 20% | không vào base | xem §4 |

Cách hiểu (1): biên 2028 = biên 2027 trong từng kịch bản, tức bỏ bước xấu +0,5pp, cơ sở +1,0pp, tốt +1,0pp. Cách đọc khác (trừ đúng 1pp ở cả ba kịch bản) cho 44.040, lệch 126 đ/cp.

## 3. Đối chiếu doanh thu và biên gộp (lõi, bỏ dự phòng môi trường)

Doanh thu không đổi so với r5 (tỷ đồng):

| 2025A | 2026E | Kế hoạch 2026 | Q3×4 | 2027 | 2028 |
|---|---|---|---|---|---|
| 11.262 | 9.508 | 10.100 | 9.878 | **10.046** (thấp 8.893 / cao 11.269) | 10.396 |

2027–28 gồm lõi 9.486 (P4 5.747, TPA 2.039, khác 1.700) và Nghi Sơn 560 / 910. Lý do 2027 thấp hơn 2025 và xấp xỉ kế hoạch: xem `rev_r5/REPORT_r5.md` §2 (chuỗi phân bón dùng quặng mất sau khi đóng khai trường).

Biên gộp ngụ ý:

| Mốc | Biên gộp | r5 |
|---|---|---|
| Thực đo Q2/2026 | 23,0% | |
| Thực đo Q3/2026 | 24,6% | |
| Thực đo 9T/2026 | 23,6% | |
| 2026E | 23,4% | |
| 2027 cơ sở | **23,7%** | 23,7% |
| 2028 cơ sở | **23,7%** | 24,7% |
| 2027 = 2028, xấu | 22,2% | 22,2 → 22,7% |
| 2027 = 2028, tốt | 24,8% | 24,8 → 25,8% |

Lợi nhuận gộp cơ sở 2.248, EBIT lõi 1.710 mỗi năm. Biên cơ sở nằm sát 9T và thấp hơn Q3.
Nghi Sơn: EBIT 95 (2027) / 330 (2028); biên EBIT ổn định ngụ ý vẫn là **42%** để NPV = 0 (không đổi so với r5, chưa có cơ sở độc lập).
LNST hợp nhất chỉ dẫn (không dùng để định giá), chưa trừ dự phòng: 2027 2.034; 2028 2.238 (r5: 2.320).

## 4. Độ nhạy thuế dài hạn 20% (thay 15%), KHÔNG vào base

| Biến thể | Tâm sau CK | Δ vs 44.166 | P10 / P90 |
|---|---|---|---|
| Giữ nguyên biên đóng góp Nghi Sơn (thuế đánh cả Nghi Sơn; PV Nghi Sơn 1.409 → 1.260) | **42.683** | **−1.483 (−3,4%)** | 35.110 / 50.105 |
| Hiệu chỉnh lại Nghi Sơn về NPV = 0 (chỉ lõi chịu thuế) | 43.071 | −1.095 (−2,5%) | 35.496 / 50.495 |

20% áp vào giá trị cuối kỳ của lõi và toàn bộ dòng Nghi Sơn. Thuế gần (Q4/2026–2028 của lõi) giữ theo thực đo 9T.

## 5. Độ nhạy khác trên r5b (sau CK, không vào tâm)

| Biến thể | Tâm |
|---|---|
| Nghi Sơn biên kiểu CSV 12% | 39.156 (−11,3%) |
| Dự phòng lặp vĩnh viễn | 39.375 |
| Biên % R2 cũ | 40.122 |
| Trục pháp lý (WARNING) | 41.238 |
| Ramp Nghi Sơn 30/55/80% | 43.820 |
| P4 48 kt | 43.541 |
| Trọng số 0,3/0,5/0,2 | 43.712 |
| Mở lại w = 0 | 43.864 |
| Giá P4 = TB 9T | 44.032 |
| "Khác" = Q2×4 | 44.039 |
| Biên "khác" 0% / 20% | 44.287 / 44.044 |
| Biên neo Q3 | 46.256 |
| [C] Mở lại có biên ~5 năm | 46.654 |

## 6. Điều kiện đổi số

| Dữ kiện sắp có | Hướng và độ lớn |
|---|---|
| BCTC Q4/2026, Q1/2027: biên gộp bỏ dự phòng | giữ ~23,6% ⇒ giữ số; về mức % R2 cũ ⇒ ~40.100 |
| Vận hành Nghi Sơn Q1–Q2/2027 | biên EBIT kiểu 12% ⇒ ~39.200 |
| Dự phòng môi trường tiếp tục lặp | chắc chắn vĩnh viễn ⇒ ~39.400 |
| Ưu đãi thuế hết, thuế dài hạn 20% | ~42.700 |

## 7. Sau khoá
Giá DNSE 30.000 (27/11) thấp hơn P10 sau CK 36.423 là 17,6% ⇒ **DƯỚI vùng** (nhãn không đổi); 0,3% trọng số kết cục dưới giá; giá/tâm = 0,679.

## 8. Còn để ngỏ, không tự sửa
- Điều chỉnh Nghi Sơn −500/0/+500 vẫn nằm trong khối "tiền và khoản khác" nên bị trừ phần thiểu số, dù đã áp sở hữu 100% cho giá trị DCF.
- KTPL không trừ trên dòng Nghi Sơn (không đáng kể ở NPV = 0).
- Biến thể "% R2 cũ" vẫn mang bước tăng biên 2028 của r4b (nó là phép đối chiếu).
- Δ so với bản skeptic đã đọc −2,0% (≤5%), nhãn không đổi ⇒ thuộc diện xác nhận cơ học, giữ `FIXED_UNVERIFIED`.
