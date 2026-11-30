# DD MVC r5: r4 (V10 + NNC r4b) + luật dự án mới NPV 0 + 3 điểm còn mở · mốc dữ liệu BCTC 30/09/2026 (lập 01/12/2026)

Mô hình: `calc/model_r4.py` (import nguyên văn mô hình r3 trong `calc/tree/`, chỉ bọc 2 hàm lúc chạy; control tái lập đúng tâm r3 17.759 trước CK bằng assert) → `calc/model_r4_out.json`. Giả định khoá trước khi tính: `calc/V10_assumptions.md` (md5 trong `calc/LOCK_r4_pre.txt`). Đơn vị: đ/cp, tỷ đồng. 100 triệu cp. Báo cáo này không chứa giá/bội số thị trường của mã.
r5: **base, tâm và vùng không đổi so với r4**. Thêm độ nhạy BOT / ký quỹ phục hồi môi trường (`calc/sens_r5.py` → `calc/sens_r5_out.json`, giả định khoá trước khi tính: `calc/r5_assumptions.md`, md5 trong `calc/LOCK_r5_pre.txt`; control tái lập tâm r4 bằng assert). `REPORT.md` (r4) giữ nguyên văn.
Khai báo: giả định không chọn theo giá, nhưng người dựng đã thấy giá tham chiếu cũ trong sổ trước khi khoá (không chạy qua `dd_blind_valuer_run`).

**Phạm vi đổi:** (1) chân Đá Núi Nhỏ (NNC) dùng bản mới nhất r4b; (2) sản lượng mỏ Tân Lập có cơ sở riêng; (3) trừ trích quỹ từ lợi nhuận sau thuế của MVC. Mọi khối khác giữ r3 (`../../dd_redo_20261105/MVC/REPORT_r3.md`).

## 1. Kết quả
| đ/cp, trước chiết khấu thanh khoản | r3 | r4 = r5 |
|---|---|---|
| Tâm kỳ vọng trọng số | 17.759 | **16.174** (−8,9%) |
| P10 / P25 | 10.870 / 13.810 | 9.873 / 12.813 |
| P50 / P75 | 16.794 / 20.360 | 15.640 / 18.451 |
| P90 | 25.664 | 22.871 |

- Tâm @ Ke 12,3% (cùng mô hình, chỉ đổi r): 16.684 đ/cp (+3,15% so với tâm base).
- **Rủi ro số 1:** hạn giấy phép và sản lượng mỏ Tân Lập chưa có văn bản công bố.

## 2. Cầu nối r3 → r4 (cộng dồn, trước CK)
| Bước | Tâm | Δ | Bậc |
|---|---|---|---|
| r3 (control) | 17.759 | — | — |
| 1. Chân NNC = r4b (quỹ NNC 10%, capex duy trì, QĐ thuế, dây chuyền NHC, LNST Q4) | 17.174 | −585 | A/B |
| 2. Sản lượng Tân Lập kịch bản cơ sở 1,30 triệu m³ phẳng | 17.470 | +296 | C+ (ước lượng) |
| 3a. Quỹ 11% trên LNST riêng 9T/26, Q4/26 và dòng tiền hoạt động trực tiếp | 16.365 | −1.104 | A (tỷ lệ) |
| 3b. Quỹ 11% trên cổ tức nhận từ NNC (f 0/0,5/1) | **16.174** | −192 | B |

V_NNC ngầm trong MVC trước CK: ~57.324 đ/cp, so với NNC r4b 57.525 (−0,3%; r3 cũng lệch −0,3% so với NNC r3). Hạng mục "truyền dẫn NNC" của `adj.json` cũ (−1,42%) **bỏ**: đã nằm trong bước 1. Hạng mục "trích quỹ" của `adj.json` cũ (−2,0%, cận bảo thủ × p 0,5) **bỏ**: thay bằng bước 3 trong base. Không còn tâm điều chỉnh.

### Trích quỹ (hạng mục lớn nhất)
Nghị quyết ĐHĐCĐ 2026 (biểu quyết 100%) kế hoạch phân phối LNST 2026: đầu tư phát triển 39%, khen thưởng–phúc lợi 7%, thù lao HĐQT/BKS 2%, thưởng ban điều hành 2%, cổ tức 50%. Ba quỹ không thuộc cổ đông = 11% (năm 2025: 10%). LNST riêng 9T/2026 211,9 tỷ chưa phân phối trên BCTC riêng 30/09 (biến động vốn chỉ có phân phối LNST 2025). Cơ sở trích là LNST công ty mẹ (riêng), nên gồm cổ tức nhận từ NNC chứ không gồm lãi liên kết hạch toán. Tỷ lệ cổ tức tương lai từ NNC không công bố ⇒ f = {0; 0,5; 1} (ước lượng). Quỹ không trừ trên mỏ mới/cụm công nghiệp (đặt theo sổ, không ghi lãi tương lai).

