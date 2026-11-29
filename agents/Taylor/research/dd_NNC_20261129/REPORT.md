# NNC (CTCP Đá Núi Nhỏ) — DD định giá MÙ GIÁ, rev r4 (cập nhật r3 khoá 08/11/2026)
Mốc dữ liệu: BCTC 30/09/2026 + văn bản tới 29/11/2026 · Chạy: 29/11/2026 14:40 ICT · MIKE_SKIP=1, cô lập.
Mô hình: `calc/model_r4.py` → `calc/base_r3/run_pre.py` (gói r3, không sửa, không mở `tree/`). Đầu ra: `calc/model_r4_out.json`.
Tất cả số ở đây là **giá trị/cp TRƯỚC chiết khấu thanh khoản** (CK thanh khoản là bước riêng sau khoá). Không dùng thị giá, vốn hoá, bội số hay khối lượng.

## 1. Kết quả
| | Tâm kỳ vọng (mean) | P10 | P50 | P90 | r |
|---|---|---|---|---|---|
| **r4 (base)** | **56.311 đ/cp** | 27.861 | 54.277 | 88.361 | 13,5% |
| r3 (control, tái lập) | 63.591 | 31.524 | 61.461 | 98.948 | 13,5% |

r4 thấp hơn r3 **−7.280 đ/cp (−11,45%)**. Phân phối gồm 9 ô lưới (G × LNST Q4) nhân với 5.832 kết cục của r3 (có trọng số).
Theo nhánh (ô tâm G=10, Q4=69,3): STRUCTURAL 78.257 · ADMIN_GATED 52.738 · CYCLICAL 48.227 (r3 lần lượt là 87.847 / 59.701 / 54.732).

**Control r3 tái lập đúng:** `run()` ⇒ pre.mean 63.590,97151076781, có assert trong `model_r4.py`. Ghi chú môi trường: gói gọi child bằng `python -I`, cờ này bỏ qua user site-packages nên child không thấy numpy. `model_r4.py` chỉ chèn thêm `sys.path.append(~/.local/.../site-packages)` vào đầu chuỗi CHILD lúc chạy; file gói không bị sửa.

## 2. Cầu nối r3 → r4 (cộng dồn từng bước)
| Bước | Mean đ/cp | Δ đ/cp | Bậc |
|---|---|---|---|
| 0. r3 khoá (control) | 63.590,97 | — | — |
| 1. r theo V1 as-of 29/11 (lãi huy động không đổi ⇒ r = 13,5%) | 63.590,97 | 0,00 | A |
| 2. #1 Trích quỹ k = 10% LNST/năm 2027–2043, NPU = 0 (chỉ trừ k × LN Q4) | 59.396,63 | −4.194,34 | A |
| 3. #6 QĐ 8284 truy thu + phạt thuế, CASH −5,669 tỷ | 59.125,70 | −270,92 | A |
| 4. #2 Capex duy trì vượt khấu hao, G {5/10/15} tỷ/năm, trọng số {.25/.5/.25} | 55.863,44 | −3.262,26 | B |
| 5. #7 LNST Q4/2026 {55 / 69,29 / 88} tỷ, trọng số {.25/.5/.25} (mô hình gốc dùng 60) | **56.310,54** | +447,10 | B |
| **Tổng** | | **−7.280,43** | |

Bước 3: 5,669 tỷ / 21,92 tr cp = 258,6 đ. Mô hình ra 270,9 đ vì có hệ số giải đồng thời cổ phần chéo MVC (≈1,047).

## 3. Xử lý từng hạng mục (ITEMS_20261129.md)
- **#1 Trích quỹ (A).**
  - Theo NQ ĐHĐCĐ 17/04/2026 mục 2.2 (đã kiểm trên ảnh `pages/20260417_BB_NQ_DHDCD_2026/p03.png`): KTPL 5% + thù lao HĐQT/BKS 2,5% + thưởng Ban quản lý điều hành 2,5% = **10%** (ĐTPT 40%, cổ tức 50%). Mức này khớp số thực trích 9T/2026: 8,004 + 8,004 trên 160,075 = 10,0%.
  - LNST 9T đã được trích trong kỳ, nên đặt NPU = 0 để không trừ lại.
  - **Quỹ thưởng BĐH nằm ở đâu:** B01 Q3 (đã kiểm trên ảnh `pages/q3/p04.png`) chỉ có dòng 323 "Quỹ khen thưởng, phúc lợi" 16.775.907.076, thuộc nợ ngắn hạn. Không có dòng quỹ thưởng riêng trong VCSH: VCSH gồm 411 + 412 + 418 + 420 = 655.732.223.215, khớp đúng tổng 400. Vì vậy quỹ thưởng BĐH (TK 3534, thuộc nhóm 353) nằm trong mã 323 và đã bị trừ ở tiền ròng. **Không trừ thêm.**
  - Tồn quỹ (16,78 tỷ, trừ ở tiền ròng) và luồng trích hằng năm (k × NOPAT) là hai thứ khác nhau, không đếm hai lần.
