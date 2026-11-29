# Brief: báo cáo nhà đầu tư FPT (PDF + HTML) — DD cập nhật 29/11/2026

Bạn dựng báo cáo nhà đầu tư cho CTCP FPT (FPT, HOSE) theo skill `dd-investor-report`.
ĐỌC TRƯỚC: `/home/trido/.claude/skills/dd-investor-report/SKILL.md` (luật core L1–L21 — tuân thủ tuyệt đối), rồi `SKILL_ext.md` mục §X2 (khung mục + biểu đồ), §X4 (tiêu đề), §X5 (font/logo/banner), §X7 (bản đồ + ảnh sản phẩm), §X9 (dòng r* + TPCP), §X10 (grep L18), §X12 (sản phẩm + grep kiểm). Mẫu giọng/cấu trúc: `exemplar/SCL_DD_investor_report_20261029.md`. Mẫu kỹ thuật vừa chạy cùng quy trình (tham khảo code dựng PDF/HTML/biểu đồ, KHÔNG lấy số): `/home/trido/thanhdt/WorkingClaude/mike/agents/Taylor/research/dd_DGC_20261129/investor_report/build_report.py`.

Thư mục DD: `/home/trido/thanhdt/WorkingClaude/mike/agents/Taylor/research/dd_FPT_20261129/` (DIR).
Sản phẩm: `DIR/investor_report/{FPT_DD_investor_report_20261129.md,.pdf,.html,figs/,build_report.py,SELFCHECK.md}` + banner tiêu đề (`scripts/make_title_banner.py`). KHÔNG gửi email, KHÔNG chạy send_dd_report_email.py. Không commit git. Không sửa file nào ngoài `DIR/investor_report/` (được tải ảnh/logo vào `DIR/src/`).

## Nguồn số (DUY NHẤT — không tạo số định giá mới)
- `DIR/REPORT_r4b.md` (bản SAU phản biện — ưu tiên: tâm, vùng, E15, r, độ nhạy §3, ba trụ cột §2) + `DIR/REPORT.md` (cầu nối, bảng điều kiện đổi số hai chiều, 5F, hạng mục mở, đối chiếu kế toán; số tâm trong REPORT.md là bản trước, thấp hơn 1,8% — khi trích độ nhạy dùng số REPORT_r4b.md §3).
- `DIR/calc/model_r4b_out.json` (outcomes_vals/wts cho phân phối kết cục/football field), `DIR/post_lock/post_lock_r4b_out.json` (vùng sau CK, định giá ngược), `DIR/post_lock/POST_LOCK.md` + `post_lock_out.json` (giá, ADV, V_mkt peer ICB, sàn bảo vệ).
- `DIR/inputs/ITEMS_FPT_20261129.md`, `extract_q3_commit_ktpl.md`, `extract_agm_esop_dividend.md`, `legal_scan_20261129.md`.
- BCTC/văn bản gốc: `DIR/src/*.pdf`, ảnh trang `DIR/pages/<file>/pNN.png`. Ảnh sản phẩm/hoạt động: BCTN 2025 (tải `https://fpt.com/api/media/BCTN_2025_ad403f779b.pdf` vào `DIR/src/`, render trang cần bằng pymupdf ở `/tmp/pdflib`) — ghi nguồn. Logo: `/home/trido/thanhdt/WorkingClaude/mike/agents/Taylor/research/dd_FPT_20261101/src/fpt-logo.svg` (đã tải từ fpt.com).
- Đọc ngành độc lập: `/home/trido/thanhdt/WorkingClaude/mike/kb/data_registry/market-state/sector_read_cntt_vienthong_giaoduc_vn_20261101.md`.
- Báo cáo NĐT cũ của mã (01/11, chỉ tham khảo bố cục/mô tả doanh nghiệp/bản đồ, KHÔNG lấy số định giá): `/home/trido/thanhdt/WorkingClaude/mike/agents/Taylor/research/dd_FPT_20261101/investor_report/`.

