# SIP — DD cập nhật r4 (mốc dữ liệu 30/09/2026, as-of 29/11/2026) — ĐỊNH GIÁ MÙ GIÁ

Mô hình: `calc/model_r4.py` (import nguyên `calc/base_r3/model_core.py`, không sửa) · giả định khoá `calc/assumptions.json` (lint strict 0 vi phạm) · đối chiếu `calc/reconcile.json` (`dd_accounting_reconcile --strict` 0 vi phạm) · output `calc/r4_output.json` · khoá `calc/LOCK_r4_md5.txt`. Mọi số đ/cp, TRƯỚC chiết khấu thanh khoản (bước sau). Không dùng thị giá/vốn hoá/bội số/khối lượng.

## 0. Kết luận

| Cơ sở | Tâm kỳ vọng | P10 | P50 | P90 | min | max |
|---|---|---|---|---|---|---|
| **SAU quyền (as-of 29/11, đã trừ cổ tức tiền 4.500 đ/cp, GDKHQ 19/11)** | **51.954** | **40.600** | **50.748** | **67.423** | 29.916 | 76.708 |
| Trước quyền (đối chiếu) | 56.454 | 45.100 | 55.248 | 71.923 | 34.416 | 81.208 |

11.664 kết cục (tích Descartes các trục độc lập), r = 13,5%. Phân vị có trọng số mid-block (`wpct`).
**E15 — Tâm @ Ke 12,3% (cùng mô hình, chỉ đổi r): 55.096 đ/cp (+6,0% so với tâm base).** Tâm @ Ke 13,4%: 52.198 (+0,5%).

## 1. Cầu nối r3 → r4 (mỗi bước MỘT hạng mục, cộng dồn; tâm trước quyền)

| Bước | Hạng mục | Bậc | Tâm | Δ |
|---|---|---|---|---|
| 0 | r3 control (`center_pre` @13,5%, assert tái lập 55.233,747 — khớp cả `M.run` và `value4` cách cũ trên toàn lưới) | — | 55.234 | — |
| — | r 13,5% → 13,5% (lãi 12T hiệu dụng không đổi 7,40%) | A | 55.234 | 0 |
| 1 | #8a KTPL: trục 7,25%/9,04% → 7,25%/7,37% (9,04% lệch cơ sở: quỹ 2026 trích từ LN 2025; 97,5/1.322,9 = 7,37%) — cách trừ cũ | A | 55.620 | +387 |
| 2 | #8b KTPL ở lõi vận hành: khoản trừ = k × NOPAT/(r − g) (g trục 2/3/4%), bỏ nhân (1−k); nhánh đất + kdef (hữu hạn) giữ cách r3; tồn quỹ 638,8 trừ riêng | A (phương pháp) | 55.119 | −501 |
| 3 | #1 G16: PV cam kết thuê vượt run-rate 1,251 tỷ/năm, sau thuế, ×(1−NCI LN); >5 năm rải đều 30 năm = 51,2 tỷ | A (số) / C (lịch) | 54.907 | −212 |
| 4 | #2 VAT khấu trừ 890,5 − DTL 123,7 = 766,8, ×(1−NCI LN): trục sổ p0,75 / 0 p0,25 | A tồn tại / B thời điểm | 57.080 | +2.173 |
| 5 | #3 NCI tài sản ròng con: 8,5/20/31% (.25/.5/.25) → 9,9/20/31% (.4/.4/.2) | A tỉ lệ / B phân bổ | 57.383 | +302 |
| 6 | #4 ha đã cho thuê 9T26 trừ khỏi 937,1: 21,5 / 43 ha (đều) | B | 56.884 | −499 |
| 7 | #12 GPM lõi: ×1 p0,65 / ×0,9457 p0,35 | B | **56.454** | −430 |
| 8 | #9 trừ cổ tức tiền 4.500 đ/cp (tiền ra khỏi mẹ, không NCI) | A | **51.954** | −4.500 |

