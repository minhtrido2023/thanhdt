# NNC (CTCP Đá Núi Nhỏ) — trích số liệu nguyên văn từ BCTC gốc

Quy ước: đơn vị VND. "p.X" = số PDF-page (1-indexed) của file; số trang in trên BCTC ghi trong ngoặc khi có. Số đọc từ ảnh scan (không có lớp chữ, không OCR) — đọc bằng mắt, có thể sai chữ số lẻ; mục DERIVED là phép tính của tôi từ số đã đọc, KHÔNG phải số công bố.
Loại BCTC: cả A (2025), B (Q3/2026) và C đều là BCTC RIÊNG của công ty (không có công ty con, không lập hợp nhất; công ty chỉ có đầu tư vào công ty liên kết/đơn vị khác).
- A = `src/20260305_BCTC_2025_kiemtoan.pdf` (52 trang; PDF p.n = trang in n-3, vd BCĐKT in tr.6 = p.9)
- B = `src/20261020_BCTC_Q3_2026.pdf` (33 trang; PDF p.n = trang in n-1)
- C = `src/20260814_BCTC_06T_2026_soatxet.pdf` (55 trang; PDF p.n = trang in n-3)

## 0. Cảnh báo đối chiếu giữa A và B (số đầu kỳ không khớp)
| Chỉ tiêu | A: 31/12/2025 (cuối năm) | B: cột "Đầu kỳ" (B p.2-3) |
|---|---|---|
| Tiền và các khoản tương đương tiền (110) | 87.528.607.650 (A p.9) | 87.809.929.568 |
| Đầu tư nắm giữ đến ngày đáo hạn NH (123) | 238.749.000.000 (A p.9) | 241.726.559.520 |
| Đầu tư tài chính ngắn hạn (120) | 238.749.129.989 | 241.726.689.509 |
| Phải thu ngắn hạn khác (A:136 / B:135) | 4.499.881.438 (A p.9) | 1.241.000.000 |
| Đầu tư góp vốn vào đơn vị khác DH | A 253: 123.977.152.900; dự phòng 254: (5.351.828.900) | B 262: 20.977.152.900 + 263: 103.000.000.000; dự phòng 264: (5.351.828.900) |
| Tổng tài sản (270/280) | 664.784.463.500 | 664.784.463.500 (khớp) |
Chênh phần lớn ở lãi dự thu (A 6.6.1 "Lãi dự thu" 3.258.881.438, A p.29) — B có vẻ đã gộp lãi dự thu vào tiền gửi kỳ hạn/tiền (phân loại lại). Tổng tài sản khớp; không có thuyết minh giải thích trong B. Ghi nhận là chênh phân loại, chưa kết luận nguyên nhân.

## 1. Lưu chuyển tiền tệ (phương pháp TRỰC TIẾP — KHÔNG có dòng "Khấu hao TSCĐ" trên LCTT)
Nguồn: A p.13 (in tr.10) cột Năm nay=2025 / Năm trước=2024; B p.6 (in tr.5) cột lũy kế đến Q3 Năm nay=9T/2026 / Năm trước=9T/2025.

| Chỉ tiêu (nguyên văn) | 2025 | 2024 | 9T/2026 | 9T/2025 |
|---|---|---|---|---|
| 21. Tiền chi để mua sắm, xây dựng TSCĐ và các tài sản dài hạn khác | (76.622.165.166) | (22.878.704.307) | (131.060.427.519) | (53.923.400.171) |
| 22. Tiền thu từ thanh lý, nhượng bán TSCĐ và các tài sản dài hạn khác (A) / Tiền thu thanh lý,nhượng bán TSCĐ và các tài sản dài hạn khác (B) | 1.915.008.332 | - | 342.592.593 | 1.218.670.000 |
| 36. Cổ tức, lợi nhuận đã trả cho chủ sở hữu (A: "Cổ tức lợi nhuận đã trả cho chủ sở hữu") | (21.817.671.550) | (10.706.077.100) | (21.406.366.450) | (21.408.389.500) |
| 20. Lưu chuyển tiền thuần từ hoạt động kinh doanh | 189.856.813.515 | 97.228.840.884 | 109.270.262.971 | 132.948.908.891 |
| 30. Lưu chuyển tiền thuần từ hoạt động đầu tư | (206.077.437.477) | (20.804.044.271) | (196.200.120.690) | (121.917.013.567) |
| 23. Tiền chi cho vay, mua các công cụ nợ của đơn vị khác | (365.199.000.000) | (158.670.000.000) | (394.530.321.453) | (201.725.000.000) |
| 24. Tiền thu hồi cho vay, bán lại các công cụ nợ | 221.323.000.000 | 168.602.000.000 | 317.489.000.000 | 120.858.000.000 |
| 25. Tiền chi đầu tư góp vốn vào đơn vị khác | (2.525.250.900) | (18.451.902.000) | (689.900.000) | - |
| 27. Tiền thu lãi cho vay, cổ tức và lợi nhuận được chia | 15.030.970.258 | 10.594.562.036 | 12.248.935.689 | 11.654.716.604 |
| 33. Tiền vay nhận được | 30.000.000.000 | - | 51.000.752.000 | 25.499.750.000 |
| 34. Tiền chi trả nợ gốc vay | (1.111.111.110) | (3.263.092.287) | (4.999.999.995) | - |
| 04. Tiền chi trả lãi vay | (850.078.502) | (2.533.187) | - | (434.290.233) |
| 05. Tiền chi nộp thuế TNDN | (13.863.334.390) | (11.306.119.409) | (45.912.192.990) | (6.184.927.390) |

