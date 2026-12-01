# DD PVP r7: thu hẹp khoản trừ NPV tàu mới về đúng đối tượng có bằng chứng · mốc BCTC 30/09/2026 (lập 01/12/2026)

Mô hình: `calc_r7/model_r7.py` (import nguyên văn r6 `calc/model_r6.py`, chỉ đổi đối tượng bị NPV âm; control tái lập tâm r6 23.263 bằng assert) → `calc_r7/model_r7_out.json`. Giả định khoá trước khi tính: `calc_r7/R7_assumptions.md` (md5 trong `calc_r7/LOCK_r7_pre.txt`). Đơn vị đ/cp, tỷ đồng. 103.702.452 cp. Báo cáo không chứa giá/bội số thị trường của mã.
Khai báo: người dựng đã thấy giá tham chiếu và một con số thử do người giao việc tính trước khi khoá; phạm vi trừ NPV do luật user quyết, không chọn theo giá.
Luật áp (user chốt): dự án mới NPV = 0 là mặc định; chỉ trừ khi có bằng chứng cụ thể, và chỉ phủ đúng đối tượng có bằng chứng.
Mọi khối khác giữ nguyên r6 (`REPORT.md`) và r3 (`../../dd_redo_20261105/PVP/REPORT_r3.md`).

## 1. Kết quả (trước chiết khấu thanh khoản)
| | r6 | r7 |
|---|---|---|
| Tâm kỳ vọng trọng số (270 kết cục) | 23.263 | **23.879** (+2.6%) |
| Nhánh cước xấu / cơ sở / tốt (0,275 / 0,45 / 0,275) | 15.239 / 25.284 / 27.978 | 17.480 / 25.284 / 27.978 |
| P10 / P50 / P90 | 13.342 / 24.837 / 29.128 | 16.634 / 24.837 / 29.127 |

Thay đổi duy nhất: ở nhánh cước xấu, −30% áp trên tối đa 56,5 triệu USD (Aframax số 2) thay vì cả gói 116 triệu USD. Kỳ vọng trọng số của khoản trừ còn 103 tỷ (-995 đ/cp).
- Tâm @ Ke 12,3%: 24.351 đ/cp (+2.0%).
- **Rủi ro số 1:** biên của đội tàu hiện hữu khi cước về mức trước cú sốc. Nhánh cơ sở dùng biên đo 9T/2025 (EBITDA 406 trên doanh thu 668); nếu chi phí 2026 giữ nguyên ở doanh thu đó, tâm −1.515 (-6.3%).

## 2. Doanh thu theo dòng (V10a, b)
| Tỷ đồng | 2025 thực | 9T/26 ×4/3 | Q3/26 ×4 | Kế hoạch 2026 | Cơ sở năm 1 | Cơ sở năm 2+ |
|---|---|---|---|---|---|---|
| Vận tải (đội tàu) | 9T/25 501,1 (×4/3 = 668); cả năm theo mảng: chưa trích | 1.097 | 898 | không công bố theo mảng | **898** | **668** |
| FSO Đại Hùng Queen | 9T/25 182,9 | 237 | 239 | — | theo lịch cam kết hợp đồng (không đổi) | |
| Thương mại LPG (biên ~0) | Q3/25 451,8 | chưa tách | 1.089 | — | không mô hình hoá (lãi gộp Q3 0,06) | |
| Uỷ thác khai thác tàu (biên ~0) | Q3/25 147,3 | chưa tách | 1.120 | — | không mô hình hoá (lãi gộp Q3 0,66) | |
| Tổng doanh thu thuần | 2.405 (BQ cộng 4 quý) | 2.941 | 3.354 | 2.700 (tổng doanh thu; LNTT 270) | — | — |

9T/26 đã đạt 2.206 doanh thu (82% kế hoạch) và 348,9 LNTT (129% kế hoạch). Năm 2026 ước doanh thu vận tải 1.047 nếu Q4 bằng Q3.

