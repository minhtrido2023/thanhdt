**Kết luận: INCONCLUSIVE (model_integrity = REFUTED, mức nhẹ).** Phần số học và đối chiếu kế toán của r3b đúng. Lý do không xác nhận: khoản phải thu tập trung 481 tỷ chưa trích dự phòng và chưa có thời gian nợ (`khong_cong_bo`). Báo cáo chỉ ghi WARNING, không bao bằng độ nhạy, không đặt mốc nào trong Bảng điều kiện đổi số. Khoản này bằng khoảng 28% tâm, nên theo luật v4 là lỗ hổng trọng yếu chưa được giới hạn.

**Tôi đã tự tính lại, khớp với báo cáo:**
- Lõi cơ sở: 7.700 × (3,6% − 1,5%) × 0,8 = 129,36 tỷ; chia 13,5% ra 958,2 tỷ, tức **15.575 đ/cp**.
- Vốn ròng dự án: 891,547 + 8,575 − 498,739 + 71,659 + 58,964 = **532,006 tỷ**. Nhân hệ số trọng số 0,88 ra 7.609 đ/cp.
- Tiền ròng: 71,653 + 1.096,6 − 1.201,601 − 38,307 = **−71,655 tỷ**.
- Cầu nối vốn chủ: 1.295,583 + 199,282 − 61,524 = **1.433,341 tỷ**, khớp mã 400 − 429.
- Sàn sổ sau cắt 30%: **19.456 đ/cp**.
- Các số TM6 (p018) và TM7 (p019) khớp ảnh BCTC gốc.

**Chỗ yếu chiều ĐẮT (tâm có thể quá cao):**
1. **Phải thu tập trung.** Công ty TNHH Kinh doanh Thiết bị Vật tư Xây dựng tăng từ 8,0 lên 284,5 tỷ; Điện Xanh Châu Á 196,7 tỷ; không trích dự phòng. CFO 9T/26 chỉ 40,3 tỷ. Nếu mất 10–30% thì tâm giảm khoảng 780–2.350 đ/cp (−2,8% đến −8,5%).
2. **r3b chỉ sửa một vế.** Đã cộng tài sản dự án nằm ngoài XDCB, nhưng chưa soát nợ phải trả liên quan dự án ở TM14 (phải trả người bán 625,7 tỷ, tăng 497) và TM17. Rủi ro này thấp: tiền chi mã 21 vượt ΔXDCB 33,7 tỷ, tức tiền đã chi nhiều hơn chi phí ghi nhận.
3. **Mâu thuẫn trong TM7.** Theo nội dung, GPMB là 71,47 tỷ; theo đối tượng, chỉ Ban QLDA 44,17 tỷ mang dấu (*). Phần chênh 27,3 tỷ tương đương khoảng −391 đ/cp nếu không phải GPMB.
4. **Hai khoản nhỏ.** Dự phòng phải trả 10,0 tỷ (mã 322) chưa trừ, khoảng −163 đ/cp. Khoản trả trước 58,96 tỷ là bậc B, có độ nhạy −843 đ/cp.

**Chỗ yếu chiều RẺ (tâm có thể quá thấp):**
- r 13,5% cao hơn đỉnh dải Ke 13,4%. Ở 12,3% tâm tăng 6,4%.
- Nhánh xấu dự án ×0,7 với trọng số 0,4 là trọng số chưa định lượng (UL), không có dữ liệu độc lập. Dự án không có kịch bản tăng giá trị (đất từ 2010, theo giá gốc), trong khi chiều xuống có cả nghĩa vụ đất lẫn trần lợi nhuận NOXH.
- SG&A theo FY25 cho +1.590 đ/cp. Liên kết đọc theo W2(b) cho +535 đ/cp.
- VGS đã góp vốn ròng 532 tỷ, nhiều hơn mức 50% là 515 tỷ, nên có thể có khoản đòi khoảng 17 tỷ với Vinaconex.

**Đề nghị bổ sung:**
- Thêm độ nhạy tổn thất phải thu 10/20/30% và mốc thu hồi phải thu Q4/2026 vào Bảng điều kiện đổi số.
- Soát TM14 và TM17 tìm khoản phải trả liên quan dự án.
- Làm rõ phần chênh 27,3 tỷ trong TM7.
- Sửa §6, đang trỏ nhầm tới `assumptions.json` thay vì `assumptions_r3b.json`.