- Quỹ khen thưởng phúc lợi: LCTT không có dòng riêng (chi quỹ KTPL nằm trong dòng 03 "chi trả cho người lao động"/07 "Tiền chi khác cho hoạt động kinh doanh"). Dòng 07: 2025 (65.272.890.919), 2024 (39.835.806.116), 9T/2026 (107.196.342.391), 9T/2025 (34.049.751.723).
- Khấu hao TSCĐ (không nằm trên LCTT; lấy từ thuyết minh):
  - Năm 2025: "Chi phí khấu hao TSCĐ" 13.566.756.792; năm 2024: 10.119.465.152 (A p.45, in tr.41, mục 7.12 "Chi phí sản xuất kinh doanh theo yếu tố"). Cấu phần 2025: TSCĐ hữu hình "Khấu hao trong năm" 13.376.973.408 (A p.32, in tr.29, mục 6.9, bị xoay ngang); TSCĐ vô hình "Khấu hao trong năm" 189.783.384 (A p.34, in tr.30, mục 6.10); cộng 13.566.756.792 (khớp 7.12). Hao mòn lũy kế cuối năm 2025: hữu hình (54.804.337.978), vô hình (10.869.240.962).
  - 9T/2026 (B p.19, in tr.18, V10): hữu hình "Giá trị hao mòn - Tăng trong kỳ" 15.178.627.181; vô hình "Tăng trong kỳ" 160.170.870. DERIVED: cộng 15.338.798.051 (không có dòng "khấu hao" ghi sẵn trong B; "tăng trong kỳ" của hao mòn lũy kế được coi là khấu hao).
  - Q3/2026 riêng quý (B p.25, in tr.24, VI.9): "Chi phí khấu hao tài sản cố định" 5.562.522.345 (Q3/2025: 3.245.735.657). B p.30 (in tr.29) phân bổ bộ phận Q3/2026: "Chi phí khấu hao trong kỳ" 5.511.076.500 + "Chi phí trả trước dài hạn phân bổ trong kỳ" 3.475.572.251.
  - 9T/2025 khấu hao: khong_cong_bo trong B (B chỉ có Q3/2025). Đã tìm ở B trang 19-20, 25, 30.
  - 2024 khấu hao theo thuyết minh TSCĐ: khong_cong_bo (A chỉ có biến động hao mòn 2025; chỉ có số 10.119.465.152 ở mục 7.12).
- XDCB dở dang không nằm trong tiền chi mua sắm 9T tách riêng — xem mục 4.

## 2. Quỹ khen thưởng phúc lợi (TK 353) và phân phối lợi nhuận
Không có thuyết minh biến động quỹ KTPL (số dư đầu / trích / chi / cuối) trong A hay B. Đã tìm: A p.31-47 (đọc 31-50), B p.17-30. Số dư trên BCĐKT:
| | 31/12/2024 (A p.11) | 31/12/2025 (A p.11) | 30/09/2026 (B p.4) |
|---|---|---|---|
| 322 "Quỹ khen thưởng, phúc lợi" | 6.574.621.430 | 12.120.456.946 | 16.775.907.076 |
(B p.4 mã số 323 "13. Quỹ khen thưởng, phúc lợi": cuối kỳ 16.775.907.076; đầu kỳ 12.120.456.946.)

Trích lập trong kỳ — từ bảng biến động vốn chủ sở hữu:
- Năm 2025 (A p.40 in tr.37, mục 6.20.1; bảng xoay ngang; ghi chú "(*) Trong kỳ, Công ty đã tạm trích lập Quỹ đầu tư phát triển, quỹ khen thưởng phúc lợi,... theo Nghị quyết Đại hội đồng cổ đông năm 2025"): LNST 2025 tăng trong kỳ 147.831.587.487. "Phân phối lợi nhuận năm 2025": Quỹ đầu tư phát triển 27.604.441.239; Quỹ khen thưởng, phúc lợi 6.901.110.310; Quỹ thưởng, thù lao ban điều hành, HĐQT, BKS 5.520.888.248; Chia cổ tức 21.920.000.000; tổng phân phối (61.946.439.797).
  - Năm 2024 (cùng bảng): LNST 2024 62.607.149.256; Quỹ đầu tư phát triển 12.521.429.851; Quỹ KTPL 3.130.357.463; Quỹ thưởng BĐH/HĐQT/BKS 1.878.214.477; (chia cổ tức không có dòng riêng 2024 trong phần này; tổng "Phân phối lợi nhuận năm 2024" (17.530.001.791) ở cột LNST chưa phân phối, (5.008.571.940) ở cột Cộng — đọc từ ảnh xoay, chưa chắc từng chữ số).
  - DERIVED tỷ lệ trên LNST 2025 (147.831.587.487): quỹ ĐTPT 18,67%; quỹ KTPL 4,67%; quỹ thưởng BĐH/HĐQT/BKS 3,73%; cổ tức 14,83%. A p.45 mục 7.10 ghi "Quỹ khen thưởng, phúc lợi trích từ lợi nhuận sau thuế" (13.304.842.874) năm 2025 và (5.008.571.940) năm 2024 — lớn hơn dòng 6.901.110.310 (tức tính gộp quỹ KTPL + quỹ thưởng BĐH: 6.901.110.310 + 5.520.888.248 = 12.421.998.558 ≠ 13.304.842.874); không giải thích được chênh trong tài liệu — để nguyên.
- 9T/2026 (B p.23 in tr.22 + p.24 in tr.23, mục V22): số dư đầu năm LNST chưa phân phối 227.511.746.186; LNST tăng trong kỳ 160.075.314.821; "Phân phối lợi nhuận kỳ này": "+ Quỹ đầu tư phát triển" 264.030.125.929 (cột Quỹ ĐTPT +264.030.125.929; cột LNST (264.030.125.929)); "+ Quỹ khen thưởng, phúc lợi" (8.003.765.741); "+ Quỹ thưởng ban điều hành, thù lao HĐQT, BKS" (8.003.765.741); "Phân phối lợi nhuận bổ sung 2025": "+ Quỹ đầu tư phát triển" 1.961.876.258; "+ Quỹ khen thưởng, phúc lợi" (490.469.065); "+ Quỹ thưởng ban điều hành, thù lao HĐQT, BKS" (392.375.252); "Chi cổ tức năm 2025" (21.920.000.000). Số dư cuối quý: Quỹ ĐTPT 353.261.733.332; LNST chưa phân phối 82.784.683.021; VCSH 655.732.223.215.
  - Cột "Quỹ đầu tư phát triển" tăng từ 87.269.731.145 → 353.261.733.332 (tăng 265.991....: 264.030.125.929 + 1.961.876.258 = 265.992.002.187, DERIVED). Chú ý: phân phối 264.030.125.929 trong 9T/2026 lớn hơn nhiều LNST 9T (160.075.314.821); B không có thuyết minh/nghị quyết giải thích — chỉ nêu số.
  - Tỷ lệ quỹ KTPL kỳ này trên LNST: không công bố; DERIVED: 8.003.765.741 / 160.075.314.821 = 5,00% (cũng 8.003.765.741 cho quỹ thưởng BĐH = 5,00%).
