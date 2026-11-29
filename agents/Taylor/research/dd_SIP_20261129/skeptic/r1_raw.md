**Kết luận: CONFIRMED (độ tin cậy trung bình).** Tôi không tìm thấy lỗi tính toán, khoản đếm hai lần hay mục đã công bố mà bị bỏ sót với tác động trên 5% tâm. Rủi ro thông tin ở mức HIGH, nhưng các khoản chưa công bố đều đã được báo cáo ghi rõ và đưa vào trục kịch bản kèm bảng điều kiện đổi số.

**Đã tự kiểm lại**
- NQ HĐQT 5361, xem trên ảnh `pages/div1104/p2.png`: cổ tức 4.500 đ/cp, ĐKCC 20/11, chi trả 11/12. Nội dung lấy ý kiến cổ đông chỉ ghi "các vấn đề thuộc thẩm quyền ĐHĐCĐ", nên đúng là chưa công bố.
- Tính lại bằng `model_core`: NOPAT lõi 768,8 tỷ; bước VAT +2.173 đ/cp; sàn bảo vệ (mẹ 781,1, con 4.270,0); cầu vốn chủ lệch +11,3 tỷ (0,2%). Tất cả khớp với báo cáo.
- Thuế hoãn lại (`taxdef`) không bị trừ hai lần: TM31 6T cho thấy thuế TNDN hiện hành 199,4 tỷ ≈ 20% LNTT 6T (~1.003,5 tỷ). Nghĩa là tiền thuê đất nhận trước được tính thuế dần theo phân bổ, không nộp trước, nên khoản trừ thuế tương lai là thật.
- ĐHĐCĐ 04/2026 (đã đọc ở vòng DD 01/11): không có phát hành thêm hay ESOP. Số CP 242,11 triệu là đúng.

**Chỗ yếu (đều dưới ngưỡng 5%)**
- **Chiều đắt:**
  - VAT khấu trừ được ghi theo mệnh giá với xác suất 0,75. Trong khi đó chi phí đất đã chi cho cùng các dự án lại được thu hồi rải đều theo số năm bán hết đất. Nếu áp cùng cách cho VAT thì tâm giảm khoảng **−1.425 đ/cp (−2,7%)**.
  - Tạm ứng 635,5 tỷ cho cá nhân bên liên quan vẫn tính 0% tổn thất ở tâm; kịch bản mất trọn là −2.659 đ/cp.
  - Đuôi trên của trục NCI dừng ở 31%, trong khi lợi ích thiểu số tại VRG Long Đức là 42%.
- **Chiều rẻ:**
  - Mô hình định giá tại 30/09, chưa cộng 2 tháng tới 29/11: khoảng **+2,1%**.
  - r = 13,5% nằm trên cả dải Ke 12,3–13,4%. Tâm tại Ke 12,3% là 55.096 đ/cp (+6,0%).
  - Phép kiểm chéo giá đất cho ra 25,8 tỷ/ha, cao hơn dải 9–15 tỷ/ha; báo cáo giữ trục đối xứng nên phần tăng này chưa được định lượng.
  - Các công ty con chịu thuế suất 10–20% nhưng mô hình dùng 20% cho tất cả.

Hai chiều gần như bù trừ nhau, nên không có cơ sở để dịch tâm.

**Điểm yếu nhất:** khoảng 36% tâm dựa vào mức 12 tỷ/ha ròng ở bậc C, cộng với 4,34 nghìn tỷ cho các công ty chứng khoán vay không có tài sản bảo đảm, chưa rõ danh tính, được tài trợ song song bằng ~4,37 nghìn tỷ vay ngân hàng tín chấp. Cả hai đã có trục kịch bản nhưng không có dữ liệu tổn thất hay giá đất thực thu.

