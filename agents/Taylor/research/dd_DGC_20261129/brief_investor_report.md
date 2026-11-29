# Brief: báo cáo nhà đầu tư DGC (PDF + HTML) — DD cập nhật 29/11/2026

Bạn dựng báo cáo nhà đầu tư cho CTCP Tập đoàn Hoá chất Đức Giang (DGC, HOSE) theo skill `dd-investor-report`.
ĐỌC TRƯỚC: `/home/trido/.claude/skills/dd-investor-report/SKILL.md` (luật core L1–L21 — tuân thủ tuyệt đối), rồi `SKILL_ext.md` mục §X2 (khung mục + 10 biểu đồ), §X4 (tiêu đề), §X5 (font/logo/banner), §X7 (bản đồ + ảnh sản phẩm), §X9 (dòng r* + TPCP), §X10 (grep L18), §X12 (sản phẩm + grep kiểm). Mẫu giọng/cấu trúc: `exemplar/SCL_DD_investor_report_20261029.md` (KHÔNG bắt chước nhãn NON/AMBIGUOUS, "vùng giá cần kiểm định", câu xung đột lợi ích, tiêu đề trung tính, độ dài 14 trang). Khuôn code: `templates/build_report_SCL_example.py`.

Thư mục DD: `/home/trido/thanhdt/WorkingClaude/mike/agents/Taylor/research/dd_DGC_20261129/` (gọi là DIR).
Sản phẩm: `DIR/investor_report/{DGC_DD_investor_report_20261129.md,.pdf,.html,figs/,build_report.py,SELFCHECK.md}` + banner tiêu đề (`scripts/make_title_banner.py`). KHÔNG gửi email, KHÔNG chạy send_dd_report_email.py (Taylor tự dry-run). Không commit git. Không sửa file nào ngoài `DIR/investor_report/`.

## Nguồn số (DUY NHẤT — số trong báo cáo phải khớp đúng các file này, không tạo số định giá mới)
- `DIR/REPORT_r4b.md` (bản SAU phản biện — số tâm/vùng/E15/độ nhạy r ưu tiên file này) + `DIR/REPORT.md` §2–§9 (cầu nối, độ nhạy bậc C, bảng điều kiện đổi số, 5F, 6 hạng mục, đối chiếu kế toán; lưu ý các số tâm trong REPORT.md §3–§4 là bản trước đính chính, cao hơn ~0,9% — khi trích độ nhạy dùng số r4b trong REPORT_r4b.md §2; số nào chỉ có ở REPORT.md thì ghi "độ nhạy (ước lượng)" hoặc bỏ).
- `DIR/calc/model_r4b_out.json` (outcomes_vals/wts cho football field/phân phối kết cục; post_lock: giá + vùng sau CK).
- `DIR/post_lock/POST_LOCK.md` + `liq_post_out.json` (giá DNSE 30.000 đóng cửa 27/11/2026 14:45, diện hạn chế giao dịch; ADV; chiết khấu thanh khoản).
- `DIR/inputs/ITEMS_6_20261129.md`, `extract_mining_env_capex.md`, `extract_suppliers_related.md`, `legal_scan_20261129.md` (pháp lý = WARNING có bằng chứng + phạm vi tra cứu).
- BCTC gốc: `DIR/src/*.pdf`, ảnh trang `DIR/pages/<file>/pNN.png`; trích số Q3: `/home/trido/thanhdt/WorkingClaude/mike/agents/Taylor/research/dgc_valuation_20261029_r8/MIKE_EXTRACT_BCTC_Q3_2026.md`. Ảnh sản phẩm/hoạt động: trích từ BCTN 2025 (`DIR/pages/20260625-DGC-CBTT-Bao-cao-thuong-nien-2025-cap-nhat-theo-BCTC-kiem-toan-2025/`) — ghi nguồn. Logo: tải từ ducgiangchem.vn (website chính thức) vào `DIR/src/logo.png` nếu lấy được; không thì huy hiệu chữ mã.
- Đọc ngành độc lập: `/home/trido/thanhdt/WorkingClaude/mike/kb/data_registry/market-state/sector_read_phot_pho_20261114.md`, `sector_read_hoa_chat_xut_clo_20261109.md`, `sector_read_fertilizer_dap_20261028.md`.
- Báo cáo NĐT cũ của mã (29/10, chỉ tham khảo bố cục/mô tả doanh nghiệp, KHÔNG lấy số định giá): `/home/trido/thanhdt/WorkingClaude/mike/agents/Taylor/research/dd_DGC_20261029/investor_report/`.

