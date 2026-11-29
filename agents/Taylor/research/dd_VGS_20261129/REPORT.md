# DD VGS — cập nhật r3 · as-of 29/11/2026 · mốc dữ liệu BCTC 30/09/2026 · MÙ GIÁ

Mô hình: `calc/model_r3.py` (đọc `calc/base_r2/assumptions_r2.json`, không sửa file gốc) → `calc/model_out_r3.json`. Giả định khoá: `calc/assumptions.json` (lint strict 0 vi phạm). Đối chiếu kế toán: `calc/reconcile.json` (`dd_accounting_reconcile --strict` 0 vi phạm). Đơn vị: đ/cp; tỷ đồng nếu ghi rõ. 61.524.155 cp.

## 1. Kết luận

- **Tâm kỳ vọng trọng số (r 13,5%): 25.768 đ/cp** (r2: 26.778; −1.010, −3,8%).
- **Tâm @ Ke 12,3% (cùng mô hình, chỉ đổi r): 27.535 đ/cp (+6,9% so với tâm base)**
- Phân phối 18 kết cục (trọng số): **P10 18.866 · P25 21.686 · P50 27.586 · P75 30.185 · P90 33.511** (min 12.965 · max 36.109).
- Hai đầu dải Ke nội địa 12,3–13,4%: **27.535 – 25.903 đ/cp**.
- Thay đổi r3 hoàn toàn đến từ dữ kiện bậc A (KTPL, NCI, văn bản ĐHĐCĐ về dự án đô thị); không có BCTC mới sau Q3/2026; r không đổi.
- Sàn bảo vệ: giá trị sổ sách 23.297 đ/cp; cổ tức tiền mặt gần nhất 1.000 đ/cp/năm (không đều đặn, xem §8).

## 2. Control & cầu nối r2 → r3 (cộng dồn, r 13,5%)

Control: `model_r3.py` với tham số r2 tái lập tâm r2 **26.778** = `model_out_r2.json` `center` 26.778 (assert trong code, trùng số).

| Bước | Bậc | Tâm (đ/cp) | Δ (đ/cp) |
|---|---|---|---|
| r2 (control) | — | 26.778 | — |
| #1a Tồn quỹ KTPL 36,105 (mã 323) + trích KT+PL 2025 đã nghị quyết chưa ghi sổ 2,202 ⇒ trừ tiền ròng 38,307 tỷ | A | 26.156 | −623 |
| NCI 0,179 tỷ (mã 429) trừ ở cầu EV→Equity (lõi tính trên LN hợp nhất) | A | 26.153 | −3 |
| #1b Luồng KTPL: k = 1,27% × EPV lõi (g = 0); không áp lên liên kết | A | 25.964 | −189 |
| #3 Dự án đô thị: trọng số nhánh xấu 0,3 → 0,4 | A sự kiện / w UL | **25.768** | −196 |
| **Tổng** | | **25.768** | **−1.010** |

Cách tính k: KTPL 2025 = KT 1% + PL 1% × cơ sở 110,11 tỷ (LNST chưa phân phối riêng 136,71 − 26,60 LN từ liên kết; tờ trình 02/2026 tr.83–85) = 2,202 tỷ; mẫu số LN lõi HN 2025 = 217,018 − 43,559 (lãi liên kết) = 173,459 (ước lượng mẫu số) ⇒ k = 1,27%. Tồn (quá khứ, nợ đã phát sinh) và luồng (trích tương lai) tách riêng, không đếm hai lần; không nhân (1−k) vào dòng tiền.

