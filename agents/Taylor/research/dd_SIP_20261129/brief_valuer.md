# Brief định giá mù — cập nhật DD (rev mới), mốc dữ liệu 30/09/2026, as-of 29/11/2026

Thư mục: thư mục nghiên cứu DD nêu ở đầu prompt (mọi đường dẫn tương đối dưới đây tính từ đó). Đây là CẬP NHẬT một mô hình đã có, KHÔNG làm lại từ đầu: phần ổn định tái dùng + dẫn nguồn; chỉ đổi phần có dữ kiện bậc A/B mới.

## Doanh nghiệp (mô tả)
Chủ đầu tư hạ tầng khu công nghiệp miền Nam (5 KCN ~3.205 ha; 937,1 ha chưa cho thuê tại 31/12/2025, 72% ở một KCN vệ tinh Tây Ninh) + bán lẻ điện nước và dịch vụ tiện ích trong KCN. Tiền thuê đất thu trước cả thời hạn, ghi nhận phân bổ (doanh thu chưa thực hiện ~15,1 nghìn tỷ). Bảng cân đối có tiền gửi lớn, cho công ty chứng khoán vay ~4,2 nghìn tỷ và trái phiếu doanh nghiệp ~1,8 nghìn tỷ, vay ngân hàng ~5,5 nghìn tỷ.

## Đầu vào
- Mô hình gốc r3 (khoá 09/11/2026), gói KHÔNG GIÁ đã kiểm tái lập: `calc/base_r3/model_core.py` (hằng số BCTC HN Q3/2026, hàm `value()`, trục `AX`, `run()`), `calc/base_r3/assumptions_r3_blind.json` (cơ sở từng giả định), `calc/base_r3/wpct.py`. Chạy `python3 calc/base_r3/model_core.py` ⇒ in CONTROL và assert tái lập. KHÔNG sửa các file này; mô hình mới import chúng.
- Số BCTC đã trích (Q3/2026 HN + riêng, FY2025 kiểm toán): `inputs/notes_read_q3_2026.md`.
- **Hạng mục mở vừa đối chiếu văn bản gốc (bảng chính của lần cập nhật này): `inputs/ITEMS_OPEN_20261129.md`** — 12 hạng mục, mỗi mục có nguồn trang + bậc A/B/C + gợi ý xử lý. Ảnh trang BCTC 6T/2026 soát xét: `pages/h1/sNN.png` (4 trang/ảnh), NQ cổ tức: `pages/div1104/`.
- 5F/moat (07/11/2026, <12 tháng ⇒ tái dùng + 1–2 dòng kiểm nhanh): `inputs/5F_reuse_20261107.md` — NARROW · LOCATION/REGULATORY, không bền ⇒ RONIC = Ke ở lõi (đã có trong r3).
- Đọc ngành (Bobby, mù, 01/11/2026 — tái dùng, ghi ngày): `/home/trido/thanhdt/WorkingClaude/mike/kb/data_registry/market-state/sector_read_kcn_cho_thue_dat_20261101.md`.
- Snapshot vĩ mô: `macro_snapshot_2026-11-29.md` (DISPLAY-ONLY; không đổi giá trị vì một chỉ báo).
- r (V1): `sys.path.insert(0, "/home/trido/thanhdt/WorkingClaude"); from deposit_rate_vn import effective_deposit_rate` — r = 13,5% + 1,0 × (lãi huy động 12T hiệu dụng 2026-11-29 − neo 2026-11-03). Ghi số lãi + ngày quan sát.

