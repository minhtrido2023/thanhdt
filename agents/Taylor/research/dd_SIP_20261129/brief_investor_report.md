# Brief: báo cáo nhà đầu tư SIP (PDF + HTML) — DD cập nhật 29/11/2026

Bạn dựng báo cáo nhà đầu tư cho CTCP Đầu tư Sài Gòn VRG (SIP, HOSE) theo skill `dd-investor-report`.
ĐỌC TRƯỚC: `/home/trido/.claude/skills/dd-investor-report/SKILL.md` (luật core L1–L21 — tuân thủ tuyệt đối), rồi `SKILL_ext.md` mục §X2 (khung mục + 10 biểu đồ), §X4 (tiêu đề), §X5 (font/logo/banner), §X7 (bản đồ + ảnh sản phẩm), §X9 (dòng r* + TPCP), §X10 (grep L18), §X12 (sản phẩm + grep kiểm). Mẫu giọng/cấu trúc: `exemplar/SCL_DD_investor_report_20261029.md` (KHÔNG bắt chước nhãn NON/AMBIGUOUS, "vùng giá cần kiểm định", câu xung đột lợi ích, tiêu đề trung tính, độ dài 14 trang). Khuôn code gần nhất vừa chạy xong cùng quy trình: `/home/trido/thanhdt/WorkingClaude/mike/agents/Taylor/research/dd_DGC_20261129/investor_report/build_report.py` (+ `templates/build_report_SCL_example.py`).

Thư mục DD: `/home/trido/thanhdt/WorkingClaude/mike/agents/Taylor/research/dd_SIP_20261129/` (gọi là DIR).
Sản phẩm: `DIR/investor_report/{SIP_DD_investor_report_20261129.md,.pdf,.html,figs/,build_report.py,SELFCHECK.md}` + banner tiêu đề (`scripts/make_title_banner.py`). KHÔNG gửi email, KHÔNG chạy send_dd_report_email.py (Taylor tự dry-run). Không commit git. Không sửa file nào ngoài `DIR/investor_report/` (và `DIR/src/logo.png` nếu tải được logo).

