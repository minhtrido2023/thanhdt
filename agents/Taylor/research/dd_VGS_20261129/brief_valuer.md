# Brief định giá mù — cập nhật DD (rev mới), mốc dữ liệu 30/09/2026, as-of 29/11/2026

Thư mục: thư mục nghiên cứu DD nêu ở đầu prompt (mọi đường dẫn tương đối dưới đây tính từ đó). Đây là CẬP NHẬT một mô hình đã có, KHÔNG làm lại từ đầu: phần ổn định tái dùng + dẫn nguồn; chỉ đổi phần có dữ kiện bậc A/B mới.

## Doanh nghiệp
Chế biến hạ nguồn thép: ống thép hàn/mạ (công ty mẹ) + tôn cán nguội/mạ (công ty con 99,94%), mua thép cuộn cán nóng làm đầu vào, bán nội địa qua nhà phân phối. Thêm hai khối ngoài lõi: (i) 28,6% một công ty liên kết sản xuất thép xây dựng (không niêm yết, không công bố BCTC); (ii) dự án khu đô thị (giai đoạn 1A hợp tác 50:50 với một tổng thầu xây dựng theo HĐ hợp tác đầu tư, góp theo giá vốn), có hạng mục nhà ở xã hội.

## Đầu vào
- Mô hình gốc r2 (khoá 10/11/2026, đã kiểm tái lập trùng số): `calc/base_r2/model_r2.py` + `calc/base_r2/assumptions_r2.json` — SOTP lưới 18 kết cục = LN lõi (EPV, g = 0, RONIC = Ke, moat NONE) × liên kết (0,7×sổ / EPV bình quân 3 mốc / TTM×5) × dự án đô thị (NPV = 0 theo giá gốc; xấu ×0,7). Chạy `python3 calc/base_r2/model_r2.py` để có control.
- Hàm r (V1): `calc/common.py`; chạy với `DD_R_ASOF=2026-11-29` (ghi số lãi huy động + ngày quan sát).
- Bảng hạng mục mở vừa đối chiếu văn bản gốc: `inputs/ITEMS_VGS_20261129.md` (bậc bằng chứng A/B/C + hướng). Ảnh trang gốc ở `pages/`, PDF ở `src/` và `src_prev/` (scan; đọc ảnh đã render bằng Read; render thêm: `python3 -I tools/render.py <pdf> <trang,..> 1.5`).
- Đọc ngành (mù): `/home/trido/thanhdt/WorkingClaude/mike/kb/data_registry/market-state/sector_read_thep_20261031.md` (tái dùng, ghi ngày 31/10/2026). 5F/moat: tái dùng NONE · SCALE/DISTRIBUTION (lập 10/11/2026, ≤12 tháng), 1–2 dòng kiểm nhanh.
- Snapshot vĩ mô: `macro_snapshot_2026-11-29.md` (DISPLAY-ONLY, không đổi giá trị vì một chỉ báo).

