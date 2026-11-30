# DD PVP r6: dựng lại doanh thu và EBITDA đội tàu theo V10 · mốc BCTC 30/09/2026 (lập 01/12/2026)

Mô hình: `calc/model_r6.py` (import nguyên văn mô hình r3 trong `calc/tree/`, chỉ đổi dòng EBITDA đội tàu và thêm trích quỹ; control tái lập tâm r3 23.566 trước CK bằng assert) → `calc/model_r6_out.json`. Giả định khoá trước khi tính: `calc/V10_assumptions.md` (md5 trong `calc/LOCK_r6_pre.txt`). Đơn vị đ/cp, tỷ đồng. 103.702.452 cp. Báo cáo không chứa giá/bội số thị trường của mã.
Khai báo: giả định không chọn theo giá, nhưng người dựng đã thấy giá tham chiếu cũ trong sổ trước khi khoá (không chạy qua `dd_blind_valuer_run`).
Mọi khối không nêu dưới đây giữ như r3 (`../../dd_redo_20261105/PVP/REPORT_r3.md`).

## 1. Kết quả (trước chiết khấu thanh khoản)
| | r3 | r6 |
|---|---|---|
| Tâm kỳ vọng trọng số (270 kết cục) | 23.566 | **23.263** (−1,3%) |
| Nhánh cước xấu / cơ sở / tốt (0,275 / 0,45 / 0,275) | — | 15.239 / 25.284 / 27.978 |

Cầu nối: EBITDA đội tàu dựng từ doanh thu −337; trích quỹ khen thưởng 6 tỷ/năm −308; thuế đội tàu tính theo khấu hao công bố thay lá chắn cố định 25% +341 (sau phản biện r1).
- Tâm @ Ke 12,3% (cùng mô hình, chỉ đổi r): 23.735 đ/cp (+2,03% so với tâm base).
- **Rủi ro số 1:** biên của đội tàu khi cước về mức trước cú sốc. Nhánh cơ sở dùng biên đo 9T/2025 (EBITDA 406 trên doanh thu 668); nếu chi phí 2026 giữ nguyên ở doanh thu đó, tâm −6,5%. Kế đó là dự án mua tàu (−18,3% nếu NPV −30% ở mọi nhánh).

## 2. Doanh thu theo dòng (V10a, b)
| Tỷ đồng | 2025 thực | 9T/26 ×4/3 | Q3/26 ×4 | Kế hoạch 2026 | Cơ sở năm 1 | Cơ sở năm 2+ |
|---|---|---|---|---|---|---|
| Vận tải (đội tàu) | 9T/25 501,1 (×4/3 = 668); cả năm theo mảng: chưa trích | 1.097 | 898 | không công bố theo mảng | **898** | **668** |
| FSO Đại Hùng Queen | 9T/25 182,9 | 237 | 239 | — | theo lịch cam kết hợp đồng (không đổi) | |
| Thương mại LPG (biên ~0) | Q3/25 451,8 | chưa tách | 1.089 | — | không mô hình hoá (lãi gộp Q3 0,06) | |
| Uỷ thác khai thác tàu (biên ~0) | Q3/25 147,3 | chưa tách | 1.120 | — | không mô hình hoá (lãi gộp Q3 0,66) | |
| Tổng doanh thu thuần | 2.405 (BQ cộng 4 quý) | 2.941 | 3.354 | 2.700 (tổng doanh thu; LNTT 270) | — | — |

9T/26 đã đạt 2.206 doanh thu (82% kế hoạch) và 348,9 LNTT (129% kế hoạch). Năm 2026 ước doanh thu vận tải 1.047 nếu Q4 bằng Q3.

**Vì sao cơ sở năm 1 (898) thấp hơn 9T quy năm (1.097):** Q2 (365,5) cao hơn hai quý còn lại (232,6 và 224,4); Q3 là quý gần nhất.
**Vì sao năm 2+ (668) thấp hơn run-rate:** đây là doanh thu của cùng đội tàu trước cú sốc cước (9T/25). Đọc ngành khoá trước 29/10 (`sector_read_oil_gas_shipping_20261029.md`): chỉ số cước dầu thô trung vị −41% tới 31/03/2027 và −61% tới 30/09/2027, nhãn chu kỳ 0,55. BCTC không công bố cơ cấu hợp đồng định hạn/giao ngay nên không quy đổi chỉ số cước sang doanh thu theo từng tàu được (`khong_cong_bo`).
Nhánh xấu: 668 ngay từ năm 1. Nhánh tốt: 1.097 giữ.

## 3. Giá vốn co giãn và biên (V10c, d)
Số đo theo quý 2026 (khấu hao đội tàu ~42,7/quý):

