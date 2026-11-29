# DD VGS — cập nhật r3c (bước 8, sau phản biện r1 + r2) · as-of 29/11/2026 · mốc dữ liệu BCTC 30/09/2026

Mô hình: `calc/model_r3c.py` (kế thừa `model_r3b.py` ← `model_r3.py` nguyên văn; thay đổi ghi `# r3b`/`# r3c`; control tái lập tâm r2 26.778, r3 25.768, r3b 27.637 bằng assert) → `calc/model_out_r3c.json`. Giả định: `calc/assumptions_r3c.json` (lint strict 0 vi phạm). Đối chiếu kế toán: `calc/reconcile_r3c.json` (`dd_accounting_reconcile --strict` 0 vi phạm). Đơn vị: đ/cp; tỷ đồng nếu ghi rõ. 61.524.155 cp.

**Thay đổi r3 → r3b → r3c chỉ đến từ hạng mục phản biện r1/r2 (`skeptic/r1.json`, `skeptic/r2.json`); không giả định nào đổi theo giá.** Mọi thay đổi truy về văn bản BCTC đã công bố. Báo cáo này không chứa giá/bội số thị trường.

## 1. Kết luận

- **Tâm kỳ vọng trọng số (r 13,5%): 27.474 đ/cp** (r3 khoá: 25.768; r3b: 27.637; r2: 26.778 trước CK thanh khoản ⇒ +695, +2.6% so với r2).
- Phân phối 18 kết cục (trọng số): **P10 20.826 · P25 23.425 · P50 29.546 · P75 32.145 · P90 35.471** (min 14.289 · max 38.070).
- Hai đầu dải Ke nội địa 12,3–13,4%: **29.240 – 27.609 đ/cp** (tâm @12,3% +6,4% so với base).
- Thay đổi so với r2: bậc A (KTPL tồn + luồng, NCI, văn bản ĐHĐCĐ về dự án đô thị, tài sản dự án ngoài XDCB TM7, dự phòng phải trả) + bậc B (trả trước nhà thầu TM6). Không có BCTC mới sau Q3/2026; r không đổi.
- Rủi ro lớn nhất chưa giới hạn được bằng văn bản: phải thu 481,2 tỷ tập trung 2 khách hàng (độ nhạy tổn thất 10/20/30% = −782/−1.564/−2.346 đ/cp, §5) và nghĩa vụ tiền đất dự án (`khong_cong_bo`).
- Sàn bảo vệ: giá trị sổ sách 23.297 đ/cp; sổ sau cắt 30% liên kết + dự án 19.456; cổ tức tiền mặt không đều (§8).

## 2. Control & cầu nối r2 → r3 → r3b → r3c (cộng dồn, r 13,5%)

| Bước | Bậc | Tâm (đ/cp) | Δ (đ/cp) |
|---|---|---|---|
| r2 (control) | — | 26.778 | — |
| #1a Tồn quỹ KTPL 36,105 (mã 323) + trích KT+PL 2025 đã nghị quyết chưa ghi sổ 2,202 ⇒ trừ tiền ròng 38,307 tỷ | A | 26.156 | −623 |
| NCI 0,179 tỷ (mã 429) trừ ở cầu EV→Equity | A | 26.153 | −3 |
| #1b Luồng KTPL: k = 1,27% × EPV lõi (g = 0); không áp lên liên kết | A | 25.964 | −189 |
| #3 Dự án đô thị: trọng số nhánh xấu 0,3 → 0,4 | A sự kiện / w UL | 25.768 | −196 |
| **r3 (khoá 14:33, mù giá)** | | **25.768** | |
| r3b-A: tiền bồi thường GPMB Legend City 71,472 (ngắn hạn) + 0,187 (dài hạn) — TM7 tr.18, chú thích (*) "sẽ được trừ vào tiền sử dụng đất phải nộp của khu đô thị" ⇒ cộng vào vốn ròng dự án | A | 26.793 | +1.025 |
| r3b-B: trả trước nhà thầu xây dựng (TM6 tr.17): Vinaconex 38,021 · Coteccons 14,045 · Huy An Vĩnh Phúc 6,898 = 58,964 ⇒ cộng vào vốn ròng dự án | B (phân loại vào dự án là suy luận: lõi ống thép không thuê nhà thầu xây dựng; thuyết minh không ghi tên dự án) | 27.637 | +843 |
| r3c: dự phòng phải trả ngắn hạn 10,022 tỷ (CĐKT HN 30/09/2026 mã 322, tr.2) trừ như nợ tương đương tiền | A | **27.474** | −163 |
| **Tổng r2 → r3c** | | **27.474** | **+695** |