- Chi quỹ KTPL trong kỳ: khong_cong_bo. DERIVED (không chắc chắn, vì BCĐKT chỉ có số dư): 9T/2026 chi ròng = 12.120.456.946 + 8.003.765.741 + 490.469.065 − 16.775.907.076 = 3.838.784.676; 2025 = 6.574.621.430 + 6.901.110.310 − 12.120.456.946 = 1.355.274.794 (giả định chỉ trích từ phân phối LNST, chi toàn bộ phần còn lại).
- Cổ tức: A p.44 (in tr.38) mục 6.20.3 "Cổ tức, lợi nhuận đã chia bằng tiền" 21.920.000.000 (2025), 10.960.000.000 (2024). Mục 6.20.5 "Cổ tức đã công bố sau ngày kết thúc kỳ kế toán ... trên cổ phiếu phổ thông": 10% (năm nay), 5% (năm trước). Lưu ý: LCTT 2025 trả 21.817.671.550; 2024 trả 10.706.077.100.
- Cổ tức phải trả (B p.4 mã 313 "Phải trả cổ tức, lợi nhuận"): 5.887.901.000 (đầu kỳ 5.785.051.000). A p.37 (in tr.34) 6.16.1: "Cổ tức phải trả cho cổ đông" 5.785.051.000 (cuối 2025), 5.682.722.550 (đầu 2025).

## 3. Ý kiến kiểm toán / soát xét
- A p.7-8 (in tr.4-5): Công ty TNHH Dịch vụ Tư vấn Tài chính Kế toán và Kiểm toán Phía Nam (AASCs), báo cáo số 48/BCKT/TC/2026/AASCs, ngày 26/02/2026. Kiểm toán viên Lê Đình Ái (Phó TGĐ), Lưu Vinh Khoa. Nguyên văn "Ý kiến của kiểm toán viên": "Theo ý kiến chúng tôi, Báo cáo tài chính đã phản ánh trung thực và hợp lý, trên các khía cạnh trọng yếu tình hình tài chính của Công ty Cổ phần Đá Núi Nhỏ tại thời điểm 31 tháng 12 năm 2025, cũng như kết quả hoạt động sản xuất kinh doanh và tình hình lưu chuyển tiền tệ cho năm tài chính kết thúc cùng ngày, phù hợp với chuẩn mực kế toán, chế độ kế toán doanh nghiệp Việt Nam và các quy định pháp lý có liên quan đến việc lập và trình bày Báo cáo tài chính." → Chấp nhận toàn phần; KHÔNG có đoạn ngoại trừ, nhấn mạnh hay vấn đề khác (đã đọc cả 2 trang).
- C p.7 (in tr.4): Báo cáo soát xét số 664/BCSX/TC/2026/AASCs, ngày 12/08/2026, AASCs, ký Lưu Vinh Khoa, theo chuẩn mực 2410. Nguyên văn "Kết luận của Kiểm toán viên": "...chúng tôi không thấy có vấn đề gì khiến chúng tôi cho rằng Báo cáo tài chính giữa niên độ đính kèm không phản ánh trung thực và hợp lý, trên các khía cạnh trọng yếu, tình hình tài chính của Công ty tại ngày 30 tháng 6 năm 2026, kết quả hoạt động kinh doanh và lưu chuyển tiền tệ của Công ty cho kỳ kế toán 6 tháng kết thúc cùng ngày, phù hợp với chuẩn mực kế toán, chế độ kế toán doanh nghiệp Việt Nam và các quy định pháp lý có liên quan đến việc lập và trình bày báo cáo tài chính giữa niên độ." → kết luận không ngoại trừ, không nhấn mạnh.
- Q3/2026 (B): chưa kiểm toán/soát xét (khong_cong_bo ý kiến; B là BCTC công ty tự lập, ký 19/10/2026).

## 4. BCĐKT Q3/2026 (30/09/2026) — B p.2-3 (in tr.1-3), cột Cuối kỳ / Đầu kỳ
| Chỉ tiêu (nguyên văn) | 30/09/2026 | Đầu kỳ |
|---|---|---|
| I. Tiền và các khoản tương đương tiền (110) | 25.474.457.404 | 87.809.929.568 |
| 1. Tiền | 25.474.457.404 | 12.028.607.650 |
| 2. Các khoản tương đương tiền | - | 75.781.321.918 |
| II. Đầu tư tài chính ngắn hạn (120) | 322.439.877.153 | 241.726.689.509 |
| 1. Chứng khoán kinh doanh | 129.989 | 129.989 |
| 3. Đầu tư nắm giữ đến ngày đáo hạn ngắn hạn | 322.439.747.164 | 241.726.559.520 |
| Đầu tư nắm giữ đến ngày đáo hạn dài hạn | khong_cong_bo (không có dòng; B p.2-3, p.16 V2) | |
| 1. Phải thu ngắn hạn của khách hàng | 21.288.037.597 | 6.789.557.449 |
| 6. Dự phòng phải thu ngắn hạn khó đòi | (317.810.829) | (126.166.865) |
| Hàng tồn kho | 19.850.887.974 | 12.914.336.575 |
| Thuế và các khoản phải thu Nhà nước (163) | 17.769.784.290 | 17.785.526.881 |
| II. Tài sản cố định (220) | 117.220.741.026 | 109.543.201.865 |
| V. Tài sản dở dang dài hạn (250) — 2. Chi phí xây dựng cơ bản dở dang | 108.001.429.204 | - |
| VI. Đầu tư tài chính dài hạn (260) | 119.315.224.000 | 118.625.324.000 |
| 2. Đầu tư vào công ty liên doanh, liên kết (262) | 21.667.052.900 | 20.977.152.900 |
| 3. Đầu tư góp vốn vào đơn vị khác (263) | 103.000.000.000 | 103.000.000.000 |
| 4. Dự phòng tổn thất đầu tư vào đơn vị khác dài hạn (264) | (5.351.828.900) | (5.351.828.900) |
| 1. Chi phí chờ phân bổ dài hạn (271) | 59.514.433.865 | 63.182.402.852 |
| 2. Tài sản thuế thu nhập hoãn lại (272) | 4.306.221.081 | - |
| TỔNG CỘNG TÀI SẢN (280) | 823.114.845.176 | 664.784.463.500 |
| C. NỢ PHẢI TRẢ (300) | 167.382.621.961 | 130.317.179.307 |
| 1. Phải trả người bán ngắn hạn | 1.055.213.333 | 3.704.094.568 |
| 2. Người mua trả tiền trước ngắn hạn | 5.034.055.703 | 9.707.954.640 |
| 3. Phải trả cổ tức, lợi nhuận | 5.887.901.000 | 5.785.051.000 |
| 4. Thuế và các khoản phải nộp Nhà nước ngắn hạn | 27.140.979.672 | 50.740.678.992 |
| 5. Phải trả người lao động | 1.447.787.000 | 5.195.268.000 |
| 6. Chi phí phải trả ngắn hạn | 3.419.784.828 | 4.187.047.803 |
| 11. Vay và nợ thuê tài chính ngắn hạn | 4.999.999.995 | 6.666.666.660 |
| 12. Dự phòng phải trả ngắn hạn | 22.373.105.392 | 842.000.000 |
| 13. Quỹ khen thưởng, phúc lợi | 16.775.907.076 | 12.120.456.946 |
| 8. Phải trả dài hạn khác | 3.033.280.000 | 3.033.280.000 |
| 9. Vay và nợ thuê tài chính dài hạn | 69.889.640.900 | 22.222.222.230 |
| 12. Thuế thu nhập hoãn lại phải trả | 1.329.885.142 | 651.776.286 |
| 13. Dự phòng phải trả dài hạn | 4.496.552.680 | 4.282.531.132 |
| D. VỐN CHỦ SỞ HỮU (400) | 655.732.223.215 | 534.467.284.193 |
| 1. Vốn góp của chủ sở hữu | 219.200.000.000 | 219.200.000.000 |
| 2. Thặng dư vốn | 485.806.862 | 485.806.862 |
| 8. Quỹ đầu tư phát triển | 353.261.733.332 | 87.269.731.145 |
| 10. Lợi nhuận sau thuế chưa phân phối | 82.784.683.021 | 227.511.746.186 |

