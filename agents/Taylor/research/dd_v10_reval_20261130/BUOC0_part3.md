# Bước 0 (V10 a–e): VGS, FPT, NNC (fork, 30/11/2026, mù giá, chỉ đọc, không chạy lại mô hình)

Đường dẫn tương đối `mike/agents/Taylor/research/`. Số "ước lượng" là phép tính tay từ output đã lưu, không phải số mô hình chạy lại.

| Mã | Kết luận | Chiều tác động |
|---|---|---|
| VGS | **DỰNG LẠI** (pilot) | hai chiều: doanh thu ↑, biên/SG&A chưa rõ |
| FPT | **KHÔNG ÁP** phần giá vốn/biên; còn cờ (a)/(b) cần Mike quyết | chưa xác định |
| NNC | **ĐẠT** (không dựng lại); thiếu bảng đối chiếu, có cờ biên | nếu sửa biên: ↓ |

## VGS: DỰNG LẠI
Nguồn: `dd_VGS_20261129/calc/`.
- (a) Doanh thu 7.000 / 7.700 / 8.000 (w .25/.5/.25) kế thừa nguyên r2 10/11: `base_r2/assumptions_r2.json` → `core_scenarios`; `model_r3.py` `value()` đọc `c["rev"]`, r3/r3b/r3c không đổi. Không tách dòng sản phẩm.
- (b) Cơ sở 7.700 thấp hơn TTM 7.850 (−2%), 9T×4/3 8.274 (−7%), Q3×4 8.555 (−10%). Không có lý do định lượng, không có bảng 5 cột (grep `REPORT_r3c.md` chỉ thấy dòng 86/100). 2026E ≈ 9T 6.205 + Q4 bằng Q4/25 1.644 = 7.850 (ước lượng).

