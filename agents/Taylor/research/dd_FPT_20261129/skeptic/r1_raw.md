**Kết luận: CONFIRMED, độ tin cậy trung bình.** Tôi không tìm thấy lỗi tính, khoản đếm hai lần hay hạng mục đã công bố nào bị bỏ sót vượt ngưỡng 5% tâm (≈2.550 đ/cp). Có vài thiếu sót nhỏ, cộng lại nghiêng về phía tâm r4 51.113 đ/cp **hơi thấp**, khoảng +1.200 đ/cp (≈2%).

**Số đã tự kiểm trên ảnh gốc BCTC hợp nhất Q3/2026:**
- **p07, khớp:** LNST hợp nhất 7.776,4, lãi liên doanh liên kết 2.220,3, chi phí lãi vay 612,4 tỷ. Từ đó tính lại LNST lõi TTM = (7.776,4 − 2.220,3) + (2.509,5 − 673,9) − 671 × 4/3 × 0,85 = **6.631,2 tỷ**, đúng như báo cáo. Thuế suất thực tế phần lõi ≈ 993,7 / (8.770,2 − 2.220,3) = 15,2%. Vì vậy hệ số 0,85 cho lãi tiền gửi là nhất quán, và rủi ro thuế tối thiểu toàn cầu thấp.
- **p32, khớp:** tiền gửi có kỳ hạn 21.449,7 tỷ.
- **Tiền ròng:** tính lại được 12.233 tỷ, tương đương 6.487 đ/cp, khớp báo cáo.

**Phát hiện (đều dưới ngưỡng trọng yếu):**
1. **Chiều rẻ, đã công bố mà bị bỏ sót.** Thuyết minh 6c (Q3HN p33) ghi "Đầu tư vào đơn vị khác – Các khoản khác" có giá trị ghi sổ **1.419,2 tỷ** (giá gốc 3.194,8 tỷ). Mô hình chỉ cộng TPBank 494,4 và FPTS 451,1 tỷ. Bỏ sót khoảng +753 đ/cp (+1,5%).
2. **Chiều rẻ, xử lý lệch thời điểm.** Báo cáo trừ cổ tức 1.000 đ/cp chi sau 30/09, nhưng không cộng dòng tiền lõi phát sinh từ 30/09 đến 29/11 (khoảng 2 tháng). Lệch khoảng +400–550 đ/cp.
3. **Chiều rẻ.** Tỷ lệ trích quỹ khen thưởng phúc lợi k = 5,44% đặt ở base là **cận trên**, vì số trích 2025 có cả FTEL. Lãi suất chiết khấu 13,5% nằm trên đầu dải Ke 12,3–13,4%. Cả hai đã được công bố và có độ nhạy.
4. **Chiều đắt, nguồn số.** Trục "liên kết khác + TPB/FTS" là số ước lượng, có độ lệch dương: trung bình khoảng +590 đ/cp mà không dẫn nguồn. Ngoài ra, giá trị ghi sổ liên kết khác 1.500 tỷ cũng là số ước lượng. Hai số này được kế thừa từ r3 đã khoá.
5. **Chiều đắt.** Khoản dự phòng phải trả 322 + 343 = 793 tỷ chưa đọc bản chất, dù thuyết minh đã công bố. Ảnh hưởng ≈ −420 đ/cp. Riêng đợt ESOP đã duyệt có thể bị tính thiếu chi phí đôi chút, vì giá trị mỗi cổ phiếu được cho tăng theo gT 4% thay vì g1 9% trong 5 năm đầu.
6. **Phản đối mạnh nhất (SOTP).** FTEL và FRT chiếm 31,5% tâm, định giá bằng thị giá của chính hai mã và không có chiết khấu holding. Trong đó FTEL do Bộ Công an nắm 50,17% và chưa đủ điều kiện công ty đại chúng, nên tính đại diện của giá FOX là rủi ro chưa được kiểm.