Xác nhận các số kiểm tra:
- 322,44 tỷ: ĐÚNG — dòng 120 = 322.439.877.153; trong đó "Đầu tư nắm giữ đến ngày đáo hạn" 322.439.747.164 (đều ngắn hạn, không có dài hạn); B p.16 (in tr.16) V2: "Tiền gửi có kỳ hạn 06 tháng" 278.972.019.282 + "Tiền gửi có kỳ hạn 12 tháng" 43.467.727.882 + "Chứng khoán kinh doanh" 129.989; "Dự phòng giảm giá chứng khoán kinh doanh" 0. (Lưu ý: tiền gửi 12 tháng được xếp NGẮN hạn.) Tiền gửi cầm cố: B p.26 (in tr.26): "Công ty dùng hợp đồng tiền gửi có kỳ hạn số tiền 30 tỷ đồng tại Ngân hàng Vietinbank để bảo lãnh khoản vay trung hạn đầu tư Dây chuyền nghiền đá công suất 750tấn/giờ; và 52,130,321,453 đồng tại ngân hàng Public Bank bảo lãnh khoản vay đến bù và chuyển nhượng quyền sử dụng đất mỏ đá Tam Lập I Khu II".
- Dự phòng phải trả ngắn hạn 22,37 tỷ: ĐÚNG = 22.373.105.392. B p.22 (in tr.21) V19a: "Tiền cấp quyền khai thác khoáng sản mỏ đá Núi Nhỏ" 15.579.291.938 (đầu năm 0); "Tiền thuê đất bổ sung năm 2019 mỏ đá Núi Nhỏ" 5.951.813.454; "Tiền cấp quyền khai thác khoáng sản mỏ đá Mũi Tàu" 842.000.000 (đầu năm 842.000.000). Cộng 22.373.105.392. (A p.39 in tr.36 mục 6.18.1 gọi khoản 842.000.000 là "Tiền cấp quyền khai thác khoáng sản tại mỏ Tân Lập" — A và B gọi khác tên mỏ; ghi nhận nguyên văn, không giải thích.) Tài sản thuế hoãn lại tương ứng (B p.20 in tr.19 V13): chênh lệch tạm thời 15.579.291.938 + 5.951.813.454; TS thuế hoãn lại 3.115.858.388 + 1.190.362.693 = 4.306.221.081. Chi phí khác: Q3/2026 dòng 32 chỉ 299.518; 9T/2026 chi phí khác 21.999.793.799 (B p.5), thu nhập khác 2.713.271.899.
- Dự phòng phải trả dài hạn 4,50 tỷ: ĐÚNG = 4.496.552.680 (B p.22 V21): "Ký quỹ phục hồi môi trường tại mỏ đá Tân Lập" 4.496.552.680 (đầu năm 4.282.531.132). Đối ứng tài sản: B p.18 V9 "Ký quỹ phục hồi môi trường tại mỏ đá Tân Lập" 4.567.893.199 (đầu năm 4.282.531.132). A p.30 mục 6.6: tổng mức ký quỹ cam kết 7.315.334.637, đã nộp đến 31/12/2025 4.282.531.132, theo thông báo số 2606/QB-UBND ngày 13/11/2018.
- Quỹ KTPL 16,78 tỷ: ĐÚNG = 16.775.907.076.
- Truy thu tiền cấp quyền Núi Nhỏ — chi tiết thêm: A (31/12/2025, p.14... xem 6.14, A p.37 in tr.33 bảng xoay ngang): "Tiền cấp quyền khai thác khoáng sản - Mỏ Đá Núi Nhỏ" phải nộp trong năm 20.426.182.763 (đã nộp: -; cuối năm phải nộp 20.426.182.763) và Tân Lập phải nộp 6.389.378.705 (đã nộp 6.389.378.705). Đầu 2025 (A p.40) "Dự phòng ... Tiền cấp quyền khai thác khoáng sản tại mỏ đá Núi Nhỏ" 19.533.000.000 (ngắn hạn). B p.21 V16: "Tiền cấp quyền khai thác khoáng sản mỏ đá Núi Nhỏ" cuối quý 0, đầu năm 20.426.182.763 → đã nộp hết trong 9T/2026; sau đó xuất hiện khoản bổ sung 15.579.291.938 ở V19a (không nêu cơ sở pháp lý/quyết định trong B).
- Vay (B p.27-28 in tr.26-27 và BCĐKT): vay ngắn hạn 4.999.999.995; vay dài hạn 69.889.640.900; "Chi trả nợ vay" tổng 74.889.640.895 (≤1 năm 4.999.999.995; trên 1 đến 5 năm 69.889.640.900). Bên cho vay Q3: khong_cong_bo (B không có thuyết minh vay riêng; đã tìm B p.17-30). Lấy từ A p.38 (in tr.35, bảng xoay ngang) cho 31/12/2025: vay ngắn hạn "Ngân hàng TMCP Công thương Việt Nam - Chi nhánh Bình Dương (Vietinbank)" 6.666.666.660; dài hạn Vietinbank 22.222.222.230; hợp đồng tín dụng số 220055VVN/2025 ngày 07/05/2025, hạn mức 30.000.000.000; "Mục đích: Thanh toán các khoản chi phí đầu tư hợp pháp của Dự án Đầu tư dây chuyền máy nghiền đá, công suất 750 tấn/giờ tại Mỏ đá Mũi Tàu, Ấp 1, xã Tân Lập, huyện Đồng Phú, tỉnh Bình Dương"; thời hạn 60 tháng từ ngày ký hợp đồng tín dụng; lãi suất theo từng lần nhận nợ; biện pháp bảo đảm: các hợp đồng tiền gửi có kỳ hạn cầm cố tổng 21.780.000.000 đồng (A p.38). Lãi suất cụ thể: khong_cong_bo. Q3: tiền vay nhận được 9T/2026 51.000.752.000 (B p.6 dòng 33); chi tiết lender cho 51 tỷ khong_cong_bo.
  B p.28: nợ gốc vay đáo hạn ≤1 năm 4.999.999.995; >1 đến 5 năm 69.889.640.900.
