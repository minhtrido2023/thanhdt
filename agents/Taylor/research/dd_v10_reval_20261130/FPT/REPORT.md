# DD FPT r7: dựng lợi nhuận lõi theo doanh thu và biên từng mảng (V10) · mốc BCTC 30/09/2026 (lập 01/12/2026)

Mô hình: `calc/model_r7.py` (import nguyên văn r4b trong `calc/tree/`, chỉ thay đường lợi nhuận lõi 5 năm; hai assert: tái lập tâm r4b 52.043, và đường tăng đều cũ chạy qua mã mới cũng ra đúng r4b) → `calc/model_r7_out.json`. Giả định khoá trước khi tính: `calc/V10_assumptions.md` (md5 trong `calc/LOCK_r7_pre.txt`). Đơn vị đ/cp, tỷ đồng. Báo cáo không chứa giá/bội số thị trường của FPT.
Khai báo: giả định không chọn theo giá, nhưng người dựng đã thấy giá tham chiếu cũ trong sổ trước khi khoá (không chạy qua `dd_blind_valuer_run`).
**Hệ giá:** tâm là giá trị **sau** quyền cổ tức tiền 1.000 đ/cp (giao dịch không hưởng quyền từ 27/11/2026): khoản cổ tức 1.885,7 tỷ đã trừ khỏi tiền ròng. Số cổ phiếu 1.885,7 triệu (đã gồm cổ phiếu thưởng và ESOP 2026). So sánh với giá phải dùng giá từ 27/11 trở đi. Phần sở hữu FPT Telecom / FPT Retail giữ theo giá trị ngày 27/11 như r4b.
Mọi khối khác giữ r4b (`../../dd_FPT_20261129/REPORT_r4b.md`).

## 1. Kết quả (trước chiết khấu thanh khoản)
| | r4b | r7 |
|---|---|---|
| Tâm kỳ vọng trọng số (1.080 kết cục) | 52.043 | **49.532** (−4,8%) |
| P10 / P50 / P90 | 40.834 / 52.756 / 62.249 | 37.986 / 51.166 / 58.459 |

- Tâm @ Ke 12,3% (cùng mô hình, chỉ đổi r): 52.260 đ/cp (+5,5% so với tâm base).
- **Rủi ro số 1:** biên và tăng trưởng của dịch vụ CNTT nước ngoài (74% lợi nhuận hoạt động) trước giảm phát giá do AI: nếu lợi nhuận 5 năm chỉ đạt mức sinh lời bằng chi phí vốn, tâm −10,3%; ±1 điểm biên mảng này = ±1.419 đ/cp.

## 2. Doanh thu theo mảng (V10a, b)
Theo khối công bố (doanh thu thuần với bên ngoài):

| Tỷ đồng | 2025 thực (điều chỉnh) | 9T/26 | 9T ×4/3 | Kế hoạch 2026 | LNTT KH / 2025 |
|---|---|---|---|---|---|
| Công nghệ | 44.475 | 35.515 (+14,8%) | 47.353 | 52.650 (+18,4%) | 7.350 (+24,4%) |
| Giáo dục, đầu tư, khác | 6.131 | 4.508 (−3,1%) | 6.011 | 5.930 (−3,3%) | 4.279 (+1,7%) |
| Tổng | 50.606 | 40.023 (+12,4%) | 53.364 | 58.580 (+15,8%) | 11.629 (+15,0%) |

Theo bộ phận trong BCTC (gồm doanh thu nội bộ, có dòng loại trừ):

| Tỷ đồng | 9T/25 | 9T/26 | Q3/26 ×4 | 9T ×4/3 | 2027 cơ sở | 2031 cơ sở |
|---|---|---|---|---|---|---|
| CNTT nước ngoài | 25.574 | 28.538 (+11,6%) | 38.544 | 38.051 | 42.464 | 57.987 |
| CNTT trong nước | 5.376 | 6.977 (+29,8%) | 10.963 | 9.302 | 12.074 | 16.488 |
| Giáo dục, đầu tư, khác | 5.416 | 5.109 (−5,7%) | 6.526 | 6.812 | 6.812 | 6.812 |
| Loại trừ | — | −601 | — | −801 | −907 | −1.202 |
| Tổng | (gồm viễn thông cũ) | 40.023 | 55.016 | 53.364 | 60.443 | 80.084 |