- **#2 Capex duy trì vượt khấu hao (B).**
  - Khấu hao: 2024 10,12 · 2025 13,57 · 9T/2026 15,34 tỷ. Capex (LCTT dòng 21): 22,88 · 76,62 · 131,06 tỷ.
  - 9T/2026 sau khi tách Tam Lập (83,51) và dây chuyền NHC (24,50): 23,05 so với khấu hao 15,34, vượt +7,7 tỷ (≈ +10 tỷ/năm). 2024 vượt +12,8 tỷ. Một phần chênh là chi phí trả trước dài hạn (đền bù đất, tiền cấp quyền), khoảng 11 tỷ/năm và đã được phân bổ vào giá vốn.
  - Dải dùng: G 5/10/15 tỷ/năm. Riêng chi phí của dây chuyền 750 T/h năm 2025: khong_cong_bo.
- **#6 QĐ 8284 (A).** Tổng 5.669.128.432 đ (đã kiểm trên ảnh `pages/20261120_QD8284_xuphat_thue/p04.png`), gồm TNDN 2,505 + GTGT 0,813 + phạt 0,066 + chậm nộp 2,285 tỷ. Trừ một lần qua CASH. LNST Q4 ở #7 tính trước khoản phạt, nên khoản này không bị đếm hai lần.
- **#7 LNST Q4/2026 (B, hai chiều).**
  - Tỷ lệ Q4/Q3 lịch sử: 0,92 (2023) / 1,28 (2024) / 1,27 (2025).
  - Ba kịch bản: xấu 55 tỷ (Q4/Q3 = 0,79, dưới mức thấp nhất lịch sử; theo Bobby 22/11 Long Thành/VĐ3 đang rút và nhà thầu chậm trả) · cơ sở 69,29 tỷ (= Q3) · tốt 88 tỷ (tỷ lệ 1,27).
  - Kỳ vọng +10,4 tỷ so với mức 60 của mô hình gốc.
- **#3 Đóng (0).** Dự phòng 22.373.105.392 (đã kiểm trên ảnh `pages/q3/p22.png`) = cấp quyền Núi Nhỏ 15,58 + thuê đất bổ sung 2019 5,95 + Mũi Tàu 0,842 tỷ. Khoản 20,43 tỷ đã nộp trong 2026.
- **#4 Đóng (0).** Kiểm code: mọi lời gọi giá MVC đều đi qua `np_bottom` đã vá (204.408 lời gọi).
- **#5 Đóng.** Khớp: HTM 322.439.747.164 = tiền gửi 6T 278,97 + 12T 43,47 tỷ.
- **#8 Đóng.** Cơ sở cổ phiếu 21,92 tr cp. Cổ tức tiền 10% có GDKHQ 25/08 và chi ngày 15/09, tức trước 30/09. NQ chính thức không có cổ tức bằng cổ phiếu hay ESOP. Không có sự kiện quyền mới.
- **#9 Tam Lập 1 khu II.**
  - Base NPV = 0 ở giá sổ: CIP 83,51 tỷ đã có trong tài sản, vay 74,89 tỷ đã trừ. Hạn mức vay chưa giải ngân không bị trừ.
  - Các trường hợp còn lại chỉ là độ nhạy (bậc C): vượt dự toán 15% hoặc 30% TMĐT (−106,5 / −213 tỷ) ⇒ **−5.090 / −10.179 đ/cp**; upside +106,5 tỷ ⇒ **+5.090 đ/cp**.
- **#10 Pháp lý.** Xem WARNING ở mục 9.

Kiểm đối chiếu: `dd_accounting_reconcile.py calc/reconcile.json --strict` ⇒ **0 vi phạm**, gồm:
- A1 cầu vốn chủ: 534,467 + 160,075 − 21,92 − 16,890 = 655,732, khớp tới đồng.
- A2 cầu EV–Equity: tiền ròng 256,248 = tiền 25,474 + HTM 322,440 − vay 74,890 − KTPL 16,776.
- A3 capex: tách tăng trưởng và duy trì; Tam Lập ghi `cip_or_npv0_accounted=true`.
- A4: 21,92 tr cp, không có sự kiện quyền.

`dd_assumptions_lint.py calc/assumptions.json` ⇒ 0 vi phạm, cả khi chạy `--strict`.

