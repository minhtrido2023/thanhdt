# Brief định giá mù — cập nhật DD (rev mới), mốc dữ liệu 30/09/2026, as-of 29/11/2026

Thư mục: thư mục nghiên cứu DD nêu ở đầu prompt (mọi đường dẫn tương đối dưới đây tính từ đó). Đây là CẬP NHẬT một mô hình đã có, KHÔNG làm lại từ đầu: phần ổn định tái dùng + dẫn nguồn; chỉ đổi phần có dữ kiện bậc A/B mới.

## Đầu vào
- Mô hình gốc (r3b, đã khoá 09/11/2026, gói sạch đã kiểm tái lập trùng số): `calc/base_r3b/` — `model.py` (hằng số BCTC HN Q3/2026), `model_r2.py` (trục dự phòng/Nghi Sơn), `model_r3.py` (nền biên R2, trọng số kịch bản 0,25/0,5/0,25, RONIC = Ke), `model_r3b.py` (nhánh mở lại khai trường w = 0,5, chỉ +500 tỷ lãi gộp 2028, terminal +0 — "cách B", quyết định user 08/11: chỉ đổi khi có dữ liệu bậc A/B mới về giấy phép/trữ lượng, và phải nêu rõ). `common.py` rút gọn chỉ còn hàm r (V1); chạy với `DD_R_ASOF=2026-11-29`.
- 6 hạng mục mở vừa đối chiếu văn bản gốc: `inputs/ITEMS_6_20261129.md` (bảng kết quả + bậc bằng chứng). Chi tiết: `inputs/extract_mining_env_capex.md`, `inputs/extract_suppliers_related.md`, `inputs/legal_scan_20261129.md`.
- BCTC gốc: `src/*.pdf` (ảnh scan, không lớp chữ); ảnh trang đã render: `pages/<tên-file>/pNN.png` (đọc bằng Read). Trích số Q3 đã có: `/home/trido/thanhdt/WorkingClaude/mike/agents/Taylor/research/dgc_valuation_20261029_r8/MIKE_EXTRACT_BCTC_Q3_2026.md` — kiểm lại vài số then chốt trên ảnh (tiền 230,2; HTM 9.531,0; vay 1.391,0; dự phòng phải trả 200; quỹ KTPL 592,8; XDCB Nghi Sơn 1.408,8; VCSH 13.474,6 / CĐKKS 400,7; cổ phiếu 379.779.286).
- Đọc ngành (Bobby, mù): `/home/trido/thanhdt/WorkingClaude/mike/kb/data_registry/market-state/sector_read_phot_pho_20261114.md`, `sector_read_hoa_chat_xut_clo_20261109.md`, `sector_read_fertilizer_dap_20261028.md` (tái dùng, ghi ngày). 5F/moat: tái dùng NARROW · COST/LOCATION (≤12 tháng), 1–2 dòng kiểm nhanh.
- Snapshot vĩ mô: `macro_snapshot_2026-11-29.md` (DISPLAY-ONLY, không đổi giá trị vì một chỉ báo).

## Việc cần làm
1. Tạo `calc/model_r4.py` import gói `base_r3b` (không sửa file gốc), r theo V1 tại as-of 29/11 (`DD_R_ASOF=2026-11-29`; ghi số lãi huy động + ngày quan sát). Control: in lại tâm r3b ở ASOF gốc để chứng minh tái lập.
2. Gộp điều chỉnh bậc A/B (cả hai chiều) vào kịch bản trọng số; bậc C chỉ độ nhạy. Theo `ITEMS_6`:
   - #1 giấy phép/trữ lượng: `khong_cong_bo` ⇒ giữ cách B; số "~5 năm/mỏ" của CTCK = bậc C ⇒ chỉ độ nhạy (vd biến thể mở lại có biên tới hết thời hạn hữu hạn).
   - #3 ngoại trừ tồn kho đã gỡ (bậc A) ⇒ không còn rủi ro điều chỉnh tồn kho từ đó; ghi rõ.
   - #4 dự phòng môi trường: bản chất bậc A ("environmental restoration costs" từ SXKD); xem lại trục dự phòng 100 tỷ/quý (một lần / 4 quý / vĩnh viễn) có cần đổi trọng số theo dữ kiện hai quý liên tiếp không — chỉ đổi nếu có cơ sở ghi rõ. Capex tuân thủ riêng (D3) không có số ⇒ độ nhạy.
   - #5, #2, #6: không đổi số base; pháp lý = WARNING ngoài base.
   - Nghi Sơn trễ (NQ 34, vận hành toàn bộ Q1/2027): base NPV = 0 ở giá sổ sách (V4a); trục vượt dự toán giữ như cũ trừ khi có số mới.
3. `bin/dd_accounting_reconcile.py <reconcile.json> --strict` (A1–A4; `cip_or_npv0_accounted=true` cho Nghi Sơn) — xem `--help`.
4. `assumptions.json` theo `kb/schemas/dd_assumptions_v1.json` + `/usr/bin/python3 bin/dd_assumptions_lint.py assumptions.json`. Mỗi giả định có basis + bậc A/B/C.
5. `REPORT.md` (template đơn ngành `agents/Taylor/research/dd_redo_20261105/DDV/REPORT_r3.md`): tâm kỳ vọng trọng số, P10/P50/P90, cầu nối r3b → r4 (từng bước), r + neo + độ nhạy ±50/±100bp và E15 (Tâm @ Ke 12,3%), dải Ke 12,3–13,4%, bảng điều kiện đổi số HAI chiều (BCTC Q4/2026, kiểm toán 2026, văn bản giấy phép KT25/19B, kết luận điều tra, Nghi Sơn COD), mục 5F, mục "6 hạng mục" (đóng gì/còn mở gì), V6 V_ngắn/V_dài chỉ ghi ở file JSON nội bộ.
6. Khoá: `calc/LOCK_r4_md5.txt` (md5 của model_r4.py, out json, assumptions.json, reconcile.json, REPORT.md) + ghi giờ ICT.

## Cấm
Không đọc/truy vấn thị giá, vốn hoá, bội số giao dịch, khối lượng, sổ `kb/dd_price_zones.json`, hay các báo cáo cũ có so sánh giá (`REPORT_r3*.md`, `SUMMARY*.json`, `compare_*`, `dd_recheck_*`, `dd_adjcenter_*`). Không bịa số; thiếu ⇒ `khong_cong_bo` + searched. Không commit git.