<<<VERDICT_JSON>>>
{
  "case_topic": "SIP — DD r4 (mốc dữ liệu 30/09/2026, as-of 29/11/2026), tâm sau quyền 51.954 đ/cp",
  "verdict": "CONFIRMED",
  "confidence": "medium",
  "mode": "DD_GENERAL",
  "model_integrity": "CONFIRMED",
  "disclosure_gap_tier": "HIGH",
  "disclosure_gap_items": [
    "Danh tính/TSĐB các CTCK đi vay 4.223,4 tỷ (68,93% không TSĐB của bên vay) và tổ chức phát hành trái phiếu 1.792,4 tỷ — khong_cong_bo; trục tổn thất 0/10/30%, tail −4.123 đ/cp",
    "Mức ròng/ha của 937,1 ha (giá thực thu, chi phí hạ tầng tương lai) — bậc C, ~36% tâm; trục ×0,75/1/1,25 ±3.501 đ/cp",
    "Số ha cho thuê 9T/2026 — khong_cong_bo; trục 21,5/43 ha",
    "Phân bổ tài sản tài chính ròng theo từng công ty con (cơ sở NCI) — khong_cong_bo; trục 9,9/20/31%",
    "Nội dung lấy ý kiến cổ đông bằng văn bản 12/2026 — đã xác minh chưa công bố trong NQ 5361 Điều 2",
    "Khả năng thu hồi tạm ứng bên liên quan cá nhân 635,5 tỷ — biến thể −2.659 đ/cp",
    "Thời điểm thu hồi VAT khấu trừ 890,5 tỷ"
  ],
  "checks": {
    "discriminator_cherry_picking": "na — DD_GENERAL; báo cáo không nêu luận điểm fear-buy/§2.5",
    "scandal_migration_risk": "pass — các mục WARNING pháp lý/quản trị (tạm ứng bên liên quan 635,5 theo TM8/TM32; cho CTCK vay không phải bên liên quan theo TM32 6T soát xét) đều được nêu kèm biến thể; không tìm thấy dấu hiệu thu hồi tài sản/giấy phép trong các nguồn được trích dẫn",
    "optimistic_comp_sotp_bias": "pass — không dùng bội số peer; kiểm chéo 12 tỷ/ha dựa trên giá chào C&W cho ra 25,8 tỷ/ha (cao hơn dải) nhưng báo cáo không dùng để nâng tâm; trục đối xứng; các thành phần SOTP (lõi, tài sản tài chính, đất, chi phí đã chi, các khoản trừ) đã tính lại khớp",
    "data_provenance": "pass — số liệu CĐKT/KQKD truy được tới notes_read_q3_2026.md (BCTC HN Q3 + riêng) và các trang 6T soát xét; tự kiểm trên ảnh NQ 5361 (4.500 đ/cp, ĐKCC 20/11) và TM31 6T; cầu vốn chủ lệch 0,2%. Lưu ý: Q3 chưa soát xét và số đọc từ ảnh scan (đã nêu)",
    "liquidity_capacity_realism": "na — báo cáo mù giá, không đưa ra khuyến nghị quy mô vị thế",
    "confirmation_bias_flipflop": "pass — không mở dd_price_zones (ràng buộc mù). Cầu r3→r4 có cả bước tăng (VAT +2.173, KTPL +387, NCI +302) lẫn bước giảm (−501, −212, −499, −430); tổng trước quyền +2,2%. Bước VAT chủ yếu là cân nhắc lại trọng số trên dữ kiện đã có trên sổ (6T soát xét chỉ xác nhận sự tồn tại, không cho biết thời điểm thu hồi) — chấp nhận được nhờ có trục p0,25=0",
    "exit_discipline_gap": "na — không có claim sizing/fear-buy",
    "missing_items": "pass — capex cam kết 234,0 (TM33, tăng trưởng, NPV0) + chi phí hạ tầng phải trả 3.262,8 trừ như dòng tiền ra; số CP 242,112943 tr (TM24, ĐHĐCĐ 04/2026 không có phát hành, CBTT tới 04/11 không có sự kiện); quỹ KTPL tồn 638,8 + dòng trích tương lai; bên liên quan (tạm ứng 635,5); kiểm toán FY2025 EY chấp nhận toàn phần, 6T soát xét sạch; một lần (thanh lý BCC 67,8) đã loại vì lõi chỉ dùng lãi gộp; đối chiếu kế toán pass; KCN: quỹ đất 937,1 ha + cam kết có. Thiếu nhỏ: chưa cộng thời gian 30/09→29/11 (+~2,1%); thời hạn sử dụng đất KCN với lõi định giá vĩnh viễn ảnh hưởng ~−1–2% phần lõi; chưa rà bảo lãnh cho bên liên quan — đều dưới 5%",
    "symmetry": "{\"too_high_checked\": 6, \"too_low_checked\": 7, \"too_low_items\": [\"định giá tại 30/09 chưa cộng 2 tháng tới 29/11: +2,1%\", \"r 13,5% nằm trên cả dải Ke 12,3–13,4%: tâm @12,3% +6,0%\", \"kiểm chéo 25,8 tỷ/ha cao hơn dải, giữ trục đối xứng: upside chưa vào tâm\", \"thuế suất công ty con 10–20% nhưng mô hình dùng 20% cho tất cả\", \"taxdef có trừ hai lần thuế đã nộp trước không: KHÔNG (thuế hiện hành 6T ≈20% LNTT) → không có upside\", \"KTPL dòng trích k×NOPAT/(r−g) có quá khắt không: đúng toán học dưới RONIC=Ke → không có upside\", \"thu hồi chi phí đất 100% theo giá vốn, không có lãi trên tạm ứng: hơi bảo thủ, nhỏ\"], \"too_high_items\": [\"VAT ghi theo mệnh giá p0,75, không chiết khấu theo lịch thu hồi như chi phí đất: −1.425 đ/cp\", \"tạm ứng bên liên quan 635,5 tính 0% tổn thất ở tâm\", \"trục NCI tối đa 31% trong khi Long Đức 42%\", \"cho CTCK vay không TSĐB: tổn thất kỳ vọng chỉ ~1.255 đ/cp\", \"giá thuê Tây Ninh −6,8% YoY nhưng trục perha đối xứng\", \"lõi định giá vĩnh viễn trong khi đất KCN có thời hạn\"]}"
  },
  "independent_verification": "Tính lại từ model_core: NOPAT lõi 768,8 tỷ; bước VAT = 766,8×(1−0,0851)×0,75/242,113 = 2.173 đ/cp (khớp); parent_net 781,1 / subs_net 4.270,0 / sàn sau quyền 11.978 (khớp); cầu vốn chủ 5.152,7+1.078,0−968,5−97,5 = 5.164,7 so với 5.176,0 (lệch 0,2%). Ảnh NQ 5361: 4.500 đ/cp, ĐKCC 20/11/2026, chi 11/12/2026; nội dung lấy ý kiến chưa công bố (khớp). TM31 6T: thuế hiện hành 199,4 tỷ ≈ 20% LNTT 6T nên taxdef không trừ hai lần.",
  "killer_objection": "Khoảng 36% tâm nằm ở mức 12 tỷ/ha ròng bậc C (không có giá thực thu/chi phí hạ tầng do công ty công bố), cùng 4,34 nghìn tỷ cho vay/trái phiếu không TSĐB tới bên chưa rõ danh tính, được tài trợ song song bằng vay ngân hàng tín chấp — trọng số 0,6 ở 0% tổn thất chỉ dựa vào 'không phải bên liên quan' theo TM32.",
  "recommended_followups": [
    "Đưa VAT khấu trừ về cùng quy ước thời gian với spent_land (pv_even theo số năm bán hết) hoặc ghi rõ lý do thu hồi theo mệnh giá (−1.425 đ/cp)",
    "Cộng thời gian 30/09→29/11 (×~1,021 trước khi trừ cổ tức) cho nhất quán as-of",
    "Thêm trục xác suất tổn thất cho tạm ứng bên liên quan 635,5 thay vì chỉ để biến thể",
    "Theo dõi phiếu lấy ý kiến cổ đông 12/2026 và BCTC kiểm toán 2026 (dự phòng tín dụng, số ha cho thuê)"
  ],
  "summary": "Mô hình r4 SIP đứng vững về mặt toàn vẹn: các con số then chốt (NOPAT, bước VAT, tài sản tài chính ròng mẹ/con, cổ tức 4.500 đ/cp, số CP) truy được tới BCTC/NQ và tính lại khớp; cầu vốn chủ lệch 0,2%; taxdef không trừ hai lần; không tìm thấy hạng mục đã công bố bị bỏ sót với tác động trên 5%. Chỗ yếu chiều đắt (VAT ghi theo mệnh giá −2,7%, tạm ứng bên liên quan 0% tổn thất, trần NCI 31%) và chiều rẻ (chưa cộng 2 tháng +2,1%, r cao hơn cả dải Ke tới +6%, upside giá đất chưa định lượng) gần như bù trừ. Rủi ro thông tin ở mức HIGH (bên vay CTCK chưa rõ danh tính, giá đất ròng bậc C, số ha cho thuê, nội dung lấy ý kiến cổ đông) nhưng đều đã được ghi nhận, đưa vào trục kịch bản và có trong bảng điều kiện đổi số."
}
<<<END_VERDICT>>>