## Nguồn số (DUY NHẤT — số trong báo cáo phải khớp đúng các file này, không tạo số định giá mới)
- `DIR/REPORT.md` (đã qua phản biện độc lập, kết luận xác nhận; KHÔNG có đính chính) — §0 tâm/phân vị, §1 cầu nối (chỉ dùng nội bộ để hiểu, KHÔNG in bảng số cũ→mới — L18), §2 biến thể/độ nhạy, §3 suất chiết khấu, §4 kiểm chéo giá đất, §5 5F, §6 sàn bảo vệ, §7 WARNING, §8 hạng mục, §9 bảng điều kiện đổi số hai chiều.
- `DIR/post_lock/POST_LOCK.md` + `post_lock_out.json` + `vmkt_kcn_out.json` (giá DNSE, ADV, chiết khấu thanh khoản, V_mkt ICB3/ICB4 + nhóm KCN thuần, định giá ngược).
- `DIR/calc/r4_output.json` (phân phối kết cục cho football field/hình phân phối).
- `DIR/skeptic/r1.json` (chỉ để viết mục "Thông tin chưa công bố và cách xử lý" — disclosure_gap_items; KHÔNG nhắc người phản biện tên/vòng).
- `DIR/inputs/notes_read_q3_2026.md` (số BCTC HN Q3/2026 + 6T soát xét), `DIR/inputs/ITEMS_OPEN_20261129.md`, `DIR/inputs/5F_reuse_20261107.md`, `DIR/macro_snapshot_2026-11-29.md` (display-only).
- BCTC gốc: `DIR/src/*.pdf` (BCTC HN Q3/2026, BCTC giữa niên độ 2026 soát xét, NQ HĐQT tạm ứng cổ tức 04/11/2026), ảnh trang `DIR/pages/`.
- Đọc ngành độc lập: `/home/trido/thanhdt/WorkingClaude/mike/kb/data_registry/market-state/sector_read_kcn_cho_thue_dat_20261101.md` (ghi ngày 01/11/2026).
- Báo cáo NĐT cũ của mã (01/11, chỉ tham khảo bố cục/mô tả doanh nghiệp/bản đồ/ảnh BCTN, KHÔNG lấy số định giá): `/home/trido/thanhdt/WorkingClaude/mike/agents/Taylor/research/dd_SIP_20261101/investor_report/` (figs/*.csv có toạ độ bản đồ `fig_04_map.csv` và danh sách ảnh BCTN `fig_05_photos.csv`; ảnh gốc tìm trong `dd_SIP_20261101/img/`). Tái dùng được thì tái dùng, ghi nguồn.

## Số then chốt (đã phản biện, đ/cp, cơ sở SAU quyền — đã trừ cổ tức tiền 4.500 đ/cp, GDKHQ 19/11/2026)
- Tâm kỳ vọng trọng số: 51.954 trước CK / **51.193 sau CK** (CK 1,46% cho lệnh 5 tỷ, ADV120 3,95 tỷ; sleeve nhỏ 40 triệu: 0,32%, tâm 51.789). Vùng P10–P90 sau CK **40.006 – 66.436** (P50 50.005). Trước CK: 40.600 / 50.748 / 67.423.
- E15 (in ngay dưới dòng tâm ở phần tóm tắt): "Tâm @ Ke 12,3% (cùng mô hình, chỉ đổi r): 55.096 đ/cp (+6,0% so với tâm base)" (số trước CK, khớp REPORT §0; sau CK 54.289). Ke 13,4%: 52.198.
- r = 13,5% tại neo lãi huy động 12T hiệu dụng 7,40% (03/11/2026; tại 29/11 vẫn 7,40%). Bảng r trước CK (REPORT §3): 12,5% 54.538 · 13,0% 53.205 · 13,5% 51.954 · 14,0% 50.778 · 14,5% 49.670. Dòng r* + TPCP: chạy `dcf_rate_display.dcf_rate_lines('2026-11-29')` theo §X9.
- Giá 41.950 (DNSE, đóng cửa 27/11/2026, đã ở cơ sở sau quyền) ⇒ **TRONG vùng giá trị hợp lý, nửa dưới** (giá/tâm 0,82; ~17% trọng số kết cục dưới giá). Nói rõ kết luận có đổi không nếu neo giá phiên trước (L5).
- Thị trường đang định giá gì (định giá ngược): giá ≈ quỹ đất 937 ha chưa cho thuê được tính ở ~1/3 mức cơ sở (≈4 tỷ/ha ròng thay 12), hoặc r ngụ ý 18,6%; nếu quỹ đất = 0 thì 37.395.
- V_mkt: ICB4/ICB3 BĐS (n 64/68) P/E trung vị 13,5 ⇒ 78.058, P/B 0,68 ⇒ 11.490 (nhóm rộng, chỉ tham khảo); nhóm KCN thuần 13 mã P/E 8,0 ⇒ 46.460. SIP @giá P/E TTM 7,3. Giải thích vì sao P/B không so được (tiền thuê trả trước nằm ở DT chưa thực hiện, không vào VCSH).
- Sàn bảo vệ (tài sản tài chính ròng HN thuộc mẹ sau quyền): 11.978 (NCI 9,9%) / 8.256 (NCI 31%).
- Độ nhạy bậc C (ngoài tâm, trước CK, REPORT §2): mất trọn tạm ứng bên liên quan −2.659; tổn thất tín dụng 30% cố định −4.123; giá đất ròng ×0,75/×1,25 ∓3.501; thu hồi chi phí đất 60% −2.656; VAT khấu trừ = 0 −2.173.

## Trọng tâm nội dung
- Tiêu đề L9 (BẮT BUỘC chứa "cập nhật 29/11/2026"; câu đọc KHÔNG được lẫn quan hệ nhân quả — hai vế đứng độc lập nối bằng "nhưng", không "vì/nên/khiến"): vế đáng chú ý (dòng tiền điện-nước-phí KCN + tiền thuê thu trước, quỹ đất 937 ha / giá trong nửa dưới vùng) + vế rủi ro (cho công ty chứng khoán vay/trái phiếu ~6 nghìn tỷ chưa rõ bên vay, tạm ứng 635,5 tỷ cho cá nhân bên liên quan, giá đất ròng chưa công bố). Subject email đề xuất cùng tinh thần, có "cập nhật 29/11/2026".
- Tear sheet trang 1: banner + KPI + vùng giá trị hợp lý + football field/hero + "3 điều cần biết" + "điều gì làm chúng tôi đổi ý" (hai chiều, từ REPORT §9).
- **Ba trụ cột định giá (bắt buộc, bản DGC từng thiếu trụ 2)**: (1) giá trị nội tại dựng từ dưới lên (kịch bản + phân phối); (2) tham chiếu thị trường V_mkt cùng ICB3/ICB4 + nhóm KCN thuần; (3) định giá ngược + sàn bảo vệ.
- Mục "Thông tin chưa công bố và cách chúng tôi xử lý" (bảng): danh tính/TSĐB bên vay CTCK + trái phiếu; giá đất ròng/ha; số ha cho thuê 9T26; phân bổ tài sản ròng theo công ty con (NCI); nội dung lấy ý kiến cổ đông bằng văn bản 12/2026; thu hồi tạm ứng bên liên quan; thời điểm thu hồi VAT — mỗi dòng: tình trạng + cách vào mô hình (kịch bản/độ nhạy).
- Mục "Điều thị trường có thể chưa tính" cân bằng hai chiều (L19): chiều lên (kiểm chéo giá chào 25,8 tỷ/ha cao hơn dải; Ke 12,3% +6%; 2 tháng dòng tiền từ 30/09) và chiều xuống (VAT thu hồi chậm; tạm ứng; tín dụng; giá thuê Tây Ninh −6,8% YoY; đất KCN có thời hạn).
- Pháp lý/quản trị (L19/L8): chỉ WARNING kèm bằng chứng (TM8/TM32 BCTC 6T soát xét) + phạm vi tra cứu.
- Sự kiện quyền: cổ tức tiền 4.500 đ/cp (ĐKCC 20/11, chi 11/12/2026, NQ HĐQT 04/11) — nêu rõ mọi số đã cùng cơ sở sau quyền.
- L4: TUYỆT ĐỐI không nhắc vị thế, giá vốn, %NAV, tài khoản (ZaloPay/SpaceX), tên agent (Taylor/Bobby/Mike/skeptic/Winston…) — dùng "nhóm nghiên cứu", "người đọc ngành độc lập", "người phản biện độc lập". L18: không "đính chính", "r3", "r4", "rev", "vòng", "trước đây", bảng số cũ→mới; phân biệt bản chỉ bằng ngày dữ liệu (30/09/2026; giá 27/11/2026). L1/L11/L12: không QUALIFY/NON/AMBIGUOUS/fear-buy/khuyến nghị mua bán; không câu xung đột lợi ích. Không in V6/E16 (nội bộ).
- L15: ≥1 bản đồ khu vực (KCN Phước Đông/Tây Ninh, Đông Nam/Củ Chi, Lê Minh Xuân 3, Lộc An–Bình Sơn/Đồng Nai, TP.HCM, sân bay Long Thành) bằng `scripts/make_map.py` (`/home/trido/thanhdt/wc_venv/bin/python -I`), toạ độ có nguồn, ghi "vị trí gần đúng"; ≥1 khung 2–4 ảnh hoạt động từ BCTN 2025 có nguồn.
- L16: thân ≤ ~10–12 trang, ≤ ~1.800 từ thân; bảng thay chữ.

## Kiểm trước khi bàn giao (ghi vào SELFCHECK.md kèm output thật)
- 2 grep §X12 (tên nội bộ + nhãn fear-buy) rỗng; grep L18 §X10 rỗng; mọi `<img` trong HTML có alt đóng đúng.
- Render trang 1, trang định giá và 1 trang hình ra PNG (`DIR/investor_report/preview_pNN.png`), tự xem.
- Đối chiếu từng số định giá trong .md với danh sách "Số then chốt" ở trên.
Bàn giao: tóm tắt ≤200 từ + đường dẫn .md/.pdf/.html/banner + số trang PDF + số từ thân + subject đề xuất.