**Vì sao cơ sở năm 1 (898) thấp hơn 9T quy năm (1.097):** Q2 (365,5) cao hơn hai quý còn lại (232,6 và 224,4); Q3 là quý gần nhất.
**Vì sao năm 2+ (668) thấp hơn run-rate:** đây là doanh thu của cùng đội tàu trước cú sốc cước (9T/25). Đọc ngành khoá trước 29/10 (`sector_read_oil_gas_shipping_20261029.md`): chỉ số cước dầu thô trung vị −41% tới 31/03/2027 và −61% tới 30/09/2027, nhãn chu kỳ 0,55. BCTC không công bố cơ cấu hợp đồng định hạn/giao ngay nên không quy đổi chỉ số cước sang doanh thu theo từng tàu được (`khong_cong_bo`).
Nhánh xấu: 668 ngay từ năm 1. Nhánh tốt: 1.097 giữ.

## 3. Giá vốn co giãn và biên (V10c, d)
Số đo theo quý 2026 (khấu hao đội tàu ~42,7/quý):

| Quý | Doanh thu | Lãi gộp (biên) | Chi phí tiền mặt | EBITDA (biên) |
|---|---|---|---|---|
| Q1 | 232,6 | 76,0 (32,7%) | 113,9 | 118,7 (51,0%) |
| Q2 | 365,5 | 146,5 (40,1%) | 176,3 | 189,2 (51,8%) |
| Q3 | 224,4 | 70,4 (31,4%) | 111,3 | 113,1 (50,4%) |

Chi phí tiền mặt/quý = 6,4 + 0,465 × doanh thu (khớp 3 điểm, sai số dưới 1 tỷ; ước lượng). Không nhánh nào giữ giá vốn theo số tuyệt đối.

| Nhánh | Doanh thu năm 1 / 2+ | EBITDA năm 1 / 2+ | Biên EBITDA | Biên gộp ngụ ý (sau khấu hao 171) |
|---|---|---|---|---|
| Xấu | 668 / 668 | 332 / 261 | 49,7% / 39,1% | 24,1% / 13,5% |
| Cơ sở | 898 / 668 | 453 / 406 | 50,4% / 60,8% | 31,3% / 35,2% |
| Tốt | 1.097 / 1.097 | 561 / 491 | 51,2% / 44,7% | 35,6% / 29,2% |

Biên gộp ngụ ý chỉ để so với 9T/26 (35,6%) và Q3 (31,4%); mô hình chiết khấu EBITDA.
**Biên cơ sở năm 2+ cao hơn 2026 (60,8% so ~50%):** căn cứ là số đo 9T/2025 của chính đội tàu (lãi gộp 140,7 + khấu hao 164,1; ước lượng phần khấu hao FSO 2025 bằng 2026 = 111,1), khi đó chi phí tiền mặt thấp hơn hẳn (nhiên liệu và tàu thuê ngoài ít hơn). Con số này **đã gồm** trích sửa chữa lớn định kỳ 53,1/9T.
**Trừ sửa chữa lớn năm 2+ ở nhánh xấu/tốt:** từ 2026 không còn trích trước (TT99), nên trừ 70,8/năm (= 53,1 × 4/3). Năm 1 đã có dự phòng 232,9 trừ riêng.
EBITDA bình quân đời (tuổi còn lại 6 năm): 273 / 414 / 502 (r3: 300 / 400 / 550, đặt tay).
**Thuế đội tàu:** 20% × (EBITDA − khấu hao Pacific Era + Pacific Pride 170,9/năm cho tới hết giá trị còn lại 838,2 tỷ tại 30/09/2026); Apollo đã khấu hao hết. Thay lá chắn cố định 25% EBITDA kế thừa từ r1–r3.
**Giá trị thanh lý tàu hiện hữu = 0 trong tâm:** không có trọng lượng tàu rỗng (LDT) hay giá phế liệu có nguồn. Đây là giả định thiên thấp; độ lớn có thể ở §6.

