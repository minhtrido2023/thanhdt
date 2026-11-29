**Kết luận: REFUTED (độ tin cậy trung bình). Lỗi nằm ở chiều tâm quá THẤP: mô hình bỏ sót ~130 tỷ tài sản của dự án Legend City đã công bố trong BCTC HN Q3/2026.** Các phần còn lại của mô hình tôi tính lại đều khớp.

**Đã kiểm độc lập (khớp)**
- Đối chiếu ảnh CĐKT Q3/2026, tr.1–2: tiền 71,65; HTM 1.096,6; vay ngắn hạn (mã 321) 1.201,6; KTPL (mã 323) 36,105; NCI (mã 429) 0,179; XDCB 900,12; liên kết 255,72; phải trả dài hạn (mã 338) 502,15.
- Cầu nối vốn chủ: 1.295,58 + 199,28 − 61,52 = 1.433,34, đúng như ghi trên sổ.
- Tính lại khối lõi: 7.700 × 2,1% × 0,8 = 129,4 tỷ; chia r 13,5% ra 15.575 đ/cp; bình quân ba kịch bản theo trọng số ra 14.867 đ/cp.
- Tính lại khối liên kết: 179 / 421,6 / 581,5 tỷ, bình quân theo trọng số ra 6.517 đ/cp.
- Tính lại dự án đô thị: vốn ròng 401,4 tỷ, ra 5.741 đ/cp.
- Độ nhạy nghĩa vụ đất: 100 tỷ tương ứng −1.625 đ/cp, khớp.
- Thuế hiệu dụng ngoài liên kết 20,0%, khớp.

**Chỗ bỏ sót (đòn 8, chiều lên)**
- **Tiền bồi thường giải phóng mặt bằng 71,47 tỷ** (TM7a). Chú thích (*) của TM7 ghi rõ khoản này "được trừ vào tiền sử dụng đất phải nộp của khu đô thị". Báo cáo không nhắc đến khoản này ở đâu cả.
- **Trả trước cho nhà thầu 58,96 tỷ** (TM6): Vinaconex 38,02; Coteccons 14,05; Huy An Vĩnh Phúc 6,90. Đây là các nhà thầu xây dựng, không phải nhà cung cấp thép.
- **Kiểm chéo:** cộng hai khoản trên vào XDCB thì tổng chi phí dự án là 900,1 + 130,4 ≈ 1.030 tỷ. Một nửa con số này (≈515) khớp với 498,7 tỷ vốn góp Vinaconex theo BCC 50:50. Như vậy mô hình trừ toàn bộ phần góp của Vinaconex, nhưng chỉ cộng một phần chi phí mà phần góp đó bù vào.
- **Ảnh hưởng:** sau trọng số 0,6 × 1,0 + 0,4 × 0,7 = 0,88, tâm tăng khoảng **+1.870 đ/cp (+7,2%)**. Riêng khoản 71,5 tỷ đã là +4,5%.
- Khoản 71,5 tỷ này còn làm giảm rủi ro "nghĩa vụ đất bổ sung" ở §5, vì nó được trừ vào tiền sử dụng đất phải nộp.

**Rủi ro chiều xuống chưa được nêu (dưới ngưỡng trọng yếu, hoặc chưa định lượng được)**
- Mức tăng phải thu khách hàng (262 → 651 tỷ) chủ yếu dồn vào hai khách hàng: 284,5 tỷ và 196,7 tỷ, tức 74% tổng phải thu khách hàng. Báo cáo chỉ ghi "CFO yếu", không cảnh báo rủi ro tập trung tín dụng này.
- Khi tính bình quân lãi liên kết, TTM trùng với FY25 ở quý 4/2025, làm tâm cao lên khoảng 570 đ/cp. Báo cáo có ghi nhận điểm trùng nhưng không điều chỉnh.
- Chi phí lãi vay 9 tháng 42,8 tỷ cao hơn lãi tiền gửi 32,1 tỷ, nên tiền ròng định giá theo sổ chưa phản ánh chênh lệch lãi âm.
- Nghĩa vụ đất được giới hạn ở 50/100/200 tỷ nhưng không có cơ sở nào cho mức trần 200 tỷ.

Các điểm khác đạt: bên liên quan (TM33 chỉ có cổ tức liên kết và 23,75 triệu phải trả), số cổ phiếu, ý kiến kiểm toán, quỹ KTPL, NCI. Tôi không mở sổ vùng giá và không xem giá thị trường; báo cáo cũng không chứa giá thị trường.

