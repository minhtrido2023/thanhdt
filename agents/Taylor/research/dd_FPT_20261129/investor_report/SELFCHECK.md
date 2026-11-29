# SELFCHECK — FPT_DD_investor_report_20261129 (cập nhật 29/11/2026)

Dựng lại: `cd investor_report && bash scripts/make_maps.sh && /home/trido/thanhdt/wc_venv/bin/python -I -B build_report.py all` → PDF 10 trang (`pages 10`), HTML, 10 hình + CSV trong `figs/` (+ `figs/scenario_centers.csv`).
Banner: `python3 ~/.claude/skills/dd-investor-report/scripts/make_title_banner.py --title "<dòng 1 .md bỏ '# '>" --ticker FPT --kicker "Báo cáo due diligence · HOSE: FPT" --sub "Nhóm nghiên cứu · cập nhật 29/11/2026" --logo ../src/logo.png --out figs/title_banner.png` → 1600×716.
Logo: `../src/logo.png` = render pymupdf (300 dpi) từ `dd_FPT_20261101/src/fpt-logo.svg` (tải từ fpt.com 01/11/2026). Sàn HOSE: DNSE `marketId` STO.
Ảnh hoạt động: BCTN 2025 (`../src/BCTN_2025_ad403f779b.pdf`, fpt.com) trích bằng `extract_image` trang PDF 26 (xref 4063, 4064), 50 (4325), 54 (4340) → `../src/bctn_img/`.
Bản đồ: `scripts/make_maps.sh` (make_map.py, wc_venv `-I`), 3 bản đồ KHU VỰC ghép một hình (không bản đồ toàn quốc); toạ độ OSM Nominatim (tra 01/11/2026), Quy Nhơn cấp thành phố (Wikipedia); "vị trí gần đúng".
Dòng r* + TPCP: `dcf_rate_display.dcf_rate_lines('2026-11-29')` — chép số, bỏ nhãn nội bộ (DISPLAY-ONLY/UNVERIFIED → lời thường).
KHÔNG chạy `send_dd_report_email.py` (brief cấm); không gửi email; không commit git.

## Tiêu đề / subject
- Tiêu đề (md dòng 1, banner): FPT — CTCP FPT (cập nhật 29/11/2026): lãi 9 tháng vẫn tăng hai chữ số, tiền ròng cùng cổ phần niêm yết bằng ~45% giá, giá 44.600 thấp hơn tâm giá trị ~14%; nhưng ~31% giá trị dựa vào thị giá FTEL/FRT, FTEL thuộc quyền kiểm soát của Nhà nước, chi phí quỹ phúc lợi và ESOP chưa công bố đủ
- Subject đề xuất: FPT cập nhật 29/11/2026: giá 44.600 trong vùng giá trị hợp lý, thấp hơn tâm ~14%; ~45% giá là tiền ròng và cổ phần niêm yết, nhưng ~31% giá trị dựa vào thị giá FTEL/FRT
- Không dùng "vì/do/nên" nối hai vế; dùng dấu chấm phẩy + "nhưng".

## Grep §X12 / §X10 (md + html + subject) — output thật
```
== G1 (SpaceX|ZaloPay|giá vốn|NAV|Taylor|Bobby|Mike|skeptic|Wendy|Spyros) md+html+subject
rc=1
== G2 (QUALIFY|AMBIGUOUS|\bNON\b|§2\.5|fear|sợ hãi|kiểm định|xung đột lợi ích|đang nắm giữ cổ phiếu)
rc=1
== L18 (đính chính|thay bản|trước đây|đã sửa|vòng [0-9]|r[0-9]\b|sai sót)
rc=1
```
Grep phụ (r4b|E15|E16|khuyến nghị|vị thế|tài khoản|%NAV|rev|sizing|FIXED|CONFIRMED): 1 hit/file = Phụ lục F "không phải lời mời chào, khuyến nghị mua hoặc bán" (câu phủ định, đúng chủ đích).

## `<img` trong HTML — 11/11 khớp regex `<img src="…" alt="…" style="…"/>` (alt đóng đúng)

