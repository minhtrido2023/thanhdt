# Bàn giao từ topic 1576636771675017388 (đã đóng) — user 30/11 23:26 ICT
Nguyên văn: "Mở topic mới và làm thêm cho mục E. Cập nhật lại phần định giá theo skill update mới nhất lại cho tôi. Topic này đóng lại"

## Việc 1 — mục E in thêm mã đang giữ (user đã đồng ý)
Hiện dòng "Không xét: DGC (đang giữ ZaloPay); ..." chỉ có tên. Thêm giá đóng cửa, tâm, % so tâm (và % so đáy vùng, trạng thái phản biện nếu gọn), kèm cảnh báo cờ/excluded. KHÔNG biến thành ứng viên, không đổi luật loại, không đụng orders. Code: bin/dd_price_zone_watch.py (build_candidates ~dòng 462, "excluded"), bin/discretionary_candidate_funnel.py format_dd_zone_lines, bin/dd_zone_candidates_block.py. Kiểm consumer khác của data/dd_zone_candidates_latest.json (schema dd_zone_candidates/v1: chỉ thêm trường). Selfcheck + dựng lại khối cho 30/11 (cẩn thận state/hysteresis: dùng --no-state hoặc --out-dir tạm), cho user xem khối mới. Mục E chỉ ở báo cáo plan ZaloPay (send_plan_report.sh ~dòng 311).

## Việc 2 — cập nhật định giá theo skill mới nhất (due-diligence V10 + đòn 9; dd-investor-report L22)
Phạm vi tôi hiểu (nói rõ cho user ở tin đầu, user sửa thì theo): các mã đang thấy trong mục E tối 30/11 — ứng viên DRI, HHS, MVC, PVP, SIP, TCH + đang giữ VGS, FPT, NNC (DGC ĐÃ cập nhật rev6, bỏ). KHÔNG phải cả 36 mã trong sổ.
- Luật skill: ≥5 mã ⇒ pilot 1 mã + skeptic xong mới chạy phần còn lại. Đề xuất pilot VGS (chênh tâm lớn nhất, đang giữ cả 2 TK, DD 29/11 chạy trước V10).
- Trước pilot: Bước 0 rà cơ học từng mã (doanh thu kế thừa? giá vốn số tuyệt đối? biên ngụ ý vs lũy kế/quý gần nhất? bước biên không cơ sở?) ⇒ bảng mã nào cần dựng lại, mã nào không áp (ngân hàng...) hoặc đã đạt. Mã đạt thì không làm lại.
- Mù giá, khoá giả định trước, pháp lý chỉ WARNING. Ghi sổ kb/dd_price_zones.json append-only. KHÔNG gửi email. Dispatch sonnet/opus theo skill dispatch-routing, ≥--bg thì ScheduleWakeup.
- PVP: ĐHĐCĐ bất thường 30/11 (kiểm NQ đã công bố chưa). POW không thuộc phạm vi (đang chờ user riêng).

## Bối cảnh
- Skill đã vá: ~/.claude/skills/due-diligence/{SKILL.md,SKILL_ext.md §E15}, dd-investor-report L22; bin/dd_skeptic_run.py commit 46d4b4513; ~/.claude/agents/fundamental-skeptic.md đòn 9 (chưa chạy ca thật nào).
- Bảng đủ 36 mã: data/dd_price_zone/2026-11-30.md. DGC: sổ rev6 tâm 44.166, Sheet 1ZGTbmkgHAiyP_R930VmTUYcgJWrANVr6eYfXlPNTUZE, commit c70fe9260.
- git: chỉ add đúng file, commit kèm pathspec. Trả lời tiếng Việt.