Doanh thu cả năm 2025 theo từng bộ phận sau điều chỉnh phạm vi: `khong_cong_bo` (searched: thông cáo 9T, nghị quyết ĐHĐCĐ, BCTC Q3).

**Vì sao thấp hơn kế hoạch +15%:**
- 9T đạt doanh thu Công nghệ +14,8% so kế hoạch +18,4%; LNTT khối Công nghệ +16,6% so kế hoạch +24,4%. Để đạt kế hoạch cả năm, Q4 phải có doanh thu 18.557 tỷ, cao hơn Q3 (13.754) 35%.
- Cơ sở 2027: doanh thu +13,3% trên mức 9T quy năm, lợi nhuận hoạt động +10,7%. Phần chênh giữa hai số là do biên giữ phẳng.
- Lợi nhuận hoạt động 9T/26 (5.900) tăng ~18,5% so cùng mảng 9T/25 (4.978), trong đó biên CNTT nước ngoài nới 1,4 điểm (13,81% → 15,25%). Mô hình **không ngoại suy việc nới biên** (không có cơ sở cho năm sau).

**Vì sao tăng trưởng giảm từ năm 2:** xói mòn giá do AI ~3,5%/năm khi tái ký (Kotak, trong đọc ngành khoá trước 01/11; nguồn thứ cấp, bậc B): 11,6 − 3,5 = 8,1%. Lực ngược: doanh thu ký mới CNTT nước ngoài 9T +23,1% (36.137 so doanh thu 28.538), để ở nhánh tốt.

## 3. Biên theo mảng và giá vốn co giãn (V10c)
| Biên hoạt động bộ phận | 9T/25 | 9T/26 | Q3/26 | Cơ sở và tốt | Xấu |
|---|---|---|---|---|---|
| CNTT nước ngoài | 13,81% | 15,25% | 15,16% | 15,25% | 13,81% |
| CNTT trong nước | 3,02% | 6,33% | 7,33% | 6,33% | 3,02% |
| Giáo dục, đầu tư, khác | 23,72% | 22,03% | 22,77% | 22,03% | 22,03% |

Chi phí đi theo doanh thu (giữ tỷ lệ), kể cả trong độ nhạy doanh thu. Không có bước biên theo năm.

| Biên hoạt động hợp nhất | 2027 | 2028 | 2029 | 2030 | 2031 | 9T/26 | Q3/26 |
|---|---|---|---|---|---|---|---|
| Cơ sở | 14,41% | 14,35% | 14,28% | 14,23% | 14,17% | 14,74% | 14,68% |
| Tốt | 14,45% | 14,37% | 14,29% | 14,21% | 14,15% | | |
| Xấu | 13,12% | 13,13% | 13,14% | 13,14% | 13,15% | | |

Biên gộp ngụ ý = biên hoạt động + chi phí bán hàng và quản lý (9T/26: 17,2% doanh thu): cơ sở 2027 ≈ 31,6% so 9T/26 31,95% và Q3 31,0% (ước lượng, giữ tỷ lệ chi phí 9T).
Hợp nhất giảm nhẹ vì tỷ trọng CNTT trong nước (biên thấp) tăng và khối giáo dục đi ngang.

**Neo vào lợi nhuận:** lợi nhuận lõi sau thuế năm gốc 6.631 tỷ (12 tháng, như r4b) tăng theo tỷ lệ lợi nhuận hoạt động. So với lợi nhuận hoạt động 9T quy năm 7.866, thuế hiệu dụng ngụ ý 15,7% (9T/26 thực ~15%), tức hai cơ sở khớp nhau. (Ghi chú cũ về việc cộng lợi nhuận hợp nhất 9T với lợi nhuận công ty mẹ Q4/25: chênh hợp nhất/mẹ 9T chỉ 1,7 tỷ.)

Tăng trưởng lợi nhuận hoạt động 5 năm mỗi năm: cơ sở 7,6% (r4b đặt 9%), tốt 11,1% (14%), xấu −0,4% (3%). Terminal, hệ số tái đầu tư, trọng số 0,275/0,45/0,275 giữ nguyên.