- Người mua trả tiền trước NH: B p.21 V15 5.034.055.703 (đầu năm 9.707.954.640), "(*) ... chủ yếu là tiền khách hàng ứng trước để mua đá". Chi tiết theo khách (A p.35 in tr.32 6.13, 31/12/2025): Cty CP Toàn Phú Lộc 798.008.479; Cty CP Xây Dựng Hạ Tầng Đại Phong 4.256.774.049; Cty TNHH Mtv Anh Linh 309.813.690; Cty TNHH Mtv Vận Tải Thịnh Phát 453.795.211; Cty TNHH Thương Mại Xây Dựng An Viên 347.714.653; các đối tượng khác 3.541.848.558; cộng 9.707.954.640.
- Chi phí trả trước dài hạn 59,2 tỷ CN Bình Phước: B p.20 (in tr.19) V12: "Chi phí chờ phân bổ dài hạn CNBP" 59.171.612.421 (đầu năm 62.160.710.963); "Chi phí chờ phân bổ dài hạn Văn phòng" 342.821.444; cộng 59.514.433.865. [Số 59,2 tỷ = 59.171.612.421.] Bản chất theo A p.31 (in tr.28) mục 6.8.2, "Tại chi nhánh Bình Phước" 31/12/2025 cuối năm 62.160.710.963 gồm: "Chi phí đền bù về đất của khu vực đang khai thác" 26.178.756.599 (đầu năm 28.233.138.833); "Tiền cấp quyền khai thác khoáng sản" 27.878.851.157 (đầu 25.253.441.850; tăng 6.389.378.705; phân bổ 3.763.969.398); "Chi phí bóc dỡ đất đầu" 5.651.717.596; "Công cụ, dụng cụ" 1.974.034.826; "Chi phí khác" 477.350.785. B p.31 (in tr.30): CP trả trước DH CNBP 9T/2026: đầu kỳ/quý 62.308.749.494, tăng trong quý 84.140.892, phân bổ trong quý 3.221.277.965, còn lại cuối quý 59.171.612.421 (số "đầu quý" cột Cộng 62.905.865.224; Q3 chi phí phân bổ 3.475.572.251). Chi tiết cấu phần của 59,17 tỷ tại 30/09/2026: khong_cong_bo (B chỉ có tổng).
- XDCB dở dang (B p.19 in tr.18, V10a, 30/09/2026; đầu năm 0): "Mua máy nghiền đá công suất 350T/giờ (Cty NHC)" 21.286.962.368; "Chi phí lắp đặt MX01 công suất 350T/giờ" 3.208.890.095; "Chi phí đặt trước tiền CQKTKS Dự án mỏ đá xã Tam Lập 1 khu II" 4.030.087.689; "Chi phí đền bù chuyển nhượng QSDĐ Dự án mỏ đá xã Tam Lập 1 khu II" 79.475.489.052; cộng 108.001.429.204. DERIVED: Tam Lập 1 khu II = 4.030.087.689 + 79.475.489.052 = 83.505.576.741.
  Cam kết liên quan: B p.26: tiền gửi 52,130,321,453 đồng tại Public Bank "bảo lãnh khoản vay đến bù và chuyển nhượng quyền sử dụng đất mỏ đá Tam Lập I Khu II".
- Đầu tư tài chính dài hạn (B p.20 in tr.19, V11): "Đầu tư cổ phiếu của Cty CP Vật Liệu và Xây Dựng Bình Dương (*) (Số lượng cổ phiếu: 10.300.000CP, đơn giá mua: 10.000 đ/1CP)" 103.000.000.000 (đầu năm 103.000.000.000); "Đầu tư cổ phiếu Cty CP Gạch Ngói Nhị Hiệp (Số lượng cổ phiếu NHC đang sở hữu: 710.242 CP)" 21.667.052.900 (đầu năm 20.977.152.900); "Trích lập dự phòng giảm giá cổ phiếu NHC" (5.351.828.900); cộng 119.315.224.000. Tăng 689.900.000 ở NHC = dòng 25 LCTT 9T/2026 "(689.900.000)". A p.30 (in tr.24, xoay ngang, chú thích): "(*) ... sở hữu 10.300.000 cổ phần, chiếm tỷ lệ 10.3% vốn điều lệ của Công ty CP Vật liệu & Xây dựng Bình Dương với giá trị theo mệnh giá là 103.000.000.000 đồng. Công ty CP Vật liệu & Xây dựng Bình Dương cũng là cổ đông lớn của Công ty. Khoản đầu tư vào Công ty CP Vật liệu & Xây dựng Bình Dương là khoản đầu tư dài hạn (được giao dịch trên sàn UPCOM với mã chứng khoán là MVC)."; "(**) Công ty sở hữu 710.242 cổ phần, chiếm tỷ lệ 23.35% vốn điều lệ của Công ty Cổ phần gạch ngói Nhị Hiệp." Giá trị sổ NHC: 21.667.052.900 − dự phòng 5.351.828.900 = 16.315.224.000 (DERIVED). Tỷ lệ % sở hữu tại 30/09/2026: khong_cong_bo trong B (số CP 710.242 là số B); 23,35% là số A 31/12/2025.
- Vốn chủ sở hữu / cổ phiếu (B p.23 in tr.22): vốn góp 219.200.000.000; số lượng cổ phiếu đăng ký phát hành / đã bán ra công chúng / đang lưu hành đều 21.920.000; mệnh giá 10.000 đ/cổ phần; "Cổ phiếu quỹ" 0. Cơ cấu vốn (nguyên văn, B p.23): "Vốn đầu tư của Công ty Cổ phần Vật liệu & Xây dựng Bình Dương" tổng số 96.591.700.000 (vốn cổ phần thường 95.452.700.000); "Công ty Cổ phần Đầu tư Thái Bình" 34.922.890.000; "Bà Nguyễn Thị Mai Phương" 15.362.900.000; "Vốn góp cổ đông khác" tổng số 72.322.510.000 (vốn cổ phần thường 73.461.510.000); cộng 219.200.000.000 (cột Tổng số của Q3 có chênh nhỏ 1.139.000.000 giữa 2 cột tại dòng MVC/cổ đông khác — nguyên văn như đọc được). A p.44: 95.452.700.000 / 34.922.890.000 / 15.362.900.000 / 73.461.510.000.
- Thuế và các khoản phải nộp Nhà nước (B p.21 V16, cuối quý / đầu năm): Thuế GTGT phải nộp 2.975.573.536 / 1.254.256.068; Thuế TNDN 21.932.825.526 / 24.154.433.721; Thuế TNCN 597.754.269 / 2.298.104.683; Thuế tài nguyên 974.604.306 / 1.707.496.934; Phí, lệ phí và các khoản thuế phải nộp khác 660.222.035 / 900.204.823; Tiền cấp quyền khai thác khoáng sản mỏ đá Núi Nhỏ 0 / 20.426.182.763; cộng 27.140.979.672 / 50.740.678.992. Thuế phải thu Nhà nước (VAT được khấu trừ) 17.769.784.290.
- Chứng khoán kinh doanh: 129.989 (B p.16 V2) — không đáng kể.
- Phải trả người bán NH 1.055.213.333; phải trả khác dài hạn "Tiền đặt cọc cho thuê MB" 3.033.280.000 (Cty CP ĐTXDVT Quang Minh 2.186.496.000; Cty TNHH MTV Viconship 846.784.000; B p.22).

