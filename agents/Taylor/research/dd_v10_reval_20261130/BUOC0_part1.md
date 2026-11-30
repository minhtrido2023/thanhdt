# Bước 0 (V10 a–e) — DRI, HHS, MVC (30/11/2026, job Taylor_20261130_162931, fork)
Mù giá. Không chạy định giá mới; chỉ 2 phép dò cơ học trên bản sao /tmp (đã xoá): doanh thu/biên ngụ ý DRI, độ nhạy SL Tân Lập MVC. Đường dẫn tương đối so với agents/Taylor/research/.

| Mã | Kết luận | Chiều / độ lớn lên tâm |
|---|---|---|
| DRI (rev5, tâm 15.257) | **ĐẠT** | không đổi; chỉ thiếu bảng đối chiếu doanh thu/biên trong REPORT |
| HHS (rev10, 13.969) | **KHÔNG ÁP** (NAV tài sản); mảng ô tô không đáng dựng lại | ô tô ≈ +230 đ (+1,6%), đã là độ nhạy |
| MVC (rev11, 16.241) | **DỰNG LẠI (nhẹ)**, sau khi NNC chốt | hai chiều bù nhau, ròng ≈ −1% (ước lượng) |

## DRI
Nguồn: dd_recheck_20261124/DRI/REPORT_recheck_DRI.md (tái dùng dd_redo_20261105/DRI/calc/dri_redo_r3.py + engine r4/r3, bản trong calc/mirror/).
- (a) Doanh thu = tấn × giá: V = KH26 13.800 t (dri_val_supply_adj_r4_20261027/model.py `KH26_V`), giá theo đường RSS3 (r3/model.py `path`, `price`). Không phải số tiền kế thừa. Đo cơ học 2027, mid TB: DT 743 (PEAK) / 822 (MID) tỷ; BQ cache ticker_financial: TTM 822,6; 2025 684,6; Q3×4 544 (Q3 giữ hàng, dd_DRI_20261027/REPORT_Q3_UPDATE.md §4). Thấp hơn TTM ở nhánh PEAK là do đường giá hồi quy (có lý do định lượng).
- (b) Giá vốn theo đơn giá/tấn: C = Cref + k·(P−P25), định phí 50% (r3/model.py `cost`/`ni`; fv4 `farea` cho định phí co theo diện tích). Không giữ tuyệt đối. SG&A giữ tuyệt đối 68,9 tỷ (không phải giá vốn).
- (c) Biên gộp ngụ ý 2027: 39,7% / 42,6%; dài hạn (mid TB) 36,1%. 9T/2026: 39,3% (244,6/622,0 — dd_DRI_20261027/extract_q3_bctc.md §A3). Skeptic recheck xác nhận dải lịch sử 28–43% (skeptic/r1_raw.md).
- (d) Không có bước biên. Có suy giảm năng suất 2%/năm từ 2030 ([UL], r3/model.py `CEN d0=2030`) — là sản lượng, đã có độ nhạy; chưa đo riêng ở r3. Tái canh NPV0 = loại dòng tiền (nhánh KINH TẾ là độ nhạy, đã in trong REPORT_r3 §3: 100% ⇒ 13.611).
- (e) Recheck 24/11 đã chạy Bước 0 (r, RONIC, CK holding không bị phủ). Skeptic recheck INCONCLUSIVE vì giấy tô nhượng — không thuộc V10.
- Thiếu về trình bày: không có bảng 5 cột / biên từng năm (V10b,c) — bổ sung ở lần cập nhật dữ liệu kế tiếp.