## Đếm từ
body_excl_tables_figs = 1215 · body_tables = 1522 · appendix = 818 (thân = trước Phụ lục A; ≤ 1.800). PDF 10 trang: thân tr.1–8, phụ lục tr.9–10.

## Đối chiếu số định giá với "Số then chốt" của brief (số lần xuất hiện trong .md) — đều khớp `calc/model_r4b_out.json` / `post_lock/post_lock_r4b_out.json`
```
tâm trước/sau CK 52.043 (3) / 51.944 (4) · P10/P50/P90 sau CK 40.757 (3) / 52.655 (2) / 62.131 (3)
Ke 12,3% 55.085 (+5,8%) ngay dưới dòng tâm ở tóm tắt · Ke 13,4% 52.278
r 13,5% @ 7,40% · −50/−100bp 53.249 / 54.542 · +50/+100bp 50.916 / 49.862
giá 44.600 · giá/tâm 0,859 · thấp hơn tâm 14% · 23,3% trọng số dưới giá
sàn: 4.086 + 16.103 = 20.189 (~45% giá) · cổ tức 2.000 đ ≈ 4,5%
V_mkt ICB3 9,54 × 5.456 = 52.067 · ICB4 37.808 · định giá ngược r ≈ 17,5% / g lõi ≈ 1,9% / RONIC ≤ Ke
CK holding 15% phần FTEL 50.658 · CK thanh khoản 0,19%, ADV250 558,5 tỷ
§3 REPORT_r4b: 52.445 · 53.280/54.518 · 53.335/50.751 · 52.374/51.747 · 53.741/50.508 · 47.212/45.609 · 50.842 · 51.790 · 50.610
ngay cả XẤU 0,55/TỐT 0: 46.787 (implied.w_xau_055)
```
Số dẫn xuất (không phải định giá mới, tính từ lưới kết cục đã khoá): tâm ba kịch bản trước CK 41.896 / 52.766 / 61.008 (trung bình có trọng số của 360 kết cục/kịch bản; 41.896 = implied.w_xau_1); 53.476 = 52.043 + 0,075 × (61.008 − 41.896) (dời trọng số đối xứng với 0,35/0,45/0,20). Tâm cùng cơ sở sau cổ tức với giá (cổ tức 1.000 đ trừ khỏi tiền ròng). L5: phiên trước 26/11 Price 44.500 còn quyền ≈ 43.500 sau cổ tức (Close điều chỉnh, bq_cache) → vẫn TRONG vùng.
Không dùng số tâm/cầu nối của REPORT.md (bản trước); bảng "đổi ý" dùng số §3 REPORT_r4b.

## Xem bằng mắt (preview_p01/p04/p06.png, 110 dpi)
- p01: banner + logo, tóm tắt, dòng Ke 12,3% ngay dưới tâm, bảng KPI, hero; dấu tiếng Việt đúng. "Ba trụ cột", "3 điều cần biết", "đổi ý" sang tr.2 (tear sheet trải tr.1–2, cùng cách với báo cáo DGC 29/11).
- p04: mốc lịch sử, hình tăng trưởng + thị trường, ghép 3 bản đồ khu vực, khung 4 ảnh BCTN có nguồn.
- p06: football field, phân phối kết cục, bảng độ nhạy, chi phí vốn; không tràn.
- Glyph: thay ⇒/σ/√ (Be Vietnam Pro thiếu) bằng chữ; kiểm `Font.has_glyph` toàn .md = không còn ký tự thiếu.

## Giới hạn còn lại
- Cache giá thiếu phiên 24/11/2026 (không ảnh hưởng số định giá; giá neo là DNSE 27/11).
- CFO 952 / capex 2.029 tỷ 9T/2026 và cầu nối LNTT (liên kết +663,4; Công nghệ +718,6) lấy từ hồ sơ DD 01/11 (BCTC Q3 + thông cáo), không đọc lại ảnh trang trong lượt này; Công nghệ +718,6 khớp 5.052/1,166 − 5.052.
- Logo svg của fpt.com render ra bản đơn sắc (đen).