## Việc cần làm
1. Tạo `calc/model_r3.py` dựa trên `base_r2` (không sửa file gốc; có thể import/copy hàm). Control: in lại tâm r2 (số `center` do `model_r2.py` in ra ở r 13,5%) để chứng minh tái lập.
2. Gộp điều chỉnh bậc A/B (cả hai chiều) vào kịch bản trọng số; bậc C chỉ độ nhạy. Theo `ITEMS_VGS_20261129.md`:
   - #1 Quỹ KTPL (bậc A): (a) TỒN quỹ KTPL 36,105 tỷ (nợ phải trả mã 323, 30/09/2026) + phần trích 2025 chưa hạch toán 2,20 tỷ ⇒ trừ vào cầu nối tiền ròng (khoản nợ đã phát sinh). (b) LUỒNG trích hằng năm: khoản trừ = k × giá trị NOPAT KHÔNG tái đầu tư của khối lõi (cùng chiết khấu, cùng g; với g = 0 là k × EPV lõi); KHÔNG nhân (1−k) vào dòng tiền sau tái đầu tư; không đếm hai lần với tồn quỹ (tồn = quá khứ, luồng = tương lai). k cơ sở = tỷ lệ thực trích 2025 trên LN lõi (theo ITEMS #1, kèm cách tính); trần nghị quyết 2026 (KT+PL ≤ 10% LNST) chỉ là độ nhạy. Cơ sở trích KHÔNG gồm lợi nhuận thu từ liên kết (tờ trình 02/2026) ⇒ không áp k lên khối liên kết.
   - #2 Capex duy trì (bậc A): sổ TSCĐ cho thấy tăng nguyên giá ~4–5 tỷ/năm < khấu hao ~12 ⇒ giữ base capex duy trì = khấu hao (không thưởng chiều lên vì tài sản đã khấu hao ~82%); độ nhạy bậc C: capex duy trì 1,5× và 2× khấu hao.
   - #3 Dự án đô thị (A/B/C): base giữ NPV = 0 theo giá gốc (V4a; phần vốn ròng = XDCB − phần góp đối tác). Văn bản ĐHĐCĐ 04/2026 (gia hạn GĐ1+GĐ2, chưa xác định giá đất cụ thể 21,44 ha, NOXH chờ điều chỉnh 1/500, tổng mức NOXH sẽ tăng) là dữ kiện bậc A về độ trễ/rủi ro ⇒ xem lại trọng số kịch bản xấu (đang 0,3) — chỉ đổi nếu ghi rõ cơ sở; trần LN NOXH (bậc B) chỉ áp phần NOXH. Nghĩa vụ tiền đất bổ sung + tổng mức đầu tư còn lại: `khong_cong_bo` ⇒ độ nhạy bậc C (nêu giả định).
   - #4 capex môi trường: `khong_cong_bo` ⇒ độ nhạy C (D3: nếu có số sẽ là CASH_OUTFLOW trong base).
   - #6 SG&A 1,5% vs TTM 1,62% vs FY25 1,28%: hai chiều; giữ hoặc đổi kèm cơ sở; báo độ nhạy.
   - #7 Hiển thị độ nhạy chiết khấu holding 20%/30% lên (liên kết + dự án) phải lấy giá trị có trọng số TRỰC TIẾP từ mô hình.
   - Các trục cũ giữ nguyên (liên kết 3 kịch bản, lõi 3 kịch bản) trừ khi có dữ kiện A/B mới.
3. `python3 /home/trido/thanhdt/WorkingClaude/mike/bin/dd_accounting_reconcile.py calc/reconcile.json --strict` (A1 KTPL clean-surplus, A2 cầu EV–Equity & NCI (CĐKKS 0,179 tỷ), A3 `cip_or_npv0_accounted=true` cho dự án đô thị, A4 số cổ phiếu 61.524.155 liên tục, không có ex_date mới) — xem `--help`; mẫu định dạng: `templates/reconcile_example.json` (DN khác, chỉ lấy định dạng).
4. `calc/assumptions.json` theo `/home/trido/thanhdt/WorkingClaude/mike/kb/schemas/dd_assumptions_v1.json` (mẫu: `templates/assumptions_example.json` (DN khác, chỉ lấy định dạng)) + `/usr/bin/python3 /home/trido/thanhdt/WorkingClaude/mike/bin/dd_assumptions_lint.py calc/assumptions.json`. Mỗi giả định có basis + bậc A/B/C.
5. `REPORT.md` (tiếng Việt, template nhiều mảng `/home/trido/thanhdt/WorkingClaude/mike/agents/Taylor/research/dd_redo_20261105/FPT/REPORT_r3.md` chỉ lấy CẤU TRÚC): tâm kỳ vọng trọng số, P10/P50/P90, cầu nối r2 → r3 (từng bước, đ/cp), r + neo + độ nhạy ±50/±100bp (β 1 và 0,5) và E15 (Tâm @ Ke 12,3%), dải Ke 12,3–13,4%, bảng chia khối SOTP (đ/cp), bảng điều kiện đổi số HAI chiều (BCTC Q4/2026 + lãi liên kết, kiểm toán 2026, quyết định giá đất/gia hạn dự án, mở bán NOXH, nghị quyết phân phối LN 2026, lãi huy động), mục 5F, mục "Hạng mục mở: đóng gì / còn mở gì", sàn bảo vệ (cổ tức tiền mặt lịch sử; giá trị sổ sách/tài sản ròng), cảnh báo quản trị/pháp lý (chỉ WARNING). V6 V_ngắn/V_dài chỉ ghi ở file JSON nội bộ.
6. Khoá: `calc/LOCK_r3_md5.txt` (md5 của model_r3.py, out json, assumptions.json, reconcile.json, REPORT.md) + ghi giờ ICT.

## Cấm
Không đọc/truy vấn thị giá, vốn hoá, bội số giao dịch, khối lượng, sổ `kb/dd_price_zones.json`, hay các báo cáo cũ có so sánh giá (`REPORT*.md` của các thư mục DD cũ, `SUMMARY*.json`, `compare_*`, `dd_recheck_*`, `dd_adjcenter_*`, `investor_report/`). Không bịa số; thiếu ⇒ `khong_cong_bo` + searched. Không commit git.