Kiểm chéo r3b (phản biện r1): XDCB 900,1 + 71,7 + 59,0 = 1.030,7 tỷ tổng chi phí dự án; 50% ≈ 515 ≈ phần góp Vinaconex 498,7 tỷ (BCC 50:50 theo giá vốn, tờ trình 05/2026 tr.93–94). r3 đã trừ toàn bộ phần góp đối tác nhưng chỉ cộng XDCB ⇒ bỏ sót. Vốn ròng VGS r3b = 1.030,7 − 498,7 = **532,0 tỷ** (r3: 401,4). Phản biện r2 tính lại độc lập 532,006 khớp.
Không đếm hai lần: phải thu khác (TM7) và trả trước người bán (TM6) không nằm trong tiền ròng và không nằm trong EPV lõi.
Vế nợ dự án (phản biện r2): phải trả người bán NH (CĐKT mã 311) 625,7 tỷ (01/01: 128,8) và chi phí phải trả (mã 316) 12,7 tỷ (01/01: 0,9) tăng cùng lúc phải thu khách hàng tăng 388 tỷ — phù hợp với vốn lưu động mảng thương mại thép (suy luận; chi tiết TM14 theo đối tượng/dự án CHƯA đọc trong bản này). Tiền chi mã 21 vượt ΔXDCB 33,7 tỷ (chi bằng tiền). Nếu một phần phải trả thuộc nhà thầu dự án mà chưa vốn hoá vào XDCB thì r3b đã cộng trả trước nhưng chưa cộng nợ tương ứng ⇒ rủi ro chiều xuống, chưa định lượng, ghi nhận mở.
TM7 theo đối tượng: trong 71,47 tỷ GPMB, 44,17 tỷ là Ban QLDA xã Xuân Lãng (có dấu *), 27,61 tỷ là "đối tượng khác" — theo nội dung (a.1) toàn bộ 71,47 tỷ là tiền GPMB có dấu (*) được trừ vào tiền SDĐ ⇒ giữ ở base [A]; độ nhạy chỉ tính phần Ban QLDA: −390 đ/cp (§5).
Cách tính k (giữ r3): KTPL 2025 = KT 1% + PL 1% × cơ sở 110,11 tỷ (tờ trình 02/2026 tr.83–85) = 2,202 tỷ; mẫu số LN lõi HN 2025 = 217,018 − 43,559 = 173,459 (ước lượng mẫu số) ⇒ k = 1,27%. Tồn và luồng tách riêng; khoản trừ luồng = k × giá trị NOPAT lõi (cùng r, cùng g = 0), không nhân (1−k) vào dòng tiền sau tái đầu tư; không đếm hai lần với tồn quỹ.

## 3. Bảng chia khối SOTP (giá trị kỳ vọng có trọng số, đ/cp)

