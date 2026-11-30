# Bước 0 (V10) — PVP, SIP, TCH (30/11/2026 ~23:35 ICT, fork, mù giá, không chạy định giá)
Đường dẫn tương đối `agents/Taylor/research/`. File `calc` PVP/TCH đã bị trim khỏi git: đọc bản khôi phục `git archive 14ad1c925^` (ở /tmp).

| Mã | Kết luận | Tâm sổ | Việc cần theo dõi |
|---|---|---|---|
| PVP | KHÔNG ÁP (không có dòng doanh thu/giá vốn) | 23.099 | NQ ĐHĐCĐ 30/11: cần bản gốc rồi ra rev; EBITDA 400 thấp hơn run-rate |
| SIP | ĐẠT | 51.193 | Thiếu bảng 5 cột (bổ sung ở rev sau) |
| TCH | KHÔNG ÁP | 15.864 | Chưa kiểm báo cáo soát xét 6T FY26 đã ra chưa |

## PVP
Nguồn: dd_redo_20261105/PVP/calc/model.py (hằng SCN), calc_r3/pvp_r3.py (parts), REPORT_r3.md §2-3; rev sổ = dd_recheck_20261124w2/PVP (không làm lại mô hình).
- (a) Không có dòng doanh thu. Tương đương là EBITDA đội tàu 300/400/550 (model.py SCN, gắn "ước lượng", từ vòng 05/11, giữ nguyên qua r3 và recheck). 9T26 năm hoá 561 (REPORT.md:28 của redo). Q3×4 ≈ 452 (ước lượng của tôi: LN gộp vận tải Q3 70,4 + KH Era+Pride 9T/3 = 42,7; dd_PVP_20261029/REPORT.md:53). Cơ sở 400 thấp hơn cả hai; lý do là dự báo BDTI -41..-61% (Bobby) + "đỉnh chu kỳ", không có phép quy đổi định lượng BDTI -> EBITDA.
  Độ nhạy (ước lượng, từ parts_by REPORT_r3 §2: PV đội tàu 1.340,5 tỷ ở EBITDA 400, n=6, CK 1,98%): ~+32 đ/cp mỗi +1 tỷ EBITDA áp đều. Mức 452 => ~+1,7k; mức 561 => ~+5,1k. Chiều LÊN.
- (b) Không có bảng 5 cột. (c) Không áp. (d) Không có bước biên. Tàu mới NPV 0 ở nhánh cơ sở/tốt: không in EBITDA/EBIT/ROIC ngụ ý cần đạt ở r 13,5%, trong khi IRR công ty 7,67% < IRRmin 11%. Biến thể -30% vô điều kiện = 18.935 (-18%) (REPORT_r3 §3, đã đo). Chiều XUỐNG; đã được skeptic phán xử.
- (e) r: effective_deposit_rate 30/11 = 7,40% = neo => r 13,5% không đổi. Không terminal. D3 lên đà nằm ở tâm điều chỉnh (22.838, dd_PVP_aframax_20261125/adj.json), không ở base.

### NQ ĐHĐCĐ bất thường 30/11
- Báo chí: ĐÃ HỌP và thông qua. tinnhanhchungkhoan.vn post402346, đăng 30/11 12:30 (đọc qua web-fetch): giữ danh mục 116 tr USD (1-3 tàu); chủ trương + BCNCKT tàu dầu thô <=120k DWT, TMĐT <=80 tr USD; vay <=70%; 2026-2027. Bài KHÔNG nhắc phát hành cổ phiếu; không có tỷ lệ biểu quyết. Ước cả năm của Chủ tịch: DT gần 2.900 tỷ, LNTT 405-410 tỷ (KH 270).
  https://www.tinnhanhchungkhoan.vn/dhdcd-bat-thuong-pvtrans-pacific-pvp-du-kien-loi-nhuan-truoc-thue-tren-400-ty-dong-nam-2026-post402346.html
- Văn bản gốc NQ/BB: CHƯA thấy lúc ~23:31 ICT trên pacificshipping.vn (trang chủ, /co-dong, /dai-hoi-co-dong, /co-dong/tai-lieu-dhdcd-bat-thuong-nam-2026: chỉ có dự thảo + thư mời; /cong-bo-thong-tin trả 404) và qua 1 lượt WebSearch. Chưa tra cổng HOSE.
- Hàm ý: dd_PVP_aframax_20261125/REPORT.md §4 khoá sẵn: NQ thông qua nguyên dự thảo => rev mới tâm 22.932 (-0,72%), vùng 13.363-30.338. Chờ bản gốc (bậc A); đây không phải dựng lại V10.

## SIP — ĐẠT
Nguồn: dd_SIP_20261129/REPORT.md, calc/model_r4.py, calc/base_r3/model_core.py, inputs/notes_read_q3_2026.md; skeptic/r1.json = CONFIRMED (disclosure_gap HIGH). Chạy trước V10.
- (a) Lõi là LN gộp trừ đất (836,4 tỷ 9T26) x 4/3 = 1.115, SG&A 108,4 x 4/3 = 144,5, đặt phẳng vĩnh viễn (model_core.py: gp, sga, k=4/3). Lấy từ BCTC Q3/26, không kế thừa số cũ; bằng run-rate 9T theo cách dựng. Run-rate riêng Q3 của lõi: chưa đo (không tách LN gộp đất Q3).
  Lưu ý nhỏ: SG&A năm hoá 144,5 < FY25 172,2 (CPBH 75,7 + QLDN 96,5); dùng mức FY25 => ~-0,6k (ước lượng, chiều XUỐNG). LDLK năm hoá 63,7 > FY25 38,9 (cùng chiều xuống, chưa tính).
- (b) THIẾU bảng 5 cột (REPORT không có; KH 2026 của DN chưa đối chiếu). Lỗi trình bày, không tự đổi tâm.
- (c) Không giữ giá vốn tuyệt đối (mô hình ở cấp LN gộp). Biên: x1 = 9T26 15,3% (p 0,65), x0,9457 (p 0,35) quy về trung bình, có số 2019-25 (REPORT §1).
- (d) Không có bước biên theo năm. Dự án KCN mới NPV0 theo sổ (thu hồi vốn), không giả định biên EBIT.
- (e) r 13,5% đúng neo (đo lại 30/11: 7,40%). Không thấy tham số nền bị phủ trong các mục đã rà.

## TCH — KHÔNG ÁP
Nguồn: dd_redo_20261105/TCH/calc_r3b/tch_r3b.py + assumptions_r3b.json, REPORT_r3b.md, ERRATA_final_20261109.md; rev sổ = dd_recheck_20261124/TCH.
- NAV quỹ đất: sổ sách + thặng dư backlog + đất chưa bán (nav() trong tch_r3b.py); không dự báo doanh thu theo năm => (a)(b) không áp.
- (c) Giá vốn đi cùng doanh thu (thặng dư = giá vốn x s(g); chi phí còn lại k x C). Biên 51,9% = 6T FY26 tới 30/9 (kỳ mới nhất, chưa soát xét); kiểm toán FY24/25 42,7% => song song 13.642 (-14%), đã công bố.
- (d) Không có bước biên; quỹ đất mới NPV0.
- (e) r không đổi; CK holding 0% vs dải 0..+20% đã ghi ở recheck 24/11 (+20% => 14.294). CHƯA KIỂM hôm nay: báo cáo soát xét 6T FY26 (điểm mở lớn nhất) đã công bố hay chưa.
