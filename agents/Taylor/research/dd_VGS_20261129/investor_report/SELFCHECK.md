# SELFCHECK — VGS_DD_investor_report_20261129 (29/11/2026)

Dựng lại: `/home/trido/thanhdt/wc_venv/bin/python -I -B build_report.py all` → PDF 9 trang (thân tr.1–8, phụ lục tr.9), HTML, 10 hình + CSV trong `figs/`.
Banner: `python3 ~/.claude/skills/dd-investor-report/scripts/make_title_banner.py --title "<dòng 1 .md>" --ticker VGS --kicker "Báo cáo due diligence · HNX: VGS" --sub "Nhóm nghiên cứu · 29/11/2026" --logo figs/pdf_src/logo_p2.jpg --out figs/title_banner.png` (bản sao `title_banner.png`).
Logo: trích ảnh xref 226, BCTN 2025 tr.PDF 2 (`src/Trang-dau-BCTN.VGS-vietnam-final-up.pdf`), 350×350 — logo công ty công bố, không tải web.
Ảnh hoạt động: BCTN 2025 (xref 1308 nhà máy tr.in 13; 4477 dây chuyền tr.in 40; 933 ống tr.in 08; 1786 hình trang dự án Legend City tr.in 24) → `figs/pdf_src/`. Ảnh dự án ghi rõ "không xác định ảnh thực địa hay phối cảnh".
Bản đồ: `make_map.py` (wc_venv `-I`), toạ độ Wikipedia tiếng Việt tra 29/11/2026: xã Xuân Lãng 21,2353/105,6384 (trụ sở + nhà máy KCN Bình Xuyên theo BCTN; GPMB dự án qua Ban QLDA xã Xuân Lãng theo TM7), Vĩnh Yên (thành phố cũ) 21,3124/105,5960, Hà Nội 21,0283/105,8533; ghi "vị trí gần đúng"; bản đồ khu vực, không toàn quốc.
Dòng r* + TPCP: `dcf_rate_display.dcf_rate_lines('2026-11-29')` — chép số, bỏ nhãn nội bộ.
Phân phối 18 kết cục: dựng lại trong `build_report.py::outcomes()` từ khối model_out_r3c (assert: kỳ vọng = 27.474, min 14.289, max 38.070 khớp); % trọng số dưới giá sau CK = 0,1125 khớp post_lock_out_r3c.

## Grep §X12 / §X10 (md + html + subject) — output thật
```
== G1 (SpaceX|ZaloPay|giá vốn|NAV|Taylor|Bobby|Mike|skeptic|Wendy|Spyros)
rc=1   (rỗng)
== G2 (QUALIFY|AMBIGUOUS|\bNON\b|§2\.5|fear|sợ hãi|kiểm định|xung đột lợi ích|đang nắm giữ cổ phiếu)
rc=1   (rỗng)
== L18 (đính chính|thay bản|trước đây|đã sửa|vòng [0-9]|r[0-9]\b|sai sót)
rc=1   (rỗng)
== nhãn nội bộ (E16|V8|MONG MANH|ĐỈNH LỢI NHUẬN|%NAV|tài khoản|vị thế|r3|10/11/2026)
rc=1   (rỗng)
```

## `<img` trong HTML — 10/10 alt đóng đúng

## Đếm từ (thân = trước Phụ lục A)
body_excl_tables_figs = 1006 · body_tables = 1947 · appendix = 640

## Đối chiếu số trang 1 với REPORT_r3c / POST_LOCK_r3c (đếm trong .md; script trong lịch sử phiên)
```
giá                18.700 trang1=3 toàn_md=6
P10 sau CK         20.623 trang1=2 toàn_md=4
P90 sau CK         35.126 trang1=2 toàn_md=4
P50 sau CK         29.259 trang1=1 toàn_md=2
tâm sau CK         27.206 trang1=2 toàn_md=4
tâm trước CK       27.474 trang1=2 toàn_md=4
Ke12,3             29.240 trang1=1 toàn_md=1
Ke13,4             27.609 trang1=1 toàn_md=1
-50bp              28.170 trang1=1 toàn_md=2
+50bp              26.827 trang1=1 toàn_md=2
-100bp             28.922 trang1=1 toàn_md=2
+100bp             26.225 trang1=1 toàn_md=2
lõi+tiền ròng      13.348 trang1=2 toàn_md=3
BVPS               23.297 trang1=1 toàn_md=3
EPS TTM             4.498 trang1=1 toàn_md=2
phải thu 10%          782 trang1=1 toàn_md=3
phải thu 30%        2.346 trang1=1 toàn_md=2
tiền đất 100        1.625 trang1=1 toàn_md=3
SGA 1,28            1.590 trang1=1 toàn_md=2
lgc w0.3              259 trang1=3 toàn_md=6
giá/tâm 0.687 | dưới P10 -9.33 % | %kết cục dưới giá 0.1125 | CK 0.974 %
P/B 0.803 P/E TTM 4.16 P/E chuẩn 6.18 | ADV250 6.13 ADV60 4.68 | net cash bn -81.7
TTM np 276.73900000000003 assoc 116.299 rev 7849.59 | hold share 0.5142
```
Tất cả khớp model_out_r3c.json / post_lock_out_r3c.json (làm tròn hiển thị: giá/tâm 0,69; dưới P10 9,3%; 11,2%; CK 0,97%; P/B 0,80×; P/E 4,2× / 6,2×; 51%).

## Dry-run email (lệnh brief) — exit 3
```
LINT-WARN VGS_DD_investor_report_20261129.md:0: SKEPTIC_NOT_CONFIRMED: sổ VGS@2026-11-10#4 skeptic_final=REFUTED_OPEN
LINT VGS_DD_investor_report_20261129.md:9: MD_LEDGER_MISMATCH: vùng md 20,623–35,126 ≠ sổ VGS@2026-11-10#4 19393–34722
LINT: 1 vi phạm, 1 cảnh báo
DRY-RUN: không gửi
```
Nguyên nhân: sổ giá vẫn ở rev4 (10/11); `LEDGER_PROPOSAL_VGS.json` (rev5, vùng 20.623–35.126, tâm 27.206/alt 27.474) chưa ghi vào sổ. Mô phỏng lint với sổ tạm (/tmp, sổ thật + entry đề xuất) cho `viol []`, chỉ còn cảnh báo SKEPTIC_NOT_CONFIRMED (FIXED_UNVERIFIED). Không sửa sổ (ngoài phạm vi).

## Xem bằng mắt (preview_p01…p09.png, 110 dpi)
- p01: banner (logo nhỏ, nền tối), tóm tắt, Ke 12,3% ngay dưới tâm, bảng KPI, hero; dấu tiếng Việt đúng.
- p05–p06 (định giá): bảng SOTP, 3 kịch bản, phân phối kết cục, football field, bảng r, bảng CK — không tràn.
- Glyph: đã thay ⇒ → β σ √ (Be Vietnam Pro thiếu) bằng chữ/dấu khác.

## Giới hạn / số không lấy từ file r3c
- Bảng KQKD Q3/26–Q3/25–9T/26 và bảng cân đối (tiền + tiền gửi 1.168,3 / 355,3; vay 571,9 đầu năm; VCSH 1.295,6; LNST 2024 109,9, 9T/26 199,3): lấy từ báo cáo NĐT 10/11 (số BCTC Q3/2026 không đổi), chưa đối chiếu lại ảnh BCTC trong phiên này.
- Sàn niêm yết HNX theo BCTN 2025 (không có DNSE secdef marketId trong post_lock).
- Doanh thu quý trên hình 02 là BQ trước giảm trừ (ghi chú dưới hình).