## HHS
Nguồn: dd_recheck_20261125w3/HHS/{REPORT_recheck_HHS.md,calc/calc_rev9.py} → dd_redo_20261105/HHS/calc_r3/hhs_r3.py + assumptions_r3.json (git 14ad1c925^).
- Mô hình NAV: vốn CRV + biên backlog + thặng dư HTK + BĐSĐT + ô tô (LNST×P/E) (hhs_r3.py `make`). Không có P&L theo năm ⇒ (a)(b) không áp cho phần chính.
- (c)/(d) Biên đã kiểm nhất quán: backlog m = 33,5% ≈ 0,8×(52,05%−10%) = 33,6%; thặng dư HTK s = 0,8×(g−10%)/(1−g), cùng g = 52,05% quan sát NC-II (hhs_r3.py `G_OBS`, `S_OBS`; assumptions A3). Không có bước biên kế thừa.
- Mảng con ô tô: LNST 25/35/50 tỷ giữ từ r2 (A12), không dựng từ doanh thu; biên gộp riêng giảm 16,0%→12,5% (dd_HHS_20261101/REPORT.md:166). Quy mô 35×6=210 tỷ ≈ 486 đ/cp (≈3,5% tâm, tính cơ học trước CK). REPORT_r3 §1 #6: LNST 42×P/E 7,4 ⇒ +230 đ.
- (e) CK holding v5 đã áp (rev9). Còn mở, không do V10: skeptic rev9 REFUTED (CK 0% làm base; biên 52% vs 5F) — A/B đã báo ở dd_HHS_PAT_followup_20261125; pha loãng chờ lấy ý kiến 14–25/12.

## MVC
Nguồn: dd_recheck_20261124w2/MVC/REPORT_recheck_MVC.md → dd_redo_20261105/MVC/calc_r3/mvc_redo_r3.py → dd_MVC_20261103/{r8,r6}/calc → NNC engine.
- (a) Tân Lập: SL cơ sở 2027 = 1,30 (hiệu chỉnh 2026) nhưng 2028+ bị lấy theo trục SL của NNC V_REV (1,10→1,20) (r8/calc/model_r8.py `tanlap8` + `branch`: `o.setdefault('tl_vol', v_rev)`), trục {1,05 / 1,10-1,20 / 1,20-1,30} đều ≤ 1,30. dd_MVC_20261103/REPORT_r6_20261103.md:36 từng chốt "Tân Lập giữ 1,30"; không thấy cơ sở riêng cho mức giảm. Dò cơ học ở tham số trung tâm (control tái lập 17.704 trước CK): SL TL 1,30 phẳng ⇒ +399 đ (+2,25%); 1,20 phẳng ⇒ +8.
  BOT 32 tỷ (GP 2025; 6T/26 17,09), gạch/xăng EBIT 9 tỷ, Q4 50 tỷ đều nhập thẳng số từ 03/11 (r6/calc/valuation_base.py:22-23,67-71). Không có bảng đối chiếu doanh thu (DT hợp nhất 9T/26 659,4 tỷ, TTM 881 — BQ cache).
- (b) Giá vốn theo đơn giá/m³ × SL + định phí co theo SL (model_r8.py `fixfac`) — không giữ tuyệt đối. SG&A tuyệt đối 40 tỷ.
- (c)/(d) Biên Tân Lập giảm về chu kỳ ~34% từ nhánh ADMIN/CYC có cơ sở (GPM NNC 2012–25 TB 34,2%, r6/calc/model_r6.py:31-37; in ở REPORT_r8:17); biên mảng đá riêng CHƯA KIỂM (REPORT_r8:18), trục {30/~NNC/38}. Không in biên từng năm cạnh biên 9T (GPM TTM hợp nhất 35,2% gộp gạch/xăng).
- Dự án mới (mỏ mới, cụm CN) = sổ sách/NPV0; không in biên EBIT/ROIC ngụ ý.
- (e) **Bị phủ:** MVC dùng NNC r3 (recheck §0 (iv) dựa trên NNC 61.273). Sổ NNC nay rev8 55.394 (−9,6%; trước CK 63.591→57.525, dd_NNC_20261129/REPORT_r4b.md). Phần NNC trong MVC ≈ 6.430 đ/cp trước CK (suy từ CK holding 20% = −1.286) ⇒ tác động ≈ −610 trước CK / ≈ −560 sau CK (≈ −3,5%, ước lượng tuyến tính).
  Cảnh báo đếm hai lần: adj.json MVC đã có hạng mục "truyền dẫn NNC" −1,422% (center_adj 15.684) — khi thay NNC base mới phải bỏ hạng mục này. NNC có thể còn đổi trong đợt V10 ⇒ làm MVC SAU NNC.
  Ngoài V10: trích quỹ 11% vẫn chỉ ở adj (skeptic rev recheck REFUTED).
