NHIỆM VỤ: cập nhật DD DGC theo skill `due-diligence` HIỆN HÀNH (~/.claude/skills/due-diligence/SKILL.md, bản v4 26/11, user duyệt chạy 29/11 13:22 ICT). Đọc SKILL.md trước, làm đúng thứ tự bước; SKILL_ext.md đọc theo mục khi cần. Đây là cập nhật, KHÔNG làm lại từ đầu: phần ổn định tái dùng + dẫn nguồn.

Thư mục làm việc: mike/agents/Taylor/research/dd_DGC_20261129/ (src/ đã tạo; snapshot vĩ mô macro_snapshot_2026-11-29.md đã có, bước 3 xong).

Nguồn tái dùng:
- Sổ: kb/dd_price_zones.json DGC dd_date 2026-10-30 rev4 (tâm 41849, center_adj 41132, REFUTED_OPEN).
- Rà lại 24/11 + phản biện: agents/Taylor/research/dd_recheck_20261124/DGC/ (REPORT_recheck_DGC.md, skeptic/r1.json — INCONCLUSIVE).
- Mô hình r3b: agents/Taylor/research/dd_redo_20261105/DGC/ ; E17: agents/Taylor/research/dd_adjcenter_20261124/DGC/ ; BCTC trích Q3: agents/Taylor/research/dgc_valuation_20261029_r8/ ; pháp lý: dd_DGC_20261029/inputs/.
- Sector read Bobby (blind) đã có: tra kb/data_registry/market-state/sector_read_*{phot,fertilizer,xut}*; còn dùng được thì tái dùng, ghi ngày. Thấy cần đọc ngành mới thì báo, đừng tự đọc thay Bobby.

Việc trọng tâm (đóng các hạng mục skeptic 24/11 để mở), mỗi cái tìm VĂN BẢN GỐC (website công ty / cơ quan quản lý); không có thì ghi khong_cong_bo + searched:
1. Thời hạn giấy phép + trữ lượng KT25/19B => biên của nhánh mở lại khai trường. Lưu ý "cách B" là quyết định user 08/11: chỉ đổi base khi có dữ liệu Tier A/B mới, và phải nêu rõ cho user.
2. Đối chiếu HTM 9.531 tỷ và note 4 với PDF BCTC HN Q3/2026 gốc.
3. Ngoại trừ kiểm toán tồn kho 950,9 tỷ: BCTC soát xét bán niên 2026 đã gỡ chưa.
4. Capex môi trường bắt buộc sau vụ án (D3: capex tuân thủ = dòng tiền ra trong base, phải có cơ sở).
5. Nhà cung cấp quặng mua ngoài, có phải bên liên quan không.
6. Làm mới quét pháp lý/CBTT/HOSE tới 29/11 (pháp lý chỉ WARNING).

Quy trình: bước 2 -> 5 (định giá MÙ GIÁ qua bin/dd_blind_valuer_run.py; brief cho runner KHÔNG chứa giá/bội số/vốn hoá/kết luận cũ; dd_accounting_reconcile.py --strict; assumptions.json + lint) -> khoá md5 -> 6 (giá DNSE, ADV) -> 7 (bin/dd_skeptic_run.py DD_GENERAL, 2 trục) -> 8 (gộp bậc A/B vào kịch bản, bậc C chỉ độ nhạy; phản biện lại nếu tâm dịch >5% hoặc đổi nhãn, tối đa 1 vòng lại rồi dừng báo) -> 9 (rev mới trong sổ; selfcheck 0 lỗi) -> 10 (báo cáo NĐT PDF+HTML bằng skill dd-investor-report, CHỈ --dry-run, KHÔNG gửi email).

Ngữ cảnh vị thế (chỉ cho phần sau khoá và sizing nội bộ): DGC đang giữ ở ZaloPay, nằm trong excluded_tickers. Không đặt lệnh, không sửa plan/rules.

Git: KHÔNG commit gì ngoài đúng file của mình, luôn kèm pathspec (repo mike đang có phiên khác thao tác index). Post tiến độ ngắn vào topic ở các mốc: khoá giả định, kết quả skeptic, xong.

Kết quả cuối (bus finding + tin ngắn): tâm cũ -> mới và vùng, model_integrity + disclosure_gap_tier, giá/tâm, 6 hạng mục trên đóng được gì, E16, điểm yếu, đường dẫn PDF.
