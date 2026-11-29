# Brief — báo cáo NĐT VGS cập nhật 29/11/2026 (dry-run, KHÔNG gửi email)

Bạn dựng báo cáo nhà đầu tư cho VGS theo skill `dd-investor-report`. ĐỌC TRƯỚC: `~/.claude/skills/dd-investor-report/SKILL.md` (core, luật L1–L21), mục §X2, §X4, §X5, §X7, §X9, §X10, §X12 trong `SKILL_ext.md` cùng thư mục. Báo cáo KHÔNG tạo nghiên cứu mới — mọi số lấy từ các file dưới.

Gốc: `/home/trido/thanhdt/WorkingClaude/mike/agents/Taylor/research/` (viết tắt R).

## Nguồn số (đã phản biện + đính chính; chỉ dùng các file này)
- R/dd_VGS_20261129/REPORT_r3c.md — định giá mù giá bản cuối (tâm trước CK 27.474; bảng SOTP §3; r & độ nhạy §4; độ nhạy hạng mục §5; giả định §6; điều kiện đổi số hai chiều §7; sàn §8; moat §9; WARNING §11).
- R/dd_VGS_20261129/post_lock/POST_LOCK_r3c.md + post_lock_out_r3c.json — giá 18.700 (DNSE đóng cửa 27/11/2026), ADV, tâm SAU CK 27.206, P10 20.623 / P50 29.259 / P90 35.126, nhãn DƯỚI vùng, định giá ngược (r ngầm 26,2%; giá trả 38% giá trị liên kết+dự án), V_mkt ICB4/ICB3 thép, sàn. POST_LOCK.md (r3) chỉ dùng cho nguồn giá/ADV/peer, KHÔNG dùng số tâm/nhãn r3 cũ.
- R/dd_VGS_20261129/skeptic/r1.json, r2.json — chỉ để biết điểm yếu đã nêu; KHÔNG nhắc số vòng/đính chính (L18).
- R/dd_VGS_20261129/calc/model_out_r3c.json — phân phối 18 kết cục (cho biểu đồ), số khối.
- Mẫu cùng quy trình vừa làm: R/dd_DGC_20261129/investor_report/ (build_report.py, .md, SELFCHECK.md) — copy khuôn code/PDF/HTML từ đây.
- Báo cáo VGS cũ 10/11: R/dd_VGS_20261110/investor_report/ (md + build_report.py) — tái dùng phần mô tả DN/ngành/mảng, hình nếu số không đổi; MỌI số định giá phải thay theo r3c.
- Đọc ngành thép (người đọc ngành độc lập, 31/10/2026): /home/trido/thanhdt/WorkingClaude/mike/kb/data_registry/market-state/sector_read_thep_20261031.md — ghi ngày.
- Văn bản gốc công ty: R/dd_VGS_20261129/src/ và src_prev/ (BCTC Q3/2026 HN, BCTN, tài liệu ĐHĐCĐ 2026), ảnh trang đã render ở pages/. Logo: tìm trong src/, src_prev/, dd_VGS_20261110 (nếu không có thì huy hiệu chữ "VGS"; không bịa).
- Lãi suất hiển thị: `dcf_rate_display.dcf_rate_lines('2026-11-29')` (L14, §X9); neo lãi huy động 12T 7,40% (CCTG 12T, hiệu lực 02/11/2026).