## 3. Doanh thu, lãi gộp và biên (V10)
MVC công bố doanh thu 3 dòng: bán hàng (đá + gạch + xăng dầu gộp), thu phí BOT, dịch vụ. **Không công bố sản lượng hay doanh thu riêng đá** (`khong_cong_bo`; searched: BCTN 2025, BCTC Q3/26 hợp nhất + riêng, tài liệu và biên bản ĐHĐCĐ 2026). Vì vậy mô hình dự báo ở cấp lãi gộp theo mảng.

| Tỷ đồng | 2025 thực | 9T/26 ×4/3 | Q3/26 ×4 | Kế hoạch 2026 | Mô hình 2027 (cơ sở) |
|---|---|---|---|---|---|
| Doanh thu thuần hợp nhất | 747 | 879 | 886 | 700 (tổng DT; LNTT 120) | không dự báo gộp |
| — Bán hàng (đá+gạch+xăng) | chưa tách trong bảng này | chưa tách | 814 | — | đá Tân Lập ~450 |
| — BOT / dịch vụ | — | — | 58 / 14 | — | BOT: lãi gộp 32 |
| Lãi gộp hợp nhất | 187,1 (KQKD KT25) | 335 | 318 | — | ~320 |
| Chi phí bán hàng + quản lý | — | 64 | 73 | — | 64 |

Lãi gộp 2027 mô hình ~320 = đá Tân Lập 255 + BOT 32 + gạch/xăng/dịch vụ ~33 (ước lượng r3). So Q3×4 318: ngang. So 9T×4/3 335: thấp hơn 4%, do giá đá cơ sở 2027 và chi phí +3%/năm. Kế hoạch 2026 (700) đã bị 9T vượt 94% nên không dùng làm neo.
9T/26 thực đo, lấy thẳng từ cột **lũy kế** báo cáo KQKD hợp nhất Q3/2026 (trang 4 BCTC, trang 9 file PDF): doanh thu 659.386.521.056, giá vốn 408.196.045.593, lãi gộp **251.190.475.463** (38,1%); LNST 231,8 (gồm lãi liên kết 59,1). Q3 riêng (cột quý): lãi gộp 79,46 trên 221,52 = 35,9%; suy ra 6T = 171,7 trên 437,9 = 39,2%. Biên dòng bán hàng Q3 33,8% (gộp xăng dầu biên thấp).
**Lưu ý khi đối chiếu BigQuery:** `ticker_financial.GPM_P0` là biên **12 tháng trượt (TTM)**, không phải biên của quý; nhân nó với doanh thu từng quý cho ra số sai. Kiểm: TTM tại Q4/25 25,03% × 747,3 = 187 (lãi gộp 2025 trong bảng); TTM tại Q3/26 35,21% × 881,3 = 310 = 251,2 + Q4/25 59.

Biên đá Tân Lập ngụ ý (giá vốn co giãn theo sản lượng và +3%/năm, không giữ số tuyệt đối):

| Năm | Sản lượng (triệu m³) | Giá (nghìn đ/m³) | Biên gộp |
|---|---|---|---|
| 2027 | 1,30 | 345,8 | 56,8% |
| 2028, nhánh cấu trúc | 1,30 | 327,6 | 53,0% |
| 2028+, nhánh chu kỳ | 1,30 | trần chu kỳ | ~34% |

Đối chiếu độc lập: biên gộp đá NNC 9T/26 54,3%, Q3/26 57,9% (mỏ cùng cụm). Biên đá riêng của MVC không có để so ⇒ **chưa kiểm được**; trục biên chu kỳ {30% / ~NNC / 38%} giữ như r3. Không có bước biên kế thừa.

## 4. Sản lượng Tân Lập (cơ sở riêng)
Bản cũ cho sản lượng Tân Lập ở kịch bản cơ sở đi theo trục sản lượng của NNC (giảm còn 1,05–1,30), trong khi mức giảm của NNC đến từ mỏ riêng của NNC. r4: **1,30 phẳng** tới hết hạn giấy phép. Căn cứ: công suất công bố 1,4 triệu m³/năm (website công ty); công ty nói sản lượng bị giới hạn theo giấy phép; 1,30 là mức hiệu chỉnh khớp lãi gộp 9T/26 (giả định, không phải số đo). Kịch bản xấu (1,05) và rất xấu (0,90) giữ nguyên. Giới hạn: sản lượng và biên/m³ được hiệu chỉnh chung trên lãi gộp 9T nên độ nhạy 1,20/1,40 chỉ đúng nếu biên/m³ đúng; bước +296 là diễn giải lại (bậc C+), không có dữ liệu mới.

