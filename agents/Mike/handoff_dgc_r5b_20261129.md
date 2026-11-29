# Bàn giao DGC r5b (từ topic 1575677670962765895, user duyệt 29/11 23:31 ICT: "Mở topic mới và làm 1. Theo đề xuất của bạn 2. Cập nhật hướng khắc phục từ bài học này vào skill DD")

## Hiện trạng
- D = mike/agents/Taylor/research/dd_DGC_20261129/. Bản r5: D/rev_r5/{model_r5.py, assumptions_r5.json, model_r5_out.json, REPORT_r5.md, LEDGER_PROPOSAL_DGC_r5.json}; chưa commit. Chạy: source wc_env.sh; cd D; DD_R_ASOF=2026-11-29 /home/trido/thanhdt/wc_venv/bin/python rev_r5/model_r5.py (Mike tái lập byte-identical).
- r5: DT thuần 2027 10.046 (2026E 9.508; KH 2026 10.100; 2025A 11.262; cũ 9.261); tâm sau CK 45.078 (sổ rev5 hiện 40.127), P10-P90 36.960-53.106. Cầu: doanh thu +133, biên +5.066, SG&A -253, Nghi Sơn +5.
- Skeptic r2 (D/skeptic/r2.json, r2_raw.md): CONFIRMED medium, disclosure gap MEDIUM. Người phản biện không chạy lại được mô hình trong bản sao (rc=1) - Mike chạy tại chỗ thì rc=0.

## Việc 1 (làm theo đề xuất đã trình)
a) r5b: bỏ bước +1pp biên 2028 thừa kế từ r7; áp ns_full_own (DGC sở hữu 100% Nghi Sơn); thêm độ nhạy thuế dài hạn 20%. Ước ~44k, CHƯA chạy - ra số nào báo số đó. Giữ r 13,5%, g 3%. Selfcheck: tắt thay đổi tái lập 45.078 và 40.127. Ghi file mới (rev_r5b/), không sửa vòng trước. Giao Taylor (sửa cơ học, sonnet/medium).
b) Kiểm lại (cơ học; nếu số lệch ngoài 3 thay đổi trên thì chạy lại skeptic), rồi ghi sổ định giá theo đúng quy trình skill due-diligence (center_adj E17 nếu áp dụng), selfcheck sổ.
c) Sửa Google Sheet DCF (fileId 1380eTFPJsmZ-rAwzAvODprfaudfMwAmFe1UcebQ6i7U; script mike/agents/Mike/dgc_dcf_sheet_20261129/build_dcf_xlsx.py): theo số mới; giá vốn phải co giãn theo doanh thu (bản cũ giữ giá vốn cố định nên sửa ô doanh thu làm thổi giá trị). Nếu connector không ghi đè được thì tạo sheet mới và nói rõ.
d) Cập nhật báo cáo NĐT (skill dd-investor-report), chỉ dry-run PDF. KHÔNG gửi email nếu user chưa bảo. Bản gửi ngoài không nhắc "đính chính/lỗi đã sửa". Lưu ý investor_report/DGC_DD_investor_report_20261129.md đang có thay đổi chưa commit - xem diff trước khi ghi đè.

## Việc 2 (skill DD: ~/.claude/skills/due-diligence/SKILL.md; xem cả SKILL_ext.md và dd-investor-report; backup .bak_20261129 trước khi sửa; sửa gọn, cho user xem diff trong báo cáo)
Bài học (user bắt được, cả đội + skeptic r1 + chính Mike đều lọt):
1. Doanh thu 2027 kế thừa nguyên từ vòng 29/10, không dựng lại => mỗi vòng cập nhật phải dựng lại theo dòng sản phẩm, neo cơ cấu năm gần nhất + lũy kế năm nay; số kế thừa phải ghi nguồn gốc và kiểm lại.
2. Bảng đối chiếu bắt buộc: năm trước thực / năm nay ước / kế hoạch DN / run-rate quý x4 / dự báo. Dự báo thấp hơn run-rate hoặc kế hoạch phải có lý do định lượng. Mục "khác" đối chiếu với thực đo.
3. Lỗi lớn nhất: giá vốn giữ SỐ TUYỆT ĐỐI trong khi hạ doanh thu => biên gộp ép từ 23,6% đo được xuống 19,5% (~5.000 đ/cp). Cấm; biên gộp ngụ ý từng năm phải in cạnh biên 9T/quý gần nhất, lệch phải có cơ sở độc lập. Độ nhạy doanh thu cũng phải cho giá vốn co giãn.
4. Bước tăng biên thừa kế không cơ sở (+1pp 2028) và biên ngụ ý của dự án mới (Nghi Sơn NPV=0 cần EBIT 42%) phải được nêu/kiểm.
5. Bảng tính xuất cho user: giá vốn là công thức theo doanh thu.
Đưa các mục 2-3 vào checklist bước phản biện của skill. Nếu thấy nên thêm vào brief bin/dd_skeptic_run.py hoặc ~/.claude/agents/fundamental-skeptic.md hay làm cổng bằng code: chỉ ĐỀ XUẤT, chưa sửa.

## Luật
Định giá mù giá; pháp lý chỉ WARNING. git: chỉ add đúng file, commit kèm pathspec (index đang có ~180 file staged của việc khác). Trả lời tiếng Việt, trong topic mới.
