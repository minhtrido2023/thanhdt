# DGC r5: dựng lại doanh thu 2027–28, biên gộp, SG&A và Nghi Sơn (job Taylor_20261129_150122, 29/11/2026)

Mốc dữ liệu là 30/09/2026, as-of 29/11. Định giá không nhìn giá thị trường; giá chỉ dùng cho nhãn ở §6. Vụ án chỉ là WARNING. r = 13,5%, g = 3% giữ nguyên. Bản này **chưa qua phản biện độc lập** và **chưa ghi sổ**.
Tái lập: `DD_R_ASOF=2026-11-29 $DNA_PYEXE rev_r5/model_r5.py` → `model_r5_out.json`. Giả định và nguồn nằm trong `assumptions_r5.json`. Mô hình import r4b/r3b, không sửa file cũ.

## 1. Kết luận

| | r4b (sổ đề xuất rev5) | **r5** |
|---|---|---|
| Tâm sau CK 0,79% | 40.127 | **45.078 (+12,3%)** |
| P10 / P50 / P90 sau CK | 31.923 / 39.745 / 48.003 | **36.960 / 45.040 / 53.106** |
| Tâm trước CK | 40.446 | 45.436 |

**Giả thuyết của user đứng được về doanh thu.** Kịch bản cơ sở cho thấy:
- Doanh thu thuần 2027 là **10.046 tỷ**, gồm phần lõi 9.486 và Nghi Sơn 560.
- So với 2026E (9.508): **+5,7%**. So với kế hoạch 2026 (10.100): **−0,5%**, gần như bằng.
- So với thực hiện 2025 (11.262): **−10,8%**.
- Năm 2028 đạt 10.396 tỷ.

Mức 9.261 cũ thấp hơn cả tốc độ chạy thực tế: Q3×4 = 9.878. Lý do là dòng "khác" chỉ để 1.400, trong khi 9T/2026 ngầm định khoảng 1.750/năm.

**Thay đổi lớn nhất không nằm ở doanh thu mà ở biên gộp** (+5.066 đ/cp). r4b giữ giá vốn cố định 7.452 (= giá vốn Q3×4 − 400 dự phòng) trên doanh thu đã hạ còn 9.261. Cách làm đó coi toàn bộ phần doanh thu bị cắt là mất trắng lợi nhuận gộp, nên biên còn 19,5%. Biên thực đo, bỏ dự phòng, khi đã đóng mỏ là:
- 9T/2026: **23,56%**
- Q3/2026: **24,6%** (100% quặng nhập)

Như vậy lợi nhuận gộp cơ sở 2027 của r4b (1.809) thấp hơn **19%** so với 2026E (2.227). Không có dữ kiện nào cho thấy 2027 tệ hơn 2026 trong cùng trạng thái đóng mỏ. r5 cho 2.248, tức đi ngang so với 2026E.

## 2. Doanh thu theo dòng, 2025A / 2026E / 2027–28 (tỷ đồng, kịch bản cơ sở, nhánh khai trường DỪNG)

| Dòng | 2025A [A] | 2026E | 2027 | 2028 | Cơ sở 2027 |
|---|---|---|---|---|---|
| Phốt pho vàng P4 | 5.499 | 5.664 | 5.747 | 5.747 | 52 kt (Q2 đo 12,9 kt × 4 [B]) × 4.202 $/t × 26.300. Giá = 4.631 $ (Q2 đo) × spot SunSirs Q4/Q2 (28.224/31.105 CNY) |
| TPA = "Axit H3PO4 85%" | 1.270 | 1.981 | 2.039 | 2.039 | 68 kt × 1.140 $ (Q2 đo 17,2 kt × 1.140 [B]) |
| Khác | 4.493 | 1.862 | 1.700 | 1.700 | [UL] TB của Q2 đo 316×4 = 1.264 và Q3 phần dư 546×4 ≈ 2.180 |
| — chuỗi dùng quặng (DAP/MAP/DCP/phân lân/NPK/MCP) | 3.645 | | | | Q2/2026 mảng khác −65% YoY [B] |
| — ngoài quặng (cồn 226, ắc quy 192, tẩy rửa, bột giặt…) | 849 | | | | |
| **Lõi** | **11.262** | **9.508** | **9.486** | **9.486** | r4b: 9.261 / 9.403 |
| Nghi Sơn | 0 | ~0 | 560 | 910 | 1.400 ở 100% [UL] × tải 40%/65% (DSC: 30% năm 2027) |
| **Tổng doanh thu thuần** | **11.262** | **9.508** | **10.046** | **10.396** | Thấp 8.893 / cao 11.269 (2027) |