## 5. Dự án mới đặt NPV 0 (V4/V10d)
- Hai mỏ mới (Tân Lập khu 1, Minh Hòa): đã chi ~438 tỷ, còn ~1.062 tỷ chưa chi (tổng 1.500 theo NQ ĐHĐCĐ 2026). Cụm công nghiệp ≤500 tỷ.
- NPV = 0 là mặc định cho dự án mới (luật user 03/11 và 01/12): phần đã chi ghi theo sổ (trừ trễ giấy phép như r3), phần chưa chi không tạo và không phá giá trị. Không tính NPV từ giả định giá, biên, r của chính mô hình.
- Chỉ lệch khỏi 0 khi có bằng chứng độc lập (lỗ thực đo của dự án, giấy phép bị từ chối, đội vốn, hợp đồng dưới giá vốn). Trong BCTN 2025, BCTC Q3/26 và tài liệu ĐHĐCĐ 2026 không thấy bằng chứng loại này.
- Đếm hai lần: 438,4 = CIP chuyển nhượng đất 431,86 (khớp thuyết minh V.11 BCTC Q3/26) + tiền cấp quyền 6,56 (kế thừa r3); khoản này được tính một lần ở dòng mỏ mới, tiền/nợ đã chi nằm trong tài chính ròng.

## 6. Độ nhạy (trước CK; KHÔNG vào tâm)
| Hạng mục | Tâm | Δ |
|---|---|---|
| Sản lượng Tân Lập 1,20 / 1,40 từ 2028 | 15.909 / 16.436 | −265 / +263 |
| Sản lượng theo trục NNC (cách cũ) | 15.911 | −263 |
| Quỹ trên cổ tức NNC f = 0 / 1 | 16.365 / 15.982 | ±192 |
| Không trừ quỹ MVC | 17.470 | +1.296 |
| CK holding 20% (dải user 0…+20%; base 0%) | 15.016 | −1.157 |
| BOT còn 0 năm (cận dưới số học) | 15.311 | −863 |
| BOT 6 năm mọi kịch bản (2027–2032) | 16.292 | +118 |
| Cộng ký quỹ môi trường thu hồi đủ 4,08 tỷ | 16.216 | +43 |
| Nghĩa vụ phục hồi chưa ghi sổ 10 / 20 tỷ (minh hoạ, ước lượng) | 16.069 / 15.964 | −105 / −210 |
| r −100 / −50 / +50 / +100bp | 16.595 / 16.380 / 15.976 / 15.787 | +2,6% / +1,3% / −1,2% / −2,4% |
| Ke 12,3% / 13,4% | 16.684 / 16.214 | +3,15% / +0,25% |

r = 13,5% (lãi huy động 12T hiệu dụng 7,40% = neo 03/11; β = 1, giả định).

### Thu phí BOT ĐT743
- Số đo: quyền thu phí nguyên giá 200,25 tỷ đã hao mòn hết từ trước 01/01/2024 (BCTC KT 2025, 6.10) nhưng vẫn thu: 2024 56,8 tỷ, 2025 54,7 tỷ (KT25 7.1), Q3/26 14,6 tỷ (lãi gộp 8,6; BCTC Q3/26 VI.1–2). Hao mòn hết vì vậy **không** phải dấu hiệu hết hạn thu.
- Trạm Bình Thắng đã dừng 10/2024 (hết hợp đồng; BCTN 2025).
- Hạn trạm còn lại: công ty không thuyết minh trong BCTC Q3/26 và BCTN 2025. Báo Thanh Niên 06/05/2026 (một nguồn, chưa có văn bản gốc): trạm ĐT743C thu tới **2032**, TP.HCM đang nghiên cứu mua lại, chưa quyết định, chưa có giá hay cơ sở bồi thường.
- Base (kỳ vọng 5,2 năm từ 2027: 8/5/3/2 theo kịch bản) giữ nguyên, ngắn hơn mốc 2032 (6 năm). Nhánh 0 năm chỉ nêu làm độ nhạy: không có cơ sở gán xác suất, và nếu mua lại thì thường có bồi thường nên −863 là cận dưới số học.