| Khối | r2 | r3 | r3c | Ghi chú |
|---|---|---|---|---|
| LN lõi (EPV, g = 0, trước KTPL) | 14.867 | 14.867 | 14.867 | xấu 6.742 / cơ sở 15.575 / tốt 21.575 (w 0,25/0,5/0,25); NP 56,0 / 129,4 / 179,2 tỷ |
| Luồng KTPL (k × EPV lõi) | — | −189 | −189 | |
| Liên kết 28,6% (0,7×sổ / EPV bq 3 mốc / TTM×5) | 6.517 | 6.517 | 6.517 | 2.910 / 6.853 / 9.451 (w 0,25/0,5/0,25) |
| Dự án đô thị (NPV = 0 theo giá gốc) | 5.937 | 5.741 | 7.609 | vốn ròng 532,0 tỷ; xấu ×0,7 6.053 (w 0,4) / cơ sở 8.647 (w 0,6) |
| Tiền ròng (tiền + HTM − vay NH − KTPL − dự phòng 322) | −542 | −1.165 | -1.328 | -81.7 tỷ |
| NCI | — | −3 | −3 | |
| **Tâm** | **26.778** | **25.768** | **27.474** | |

Độ nhạy chiết khấu holding (liên kết + dự án đô thị, trên giá trị có trọng số 14.126 đ/cp), lấy trực tiếp từ mô hình: **CK 20% ⇒ 24.648 (−2.825, −10,3%) · CK 30% ⇒ 23.236 (−4.238, −15,4%)**.

## 4. r, neo, độ nhạy

r = 13,5% + β × (lãi huy động 12T hiệu dụng − 7,40%) = 13,5% + 1,0 × (7,40% − 7,40%) = **13,50%**. Lãi huy động: `deposit_rate_vn.effective_deposit_rate(2026-11-29)` = max(Big-4 12T 6,8%, CCTG 12T 7,4% hiệu lực 02/11) = 7,40%. Neo: 13,5% @ 03/11/2026 (7,40%).

| Δ lãi huy động | −100bp | −50bp | +50bp | +100bp |
|---|---|---|---|---|
| β = 1,0 | 28.922 (+5,3%) | 28.170 (+2,5%) | 26.827 (−2,4%) | 26.225 (−4,5%) |
| β = 0,5 | 28.170 (+2,5%) | 27.815 (+1,2%) | 27.145 (−1,2%) | 26.827 (−2,4%) |

Dải Ke 12,3% / 13,4%: 29.240 (+6,4%) / 27.609 (+0,5%). Tâm dùng r 13,5% (luật V1; cao hơn đầu trên dải Ke 0,1 điểm %, chiều rẻ được ghi nhận ở dải).

## 5. Độ nhạy theo hạng mục (bậc C hoặc hai chiều; KHÔNG vào tâm)

| Hạng mục | Kịch bản | Tâm | Δ đ/cp |
|---|---|---|---|
| Phải thu tập trung 2 khách hàng 481,2 tỷ (C, tuổi nợ `khong_cong_bo`; trước thuế, không lá chắn thuế) | tổn thất 10% / 20% / 30% | 26.692 / 25.909 / 25.127 | −782 / −1.564 / −2.346 |
| r3b-B trả trước nhà thầu | bỏ 58,964 khỏi dự án (nếu không thuộc Legend City) | 26.630 | −843 |
| r3c GPMB theo đối tượng | chỉ tính 44,17 tỷ Ban QLDA (bỏ 27,30 "đối tượng khác") | 27.083 | −390 |
| #1 KTPL luồng | k = 10% (trần NQ 2026 KT ≤5% + PL ≤5%) / k = 0 | 26.176 / 27.662 | −1.298 / +189 |
| #2 Capex duy trì (C) | 1,5× / 2,0× khấu hao (thiếu hụt vĩnh viễn, lá chắn thuế 20%) | 26.903 / 26.333 | −571 / −1.141 |
| #6 SG&A (hai chiều) | 1,28% (FY25) / 1,62% (TTM) | 29.064 / 26.606 | +1.590 / −867 |
| #3 Nghĩa vụ tiền đất bổ sung, phần VGS (C, `khong_cong_bo`) | 50 / 100 / 200 tỷ | 26.661 / 25.848 / 24.223 | −813 / −1.625 / −3.251 |
| #3 Trần LN NOXH 10% chi phí (luật B × tỷ trọng NOXH `khong_cong_bo`) | 20% / 40% vốn ròng | 27.045 / 26.617 | −428 / −857 |
| #3 Trọng số nhánh xấu dự án | 0,3 (r2) / 0,5 | 27.733 / 27.214 | +259 / −259 |
| #4 Capex môi trường (C, `khong_cong_bo`) | một lần 10 / 50 tỷ | 27.311 / 26.661 | −163 / −813 |
| Liên kết | base = sổ sách 255,7 / đọc W2(b) / trọng số M1 0,45/0,45/0,1 | 26.126 / 28.008 / 26.295 | −1.348 / +535 / −1.178 |
| Liên kết bỏ trùng Q4/2025 | FY24, FY25, 9T/26×4/3 thay bq 3 mốc có trùng quý | 27.485 | +11 |
| Chênh lãi âm (C) | CP tài chính 42,8 − DT tài chính 32,1 (9T/26), quy năm, sau thuế, vĩnh viễn | 26.098 | −1.375 |

