# FPT — Định giá mù giá, cập nhật r4 (mốc dữ liệu 30/09/2026, as-of 29/11/2026)

Mô hình `calc/model_r4.py` import gói khoá `calc/base_r3/` mà không sửa (md5 `fpt_r3_core.py` ghi trong file khoá), kết quả ở `calc/model_r4_out.json`. Đơn vị là đ/cp, tính trước chiết khấu thanh khoản; chiết khấu này tính ở bước riêng sau khoá. Mô hình không dùng thị giá, vốn hoá, bội số giao dịch hay khối lượng của FPT. Giá trị phần sở hữu FTEL/FRT theo giá niêm yết của chính hai đơn vị đó (cấu trúc SOTP r3).

## 1. Tóm tắt

| | đ/cp |
|---|---|
| **Tâm kỳ vọng có trọng số (r4)** | **51.113** |
| Tâm @ Ke 12,3% (cùng mô hình, chỉ đổi r): **54.148 đ/cp (+5,9% so với tâm base)** | (E15) |
| P10 / P50 / P90 (mức kết cục, n = 1.080) | 40.136 / 51.839 / 61.122 |
| Tham số trung tâm (CO_SO, conv 0,75, g 4%, FRT 0, LK khác 0, trung bình hai nhánh ESOP) | 51.286 |
| Nhánh ESOP không gia hạn / gia hạn vô hạn (w = 0 / 1) | 52.379 / 49.848 |
| r3 (khoá 09/11, tâm trước CK) | 57.420 |

- **r = 13,5%.** Lãi huy động 12T hiệu dụng (`deposit_rate_vn.effective_deposit_rate`) tại 29/11 là **7,40%**, bằng max(Big-4 12M 6,8% [chuỗi cập nhật 16/11], CCTG 12M 7,4% [hiệu lực 02/11]). Mức neo ngày 03/11 cũng là 7,40%, nên Δr = 0. File khoá ghi ngày lãi suất 16/11.
- **So với r3: −6.307 đ/cp (−11,0%).** Khoảng 70% mức giảm đến từ ba khoản trừ bậc A mà r3 chưa có: cổ tức 1.000 đ đã qua GDKHQ (−1.000), số dư quỹ KTPL (−783) và dòng trích KTPL tương lai (−2.565). ESOP góp −2.034, trong đó đợt đã duyệt khoảng −770 và nhánh gia hạn bậc B phần còn lại. Hai bước làm tăng: giá trị FTEL/FRT ngày 27/11 (+212) và XDCB khác (+188).
- **Pháp lý** (FTEL/Bộ Công an, chuyển giao vốn Nhà nước) là **WARNING**, nằm ngoài base. Quét 01–29/11 không thấy văn bản mới.
- **Kiểm toán FY2025** (PwC, HAN 4324, 19/03/2026): chấp nhận toàn phần, **có đoạn "Vấn đề cần nhấn mạnh"** về cơ sở hợp nhất FTEL tới 31/12/2025 (BCTC HN 2025 p07). ITEMS #10 trước đây ghi thiếu đoạn này. Nó không đổi số; trong file khoá ghi `unqualified_with_emphasis`.

## 2. Cầu nối r3 → r4 (tâm trước CK, đ/cp; mỗi bước cộng dồn trên toàn lưới)