## 5. KQKD Q3/2026 — B p.5 (in tr.4)
| Chỉ tiêu (nguyên văn) | Quý 3 năm nay | Quý 3 năm trước | Lũy kế Q3 năm nay (9T/2026) | Lũy kế Q3 năm trước (9T/2025) |
|---|---|---|---|---|
| 1./3. Doanh thu bán hàng và cung cấp dịch vụ / thuần | 149.493.937.121 | 100.273.079.217 | 402.196.370.097 | 261.885.161.138 |
| 4. Giá vốn hàng bán | 62.949.393.756 | 49.607.418.965 | 183.681.309.356 | 133.542.578.808 |
| 5. Lợi nhuận gộp | 86.544.543.365 | 50.665.660.252 | 218.515.060.741 | 128.342.582.330 |
| 7. Doanh thu hoạt động tài chính | 6.074.493.089 | 7.604.245.152 | 15.602.979.962 | 13.480.155.231 |
| 8. Chi phí hoạt động tài chính | 868.054.122 | 352.429.962 | 1.827.165.064 | 7.341.215.609 |
| (Trong đó) Chi phí lãi vay | 865.969.622 | 351.644.712 | (1.821.780.885) [dấu âm như bản gốc] | 434.290.233 |
| 9. Chi phí bán hàng | 296.498.601 | 672.236.402 | 1.481.001.905 | 3.007.041.844 |
| 10. Chi phí quản lý doanh nghiệp | 4.841.190.565 | 3.323.971.449 | 11.385.564.443 | 11.013.664.946 |
| 11. Lợi nhuận thuần từ HĐKD | 86.613.293.166 | 53.921.267.591 | 219.424.309.291 | 120.460.815.162 |
| 12. Thu nhập khác | - | 1.297.398.147 | 2.713.271.899 | 1.790.916.665 |
| 13. Chi phí khác | 299.518 | 3.178.831.533 | 21.999.793.799 | 5.969.469.886 |
| 14. Lợi nhuận khác | (299.518) | (1.881.433.386) | (19.286.521.900) | (4.178.553.221) |
| 15. Tổng LNKT trước thuế | 86.612.993.648 | 52.039.834.205 | 200.137.787.391 | 116.282.261.941 |
| 16. Chi phí thuế TNDN hiện hành | 16.877.667.340 | 5.305.723.184 | 43.690.584.795 | 18.057.763.523 |
| 17. Chi phí thuế TNDN hoãn lại | 444.931.388 | 4.175.242.517 | (3.628.112.225) | 4.271.687.725 |
| 18. LNST thu nhập doanh nghiệp | 69.290.394.920 | 42.558.868.504 | 160.075.314.821 | 93.952.810.693 |
- Lãi cơ bản trên cổ phiếu Q3/2026: 3.161 (Q3/2025: 1.941); 21.920.000 CP bình quân (B p.26 in tr.25).
- Doanh thu Q3/2026 theo loại (B p.25 in tr.23): thành phẩm 139.971.924.120 (Q3/25 91.408.645.181); hàng hóa 3.354.156.630 (3.891.693.547); dịch vụ 6.167.856.371 (4.972.740.489).
- Thuế TNDN hiện hành Q3/2026 (B p.26 in tr.24 VI.10): LNKT trước thuế 86.612.993.648; điều chỉnh (2.224.656.942); thu nhập chịu thuế 84.388.336.706; thuế suất 20%; phải nộp 16.877.667.340 (Q3/2025: 52.039.834.205 / (25.511.218.287) / 26.528.615.918 / 5.305.723.184).
- Giải trình (B p.32-33, CV số 53/CV-NN26 ngày 19/10/2026): LNST Q3/2026 69.290.394.920 vs 42.558.868.504 (+62,81%, +26.731.526.416); 9T 160.075.314.821 vs 93.952.810.693 (+70,38%, +66.122.504.128); nguyên văn nguyên nhân: "...tăng so với cùng kỳ năm 2025 do nguyên nhân sản lượng đá tiêu thụ và giá bán tăng so cùng kỳ."
- Thuế hoãn lại phải trả (B p.22 V20): "Lãi dự thu" chênh lệch 6.649.425.711 (đầu 3.258.881.438); thuế 1.329.885.142 (đầu 651.776.286).
- KQKD năm 2025 (A p.12 in tr.9), cho tham chiếu: doanh thu thuần 390.947.596.820 (2024: 280.070.334.347); giá vốn 197.933.365.947 (191.609.145.487); LN gộp 193.014.230.873 (88.461.188.860); DT tài chính 17.137.607.557 (10.871.951.478); chi phí tài chính 5.431.638.761 (797.239.402) trong đó "Dự phòng đầu tư tài chính dài hạn" 4.578.614.300 (773.214.600), lãi vay 850.078.502 (2.533.187) (A p.42 in tr.39 mục 7.4); CP bán hàng 3.925.372.073 (5.976.873.628); CP QLDN 16.142.144.251 (13.797.479.814); LNTT 183.646.282.936 (77.734.887.935); thuế TNDN hiện hành 31.486.767.990 (14.652.260.790); thuế hoãn lại 4.327.927.459 (475.477.889); LNST 147.831.587.487 (62.607.149.256); EPS 6.137 (2.628). A p.43 mục 7.8 "Chi phí khác" 2025: "Dự phòng phải trả tiền CQKTKS" 1.735.182.763; "Tiền đền bù đất" 1.000.000.000; "Tiền phạt vi phạm hành chính" 39.373.182 (2024: 630.434.270); tổng 2.793.485.541. A p.43 mục 7.7: thu từ thanh lý TSCĐ 1.737.085.132. A p.42 7.3 doanh thu tài chính: lãi tiền gửi, tiền cho vay 9.243.720.419; cổ tức, lợi nhuận được chia 4.635.005.700 (2024: 4.429.000.000); lãi dự thu 3.258.881.438.

