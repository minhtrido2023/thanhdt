# Brief: báo cáo nhà đầu tư NNC (PDF + HTML) — DD cập nhật 29/11/2026

Bạn dựng báo cáo nhà đầu tư cho CTCP Đá Núi Nhỏ (NNC, HOSE) theo skill `dd-investor-report`.
ĐỌC TRƯỚC: `/home/trido/.claude/skills/dd-investor-report/SKILL.md` (luật core L1–L21 — tuân thủ tuyệt đối), rồi `SKILL_ext.md` mục §X2 (khung mục + 10 biểu đồ), §X4 (tiêu đề), §X5 (font/logo/banner), §X7 (bản đồ + ảnh sản phẩm), §X9 (dòng r* + TPCP), §X10 (grep L18), §X12 (sản phẩm + grep kiểm). Mẫu giọng/cấu trúc: `exemplar/SCL_DD_investor_report_20261029.md` (KHÔNG bắt chước nhãn NON/AMBIGUOUS, "vùng giá cần kiểm định", câu xung đột lợi ích, tiêu đề trung tính, độ dài 14 trang). Khuôn code gần nhất, CÙNG QUY TRÌNH HÔM NAY: `/home/trido/thanhdt/WorkingClaude/mike/agents/Taylor/research/dd_DGC_20261129/investor_report/build_report.py` (+ `templates/build_report_SCL_example.py`).

Thư mục DD: `/home/trido/thanhdt/WorkingClaude/mike/agents/Taylor/research/dd_NNC_20261129/` (gọi là DIR).
Sản phẩm: `DIR/investor_report/{NNC_DD_investor_report_20261129.md,.pdf,.html,figs/,build_report.py,SELFCHECK.md}` + banner tiêu đề (`scripts/make_title_banner.py`). KHÔNG gửi email, KHÔNG chạy send_dd_report_email.py. Không commit git. Không sửa file nào ngoài `DIR/investor_report/`.

## Nguồn số (DUY NHẤT — không tạo số định giá mới)
- `DIR/REPORT_r4b.md` (bản SAU phản biện — số tâm/vùng/E15/độ nhạy r/3 trụ cột ưu tiên file này) + `DIR/REPORT.md` §3–§9 (xử lý hạng mục, r, 5F, bảng điều kiện đổi số HAI chiều §7, nguồn, WARNING pháp lý §9). Số tâm trong REPORT.md là bản trước phản biện (thấp hơn ~2,2%) — KHÔNG trích; độ nhạy lấy từ `DIR/calc/model_r4b_out.json` key `sens.*`.
- `DIR/calc/model_r4b_out.json` (base_pre, post_ck_5bn_adv250, sens) + `DIR/calc/model_r4b.py` (phân phối kết cục cho football field/histogram: chạy lại đọc outcomes nếu cần, không đổi giả định).
- `DIR/post_lock/POST_LOCK.md` (giá, ADV, định giá ngược theo nhánh ngành; LƯU Ý bảng tâm trong đó là r4 — dùng số r4b), `liq_post_out.json`, `vmkt_out.json` (trụ cột V_mkt cùng ICB4/ICB3 — BẮT BUỘC có trong báo cáo, kèm câu "chỉ đối chiếu").
- `DIR/inputs/ITEMS_20261129.md`, `extract_agm_nq_auction.md`, `extract_bctc_2025_q3_2026.md`, `legal_scan_20261129.md` (pháp lý = WARNING có bằng chứng + phạm vi tra cứu; QĐ 8284 xử phạt thuế 20/11/2026 là SỰ KIỆN đã vào base).
- BCTC/CBTT gốc: `DIR/src/*.pdf`, ảnh trang `DIR/pages/<file>/pNN.png`. Ảnh sản phẩm/hoạt động: trích từ BCTN 2025 (`DIR/src/20260324_AR2025_EN.pdf`) — ghi nguồn. Logo: lấy từ nuinho.vn (website chính thức) vào `DIR/src/logo.png` nếu được; không thì huy hiệu chữ mã.
- Đọc ngành độc lập: `/home/trido/thanhdt/WorkingClaude/mike/kb/data_registry/market-state/sector_read_da_xay_dung_dnb_20261122.md` và `sector_read_da_xay_dung_nam_bo_20261030.md`.
- Báo cáo NĐT cũ của mã (03/11, CHỈ tham khảo bố cục/mô tả doanh nghiệp/bản đồ, KHÔNG lấy số): `/home/trido/thanhdt/WorkingClaude/mike/agents/Taylor/research/dd_NNC_20261030/investor_report_v3/`.

