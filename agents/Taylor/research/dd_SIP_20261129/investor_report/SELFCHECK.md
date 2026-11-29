# SELFCHECK — SIP_DD_investor_report_20261129 (29/11/2026)

Dựng lại: `/home/trido/thanhdt/wc_venv/bin/python -I -B build_report.py all` → **10 trang PDF** (`pages 10`; thân tr.1–9, phụ lục tr.10), HTML, 12 hình PNG + CSV trong `figs/`.
- Phân phối 11.664 kết cục: `build_report.outcomes()` import `../calc/model_r4.py` (không ghi file, `-B`), assert tâm sau CK khớp `post_lock_out.json` (51.193,12). Ba kịch bản = ba nhánh trục đất của mô hình (p 0,25/0,5/0,25): 40.556 / 49.859 / 64.498 sau CK (`figs/tab_scenarios.csv`).
- Banner: `python3 ~/.claude/skills/dd-investor-report/scripts/make_title_banner.py --title "<dòng 1 .md bỏ '# '>" --ticker SIP --kicker "Báo cáo due diligence · HOSE: SIP" --sub "Nhóm nghiên cứu · 29/11/2026" --logo ../src/logo.png --out figs/title_banner.png`.
- Logo: https://saigonvrg.com.vn/upload/hinhanh/logo-sgvrg-edit-1-3007.png (header trang chủ, tải 29/11/2026; bản gốc `figs/dl_logo/logo.png` 1700×1600) → cắt lề trắng → `../src/logo.png` (1588×443).
- Ảnh: BCTN 2025 tải lại từ https://saigonvrg.com.vn/upload/sanpham/20260420-sip-bao-cao-thuong-nien-nam-2025.pdf (`figs/dl_bctn/`, 72 trang); trích bằng pymupdf tr.PDF 4, 20, 22, 30, 31 (`figs/bctn_img/`). Khung 4 ảnh: tr.20 cổng Phước Đông, tr.31 Phước Đông–Bời Lời, tr.30 cổng KCN Đông Nam, tr.22 điện mặt trời áp mái (mục cơ cấu doanh thu điện nước 86%).
- Bản đồ: `make_map.py` (wc_venv `-I`), toạ độ `figs/map_points.csv` tái dùng từ báo cáo 01/11/2026 (OpenStreetMap Nominatim tra 01/11/2026), bbox khu vực 105,95–107,35 / 10,45–11,45 (không toàn quốc), ghi "vị trí gần đúng".
- Giá 12 tháng: `figs/price_raw.csv` từ cache `data/bq_cache/ticker/2025–2026.parquet` (Close điều chỉnh); 27/11 = 41.950 khớp DNSE; 26/11 = 41.750 dùng cho câu L5.
- Dòng r* + TPCP: `dcf_rate_display.dcf_rate_lines('2026-11-29')` — chép số, bỏ nhãn nội bộ (DISPLAY-ONLY/UNVERIFIED → lời thường), bỏ "r hằng 12.25%".

## Grep §X12 / §X10 (md + html) — output thật
```
== G1 (SpaceX|ZaloPay|giá vốn|NAV|Taylor|Bobby|Mike|skeptic|Wendy|Spyros) -i
rc=1
== G2 (QUALIFY|AMBIGUOUS|\bNON\b|§2\.5|fear|sợ hãi|kiểm định|xung đột lợi ích|đang nắm giữ cổ phiếu) -i
rc=1
== L18 (đính chính|thay bản|trước đây|đã sửa|vòng [0-9]|r[0-9]\b|sai sót) -i
rc=1
== extra (E15|E16|V6|bậc [ABC]|khuyến nghị mua|vị thế|tài khoản|%NAV|sleeve|rev) -i
SIP_DD_investor_report_20261129.md:282:khuyến nghị mua
SIP_DD_investor_report_20261129.html:135:khuyến nghị mua
rc=0
```
Hit duy nhất ở nhóm "extra" = Phụ lục F miễn trừ ("không phải ... khuyến nghị mua, bán") — câu phủ định, đúng chủ đích.
Grep L18 chạy với `-i` (chặt hơn mẫu §X10): rỗng. Không có nhãn rủi ro dạng R1…R7.

## `<img` trong HTML
`img 11 alt_ok 11` (regex `<img src="…" alt="…" style="…"/>` khớp cả 11).

## Đếm từ (`.md`, thân = trước Phụ lục A, bỏ dòng tiêu đề)
```
body_text 1076 body_tables 1621 appendix 678
```
Thân 1.076 từ ngoài bảng/hình (≤ 1.800).