## 4. Dự án mua tàu: bằng chứng theo từng đối tượng
| Đối tượng | Vốn (tr USD) | Trạng thái | Bằng chứng riêng | Xử lý trong base |
|---|---|---|---|---|
| Aframax số 2 (DT-07/26/TBD) | 56,5 | NQ 01-2026 ngày 23/06 thông qua | Báo cáo khả thi, Phụ lục 11 (tr.37–45) | −30% ở nhánh cước xấu; 0 ở cơ sở/tốt |
| Aframax số 3 hoặc 2 tàu MR | 59,5 | NQ 01-2026 thông qua danh mục (Phụ lục 04, tr.21) | Không có báo cáo khả thi trong bộ NQ (rà ảnh thu nhỏ tr.36–70, đọc tr.21, 37, 43, 44) | NPV 0 |
| Tàu dầu thô ≤120k DWT (DT-08/26/TBD) | ≤ 80 | Dự thảo tờ trình ĐHĐCĐ 30/11; báo đưa tin đã thông qua; chưa thấy NQ đã ký | Chỉ tiêu trong dự thảo: IRR 7,67%, NPV dự án 33.856 USD, NPV chủ đầu tư 1.865.664 USD | Không vào base (như r6); độ nhạy §6 |

**Báo cáo khả thi Aframax số 2 nói gì, cả hai chiều:** IRR cấp dự án 7,67%, thấp hơn IRRmin 11% (10% suất sinh lợi chủ sở hữu + 1% rủi ro ngành) công ty tự đặt (tr.43). Cùng bảng đó ghi **NPV dự án +43.719 USD (xấp xỉ 0)** và **NPV vốn chủ sở hữu +2.237.928 USD** (tr.44), ROE 10,03%; vốn vay tới 70%. Suất chiết khấu báo cáo dùng để ra NPV dự án chưa được trích. Tức là theo chính các NPV công ty công bố, dự án không âm; dấu âm trong mô hình đến từ việc so IRR với suất yêu cầu (và mô hình dùng r 13,5%).
**Mức −30% là ước lượng**, không đọc được từ báo cáo khả thi. Đối chiếu thô (r3): niên kim 20 năm ở IRR 7,67% chiết khấu 13,5% cho −32% (25 năm −42%); vay rẻ hơn Ke nên độ lớn thật không xác định. Việc chỉ đặt vào nhánh cước xấu cũng là ước lượng (giữ r3).
Báo cáo khả thi giả định cước định hạn bình quân đời dự án 30.240 USD/ngày (tr.44).

## 5. ĐHĐCĐ bất thường 30/11/2026
Tra ~00:05 ngày 01/12 (r6): website công ty chỉ có dự thảo và bài tin; chưa thấy nghị quyết/biên bản đã ký; không tra lại trong r7. Dự thảo gộp hai dòng 56,5 + 59,5 thành "01 đến 03 tàu", tổng 116 không đổi, và trình riêng dự án DT-08 ≤ 80 triệu USD. Theo quy tắc, chưa vào base.
**Hệ quả cần biết khi có nghị quyết đã ký:** dòng "Aframax số 2" riêng không còn trong danh mục; đối tượng có bằng chứng khi đó là DT-08 (≤ 80, báo cáo của chính nó). Phải dựng rev mới: nếu phủ −30% lên 80, tâm 23.465 (−414). Bằng chứng của Aframax số 2 (báo cáo 06/2026) có thể coi là đã được thay thế; r7 chưa quyết điểm này.