## Số then chốt (đã phản biện, đ/cp)
- Tâm kỳ vọng trọng số: 57.525 trước CK / **55.394 sau CK** (CK thanh khoản 3,70% cho lệnh 5 tỷ, ADV250 2,02 tỷ). Vùng P10–P90 sau CK **28.029 – 86.442** (P50 53.454). Trước CK: 29.107 / 55.510 / 89.767.
- E15 (in ngay dưới dòng tâm ở phần tóm tắt): "Tâm @ Ke 12,3% (cùng mô hình, chỉ đổi r): 59.783 đ/cp trước CK (+3,9% so với tâm base)". Ke 13,4%: 57.703.
- r = 13,5% tại neo lãi huy động 12T hiệu dụng 7,40% (03/11/2026; tại 29/11 vẫn 7,40%). ±50bp: 58.435 (r giảm) / 56.655 (r tăng); ±100bp: 59.389 / 55.823 (trước CK). Dòng r* + TPCP: `dcf_rate_display.dcf_rate_lines('2026-11-29')` theo §X9.
- Giá 44.750 (DNSE, đóng cửa 27/11/2026; không cảnh báo/hạn chế) ⇒ **TRONG vùng giá trị hợp lý**, thấp hơn tâm 19,2%; 31,3% trọng số kết cục dưới giá. Nói rõ kết luận có đổi không khi neo giá phiên trước (L5).
- Định giá ngược: giá thấp hơn cả nhánh "biên về trung bình chu kỳ từ 2028" (48.227 trước CK) ⇒ thị trường đang định giá kịch bản chu kỳ đi xuống cộng thêm một bất lợi (capex/Tam Lập). Nhánh "thiếu hụt cấu trúc kéo dài": 78.257; nhánh "giới hạn hành chính": 52.738.
- Sàn bảo vệ: tiền ròng sau nghĩa vụ 256,2 tỷ ≈ 11.690 đ/cp (tiền 25,47 + tiền gửi 322,44 − vay 74,89 − quỹ khen thưởng phúc lợi 16,78; 30/09/2026); cổ tức tiền 2025 1.000 đ/cp (chi 15/09/2026). Cơ sở 21,92 triệu cp (cổ tức cổ phiếu 50% + ESOP KHÔNG được ĐHĐCĐ 2026 thông qua).
- V_mkt (chỉ đối chiếu): ICB4 2353 (n=9) P/E trung vị 9,26 × EPS chuẩn hoá 5.245 = 48.551; P/B 1,37 × BVPS 29.915 = 41.029 ⇒ dải 41–49k. P/E × EPS TTM = 90.344 KHÔNG dùng làm neo vì lợi nhuận TTM ở đỉnh chu kỳ (ROE TTM ≈ 1,86× ROE 5 năm).
- Độ nhạy lớn nhất ngoài base: Tam Lập vượt dự toán 15% ⇒ 52.435 (−8,8%), 30% ⇒ 47.345 (trước CK). Không mua dây chuyền NHC còn lại ⇒ +2,3%. Capex duy trì vượt khấu hao 10 tỷ/năm ⇒ −4,4%.

## Trọng tâm nội dung
- Tiêu đề L9 (+ chuỗi "cập nhật 29/11/2026" trong tiêu đề và subject đề xuất): một câu hai vế, KHÔNG dựng quan hệ nhân quả giữa hai vế. Vế 1 = điều đáng chú ý nhất (vd lợi nhuận đang ở đỉnh, bảng cân đối tiền ròng, giá trong vùng/thấp hơn tâm); vế 2 = rủi ro chưa trả đủ (đỉnh chu kỳ giá đá, trữ lượng/giấy phép Mũi Tàu, chi phí Tam Lập). Gợi ý tránh: "X nhờ Y" khi không chứng minh.
- Đủ 3 trụ cột (bước 10 skill due-diligence): (1) tâm + vùng; (2) V_mkt cùng ICB3/4 + định giá ngược; (3) sàn bảo vệ.
- Mục "Thông tin chưa công bố và cách chúng tôi xử lý" (bảng): LNST Q4/2026, trữ lượng Mũi Tàu, giấy phép/tiền cấp quyền Tam Lập, capex duy trì, lãi tiền gửi — mỗi dòng: tình trạng + cách vào mô hình (kịch bản/độ nhạy).
- Mục "Điều thị trường có thể chưa tính" cân bằng hai chiều (L19). Trích quỹ khen thưởng/phúc lợi/thù lao 10% LNST là SỰ KIỆN (NQ ĐHĐCĐ 2026), trình bày trung tính.
- L4: TUYỆT ĐỐI không nhắc vị thế, giá vốn, %NAV, tài khoản, tên agent (Taylor/Bobby/Mike/skeptic…) — "nhóm nghiên cứu", "người đọc ngành độc lập", "người phản biện độc lập". L18: không "đính chính", "r4b", "rev", "vòng", "trước đây", số cũ→mới, không so sánh với tâm 03/11; phân biệt bản chỉ bằng ngày dữ liệu (30/09/2026; giá 27/11/2026). L1/L11/L12: không QUALIFY/NON/AMBIGUOUS/fear-buy/khuyến nghị; không câu xung đột lợi ích; không nhắc "luật 0,85×tâm".
- L15: ≥1 bản đồ khu vực Đông Nam Bộ (mỏ Núi Nhỏ – Dĩ An; mỏ Mũi Tàu; dự án Tam Lập – Phú Giáo; trụ sở) bằng `scripts/make_map.py` (`/home/trido/thanhdt/wc_venv/bin/python -I`), toạ độ có nguồn (BCTN/BCTC/văn bản), ghi "vị trí gần đúng"; ≥1 khung 2–4 ảnh hoạt động từ BCTN có nguồn.
- L16: thân ≤ ~10–12 trang, ≤ ~1.800 từ thân; bảng thay chữ.

## Kiểm trước khi bàn giao (ghi SELFCHECK.md kèm output thật)
- 2 grep §X12 (tên nội bộ + nhãn fear-buy) rỗng; grep L18 §X10 rỗng; mọi `<img` trong HTML có alt đóng đúng.
- Render trang 1, trang định giá và 1 trang hình ra PNG (`DIR/investor_report/preview_pNN.png`), tự xem.
- Đối chiếu từng số định giá trong .md với "Số then chốt" ở trên.
Bàn giao: tóm tắt ≤200 từ + đường dẫn .md/.pdf/.html/banner + subject đề xuất + số trang PDF + số từ thân.