Đã tuân thủ ràng buộc mù: không tra giá, không mở sổ vùng giá. Theo luật mù, tôi không đọc `skeptic/r1.json` và các lần duyệt VGS trước, nên đòn 6 (lật kết luận) chỉ dựa trên cầu nối trong chính báo cáo.

<<<VERDICT_JSON>>>
{
  "case_topic": "VGS DD r3b (29/11/2026) — tâm 27.637 đ/cp @ r 13,5%",
  "verdict": "INCONCLUSIVE",
  "confidence": "medium",
  "mode": "DD_GENERAL",
  "model_integrity": "REFUTED",
  "disclosure_gap_tier": "MEDIUM",
  "disclosure_gap_items": [
    "Tuổi nợ / khả năng thu hồi phải thu 481,2 tỷ tập trung 2 khách hàng (74% TM5), chưa trích dự phòng — khong_cong_bo; mới ghi WARNING, CHƯA bao bằng kịch bản/độ nhạy và chưa có mốc trong Bảng điều kiện đổi số",
    "Nghĩa vụ tiền đất bổ sung 21,44 ha — khong_cong_bo; đã bao bằng độ nhạy 50/100/200 tỷ và có mốc",
    "Tổng mức đầu tư / vốn còn phải góp Legend City và tỷ trọng NOXH — khong_cong_bo; đã có độ nhạy và mốc",
    "Capex môi trường — khong_cong_bo; đã có độ nhạy 10/50 tỷ",
    "BCTC công ty liên kết 28,6% — không công bố; đã bao bằng 3 nhánh và độ nhạy"
  ],
  "checks": {
    "discriminator_cherry_picking": "na — DD_GENERAL; báo cáo không đưa ra luận điểm fear-buy/§2.5",
    "scandal_migration_risk": "pass — các WARNING pháp lý (mâu thuẫn BCTN tr.27 với tờ trình 05/2026 tr.95 về nghĩa vụ đất; xin gia hạn GĐ1+GĐ2) đều được nêu; NQ 02 ngày 23/11/2026 chỉ sửa ngành nghề (ITEMS dòng 4); không thấy tín hiệu thu hồi dự án",
    "optimistic_comp_sotp_bias": "pass — SOTP không dùng comp; dự án tính NPV=0 theo giá gốc, không có nhánh tăng; liên kết 3 nhánh có độ nhạy; tự tính lại các khối lõi/dự án/tiền ròng đều khớp",
    "data_provenance": "pass (một lưu ý) — TM6 tr.17 (p018) Coteccons 14,045 · Huy An 6,898 · Vinaconex 38,021 khớp; TM7 tr.18 (p019) GPMB 71,472 + 0,187 khớp theo nội dung, nhưng theo đối tượng chỉ Ban QLDA 44,17 mang (*), phần 27,6 'đối tượng khác' không rõ (~−391 đ/cp nếu không phải GPMB); mã 323/338/429 khớp p003",
    "liquidity_capacity_realism": "na — báo cáo không đưa ra khuyến nghị tỷ trọng",
    "confirmation_bias_flipflop": "pass (giới hạn) — r2 26.778 → r3 25.768 → r3b 27.637; mỗi thay đổi truy được về dòng BCTC đã công bố (TM6/TM7), không đổi giả định theo giá; control assert tái lập r2/r3; theo luật mù không đọc kb/dd_price_zones.json và skeptic/r1.json",
    "exit_discipline_gap": "na — không phải luận điểm fear-buy/tỷ trọng",
    "missing_items": "fail (bao chưa đủ) — (1) phải thu 481 tỷ tập trung, không dự phòng, CFO 9T 40,3 tỷ: chỉ WARNING, không độ nhạy, không mốc; tổn thất 10–30% ⇒ −780 đến −2.350 đ/cp (−2,8% đến −8,5%); (2) r3b cộng tài sản dự án ngoài XDCB nhưng không soát vế nợ dự án TM14 (phải trả người bán 625,7, +497) / TM17 (12,7, +11,8) — rủi ro thấp vì tiền chi mã 21 vượt ΔXDCB 33,7; (3) dự phòng phải trả 10,0 tỷ (mã 322) chưa trừ (~−163 đ/cp). Đạt: số cổ phiếu 61.524.155 = vốn góp 615,24 tỷ, NQ 02 không phát hành; cầu nối clean-surplus khớp; NCI trừ; KTPL tồn + luồng; capex duy trì và capex tuân thủ tách riêng; BCTC Q3 là kỳ mới nhất; rà bên liên quan theo TM33",
    "symmetry": "{too_high_checked: 5, too_low_checked: 6, too_low_items: ['r 13,5% cao hơn đỉnh dải Ke 13,4% (+0,5%; @12,3% +6,4%)', 'nhánh xấu dự án ×0,7 w 0,4 là trọng số chưa định lượng, không có dữ liệu độc lập', 'dự án không có nhánh tăng (đất theo giá gốc 2010) trong khi chiều xuống có nghĩa vụ đất + trần NOXH', 'SG&A FY25 1,28% ⇒ +1.590', 'liên kết: lãi 9T/26 87,6 tỷ; đọc W2(b) +535', 'VGS góp ròng 532 > mức 50% là 515 ⇒ khoản đòi ~17 tỷ với Vinaconex (~+240)']}"
  },
  "independent_verification": "Tự tính lại từ assumptions_r2 + ảnh BCTC Q3: NP lõi cơ sở 7.700×(3,6%−1,5%)×0,8 = 129,36 tỷ ⇒ EPV 958,2 tỷ = 15.575 đ/cp (khớp); vốn ròng dự án 891,547 + 8,575 − 498,739 + 71,659 + 58,964 = 532,006 (khớp model_out 532,006); tiền ròng −71,655 (khớp); cầu nối vốn chủ 1.295,583 + 199,282 − 61,524 = 1.433,341 (khớp p003); sàn 19.456 khớp; TM6/TM7 khớp ảnh gốc",
  "killer_objection": "Phải thu 481 tỷ từ 2 khách hàng (một công ty TNHH thương mại tăng từ 8 lên 284,5 tỷ trong 9 tháng), không dự phòng, cùng lúc CFO giảm từ 609 xuống 40 tỷ — báo cáo chỉ ghi WARNING, không giới hạn rủi ro; khoản này bằng ~28% tâm",
  "recommended_followups": [
    "Thêm độ nhạy C tổn thất phải thu 10/20/30% của 481 tỷ và mốc thu hồi trong BCTC Q4/2026 vào Bảng điều kiện đổi số",
    "Soát TM14/TM17 tìm khoản phải trả nhà thầu dự án để cân đối với r3b-A/B",
    "Làm rõ phần chênh 27,3 tỷ giữa TM7 a.1 (GPMB 71,47) và a.2 (Ban QLDA 44,17 có dấu *)",
    "Quyết định cách xử lý dự phòng phải trả 10,0 tỷ (mã 322)",
    "Sửa tham chiếu §6 thành assumptions_r3b.json"
  ],
  "summary": "Mô hình r3b đúng về số học và kế toán: lõi, dự án, tiền ròng, cầu nối vốn chủ, sàn và các dòng TM6/TM7 đều khớp khi tính lại; thay đổi r3b truy được về BCTC đã công bố, khoản bậc B có độ nhạy riêng. Chưa thể xác nhận vì một lỗ hổng trọng yếu chưa được giới hạn: phải thu 481 tỷ tập trung, không dự phòng, CFO sụt mạnh — chỉ là WARNING, không có kịch bản hay mốc đổi số. Thêm: r3b chỉ soát vế tài sản dự án, chưa soát vế nợ (rủi ro thấp); TM7 có chênh 27,3 tỷ chưa rõ; dự phòng phải trả 10 tỷ chưa trừ. Chiều rẻ: r cao hơn dải Ke, haircut dự án không có cơ sở độc lập, dự án không có nhánh tăng. Bổ sung độ nhạy và mốc cho phải thu thì nhiều khả năng đạt CONFIRMED."
}
<<<END_VERDICT>>>