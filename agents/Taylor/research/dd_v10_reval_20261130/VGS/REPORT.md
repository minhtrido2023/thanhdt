# DD VGS r4: dựng lại khối lõi theo V10 · 30/11/2026 · mốc dữ liệu BCTC 30/09/2026

Mô hình: `calc/model_r4.py` (import `calc/model_r3c.py` nguyên văn, chỉ ghi đè `core_scenarios`; control tái lập tâm r3c 27.474 bằng assert) → `calc/model_out_r4.json`. Giả định khoá trước khi tính: `calc/V10_assumptions.json`, `calc/lines.json` (md5 ở `calc/LOCK_r4_pre.txt`); bản schema `calc/assumptions_r4.json`. Đơn vị: đ/cp, tỷ đồng. 61.524.155 cp. Báo cáo này không chứa giá/bội số thị trường.
Khai báo: giả định không dùng giá để chọn, nhưng người dựng đã thấy giá tham chiếu cũ trong sổ trước khi khoá (không chạy qua `dd_blind_valuer_run`).

**Phạm vi:** chỉ dựng lại doanh thu và giá vốn của khối lõi ống/thép. Liên kết, dự án đô thị, tiền ròng, KTPL, NCI, dự phòng, r 13,5%, trọng số 0,25/0,5/0,25, GPM và SG&A giữ nguyên r3c (`../../dd_VGS_20261129/REPORT_r3c.md` §2–§11 vẫn áp dụng).

## 1. Kết luận
- **Tâm kỳ vọng trọng số (trước CK thanh khoản): 28.345** (r3c 27.474, **+871 / +3,2%**).
- Tâm @ Ke 12,3% (cùng mô hình, chỉ đổi r): 30.196 đ/cp (+6,5% so với tâm base).
- P10 / P25 / P50 / P75 / P90: 20.541 / 24.155 / 30.692 / 33.291 / 36.948 (min 14.003 · max 39.547).
- Toàn bộ thay đổi đến từ doanh thu (giữ nguyên biên). Rủi ro số 1 của kết luận là **mức biên gộp cơ sở** (§4).

## 2. Doanh thu theo dòng (thuần, tỷ đồng)
Nguồn: thuyết minh doanh thu/giá vốn BCTC HN kiểm toán 2025, soát xét 6T/2026, Q3/2026 (`calc/lines.json`). Công ty chỉ công bố 3 dòng: thành phẩm, hàng hoá (thương mại), dịch vụ; **không tách ống/tôn theo sản phẩm** (`khong_cong_bo`; searched: 3 BCTC trên, BCTN 2025). Giảm trừ gán hết vào thành phẩm (ước lượng).

| Dòng | 2025 thực | TTM 30/09/26 | 9T/26 ×4/3 | Q3/26 ×4 | Dự báo cơ sở |
|---|---|---|---|---|---|
| Thành phẩm (ống, tôn) | 5.595 | 6.580 | 7.126 | 7.619 | 7.126 |
| Hàng hoá (thương mại) | 1.711 | 1.259 | 1.137 | 925 | 1.137 |
| Dịch vụ | 13 | 11 | 10 | 10 | 10 |
| **Tổng** | **7.319** | **7.850** | **8.274** | **8.555** | **8.274** |

Năm nay ước (2026E): 7.850 nếu Q4 bằng Q4/25; 8.274 nếu Q4 bằng trung bình 9T. Kế hoạch 2026 của công ty: 6.450 (BCTN 2025 tr.57); 9T đã đạt 6.205 (96%).

**Vì sao cơ sở thấp hơn Q3×4 (−281 tỷ, −3,3%):** Q3 là một quý; thành phẩm Q3 (1.905) cao hơn bình quân quý 6T (1.720) 10,8%, và thành phẩm Q4/25 chỉ 1.235. 9T×4/3 trải qua 3 quý gồm quý Tết. Nhánh tốt dùng đúng Q3×4. Không giả định tăng trưởng sau đó (EPV g = 0).