## Số then chốt (đã phản biện, đ/cp)
- Tâm kỳ vọng trọng số: 40.446 trước CK / **40.127 sau CK** (CK 0,79% cho lệnh 5 tỷ, ADV250 69,3 tỷ). Vùng P10–P90 sau CK **31.923 – 48.003** (P50 39.745).
- E15 (in ngay dưới dòng tâm ở phần tóm tắt): "Tâm @ Ke 12,3% (cùng mô hình, chỉ đổi r): 42.039 đ/cp (+3,9% so với tâm base)". Ke 13,4%: 40.558.
- r = 13,5% tại neo lãi huy động 12T hiệu dụng 7,40% (03/11/2026; tại 29/11 vẫn 7,40%). ±50/±100bp: 41.081 / 41.765 (r giảm), 39.855 / 39.304 (r tăng). Dòng r* + TPCP: chạy `dcf_rate_display.dcf_rate_lines('2026-11-29')` theo §X9.
- Giá 30.000 (DNSE, đóng cửa 27/11/2026) ⇒ **DƯỚI vùng giá trị hợp lý** (thấp hơn P10 6,0%; ~5% trọng số kết cục dưới giá). Nói rõ kết luận có đổi không nếu neo giá phiên trước (L5).
- Trục pháp lý (WARNING, ngoài base): 37.495. Dự phòng môi trường lặp vĩnh viễn chắc chắn: 35.617. Mở lại khai trường có biên tới ~5 năm/mỏ (số liệu CTCK, chưa kiểm chứng): 42.953.
- ~56% giá trị nằm ở tiền ròng/tiền gửi (tiền + tiền gửi có kỳ hạn 9.761,2 tỷ, vay 1.391,0 tỷ tại 30/09/2026, khớp thuyết minh 4 BCTC gốc).

## Trọng tâm nội dung
- Tiêu đề L9: một câu — vế đáng chú ý nhất (vd bảng cân đối tiền ròng lớn / giá dưới vùng) + vế rủi ro chưa trả đủ (vụ án, mỏ KT25 tạm dừng, giấy phép/trữ lượng chưa công bố, dự phòng môi trường).
- Tear sheet trang 1: banner + KPI + vùng giá trị hợp lý + football field/hero + "3 điều cần biết" + "điều gì làm chúng tôi đổi ý" (hai chiều, lấy từ bảng điều kiện đổi số REPORT.md §5).
- Mục "Thông tin chưa công bố và cách chúng tôi xử lý" (bảng): giấy phép/trữ lượng KT25/19B, capex tuân thủ môi trường, độ lặp dự phòng, hậu quả tài chính vụ án, giá bán Nhà máy Cồn — mỗi dòng: tình trạng + cách vào mô hình (kịch bản/độ nhạy).
- Mục "Điều thị trường có thể chưa tính" cân bằng hai chiều (L19).
- Pháp lý (L19/L8): chỉ WARNING kèm bằng chứng + phạm vi tra cứu; vụ án chưa vào base.
- L4: TUYỆT ĐỐI không nhắc vị thế, giá vốn, %NAV, tài khoản (ZaloPay/SpaceX), tên agent (Taylor/Bobby/Mike/skeptic…) — dùng "nhóm nghiên cứu", "người đọc ngành độc lập", "người phản biện độc lập". L18: không "đính chính", "r4b", "rev", "vòng", "trước đây", số cũ→mới; phân biệt bản chỉ bằng ngày dữ liệu (30/09/2026; giá 27/11/2026). L1/L11/L12: không QUALIFY/NON/AMBIGUOUS/fear-buy/khuyến nghị mua bán; không câu xung đột lợi ích.
- L15: ≥1 bản đồ khu vực (Lào Cai: tổ hợp Tằng Loỏng + mỏ apatit; Nghi Sơn, Thanh Hoá; Hà Nội trụ sở) bằng `scripts/make_map.py` (`/home/trido/thanhdt/wc_venv/bin/python -I`), toạ độ có nguồn, ghi "vị trí gần đúng"; ≥1 khung 2–4 ảnh sản phẩm/hoạt động từ BCTN có nguồn.
- L16: thân ≤ ~10–12 trang, ≤ ~1.800 từ thân; bảng thay chữ.

## Kiểm trước khi bàn giao (ghi vào SELFCHECK.md kèm output thật)
- 2 grep §X12 (tên nội bộ + nhãn fear-buy) rỗng; grep L18 §X10 rỗng; mọi `<img` trong HTML có alt đóng đúng.
- Render trang 1, trang định giá và 1 trang hình ra PNG (`DIR/investor_report/preview_pNN.png`), tự xem.
- Đối chiếu từng số định giá trong .md với danh sách "Số then chốt" ở trên.
Bàn giao: tóm tắt ≤200 từ + đường dẫn .md/.pdf/.html/banner + số trang PDF + số từ thân.