Cơ sở chọn trọng số (tự chọn; tiền lệ ITEMS chỉ tham khảo):
- **#2**: tài sản có trên sổ, được soát xét (TM17 6T: 863,8 → 878,4; Q3 890,5) ⇒ luật base = sổ sách, nhất quán với tạm ứng. Để p0,25 = "số dư quay vòng với capex, không bao giờ về tiền". DTL 123,7 KHÔNG trùng `taxdef` (TM31.3: LN chưa chịu thuế 108,4, chênh giá vốn, đánh giá lại đầu tư — không phải thuế trên DT chưa thực hiện) ⇒ trừ trong cùng hạng mục. Không đặt 0,9 như tiền lệ vì thời điểm thu hồi không công bố.
- **#3**: 9,9% (NCI/VCSH) và 8,5% (NCI/LNST) đều chỉ về phía thấp, nhưng 9,9% là tỉ lệ trên VCSH HN chứ không phải trên tài sản tài chính ròng của con; hai con lớn không sở hữu toàn bộ có NCI 31% (VRG Long Thành 69%) và 42% (Long Đức 57,95%) ⇒ giữ đuôi 31%, dời trọng số về 9,9% ở mức 0,4 (không 0,5). E[NCI] 20,25% → 18,16%.
- **#4**: 21,5 ha = tốc độ 2025 (28,6 ha, AR25) × 0,75 năm; 43 ha = tiền thuê nhận trong 9T (ΔDT chưa thực hiện 1.701,8 + phân bổ 341,8 = 2.043,6) / giá gộp vùng ~46,7 tỷ/ha. Hai cách có dữ liệu ⇒ đều. Không đếm hai lần: tiền thuê 9T đã nằm trong tiền/HTM và DT chưa thực hiện ở CĐKT 30/09.
- **#12**: 9T26 GPM 15,3% < TTM 15,7%; 6/7 năm 2019–25 thấp hơn TTM, 2021 đạt 16,7% ⇒ có lý do quy về trung bình nhưng không chắc chắn ⇒ p0,35.

## 2. Biến thể song song (tâm SAU quyền; mỗi dòng đổi MỘT thứ so với r4)