### Ký quỹ phục hồi môi trường
- BCTC KT 2025 6.6.2 (tài sản dài hạn, số cuối 2025): mỏ đá Tân Lập 3,04 tỷ, mỏ sét Long Nguyên 1,04 tỷ. Dự phòng phải trả dài hạn 3,00 tỷ (BCĐKT Q3/26; bản chất không thuyết minh). Base không cộng ký quỹ và không trừ dự phòng.
- Tổng chi phí phục hồi theo phương án được duyệt: **không công bố** trong BCTC KT 2025 (các thuyết minh đã đọc), BCTC Q3/26, BCTN 2025. Quy mô đã ghi nhận nhỏ so với tâm (dưới 0,5%).
- Phải thu dài hạn khác tăng 8,73 → 15,64 tỷ trong 9T/26, BCTC quý không thuyết minh chi tiết.

## 7. Bảng điều kiện đổi số (hai chiều)
| Dữ kiện | Chiều lên | Chiều xuống |
|---|---|---|
| Công bố sản lượng / hạn giấy phép Tân Lập | 1,40 và hạn dài: +263 trở lên | 1,20: −265; hạn 2035: giảm thêm (trục lưới) |
| BCTC Q4/2026: lãi gộp quý | ≥ 80 tỷ giữ cơ sở | ≤ 65 tỷ (ước lượng ngưỡng) ⇒ tăng trọng số nhánh chu kỳ |
| NQ ĐHĐCĐ 2027: tỷ lệ quỹ | về 10% hoặc thấp hơn: khoảng +120 mỗi 1pp | tăng: −120 mỗi 1pp (ước lượng tuyến tính) |
| Giấy phép 2 mỏ mới | cấp đúng 2028 | bị từ chối / trễ: nhánh lưới |
| Thu phí BOT: văn bản hạn / quyết định mua lại | xác nhận hạn 2032: +118 | dừng không bồi thường: tới −863 |
| Lãi huy động 12T | −50bp: +206 | +50bp: −198 |

## 8. 5F, đối chiếu kế toán, cảnh báo
- 5F (09/11, tái dùng): **NONE** vận hành trực tiếp; NARROW/LOCATION chỉ qua NNC. Rủi ro số 1 của lợi thế: giấy phép.
- `dd_accounting_reconcile --strict` (`calc/reconcile.json`): 0 vi phạm.
- So lịch sử 10 năm (hiển thị nội bộ): **KHÔNG CHẮC (proxy lệch DD, k=1.33–2.33)** — phân vị [fade 70, hold 79] ⚠ ĐỈNH LỢI NHUẬN? (ROE TTM/5Y=2.86).
- WARNING (không vào tâm): sở hữu chéo 44,07% ↔ 10,3%, trùng Chủ tịch; uỷ quyền mua NNC lên 51%; Điều 195 Luật Doanh nghiệp chưa hỏi; nợ ròng tăng trước doanh thu mỏ.
- Quét pháp lý sau 05/11 (làm 01/12: tìm web + trang công bố thông tin công ty; không đầy đủ): không thấy xử phạt, khởi tố, thanh tra hay truy thu mới nêu tên MVC. WARNING: đề án TP.HCM nghiên cứu mua lại trạm ĐT743C (tin 05/2026, không thấy tin mới hơn).
- Còn mở: hạn giấy phép và sản lượng Tân Lập; văn bản gốc hạn thu phí ĐT743C; tổng nghĩa vụ phục hồi môi trường.
- Sizing nội bộ (V8): 2% NAV (thanh khoản rất thấp, moat NONE trực tiếp).

## 9. Sau phản biện (`skeptic/r1.json`, `r2.json`: REFUTED)
Base và tâm không đổi.
1. **Mỏ mới (r2):** phép thử biên ở bản r4 (đặt biên gộp cạnh biên EBIT) so sai đại lượng, đã bỏ. Luật được user làm rõ 01/12: NPV 0 là mặc định, không bác bằng NPV âm tính từ giả định của mô hình hoặc của phản biện (§5). Các dòng độ nhạy NPV mỏ mới và hao hụt cụm công nghiệp tính từ giả định mô hình đã bỏ.
2. **BOT thiếu nhánh hạn 0 (r2):** đã thêm làm độ nhạy, kèm bằng chứng kế toán và hợp đồng (§6).
3. **Ký quỹ phục hồi chưa đọc (r2):** đã đọc (§6).
4. **Quét pháp lý (r2):** đã làm (§8), chỉ WARNING.
5. **"Neo lãi gộp 9T sai" (r1):** bác, 251,19 tỷ là số in trên cột lũy kế KQKD (§3). Thù lao HĐQT/BKS trích từ lợi nhuận sau thuế nên không đếm hai lần.