**Giới hạn của lượt phản biện này:** Vì nhiệm vụ cấm mở `kb/dd_price_zones.json`, tôi chỉ đối chiếu r3 → r4 qua cầu nối trong chính báo cáo. Tôi không tra bất kỳ giá thị trường nào. Trong thư mục `inputs/` có sẵn giá FOX/FRT, và tôi không dùng chúng để đánh giá.

<<<VERDICT_JSON>>>
{
  "case_topic": "FPT — DD r4 định giá mù giá (mốc dữ liệu 30/09/2026, as-of 29/11/2026), tâm 51.113 đ/cp trước chiết khấu thanh khoản",
  "verdict": "CONFIRMED",
  "confidence": "medium",
  "mode": "DD_GENERAL",
  "model_integrity": "CONFIRMED",
  "disclosure_gap_tier": "MEDIUM",
  "disclosure_gap_items": [
    "Tỷ lệ trích quỹ KTPL theo phạm vi mới (không gồm FTEL): khong_cong_bo; base dùng cận trên k=5,44%, độ nhạy k/2 và k=0, có trigger BCTC Q4/kiểm toán 2026",
    "Lãi liên kết Q4/25 theo phạm vi mới: khong_cong_bo; ước bậc B 673,9, độ nhạy 600/740",
    "ESOP gia hạn sau 2029/2030: chưa có văn bản; nhánh w=0,5, có trigger NQ ĐHĐCĐ 2027",
    "Chuyển giao vốn Nhà nước tại FTEL (Bộ Công an 50,17%): WARNING ngoài base, có trigger hai chiều",
    "Nợ vay xuyên suốt FTEL/FRT và sở hữu chéo: khong_cong_bo trong src/ (đã phản ánh trong giá niêm yết của chính hai đơn vị)"
  ],
  "checks": {
    "discriminator_cherry_picking": "na — DD_GENERAL; báo cáo không đưa ra claim fear-buy theo §2/§2.5",
    "scandal_migration_risk": "pass — WARNING pháp lý FTEL/Bộ Công an được nêu rõ, nằm ngoài base, có trigger đổi xuống (thay giá niêm yết bằng giá theo văn bản); legal_scan 01–29/11 không thấy văn bản mới; tin GTINX/GTEL chưa xác minh đã bị loại. Tồn dư: chưa đọc NQ FTEL 04, 05 (29/10)",
    "optimistic_comp_sotp_bias": "pass (có lưu ý) — không dùng comp. SOTP: FTEL/FRT theo thị giá của chính hai đơn vị chiếm 31,5% tâm, chiết khấu holding 0. FTEL chưa đủ điều kiện công ty đại chúng và Nhà nước nắm đa số, nên tính đại diện của giá FOX là rủi ro chưa kiểm. TPB/FTS tính theo giá gốc trong khi FOX/FRT tính theo thị giá: phương pháp không nhất quán, nhiều khả năng làm thấp tâm",
    "data_provenance": "pass (có lưu ý) — các số tải trọng (tiền 7.377,3; HTM 21.449,7; vay 14.316,5/2.280,0; quỹ KTPL 323 1.476,9; số cp 1.885.727.648; cổ tức 1.000 đ) dẫn được về trang BCTC; tôi tự kiểm lại p07/p32. Điểm yếu: OTHER_ASSOC_BOOK 1.500 là số ước lượng ('BCTC không tách'), và trục OTH_AX (−1.300/0/+1.100/+2.600 đ/cp, trung bình +590) là số ước lượng không dẫn nguồn, kế thừa từ r3",
    "liquidity_capacity_realism": "na — báo cáo định giá, không có claim về quy mô vị thế; chiết khấu thanh khoản tính ở bước sau khoá",
    "confirmation_bias_flipflop": "pass — r3 57.420 → r4 51.113 (−11%). Cầu nối từng bước truy được về dữ kiện mới bậc A/B: cổ tức đã qua GDKHQ 27/11, số dư và dòng trích KTPL, ESOP đã duyệt (các mục do phản biện r1 ngày 24/11 nêu), thị giá liên kết 27/11; không phải diễn giải lại cùng dữ kiện. Không mở dd_price_zones.json vì brief cấm",
    "exit_discipline_gap": "na — báo cáo định giá, không có claim về sizing/tranche; có bảng điều kiện đổi số hai chiều (§6)",
    "missing_items": "pass (có phát hiện dưới ngưỡng 5%) — (1) ĐÃ CÔNG BỐ, BỊ BỎ SÓT: Q3HN TM6c p33 'Các khoản khác' trong đầu tư vào đơn vị khác, giá trị ghi sổ 1.419,2 tỷ (giá gốc 3.194,8 tỷ), không có trong SOTP ⇒ +753 đ/cp (+1,5%); (2) dự phòng phải trả 322+343 = 793,4 tỷ chưa đọc bản chất dù thuyết minh đã công bố ⇒ ≈ −420 đ/cp (đang ở độ nhạy); (3) dòng tiền lõi 30/09→29/11 không cộng trong khi cổ tức chi sau 30/09 đã trừ ⇒ ≈ +400–550 đ/cp. Đã đạt: capex tuân thủ (không nhận diện; trung tâm dữ liệu đã chuyển sang FTEL; nợ hoàn nguyên đất thuê không có số ⇒ độ nhạy); share basis 1.885.727.648 tại 30/09 và tính liên tục qua GDKHQ; ESOP L3+ 3×0,5% và QLCC 4×0,135% khớp AGM p07/NQAGM p11; quỹ KTPL số dư và dòng trích tách bạch; ý kiến kiểm toán FY2025 chấp nhận toàn phần có đoạn nhấn mạnh, soát xét bán niên 2026 sạch; one-off 9T nhỏ (lợi nhuận khác 109,7 tỷ); NCI 1.165,8 trừ khớp cơ sở LNST hợp nhất (LNST cổ đông không kiểm soát 9T = −1,6); holding_sotp: listed_subs_nav_pct 0,315 và holding_discount 0 đã ghi, look_through_debt khong_cong_bo có searched, cross_ownership_checked=false. Tổng phần bỏ sót đã công bố ≈ +330 đến +880 đ/cp, dưới 5%",
    "symmetry": "{too_high_checked: 8, too_low_checked: 11, too_low_items: ['đầu tư khác 1.419,2 tỷ bị bỏ sót (+753 đ/cp, đã kiểm p33)', 'dòng tiền lõi 30/09→29/11 không cộng dù cổ tức sau 30/09 đã trừ (+400–550)', 'k KTPL đặt ở cận trên có gồm FTEL (tới +2.424 nếu k=0)', 'r 13,5% trên đầu dải Ke 12,3–13,4% (E15 +5,9%)', 'số dư quỹ 323 có thể gồm quỹ phúc lợi đã hình thành TSCĐ (phi tiền mặt), chưa tách', 'TPB/FTS theo giá gốc trong khi FOX/FRT theo thị giá (không nhất quán)', 'residual lãi liên kết khác ~540 tỷ/năm so với giá trị ghi sổ 1.500 (hoặc liên kết khác bị định giá thấp, hoặc q4a ước cao làm lõi thấp)', 'g CO_SO 9% so với 9T +13,3%, kế hoạch +15% (TOT đã phủ, giữ)', 'nhánh ESOP gia hạn vô hạn w=0,5 không có văn bản (+1.266 nếu w=0)', 'XAU conv 0,40 với g 3% hàm ý RONIC ~5% cho IT asset-light (khắt, khoá r3)', 'NCI trừ theo sổ trong khi lợi nhuận NCI âm (nhỏ)']; too_high (8): giá FOX đại diện/chiết khấu holding 0; dự phòng 322/343 (−420); ESOP V_t tăng theo gT thay vì g1 (≈ −50 đến −100); q4a bậc B (dải 600–740); thuế tối thiểu toàn cầu (kiểm: thuế suất lõi 15,2% ⇒ thấp); capex tuân thủ (không có); trục OTH_AX lệch dương +590 đ/cp không nguồn; doanh thu chờ phân bổ 319 không trừ (vốn lưu động, hợp lệ)}"
  },
  "independent_verification": "Đọc lại ảnh Q3HN p07: LNST hợp nhất 7.776.442.470.351, lãi liên doanh liên kết 2.220.302.808.436, chi phí lãi vay 612.395.846.030 — khớp. Tính lại LNST lõi TTM = 5.556,1 + 1.835,6 − 760,5 = 6.631,2 tỷ, khớp báo cáo. Tiền ròng = 7.377,3 + 21.449,7 + 2,5 − 14.316,5 − 2.280,0 = 12.233 tỷ, tức 6.487 đ/cp, khớp. Thuế suất thực tế phần lõi 15,2% xác nhận hệ số 0,85. Ảnh p33 lộ thêm khoản đầu tư khác 1.419,2 tỷ mà mô hình không có",
  "killer_objection": "Khoảng 31,5% tâm (FTEL 9.660 + FRT 6.443 đ/cp) dựa vào thị giá 27/11 của chính hai mã, không có chiết khấu holding. FTEL do Bộ Công an nắm 50,17%, chưa đủ điều kiện công ty đại chúng và đang chờ chuyển giao vốn Nhà nước, nên giá FOX có thể không đại diện cho giá trị thực mà FPT hiện thực hoá được. Rủi ro này đã được nêu là WARNING nhưng chưa được kiểm định lượng",
  "recommended_followups": [
    "Cộng khoản 'Các khoản khác' đầu tư vào đơn vị khác 1.419,2 tỷ (Q3HN TM6c p33) theo sổ, hoặc giải thích vì sao loại",
    "Cộng dòng tiền lõi kỳ lẻ 30/09→as-of, hoặc dời mốc chiết khấu về 30/09, để đối xứng với việc trừ cổ tức",
    "Đọc thuyết minh dự phòng phải trả 322/343 và quỹ 323 (tách phần quỹ phúc lợi đã hình thành TSCĐ) trong các trang Q3HN chưa đọc (p13–36, p38–41)",
    "Thay trục OTH_AX ước lượng bằng giá trị có nguồn (TPB/FTS theo giá niêm yết như FOX/FRT; liên kết khác theo thuyết minh), ở bước có quyền tra giá",
    "Ước phần trích quỹ KTPL 2025 thuộc FTEL từ BCTC FOX để đưa k từ cận trên về ước lượng trung tâm",
    "Cân nhắc chiết khấu holding/thanh khoản riêng cho phần FTEL (tỷ lệ tự do chuyển nhượng thấp, Nhà nước kiểm soát)"
  ],
  "summary": "Mô hình r4 nhất quán về số học: tôi tự tính lại LNST lõi TTM 6.631,2 tỷ và tiền ròng 12.233 tỷ từ ảnh BCTC Q3 và đều khớp. Cầu nối r3→r4 truy được về văn bản gốc; quỹ KTPL và ESOP được tách bạch, không đếm hai lần; các mục chưa công bố (k KTPL, lãi liên kết Q4/25, ESOP gia hạn, FTEL) đều được khoanh trong kịch bản hoặc độ nhạy và có trigger đổi số. Đòn 8 tìm ra một khoản đã công bố bị bỏ sót (đầu tư khác 1.419,2 tỷ, +753 đ/cp) và một lệch thời điểm (dòng tiền kỳ lẻ không cộng trong khi cổ tức kỳ lẻ đã trừ, ≈ +400–550 đ/cp), cùng khoản dự phòng ≈ −420 đ/cp chiều ngược lại; tổng ròng nghiêng tâm hơi thấp khoảng 1–2%, dưới ngưỡng 5%. Điểm yếu lớn nhất là ~31,5% giá trị đặt trên thị giá FOX/FRT không có chiết khấu holding, cộng với trục 'liên kết khác' ước lượng không nguồn kế thừa từ r3."
}
<<<END_VERDICT>>>