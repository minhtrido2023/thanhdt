**Kết luận: REFUTED, độ tin cậy trung bình.** Lỗi then chốt nằm ở cách kiểm hai mỏ mới (Tân Lập 1 khu 1 và Minh Hòa), được ghi theo sổ với giả định NPV = 0. Đòn 9(c) không qua.

**Lỗi chính (làm tâm quá CAO):**
- §5 viết rằng biên EBIT ~54% cần để NPV = 0 "khớp nhánh giá cấu trúc (~57% Tân Lập 2027)". So sánh này sai: đem biên **gộp** của Tân Lập **năm 2027** đặt cạnh biên **EBIT** mà mỏ mới cần, trong khi mỏ mới chỉ vận hành từ 2028.
- Tôi tự tính lại bằng chính giá kịch bản cơ sở của mô hình (380→360→340→320; REL 0,91; costA 145,2; vốn đầu tư 1.500 tỷ). Biên EBIT mỏ mới chỉ 48%→41% (đường g2031) hoặc 51%→47,5% (đường real). NPV toàn dự án ra −372 tỷ và −90 tỷ, tức khoảng −3.900 và −945 đ/cp. Bình quân hai đường khoảng −2.400 đ/cp, bằng ~15% tâm, ngay trong kịch bản cơ sở.
- Dòng "hai mỏ mới, hai phía có trọng số −2.078" ở §6 không thật sự là hai phía. Trong `model_r5.mine_val`, nhánh tăng chỉ chạy cho `tot`, nhánh giảm chỉ chạy cho `xau`/`rat_xau`. Kịch bản `co_so` (trọng số 50%) không bao giờ được định giá, nên rủi ro bị đánh giá thấp.
- Vốn 1.500 tỷ và công suất mỏ đều lấy từ nghị quyết và quyết định đã công bố. Đường giá dùng cho mỏ mới cũng là đường giá đang định giá Tân Lập. Vì vậy lập luận "không có cơ sở độc lập" để không đưa mỏ mới vào tâm là không nhất quán.

**Lỗ hổng khác (chiều cao):**
- **BOT ĐT743:** chính §9 nêu quyền thu phí đã hao mòn hết, dấu hiệu thời hạn theo kế toán có thể đã hết. Vậy mà mô hình vẫn giữ 2–8 năm thu phí, không có nhánh 0 năm. Phần BOT chiếm khoảng 860 đ/cp, ~5,3% tâm.
- **Ký quỹ/nghĩa vụ phục hồi môi trường:** nằm trong BCTC đã công bố nhưng báo cáo ghi "chưa đọc".
- **Quét pháp lý sau 05/11:** chưa làm.
- **Đỉnh lợi nhuận:** ROE TTM/5 năm = 2,86 và phân vị lịch sử 70–79 được báo cáo hiển thị nhưng không tác động gì lên tâm.
- **Bước +296 (sản lượng 1,30 phẳng):** là diễn giải lại, không có dữ liệu mới. Sản lượng và biên/m³ được hiệu chỉnh chung vào lãi gộp 9T, nên độ nhạy 1,20/1,40 khai sai: nếu sản lượng thật đã là 1,40 thì không có phần tăng.

**Chiều thấp (đã kiểm từng mục):**
- Trích quỹ 11% đang tính trên NOPAT thay vì LNST sau lãi vay, nên trừ hơi nhiều, khoảng +100 đ/cp.
- Lãi gộp BOT để 32 tỷ, thấp hơn mức chạy thực 9T ×4/3 là 34,2 tỷ.
- r 13,5% nằm trên trần dải Ke 12,3–13,4%; ở 12,3% tâm cao hơn 3,15%.
- Chi phí mỏ mới chưa giảm theo quy mô (2,13 so với 1,30 triệu m³ hiệu chỉnh).
- Đường real cho NPV mỏ mới gần 0.

Không mục nào đủ bù lỗi chính.