Nghĩa vụ đất: trừ toàn phần ở mọi nhánh. Trình bày ròng: tiền bồi thường GPMB 71,7 tỷ đã nằm trong tài sản dự án (r3b-A) và sẽ được trừ vào tiền sử dụng đất phải nộp — nếu nghĩa vụ đất phải nộp là X, tiền chi thêm = X − 71,7 nhưng tài sản 71,7 cũng được dùng hết ⇒ ảnh hưởng giá trị = −X; độ nhạy giữ dạng tổng. Mức 200 tỷ là trần minh hoạ (`khong_cong_bo`), không có cơ sở định lượng công bố. Chênh lãi âm: chi phí lãi đã nằm một phần trong LN lõi lịch sử làm cơ sở EPV; độ nhạy này đếm lại toàn phần ⇒ cận xấu. Tổn thất phải thu: không trích dự phòng ở 30/09/2026 (TM5), không có tuổi nợ ⇒ chỉ độ nhạy; khoản đã thu hồi/phát sinh dự phòng ở BCTC Q4/2026 là mốc đổi số (§7).

## 6. Giả định chính (đầy đủ trong `calc/assumptions_r3c.json`)

| Giả định | Giá trị | Bậc | Nguồn/cơ sở |
|---|---|---|---|
| Lõi: DT × (GPM − SG&A) × 0,8, EPV g = 0, RONIC = Ke | giữ r2 | A lịch sử / w UL | GPM 2016–2025 trung vị 3,6%, đáy 2,3–2,6%, TTM 4,3% |
| SG&A | 1,5% giữ | A, hai chiều | FY25 1,28% vs TTM 1,62% (chi phí bán hàng 9T +59%, dịch vụ mua ngoài); chưa đủ để chọn chiều nào bền |
| Capex duy trì | = khấu hao ~12 tỷ/năm | A | Nguyên giá TSCĐ HH+VH +4,90 (2025), +4,01 (9T/26) < KH; TSCĐ HH đã khấu hao 82% (396,9/484,8) ⇒ không thưởng chiều lên |
| KTPL tồn / luồng | 38,307 tỷ / k 1,27% | A | §2 |
| Dự án đô thị | NPV = 0 theo giá gốc, vốn ròng 532,0 tỷ (XDCB 900,1 + GPMB 71,7 [A] + trả trước nhà thầu 59,0 [B] − góp Vinaconex 498,7); xấu ×0,7 w 0,4 | A/B/UL | V4a; TM6/TM7 BCTC Q3/2026; tờ trình 05/2026 |
| Liên kết | 3 nhánh giữ r2 | A số, UL phương pháp | không có BCTC liên kết |
| Dự phòng phải trả NH | 10,022 tỷ trừ ở tiền ròng (r3c) | A | CĐKT HN 30/09/2026 mã 322 |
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
| Phải thu 2 khách hàng 481,2 tỷ (BCTC Q4/2026 TM5) | thu hồi phần lớn (số dư 2 khách hàng giảm ≥50%) không phát sinh dự phòng ⇒ đóng hạng mục | trích dự phòng/giãn nợ ⇒ trừ theo tỷ lệ thực (−782 mỗi 10%), WARNING tín dụng |
| Lãi huy động 12T hiệu dụng | giảm 50/100bp ⇒ +697/+1.449 | tăng 50/100bp ⇒ −646/−1.248 |