## 6. Thuyết minh khác
- Sự kiện sau ngày kết thúc kỳ kế toán: A p.4 (in tr.1) + A p.48 (in tr.42) mục 9.2: "Những sự kiện phát sinh sau ngày kết thúc kỳ kế toán: Không có". B: khong_cong_bo (không có mục này; đã đọc B p.17-33; p.10-13 là chính sách kế toán, không đọc kỹ từng dòng).
- Nợ tiềm tàng, cam kết và thông tin tài chính khác: A p.48 mục 9.1: "Không có". B: khong_cong_bo. Cam kết vốn/hợp đồng khác: A p.32: TSCĐ "Các cam kết về việc mua, bán TSCĐ hữu hình có giá trị lớn trong tương lai" — ô ghi "Không có" (chữ trong ảnh xoay). Quyền sử dụng đất Tân Ba (A p.34 in tr.31): "Quyền sử dụng đất Tân Ba xã Thái Hòa, diện tích 1.866,10 m2, ... nguyên giá 1.604.850.700 đồng... Ngày 11/3/2020, UBND Tỉnh Bình Dương đã có công văn số 1050/UBND-KT về việc thu hồi quyền sử dụng khu đất này. Ngày 18/3/2020, Công ty có đơn kiến nghị để nghị được tiếp tục sử dụng khu đất này. Đến nay, kiến nghị của Công ty vẫn đang được các cơ quan có thẩm quyền xem xét và Công ty vẫn đang quản lý, sử dụng khu đất này." (B p.19: nguyên giá vô hình giảm 1.604.850.700 trong 9T/2026 = thanh lý/ghi giảm quyền SDĐ.) Quyền SDĐ nông nghiệp làm bãi chứa đá: 9 thửa tổng 22.184,9 m2, giá trị 14.516.849.000, nhiều thửa hết hạn 2017-2020 (A p.34); nguyên giá TSCĐ vô hình đã khấu hao hết còn sử dụng 9.078.244.167 (A p.33).
- Thanh tra/kiểm tra thuế: A p.37 (in tr.33): "Quyết toán thuế của Công ty sẽ chịu sự kiểm tra của cơ quan thuế. Do việc áp dụng luật và các quy định về thuế đối với các hoạt động sản xuất kinh doanh khác nhau có thể được giải thích theo nhiều cách khác nhau, số thuế phải nộp được trình bày trên Báo cáo tài chính có thể bị thay đổi theo quyết định của cơ quan thuế." Không có thuyết minh cụ thể về cuộc thanh tra thuế/xử phạt thuế nào trong A hoặc B (xử phạt thuế QĐ 8284 nằm ở file khác, ngoài phạm vi).
- Bên liên quan:
  - A p.48-49 (in tr.42-43) mục 9.3.1: "Công ty CP Vật liệu & Xây dựng Bình Dương" — Cổ đông lớn; "Công ty CP Gạch Ngói Cao Cấp" — Công ty liên kết của Công ty CP Vật liệu & Xây dựng Bình Dương; "Công ty CP Gạch Ngói Nhị Hiệp" — Công ty liên kết của Công ty, Giám đốc là Chủ tịch HĐQT của Công ty Cổ phần Gạch ngói Nhị Hiệp. 
  - Doanh thu bán cho bên liên quan năm 2025 (A p.42 mục 7.1): Cty CP VL & XD Bình Dương 1.568.316.980 (2024: 12.464.721.996); Cty CP Gạch Ngói Nhị Hiệp 18.410.573.843 (2024: 12.446.839.835).
  - Giao dịch 2025 (A p.49 in tr.43): MVC: "Phải thu tiền bán sản phẩm" 1.725.148.678 (2024 13.711.194.196); "Đã thu tiền bán sản phẩm" 1.849.083.965 (20.428.889.798); "Phải trả tiền mua hàng" 25.832.385.189 (20.700.566.516); "Đã trả tiền mua hàng" 25.593.798.553 (20.700.566.516). Gạch Ngói Cao Cấp: cho vay 2024 3.000.000.000; thu nợ gốc vay 2.600.000.000 (2024 400.000.000); phải thu lãi cho vay 47.609.589 (104.669.178); đã thu lãi cho vay 99.634.931 (52.643.836). NHC: "Phải thu tiền bán sản phẩm" 20.251.631.227 (13.691.523.819); "Đã thu tiền bán sản phẩm" 23.092.839.811 (8.397.476.303).
  - Số dư 31/12/2025 (A p.49): MVC phải thu 147.201.502 (đầu năm 271.136.790); phải trả tiền mua hàng 238.586.636; NHC phải thu 2.486.284.230 (5.327.492.814); Gạch Ngói Cao Cấp phải thu cho vay 0 (2.600.000.000), lãi 0 (52.025.342).
  - Thu nhập HĐQT/BKS/BGĐ/KTT năm 2025: 4.434.082.000 (2024: 3.232.557.000) (A p.48 in tr.42).
  - B p.28 (in tr.28) Q3: MVC "Phải thu tiền bán sản phẩm" Q3/2026 0 (Q3/2025 466.170.649); "Đã thu" 0 (419.847.946); "Phải trả tiền mua nhiên liệu" 7.802.181.589 (6.790.189.633); "Đã trả tiền mua nhiên liệu" 7.507.369.430 (6.975.969.690). NHC: "Phải thu tiền bán sản phẩm" 12.265.145.112 (4.386.506.302); "Đã thu" 2.000.000.000 (6.007.785.420). Dư nợ 30/09/2026: MVC phải thu 0 (30/09/2025 163.916.704); phải trả mua nhiên liệu 33.319.950 (266.627.130); NHC phải thu 12.918.951.366 (4.155.694.625). 
  - Mua máy nghiền đá từ NHC: B p.19 V10a "Mua máy nghiền đá công suất 350T/giờ (Cty NHC)" 21.286.962.368 (XDCB dở dang). Giao dịch mua máy móc với NHC không có dòng riêng trong bảng bên liên quan của B p.28 (B p.28 liệt kê MVC và NHC, mô tả mối quan hệ "Cổ đông lớn" và "Bên có liên quan người nội bộ"; B p.28 không nêu NHC là liên kết). B p.28: cho thuê: khong_cong_bo trong bảng bên liên quan. Ghi chú Q3 p.27 (in tr.26): "Công ty có 2 nhà phân phối ... Công ty Cổ phần Vật liệu và xây dựng Bình Dương vừa là cổ đông lớn, vừa là nhà phân phối của Công ty. Các nhà phân phối sẽ được nhận hàng trong tháng, cuối tháng sẽ được quyết toán và đầu tháng sau phải thanh toán toàn bộ tiền hàng cho Công ty."
  - Phải thu khách hàng B p.17 V3: "(*) Phải thu ngắn hạn của khách hàng chủ yếu là tiền đá khách hàng nợ có hợp đồng, sẽ được thanh toán vào nửa đầu tháng sau."

