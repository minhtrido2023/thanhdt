# DGC — Định giá mù giá, cập nhật r4 (mốc dữ liệu 30/09/2026, as-of 29/11/2026)

Mô hình: `calc/model_r4.py` (import gói khoá `calc/base_r3b/`, không sửa; md5 trước/sau trùng) → `calc/model_r4_out.json`. Đơn vị: đ/cp, trước chiết khấu thanh khoản (tính ở bước riêng sau khoá). Không dùng thị giá, vốn hoá, bội số giao dịch hay khối lượng.

## 1. Tóm tắt

| | đ/cp |
|---|---|
| **Tâm kỳ vọng có trọng số (r4)** | **40.814** |
| Tâm @ Ke 12,3% (cùng mô hình, chỉ đổi r): **42.495 đ/cp (+4,1% so với tâm base)** | (E15) |
| P10 / P50 / P90 (mức kết cục, n = 810) | 32.463 / 40.422 / 48.824 |
| Tham số trung tâm (cơ sở, khai trường dừng, dự phòng 4 quý, Nghi Sơn sổ sách, m = 1) | 42.410 |
| Nhánh khai trường dừng / mở lại (w = 0 / 1) | 40.505 / 41.124 |
| Song song: CÓ trục pháp lý (haircut tiền ròng 3/9/29%), ngoài base | 37.863 |

- r = **13,5%**. Lãi huy động 12T hiệu dụng `deposit_rate_vn` tại 29/11 = **7,40%** = max(Big-4 12M 6,8% [chuỗi cập nhật 16/11], CCTG 12M 7,4% [hiệu lực 02/11]). Neo 03/11 cũng 7,40% ⇒ Δr = 0. Đợt refresh tuần 23/11 không thấy thay đổi (chưa xác nhận tay). Ngày lãi suất trong file khoá: 16/11.
- So với r3b (42.154): **−1.340 đ/cp (−3,2%)**. Toàn bộ mức giảm đến từ một đính chính phương pháp là trừ dòng trích quỹ KTPL tương lai. Không có dữ kiện bậc A/B mới nào làm đổi số kinh doanh (xem §2).
- Pháp lý (vụ án KT25, ngoại trừ kiểm toán về vụ án, HOSE cảnh báo/hạn chế giao dịch) là **WARNING**, không đưa vào base.

## 2. Cầu nối r3b → r4 (tâm, đ/cp)

| Bước | Tâm | Δ |
|---|---|---|
| Control: r3b tái lập tại ASOF gốc 04/11 (r 13,5%). Code r3b vẫn assert khớp tâm r3 trong `model_r3_out.json` (41.825 = 41.825) | 42.154 | — |
| s1 r tại 29/11 (lãi huy động 7,40% = neo) | 42.154 | 0 |
| s2 trừ dòng trích quỹ KTPL 6,07% LNST (lõi × 0,9393) | **40.814** | **−1.340** |

Về s2: TM20 BCTC HN Q3/2026 (p37) ghi phần công ty mẹ trích KTPL 181,585 tỷ trong 9T/2026, trên LNST mẹ 2025 là 2.990,397 tỷ, tức 6,07%. Đây là dữ kiện bậc A đã có từ 28/10. r3b chỉ trừ số dư quỹ (592,8 tỷ, mã 323) mà không trừ phần trích từ lợi nhuận tương lai. Quỹ chi cho người lao động nên không thuộc dòng tiền cổ đông; lint L13 cũng yêu cầu trừ. Bước này không trừ hai lần: số dư là nghĩa vụ đã có, còn dòng trích là từ lợi nhuận tương lai. Nếu bỏ s2, tâm ở as-of 29/11 là 42.154 (biến thể `no_ktpl_flow`).