- Phân loại TPA: "Axit H3PO4 85%" trong BCTN là axit nhiệt (TPA). TPA Q2/2025 theo DSC là 301 tỷ/quý, khớp 1.270/4. Axit ướt WPA năm 2025 chỉ 0,22 tỷ. Dòng TPA của r7 chính là dòng này.
- 2026E = 9T thực 7.009,46 (BCTC) + Q4E 2.498 [UL: P4 13 kt × spot hiện tại, TPA như Q2, khác như Q3]. Mức này bằng **94% kế hoạch 10.100**.
- ⚠️ Tờ trình ghi "Tổng doanh thu hợp nhất". Nếu khoản này gồm cả doanh thu tài chính (~770/năm), DT thuần theo kế hoạch chỉ ~9.330. DSC dùng 10.100 làm mẫu số cho DT thuần (4.540 = 45%), nên tôi coi đó là DT thuần.

**Vì sao 2027 vẫn thấp hơn 2025 (định lượng, −1.776 phần lõi):**
1. Chuỗi phân bón/DCP dùng quặng: từ 3.645 xuống phần lớn trong 1.700 → khoảng **−2.400 đến −2.800**. Q2/2026 mảng khác chỉ 316/quý, −65% YoY. Đây là hệ quả trực tiếp của việc đóng khai trường 25/19B.
2. TPA: **+770**.
3. P4: **+250**. Giá +5,6% bù cho sản lượng 52 kt so với ~54 kt năm 2025.

Nếu khai trường mở lại (nhánh w = 0,5, cách B), chuỗi phân bón sẽ hồi về doanh thu. r5 không cộng phần doanh thu này: nhánh mở lại vẫn chỉ cộng +500 lợi nhuận gộp năm 2028, đúng quyết định cách B của user ngày 08/11.

## 3. Biên gộp, SG&A, EBIT (lõi, bỏ dự phòng môi trường — dự phòng nằm ở trục riêng)

| Cơ sở | 2026E | 2027 r4b | **2027 r5** | 2028 r4b | **2028 r5** |
|---|---|---|---|---|---|
| Lợi nhuận gộp | 2.227 | 1.809 (19,5%) | **2.248 (23,7%)** | 1.951 (20,7%) | **2.343 (24,7%)** |
| SG&A | 539 | 520 | 538 (5,67% DT, tỷ lệ 9T [A]) | 520 | 538 |
| EBIT lõi | 1.688 | 1.289 | **1.710** | 1.431 | **1.805** |

Kịch bản thấp/cao giữ đúng chênh biên của r7 (−2,0/+1,5pp năm 2027). EBIT 2027: thấp 1.374, cao 2.048.

Biên theo dòng được hiệu chỉnh khớp lợi nhuận gộp 9T bỏ dự phòng (1.651,19):
- "Khác": 10% [UL].
- P4 + TPA: 26,7%.
- Tách 9T theo dòng: Q2 lấy số DSC; Q1 và Q3 là [UL] (P4 13 kt × spot quý, TPA 15/17,2 kt). Phần "khác" lấy phần dư: Q1 443 / Q2 327 / Q3 546.

Đầu vào hiện tại so với TB 9T: lưu huỳnh (TE) Q4 5.927 so với Q2–Q3 7.541/8.794 CNY, tức giảm; than cốc và NH3 Q4 tăng 5–10%. Biên 9T vẫn được giữ, không cộng thêm lợi ích từ lưu huỳnh. Bước +1pp năm 2028 của r7 được giữ nguyên.

LNST hợp nhất chỉ dẫn [UL], không dùng để định giá vì định giá tính tiền theo số dư:

| | 2026E | 2027 | 2028 |
|---|---|---|---|
| Không trừ dự phòng | 1.878 | 2.034 | 2.320 |
| Trừ dự phòng 100/quý | 1.778 | 1.634 | 1.920 |

So với kế hoạch 2026 là 1.600.

## 4. Nghi Sơn thành dòng riêng
- Văn bản gốc: NQ HĐQT 34/2026 (p02–03) gồm 151 kt/năm (NaOH 50, HCl 15, PAC 30, hợp chất Cl 46, H3PO3/H3PO4/PCl3/PCl5 10). Chạy thử Q4/2026, vận hành xút + PAC Q4/2026, **toàn bộ dự án Q1/2027** (tiến độ cũ là Q1/2026). Tổng vốn 2.400 (Tờ trình 05/2026); XDCB 30/09 là 1.408,8 ⇒ **capex còn lại 991,2**. Tiến độ thực: quét CBTT ngày 29/11 (`inputs/legal_scan_20261129.md`) có CBTT mới nhất về Nghi Sơn là 16/10 (kéo dài thời gian đầu tư), chưa có tin vận hành. Cũng trong lần quét này: NQ HĐQT 09/06 thông qua chủ trương chuyển nhượng Nhà máy Cồn (doanh thu cồn 226 năm 2025, nằm trong dòng "khác").
- Mô hình [UL]:
  - Doanh thu 1.400 ở 100% tải; tải 40% / 65% / 80% (ổn định).
  - Định phí tiền mặt 120; khấu hao 160 (2.400/15); SG&A 5%.
  - Vốn lưu động 15% doanh thu; thuế 15%.
  - Capex còn lại chi trong Q4/2026.