| Biến thể | Tâm | Δ |
|---|---|---|
| KTPL: **không trừ dòng trích** ở lõi (đối chiếu #8) | 54.130 | +2.176 |
| KTPL: cách cũ r3 (1−k) với tỉ lệ mới | 52.445 | +491 |
| G16 rải >5 năm trong 20 năm / 45 năm / không trừ | 51.898 / 51.997 / 52.166 | −56 / +43 / +212 |
| #7 mất trọn tạm ứng 643,7 (C) | 49.295 | −2.659 |
| VAT−DTL = 0 | 49.781 | −2.173 |
| NCI 9,9% cố định / trục r3 | 53.411 / 51.651 | +1.457 / −302 |
| ha 0 (r3) / 60 ha | 52.453 / 51.524 | +499 / −429 |
| GPM ×1 | 52.384 | +430 |
| perha ×0,75 / ×1,25 cố định | 48.453 / 55.455 | −3.501 / +3.501 |
| Tín dụng tổn thất 30% cố định (C) | 47.831 | −4.123 |
| Thu hồi chi phí đất 60% (C) | 49.298 | −2.656 |

## 3. Suất chiết khấu

r = 13,5% + 1,0 × (7,40% − 7,40%) = **13,5%**. Lãi 12T hiệu dụng `effective_deposit_rate('2026-11-29')` = 7,40% (nguồn cctg_12m, điểm báo giá 02/11/2026, chuỗi cập nhật 16/11/2026; Big-4 12M 6,8%); neo 03/11/2026 = 7,40%. Lưu ý: điểm báo giá CCTG gốc cũ 27 ngày, chuỗi làm mới 16/11 không đổi.

| r | 12,5% | 13,0% | **13,5%** | 14,0% | 14,5% | Ke 12,3% | Ke 13,4% |
|---|---|---|---|---|---|---|---|
| Tâm sau quyền | 54.538 | 53.205 | **51.954** | 50.778 | 49.670 | 55.096 | 52.198 |

Dải Ke nội địa β1,1: 12,3–13,4% ⇒ tâm 52.198–55.096 đ/cp.

## 4. #5 Kiểm chéo 12 tỷ/ha ròng (bậc B)

Giá chào Tây Ninh Q2/2026 179,6 USD/m²/chu kỳ (C&W qua Bobby §1c) × 26.000 đ/USD ⇒ ~46,7 tỷ/ha gộp. × biên gộp mảng đất 9T26 69% (TM25/27: 235,8/341,8, trên giá vốn LỊCH SỬ) × (1−20%) ⇒ **25,8 tỷ/ha — NGOÀI dải ×0,75–×1,25 (9–15 tỷ/ha), phía trên.**
Nhưng phép kiểm chéo này không cho cơ sở rõ để đổi trục: (i) giá chào ≠ giá thực thu, 72% quỹ đất ở Phước Đông B (vệ tinh, lấp ~25%), giá Tây Ninh −6,8% YoY; (ii) biên 69% trên giá vốn cũ, quỹ mới chịu đền bù tăng; (iii) 937,1 ha là đất thương phẩm (2.441 × 38,4%) nên tỉ lệ thương phẩm không phải nút thắt, nhưng chi phí hạ tầng tương lai không công bố. Để ra 12 tỷ/ha ở biên 50% cần giá thực thu thấp hơn giá chào ~36% — khả dĩ cho đất vệ tinh. **Kết luận: kiểm chéo ở giá chào + biên lịch sử nằm ngoài dải (trên); với giả định thực thu/biên cho đất mới, 12 nằm trong dải ⇒ giữ trục ×0,75/1/1,25 (đối xứng)**; ghi là rủi ro chiều LÊN chưa định lượng. Không đếm hai lần: nhánh `sunk` chỉ hoàn chi phí đã chi theo giá vốn.

## 5. Cạnh tranh 5F (tái dùng 07/11/2026, <12 tháng) + kiểm nhanh

NARROW · LOCATION/REGULATORY, không bền ⇒ RONIC = Ke ở lõi (giữ). Kiểm nhanh 29/11: (1) G16 đóng — không có tiền thuê đất trả Nhà nước lớn ngoài cam kết thuê văn phòng 375,6 tỷ; quyền thuê đất KCN đã vốn hoá trong BĐSĐT (chính sách 3.7, khấu hao 50 năm) ⇒ lực "nhà cung cấp – Nhà nước" không thêm chi phí định kỳ mới. (2) Đọc ngành Bobby 01/11: Tây Ninh lấp đầy ~61%, giá −6,8% YoY ⇒ rủi ro số 1 (tốc độ & giá 937 ha) không đổi. Không đổi tier.

## 6. Sàn bảo vệ (từ CĐKT 30/09/2026, không thị giá)

| Đo | Trước quyền | Sau quyền (−1.089,5 tỷ cổ tức) |
|---|---|---|
| Công ty mẹ (riêng): tiền 221,2 + trái phiếu 1.792,4 + HTM 6.912,2 − vay 5.491,9 − CP phải trả DH 2.652,8 = 781,1; − KTPL 638,8 | 588 | **−3.912** |
| HN thuộc mẹ: tài sản tài chính ròng HN 5.051,1 (đã trừ vay và CP hạ tầng phải trả 3.262,8), con × (1 − NCI 9,9%), − KTPL | 16.478 | **11.978** |
| Như trên, NCI 31% | 12.756 | 8.256 |

Sàn chưa trừ tổn thất tín dụng (30% trên phần không TSĐB ~4.340 tỷ ⇒ −5.378 đ/cp) và không cộng DT chưa thực hiện (phi tiền). Cổ tức 1.089,5 lớn hơn tài sản tài chính ròng của mẹ riêng ⇒ mẹ phụ thuộc cổ tức con/tiền thuê nhận trước để chi trả: ghi WARNING, không đổi base.

## 7. WARNING ngoài base

- **#7**: tạm ứng 643,7 "để tìm hiểu và mua đất"; trong đó **635,5 tỷ là phải thu BÊN LIÊN QUAN (các cá nhân)** theo TM8/TM32 6T soát xét (thu hồi 2,7 / chi thêm 2,9 trong 6T). Base theo sổ; biến thể mất trọn −2.659 đ/cp.
- **#6**: cho CTCK vay 4.223,4 (68,93% không TSĐB của bên vay) + trái phiếu 1.792,4 (Thời Đại Mới T&T 1.000,7): theo TM32 KHÔNG phải BLQ — căn cứ giữ trọng số 0,6 ở 0% tổn thất; danh tính CTCK không công bố. Song song: vay ngân hàng tín chấp ~4,37 nghìn tỷ "bổ sung vốn lưu động".
- Q3/2026 chưa soát xét; số đọc từ ảnh scan.

## 8. Hạng mục mở: đóng gì / còn mở gì

| # | Trạng thái r4 |
|---|---|
| 1 G16 | ĐÓNG (A): trừ PV vượt run-rate 51,2 tỷ; lịch >5 năm = độ nhạy (±56 đ/cp) |
| 2 VAT−DTL | ĐÓNG vào base có trục (p0,75); thời điểm thu hồi còn mở (B) |
| 3 NCI | MỘT PHẦN: tỉ lệ sở hữu A; phân bổ tài sản ròng theo con `khong_cong_bo` |
| 4 ha 9T26 | vào base B (21,5/43); số ha `khong_cong_bo` |
| 5 12 tỷ/ha | MỞ (C mức ròng): kiểm chéo ghi ở §4, giữ trục |
| 6 bên vay | MỘT PHẦN: không BLQ (A); tổn thất C |
| 7 tạm ứng | Bản chất đóng (BLQ, A); thu hồi C |
| 8 KTPL | ĐÓNG (A): 7,37% + phương pháp dòng trích |
| 9 quyền | ĐÓNG (A): cơ sở sau quyền, số CP không đổi |
| 10 capex | ĐÓNG: 234,0 NPV0 (`cip_or_npv0_accounted=true`); D3 tuân thủ không có số |
| 11 Q3 chưa soát xét | giữ Q3, 6T soát xét kiểm chéo cấu trúc khớp |
| 12 GPM | base B (p0,35) |

## 9. Bảng điều kiện đổi số (HAI chiều)

| Dữ kiện mới | Chiều LÊN nếu | Chiều XUỐNG nếu | Tác động ước |
|---|---|---|---|
| BCTC Q4/2026 & kiểm toán 2026 | VAT khấu trừ giảm thành tiền; GPM ≥15,5%; tạm ứng BLQ thu hồi | VAT tiếp tục tăng (quay vòng); GPM về ~14,6%; DP tín dụng/trái phiếu; ý kiến ngoại trừ | VAT +724 (p→1) / −2.173 (→0); GPM +430 / −800 (×0,9457 p1); tín dụng tới −4.100 |
| Thuyết minh số ha cho thuê 2026 | <21,5 ha (ít nhưng còn quỹ) hoặc giá/ha ngụ ý cao | >43 ha ở giá thấp (giá thực thu < 30 tỷ/ha gộp) | mỗi 50 ha thêm ≈ −770; perha ×0,75/×1,25 ∓3.500 |
| Danh tính bên vay CTCK/trái phiếu | Tổ chức có TSĐB/xếp hạng, đáo hạn đúng hạn | Bên vay liên quan gián tiếp tới cổ đông/HĐQT, gia hạn | 0 → −4.100 (30%) |
| Lấy ý kiến cổ đông bằng văn bản 12/2026 | Cổ tức/chia thêm từ tiền thừa, không phát hành | Phát hành pha loãng, đầu tư ngoài ngành, bảo lãnh | chưa định lượng (C) |
| Giá thuê vùng (C&W Q3–Q4/2026) | Tây Ninh lấp đầy/giá tăng | Giá tiếp tục giảm, hấp thụ yếu | qua trục perha/đất |
| Chi phí hạ tầng tương lai / đền bù | Đền bù GĐ3 hoàn tất trong dự toán | Đền bù tăng (bảng giá đất mới) | recover 60% −2.656 |

## 10. LOCK + tái lập

`python3 calc/base_r3/model_core.py` (CONTROL r3) · `python3 calc/model_r4.py` (control + cầu + phân phối + biến thể → `calc/r4_output.json`, có V6 nội bộ) · `python3 ../../../../bin/dd_accounting_reconcile.py calc/reconcile.json --strict` · `/usr/bin/python3 ../../../../bin/dd_assumptions_lint.py calc/assumptions.json`. md5 + giờ ICT: `calc/LOCK_r4_md5.txt`.