## 7. Báo cáo bộ phận
- Q3/2026 (B p.29-31 in tr.28-30, mục 2): "Báo cáo bộ phận chính yếu là theo khu vực sản xuất"; 2 bộ phận: "Tại mỏ đá Núi nhỏ và văn phòng công ty" và "Tại mỏ đá Tân lập (tỉnh Bình Phước)" (B nêu "Sản xuất đá xây dựng các loại tại mỏ đá Tân Lập (huyện Phú giáo, tỉnh Bình Phước)"). Q3/2026: Doanh thu thuần ra bên ngoài: Núi nhỏ & VP 6.211.810.722; Tân Lập 143.282.126.399; cộng 149.493.937.121. Giá vốn: 3.824.366.221 / 59.125.027.535 / 62.949.393.756. LN gộp: 2.387.444.501 / 84.157.098.864 / 86.544.543.365. Doanh thu thành phẩm Tân Lập 139.971.924.120; doanh thu dịch vụ Núi Nhỏ & VP 2.857.654.092, Tân Lập 3.310.202.279. Chi phí không phân loại 5.137.689.166. Tài sản cố định hữu hình: nguyên giá Núi Nhỏ & VP 5.166.178.382; Tân Lập 166.282.101.693; hao mòn lũy kế 2.236.937.203 / 57.260.228.611; giá trị còn lại 2.929.241.179 / 109.021.873.082 / cộng 111.951.114.261.
- Năm 2025 (A p.50-51 in tr.44-45; bảng xoay ngang, giá trị đọc từ ảnh xoay): bộ phận "Tại Văn phòng Công ty" (hoạt động ghi là "Cho thuê mặt bằng tại mỏ đá Núi Nhỏ (TP. Hồ Chí Minh)") và "Tại mỏ đá Tân Lập" ("Sản xuất đá xây dựng các loại tại mỏ đá Tân Lập (tỉnh Đồng Nai)"). Doanh thu thuần 2025: Văn phòng 25.773.326.118; Tân Lập 365.174.270.702; cộng 390.947.596.820. Giá vốn: 13.427.334.776 / 184.506.031.171 / 197.933.365.947. LN gộp: 12.345.991.342 / 180.668.239.531 / 193.014.230.873. Năm 2024: doanh thu Văn phòng 60.682.337.095; Tân Lập 219.387.997.252; cộng 280.070.334.347; giá vốn 40.646.042.992 / 150.963.102.495 / 191.609.145.487; LN gộp 20.036.294.103 / 68.424.894.757 / 88.461.188.860. Doanh thu cho thuê/dịch vụ 2025 (A p.50): VP 13.156.509.447 (2024 11.115.836.840); Tân Lập 5.763.588.682 (637.480.492); cộng 18.920.098.129 (11.753.317.332); doanh thu hàng hóa VP 10.727.644.481, Tân Lập 907.584.710. (Ghi chú: Chi tiết "cho thuê kho bãi" — A không có dòng doanh thu "cho thuê" tách riêng ngoài "cung cấp dịch vụ".)
- Khấu hao theo bộ phận 2025 (A p.51): TSCĐHH VP 565.025.035 / Tân Lập 12.811.948.373 / cộng 13.376.973.408; chi phí trả trước DH phân bổ VP 1.036.114.985 / Tân Lập 10.070.494.093 / cộng 11.106.609.078.
- 6T/2026 tham chiếu (C p.51, in tr.48, xoay ngang): chi phí khấu hao TSCĐ hữu hình trong kỳ 6 tháng đầu 2026: Núi Nhỏ & VPCT 507.683.412; Tân Lập 9.269.758.961; cộng 9.777.442.373 (6T/2025: 6.070.590.534). Tài sản/Chi phí trả trước DH các số khác: bỏ qua.

## 8. Lương nhân sự / chỉ tiêu khác (tham khảo)
- Lao động: 89 người (31/12/2025), 77 người (31/12/2024) (A p.15 in tr.12); 97 người (30/09/2026) (B p.7 in tr.6).
- A p.52 (in tr.46) mục 9.5: Tỷ suất LNST/doanh thu thuần 37,81% (2024: 22,35%); LNST/VCSH bình quân 30,95% (15,74%); khả năng thanh toán hiện hành 3,69 (4,11).
- C p.52 (in tr.49): 6T/2026 LNST/doanh thu thuần 35,93%; LNST/VCSH bình quân 24,09%.

## 9. Mục không công bố (đã tìm)
- ĐT nắm giữ đến ngày đáo hạn dài hạn Q3/2026: khong_cong_bo — B p.2-3, 16.
- Chi tiết lender/lãi suất/mục đích cho khoản vay Q3/2026 (74.889.640.895): khong_cong_bo — B p.17-30 (chỉ có B p.27-28 kỳ hạn thanh toán + p.27 tài sản bảo đảm).
- Biến động quỹ KTPL (TK 353) chi tiết: khong_cong_bo — A p.31-52, B p.17-30.
- Sự kiện sau kỳ / nợ tiềm tàng / thanh tra thuế cụ thể trong B: khong_cong_bo — B p.17-33.
- Khấu hao 9T/2025 và khấu hao tách riêng 2024 (ngoài tổng 7.12): khong_cong_bo.
- Chi tiết thuyết minh Q3: không có mục chi tiết "Chi phí phải trả", "Phải thu khác" ngoài V6/V18 (V18 B p.21: chi phí XMTB 2.082.961.904, chi phí đền bù đất 800.000.000, chi phí khác 536.822.924; cộng 3.419.784.828).