| Kịch bản | w | Doanh thu | r3c cũ | Cơ sở số |
|---|---|---|---|---|
| Xấu | 0,25 | 6.700 | 7.000 | mức TTM Q4 thấp nhất 2018–2025 (6.694–6.695, 2020–2021; BQ `ticker_financial`) |
| Cơ sở | 0,50 | 8.274 | 7.700 | 9T/26 ×4/3 |
| Tốt | 0,25 | 8.555 | 8.000 | Q3/26 ×4 |
| Kỳ vọng | | 7.951 | 7.600 | |

## 3. Giá vốn và biên gộp
Giá vốn = doanh thu × (1 − GPM): co giãn theo doanh thu ở mọi kịch bản và mọi độ nhạy doanh thu. Không có bước biên theo năm.

Biên gộp thực đo (trên doanh thu thuần):

| Kỳ | Thành phẩm | Hàng hoá | Gộp chung |
|---|---|---|---|
| 2024 (xem ghi chú) | 3,61% | 0,69% | 2,55% |
| 2025 | 4,89% | 0,83% | 3,90% |
| 9T/25 | 4,32% | 0,86% | 3,51% |
| 6T/26 | 4,44% | 0,38% | 3,79% |
| 9T/26 | 4,59% | 0,74% | **4,07%** |
| Q3/26 | 4,88% | 1,70% | **4,60%** |

Ghi chú: gộp chung 2024 trong bảng tính trên 3 dòng thành phẩm + hàng hoá + dịch vụ (không gồm BĐS).

Biên ngụ ý từng kịch bản: xấu 2,5% · **cơ sở 3,6%** · tốt 4,3%. Cơ sở 3,6% tại cơ cấu mới tương đương biên thành phẩm ~4,05% (hàng hoá và dịch vụ giữ biên 9T/26).

**Vì sao cơ sở thấp hơn 9T (4,07%) và Q3 (4,60%):** EPV g = 0 là giá trị vĩnh viễn nên cần biên qua chu kỳ. Trung vị TTM Q4 2016–2025 = 3,60% (10 điểm: 4,88 / 4,71 / 2,64 / 3,30 / 3,91 / 4,31 / 2,28 / 2,53 / 3,03 / 3,90; truy vấn lại BQ 30/11). Dữ liệu theo dòng chỉ có từ 2024, đều thuộc pha tăng (đọc ngành `sector_read_thep_20261031.md`: giữa–muộn nhịp tăng).
**Điểm yếu của cơ sở này, nêu thẳng:** trung vị 10 năm trộn cơ cấu có tỷ trọng thương mại khác hiện nay (thương mại 36% doanh thu gộp 2024, 23% 2025, 14% 9T/26) và thương mại biên dưới 1%; nên nó có thể thấp hơn biên qua chu kỳ của cơ cấu hiện tại. Chưa có thuyết minh theo dòng trước 2024 để chỉnh cơ cấu. Phương án thay thế (bình quân biên theo dòng 2024/2025/9T26 ở cơ cấu cơ sở) = 3,86% ⇒ tâm +1.025.

SG&A 1,5% (giữ; 2025 1,28%, 9T/26 1,65%). Biên EBIT lõi cơ sở 2,1% so với 9T/26 2,42%.

LN lõi sau thuế: xấu 53,6 · cơ sở 139,0 · tốt 191,6 tỷ (r3c: 56,0 / 129,4 / 179,2).

## 4. Độ nhạy (tâm trước CK; KHÔNG vào tâm)

