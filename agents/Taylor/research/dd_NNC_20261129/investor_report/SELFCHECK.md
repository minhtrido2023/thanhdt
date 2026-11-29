# SELFCHECK — NNC_DD_investor_report_20261129 (29/11/2026)

Dựng lại: `/home/trido/thanhdt/wc_venv/bin/python -I -B build_report.py all` → **11 trang PDF** (`pages 11`; thân tr.1–9, phụ lục tr.10–11), HTML, 9 hình + CSV trong `figs/`.
Phân phối kết cục: `/home/trido/thanhdt/wc_venv/bin/python -B dump_outcomes.py` (không `-I` vì gói mô hình gọi child cần user site-packages) chạy lại `../calc/model_r4b.py::mixv()` KHÔNG đổi giả định, assert khớp `model_r4b_out.json`:
`mean 57524.58769115406 ref 57524.58769115406 p10 29107.09… p90 89767.15… n 52488 r 0.135` → `figs/outcomes_base.csv`. % kết cục dưới giá (sau CK) tính lại = 0,3131 (khớp `pct_below_price` 0,3131).
Banner: `python3 ~/.claude/skills/dd-investor-report/scripts/make_title_banner.py --title "<dòng 1 .md>" --ticker NNC --kicker "Báo cáo due diligence · HOSE: NNC" --sub "Nhóm nghiên cứu · 29/11/2026" --logo ../src/logo.png --out figs/title_banner.png` → (1600, 580).
Logo: http://nuinho.vn/upload/hinhanh/logo-3594.png → `../src/logo.png` (185×66, HTTP 200).
Ảnh sản phẩm: `src/20260324_AR2025_EN.pdf` tr.6–7 (pymupdf extract_image; xref 53, 60, 80, 91) → `figs/ar_src/`.
Bản đồ: `make_map.py` (wc_venv `-I`), bbox khu vực Đông Nam Bộ (không toàn quốc); toạ độ Wikipedia tra 29/11/2026: phường Đồng Phú 11,4534/106,8664 (gồm xã Tân Lập cũ — BCTN tr.3); xã Phú Giáo 11,2949/106,7958 (Tam Lập cũ — QĐ 2082); phường Tân Đông Hiệp 10,9219/106,7694 (trụ sở — BCTN tr.2); TP.HCM 10,7694/106,6819; Cảng HKQT Long Thành 10,7725/107,0453. Ghi "vị trí gần đúng".
Dòng r* + TPCP: `dcf_rate_display.dcf_rate_lines('2026-11-29')` — chép số, bỏ nhãn nội bộ (DISPLAY-ONLY/UNVERIFIED → lời thường).
Subject đề xuất: `EMAIL_SUBJECT.txt`.

## Grep §X12 / §X10 (md + html + EMAIL_SUBJECT.txt) — output thật
```
== G1 (SpaceX|ZaloPay|giá vốn|NAV|Taylor|Bobby|Mike|skeptic|Wendy|Spyros)
rc=1   (rỗng)
== G2 (QUALIFY|AMBIGUOUS|\bNON\b|§2\.5|fear|sợ hãi|kiểm định|xung đột lợi ích|đang nắm giữ cổ phiếu)
rc=1   (rỗng)
== L18 (đính chính|thay bản|trước đây|đã sửa|vòng [0-9]|r[0-9]\b|sai sót)
rc=1   (rỗng)
== extra (r4b|E15|E16|khuyến nghị|vị thế|tài khoản|0,85|luật 4)
2 hit = Phụ lục F (md:304, html:139): "không phải lời mời chào, khuyến nghị mua hoặc bán" — câu phủ định, đúng chủ đích
== text PDF (pymupdf get_text), 3 mẫu G1/G2/L18: [] [] []
== figs/*.csv (SpaceX|ZaloPay|Taylor|Bobby|Mike|skeptic|r4b): rc=1 (rỗng)
```

## `<img` trong HTML — 10/10 alt đóng đúng
`grep -o "<img[^>]*>" | wc -l` = 10; khớp regex `^<img src="[^"]+" alt="[^"]*" style="[^"]*"/>$` = 10.