## 8. Sàn bảo vệ

- **Giá trị sổ sách cổ đông mẹ** 30/09/2026: 1.433,3 tỷ = **23.297 đ/cp**. Sổ sách sau cắt 30% dự án đô thị (vốn ròng r3b 532,0) và liên kết: **19.456 đ/cp**. Tài sản ròng hữu hình gần sổ (TSCĐ vô hình 14,7 tỷ).
- **Cổ tức tiền mặt lịch sử** (BCTN 2025 tr.35): 2019 7% · 2020 10% · 2021–2024 trả bằng cổ phiếu · 2025 10% (1.000 đ/cp, đã trả 61,5 tỷ trong 9T/26). Vĩnh viễn 1.000 đ/cp @13,5% = 7.407 đ/cp; bình quân tiền mặt 2019–2025 386 đ/cp/năm ⇒ 2.857 đ/cp. Cổ tức tiền không đều ⇒ sàn cổ tức yếu; sàn chính là sổ sách.

## 9. 5F / moat (tái dùng, kiểm nhanh)

Tái dùng NONE · SCALE/DISTRIBUTION (lập 10/11/2026, < 12 tháng). Kiểm nhanh 29/11: đầu vào HRC tập trung 2 chủ thể nội địa + bảo hộ AD (nhà cung cấp mạnh); đầu ra qua nhà phân phối, sản phẩm đồng nhất; đọc ngành 31/10 (Bobby): ống hàn bán 6T +5,2%, tôn mạ yếu do XK bị chặn, spread HRC giữa chu kỳ ⇒ không đổi moat, không đổi base.

## 10. Hạng mục mở: đóng gì / còn mở gì

| # | Hạng mục | Trạng thái r3 |
|---|---|---|
| 1 | Quỹ KTPL | **ĐÓNG**: tồn + luồng vào base (A) |
| 2 | Capex duy trì | **ĐÓNG số** (A: = khấu hao); MỞ phân loại 33,7 tỷ chênh mã 21 − ΔXDCB 9T/26 (`khong_cong_bo`) |
| 3 | Dự án đô thị | **ĐÓNG một phần**: cơ chế giá vốn Vinaconex xác nhận; tài sản ngoài XDCB (GPMB 71,7 [A], trả trước nhà thầu 59,0 [B]) đã vào vốn ròng (r3b); trọng số xấu 0,4. MỞ: nghĩa vụ tiền đất bổ sung, tổng mức/vốn còn lại, tỷ trọng NOXH (`khong_cong_bo`, độ nhạy C) |
| 4 | Capex môi trường | MỞ (`khong_cong_bo`, độ nhạy C) |
| 5 | LCTT 9T/26 | ĐÓNG (đọc lại; ghi nội bộ) |
| 6 | SG&A | ĐÓNG quyết định: giữ 1,5% kèm cơ sở hai chiều; chờ Q4 |
| 7 | Hiển thị CK holding | **ĐÓNG**: số trực tiếp từ mô hình (§3) |
| r1-a | Bỏ sót tài sản dự án ngoài XDCB (skeptic r1) | **ĐÓNG** r3b (A + B, B có độ nhạy bỏ ra) |
| r1-b | Trùng Q4/2025 trong bq liên kết | **ĐÓNG**: độ nhạy bỏ trùng +11 đ/cp, không trọng yếu |
| r1-c | Tập trung phải thu / chênh lãi âm | **ĐÓNG trình bày**: WARNING §11 + độ nhạy C (chênh lãi −1.375) |
| r2-a | Phải thu 481,2 tỷ chưa giới hạn (skeptic r2 killer) | **ĐÓNG trình bày**: độ nhạy 10/20/30% + mốc §7; tuổi nợ `khong_cong_bo` |
| r2-b | Dự phòng phải trả 10,0 tỷ (mã 322) | **ĐÓNG**: trừ base (r3c, −163) |
| r2-c | Chênh 27,3 tỷ TM7 a.1 vs a.2 | **ĐÓNG**: là phân loại theo đối tượng; độ nhạy −390 |
| r2-d | Vế nợ dự án TM14/TM17 | MỞ: chưa đọc chi tiết TM14 theo dự án; ghi nhận rủi ro chiều xuống chưa định lượng (§2) |
| 8 | Liên kết | MỞ trình bày hợp nhất (W2), không có BCTC liên kết |
| 9 | KH 2026 | chỉ tham khảo |

