```diff
--- due-diligence/SKILL.md.bak_20261129	2026-11-29 16:32:39.533554591 +0000
+++ due-diligence/SKILL.md	2026-11-29 16:32:53.701855614 +0000
@@ -26,7 +26,7 @@
    - Dựng giá trị nội tại từ nền tảng → chạy kiểm tra đồng nhất kế toán `python3 bin/dd_accounting_reconcile.py <reconcile.json> --strict` (`A1` Clean-Surplus KTPL, `A2` cầu EV-Equity & NCI, `A3` Capex growth CIP vs compliance, `A4` liên tục cổ phiếu qua `ex_date`) → ghi file khoá giả định + md5 → mới sang bước 6. Không truy vấn giá của mã trước khi khoá.
    - Khoá: `assumptions.json` v1 (`kb/schemas/dd_assumptions_v1.json`, đã hỗ trợ `loai_hinh = "holding_sotp"`) + `/usr/bin/python3 bin/dd_assumptions_lint.py <file.json>`, **CẢNH BÁO** (`rc=0`; `DD_ASSUMPTIONS_LINT_ENFORCE_FROM = 9999-12-31` trong `bin/dd_assumptions_lint.py`, chỉ chuyển sang bật `--strict` mặc định sau khi user duyệt riêng Phase 3); DD chưa có file khoá ⇒ khoá bằng file nguồn + `assumptions_md5`.
 6. **Pha SAU KHOÁ**: lúc này mới đọc giá (DNSE, không BQ), vốn hoá, P/E-P/B hiện tại, ADV, và trạng thái Catalyst (`accS`, `hi52`, COD dự án — hiển thị/tham khảo, không đổi tâm); dựng tham chiếu `V_mkt` (`ICB3/4`) + định giá ngược; so giá với vùng; phản ứng giá quanh sự kiện; chiết khấu thanh khoản theo ADV (luật V3). Không sửa giả định đã khoá vì thấy giá; muốn sửa ⇒ khoá lại có lý do (rev mới).
-7. **Phản biện 2 trục — BẮT BUỘC MỌI DD** (user 01/11 11:08): `python3 bin/dd_skeptic_run.py --dir <dir> --report <REPORT.md>` ⇒ `<dir>/skeptic/rN.json` (script ghi verdict, agent không tự ghi; brief tự qua blind lint `--mode skeptic`). `--mode` MẶC ĐỊNH = `DD_GENERAL` (bỏ đọc `calculated_fear_state_backstop.md`, phản biện hai-chiều, mù giá, đòn 8 'thiếu hạng mục', xuất 2 trục **`model_integrity`** `CONFIRMED|REFUTED` vs **`disclosure_gap_tier`** `LOW|MEDIUM|HIGH` + `disclosure_gap_items[]` giữ nguyên tương thích ngược trường `verdict`); `FEAR_BUY` CHỈ khi truyền tường minh `--mode FEAR_BUY`. Trần chi phí mặc định 3 USD/ca (`DD_SKEPTIC_MAX_USD`). Gọi `Agent(subagent_type="fundamental-skeptic")` trực tiếp chỉ khi runner hỏng — không có `rN.json` ⇒ không ghi được CONFIRMED. Phạm vi kiểm: §E4.
+7. **Phản biện 2 trục — BẮT BUỘC MỌI DD** (user 01/11 11:08): `python3 bin/dd_skeptic_run.py --dir <dir> --report <REPORT.md>` ⇒ `<dir>/skeptic/rN.json` (script ghi verdict, agent không tự ghi; brief tự qua blind lint `--mode skeptic`). `--mode` MẶC ĐỊNH = `DD_GENERAL` (bỏ đọc `calculated_fear_state_backstop.md`, phản biện hai-chiều, mù giá, đòn 8 'thiếu hạng mục', xuất 2 trục **`model_integrity`** `CONFIRMED|REFUTED` vs **`disclosure_gap_tier`** `LOW|MEDIUM|HIGH` + `disclosure_gap_items[]` giữ nguyên tương thích ngược trường `verdict`); `FEAR_BUY` CHỈ khi truyền tường minh `--mode FEAR_BUY`. Trần chi phí mặc định 3 USD/ca (`DD_SKEPTIC_MAX_USD`). Gọi `Agent(subagent_type="fundamental-skeptic")` trực tiếp chỉ khi runner hỏng — không có `rN.json` ⇒ không ghi được CONFIRMED. Phạm vi kiểm: §E4. **Checklist bắt buộc của vòng phản biện (V10):** (i) bảng đối chiếu doanh thu 5 cột có đủ, dự báo dưới run-rate/kế hoạch có lý do định lượng, mục "khác" khớp thực đo; (ii) giá vốn co giãn theo doanh thu, biên gộp ngụ ý từng năm đặt cạnh biên 9T/quý gần nhất, độ nhạy doanh thu cũng co giãn giá vốn; (iii) số/bước biên kế thừa và biên ngụ ý của dự án mới đã được nêu và kiểm.
 8. **Áp đính chính & Gộp kịch bản Tier A/B**: áp sửa vào `model.py` + `REPORT.md` (nêu minh bạch ở Phụ lục E nội bộ). Lỗi ở `model_integrity = REFUTED` ⇒ sửa xong mới đóng gói. Mọi hạng mục điều chỉnh có cơ sở dữ liệu Tier A/B (cả 2 chiều, trừ tham số luật V1/V5) gộp thẳng vào kịch bản trọng số `model.py` + `REPORT.md` để cập nhật `zone_low`/`center` ngay trong rev mới (khi đã gộp thẳng, không cần file `adj.json` rời; riêng các ca chuyển tiếp còn `adj.json`, `center_adj_tier_a_up: true` cho Watch dịch đáy hai chiều). Sau khi sửa: TÂM dịch >5% so với tâm của bản skeptic đã đọc, HOẶC đổi lớp `verdict_label` ⇒ PHẢN BIỆN LẠI đầy đủ (B2). Dịch ≤5%, không đổi nhãn ⇒ "xác nhận cơ học" (§E10) — nhãn GIỮ `FIXED_UNVERIFIED`, không tự nâng (CONFIRMED-cơ-học chờ user chốt). Bảng việc: `bin/dd_reconfirm_plan.py`.
 9. **Ghi sổ giá `kb/dd_price_zones.json`** — ngay sau bước 8, tức bản SAU phản biện đã áp đính chính; không đợi báo cáo NĐT/email. Trường + luật sổ: mục "Sổ mức giá" bên dưới.
 10. **Báo cáo nhà đầu tư** (PDF + HTML) bằng skill `dd-investor-report`, chạy `send_dd_report_email.py --dry-run`. KHÔNG gửi thật — TRỪ khi user đã nói "DD <mã> rồi gửi email" trong CÙNG yêu cầu (= lệnh gửi một lần sau skeptic; xem `dd-investor-report` mục Gửi email).
@@ -52,6 +52,11 @@
   - (c) **Bảng điều kiện đổi số bắt buộc**: sự kiện/dữ kiện cụ thể sắp có (BCTC quý, soát xét, NQ ĐHĐCĐ, thuyết minh, ex-date) → hướng + độ lớn → tâm đổi bao nhiêu; có dữ kiện mới thì chạy lại mô hình (rev mới).
   - (d) **CẤM** kết luận kiểu `"thiếu thông tin nên chưa kết luận"` / dừng ở nhãn `INCONCLUSIVE`; nhãn `skeptic_final` GIỮ nguyên nghĩa là trạng thái phản biện, KHÔNG phải quan điểm đầu tư.
   - (e) Chuyển tiếp ca có `adj.json`: tâm điều chỉnh KHÔNG thay tâm base trong sổ/luật `0,85×tâm`/luật 4; Watch `dd_price_zone_watch.py` giữ siết đáy một chiều mặc định (`min(zone_low, zone_low×center_adj/center, center_adj_low)`), chỉ cho phép dịch đáy hai chiều nếu bật cờ Tier-A đã xác minh `center_adj_tier_a_up: true`; HHS hiển thị dải CK `0…+20%` (display-only, không rev).
+- **V10 Dự báo doanh thu và biên gộp** (user 29/11/2026, ca DGC; §E15):
+  - (a) **Mỗi vòng cập nhật dựng lại doanh thu theo dòng sản phẩm**, neo cơ cấu năm gần nhất + lũy kế năm nay. Số kế thừa từ vòng trước phải ghi nguồn gốc (vòng, file) và kiểm lại; không mang nguyên sang.
+  - (b) **Bảng đối chiếu bắt buộc** (REPORT): năm trước thực / năm nay ước / kế hoạch DN / run-rate quý gần nhất ×4 / dự báo. Dự báo thấp hơn run-rate hoặc kế hoạch ⇒ lý do định lượng. Mục "khác" đối chiếu với thực đo.
+  - (c) **CẤM giữ giá vốn theo SỐ TUYỆT ĐỐI khi đổi doanh thu.** In biên gộp ngụ ý từng năm cạnh biên 9T/quý gần nhất; lệch phải có cơ sở độc lập. Độ nhạy doanh thu cũng cho giá vốn co giãn.
+  - (d) Bước tăng/giảm biên kế thừa (vd +1pp năm sau) không có cơ sở ⇒ bỏ. Dự án mới đặt NPV = 0 (V4) phải in biên EBIT/ROIC ngụ ý và kiểm có hợp lý không.
 
 ## Sổ mức giá `kb/dd_price_zones.json` (user 01/11 22:39 + A2/B2/D5 22/11)
 - Append-only; rev cao nhất của `(mã, dd_date)` thắng. Trường cơ bản (đủ §E10) + trích nguyên văn dòng chứa vùng giá (số khớp nguồn) + `assumptions_md5` = md5 file nguồn/khoá; `center_kind` ưu tiên `expected_weighted`.
--- due-diligence/SKILL_ext.md.bak_20261129	2026-11-29 16:32:39.537554676 +0000
+++ due-diligence/SKILL_ext.md	2026-11-29 16:32:53.701855614 +0000
@@ -139,6 +139,12 @@
 9. **Không ghi sổ khi chạy song song** (đua ghi) — chỉ LEDGER_PROPOSAL; áp sổ là việc của Mike trong worktree riêng.
 Sau vòng skeptic CUỐI (vòng 3 của một rev): không CONFIRMED ⇒ DỪNG, báo user; KHÔNG chạy thêm vòng.
 
+## §E15 Ca DGC 29/11/2026 — vì sao có V10 (user bắt được; cả đội, phản biện vòng 1 và Mike đều lọt)
+- Doanh thu 2027 (9.261 tỷ) kế thừa nguyên từ vòng 29/10, thấp hơn run-rate Q3×4 (9.878); dòng "khác" để 1.400 trong khi 9T/2026 ngụ ý ~1.750/năm.
+- Lỗi lớn nhất: giá vốn giữ số tuyệt đối 7.452 khi hạ doanh thu ⇒ biên gộp bị ép còn 19,5% so với 23,56% đo 9T (bỏ dự phòng); riêng biên làm tâm đổi +5.066 đ/cp.
+- Bước +1pp biên 2028 thừa kế không cơ sở; Nghi Sơn NPV = 0 ngụ ý biên EBIT 42% chưa từng được nêu.
+- Evidence: `mike/agents/Taylor/research/dd_DGC_20261129/rev_r5/REPORT_r5.md` §1, §3, §4.
+
 ## §E13 Nguồn
 Kế hoạch: `kb/projects/dd-upgrade-final-action-20261122.md` (B1–B5, D1–D6). Review: `kb/projects/dd-process-review-20261122.md` (F8, F22, P0-5).
 SPEC: `agents/Taylor/research/dd_upgrade_20261122/B5_skill_rewrite/SPEC.md`.
--- dd-investor-report/SKILL.md.bak_20261129	2026-11-29 16:32:39.537554676 +0000
+++ dd-investor-report/SKILL.md	2026-11-29 16:32:53.701855614 +0000
@@ -37,6 +37,7 @@
 - **L18 Bản gửi ra ngoài không nhắc lỗi đã sửa** (user 02/11 18:20): cấm "BẢN ĐÍNH CHÍNH", "thay bản", "kết luận đổi từ…", "trước đây", "đã sửa", bảng số cũ→mới, "[ĐÍNH CHÍNH]", "bản rN", số vòng phản biện. Phân biệt bản chỉ bằng ngày dữ liệu. Phụ lục E chỉ mô tả quy trình trung tính. Mọi giả định định giá (P/E, tỷ suất cổ tức yêu cầu, chiết khấu thiểu số, xác suất kịch bản) dẫn peer/nguồn, chưa có ⇒ "giả định" + độ nhạy. Grep kiểm: §X10.
 - **L19 Định giá mù giá + tầm nhìn** (user 02/11 21:35): người dựng DCF/SOTP/P-E không thấy giá/vốn hoá/P-E của mã trước khi khoá md5; cấm khung "hoà vốn so với giá hiện tại"; peer multiple chỉ đối chiếu. Giá điện/hợp đồng suy từ kinh tế + quy định (Luật Điện lực 61/2024 Đ.52; TT 12/2025: IRR ≤12% toàn đời; khung giá, tiền lệ, chi phí + lợi nhuận tối thiểu, văn bản gốc). Vụ án chưa thấy trong KQKD ⇒ chỉ WARNING + độ nhạy riêng, không vào base; thận trọng quá mức là sai lệch. Dựng mảng chủ lực từ gốc + mục "Điều thị trường có thể chưa tính" cân bằng hai chiều. Chi tiết: §X11.
 - **L20 Dự án mới** (user 03/11 17:06): base NPV = 0 ở giá sổ sách; tiêu đề/kết luận không xây trên "đầu tư mới ⇒ giá trị giảm". Capex tuân thủ (bắt buộc, không tạo doanh thu) = dòng tiền ra (D3 22/11). Khung đủ: due-diligence V4.
+- **L22 Bảng tính xuất cho user** (user 29/11): giá vốn là CÔNG THỨC theo doanh thu (biên là ô giả định), không phải số cứng; sửa thử một ô doanh thu phải làm giá vốn đổi theo. Doanh thu/biên theo due-diligence V10.
 
 ## Quy trình thực thi
 1. Xác nhận đã có REPORT DD + sector read + số đã kiểm + phản biện đã áp (chưa có ⇒ chạy skill `due-diligence`, báo user).
```