## 6. Độ nhạy (trước CK; KHÔNG vào tâm; khoản trừ tàu mới phủ 56,5 trừ khi ghi khác)
| Hạng mục | Tâm | Δ |
|---|---|---|
| Doanh thu đội tàu −10% / +10%, chi phí co giãn | 22.580 / 25.179 | −1.300 / +1.300 |
| Doanh thu −10% / +10%, chi phí cố định | 21.452 / 26.306 | −2.427 / +2.427 |
| Cơ sở năm 2+ dùng cơ cấu chi phí 2026 | 22.364 | −1.515 |
| Khoản 53,1 tỷ 9T/25 không phải sửa chữa tàu (cơ sở năm 2+ trừ thêm 70,8) | 23.140 | −739 |
| Trọng số cước lệch xuống 0,40/0,45/0,15 | 22.567 | −1.312 |
| Cơ sở giữ Q3×4 cả đời tàu (trừ sửa chữa) | 23.622 | −258 |
| Cơ sở về mức trước sốc từ năm 1 | 23.738 | −141 |
| Không trừ sửa chữa năm 2+ ở xấu/tốt (cận trên phần trùng dự phòng 232,9) | 24.782 | +903 |
| Thanh lý tàu hiện hữu 8 / 13 / 16 triệu USD (không có nguồn) | 24.834 / 25.431 / 25.789 | +955 / +1.552 / +1.910 |
| Lá chắn thuế cũ 25% EBITDA | 23.538 | −341 |
| Không trích quỹ | 24.187 | +308 |
| Tàu mới NPV 0 mọi nhánh | 24.874 | +995 |
| Aframax số 2 −30% ở mọi nhánh cước | 21.256 | −2.623 |
| Nhánh "một tàu" = 80 triệu USD, trừ vẫn phủ 56,5 | 23.879 | ±0 |
| Nhánh "một tàu" = 80 và phủ đủ 80 (bằng chứng riêng DT-08, cả hai nhánh mua) | 23.465 | −414 |
| Chỉ nhánh "cả hai" phủ 80 (phần DT-08 trong gói 116) | 23.636 | −243 |
| Phủ cả gói 116 như r6 (đối chiếu) | 23.263 | −616 |
| Bỏ dòng FSO sau năm 5 | 23.256 | −623 |
| r 12,5% / 13,0% / 14,0% / 14,5% | 24.271 / 24.073 / 23.689 / 23.503 | +392 / +194 / −190 / −376 |
| Ke 12,3% / 13,4% | 24.351 / 23.917 | +472 / +38 |

## 7. Bảng điều kiện đổi số (hai chiều)
| Dữ kiện | Chiều lên | Chiều xuống |
|---|---|---|
| BCTC Q4/2026 (~20/01/2027): doanh thu vận tải | ≥ 300: tăng trọng số nhánh tốt (~+1.000, ước lượng) | ≤ 170: cơ sở về mức trước sốc từ năm 1 và thấp hơn |
| BCTC Q4/2026 – Q2/2027: biên đội tàu khi doanh thu giảm | giữ ≥ 55% ⇒ xác nhận cơ sở | ≤ 45% ⇒ −1.515 |
| NQ đã ký của ĐHĐCĐ 30/11 | không thông qua DT-08: giữ | thông qua: dựng rev mới, đến −414; có phát hành cổ phiếu: dựng lại |
| Mua tàu | huỷ/hoãn hẳn: +995 | giá/cước cho thấy IRR < suất yêu cầu ở mọi kịch bản cước: −2.623 |
| Phụ lục FSO tới 2036 | ký đúng điều khoản: giữ | ngắn/rẻ hơn: đến −623 |
| Lãi huy động 12T | −50bp: +194 | +50bp: −190 |

## 8. Đối chiếu, cảnh báo, việc còn mở
- `dd_accounting_reconcile --strict` (`calc/reconcile.json`, r6): 0 vi phạm; r7 không đổi số kế toán.
- 5F (08/11): NONE. So lịch sử 10 năm: TRUNG TÍNH (tái dùng r6, không tính lại).
- WARNING (không vào tâm): mua tàu lớn so quy mô công ty ở vùng giá tàu cũ cao; giao dịch bên liên quan 63,3% doanh thu 6T không có trần; phụ lục gia hạn FSO chưa ký; đổi Giám đốc/Phó Giám đốc 2026; tỷ lệ tự do chuyển nhượng ~28%.
- Còn mở: NQ đã ký 30/11; doanh thu vận tải cả năm 2025 theo mảng; tuổi tàu và cơ cấu hợp đồng; phần 177 tỷ FSO năm 1; trọng lượng tàu rỗng đội hiện hữu.