| Hạng mục | Tâm | Δ |
|---|---|---|
| Doanh thu cả 3 kịch bản ±10% (giá vốn co giãn) | 29.899 / 26.790 | ±1.555 |
| Doanh thu cũ 7.000/7.700/8.000 (control) | 27.474 | −871 |
| GPM cơ sở = bình quân theo dòng 3,86% | 29.369 | +1.025 |
| GPM cơ sở = 9T/26 4,07% | 30.182 | +1.838 |
| GPM cơ sở = Q3/26 4,60% | 32.280 | +3.936 |
| GPM cả 3 kịch bản ±0,1pp | 29.101 / 27.588 | ±756 |
| SG&A 1,28% / 1,62% / 1,65% | 30.008 / 27.437 / 27.210 | +1.663 / −907 / −1.134 |
| Tổn thất phải thu 10% | 27.562 | −783 |
| Nghĩa vụ tiền đất thêm 100 tỷ | 26.719 | −1.625 |
| Chênh lãi âm vĩnh viễn | 26.969 | −1.375 |
| Capex duy trì 2× khấu hao | 27.203 | −1.141 |
| CK holding 20% / 30% | 25.519 / 24.107 | −2.825 / −4.238 |
| KTPL k = 10% | 26.970 | −1.374 |

r: lãi huy động ±50/±100bp (β = 1): 29.074 / 27.667 và 29.863 / 27.036; β = 0,5: 28.703 / 28.000 và 29.074 / 27.667. Ke 13,4%: 28.486.

## 5. Dự án đô thị Legend City: lợi nhuận ngụ ý của giả định NPV = 0 (V10d)
Vốn ròng VGS 532,0 tỷ ở giá gốc; NPV = 0 tại r 13,5% đòi dự án tạo tương đương ~72 tỷ lợi nhuận sau thuế mỗi năm nếu tính vĩnh viễn (ROE 13,5%), bằng khoảng một nửa LN lõi ống cơ sở (139 tỷ). Dự án có thời hạn nên tổng lợi nhuận phải thu còn phải hoàn cả vốn. Tổng mức đầu tư, doanh thu, tiến độ bán của dự án `khong_cong_bo` nên **không kiểm được** giả định này có hợp lý không; phần NOXH bị khống chế lợi nhuận 10% chi phí là chiều bất lợi (r3c độ nhạy NOXH, nghĩa vụ đất, nhánh xấu ×0,7 w 0,4).

## 6. Bảng điều kiện đổi số (hai chiều)
| Dữ kiện | Chiều lên | Chiều xuống |
|---|---|---|
| BCTC Q4/2026 (hạn ~30/01/2027): doanh thu | Q4 ≥ 2.100 (FY ≥ 8.300) ⇒ xác nhận cơ sở | Q4 ≤ 1.650 (bằng Q4/25) ⇒ cơ sở về ~7.850: tâm khoảng −400 (ước lượng nội suy từ độ nhạy ±10%) |
| BCTC Q4/2026: biên gộp | GPM FY26 ≥ 4,0% và FY27 giữ ⇒ xét nâng cơ sở lên 3,86% (+1.025) | GPM Q4 < 3% ⇒ giữ 3,6%, tăng trọng số xấu |
| SG&A | ≤1,4% ⇒ +800 đến +1.663 (ước lượng cận dưới) | ≥1,65% kéo dài ⇒ −1.134 |
| Phải thu 2 khách hàng (TM5 Q4) | thu hồi ≥50% ⇒ đóng hạng mục | trích dự phòng ⇒ −783 mỗi 10% |
| Quyết định giá đất / gia hạn dự án | như r3c §7 | −1.625 mỗi 100 tỷ |
| Lãi huy động 12T | −100bp ⇒ +1.518 | +100bp ⇒ −1.309 |

## 7. Còn mở (không đổi so với r3c)
Phải thu tập trung 481,2 tỷ chưa có tuổi nợ; vế nợ dự án trong TM14 chưa đọc theo dự án; liên kết 28,6% không công bố BCTC; nghĩa vụ đất bổ sung `khong_cong_bo`. Đối chiếu kế toán `calc/reconcile_r3c.json` (bảng cân đối không đổi) 0 vi phạm. 5F: NONE · SCALE/DISTRIBUTION (lập 10/11, tái dùng). WARNING quản trị/pháp lý như r3c §11, không vào tâm.