| Quý | Doanh thu | Lãi gộp (biên) | Chi phí tiền mặt | EBITDA (biên) |
|---|---|---|---|---|
| Q1 | 232,6 | 76,0 (32,7%) | 113,9 | 118,7 (51,0%) |
| Q2 | 365,5 | 146,5 (40,1%) | 176,3 | 189,2 (51,8%) |
| Q3 | 224,4 | 70,4 (31,4%) | 111,3 | 113,1 (50,4%) |

Chi phí tiền mặt/quý = 6,4 + 0,465 × doanh thu (khớp 3 điểm, sai số dưới 1 tỷ; ước lượng). Không nhánh nào giữ giá vốn theo số tuyệt đối.

| Nhánh | Doanh thu năm 1 / 2+ | EBITDA năm 1 / 2+ | Biên EBITDA | Biên gộp ngụ ý (sau khấu hao 171) |
|---|---|---|---|---|
| Xấu | 668 / 668 | 332 / 261 | 49,7% / 39,1% | 24,1% / 13,5% |
| Cơ sở | 898 / 668 | 453 / 406 | 50,4% / 60,8% | 31,3% / 35,2% |
| Tốt | 1.097 / 1.097 | 561 / 491 | 51,2% / 44,7% | 35,6% / 29,2% |

Biên gộp ngụ ý chỉ để so với 9T/26 (35,6%) và Q3 (31,4%); mô hình chiết khấu EBITDA.
**Biên cơ sở năm 2+ cao hơn 2026 (60,8% so ~50%):** căn cứ là số đo 9T/2025 của chính đội tàu (lãi gộp 140,7 + khấu hao 164,1; ước lượng phần khấu hao FSO 2025 bằng 2026 = 111,1), khi đó chi phí tiền mặt thấp hơn hẳn (nhiên liệu và tàu thuê ngoài ít hơn). Con số này **đã gồm** trích sửa chữa lớn định kỳ 53,1/9T.
**Trừ sửa chữa lớn năm 2+ ở nhánh xấu/tốt:** từ 2026 không còn trích trước (TT99), nên trừ 70,8/năm (= 53,1 × 4/3). Năm 1 đã có dự phòng 232,9 trừ riêng.
EBITDA bình quân đời (tuổi còn lại 6 năm): 273 / 414 / 502 (r3: 300 / 400 / 550, đặt tay).
**Thuế đội tàu:** 20% × (EBITDA − khấu hao Pacific Era + Pacific Pride 170,9/năm cho tới hết giá trị còn lại 838,2 tỷ tại 30/09/2026); Apollo đã khấu hao hết. Thay lá chắn cố định 25% EBITDA kế thừa từ r1–r3.
**Giá trị thanh lý tàu hiện hữu = 0 trong tâm:** không có trọng lượng tàu rỗng (LDT) hay giá phế liệu có nguồn. Đây là giả định thiên thấp; độ lớn có thể ở §6.

## 4. Dự án mua tàu đặt NPV 0 (V10d)
Danh mục 116 triệu USD ≈ 3.021 tỷ. Để NPV = 0 ở r 13,5% cần dòng tiền sau thuế ~522 tỷ/năm trong 12 năm (EBITDA ~614; 10 năm: ~668; 15 năm: ~564). Đội tàu hiện hữu ở đỉnh 9T/26 đạt EBITDA 561 một năm. Báo cáo khả thi của chính công ty cho tàu Aframax số 2: IRR 7,67% so ngưỡng nội bộ 11%. ⇒ **NPV 0 là giả định lạc quan**; mức −30% chỉ ở nhánh xấu (giữ từ r3, độ lớn là ước lượng).

## 5. ĐHĐCĐ bất thường 30/11/2026
Tra 01/12 ~00:05: website công ty chỉ có dự thảo (đăng 09/11) và bài tin ngày 30/11; **chưa thấy nghị quyết/biên bản đã ký**; cổng HOSE chưa tra được. Bài tin công ty: giữ tổng danh mục 116 triệu USD (1–3 tàu), thông qua dự án 1 tàu dầu thô tối đa 80 triệu USD, không nhắc phát hành cổ phiếu. Theo quy tắc, **không đưa vào base**; độ nhạy nhánh "một tàu" 80 triệu USD: −170 đ/cp (−0,7%).