## 4. Lãi suất chiết khấu r, neo và độ nhạy
- **r = 13,5%** (V1, as-of 29/11), tính bằng `effective_deposit_rate` = max(Big-4 12M online 6,8% [chuỗi cập nhật 16/11], CCTG 12M BIDV/VietinBank 7,4% [02/11, chưa có điểm mới]) = 7,40%. Mức này bằng neo 7,40% (03/11), nên r = 13,5% + 1,0 × 0 = 13,5%.
- Bối cảnh (DISPLAY-ONLY, theo Bobby 22/11 và snapshot 29/11): liên ngân hàng 3M đã lên 7,86% (25/11), CCTG ngoài Big-4 khoảng 9%. Chi phí vốn biên đang nhích lên nhưng lãi niêm yết đứng yên. Nếu điểm CCTG 12M kế tiếp tăng thì r tăng theo quy tắc V1.

| Độ nhạy (cả lưới, qua `R_OVR`) | r | Mean đ/cp | Δ đ/cp | Δ% |
|---|---|---|---|---|
| −100bp | 12,5% | 58.039 | +1.728 | +3,07% |
| −50bp | 13,0% | 57.155 | +844 | +1,50% |
| +50bp | 14,0% | 55.504 | −806 | −1,43% |
| +100bp | 14,5% | 54.734 | −1.577 | −2,80% |

r ít ảnh hưởng vì dòng tiền hữu hạn (giấy phép Mũi Tàu đến 2043) và tiền ròng lớn.

**E15:** Tâm @ Ke 12,3% (cùng mô hình, chỉ đổi r): **58.404 đ/cp (+3,72% so với tâm base)**; P10/P50/P90 = 27.910 / 56.162 / 92.934.
**Dải Ke 12,3–13,4%:** 58.404 → 56.476 đ/cp (+3,72% → +0,29%).

Độ nhạy giả định khác (mean, so với tâm base):

| Giả định | Δ đ/cp | Δ% |
|---|---|---|
| k = 8% (mức lịch sử) | +849 | +1,51% |
| G = 0 | +3.262 | +5,79% |
| G = 20 | −3.262 | −5,79% |
| LNST Q4 = 45 tỷ | −1.092 | −1,94% |
| LNST Q4 = 100 tỷ | +1.273 | +2,26% |
| Tam Lập (C) | ±5.090 / −10.179 | |

## 5. Hạng mục phản biện 24/11: đóng gì / còn mở gì
**Đóng:**
- #1 trích quỹ, đã đưa vào mô hình (A).
- #1 câu hỏi quỹ thưởng BĐH: nằm trong mã 323 (nợ), đã bị trừ.
- #3 truy thu Núi Nhỏ, dự phòng đã đủ.
- #4 vá trần chu kỳ MVC.
- #5 tiền gửi 322,44 tỷ.
- #6 QĐ 8284, đã vào CASH.
- #8 sự kiện quyền.

**Còn mở, đã có dải:**
- #2 capex duy trì (B). Chờ LCTT 2026 và thuyết minh capex của dây chuyền thứ 2 mua từ NHC.
- #7 LNST Q4/2026 (B). Chờ BCTC Q4.
- #9 Tam Lập: công suất, thời hạn giấy phép và tiền cấp quyền theo VND đều khong_cong_bo trong QĐ 2082 và NQ 03; vượt dự toán (cho phép tới 30%) chỉ đưa vào độ nhạy C.
- Trữ lượng còn lại của Mũi Tàu tại 31/12/2025: khong_cong_bo (AR p2-3, p6, p11-13, p20-21).
- Chênh 13,30 tỷ giữa mục 7.10 và 6.20.1 của BCTC 2025, chưa giải thích được (không làm đổi base).
- Chênh phân loại số đầu kỳ giữa BCTC 2025 và Q3 (lãi dự thu); tổng tài sản vẫn khớp.

## 6. 5F / moat
Tái dùng **NARROW · LOCATION** (r3 08/11/2026, chưa quá 12 tháng). Kiểm nhanh 29/11:
- Theo Bobby 22/11, cung đá gần đô thị bị khoá bởi đất (bồi thường gấp 5–10 lần) và đấu giá. 12 tháng tới: ADMIN_GATED 0,45 / CYCLICAL 0,30 / STRUCTURAL 0,25; 36 tháng: STRUCTURAL 0,40. Lợi thế vị trí vẫn giữ.
- Kênh khu không đấu giá cấp thẳng cho nhà thầu đang chia bớt phần lợi nhuận khan hiếm của mỏ thương mại, nên không nâng lên WIDE.
- Trúng đấu giá Tam Lập (tỷ lệ thu tiền cấp quyền 4,5%) giúp kéo dài đời mỏ. Đây là upside bậc C, chưa vào base.
- Trọng số nhánh r3 giữ nguyên.