Cơ sở đổi trọng số dự án đô thị (#3): tờ trình 05/2026 (tr.95–97) bổ sung hai kênh rủi ro độc lập mới so với cơ sở r2 (r2 chỉ dựa trên GPMB chưa xong): (i) HĐQT xin gia hạn tiến độ CẢ GĐ1 và GĐ2, NOXH chỉ kinh doanh sau khi điều chỉnh 1/500, tổng mức NOXH sẽ tăng; (ii) tỉnh chưa xác định giá đất cụ thể cho 21,44 ha đã giao ⇒ "chưa có cơ sở hoàn thành nghĩa vụ tài chính về đất đai". Không có dữ kiện mới chiều lên. Mức +0,1 là phán đoán (w UL); độ nhạy w xấu 0,3/0,5 = ±196 đ/cp.

## 3. Bảng chia khối SOTP (giá trị kỳ vọng có trọng số, đ/cp)

| Khối | r2 | r3 | Ghi chú |
|---|---|---|---|
| LN lõi (EPV, g = 0, trước KTPL) | 14.867 | 14.867 | xấu 6.742 / cơ sở 15.575 / tốt 21.575 (w 0,25/0,5/0,25); NP 56,0 / 129,4 / 179,2 tỷ |
| Luồng KTPL (k × EPV lõi) | — | −189 | |
| Liên kết 28,6% (0,7×sổ / EPV bq 3 mốc / TTM×5) | 6.517 | 6.517 | 2.910 / 6.853 / 9.451 (w 0,25/0,5/0,25) |
| Dự án đô thị (NPV = 0 theo giá gốc, vốn ròng 401,4 tỷ) | 5.937 | 5.741 | xấu ×0,7 4.567 (w 0,4) / cơ sở 6.524 (w 0,6) |
| Tiền ròng (tiền + HTM − vay NH − KTPL) | −542 | −1.165 | −33,3 → −71,7 tỷ |
| NCI | — | −3 | |
| **Tâm** | **26.778** | **25.768** | |

Độ nhạy chiết khấu holding lên (liên kết + dự án đô thị), giá trị lấy TRỰC TIẾP từ mô hình (`holding_disc` trên giá trị có trọng số 12.258 đ/cp): **CK 20% ⇒ 23.317 (−2.452, −9,5%) · CK 30% ⇒ 22.091 (−3.677, −14,3%)**. (Sửa lỗi hiển thị 24.103 của bản phản biện.)

## 4. r, neo, độ nhạy

r = 13,5% + β × (lãi huy động 12T hiệu dụng − 7,40%) = 13,5% + 1,0 × (7,40% − 7,40%) = **13,50%**. Lãi huy động: `deposit_rate_vn.effective_deposit_rate(2026-11-29)` = max(Big-4 12T 6,8%, CCTG 12T 7,4% hiệu lực 02/11) = 7,40% (chuỗi cập nhật 16/11/2026). Neo: 13,5% @ 03/11/2026 (7,40%).

| Δ lãi huy động | −100bp | −50bp | +50bp | +100bp |
|---|---|---|---|---|
| β = 1,0 | 27.217 (+5,6%) | 26.465 (+2,7%) | 25.122 (−2,5%) | 24.520 (−4,8%) |
| β = 0,5 | 26.465 (+2,7%) | 26.110 (+1,3%) | 25.439 (−1,3%) | 25.122 (−2,5%) |

Dải Ke 12,3% / 13,4%: 27.535 (+6,9%) / 25.903 (+0,5%). Tâm dùng r 13,5%.

## 5. Độ nhạy theo hạng mục (bậc C hoặc hai chiều; KHÔNG vào tâm)

| Hạng mục | Kịch bản | Tâm | Δ đ/cp |
|---|---|---|---|
| #1 KTPL luồng | k = 10% (trần NQ 2026 KT ≤5% + PL ≤5%) | 24.470 | −1.298 |
| #2 Capex duy trì (C) | 1,5× khấu hao (+6 tỷ/năm, sau thuế 4,8) | 25.198 | −571 |
| | 2,0× khấu hao | 24.627 | −1.141 |
| #6 SG&A (hai chiều) | 1,28% (FY25) | 27.358 | +1.590 |
| | 1,62% (TTM) | 24.901 | −867 |
| #3 Nghĩa vụ tiền đất bổ sung, phần VGS (C, `khong_cong_bo`) | 50 / 100 / 200 tỷ | 24.956 / 24.143 / 22.518 | −813 / −1.625 / −3.251 |
| #3 Trần LN NOXH 10% chi phí (luật bậc B × tỷ trọng NOXH `khong_cong_bo`, giả định 20%/40% vốn ròng, thu hồi 3 năm) | 20% / 40% | 25.445 / 25.122 | −323 / −646 |
| #3 Trọng số nhánh xấu dự án | 0,3 (r2) / 0,5 | 25.964 / 25.573 | +196 / −196 |
| #4 Capex môi trường (C, `khong_cong_bo`) | một lần 10 / 50 tỷ | 25.606 / 24.956 | −163 / −813 |
| Liên kết (giữ từ r2) | base = sổ sách 255,7 | 24.420 | −1.348 |
| | đọc W2(b) 2025 = 70,2 | 26.303 | +535 |
| | trọng số M1 0,45/0,45/0,1 | 24.590 | −1.178 |

Ghi chú: nghĩa vụ đất trừ toàn phần ở mọi nhánh (không nhân hệ số 0,7); giả định VGS chịu phần nghĩa vụ của mình — tỷ lệ chia với đối tác `khong_cong_bo`. Capex 1,5×/2× khấu hao: giả định thiếu hụt là vĩnh viễn, có lá chắn thuế 20%.

## 6. Giả định chính (đầy đủ trong `calc/assumptions.json`)

| Giả định | Giá trị | Bậc | Nguồn/cơ sở |
|---|---|---|---|
| Lõi: DT × (GPM − SG&A) × 0,8, EPV g = 0, RONIC = Ke | giữ r2 | A lịch sử / w UL | GPM 2016–2025 trung vị 3,6%, đáy 2,3–2,6%, TTM 4,3% |
| SG&A | 1,5% giữ | A, hai chiều | FY25 1,28% vs TTM 1,62% (chi phí bán hàng 9T +59%, dịch vụ mua ngoài); chưa đủ để chọn chiều nào bền |
| Capex duy trì | = khấu hao ~12 tỷ/năm | A | Nguyên giá TSCĐ HH+VH +4,90 (2025), +4,01 (9T/26) < KH; TSCĐ HH đã khấu hao 82% (396,9/484,8) ⇒ không thưởng chiều lên |
| KTPL tồn / luồng | 38,307 tỷ / k 1,27% | A | §2 |
| Dự án đô thị | NPV = 0 theo giá gốc, vốn ròng 401,4 tỷ; xấu ×0,7 w 0,4 | A/UL | V4a; tờ trình 05/2026 |
| Liên kết | 3 nhánh giữ r2 | A số, UL phương pháp | không có BCTC liên kết |
| Thuế | 20% | A | thuế hiệu dụng TTM ex-liên kết 20,0% |
| r | 13,50% | luật V1 | §4 |

## 7. Bảng điều kiện đổi số (HAI chiều)

| Mốc | Chiều lên nếu… | Chiều xuống nếu… |
|---|---|---|
| BCTC Q4/2026 (hạn ~30/01/2027) + lãi liên kết | GPM lõi Q4 ≥ 4% và SG&A về ≤1,4% ⇒ xét nâng trọng số lõi tốt; lãi liên kết FY26 ≥ 130 tỷ ⇒ base liên kết EPV bq tăng | GPM Q4 < 3% hoặc SG&A ≥ 1,6% kéo dài ⇒ SG&A base 1,62% (−867); lãi liên kết Q4 lỗ/giảm mạnh ⇒ xem lại nhánh TTM×5 |
| Kiểm toán FY2026 (≤31/03/2027) | chấp nhận toàn phần, thuyết minh tách chi Legend City trong mã 21 ⇒ đóng #2 phân loại | ngoại trừ/nhấn mạnh về dự án đô thị hoặc liên kết ⇒ nhánh xấu dự án ≥0,5, WARNING |
| Quyết định giá đất 21,44 ha / gia hạn dự án | tỉnh duyệt gia hạn + giá đất bằng/thấp hơn số đã nộp ⇒ trọng số xấu về 0,3 | nghĩa vụ đất bổ sung công bố ⇒ trừ CASH_OUTFLOW phần VGS (−1.625 đ/cp mỗi 100 tỷ); không được gia hạn ⇒ xét nhánh thu hồi |
| Mở bán NOXH Kira Home (sau điều chỉnh 1/500) | mở bán đúng giá duyệt, tổng mức được phê duyệt ⇒ đóng một phần #3 | tổng mức tăng mạnh/giá bán khống chế ⇒ áp trần LN NOXH với tỷ trọng thật (−323…−646 hoặc hơn) |
| Nghị quyết phân phối LN 2026 (ĐHĐCĐ 2027) | KT+PL vẫn ~2% cơ sở ⇒ giữ k | trích sát trần 10% ⇒ k 10% (−1.298) |
| Lãi huy động 12T hiệu dụng | giảm 50/100bp ⇒ +697/+1.449 | tăng 50/100bp ⇒ −646/−1.248 |

## 8. Sàn bảo vệ

- **Giá trị sổ sách cổ đông mẹ** 30/09/2026: 1.433,3 tỷ = **23.297 đ/cp**. Sổ sách sau cắt 30% dự án đô thị (vốn ròng) và liên kết: **20.093 đ/cp**. Tài sản ròng hữu hình gần sổ (TSCĐ vô hình 14,7 tỷ).
- **Cổ tức tiền mặt lịch sử** (BCTN 2025 tr.35): 2019 7% · 2020 10% · 2021–2024 trả bằng cổ phiếu · 2025 10% (1.000 đ/cp, đã trả 61,5 tỷ trong 9T/26). Vĩnh viễn 1.000 đ/cp @13,5% = 7.407 đ/cp; bình quân tiền mặt 2019–2025 386 đ/cp/năm ⇒ 2.857 đ/cp. Cổ tức tiền không đều ⇒ sàn cổ tức yếu; sàn chính là sổ sách.

## 9. 5F / moat (tái dùng, kiểm nhanh)

Tái dùng NONE · SCALE/DISTRIBUTION (lập 10/11/2026, < 12 tháng). Kiểm nhanh 29/11: đầu vào HRC tập trung 2 chủ thể nội địa + bảo hộ AD (nhà cung cấp mạnh); đầu ra qua nhà phân phối, sản phẩm đồng nhất; đọc ngành 31/10 (Bobby): ống hàn bán 6T +5,2%, tôn mạ yếu do XK bị chặn, spread HRC giữa chu kỳ ⇒ không đổi moat, không đổi base.

## 10. Hạng mục mở: đóng gì / còn mở gì

| # | Hạng mục | Trạng thái r3 |
|---|---|---|
| 1 | Quỹ KTPL | **ĐÓNG**: tồn + luồng vào base (A) |
| 2 | Capex duy trì | **ĐÓNG số** (A: = khấu hao); MỞ phân loại 33,7 tỷ chênh mã 21 − ΔXDCB 9T/26 (`khong_cong_bo`) |
| 3 | Dự án đô thị | **ĐÓNG một phần**: cơ chế giá vốn Vinaconex xác nhận, trọng số xấu 0,4. MỞ: nghĩa vụ tiền đất bổ sung, tổng mức/vốn còn lại, tỷ trọng NOXH (`khong_cong_bo`, độ nhạy C) |
| 4 | Capex môi trường | MỞ (`khong_cong_bo`, độ nhạy C) |
| 5 | LCTT 9T/26 | ĐÓNG (đọc lại; ghi nội bộ) |
| 6 | SG&A | ĐÓNG quyết định: giữ 1,5% kèm cơ sở hai chiều; chờ Q4 |
| 7 | Hiển thị CK holding | **ĐÓNG**: số trực tiếp từ mô hình (§3) |
| 8 | Liên kết | MỞ trình bày hợp nhất (W2), không có BCTC liên kết |
| 9 | KH 2026 | chỉ tham khảo |

## 11. Cảnh báo quản trị / pháp lý (chỉ WARNING, không vào tâm)

- WARNING: BCTN 2025 tr.27 ghi "đã nộp đủ tiền sử dụng đất… phần diện tích đã được giao GĐ1", trong khi tờ trình 05/2026 tr.95 nêu chưa có cơ sở hoàn thành nghĩa vụ tài chính đất đai do tỉnh chưa xác định giá đất cụ thể ⇒ nghĩa vụ tiềm tàng chưa định lượng.
- WARNING: dự án đô thị kéo dài từ QĐ 2204/2010; GPMB phần còn lại GĐ1 chưa xong; xin gia hạn GĐ1 + GĐ2.
- WARNING: công ty liên kết 28,6% không công bố BCTC; giá trị liên kết dựa hoàn toàn trên phần lãi hợp nhất và cổ tức nhận.
- WARNING: trích KTPL/ĐTPT 2025 đã nghị quyết nhưng chưa hạch toán tới 30/09/2026; chênh 33,7 tỷ tiền chi mã 21 không thành TSCĐ/XDCB chưa có thuyết minh tách (trả trước người bán +20,9; ứng Vinaconex 38,02).
- WARNING: CFO 9T/26 chỉ 40,3 tỷ (9T/25 609,3) do vốn lưu động tăng (phải thu, tồn kho); vay ngắn hạn 1.201,6 tỷ ≈ tiền gửi HTM 1.096,6 tỷ.

## 12. File & khoá

`calc/model_r3.py` · `calc/model_out_r3.json` (gồm V6 nội bộ) · `calc/assumptions.json` · `calc/reconcile.json` · `REPORT.md` · `calc/LOCK_r3_md5.txt`. Không đọc/truy vấn dữ liệu thị trường; thanh khoản và các bước dùng giá (E16, định giá ngược) chạy riêng sau khoá.