## Đếm từ
words_body_excl_tables_figs = 1241 · words_body_tables = 1790 · words_appendix = 668
(thân = trước Phụ lục A, không tính bảng/hình: 1.241 từ ≤ 1.800)

## Đối chiếu số định giá với "Số then chốt" của brief (đếm lần xuất hiện trong .md) — nguồn `../calc/model_r4b_out.json`, `../post_lock/*`
```
tâm trước/sau CK 57.525 (2) / 55.394 (3) · P10/P90 sau CK 28.029 (3) / 86.442 (3) · P50 53.454 (2)
trước CK P10/P50/P90 29.107 / 55.510 / 89.767 (1 mỗi số)
Ke 12,3% 59.783 (+3,9%) (1) · Ke 13,4% 57.703 (1) · ±50bp 58.435 / 56.655 · ±100bp 59.389 / 55.823 (1 mỗi số) · neo 7,40% (3)
giá 44.750 (4) · thấp hơn tâm 19,2% (2) · 31,3% kết cục dưới giá (1) · CK 3,70% (2) · ADV250 2,02 tỷ (2)
định giá ngược 48.227 (5) / 52.738 (2) / 78.257 (2)
sàn 256,2 tỷ (3) ≈ 11.690 đ/cp (3) · cổ tức 1.000 đ/cp · 21,92 tr cp
V_mkt ICB4 n=9: P/E 9,26 × 5.245 = 48.551; P/B 1,37 × 29.915 = 41.029; P/E × EPS TTM 90.344 (không neo)
Tam Lập +15%/+30% 52.435 / 47.345 (−8,8% / −17,7%); upside 62.614 · NHC không mua +2,3% · G=10 54.996 (−4,4%) · G=0 58.259 · trích quỹ 8% 58.373
```
Tất cả khớp brief/model_r4b_out.json. Không có số nào lệch "Số then chốt". Số phái sinh tự tính (đã đo trong phiên): vốn hoá 980,9 tỷ (44.750 × 21,92 tr), tiền ròng/vốn hoá 26%, giá phiên trước 45.800 (BQ 26/11) ⇒ thấp hơn tâm 17,3%, giá trước CK ≈ 46.470 và khoảng cách tới 3 nhánh (41% / 12% / 3,6%), ROE 4 quý 32,6% = EPS TTM/BVPS (≈1,86× ROE 5 năm 17,5%).
Hai hệ số chỉ có ở REPORT.md §7 (cấu trúc hook, không phải số tâm) gắn "(ước lượng)": +430 đ/cp mỗi 10 tỷ LNST Q4; −47,8 đ/cp mỗi tỷ truy thu.
Định giá ngược theo nhánh (48.227/52.738/78.257) là ô trung tâm của lưới từ POST_LOCK.md (như brief chỉ định); trình bày là "ô trung tâm, trước CK".

## Xem bằng mắt (preview_p01/p04/p06/p07.png, 110 dpi)
- p01: banner + logo, tóm tắt, dòng Ke 12,3% ngay dưới tâm, bảng KPI, hero; dấu tiếng Việt đúng.
- p04: lịch sử, bản đồ khu vực (không toàn quốc; nhãn không chồng), khung 4 ảnh BCTN có nguồn.
- p06: hình tiền/vay, bảng 3 trụ cột, football field (tiêu đề đã rút gọn để không tràn).
- p07: phân phối kết cục, bảng trục mô hình, chi phí vốn + r*, TPCP, độ nhạy r/Ke.

## Ghi chú / giới hạn
- Không gửi email, không chạy send_dd_report_email.py (dry-run để người giao việc chạy). HTML do `build_report.py html` tạo.
- File ngoài `investor_report/` duy nhất được tạo: `../src/logo.png`. `dump_outcomes.py` chạy với `sys.dont_write_bytecode` (không ghi __pycache__ mới trong calc/).
- Trọng số ba nhánh ngành trong mô hình gốc không trích (nằm trong gói khoá); báo cáo chỉ nêu phân loại 12T/36T của bản đọc ngành 22/11 như nhận định ngành.
- Không có biểu đồ ma trận rủi ro/số cổ phiếu/TERP (không áp dụng; rủi ro bằng bảng pre-mortem).
