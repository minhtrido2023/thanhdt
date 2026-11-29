# SELFCHECK — DGC_DD_investor_report_20261129 (29/11/2026)

Dựng lại: `/home/trido/thanhdt/wc_venv/bin/python -I -B build_report.py all` → 10 trang PDF (`pages 10`), HTML, 11 hình + CSV trong `figs/`.
Banner: `python3 ~/.claude/skills/dd-investor-report/scripts/make_title_banner.py --title "<dòng 1 .md>" --ticker DGC --kicker "Báo cáo due diligence · HOSE: DGC" --sub "Nhóm nghiên cứu · 29/11/2026" --logo ../src/logo.png --out figs/title_banner.png`.
Logo: tải từ https://ducgiangchem.vn/wp-content/uploads/2019/08/logo-dgc-nen-trang-267x300.png → `../src/logo.png` (267×300). Ảnh sản phẩm: website ducgiangchem.vn (BCTN 2025 bản CBTT là scan chữ, 61 trang, không có ảnh — đã xem contact sheet toàn bộ trang).
Bản đồ: `make_map.py` (wc_venv `-I`), toạ độ Wikipedia tra 29/11/2026 (Tằng Loỏng 22,3048/104,1267; Cam Đường 22,4466/104,0268; Long Biên 21,0414/105,8961; phường Nghi Sơn 19,3352/105,8003), ghi "vị trí gần đúng".
Dòng r* + TPCP: `dcf_rate_display.dcf_rate_lines('2026-11-29')` — chép số, bỏ nhãn nội bộ (DISPLAY-ONLY/UNVERIFIED → lời thường).

## Grep §X12 / §X10 (md + html) — output thật
```
== G1 (SpaceX|ZaloPay|giá vốn|NAV|Taylor|Bobby|Mike|skeptic|Wendy|Spyros)
rc=1   (rỗng)
== G2 (QUALIFY|AMBIGUOUS|\bNON\b|§2\.5|fear|sợ hãi|kiểm định|xung đột lợi ích|đang nắm giữ cổ phiếu)
rc=1   (rỗng)
== L18 (đính chính|thay bản|trước đây|đã sửa|vòng [0-9]|r[0-9]\b|sai sót)
rc=1   (rỗng)
== extra (r4b|E15|E16|khuyến nghị mua|vị thế|tài khoản|%NAV)
1 hit = Phụ lục F miễn trừ: "không phải ... khuyến nghị mua hoặc bán" (câu phủ định, đúng chủ đích)
```

## `<img` trong HTML — 10/10 alt đóng đúng (regex `<img src="…" alt="…" style="…"/>` = True cho cả 10)

## Đếm từ
words_body_excl_tables_figs = 1290
words_body_tables = 1816
words_appendix = 788
(thân = trước Phụ lục A, không tính bảng/hình: 1.290 từ ≤ 1.800; PDF 10 trang gồm thân tr.1–8, phụ lục tr.9–10)

## Đối chiếu số định giá với danh sách "Số then chốt" của brief (đếm lần xuất hiện trong .md) và với `calc/model_r4b_out.json`
```
tâm trước CK           40.446   count=2
tâm sau CK             40.127   count=2
P10 sau CK             31.923   count=2
P90 sau CK             48.003   count=2
P50 sau CK             39.745   count=1
Ke 12,3%               42.039   count=1
E15 %                  +3,9%    count=1
Ke 13,4%               40.558   count=1
-50bp                  41.081   count=1
-100bp                 41.765   count=1
+50bp                  39.855   count=1
+100bp                 39.304   count=1
neo lãi huy động       7,40%    count=3
giá                    30.000   count=4
dưới P10               6,0%     count=1
trục pháp lý           37.495   count=2
dự phòng vĩnh viễn     35.617   count=4
mở lại 5 năm           42.953   count=3
tiền+tiền gửi          9.761    count=2
vay                    1.391    count=2
CK                     0,79%    count=2
ADV250                 69,3     count=2
tỷ trọng sổ sách       56%      count=1
model_r4b_out.json: center_pre 40446 · post CK 40127 · P10 31923 · P50 39745 · P90 48003 · Ke12,3 42039 (+3,94%) · Ke13,4 40558
  r_sens −100 41765 · −50 41081 · +50 39855 · +100 39304 · legal 37495 · prov_perp 35617 · ore_5y 42953 · dưới P10 6,02% · %kết cục dưới giá 5,26%
```
Tất cả khớp. Số chỉ có ở REPORT.md (dời trục dự phòng về một lần ≈ +1.000 đ/cp) gắn "(ước lượng)". Tác động đổi ý dùng số r4b (42.953, 35.617, 37.495). Không có số định giá mới.

## Xem bằng mắt (preview_p01/p04/p06/p07.png, 110 dpi)
- p01: banner + logo, tóm tắt, dòng Ke 12,3% ngay dưới tâm, bảng KPI, hero; dấu tiếng Việt đúng; "3 điều cần biết" bắt đầu cuối trang 1, bảng "đổi ý" sang trang 2.
- p04: bảng lịch sử, cơ cấu doanh thu 2025, bản đồ khu vực (không toàn quốc), nhãn không chồng.
- p06: biểu đồ tiền/vay, football field, phân phối kết cục — không tràn.
- Glyph: đã thay β/→/⇒ (Be Vietnam Pro thiếu) bằng chữ; matplotlib không còn cảnh báo glyph.

## Ghi chú / giới hạn còn lại
- Volume BQ phiên 27/11 (2.833.900) lệch ×10 so DNSE (283.390) ⇒ không vẽ khối lượng; chỉ vẽ giá.
- Chưa chạy `send_dd_report_email.py --dry-run` (theo brief, bước dry-run do người giao việc tự chạy). HTML ở đây do `build_report.py html` tạo, banner nằm trong thân (dòng ảnh thứ 2 của .md).
- Không có biểu đồ ma trận rủi ro/số cổ phiếu/TERP (không áp dụng; rủi ro trình bày bằng bảng pre-mortem).