## 11. Cảnh báo quản trị / pháp lý (chỉ WARNING, không vào tâm)

- WARNING: BCTN 2025 tr.27 ghi "đã nộp đủ tiền sử dụng đất… phần diện tích đã được giao GĐ1", trong khi tờ trình 05/2026 tr.95 nêu chưa có cơ sở hoàn thành nghĩa vụ tài chính đất đai do tỉnh chưa xác định giá đất cụ thể ⇒ nghĩa vụ tiềm tàng chưa định lượng.
- WARNING: dự án đô thị kéo dài từ QĐ 2204/2010; GPMB phần còn lại GĐ1 chưa xong; xin gia hạn GĐ1 + GĐ2.
- WARNING: công ty liên kết 28,6% không công bố BCTC; giá trị liên kết dựa hoàn toàn trên phần lãi hợp nhất và cổ tức nhận.
- WARNING: trích KTPL/ĐTPT 2025 đã nghị quyết nhưng chưa hạch toán tới 30/09/2026; chênh 33,7 tỷ tiền chi mã 21 không thành TSCĐ/XDCB chưa có thuyết minh tách (trả trước người bán +20,9; ứng Vinaconex 38,02).
- WARNING (r3b): phải thu khách hàng 651,1 tỷ (01/01: 262,6) tập trung 2 khách hàng — Công ty TNHH Kinh doanh Thiết bị Vật tư Xây dựng 284,5 tỷ (01/01: 8,0) và Công ty TNHH Điện Xanh Châu Á 196,7 tỷ (01/01: 69,1) = 74% tổng, không trích dự phòng (TM5 tr.17, tự đối chiếu ảnh). Quan hệ liên quan: không có trong TM33 (bên liên quan chỉ cổ tức + 23,75 triệu); tuổi nợ `khong_cong_bo`.
- WARNING (r3b): chênh lãi âm — chi phí tài chính 9T/26 42,8 tỷ > doanh thu tài chính 32,1 tỷ trong khi vay ngắn hạn ≈ tiền gửi HTM.
- WARNING: CFO 9T/26 chỉ 40,3 tỷ (9T/25 609,3) do vốn lưu động tăng (phải thu, tồn kho); vay ngắn hạn 1.201,6 tỷ ≈ tiền gửi HTM 1.096,6 tỷ.

## 12. File & khoá

r3 khoá: `calc/LOCK_r3_md5.txt` (14:33, mù giá). r3b: `calc/LOCK_r3b_md5.txt`. r3c: `calc/model_r3c.py` · `calc/model_out_r3c.json` · `calc/assumptions_r3c.json` · `calc/reconcile_r3c.json` · `REPORT_r3c.md` · `calc/LOCK_r3c_md5.txt`. Các bước dùng giá ở `post_lock/` (`post_lock_out_r3c.json`).