## 6. Độ nhạy (trước CK; KHÔNG vào tâm)
| Hạng mục | Tâm | Δ |
|---|---|---|
| Doanh thu đội tàu ±10%, chi phí co giãn | 24.562 / 21.963 | ±1.300 |
| Doanh thu ±10%, chi phí cố định | 25.690 / 20.836 | ±2.427 |
| Cơ sở năm 2+ dùng cơ cấu chi phí 2026 | 21.748 | −1.515 |
| Cơ sở giữ Q3×4 cả đời tàu (trừ sửa chữa) | 23.005 | −258 |
| Cơ sở về mức trước sốc từ năm 1 | 23.122 | −141 |
| Không trừ sửa chữa năm 2+ ở xấu/tốt (cận trên của phần trùng với dự phòng 232,9) | 24.166 | +903 |
| **Thanh lý tàu hiện hữu 8 / 13 / 16 triệu USD** (quy mô do phản biện đề xuất, không có nguồn) | 24.218 / 24.815 / 25.173 | +955 / +1.552 / +1.910 |
| Lá chắn thuế cũ 25% EBITDA | 22.921 | −341 |
| Tàu mới NPV 0 mọi nhánh / −30% mọi nhánh | 24.874 / 19.015 | +1.611 / −4.248 |
| Bỏ dòng FSO sau năm 5 | 22.640 | −623 |
| r 12,5% / 13,0% / 14,0% / 14,5% | 23.655 / 23.457 / 23.073 / 22.887 | +1,7% / +0,8% / −0,8% / −1,6% |
| Ke 12,3% / 13,4% | 23.735 / 23.301 | +2,0% / +0,2% |

## 7. Thay đổi hạng mục "tâm điều chỉnh" cũ
`adj.json` 25/11 (22.838) hết hiệu lực: (1) lên đà định kỳ — nay đã nằm trong base (EBITDA cơ sở gồm trích sửa chữa; nhánh xấu/tốt trừ 70,8); (2) nhánh một tàu 80 triệu USD — chờ nghị quyết gốc, chỉ độ nhạy. Hạng mục quỹ (trước là độ nhạy 5% ước đoán) nay vào base theo số công bố: NQ ĐHĐCĐ 23/06/2026 Phụ lục 05, trích 6,0 tỷ cho 2025 (3,0% LNST).

## 8. Bảng điều kiện đổi số (hai chiều)
| Dữ kiện | Chiều lên | Chiều xuống |
|---|---|---|
| BCTC Q4/2026 (~20/01/2027): doanh thu vận tải | ≥ 300: tăng trọng số nhánh tốt (~+1.000, ước lượng) | ≤ 170: cơ sở về mức trước sốc từ năm 1 và thấp hơn |
| BCTC Q4/2026 – Q2/2027: biên đội tàu khi doanh thu giảm | giữ ≥ 55% ⇒ xác nhận cơ sở | ≤ 45% ⇒ −1.515 |
| Nghị quyết gốc ĐHĐCĐ 30/11 | huỷ/hoãn mua: +1.600 (ước lượng) | duyệt 80 triệu USD: −170; có phát hành cổ phiếu: dựng lại |
| Ký thoả thuận mua tàu (giá thật) | giá thấp hơn trần | giá đỉnh, IRR < r: đến −4.248 |
| Phụ lục FSO tới 2036 | ký đúng điều khoản: giữ | ngắn/rẻ hơn: đến −623 |
| Lãi huy động 12T | −50bp: +191 | +50bp: −187 |

## 9. Đối chiếu, 5F, cảnh báo
- `dd_accounting_reconcile --strict` (`calc/reconcile.json`): 0 vi phạm.
- 5F (tái dùng 08/11): NONE.
- So lịch sử 10 năm (hiển thị nội bộ): **TRUNG TÍNH** — phân vị [fade 66, hold 56], N hiệu dụng ≈ 3,0.
- WARNING (không vào tâm): mua tàu lớn so quy mô công ty ở vùng giá tàu cũ cao; giao dịch bên liên quan 63,3% doanh thu 6T không có trần; phụ lục gia hạn FSO chưa ký; đổi Giám đốc/Phó Giám đốc 2026; tỷ lệ tự do chuyển nhượng ~28%.
- Còn mở: nghị quyết gốc 30/11; doanh thu vận tải cả năm 2025 theo mảng; tuổi tàu và cơ cấu hợp đồng; phần 177 tỷ FSO năm 1.

## 10. Sau phản biện vòng 1 (`skeptic/r1.json`: REFUTED, chiều quá thấp). Bản trước phản biện: `REPORT_pre_skeptic.md`
1. **Lá chắn thuế 25% mâu thuẫn khấu hao công bố — nhận, sửa** (số bậc A từ BCTC): +341 đ/cp.
2. **Giá trị thanh lý tàu = 0 — nhận là giả định thiên thấp, không đưa vào tâm:** trọng lượng tàu và giá phế liệu không có trong tài liệu công ty và chưa có nguồn nào được kiểm; theo quy tắc, dự phóng không có cơ sở thì chỉ độ nhạy (+955 đến +1.910). Kích hoạt đưa vào: có LDT từ đăng kiểm/công bố công ty và giá phá dỡ có ngày.
3. Chưa làm: doanh thu vận tải cả năm 2025 theo mảng; ý kiến kiểm toán 2025 chưa trích lại; phần trùng giữa dự phòng sửa chữa và khoản trừ năm 2+ (cận trên +903).