## Bắt buộc
1. Tiêu đề (L9) có cụm "cập nhật 29/11/2026"; dạng `# VGS — CTCP Ống thép Việt-Đức VG PIPE (cập nhật 29/11/2026): <vế tốt>, nhưng <vế rủi ro/giá>`. Câu tiêu đề KHÔNG được đọc ra quan hệ nhân quả giả (không "vì X nên giá Y"). Ý chính gợi ý: giá 18.700 thấp hơn cận dưới vùng giá trị hợp lý (P10 20.623) — nhưng ~một nửa giá trị nằm ở công ty liên kết 28,6% không công bố BCTC và dự án đô thị chưa chín, cùng phải thu 481 tỷ tập trung 2 khách hàng. Subject email cùng tinh thần, có "cập nhật 29/11/2026".
2. Đủ 3 trụ cột (due-diligence bước 10): (i) giá trị hợp lý bottom-up (SOTP + 3 kịch bản có xác suất, trước/sau CK thanh khoản); (ii) **tham chiếu V_mkt cùng ICB3/ICB4** (bảng P/B, P/E chuẩn hoá, P/E TTM từ POST_LOCK_r3c; display-only, nói rõ mẫu peer nhỏ và khác mô hình) + **định giá ngược** (r ngầm 26,2%; giá trả bao nhiêu cho liên kết+dự án; LN lõi hàm ý 168 tỷ nếu hai khối = 0); (iii) **sàn bảo vệ** (sổ 23.297; sổ sau cắt 30% liên kết+dự án 19.456; cổ tức không đều).
3. Quỹ khen thưởng phúc lợi: mô tả đúng như mô hình — trừ tồn quỹ (38,3 tỷ) + dòng trích hằng năm = k (1,27%) × giá trị NOPAT lõi (cùng chiết khấu, g = 0); không nhân (1−k), không đếm hai lần.
4. Bậc C (phải thu, nghĩa vụ tiền đất bổ sung, capex môi trường, chênh lãi âm, capex duy trì) CHỈ ở bảng độ nhạy, không vào tâm; nói rõ "không công bố" khi thiếu dữ liệu.
5. L4/L11/L12/L18: không tên agent/tài khoản/vị thế/%NAV, không nhãn QUALIFY/NON/fear-buy, không "mua/bán", không nhắc đính chính/vòng phản biện/bản cũ/số cũ→mới (KHÔNG so với báo cáo 10/11). Không đưa E16, V8, "MONG MANH" hay chi tiết vận hành giao dịch.
6. L10/L15/L16: banner trang 1 (make_title_banner.py), hero/football field, ≥1 bản đồ khu vực (make_map.py, wc_venv python -I; nhà máy Bình Xuyên/Vĩnh Phúc + dự án Xuân Lãng; "vị trí gần đúng", toạ độ có nguồn), ≥1 khung ảnh sản phẩm/hoạt động công ty công bố (từ BCTN/tài liệu ĐHĐCĐ, ghi nguồn) hoặc sơ đồ "minh họa". Thân ≤ ~10–12 trang, ≤ ~1.800 từ.
7. Giá L5: giá neo = đóng cửa 27/11/2026 18.700 (DNSE); 29/11 là Chủ nhật — nói rõ.

## Sản phẩm
R/dd_VGS_20261129/investor_report/{VGS_DD_investor_report_20261129.md,.pdf,.html, figs/, build_report.py, SELFCHECK.md, title_banner.png}. PDF bằng pymupdf.Story như DGC.
Rồi chạy dry-run: `python3 -I ~/.claude/skills/dd-investor-report/scripts/send_dd_report_email.py <md> --pdf <pdf> --banner <banner> --subject "..." --dry-run --html-out R/dd_VGS_20261129/investor_report/VGS_email_dryrun.html` — phải qua lint. KHÔNG bỏ --dry-run, KHÔNG gửi email.
SELFCHECK.md: 2 grep §X12 (tên nội bộ + nhãn fear-buy) rỗng, grep L18 rỗng, đối chiếu từng số trang 1 với REPORT_r3c/POST_LOCK_r3c, render PNG trang 1 + trang định giá (preview_p*.png) và tự xem.
KHÔNG sửa file nào ngoài investor_report/; KHÔNG commit; KHÔNG ghi bus.

## Trả về
Đường dẫn PDF/HTML/MD, tiêu đề + subject, số trang, số từ thân, exit code dry-run + đuôi log, kết quả các grep (lệnh + output), mọi số bạn không tìm được nguồn.
