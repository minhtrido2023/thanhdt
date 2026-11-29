NHIỆM VỤ: cập nhật DD VGS theo skill `due-diligence` HIỆN HÀNH (~/.claude/skills/due-diligence/SKILL.md, v4; user duyệt chạy 29/11 14:20 ICT, song song 4 mã VGS/FPT/NNC/SIP). Đọc SKILL.md trước, làm đúng thứ tự bước; SKILL_ext.md đọc theo mục khi cần. Đây là cập nhật, KHÔNG làm lại từ đầu: phần ổn định (5F, cấu trúc ngành, mô hình mảng) tái dùng + dẫn nguồn.

Thư mục làm việc: mike/agents/Taylor/research/dd_VGS_20261129/ (src/ đã tạo; snapshot vĩ mô 29/11 đã có, bước 3 xong). Mẫu tham khảo vừa chạy xong cùng quy trình: agents/Taylor/research/dd_DGC_20261129/.

Nguồn tái dùng:
- Sổ kb/dd_price_zones.json: VGS rev 4, tâm 26526, đáy vùng 19393, REFUTED_OPEN.
- Rà lại 24/11 + phản biện: agents/Taylor/research/dd_recheck_20261124/VGS/ (REPORT_recheck_VGS.md, skeptic/r1.json + r1_raw.md).
- E17: agents/Taylor/research/dd_adjcenter_20261124/VGS/ ; mô hình gốc: agents/Taylor/research/dd_VGS_20261110/
- Sector read Bobby (blind): sector_read_thep_20261031.md (+ mảng khác của VGS: xem DD cũ). Còn dùng được thì tái dùng, ghi ngày; cần đọc ngành mới thì báo, đừng tự đọc thay Bobby.

Việc trọng tâm: đóng các hạng mục phản biện 24/11 để mở (đọc disclosure/missing items + recommended_followups trong r1.json), tìm VĂN BẢN GỐC (BCTC/CBTT công ty mới nhất tới 29/11); không có thì khong_cong_bo + searched. Gộp bậc A/B vào kịch bản (hai chiều), bậc C chỉ độ nhạy.
Sự kiện quyền sau ngày DD cũ: kiểm corporate_action tới 29/11 và đưa tâm/vùng/giá về cùng cơ sở (A4). ZaloPay không giao dịch VGS 24-27/12 chỉ là chi tiết vận hành, không đưa vào báo cáo.

Bài học từ DGC, bắt buộc:
- Quỹ khen thưởng phúc lợi trích hằng năm: khoản trừ = k × giá trị NOPAT không tái đầu tư (cùng chiết khấu, cùng g), KHÔNG nhân (1−k) vào dòng tiền sau tái đầu tư; không đếm hai lần với tồn quỹ.
- Báo cáo phải đủ 3 trụ cột của bước 10, gồm tham chiếu V_mkt cùng ICB3/4 + định giá ngược và sàn bảo vệ (bản DGC thiếu V_mkt).
- Tiêu đề báo cáo và subject có "cập nhật 29/11/2026"; câu tiêu đề đọc không được lẫn quan hệ nhân quả.

Quy trình: bước 2 -> 5 (định giá MÙ GIÁ qua bin/dd_blind_valuer_run.py; brief runner KHÔNG chứa giá/bội số/vốn hoá/kết luận cũ; dd_accounting_reconcile.py --strict; assumptions lint) -> khoá md5 -> 6 (giá DNSE, ADV) -> 7 (bin/dd_skeptic_run.py DD_GENERAL) -> 8 (áp đính chính; phản biện lại nếu tâm dịch >5% hoặc đổi nhãn, tối đa 1 vòng rồi dừng báo) -> 9: VÌ 4 MÃ CHẠY SONG SONG, KHÔNG GHI kb/dd_price_zones.json; chỉ viết agents/Taylor/research/dd_VGS_20261129/LEDGER_PROPOSAL_VGS.json theo §E14 và thử selfcheck trên bản tạm 0 lỗi, Mike ghi sổ tuần tự -> 10 (báo cáo NĐT PDF+HTML bằng skill dd-investor-report, CHỈ --dry-run, KHÔNG gửi email).

Không đặt lệnh, không sửa plan/rules. Git: chỉ commit đúng file của mình, kèm pathspec (4 job + phiên khác đang chạy). Post tiến độ ngắn ở mốc: khoá giả định, kết quả skeptic, xong; ghi rõ mã ở đầu tin.

Kết quả cuối (bus finding dd-VGS-20261129 + tin ngắn): tâm cũ -> mới và vùng, model_integrity + disclosure_gap_tier, giá/tâm, hạng mục mở đóng được gì, E16, điểm yếu, đường dẫn PDF và LEDGER_PROPOSAL.