**Đã kiểm độc lập, khớp:**
- Tài chính ròng = −116,561 tỷ.
- Cầu nối vốn chủ: 1389,17 + 231,77 − 60 − 12,25 − 2,69 = 1546,00.
- Biên gộp: 9T 38,1%, Q3 35,9%, 6T 39,2%.
- Tân Lập 2027: doanh thu đá 449,5, lãi gộp 255,1, biên 56,8%.
- Hệ số quy đổi tỷ đồng → đ/cp 10,476; độ nhạy ~118 đ/cp mỗi 1pp tỷ lệ quỹ.

Tôi không mở `post_lock/px.csv` hay `kb/dd_price_zones.json`. Có một số giá cũ hiện ra trong `assumptions_r3.json` khi đọc file, tôi bỏ qua.

<<<VERDICT_JSON>>>
{
  "case_topic": "MVC DD r4 (V10 reval, BCTC 30/09/2026) — tâm 16.174 đ/cp trước CK",
  "verdict": "REFUTED",
  "confidence": "medium",
  "mode": "DD_GENERAL",
  "model_integrity": "REFUTED",
  "disclosure_gap_tier": "MEDIUM",
  "disclosure_gap_items": ["Hạn giấy phép + sản lượng Tân Lập (khong_cong_bo, searched BCTN25/BCTC Q3/ĐHĐCĐ26; bounded 2035/W/2045 + bảng điều kiện)", "Hạn thu phí BOT ĐT743 (chưa công bố theo các vòng trước; nhưng quyền thu phí hao mòn hết 200,25/200,25 gợi ý hạn kế toán đã hết — nhánh 0 năm vắng)", "Tỷ lệ cổ tức NNC về MVC (f 0/0,5/1 bounded)", "Giấy phép khai thác 2 mỏ mới (bounded bằng trễ)", "Kế hoạch vốn cụm công nghiệp ≤500 tỷ"],
  "checks": {
    "discriminator_cherry_picking": "na — DD_GENERAL, báo cáo không đưa ra luận điểm fear-buy/§2.5",
    "scandal_migration_risk": "fail(partial) — các WARNING đã được nêu (sở hữu chéo 44,07%↔10,3%, Chủ tịch trùng; ủy quyền nâng NNC lên 51% sẽ kích hoạt Điều 195 LDN buộc gỡ 10,3% chéo — 'chưa hỏi'); quét pháp lý sau 05/11 chưa làm; ký quỹ phục hồi môi trường (thuyết minh BCTC đã công bố) chưa đọc",
    "optimistic_comp_sotp_bias": "fail — chân mỏ mới đặt NPV0 = sổ 438 tỷ; tự tính bằng chính đường giá co_so của mô hình (380/360/340/320, REL .91, costA 145,2, vốn 1.500): NPV toàn dự án −372 tỷ (g2031) / −90 tỷ (real) ⇒ ≈ −3.900 / −945 đ/cp, bình quân ≈ −2.400 (~15% tâm) chỉ riêng kịch bản cơ sở; dòng độ nhạy 'hai phía −2.078' bỏ hẳn co_so (mine_val chỉ tính 'up' ở tot, 'mine_xau' ở xau/rat_xau)",
    "data_provenance": "pass(partial) — NETFIN 6 số khớp BCTC HN Q3/26 theo assumptions_r3; lãi gộp 9T 251,19/659,39 lấy từ cột lũy kế; sản lượng 1,30 và tách gạch/xăng ~8/~10 là ước lượng có ghi nhãn; lãi gộp 2025 '~187' suy từ GPM_P0 TTM × DT thay vì đọc thẳng KQKD 2025",
    "liquidity_capacity_realism": "na — sizing 2% NAV chỉ là ghi chú nội bộ; chiết khấu thanh khoản đo sau khoá, ngoài phạm vi",
    "confirmation_bias_flipflop": "pass(weak) — bridge r3→r4: bước 1 (NNC r4b, −585) và bước 3 (NQ ĐHĐCĐ quỹ 11%, −1.296) là dữ kiện mới; bước 2 (+296, SL Tân Lập 1,30 phẳng) là diễn giải lại không có dữ liệu mới (bậc C+); không mở dd_price_zones theo ràng buộc mù của brief",
    "exit_discipline_gap": "na — không có claim sizing/fear-buy; Change-Condition Table hai chiều có mặt (§7)",
    "missing_items": "fail — (1) capex cam kết 1.500 tỷ có, nhưng phép thử NPV0/biên EBIT sai so sánh (gross 2027 vs EBIT 2028+) → ~−2.400 đ/cp co_so; (2) ký quỹ/nghĩa vụ phục hồi môi trường: đã công bố trong thuyết minh, chưa đọc (ảnh hưởng chưa định lượng, ước 1–5%); (3) BOT: hao mòn hết nhưng không có nhánh hạn = 0 (BOT ≈ 860 đ/cp, 5,3% tâm); (4) quỹ KTPL/thù lao: đã xử lý (11% trên LNST riêng 9T 211,9 + Q4 + vận hành + cổ tức NNC); (5) số cổ phiếu 100 tr, không có sự kiện CA — pass; (6) đối chiếu kế toán: cầu nối vốn chủ 1389,17+231,77−60−12,25−2,69=1546,00 khớp, NCI 0 — pass; (7) kiểm toán: bản soát xét 6T/BCTC Q3 có, KT 2025 có — pass; (8) giấy phép/hạn khai thác: chưa công bố, có bounded",
    "cost_and_margin": "fail — (i) DT: 2025 thực 747 / 9T×4/3 879 / Q3×4 886 / KH 700 (bị vượt, không làm neo hợp lý) / mô hình không dự báo DT gộp, chỉ dự báo theo mảng: đá ~450 + BOT 58 + DV 14 + gạch/xăng ≈364 ngụ ý; lãi gộp 2027 ~320 so Q3×4 318, so 9T×4/3 335 (−4%, có lý do giá/chi phí) — pass. 'Khác': DV 9T 6,93→9,2/năm khớp; BOT 9T 25,67→34,2/năm so mô hình 32 (thấp nhẹ). (ii) Biên gộp đá Tân Lập từng năm (tự tính, co_so): g2031 56,8/53,0/48,7/43,9/43,9%… 2027–31; real 58,0/55,7/53,1/50,1%; báo cáo chỉ nêu 2027–28 — giá vốn co giãn theo sản lượng +3%/năm đúng (fixfac), không giữ tuyệt đối — pass; so 9T HN 38,1%, Q3 35,9% (gộp mảng thấp biên) — không so trực tiếp được. (iii) Biên EBIT ngụ ý dự án mới NPV0 = 54% được nêu nhưng kiểm sai: mô hình tự cho biên EBIT mỏ mới 48%→41% (g2031) / 51%→47,5% (real) ⇒ NPV0 lạc quan ngay ở kịch bản cơ sở, chênh >5% tâm — FAIL",
    "symmetry": "{\"too_high_checked\": 7, \"too_low_checked\": 9, \"too_low_items\": [\"quỹ 11% tính trên NOPAT thay vì LNST sau lãi vay ròng (~+100 đ/cp)\", \"BOT GP 32 vs run-rate 9T 34,2 (~+0,4%)\", \"r 13,5% trên trần dải Ke 12,3–13,4 (β=1 giả định; Ke 12,3% ⇒ +3,15%)\", \"chi phí mỏ mới = costA Tân Lập không hưởng lợi quy mô 2,13 vs 1,30 tr m³ (upside chưa lượng)\", \"đường real: NPV mỏ mới chỉ −90 tỷ (gần 0)\", \"SL Tân Lập 1,40: không phải upside thật vì SL và biên/m³ hiệu chỉnh chung trên lãi gộp 9T\", \"đường giá 380→320 kế thừa có thể quá khắt nếu giá 2026 giữ — nhưng ROE TTM/5Y 2,86 và phân vị 70–79 chống lại\", \"f cổ tức NNC = 0 ⇒ +192\", \"CK holding base 0% đã là mức thuận lợi nhất — không còn upside\"]}"
  },
  "independent_verification": "Tự tính lại: NETFIN = 117,395+274,416+20−461,848−60−6,524 = −116,561 (khớp reconcile); cầu nối vốn chủ khớp 1.546,0; biên 9T 38,09%, Q3 35,87%, 6T 39,2% khớp; Tân Lập 2027 DT 449,54 / LG 255,12 / 56,75% khớp; MULT 10,476 đ/cp/tỷ, quỹ ≈118 đ/cp mỗi 1pp khớp. KHÔNG khớp: luận điểm NPV0 'khớp nhánh cấu trúc' — mô phỏng lại mine_cf ở co_so ra NPV −372 tỷ (g2031) / −90 tỷ (real).",
  "killer_objection": "Hai mỏ mới (1.500 tỷ, gần bằng toàn bộ vốn chủ) được ghi NPV0 nhờ một phép thử biên so nhầm biên gộp Tân Lập 2027 với biên EBIT mỏ mới 2028+; chính đường giá cơ sở của mô hình cho NPV âm ≈ −2.400 đ/cp (~15% tâm), và độ nhạy 'hai phía' bỏ hẳn kịch bản co_so trọng số 50%.",
  "recommended_followups": ["Định giá mine_val cho co_so (cả g2031/real) và báo độ nhạy hai phía đầy đủ; hoặc trình người dùng quyết rõ quy ước NPV0 kèm số co_so", "Đọc thuyết minh TSCĐ vô hình BOT ĐT743 (thời gian khấu hao/hạn thu) và thêm nhánh hạn = 0", "Đọc thuyết minh ký quỹ/dự phòng phục hồi môi trường Tân Lập + 2 mỏ mới", "Quét pháp lý sau 05/11; xử lý kịch bản Điều 195 nếu MVC nâng NNC lên 51%", "Bổ sung bảng biên gộp/EBIT từng năm 2027–2040 cho Tân Lập", "Đọc thẳng lãi gộp 2025 từ KQKD KT25 thay cho GPM_P0×DT"],
  "summary": "Các số liệu kế toán chính (NETFIN, cầu nối vốn chủ, biên 9T/Q3, biên Tân Lập 2027, cơ chế trích quỹ 11%) đều tái lập khớp, và báo cáo xử lý quỹ phúc lợi đúng chuẩn. Nhưng chân mỏ mới (1.500 tỷ) giữ NPV0 dựa trên phép thử biên so sai đại lượng: biên gộp 2027 của Tân Lập đặt cạnh biên EBIT cần cho mỏ mới từ 2028. Chạy lại bằng chính đường giá cơ sở của mô hình, biên EBIT mỏ mới chỉ 41–51%, NPV toàn dự án −90 đến −372 tỷ, tức khoảng −945 đến −3.900 đ/cp. Dòng độ nhạy 'hai phía −2.078' lại bỏ qua kịch bản co_so 50%. Vì vậy tâm 16.174 nhiều khả năng quá cao trên 5%. Phụ thêm: hạn BOT có thể đã hết theo kế toán (hao mòn hết) mà không có nhánh 0 năm; ký quỹ phục hồi môi trường chưa đọc; quét pháp lý chưa làm. Các điểm chiều thấp (quỹ trừ trên NOPAT, r ở trần dải Ke, BOT run-rate) cộng lại nhỏ hơn nhiều so với lỗi chiều cao. Không tra giá thị trường; các giá cũ lọt vào file giả định r3 đã được bỏ qua."
}
<<<END_VERDICT>>>