## 4. Dự án mới đặt NPV 0 (V10d)
Capex tăng trưởng (khuôn viên đại học, khu công nghệ, trung tâm AI hơn 4.300 tỷ; kế hoạch 2026: 7.200 tỷ) ghi theo giá sổ phần đã chi, không ghi lãi tương lai. Để NPV = 0 ở r 13,5% trong 20 năm, 4.300 tỷ cần ~630 tỷ dòng tiền sau thuế mỗi năm (4.300 × 0,135/(1 − 1,135^−20) ≈ 631). Doanh thu và biên của dự án `khong_cong_bo` nên **không kiểm được**.

## 5. Độ nhạy (trước CK; KHÔNG vào tâm)
| Hạng mục | Tâm | Δ |
|---|---|---|
| CNTT nước ngoài cơ sở giữ 11,6% cả 5 năm | 50.643 | +1.111 |
| CNTT nước ngoài cơ sở 8,1% từ năm 1 | 49.217 | −315 |
| Năm 1 theo kế hoạch +18,4% | 50.144 | +612 |
| Giáo dục/khác +5%/năm | 49.942 | +410 |
| Doanh thu mọi mảng ±10% (biên giữ) | 52.254 / 46.811 | ±2.721 |
| Biên CNTT nước ngoài ±1 điểm mọi kịch bản | 50.951 / 48.113 | ±1.419 |
| Chặn hiệu quả vốn tăng thêm 5 năm ở bằng chi phí vốn | 44.415 | −5.117 |
| Trọng số 0,35/0,45/0,20 | 48.168 | −1.364 |
| Không trích quỹ KTPL tương lai | 51.793 | +2.261 |
| ESOP không gia hạn / gia hạn chắc chắn | 50.754 / 48.310 | ±1.222 |
| Chiết khấu 15% phần FPT Telecom | 48.147 | −1.385 |
| Trừ tiền khách ứng trước | 48.331 | −1.201 |
| r 12,5% / 13,0% / 14,0% / 14,5% | 51.773 / 50.614 / 48.521 / 47.574 | +4,5% / +2,2% / −2,0% / −4,0% |
| Ke 12,3% / 13,4% | 52.260 / 49.743 | +5,5% / +0,4% |

## 6. Bảng điều kiện đổi số (hai chiều)
| Dữ kiện | Chiều lên | Chiều xuống |
|---|---|---|
| Q4/2026 và cả năm: tăng trưởng CNTT nước ngoài | ≥ 13% và ký mới giữ ≥ +20% ⇒ giữ 11,6% thêm (đến +1.111) | ≤ 8% ⇒ −315 và tăng trọng số xấu (−1.364) |
| BCTC Q4/2026, Q1/2027: biên CNTT nước ngoài | ≥ 16% ⇒ ≈ +1.400 | ≤ 14% ⇒ ≈ −1.400 |
| Kế hoạch 2027 (ĐHĐCĐ, ~04/2027) | doanh thu công nghệ ≥ +18% có số 9T ủng hộ: ≈ +600 | ≤ +8%: ≈ −300 trở lên |
| Nghị quyết phân phối lợi nhuận 2026 (quỹ KTPL) | tỷ lệ thấp hơn: đến +2.261 | cao hơn: chiều ngược |
| Lãi huy động 12T | −50bp: +1.082 | +50bp: −1.012 |

## 7. Đối chiếu, cảnh báo, còn mở
- `dd_accounting_reconcile --strict` (`calc/reconcile.json`, bảng cân đối không đổi): 0 vi phạm.
- Kiểm toán FY2025 (PwC): chấp nhận toàn phần, có đoạn nhấn mạnh về cơ sở hợp nhất FPT Telecom.
- So lịch sử 10 năm (hiển thị nội bộ): **KHÔNG CHẮC (N hiệu dụng thấp, 2.46)**.
- WARNING (không vào tâm): FPT Telecom do Bộ Công an nắm 50,17%, chưa có văn bản chuyển giao mới.
- Còn mở: trục "liên kết khác" ±1.300/+2.600 đ không có nguồn (kế thừa r3); giá trị TPBank/FPTS theo giá gốc; capex tuân thủ không nhận diện.