## 7. Bảng điều kiện đổi số (HAI chiều)
| Sự kiện / văn bản | Đổi lên nếu | Đổi xuống nếu | Hook |
|---|---|---|---|
| BCTC Q4/2026 | LNST Q4 > 88 tỷ (mỗi +10 tỷ ≈ +430 đ/cp)* | LNST Q4 < 55 tỷ, hoặc chi phí khác/truy thu mới | DQ4 |
| BCTC kiểm toán 2026 | Không có ngoại trừ; quỹ trích ≤ 10% | Có ngoại trừ/nhấn mạnh; điều chỉnh hồi tố dự phòng tiền cấp quyền hoặc thuế | CASH / KT |
| NQ ĐHĐCĐ 2027 (tỷ lệ trích quỹ + cổ tức 2026) | Tổng KTPL + thù lao + thưởng < 10% (8% ⇒ +849) | > 10% (mỗi +1pp ≈ −420 đ) | KT |
| Giấy phép / trữ lượng Tam Lập 1 khu II | GP công bố công suất và thời hạn, có NPV dương kiểm được (bậc B) | Vượt TMĐT (15% ⇒ −5.090; 30% ⇒ −10.179) hoặc tiền cấp quyền cao | CASH (C → B) |
| LCTT 2026: capex vs khấu hao | Capex ex-Tam Lập ≈ khấu hao (G → 0–5: +1.600…+3.260) | Capex vượt khấu hao > 15 tỷ/năm (G 20: −3.262) | G |
| Văn bản truy thu mới (tài nguyên, tiền cấp quyền, thuế) | Khiếu nại QĐ 8284 thắng (+271) | Truy thu mới X tỷ ⇒ ≈ −47,8 × X đ/cp | CASH |
| CCTG 12M Big-4 (V1) | Giảm 50bp ⇒ r 13,0% (+844) | Tăng 50bp ⇒ r 14,0% (−806) | ASOF_R |

\* Hệ số ước theo cấu trúc hook: (1 − k) × 45,6 đ/tỷ × 1,047 ≈ 43 đ/cp cho mỗi tỷ LNST Q4.

## 8. Nguồn chính
- BCTC Q3/2026 (B p2-31). Các dòng then chốt đã kiểm trên ảnh: p04 B01 nguồn vốn, p22 V19a.
- BCTC kiểm toán 2025 (AASCs, chấp nhận toàn phần); BCTC soát xét 6T/2026 (không ngoại trừ).
- NQ ĐHĐCĐ 17/04/2026 (p03 đã kiểm trên ảnh); NQ HĐQT 03–06 (31/07/2026); QĐ 2082; QĐ 8284 (p04 đã kiểm trên ảnh); AR 2025.
- Bobby: `sector_read_da_xay_dung_dnb_20261122.md`, `sector_read_da_xay_dung_nam_bo_20261030.md`.
- Chi tiết giả định: `calc/assumptions.json`; đối chiếu: `calc/reconcile.json`.

## 9. ⚠ WARNING pháp lý (ngoài base, trừ QĐ 8284 đã có số)
- **Sở hữu chéo:** MVC giữ 43,55% NNC (AR 2025), NNC giữ 10,3% MVC (103 tỷ giá gốc). MVC đồng thời là nhà phân phối, bên cung ứng nhiên liệu và bên thuê mặt bằng. Có rủi ro chuyển giá qua kênh phân phối.
- **Bên liên quan NHC** (liên kết 23,35%): mua 2 dây chuyền ≤ 52 tỷ theo giá sổ sách (đã ghi 21,29 tỷ); phải thu NHC 12,92 tỷ tại 30/09.
- **Truy thu tài nguyên:** AR 2025 tự nêu rủi ro truy thu do quy định không rõ. Mũi Tàu có dự phòng 0,842 tỷ. Quyết toán thuế có thể bị điều chỉnh (A p37). QĐ 8284 cho thấy rủi ro này đã thành hiện thực với kỳ 2019–2023.
- **Đất:** quyền sử dụng đất Tân Ba bị UBND thu hồi theo công văn 1050 (2020), đã ghi giảm trong 9T/2026. 9 thửa đất nông nghiệp làm bãi chứa đá có nhiều thửa hết hạn 2017–2020.
- **Tam Lập 1 khu II:** đòn bẩy dự kiến tới 500 tỷ, tức 70% TMĐT, so với VCSH 655,7 tỷ. Các khoản tiền gửi đang cầm cố bảo lãnh vay (30 + 52,13 tỷ) bị hạn chế sử dụng.
- **BCTC Q3/2026 chưa được soát xét.** Số đầu kỳ của B lệch phân loại so với BCTC kiểm toán 2025 (lãi dự thu), không có thuyết minh.
- Quét pháp lý 05/11 → 29/11: ngoài QĐ 8284 không có văn bản mới, không có tin khởi tố.