| tỷ | 2025 thực | 2026E (ước lượng) | KH 2026 | Q3/26×4 | Dự báo cơ sở |
|---|---|---|---|---|---|
| DT thuần | 7.319 | ~7.850 | 6.450 (BCTN25 tr.57, theo `inputs/ITEMS` #9) | 8.555 | 7.700 |

- (c) Giá vốn co giãn theo doanh thu (`np = rev × (gpm − sga) × 0,8`): **không dính lỗi giá vốn tuyệt đối**. Biên gộp 2,5 / 3,6 / 4,3% so với 9T/26 4,07%, Q3/26 4,60%, TTM 4,32%, FY25 3,90%. Cơ sở thấp hơn 9T 0,47pp; căn cứ là trung vị TTM 2016–2025 (`_basis`, trung vị 3,6 tính lại đúng). Ngay cả nhánh tốt vẫn dưới Q3. SG&A 1,5% so với 9T 1,65%, Q3 1,73% (chiều ngược lại).
- (d) Không có bước biên theo năm (EPV g=0). Legend City NPV 0 ở vốn ròng 532 tỷ: REPORT chưa in LN/ROIC ngụ ý (ở Ke 13,5% cần ~72 tỷ/năm sau thuế, ước lượng).
- (e) r 13,5% khớp neo 7,40% (`assumptions_r3c.json` discount_rate). Chưa rà các luật khác ngoài r và RONIC=Ke.
- Độ lớn (ước lượng, trước CK, tâm model 27.474): doanh thu cả 3 kịch bản +10% ⇒ khoảng +1.470 đ/cp; riêng cơ sở +100 tỷ ⇒ +100 đ/cp; biên gộp cả 3 kịch bản ±0,1pp ⇒ ±720 đ/cp; SG&A 1,62% ⇒ −867 (`REPORT_r3c.md:100`).

### Việc phải làm cho pilot
1. Tạo model mới trong thư mục job, kế thừa `model_r3c.py`; ghi đè `core_scenarios`, không sửa `base_r2/`.
2. Dựng doanh thu theo dòng (ống thép đen, ống mạ kẽm, ống tôn mạ, tôn cán nguội, tôn mạ kẽm; thương mại/khác nếu có), neo 2025 và 9T/26. Cơ cấu theo dòng **chưa kiểm là có công bố**; không có thì ghi `khong_cong_bo` + `searched`.
   - Nguồn: `dd_VGS_20261129/src_prev/bctc-2025-hop-nhat-TV.pdf`, `src_prev/BCTC-Q3-HN.pdf`, `src_prev/27.8-BCTC-giua-nien-do-trang.pdf` (thuyết minh doanh thu/giá vốn; PNG đã render chưa gồm trang này theo danh mục: Q3 chỉ có p2,3,6,17–19; FY25 p6,7,10,11); `inputs/bctn2025.txt` (dòng ~436–560 sản phẩm, ~2460–2470 sản lượng ống); `src/quy-III-VGS.pdf` (giải trình Q3); `src/Tai-lieu-hop-DHDCD-thuong-nien-nam-2026.pdf` (kế hoạch).
3. Bảng 5 cột; lý do định lượng nếu dưới run-rate (HRC, mùa vụ, XK bị chặn: `kb/data_registry/market-state/` sector_read_thep 31/10).
4. In biên gộp ngụ ý từng kịch bản cạnh 9T/Q3; chốt 3,6% có căn cứ hoặc đổi; xét SG&A cùng lúc (EBIT lõi cơ sở 2,1% so với 9T 2,4%, TTM 2,7%).
5. Thêm độ nhạy doanh thu (dict `sens` hiện không có trục doanh thu).
6. In LN/ROIC ngụ ý của Legend City.
7. Khoá giả định + md5 trước khi chạy; r theo `calc/common.py` (DD_R_ASOF).
Lưu ý: `assumptions_r2.sources.bq_hist` trỏ `calc/bq_vgs_hist.csv` nhưng file không có trong `calc/`. `ticker_financial.GPM_P0` là TTM (BQ 2026Q3 = 4,32%).

## FPT: KHÔNG ÁP (c, d); cờ (a, b)
Nguồn: `dd_FPT_20261129/calc/base_r3/fpt_r3_core.py`, `model_r4.py`, `model_r4b.py`.
- (c)(d) Mô hình chiết khấu **LNST lõi** (`core_op`, `dcf(base, g1, conv, gT)`); không có doanh thu, giá vốn, biên, bước biên. XDCB theo sổ (NPV 0, `CIP_EDU`/`CIP_OTHER`); khuôn viên/khu công nghệ không có dự báo nên chưa in biên ngụ ý.
- (a) `SC` (g1 3/9/14%, conv, gT) chép nguyên từ r3 09/11 (docstring `fpt_r3_core.py`). Có kiểm lại hai chiều: `REPORT.md:76-77`, `inputs/ITEMS_FPT_20261129.md` #7, #9. Không dựng theo mảng.
- (b) Nền = 6.631 tỷ (TTM, tính lại từ hằng số) ≈ 9T quy năm 6.648: không thấp hơn run-rate. g1 kỳ vọng ≈ 8,7% (cơ sở 9%) thấp hơn KH LNTT 2026 +15% và LNST mẹ 9T +13,3%; lý do trong `REPORT.md:76` chủ yếu định tính (đọc ngành, khối GD −3,1%, "1 năm không đủ"). Không có bảng 5 cột.
- Độ nhạy sẵn có (`REPORT_r4b.md` §3): g cơ sở 12% / 6% ⇒ 53.741 / 50.508.
- Cần quyết: nếu V10(a) bắt buộc doanh thu theo mảng cả với DD kiểu này thì FPT phải làm mô hình mới (chưa biết chiều).
- Ngoài phạm vi, **chưa kiểm**: `core_op` cộng "LNST hợp nhất" 9T với "LNST mẹ" Q4/25 (comment trong code), NCI trừ theo sổ 1.166; nên kiểm đếm phần CĐKKS.

## NNC: ĐẠT
Nguồn: `dd_NNC_20261129/calc/base_r3/tree/` (`dd_MVC_20261103/r6/calc/valuation_base.py`, `model_r5.py`; `dd_NNC_20261030/r4–r6`; `dd_redo_20261105/NNC/calc/nnc_redo_r3.py`).
- (a) Giá/sản lượng/chi phí kế thừa 30/10–08/11; r4/r4b chỉ đổi Q4, quỹ, capex, CASH (`model_r4.py` docstring). Không tách thêm dòng (đá là dòng chính; cho thuê là `RENT` riêng).
- (b) 2027 kịch bản `co_so`: 1,40 tr m³ × 380k = 532 tỷ (đường g2031) đến 548 (real), cộng cho thuê ~19 (tính tay). So 2025 391 · TTM 531 · 9T×4/3 536 · KH 2026 360 · Q3×4 598. Ngang run-rate 9T/TTM, thấp hơn Q3 đơn quý ~8% (kể cả cho thuê). Thiếu bảng 5 cột trong REPORT. Phạm vi so: chỉ nhánh `co_so`.
- (c) Giá vốn = biến phí/m³ × sản lượng + định phí (`valuation_base.py` `nnc_ex`): **co giãn, không giữ số tuyệt đối**. Biên gộp ngụ ý 2027 (đá) ≈ 57,9–59,2% (tính tay) so với 9T/26 54,3% (218,5/402,2), Q3/26 57,9% (86,5/149,5), TTM 53,3%, đá 2025 49,4%. Cao hơn 9T 3,6–4,9pp, quanh mức Q3. K=0,97 hiệu chỉnh trên số kiểm toán 2025 (`AUD` trong r4), chưa kiểm lại với 9T/26: giá vốn mô hình ~224 tỷ so với giá vốn 9T quy năm 245 tỷ (toàn công ty).
  - Độ nhạy có sẵn: K 1,07 (chi phí ~+10%) ⇒ −6.122 đ/cp trên tâm r6 60.702 (`nnc_model_r6_out.json`; nền cũ, nên chỉ là cỡ độ lớn). Tâm hiện hành sau CK 55.394.
- (d) Vách giá 360/340/320 (2028–30) + chi phí +3%/năm làm biên giảm dần; kế thừa r5 MVC, có ghi nguồn (FPTS, TB GPM 2012–25; docstring `model_r5.py` mục 5) và trần chu kỳ r4. Tam Lập 1 khu II: 83,5 tỷ ở sổ, NPV 0, **chưa in biên EBIT/ROIC ngụ ý** (TMĐT ~710 tỷ theo NQ ĐHĐCĐ 03) ⇒ bổ sung trình bày, không đổi tâm.
- (e) r 13,5% (`REPORT_r4b.md` §1). Chưa rà các luật khác.
- Nếu Mike/user coi biên 2027 cao hơn 9T là phải sửa thì chuyển sang DỰNG LẠI (chiều ↓).