## Số then chốt (đã phản biện, đ/cp)
- Tâm kỳ vọng trọng số: 52.043 trước CK / **51.944 sau CK** (CK 0,19% cho lệnh 5 tỷ, ADV250 558,5 tỷ). Vùng P10–P90 sau CK **40.757 – 62.131** (P50 52.655).
- E15 (ngay dưới dòng tâm ở tóm tắt): "Tâm @ Ke 12,3% (cùng mô hình, chỉ đổi r): 55.085 đ/cp (+5,8% so với tâm base)". Ke 13,4%: 52.278.
- r = 13,5% tại neo lãi huy động 12T hiệu dụng 7,40% (03/11/2026; 29/11 vẫn 7,40%). ±50/±100bp: 53.249 / 54.542 (r giảm), 50.916 / 49.862 (r tăng). Dòng r* + TPCP: `dcf_rate_display.dcf_rate_lines('2026-11-29')` theo §X9.
- Giá 44.600 (DNSE, đóng cửa 27/11/2026, đã qua ngày GDKHQ cổ tức 1.000 đ) ⇒ **TRONG vùng giá trị hợp lý**, giá/tâm 0,859 (thấp hơn tâm 14%); 23,3% trọng số kết cục dưới giá. Tâm và giá cùng cơ sở sau cổ tức. L5: nêu kết luận có đổi không nếu neo giá phiên trước.
- Trụ cột 2 — sàn bảo vệ: tiền ròng sau cổ tức/quỹ/CĐKKS ≈ 4.086 đ/cp + phần FTEL/FRT theo thị giá 27/11 ≈ 16.103 đ/cp ⇒ ~20.189 đ/cp (~45% giá) là tài sản tài chính/niêm yết; cổ tức tiền 2.000 đ/cp năm 2025 (≈4,5% trên giá).
- Trụ cột 3 — tham chiếu thị trường: V_mkt P/E trailing trung vị peer cùng ICB3 (953) = 9,54 × EPS TTM 5.456 = 52.067 đ/cp; ICB4 (9537, 3 mã nhỏ) 37.808 — nói rõ peer nhỏ, thanh khoản thấp ⇒ tham chiếu yếu. Định giá ngược: giá hiện tại tương đương r ≈ 17,5%, HOẶC tăng trưởng lõi 5 năm chỉ ≈ 1,9%/năm, HOẶC lợi nhuận tái đầu tư 5 năm không tạo giá trị (RONIC ≤ Ke).
- Thành phần giá trị lớn: ~31% đặt trên thị giá FTEL (45,66%) và FRT (46,54%); độ nhạy chiết khấu holding 15% phần FTEL: 50.658 (trước CK).

## Trọng tâm nội dung
- **Tiêu đề + subject PHẢI có "cập nhật 29/11/2026"** (L9 + §X4): một câu — vế nổi bật (vd giá thấp hơn tâm ~14%, tăng trưởng 9T vẫn hai chữ số, tiền ròng + cổ phần niêm yết chiếm ~45% giá) + vế rủi ro/chưa trả đủ (giá trị dựa nhiều vào thị giá FTEL/FRT, FTEL do Nhà nước kiểm soát, chi phí quỹ phúc lợi + ESOP, peer tham chiếu yếu). Câu tiêu đề KHÔNG được đọc ra quan hệ nhân quả sai (không nối hai vế bằng "vì/do/nên" khi không có quan hệ nhân quả; dùng dấu chấm phẩy/"nhưng").
- Tóm tắt đầu đủ **3 Trụ cột** (SKILL due-diligence bước 10): (1) tâm + vùng + bảng điều kiện đổi số + dòng E15; (2) sàn bảo vệ; (3) V_mkt cùng ICB3/4 + định giá ngược. KHÔNG đưa %NAV/sizing/khuyến nghị mua.
- Tear sheet trang 1: banner + KPI + vùng giá trị hợp lý + football field/hero + "3 điều cần biết" + "điều gì làm chúng tôi đổi ý" (hai chiều, từ bảng điều kiện đổi số REPORT.md).
- Mục "Thông tin chưa công bố và cách chúng tôi xử lý" (bảng): tỷ lệ trích quỹ khen thưởng phúc lợi theo phạm vi mới, lãi liên kết Q4/2025 điều chỉnh, ESOP sau 2029/2030, chuyển giao vốn Nhà nước tại FTEL, bản chất dự phòng phải trả — mỗi dòng: tình trạng + cách vào mô hình.
- Mục "Điều thị trường có thể chưa tính" cân bằng hai chiều (L19).
- Pháp lý: chỉ WARNING kèm bằng chứng + phạm vi tra cứu.
- L4: TUYỆT ĐỐI không nhắc vị thế, giá vốn, %NAV, tài khoản, tên agent (Taylor/Bobby/Mike/skeptic…) — dùng "nhóm nghiên cứu", "người đọc ngành độc lập", "người phản biện độc lập". L18: không "đính chính", "r4", "r4b", "rev", "vòng", "trước đây", số cũ→mới; phân biệt bản chỉ bằng ngày dữ liệu (30/09/2026; giá 27/11/2026). L1/L11/L12: không QUALIFY/NON/AMBIGUOUS/fear-buy/khuyến nghị mua bán.
- L15: ≥1 bản đồ (trụ sở Hà Nội, các khuôn viên/campus FPT: Hòa Lạc, Đà Nẵng, TP.HCM, Quy Nhơn, Cần Thơ…) bằng `scripts/make_map.py` (`/home/trido/thanhdt/wc_venv/bin/python -I`), toạ độ gần đúng có ghi chú; ≥1 khung 2–4 ảnh hoạt động/sản phẩm từ BCTN có nguồn.
- L16: thân ≤ ~10–12 trang, ≤ ~1.800 từ thân; bảng thay chữ.

## Kiểm trước khi bàn giao (ghi vào SELFCHECK.md kèm output thật)
- 2 grep §X12 (tên nội bộ + nhãn fear-buy) rỗng; grep L18 §X10 rỗng; mọi `<img` trong HTML có alt đóng đúng.
- Render trang 1, trang định giá và 1 trang hình ra PNG (`DIR/investor_report/preview_pNN.png`), tự xem.
- Đối chiếu từng số định giá trong .md với "Số then chốt" ở trên.
Bàn giao: tóm tắt ≤200 từ + đường dẫn .md/.pdf/.html/banner + tiêu đề + subject + số trang PDF + số từ thân.