| Bước | Tâm | Δ | P10 / P90 |
|---|---|---|---|
| s0 Control: `fpt_r3_core.control()` assert tâm r3 ở cấu hình gốc (r 13,5%, FOX/FRT r3) | 57.419,98 | — | 45.355 / 68.596 |
| s1 r tại 29/11 (7,40% = neo) | 57.420 | 0 | 45.355 / 68.596 |
| s2 Phần sở hữu FTEL 18.215,2 / FRT 12.150,2 tỷ ngày 27/11 (r3: 18.147,8 / 11.817,3) | 57.632 | +212 | 45.549 / 68.798 |
| s3 A4: cổ tức 1.000 đ/cp (NQ HĐQT 02.10-2026; chốt 30/11, GDKHQ 27/11, trả 10/12). Trừ 1.885,7 tỷ khỏi tiền ròng 30/09 | 56.632 | −1.000 | 44.549 / 67.798 |
| s4 Trừ số dư quỹ KTPL mã 323: 1.476,9 tỷ (Q3HN p05) | 55.849 | −783 | 43.766 / 67.015 |
| s5 Trích KTPL hằng năm: k × PV(NOPAT không tái đầu tư), k = 510,17/9.376,13 = 5,44% | 53.284 | −2.565 | 41.870 / 63.848 |
| s6 ESOP: các đợt đã duyệt vào base, gia hạn là nhánh w = 0,5 | 51.250 | −2.034 | 40.137 / 61.372 |
| s7 Lãi liên kết Q4/25 = 673,9 thay 600 (bậc B, ITEMS #5) | 50.925 | −324 | 39.943 / 60.938 |
| s8 XDCB "công trình khác" 371,1 tỷ cộng theo sổ (V4a, Q3HN p37) | **51.113** | +188 | 40.136 / 61.122 |

**s5, cách tính.** Khoản trừ bằng k nhân giá trị hiện tại của toàn bộ NOPAT lõi khi KHÔNG tái đầu tư: conv = 1 cho cả 5 năm và terminal, cùng r, g1 và gT của từng ô lưới. Không nhân (1−k) vào dòng tiền sau tái đầu tư. Lý do: quỹ được trích trên lợi nhuận, không trích trên phần tiền còn lại sau đầu tư. Số dư (s4) và dòng trích tương lai (s5) là hai thứ khác nhau, nên không bị đếm hai lần. Với k = 5,44%, khoản trừ tại tham số trung tâm là −2.560 đ/cp. k là **cận trên**: số 510,17 tỷ gồm cả quỹ trích tại FTEL năm 2025 (khi còn hợp nhất), và 9T/2026 không có dòng trích nào (Q3HN p43, EPS p46 "-"). Độ nhạy: k/2 cho 52.325 (+1.212), k = 0 cho 53.537 (+2.424).

**s6, công thức chuyển giao giá trị ESOP (phát hành ở mệnh giá P0 = 10.000 đ).** Mỗi đợt t phát hành n_t = s_t × N cổ phiếu mới; công ty thu P0·n_t, người nhận được n_t·(V_t − P0), với V_t = V0·(1+g)^t. Giải điểm bất động cho giá trị mỗi cổ phiếu hiện hữu:

  V0 = (E + P0·Σ n_t·d_t) / (N0 + Σ n_t·(1+g)^t·d_t),  d_t = (1+Ke)^−t

Trong đó E là giá trị vốn chủ SOTP, N0 = 1.885,73 triệu cp, g = gT của từng ô lưới. Phát hành sau BCTC kiểm toán năm, nên t = 0,55 + i năm tính từ 29/11.
- *Base, các đợt đã duyệt (bậc A/B):* ESOP Level 3+ 2026–2028: 0,5% × 3 đợt (2027, 2028, 2029; AGM p07, mức trần lấy làm mức thực vì đợt 2026 là 0,499%). ESOP QLCC 2026–2030: 4 đợt còn lại × 0,135%/năm (khung ≤ 0,25%/năm, tổng ≤ 1%, NQAGM p11; mức thực 2026 0,135% theo E0519 p05). Tác động ≈ −769 đ/cp tại tham số trung tâm.
- *Nhánh gia hạn (bậc B):* lịch sử cho thấy chương trình được gia hạn liên tục (2023–2025, rồi 2026–2028). Nhánh này giả định L3+ 0,5%/năm từ 2030 và QLCC 0,135%/năm từ 2031, kéo dài vô hạn; tổng thêm ≈ −2.597 đ/cp tại tham số trung tâm. Trọng số w = 0,5, vì có lịch sử gia hạn nhưng quy mô và thời hạn vô hạn không có văn bản nào. Nhánh này nằm trong lưới phân phối (×2 nhánh), không phải độ nhạy.
- Theo VAS, ESOP phát hành ở mệnh giá không ghi chi phí vào LNST. Vì vậy trừ pha loãng ở đây không đếm trùng với NOPAT.

**s7.** Lãi LK Q4/25 theo phạm vi mới là `khong_cong_bo` (searched: thông cáo KQKD 9T p02-04, NQ ĐHĐCĐ, Q3HN p08). Số dùng là ước bậc B: FTEL 403,9 + FRT 134,7 + liên kết khác 135,3. Lãi LK lớn hơn thì lõi TTM nhỏ hơn, nên giá trị giảm: giá trị FTEL/FRT đã tính theo giá niêm yết, còn phần lãi LK bị loại khỏi lõi.

**Thành phần tại tham số trung tâm (đ/cp, trước ESOP):** lõi DCF 33.828; dòng KTPL −2.560; FTEL 9.660; FRT 6.443; LK khác 795; TPB/FTS 501; XDCB GD 403 + khác 197; tiền ròng 6.487; CĐKKS −618; cổ tức phải trả −1.000; số dư KTPL −783. LNST lõi TTM = 6.631,2 tỷ.

## 3. Lãi suất chiết khấu: neo, độ nhạy, dải Ke

Neo: r = 13,5% tại 03/11/2026, khi lãi huy động hiệu dụng 7,40%. Công thức r_mới = 13,5% + β × Δ, base β = 1.

| Δ lãi huy động | r (β 1) | Tâm β = 1 | so base | Tâm β = 0,5 | so base |
|---|---|---|---|---|---|
| −100bp | 12,5% | 53.606 | +4,9% | 52.317 | +2,4% |
| −50bp | 13,0% | 52.317 | +2,4% | 51.705 | +1,2% |
| 0 | 13,5% | 51.113 | — | 51.113 | — |
| +50bp | 14,0% | 49.990 | −2,2% | 50.542 | −1,1% |
| +100bp | 14,5% | 48.938 | −4,3% | 49.990 | −2,2% |

Dải Ke nội địa (β 1,1: 12,3–13,4%; dải rộng 10,5–14,0%), r cố định:

| Ke | Tâm | so base |
|---|---|---|
| 10,5% (dải rộng) | 59.797 | +17,0% |
| **12,3% (E15)** | **54.148** | **+5,9%** |
| 13,4% | 51.348 | +0,5% |
| 13,5% (base) | 51.113 | — |
| 14,0% (dải rộng) | 49.990 | −2,2% |

Khoảng 43% giá trị tại tham số trung tâm (FTEL/FRT niêm yết, tiền ròng, các khoản theo sổ) không phụ thuộc r, nên độ nhạy theo r chỉ ở mức vừa phải.

## 4. Đánh giá hai chiều g / conv / capex (ITEMS #1, #7, #9)

- **g CƠ SỞ 9% (giữ).** Chiều lên: LNST mẹ 9T/26 tăng 13,3%, LNTT 17,0%, khối Công nghệ LNTT 16,6%, ký mới CNTT nước ngoài 23,1% (KQ9T p02-03); kế hoạch LNTT 2026 +15% (NQAGM p02). Chiều xuống: đọc ngành mù 01/11 xếp outsourcing STRUCTURAL bất lợi 0,45 (AI giảm người-tháng, xói giá tái ký) / CYCLICAL 0,45; khối GD/ĐT/Khác DT −3,1%, phần tăng LNTT chủ yếu đến từ liên kết, vốn đã được định giá riêng. Một năm tăng trưởng không đủ cơ sở bậc A/B để nâng g 5 năm. Kịch bản TOT (14%) đã chứa đà hiện tại với trọng số 0,275, và trục dg ±1pp đã phủ phần còn lại. Độ nhạy chỉ để tham khảo, không vào tâm: g1 CO_SO 12% cho 52.777 (+1.663); 6% cho 49.610 (−1.503); mọi kịch bản +3pp cho 54.739 (+3.625).
- **conv CƠ SỞ 0,75 (giữ).** Conv FY25 0,60 còn gồm FTEL (viễn thông/TTDL thâm dụng capex). Conv 9T/26 −0,12 gồm capex khuôn viên tăng trưởng, là phần NPV 0 đã cộng theo sổ. Trục ±0,2 phủ 0,55–0,95. Không có cơ sở để dời.
- **Capex tăng trưởng (ITEMS #1, bậc A).** Kế hoạch 7.200 tỷ năm 2026, Trung tâm AI hơn 4.300 tỷ, góp 1.000 tỷ vào Hạ tầng CN số; cam kết vốn đã ký 755,7 tỷ tại 30/06 (BN p59). Tất cả là growth ⇒ NPV 0 (V4a): phần đã chi cộng theo sổ (XDCB 1.131,0 tỷ), phần còn phải chi không trừ. **Capex tuân thủ (D3)** không nhận diện được; nợ tiềm tàng hoàn nguyên đất thuê không có số (BN TM38) ⇒ chỉ độ nhạy (§5).
- **Không đếm hai lần:** dòng KTPL (s5) tính trên NOPAT; ESOP (s6) tính trên số cổ phiếu; tiền khách ứng trước không trừ ở base.

## 5. Độ nhạy bậc C và các bản song song (không vào tâm)

| Biến thể | Tâm | Δ base | P10 / P90 |
|---|---|---|---|
| [C] Chặn RONIC 5 năm ở ROIC5Y 17,7% (conv ≤ 1 − g1/ROIC) | 46.382 | −4.731 | 40.136 / 50.911 |
| [C] Chặn RONIC 5 năm ở Ke (conv ≤ 1 − g1/Ke) | 44.812 | −6.302 | 40.136 / 48.732 |
| [C] Trừ tiền khách ứng trước 2.370 tỷ (hằng số r3) | 49.912 | −1.201 | 38.901 / 59.950 |
| [C] Trừ đủ mã 312 + 319 + 337 = 3.199,3 tỷ | 49.492 | −1.622 | 38.469 / 59.529 |
| k KTPL = 2,72% (k/2) / k = 0 | 52.325 / 53.537 | +1.212 / +2.424 | |
| Lãi LK Q4/25 = 600 / 740 | 51.438 / 50.823 | +324 / −290 | |
| [C] Capex tuân thủ D3 một lần 100 / 500 / 1.000 tỷ | 51.063 / 50.860 / 50.607 | −51 / −253 / −507 | |
| ESOP gia hạn w = 0 / w = 1 | 52.379 / 49.848 | ±1.266 | |
| Trọng số kịch bản 0,35/0,45/0,20 · 0,20/0,45/0,35 | 49.710 / 52.517 | ∓1.404 | |
| [C] Dự phòng phải trả 322 (289,6) + 343 (503,8) trừ toàn bộ (ước tay, không chạy lưới) | ≈ 50.700 | ≈ −420 | |

Ghi chú: dự phòng phải trả ngắn và dài hạn (Q3HN p05) chưa được phân loại trong r3/r4. Bản chất của chúng không có trong các trang đã đọc, nên chỉ để ở độ nhạy.

## 6. Bảng điều kiện đổi số (hai chiều)

| Sự kiện / văn bản | Đổi lên nếu | Đổi xuống nếu |
|---|---|---|
| BCTC Q4/2026 (~30/01/2027) và BCTC kiểm toán 2026 (~03/2027) | Có thuyết minh trích KTPL 2026 thấp (phạm vi mới, không gồm FTEL) ⇒ hạ k (tới k = 0: +2.424). Lãi LK Q4/26 và LNST lõi Q4/26 cao hơn TTM ⇒ nền lõi tăng. Tiền ròng cuối năm vượt 30/09 (sau cổ tức) | Trích KTPL bậc A ≥ 5,44% LNST mẹ ⇒ giữ hoặc tăng k. Đoạn nhấn mạnh hoặc ngoại trừ mới. Dự phòng 322/343 được thuyết minh là nghĩa vụ tiền ⇒ trừ (≈ −420). Capex tuân thủ có số ⇒ trừ (−51 đ/cp mỗi 100 tỷ) |
| NQ ĐHĐCĐ 2027 (KTPL, ESOP, cổ tức) | Không gia hạn ESOP sau 2028/2030 ⇒ w gia hạn → 0 (+1.266). Có % trích KTPL thấp hơn 5,44% ⇒ hạ k | Chương trình ESOP mới hoặc nâng trần (> 0,5%/năm) ⇒ w → 1 (−1.266) và tăng s_t. Tỉ lệ KTPL chính thức cao hơn ⇒ tăng k |
| FTEL: chuyển giao vốn Nhà nước (Bộ Công an 50,17%) | Có văn bản thoái vốn hoặc định giá chuyển nhượng minh bạch, giữ quyền lợi cổ đông thiểu số ⇒ đóng WARNING | Có văn bản làm giảm quyền của FPT tại FTEL hoặc bắt chuyển nhượng dưới giá trị ⇒ thay giá trị niêm yết 27/11 bằng giá trị theo văn bản (bậc A) |
| Ký mới CNTT nước ngoài (thông cáo KQKD quý) | Ký mới tăng ≥ 20% thêm 2 quý và DT nước ngoài tăng theo ⇒ có cơ sở B để dời trọng số về TOT (0,20/0,45/0,35: +1.404) | Ký mới < 10% hoặc DT Nhật/Mỹ giảm theo đồng tiền gốc ⇒ dời về XAU (0,35/0,45/0,20: −1.404) |
| Lãi huy động 12T hiệu dụng | −50bp ⇒ +1.203 đ/cp (−100bp: +2.493) | +50bp ⇒ −1.124 đ/cp (+100bp: −2.175) |

## 7. 5F / moat (tái dùng, kiểm nhanh)

Tái dùng **NARROW**, `moat_durable = false` (ADDENDUM_5F r3, dưới 12 tháng), nên RONIC terminal = Ke. Kiểm nhanh với bài đọc ngành mù của Bobby (01/11/2026, `sector_read_cntt_vienthong_giaoduc_vn_20261101.md` §5):
- Outsourcing: STRUCTURAL bất lợi 0,45 / CYCLICAL 0,45 (AI giảm người-tháng, cạnh tranh giá Ấn Độ). Mảng Nhật nghiêng CYCLICAL (tỷ giá, thiếu người). Cầu vẫn còn, nhưng lợi thế chi phí nhân công không đủ bền để nâng moat lên WIDE.
- Chuyển đổi số nội địa ADMIN_GATED 0,60; TTDL (thuộc FTEL, đã nằm trong giá trị niêm yết) ambiguous; giáo dục ADMIN_GATED 0,55. Không chỉ báo nào đổi EBIT base. Snapshot vĩ mô 29/11 chỉ để hiển thị.

## 8. Hạng mục mở (`inputs/ITEMS_FPT_20261129.md`): đóng gì, còn mở gì

| # | Hạng mục | Trạng thái | Xử lý r4 |
|---|---|---|---|
| 1 | Cam kết capex DC/AI/khuôn viên | **ĐÓNG** (A): toàn bộ là growth | NPV 0; XDCB theo sổ; không trừ phần còn phải chi. D3 tuân thủ chỉ độ nhạy |
| 2 | Quỹ KTPL | **ĐÓNG số dư** (A, s4). **MỞ một phần** tỉ lệ trích: k là cận trên, không có % chính thức (`khong_cong_bo` % / cơ sở; searched AGM p36, NQAGM, Q3HN p43) | s5 k = 5,44%; độ nhạy k/2, 0 |
| 3 | ESOP | **ĐÓNG khung** (A). **MỞ** gia hạn (B) | Đợt đã duyệt vào base; gia hạn là nhánh w = 0,5 |
| 4 | Cổ tức 1.000 đ | **ĐÓNG** (A, kiểm trên ảnh p02) | s3 −1.000 |
| 5 | Lãi LK Q4/25 | **MỞ** (`khong_cong_bo`, B ước 673,9) | s7; độ nhạy 600/740 |
| 6 | Pháp lý FTEL | **WARNING** | Ngoài base; giá trị FTEL là giá còn quyền ⇒ nhất quán |
| 7 | g CƠ SỞ vs đà 2026 | **ĐÓNG** (giữ 9%, §4) | Độ nhạy g1 |
| 8 | XDCB khác 371,1 | **ĐÓNG** (A) | s8 +188 |
| 9 | conv CƠ SỞ | **ĐÓNG** (giữ 0,75) | Trục ±0,2 |
| 10 | Ý kiến kiểm toán | **ĐÓNG, có đính chính**: FY2025 có đoạn nhấn mạnh về hợp nhất FTEL (p07); soát xét BN 2026 chấp nhận toàn phần | Không đổi số |
| 11 | Tiền khách trả trước | **ĐÓNG** (A) | Độ nhạy −1.201 / −1.622 |
| mới | Dự phòng phải trả 322 + 343 = 793,4 tỷ | **MỞ** (bản chất chưa đọc) | Độ nhạy ≈ −420 |
| mới | Nợ vay xuyên suốt FTEL/FRT; sở hữu chéo | **MỞ** (`khong_cong_bo` trong phạm vi src/) | Không đổi số |

## 9. Đối chiếu kế toán & khoá giả định

- `bin/dd_accounting_reconcile.py calc/reconcile.json --strict`: **0 vi phạm**.
  - A1, cầu VCSH phần mẹ 9T (Q3HN p43, kiểm trên ảnh): 36.482,9 + LNST 7.778,1 − cổ tức tiền 1.703,5 + ESOP 108,2 + quỹ ĐTPT 237,8 − biến động khác 29,9 = 42.873,6, dư 0,00. Tăng vốn từ nguồn VCSH (+1.714,0 + 381,8 − 2.095,8) và đổi phương pháp hợp nhất FTEL (−2.838,2 − 265,1 + 3.103,3) đều là chuyển nội bộ, ròng bằng 0. 9T/26 không có dòng trích KTPL.
  - A2: tiền ròng 10.755,7 tỷ (sau KTPL) so với công thức 10.756,1, lệch −0,46 do r3 làm tròn hằng số. NCI 1.165,8 trừ ở cầu EV→Equity (dòng lõi tính trên LNST hợp nhất). Cổ tức phải trả 1.885,7 trừ riêng ở s3.
  - A3: XDCB GD 759,9 + khác 371,1 + kế hoạch Công nghệ, đều growth / NPV0_BOOK / `cip_or_npv0_accounted = true`.
  - A4: 1.885.727.648 cp (p44). Sự kiện sau 30/09 chỉ có cổ tức tiền (ex 27/11), không đổi số cp; hệ số 1,0000.
- `bin/dd_assumptions_lint.py calc/assumptions.json --strict`: **0 vi phạm** (method M20261122). Có 2 trường `khong_cong_bo` (phần còn phải chi XDCB GD; nợ xuyên suốt), đều kèm `searched`.
- Số kiểm lại trên ảnh, đều khớp: quỹ KTPL 1.476.946.474.828 (Q3HN p05); XDCB 1.130.986.988.296 và "công trình khác" 371.099.447.553 (p37); biến động VCSH (p43); cổ tức 1.000 đ, chốt 30/11, trả 10/12 (NQ 02.10-2026 p02); ý kiến kiểm toán FY2025 (BCTC HN 2025 p06-p07); số cp 1.885.727.648 phát hành = lưu hành, quỹ 0, hạn chế chuyển nhượng 36.828.747 (p44).
- V6 (V_ngắn / V_dài) chỉ ghi trong `calc/model_r4_out.json` → `v6_internal`.

## 10. Hạn chế

- Nhánh ESOP gia hạn giả định V_t tăng theo gT và phát hành vô hạn. Đây là lựa chọn mô hình hoá (bậc B về sự kiện, không phải về quy mô).
- Nền lõi TTM ghép từ 9T/26 và Q4/25 ước bậc B. Kỳ đầu tiên có LNST lõi theo phạm vi mới đủ 4 quý là BCTC Q4/2026.
- Giá trị FTEL/FRT là thị giá 27/11 của chính hai đơn vị liên kết (cấu trúc SOTP được duyệt), không phải của FPT.
- Chưa chạy phản biện độc lập (fundamental-skeptic DD_GENERAL) cho r4.