<<<VERDICT_JSON>>>
{
  "case_topic": "VGS DD r3 29/11/2026 (REPORT.md, model_r3.py) — tâm 25.768 đ/cp @ r 13,5%",
  "verdict": "REFUTED",
  "confidence": "medium",
  "mode": "DD_GENERAL",
  "model_integrity": "REFUTED",
  "disclosure_gap_tier": "HIGH",
  "disclosure_gap_items": ["Nghĩa vụ tiền đất bổ sung 21,44 ha (tỉnh chưa xác định giá đất, tờ trình 05/2026 tr.95) — chỉ độ nhạy 50/100/200 tỷ, trần 200 không có cơ sở", "Tổng mức đầu tư/vốn còn phải góp Legend City + tỷ trọng NOXH (khong_cong_bo)", "Liên kết 28,6% Thép Việt Đức không công bố BCTC (~25% tâm dựa trên phần lãi hợp nhất)", "Capex môi trường tuân thủ (khong_cong_bo, độ nhạy 10/50 tỷ)", "Phân loại 33,7 tỷ chênh mã 21 − ΔXDCB"],
  "checks": {
    "discriminator_cherry_picking": "na — DD_GENERAL, báo cáo không đưa ra luận điểm fear-buy/§2.5",
    "scandal_migration_risk": "pass — §11 nêu WARNING pháp lý (mâu thuẫn BCTN tr.27 'đã nộp đủ tiền SDĐ' với tờ trình tr.95 'chưa có cơ sở hoàn thành nghĩa vụ tài chính đất đai', đã xem ảnh trang 95; xin gia hạn GĐ1+GĐ2); không thấy dấu hiệu thu hồi đất/giấy phép",
    "optimistic_comp_sotp_bias": "pass (cân nhẹ) — không dùng so sánh ngang; đã tính lại SOTP khớp từng khối. Thiên lệch nhỏ: bình quân lãi liên kết gồm TTM trùng FY25 ở Q4/25 (28,7), đẩy tâm cao ~+570 đ/cp; chiết khấu holding chỉ để ở độ nhạy",
    "data_provenance": "pass — đối chiếu ảnh CĐKT Q3/2026 tr.1–2: tiền 71,65, HTM 1.096,6, vay NH 1.201,6, mã 323 36,105, mã 429 0,179, mã 338 502,15, XDCB 900,12, liên kết 255,72 đều khớp; TM33 xác nhận cổ tức liên kết 26,6",
    "liquidity_capacity_realism": "na — không có đề xuất tỷ trọng; thanh khoản để chạy sau khoá theo ràng buộc mù giá",
    "confirmation_bias_flipflop": "pass — cầu nối r2→r3 (−1.010) có control tái lập 26.778 bằng assert, mỗi bước gắn văn bản bậc A mới (KTPL, NCI, tờ trình 05/2026); không mở dd_price_zones.json theo ràng buộc của nhiệm vụ",
    "exit_discipline_gap": "na — không có luận điểm sizing; §7 có bảng điều kiện đổi số hai chiều",
    "missing_items": "fail — Đã công bố nhưng thiếu: (1) TM7 tiền bồi thường GPMB Legend City 71,47 tỷ (+0,187 dài hạn), được trừ vào tiền SDĐ phải nộp; (2) TM6 trả trước nhà thầu Vinaconex 38,02 + Coteccons 14,05 + Huy An Vĩnh Phúc 6,90 = 58,96 tỷ. Cả hai không nằm trong vốn ròng dự án (chỉ XDCB 900,1 − 498,7) và không nằm trong lõi EPV. Tổng chi phí ~1.030 tỷ ×50% ≈ 515 ≈ phần góp Vinaconex 498,7 ⇒ trừ đủ phần góp đối tác nhưng cộng thiếu chi phí. Ảnh hưởng ≈ +130 tỷ × 0,88 ≈ +1.870 đ/cp (+7,2%, >5%). Chưa nêu: rủi ro tập trung 2 khách hàng 481/651 tỷ phải thu (74%). Đạt: KTPL tồn+luồng, NCI, số cổ phiếu (411 = 61.524.155), kiểm toán FY25 chấp nhận toàn phần, bên liên quan (TM33 chỉ cổ tức + 23,75 triệu), không bảo lãnh, clean-surplus 1.295,58+199,28−61,52=1.433,34 khớp",
    "symmetry": "{too_high_checked: 8, too_low_checked: 10, too_low_items: ['Tài sản Legend City ngoài XDCB 130,4 tỷ bị bỏ sót (FOUND +~1.870)', 'Bồi thường GPMB 71,5 tỷ khấu trừ vào tiền SDĐ ⇒ độ nhạy nghĩa vụ đất bị phóng đại (FOUND, định tính)', 'r 13,5% nằm trên đầu dải Ke 13,4% (+135 tại 13,4%; theo luật V1 — pass)', 'SG&A 1,5% so với FY25 1,28% (+1.590, đã để ở độ nhạy — pass)', 'GPM cơ sở 3,6% so với TTM 4,3%/FY25 3,9% (trung vị 10 năm có cơ sở — pass)', 'Liên kết nhánh xấu 0,7×sổ trong khi ROE TTM ~45% (w 0,25, có cơ sở 2024 — pass)', 'Trừ toàn phần nghĩa vụ đất mọi nhánh thay vì vốn hoá NPV0 (chỉ ở độ nhạy — pass)', 'Trọng số nhánh xấu 0,3→0,4 (có văn bản A mới; tín dụng GPMB làm giảm nhẹ — judgement)', 'Không thưởng giá trị đất > giá vốn (luật NPV0, không có dữ liệu độc lập — pass)', 'Quỹ KTPL tồn trừ toàn phần như nợ (chuẩn — pass)']; too_high: ['Trùng Q4/25 trong bình quân lãi liên kết (~−570)', 'Tập trung phải thu 2 khách hàng 74%', 'Chênh lãi âm vay 42,8 > lãi tiền gửi 32,1 (9T)', 'Mẫu số k gồm cổ tức liên kết 26,6 bị đếm hai lần trong LN hợp nhất FY25 (~−30)', 'Trần nghĩa vụ đất 200 tỷ không có cơ sở', 'Capex duy trì = khấu hao khi TSCĐ HH đã khấu hao 82%', 'SG&A TTM 1,62% đang tăng', 'Capex môi trường']}"
  },
  "independent_verification": "Đọc ảnh CĐKT HN 30/09/2026 tr.1–2 và TM5/6/7/26/33: mọi số đầu vào bảng cân đối khớp assumptions_r2. Tính lại khối lõi (14.867), liên kết (6.517), dự án đô thị (5.741), clean-surplus equity — khớp. Phát hiện TM6/TM7 có 130,4 tỷ tài sản Legend City ngoài mô hình.",
  "killer_objection": "Vốn ròng dự án đô thị (401,4 tỷ) trừ toàn bộ 498,7 tỷ Vinaconex góp — số này bù ~50% chi phí ~1.030 tỷ — nhưng chỉ cộng XDCB 900,1, bỏ sót 71,5 tỷ bồi thường GPMB (TM7, trừ vào tiền SDĐ) và 59 tỷ trả trước nhà thầu (TM6) ⇒ tâm thấp khoảng 1.870 đ/cp (~7%).",
  "recommended_followups": ["Cộng tiền bồi thường GPMB 71,47 (+0,19 dài hạn) và trả trước nhà thầu Legend City (Vinaconex 38,02, Coteccons 14,05, Huy An 6,90) vào vốn ròng dự án đô thị; xác nhận phân loại qua thuyết minh hợp đồng BCC 3168/2025", "Trình bày lại độ nhạy nghĩa vụ đất theo số ròng, trừ khoản bồi thường GPMB 71,5 được khấu trừ; nêu cơ sở cho mức trần", "Thêm WARNING tập trung phải thu: 284,5 + 196,7 tỷ từ 2 khách hàng (TM5); kiểm tra quan hệ liên quan và tuổi nợ", "Sửa bình quân lãi liên kết để bỏ phần trùng Q4/25 (dùng FY24, FY25, 9T26 quy năm hoặc TTM không trùng)", "Ghi chú chênh lãi âm giữa vay ngắn hạn và tiền gửi HTM"],
  "summary": "Mô hình r3 truy được nguồn và số học đúng: các số bảng cân đối khớp ảnh BCTC Q3/2026; khối lõi, liên kết, dự án đô thị và cầu nối vốn chủ đều tính lại khớp. Quỹ KTPL, NCI, số cổ phiếu, kiểm toán và bên liên quan đều đạt. Tuy nhiên đòn 8 trượt theo chiều RẺ: BCTC đã công bố có 71,5 tỷ tiền bồi thường GPMB của Legend City (TM7, được trừ vào tiền sử dụng đất) và ~59 tỷ trả trước nhà thầu xây dựng (TM6), nhưng cả hai không có trong SOTP. Trong khi đó phần góp 498,7 tỷ của Vinaconex — tương ứng ~50% của tổng chi phí gồm cả hai khoản này — lại bị trừ toàn bộ. Tâm vì vậy bị đánh giá thấp khoảng +1.870 đ/cp (~7%, vượt ngưỡng 5%), nên model_integrity = REFUTED. Ở chiều đắt có các rủi ro nhỏ hơn, chưa định lượng hết: lãi liên kết trùng quý 4/2025, tập trung phải thu vào 2 khách hàng, chênh lãi âm. Các khoảng trống công bố (giá đất 21,44 ha, tổng mức đầu tư, BCTC liên kết) được ghi nhận và có độ nhạy, nhưng tầm cỡ lớn nên xếp HIGH."
}
<<<END_VERDICT>>>