**Các mục không đổi (có lý do):**
- Trọng số kịch bản 0,25/0,5/0,25; nền biên R2; RONIC = Ke; g 3%; thuế 13,2% → 15%.
- Mở lại khai trường w = 0,5 theo cách B (+500 tỷ lãi gộp 2028, terminal +0). Hạng mục #1 vẫn `khong_cong_bo` ⇒ theo quyết định 08/11 không đổi.
- Trục dự phòng môi trường {một lần / 4 quý / vĩnh viễn} giữ 1/3 mỗi nhánh. Dữ kiện "hai quý liên tiếp × 100 tỷ" (30/06: 100; 30/09: 200) đã có khi đặt trọng số ở r2 ngày 05/11. Bản chất "environmental restoration costs từ SXKD" (TM19 soát xét bán niên) nghiêng về chi phí vận hành thường xuyên, nhưng Q3 không có thuyết minh cho phần tăng thêm, nên không có cơ sở bậc A/B để dời trọng số. Dời trọng số chỉ làm độ nhạy (§4).
- Nghi Sơn: NQ HĐQT 34 dời lịch sang vận hành toàn bộ Q1/2027. Base vẫn NPV = 0 theo giá vốn (XDCB 1.408,8 tỷ; V4a). Trục −500/0/+500 tỷ giữ nguyên vì không có số vốn mới.
- Ngoại trừ tồn kho đã gỡ (#3, bậc A). r3b vốn không có haircut tồn kho trong base nên giá trị không đổi; rủi ro điều chỉnh tồn kho 950,9 tỷ từ nguồn này được đóng.

## 3. Lãi suất chiết khấu: neo, độ nhạy, dải Ke

Neo: r = 13,5% tại 03/11/2026, khi lãi huy động hiệu dụng là 7,40%. Công thức r_mới = 13,5% + β × Δ, với β = 1.

| Δ lãi huy động | Tâm | so tâm |
|---|---|---|
| −100bp | 42.190 | +3,4% |
| −50bp | 41.469 | +1,6% |
| 0 | 40.814 | — |
| +50bp | 40.183 | −1,5% |
| +100bp | 39.607 | −3,0% |
| β = 0,5, ±100bp | 41.469 / 40.183 | ±1,6% |

Dải Ke nội địa (r cố định, bỏ trục ±50bp):

| Ke | Tâm |
|---|---|
| 12,3% (E15) | 42.495 (+4,1%) |
| 13,4% | 40.931 |
| 13,5% (cố định) | 40.802 |
| Dải rộng 10,5% / 14,0% | 45.765 / 40.183 |

Độ nhạy theo r thấp vì khoảng 56% giá trị (≈ 22.960 đ/cp) là tiền ròng, nghĩa vụ và Nghi Sơn theo sổ sách, tính ở giá trị danh nghĩa.

## 4. Độ nhạy bậc C và các trục ngoài base (không vào tâm)

| Biến thể | Tâm | P10 | P90 |
|---|---|---|---|
| [C] Mở lại w = 0,5 + biên 1.000 tỷ/năm tới hết ~5 năm/mỏ (CTCK qua báo 29/10), sau đó 0 | 43.322 | 34.140 | 52.546 |
| [C] như trên, 3 năm / 7 năm | 42.381 / 44.053 | | |
| Mở lại w = 0 / 0,25 / 0,75 (cách B) | 40.505 / 40.659 / 40.969 | | |
| [C] Dự phòng nghiêng lặp (0,2/0,4/0,4) | 40.240 | 31.878 | 48.375 |
| [C] Dự phòng nghiêng một lần (0,5/0,3/0,2) | 41.871 | 34.066 | 49.657 |
| [C] Dự phòng lặp vĩnh viễn 100 tỷ/quý (w = 1) | 35.985 | 29.143 | 43.537 |
| [C] Capex tuân thủ D3 một lần 100 / 500 / 1.000 tỷ | 40.559 / 39.537 / 38.259 (−255 / −1.277 / −2.555) | | |
| Lá chắn thuế dự phòng 20% | 41.389 | | |
| Trọng số kịch bản 0,3/0,5/0,2 | 40.195 | | |
| Trục pháp lý (WARNING) | 37.863 | 29.142 | 46.529 |

Giá trị từng nhánh dự phòng tính tại tham số trung tâm, sau CĐKKS và KTPL: một lần 0, 4 quý −860, vĩnh viễn −7.228 đ/cp.

## 5. Bảng điều kiện đổi số (hai chiều)

| Sự kiện / văn bản | Đổi lên nếu | Đổi xuống nếu |
|---|---|---|
| BCTC Q4/2026 (hạn ~30/01/2027) | Dự phòng 322 không tăng thêm hoặc được hoàn nhập ⇒ dời trục dự phòng về phía một lần (tới ≈ +1.000 đ/cp). GPM bỏ dự phòng ≥ nền R2 khi dùng quặng mua ngoài | Trích thêm 100 tỷ ở quý thứ ba liên tiếp ⇒ dời trọng số về vĩnh viễn (tới −4.800 đ/cp nếu w = 1). Có thuyết minh dự phòng gắn với vụ án hoặc phục hồi mỏ có số tiền |
| BCTC kiểm toán 2026 | Gỡ ngoại trừ vụ án ⇒ đóng WARNING kiểm toán | Có điều chỉnh hồi tố, khoản phải trả hoặc truy thu do vụ án ⇒ trừ trực tiếp vào tiền ròng (bậc A) |
| Văn bản giấy phép KT25/19B (UBND Lào Cai / Bộ NN&MT, hoặc công ty CBTT) | Cho mở lại, có thời hạn và trữ lượng ⇒ thay cách B bằng biến thể hữu hạn theo số năm thật (5 năm ≈ +2.500 đ/cp); nâng w nếu có lịch | Thu hồi hoặc đóng cửa mỏ ⇒ w mở lại → 0 (−309 đ/cp); thêm chi phí đóng cửa/phục hồi có số ⇒ dòng tiền ra D3 |
| Kết luận điều tra / truy tố / bản án | Không truy cứu pháp nhân, không có thiệt hại hay truy thu ⇒ giữ base, hạ WARNING | Khởi tố pháp nhân, phạt hoặc truy thu có số ⇒ trừ vào tiền ròng. Xem xét đưa trục pháp lý (37.863) vào base nếu có cơ sở định lượng |
| Nghi Sơn COD (Q1/2027) | Vận hành đúng lịch với vốn ≤ 2.400 tỷ ⇒ giữ NPV 0; có số sản lượng/biên thật ⇒ thay NPV 0 bằng DCF độc lập | Vượt dự toán (vd 2.900 tỷ bậc A) ⇒ dời trục về −500; trễ thêm hoặc hủy ⇒ xem lại giá trị sổ sách 1.408,8 tỷ |
| Lãi huy động 12T | −50bp ⇒ +655 đ/cp | +50bp ⇒ −631 đ/cp |

## 6. 5F / moat (tái dùng, kiểm nhanh)

Tái dùng **NARROW · COST/LOCATION** (ADDENDUM_5F_r2, dưới 12 tháng), RONIC = Ke. Kiểm nhanh với các bài đọc ngành mù của Bobby:
- Phốt pho (14/11): P4 Trung Quốc ở khoảng phân vị 80–90 của chế độ sau 2022, cầu (glyphosate, LFP) không yếu. Lưu huỳnh đã rút khoảng 40–50% từ đỉnh, nên lợi thế tuyến nhiệt so với tuyến ướt đang co lại.
- Xút-clo (09/11): giá xút Trung Quốc ở đáy 3 năm. Đây là rủi ro cho sản phẩm NaOH của Nghi Sơn, đã nằm trong trục ±500.
- DAP (28/10): đỉnh chi phí lưu huỳnh cấp tính đã qua.
- Kết luận: không có lý do nâng moat lên WIDE. Lợi thế chi phí tạm suy giảm khi KT25 dừng, nhất quán với nhánh dừng/mở lại. Không đổi EBIT base vì một chỉ báo; snapshot vĩ mô 29/11 chỉ để hiển thị.

## 7. Sáu hạng mục mở (`inputs/ITEMS_6_20261129.md`): đóng gì, còn mở gì

| # | Hạng mục | Trạng thái | Xử lý trong r4 |
|---|---|---|---|
| 1 | Giấy phép + trữ lượng KT25/19B | **MỞ**: `khong_cong_bo` (searched: BCTC Q3, bán niên, KT 2025, BCTN 2025, tài liệu ĐHĐCĐ, CBTT, quét web) | Giữ cách B. Con số "~5 năm/mỏ" là bậc C, chỉ dùng cho độ nhạy (43.322) |
| 2 | HTM 9.531 + TM4 | **ĐÓNG** (A): khớp từng dòng; tiền 230,2 / HTM 9.531,0 kiểm lại trên ảnh p05 | Không đổi |
| 3 | Ngoại trừ tồn kho 950,9 tỷ | **ĐÓNG** (A): đã gỡ ở soát xét UHY 995/2026 | Không còn rủi ro điều chỉnh tồn kho từ nguồn này. Base vốn không haircut ⇒ Δ0 |
| 4 | Capex môi trường sau vụ án | **MỘT PHẦN**: dự phòng 200 tỷ (A) đã trong mô hình. Capex tuân thủ riêng `khong_cong_bo` | Trục dự phòng giữ 1/3. D3 chỉ độ nhạy (−255 đ/cp mỗi 100 tỷ) |
| 5 | Nhà cung cấp quặng / BLQ | **MỘT PHẦN**: BLQ công bố (Văn Minh: bán 221,2 / mua 115,7 tỷ) không trọng yếu. Danh tính nhà cung cấp quặng `khong_cong_bo` | Không đổi số |
| 6 | Quét pháp lý tới 29/11 | **ĐÓNG** (WARNING): không có kết luận điều tra, khởi tố pháp nhân hay quyết định giấy phép mới | Pháp lý ngoài base, có trục song song |

## 8. Đối chiếu kế toán & khoá giả định

- `bin/dd_accounting_reconcile.py calc/reconcile.json --strict`: **0 vi phạm**.
  - A1: cầu vốn chủ phần mẹ 9T: 15.026,6 + 1.267,1 − 3.038,2 cổ tức − 181,6 KTPL = 13.073,9, dư 0.
  - A2: tiền ròng 7.777,4 so với công thức 7.777,36. NCI trừ theo tỷ trọng.
  - A3: Nghi Sơn growth / NPV0_BOOK / `cip_or_npv0_accounted = true`; dự phòng 200 là compliance / CASH_OUTFLOW.
  - A4: không có sự kiện ISS sau 30/09; hệ số 1,0000.
- `bin/dd_assumptions_lint.py calc/assumptions.json --strict`: **0 vi phạm** (method M20261122). Có 3 trường `khong_cong_bo` (trữ lượng, hạn giấy phép, capex D3), đều kèm `searched`.
- Số BCTC kiểm lại trên ảnh (p05, p06, p30, p35, p37), đều khớp: tiền 230,2; HTM 9.531,0; vay 1.391,0; dự phòng phải trả 200; quỹ KTPL 592,8 (mã 323); XDCB Nghi Sơn 1.408,8; VCSH 13.474,6 / CĐKKS 400,7; cổ phiếu 379.779.286 (873 cp quỹ, không trọng yếu).
- V6 (V_ngắn / V_dài) chỉ ghi trong `calc/model_r4_out.json` → `v6_internal`, không trình bày ở đây.

## 9. Hạn chế

- Không đọc template `dd_redo_20261105/DDV/REPORT_r3.md` vì tên khớp mẫu cấm `REPORT_r3*.md`; cấu trúc báo cáo theo brief.
- `model_r3b_out.json` không có trong gói sạch, nên tâm r3b được tính lại bằng code r3b. Bằng chứng tái lập là assert tâm r3 khớp `model_r3_out.json` tới 1e-6, và grid r4 với cấu hình r3b cho đúng tâm r3b.
- Tỉ lệ trích KTPL 6,07% lấy từ một năm (trích 2026 trên lợi nhuận 2025); NQ ĐHĐCĐ chưa được đọc lại để lấy tỉ lệ phân phối chính thức.