- **Bỏ khoản cộng sổ sách 1.408,8**, thay bằng PV dòng tiền (đã trừ capex còn lại), để không đếm đôi. Biên đóng góp được **hiệu chỉnh để NPV = 0 trên tổng vốn 2.400** (luật 20). Δ tâm = +5 (chỉ do đường r ±50bp).
- ⚠️ **Phát hiện:** để NPV = 0 với doanh thu 1.400 ở 100%, Nghi Sơn cần **biên EBIT ổn định 42%, ROIC 16,7%**. Với biên kiểu CSV (12%), PV = **−507** (thay vì +1.408,8) ⇒ tâm **40.218 (−4.860)**. Có hai khả năng: doanh thu đầy tải ước thấp, hoặc giá trị sổ sách đang cao hơn giá trị kinh tế. Tôi không đổi base vì biên CSV chưa phải cơ sở độc lập đủ mạnh (tài sản đã khấu hao, cơ cấu sản phẩm khác), nhưng đây là **rủi ro giảm lớn nhất** của r5. Cần số vận hành Q1–Q2/2027 để chốt.

## 5. Cầu nối 40.127 → 45.078 (sau CK; cộng dồn theo thứ tự)

| Bước | Tâm sau CK | Δ |
|---|---|---|
| r4b, tắt mọi thay đổi (selfcheck = 40.127, 810/810 kết cục khớp từng số) | 40.127 | |
| s1 Doanh thu dựng lại theo dòng; giá vốn co giãn theo doanh thu ở % biên R2 cũ | 40.260 | +133 |
| s2 Biên theo dòng neo 9T/2026 bỏ dự phòng (thay giá vốn cố định 7.452) | 45.327 | **+5.066** |
| s3 SG&A theo tỷ lệ 5,67% doanh thu | 45.073 | −253 |
| s4 Nghi Sơn DCF (NPV = 0 hiệu chỉnh) thay sổ sách 1.408,8 | **45.078** | +5 |

Độ nhạy (sau CK; bậc C, không vào tâm):

| Biến thể | Tâm |
|---|---|
| Biên % R2 cũ + phần còn lại r5 | 40.012 |
| Biên neo Q3 (24,6%) | 47.169 |
| Biên "khác" 0% / 20% | 45.200 / 44.957 |
| Giá P4 = TB 9T | 44.939 |
| P4 48 kt | 44.427 |
| "Khác" = Q2 × 4 | 44.925 |
| **Nghi Sơn biên CSV 12%** | **40.218** |
| Ramp DSC 30/55/80% | 44.744 |
| Trọng số kịch bản 0,3/0,5/0,2 | 44.586 |
| Mở lại w = 0 | 44.777 |
| Dự phòng lặp vĩnh viễn chắc chắn | 40.288 |
| [C] Mở lại có biên ~5 năm | 47.567 |
| Trục pháp lý (WARNING) | 42.151 |

Theo r (trước CK): ±50bp → 46.514 / 44.398; ±100bp → 47.696 / 43.449. Ke 12,3%: 48.196; Ke 13,4%: 45.630.

## 6. Sau khoá (giá chỉ để gắn nhãn)
Giá DNSE 30.000 (27/11, như r4b) < P10 36.960 ⇒ **DƯỚI vùng**: thấp hơn P10 18,8%; 0,2% trọng số kết cục nằm dưới giá; giá/tâm = 0,666. Nhãn không đổi so với r4b; khoảng cách rộng hơn.

## 7. Lỗi/vấn đề thấy được, KHÔNG tự sửa
- r, g: không thấy lỗi.
- **Nghi Sơn đang bị nhân (1 − S_EQ)** từ r2, dù DGC sở hữu 100% (công ty TNHH MTV). Sửa sẽ được +110 đ/cp (biến thể `ns_full_own`). Chưa áp, chờ phản biện.
- KTPL 6,07% chỉ trừ trên lõi, không trừ trên dòng Nghi Sơn. Ở NPV = 0 thì ảnh hưởng không đáng kể.
- SH_R2 (`base_r3b/model_r3.py`) tính một lần lúc import từ doanh thu cơ sở cũ. r5 không dùng lại SH_R2 cho nhánh mới, chỉ dùng ở bước s1.

## 8. Điểm yếu (cho phản biện)
1. **s2 chiếm gần hết mức tăng.** Nó dựa trên giả định biên 9T/2026 bền trong trạng thái đóng mỏ. Quý thấp nhất (Q2) có biên bỏ dự phòng 23,0%. Cũng chưa loại trừ khả năng tồn kho giá thấp (quặng tự khai cũ) đã đỡ biên 9T: tồn kho nguyên liệu giảm 122 trong Q3.
2. Tách Q1/Q3 theo dòng là [UL], chỉ Q2 có số đo (DSC). Phần "khác" và biên P4+TPA phụ thuộc vào cách tách này.
3. Nghi Sơn: doanh thu 1.400 [UL], và biên hiệu chỉnh 42% là bất thường (§4).
4. Giá P4 neo spot hiện tại với hệ số DGC/spot của Q2.

Sửa file: chỉ tạo mới trong `rev_r5/`. Không ghi sổ, không sửa Sheet, không gửi email.
