# Brief định giá mù — cập nhật DD (rev mới), mốc dữ liệu 30/09/2026 + văn bản tới 29/11/2026

Thư mục: thư mục nghiên cứu DD nêu ở đầu prompt (mọi đường dẫn tương đối tính từ đó). Đây là CẬP NHẬT một mô hình đã khoá (r3, 08/11/2026), KHÔNG làm lại từ đầu: phần ổn định (cấu trúc ngành, 5F, mô hình mảng mỏ + cho thuê + cổ phần chéo giải đồng thời + tiền ròng + XDCB theo sổ) tái dùng + dẫn nguồn; chỉ đổi phần có dữ kiện bậc A/B mới.

## Đầu vào
- Gói mô hình gốc: `calc/base_r3/run_pre.py` (đọc docstring) — API `run(KT, G, DQ4, CASH, NPU, ASOF_R, R_OVR)` chạy mô hình r3 khoá, trả phân phối giá trị/cp TRƯỚC chiết khấu thanh khoản (`pre`: mean/p10/p50/p90, `branch_pre`, mảng `v`,`w` 5.832 kết cục). Control: `run()` ⇒ pre.mean 63.590,97. Mã nguồn gốc ở `calc/base_r3/tree/` — **KHÔNG mở các file trong `tree/`** (có dữ liệu lịch sử ngoài phạm vi pha mù); chỉ dùng qua `run_pre.py`. Không sửa gói.
- Hạng mục cần xử lý: `inputs/ITEMS_20261129.md` (10 dòng, bậc bằng chứng + hướng xử lý). Chi tiết số: `inputs/extract_bctc_2025_q3_2026.md`, `inputs/extract_agm_nq_auction.md`, `inputs/legal_scan_20261129.md`, kiểm code `calc/check_mvc_cap_patch_out.txt`.
- Văn bản gốc: `src/*.pdf` (scan); ảnh trang đã render ở `pages/<tên-file>/pNN.png` (Read). Kiểm lại trên ảnh ít nhất: quỹ KTPL 16.775.907.076 và vị trí số dư quỹ thưởng ban điều hành (B01 Q3/2026), dự phòng 22.373.105.392, tỷ lệ phân phối LN 2026 trong NQ ĐHĐCĐ 17/04/2026, tổng 5.669.128.432 của QĐ 8284.
- Đọc ngành (Bobby, mù): `/home/trido/thanhdt/WorkingClaude/mike/kb/data_registry/market-state/sector_read_da_xay_dung_dnb_20261122.md` và `sector_read_da_xay_dung_nam_bo_20261030.md` (tái dùng, ghi ngày). 5F/moat: tái dùng NARROW · LOCATION (≤12 tháng) + 1–2 dòng kiểm nhanh.
- Snapshot vĩ mô: `macro_snapshot_2026-11-29.md` (DISPLAY-ONLY).

## Việc cần làm
1. `calc/model_r4.py` gọi `run_pre.run(...)`; r theo V1 tại as-of 29/11 (`ASOF_R='2026-11-29'`; ghi lãi huy động + nguồn). In control r3 để chứng minh tái lập.
2. Gộp điều chỉnh bậc A/B (cả hai chiều) vào kịch bản trọng số theo `ITEMS_20261129.md`: #1 trích quỹ k (A, NPU=0 vì LN 9T đã trích trong kỳ; xử lý quỹ thưởng BĐH nếu chưa bị trừ ở tiền ròng), #2 khoảng capex duy trì > khấu hao (B, có dải, tách khỏi capex Tam Lập), #6 phạt thuế (A, CASH), #7 Q4/2026 (B, hai chiều). #3 #4 #5 #8 đóng (ghi rõ). #9 Tam Lập: base NPV=0 sổ sách; vượt dự toán/upside = độ nhạy C. Bậc C chỉ độ nhạy. Không đếm hai lần (stock vs flow). Kết quả: tâm kỳ vọng trọng số, P10/P50/P90 (trước CK thanh khoản), cầu nối r3 → r4 từng bước.
3. `python3 /home/trido/thanhdt/WorkingClaude/mike/bin/dd_accounting_reconcile.py calc/reconcile.json --strict` (A1–A4; A4: 21,92 tr cp, không sự kiện quyền mới; `cip_or_npv0_accounted=true` cho Tam Lập) — xem `--help`.
4. `calc/assumptions.json` theo `/home/trido/thanhdt/WorkingClaude/mike/kb/schemas/dd_assumptions_v1.json` + `/usr/bin/python3 /home/trido/thanhdt/WorkingClaude/mike/bin/dd_assumptions_lint.py calc/assumptions.json` (chạy thêm `--strict` để xem). Mỗi giả định có basis + bậc A/B/C.
5. `REPORT.md`: tâm + P10/P50/P90, cầu nối r3 → r4, r + neo + độ nhạy ±50/±100bp (đ/cp, %), E15 "Tâm @ Ke 12,3% (cùng mô hình, chỉ đổi r): X đ/cp (+Y% so với tâm base)" (dùng `R_OVR=0.123`; độ nhạy ±bp cũng qua `R_OVR`), dải Ke 12,3–13,4%, mục "Hạng mục phản biện 24/11: đóng gì / còn mở gì", mục 5F, Bảng điều kiện đổi số HAI chiều (BCTC Q4/2026, BCTC kiểm toán 2026, NQ ĐHĐCĐ 2027 tỷ lệ trích quỹ + cổ tức, giấy phép/trữ lượng Tam Lập 1 khu II, LCTT 2026 capex vs khấu hao, văn bản truy thu mới), WARNING pháp lý.
6. Khoá: `calc/LOCK_r4_md5.txt` (md5 model_r4.py, out json, assumptions.json, reconcile.json, REPORT.md) + giờ ICT.

## Cấm
Không đọc/truy vấn thị giá, vốn hoá, bội số giao dịch, khối lượng, sổ `kb/dd_price_zones.json`, các báo cáo DD/rà lại cũ (`dd_redo_*`, `dd_recheck_*`, `dd_adjcenter_*`, `dd_NNC_2026103*`), hay file trong `calc/base_r3/tree/`. Không bịa số; thiếu ⇒ `khong_cong_bo` + searched. Không commit git.