## Việc cần làm
1. `calc/model_r4.py` import `calc/base_r3/model_core.py`. Control: in lại `center_pre` r3 tại r = 13,5% (assert tái lập).
2. Gộp điều chỉnh bậc A/B (CẢ HAI chiều) theo `ITEMS_OPEN_20261129.md` vào trục/kịch bản trọng số; bậc C chỉ độ nhạy. Cầu nối r3 → r4 từng bước (mỗi bước một hạng mục, Δ đ/cp). Tối thiểu:
   - #8 Quỹ KTPL: tỉ lệ 7,37% thay 9,04% (lệch cơ sở) và đổi phương pháp ở lõi vận hành: khoản trừ = k × NOPAT/(r − g) (giá trị NOPAT KHÔNG tái đầu tư, cùng r và g của lõi), KHÔNG nhân (1−k) vào dòng tiền sau tái đầu tư; không đếm hai lần với tồn quỹ 638,8. Nhánh đất và LN phân bổ DT chưa thực hiện là dòng hữu hạn ⇒ giữ cách trừ hiện hành. Ghi rõ biến thể "không trừ dòng trích" để đối chiếu.
   - #1 G16: trừ PV cam kết thuê vượt mức chi phí thuê đang chạy trong lõi (bậc A, nhỏ); độ nhạy cách rải phần "trên 5 năm".
   - #2 VAT − DTL, #3 NCI, #4 ha cho thuê 9T26, #12 GPM: gộp vào base/trục với cơ sở ghi rõ (tiền lệ trọng số nêu trong ITEMS chỉ là tham khảo; tự chọn và giải thích, không đếm hai lần).
   - #5 12 tỷ/ha: làm phép kiểm chéo với dữ kiện bậc B (giá gộp vùng, biên mảng đất), ghi kết luận "trong / ngoài dải ×0,75–×1,25"; chỉ đổi trục nếu kiểm chéo cho cơ sở rõ.
   - #6, #7: không đổi base; WARNING ngoài base (tạm ứng 635,5 tỷ là phải thu BÊN LIÊN QUAN).
   - #9 A4: tâm/P10/P50/P90 báo ở cơ sở SAU quyền (trừ 4.500 đ/cp cổ tức tiền ĐKCC 20/11/2026, GDKHQ 19/11/2026); in kèm số trước quyền.
3. `python3 /home/trido/thanhdt/WorkingClaude/mike/bin/dd_accounting_reconcile.py calc/reconcile.json --strict` (A1 cầu VCSH mẹ 9T: đầu kỳ, LNST mẹ 1.078,0, cổ tức 968,5, KTPL 97,5; A2 cầu EV–Equity + NCI; A3 dự án `cip_or_npv0_accounted=true`; A4 số CP + sự kiện cổ tức tiền 19/11 — cổ tức tiền không đổi số CP). Xem `--help` và mẫu cấu trúc `calc/reconcile_example_other.json` (mã khác, chỉ tham khảo khoá JSON).
4. `calc/assumptions.json` theo `/home/trido/thanhdt/WorkingClaude/mike/kb/schemas/dd_assumptions_v1.json` + `/usr/bin/python3 /home/trido/thanhdt/WorkingClaude/mike/bin/dd_assumptions_lint.py calc/assumptions.json`. Mỗi giả định có basis + bậc A/B/C + nguồn trang.
5. `REPORT.md` (template `/home/trido/thanhdt/WorkingClaude/mike/agents/Taylor/research/dd_redo_20261105/DDV/REPORT_r3.md`): tâm kỳ vọng trọng số + P10/P50/P90 + min/max (trước chiết khấu thanh khoản — bước sau mới có), cầu nối r3 → r4, r + neo + độ nhạy ±50/±100bp, dải Ke 12,3–13,4% và dòng E15 "Tâm @ Ke 12,3% (cùng mô hình, chỉ đổi r): X đ/cp (+Y% so với tâm base)", bảng điều kiện đổi số HAI chiều (BCTC Q4/2026 và kiểm toán 2026, thuyết minh số ha cho thuê, danh tính bên vay, nội dung lấy ý kiến cổ đông 12/2026, giá thuê vùng), mục 5F (tái dùng + kiểm nhanh), mục "Hạng mục mở: đóng gì / còn mở gì", phần "Sàn bảo vệ" (tài sản tài chính ròng mẹ + cổ tức tiền đã công bố, từ CĐKT — không dùng thị giá), V6 (V_ngắn/V_dài) chỉ trong file JSON nội bộ.
6. Khoá: `calc/LOCK_r4_md5.txt` (md5 model_r4.py, output json, assumptions.json, reconcile.json, REPORT.md) + giờ ICT.

## Cấm
Không đọc/truy vấn thị giá, vốn hoá, bội số giao dịch, khối lượng/thanh khoản, sổ `kb/dd_price_zones.json`, hay các báo cáo cũ có so sánh giá (`REPORT*.md` ngoài template, `SUMMARY*.json`, `ADDENDUM*`, `dd_recheck_*`, `dd_adjcenter_*`, `investor_report/`, `*_out.json`/`*_out.txt` cũ). Không bịa số; thiếu ⇒ `khong_cong_bo` + searched. Không commit git.