## Đối chiếu số định giá với "Số then chốt" của brief (đọc từ post_lock_out.json / r4_output.json / vmkt_kcn_out.json; count = số lần xuất hiện trong .md)
```
tâm trước CK                   51.954  count=3
tâm sau CK                     51.193  count=4
P10 sau CK                     40.006  count=2
P50 sau CK                     50.005  count=1
P90 sau CK                     66.436  count=2
P10 trước CK                   40.600  count=1
P50 trước CK                   50.748  count=1
P90 trước CK                   67.423  count=1
sleeve tâm                     51.789  count=1
Ke 12,3% (trước CK)            55.096  count=2
Ke 13,4%                       52.198  count=2
r 12,5%                        54.538  count=1
r 13,0%                        53.205  count=1
r 14,0%                        50.778  count=1
r 14,5%                        49.670  count=1
sau CK -100bp                  53.739  count=1
sau CK -50bp                   52.426  count=1
sau CK +50bp                   50.034  count=1
sau CK +100bp                  48.943  count=1
V_PE ICB                       78.058  count=1
V_PB ICB                       11.490  count=1
V_PE KCN                       46.460  count=1
quỹ đất = 0                    37.395  count=2
sàn NCI 9,9%                   11.978  count=1
sàn NCI 31% (REPORT §6)         8.256  count=1
mất trọn tạm ứng Δ              2.659  count=2
tín dụng 30% Δ                  4.123  count=2
tín dụng 30% tâm               47.831  count=1
perha Δ                         3.501  count=2
recover 60% Δ                   2.656  count=1
VAT=0 Δ                         2.173  count=2
giá                            41.950  count=11
Ke12,3 vs base %: 6.05
giá/tâm 0.819  %dưới giá sau CK 17.4  CK 1.46  r ngụ ý 18.6  tỷ/ha ngụ ý 3.96
7,40%      count=2
13,5%      count=4
+6,0%      count=2
1,46%      count=2
0,32%      count=1
3,95 tỷ    count=1
18,6%      count=2
7,3×       count=3
8,0×       count=2
13,5×      count=1
0,68×      count=1
15,1%      count=1
4,55%      count=1
+0,52      count=1
635,5      count=5
6.016      count=6
4.223,4    count=2
1.792,4    count=2
890,5      count=3
1.089,5    count=3
4.500      count=6
41.750     count=2
```
Tất cả khớp. Tác động trong bảng "đổi ý" (+724, −800, −770, −4.100) lấy nguyên từ REPORT §9. Số duy nhất ngoài danh sách brief: "+2,1% (ước lượng)" cho hai tháng dòng tiền từ 30/09 — từ tóm tắt phản biện độc lập, gắn nhãn ước lượng. Ba kịch bản theo nhánh đất là phân rã của cùng phân phối đã khoá, không phải số định giá mới. Không in bảng cầu nối cũ→mới, V6, nhãn E15/E16.

## Xem bằng mắt (preview_p01/p06/p07/p08.png, 110 dpi)
- p01: banner + logo, tóm tắt, dòng Ke 12,3% ngay dưới tâm, bảng KPI, hero (ảnh BCTN + KPI + thanh vùng giá); dấu tiếng Việt đúng. "3 điều cần biết" + bảng "đổi ý" ở đầu trang 2.
- p06: bảng cân đối, sự kiện quyền, giá 12 tháng (mốc sự kiện là quan sát).
- p07: trang định giá — football field ba trụ, bảng 3 kịch bản, phân phối kết cục, bảng r, dòng r* + TPCP.
- p08: tornado độ nhạy, trụ 2 V_mkt, trụ 3 định giá ngược + sàn, bảng thông tin chưa công bố.
- Bản đồ (tr.4) nhãn không chồng; khung ảnh 4 ô có nguồn.

## Ghi chú / giới hạn
- Chưa chạy `send_dd_report_email.py --dry-run` (theo brief). Subject đề xuất: xem bàn giao.
- Trang 9 (lịch xúc tác) còn ~1/2 trang trống vì ngắt trang cố định trước Phụ lục A.
- Không có biểu đồ số cổ phiếu/TERP (không áp dụng; cổ tức tiền không đổi số CP).

## Dry-run email (Taylor, 29/11 18:3x ICT)
`send_dd_report_email.py ... --dry-run --html-out SIP_email_dryrun.html` → rc=3, "DRY-RUN: không gửi", images=12, size=12.0MB.
LINT: 2 vi phạm MD_LEDGER_MISMATCH (tâm 51.193 / vùng 40.006–66.436 ≠ sổ SIP#5 54466 / 43257–69818) + 1 cảnh báo SKEPTIC_NOT_CONFIRMED (sổ #5 REFUTED_OPEN).
⇒ Đúng kỳ vọng: sổ CHƯA ghi rev6 (4 job song song, Mike ghi tuần tự từ LEDGER_PROPOSAL_SIP.json: center 51193, zone 40006–66436, FIXED_UNVERIFIED). Phải chạy lại dry-run SAU khi Mike ghi sổ, lint 0 mới được gửi.
