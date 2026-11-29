**Kết luận: CONFIRMED, độ tin cậy trung bình. `model_integrity` = CONFIRMED, `disclosure_gap_tier` = MEDIUM.** Mô hình r5 không có lỗi tính, không đếm đôi, không bỏ sót văn bản đã công bố nào có tác động trên 5% tâm. Mức tăng +12,3% chủ yếu đến từ việc sửa một lỗi thật của r4b. Chỗ yếu nằm ở các giả định [UL]: độ bền của biên 9T và biên hiệu chỉnh 42% của Nghi Sơn.

**Số đã tự kiểm lại trên ảnh BCTC hợp nhất Q3/2026 (p07):**
- Doanh thu thuần 9T là 7.009,46; lợi nhuận gộp 9T là 1.451,19; lợi nhuận gộp Q3 là 506,35. Khớp.
- Chi phí bán hàng 242,77 cộng chi phí quản lý 154,66 bằng 397,43, tức 5,67% doanh thu. Khớp.
- Lợi nhuận của cổ đông không kiểm soát 9T là 102,29 trên tổng 1.369,39, tức S_NP = 7,5%. Khớp.
- Biên gộp bỏ dự phòng: 9T là 1.651,19/7.009,46 = 23,56%; Q3 là 24,55%; Q2 là 23,01%. Khớp.
- Dự phòng 100/quý nằm trong giá vốn: chi phí quản lý Q3 chỉ 48,96 và chi phí khác 38,42, nên khoản 100 không thể nằm ở hai dòng này. Suy luận này có cơ sở.
- r4b giữ giá vốn cố định (2.469,45 − 506,35) × 4 − 400 = 7.452,4 trên doanh thu 9.261, nên biên còn 19,5%. Trong khi đó lợi nhuận gộp bỏ dự phòng Q3×4 là 2.425. Như vậy lỗi của r4b là thật.
- Tự tính thô bước s2: chênh lợi nhuận gộp khoảng +380 đến +400/năm cho ra khoảng +5.500 đ/cp. Báo cáo ghi +5.066, cùng bậc độ lớn.
- Dòng 128 của `model_r5.py`: `other` đã bỏ NS_CIP và thay bằng `ns_term`, nên không đếm đôi Nghi Sơn.
- Chạy lại mô hình trong bản sao tạm thất bại (rc=1), nên con số 45.078 chưa được tái lập bằng máy.

**Chiều ĐẮT (tâm có thể quá cao):**
- Bước +1pp biên năm 2028 thừa kế từ r7 mà không có cơ sở trong r5. Bước này đi thẳng vào giá trị cuối kỳ Gordon, khoảng +1.200 đ/cp (~2,7%).
- T_TERM 15% không có độ nhạy trong r5. Nếu ưu đãi thuế hết và thuế về 20% thì tâm giảm đáng kể.
- Nghi Sơn cần biên EBIT 42% mới đạt NPV = 0. Với biên kiểu CSV 12% thì tâm còn 40.218 (−10,8%). Báo cáo có nêu, nhưng chưa có trọng số kịch bản.
- Biên 9T có thể được đỡ bởi tồn kho quặng giá thấp. Q2, quý thấp nhất, chỉ 23,0%.
- Nhà máy Cồn sắp chuyển nhượng (doanh thu 226, nằm trong dòng "khác") chưa được loại khỏi mô hình. Tác động khoảng −0,3%.
- Q4_EX có thể vẫn lấy theo nền r2 cũ, chưa cập nhật.

**Chiều RẺ (tâm có thể quá thấp):**
- Ke 13,5% nằm trên dải 12,3–13,4%. Ke 13,4% cho 45.630; Ke 12,3% cho 48.196.
- Lỗi Nghi Sơn bị nhân (1 − S_EQ) dù DGC sở hữu 100% đã được phát hiện nhưng chưa áp: +110 đ/cp.
- Giá lưu huỳnh đầu vào giảm nhưng không được cộng lợi ích.
- Nếu neo biên theo Q3 (24,6%, 100% quặng nhập) thì tâm là 47.169.
- RONIC = Ke nghĩa là tăng trưởng không tạo giá trị, một giả định khắt khe.
- Nhánh mở lại mỏ chỉ cộng +500 lợi nhuận gộp năm 2028.

**Về đòn 6 (lật ngược so với bản trước):** Tôi không mở `kb/dd_price_zones.json` theo ràng buộc của nhiệm vụ, nên chỉ so được với r4b ngay trong báo cáo. Bản r5 được kích hoạt bởi giả thuyết của user, nhưng mức tăng dựa trên biên đo được trong BCTC, không phải diễn giải lại cùng dữ kiện theo hướng thuận lợi hơn.

<<<VERDICT_JSON>>>
{
  "case_topic": "DGC r5 — dựng lại doanh thu 2027–28 theo dòng, biên gộp neo 9T/2026, SG&A %, Nghi Sơn DCF (tâm sau CK 45.078, +12,3% vs r4b)",
  "verdict": "CONFIRMED",
  "confidence": "medium",
  "mode": "DD_GENERAL",
  "model_integrity": "CONFIRMED",
  "disclosure_gap_tier": "MEDIUM",
  "disclosure_gap_items": [
    "Tách doanh thu/biên theo mảng Q1 và Q3/2026 (chỉ Q2 có số DSC; Q1/Q3 [UL] — WebSearch 29/11 không ra)",
    "Số vận hành Nghi Sơn (doanh thu đầy tải 1.400 [UL], biên hiệu chỉnh 42% để NPV=0) — chưa có tin vận hành, CBTT mới nhất 16/10",
    "Capex môi trường/tuân thủ sau vụ án và bản chất phần dự phòng 100 tỷ Q3 — khong_cong_bo (searched), được giữ ở trục dự phòng 1/3",
    "Giá/đối tác chuyển nhượng Nhà máy Cồn (NQ HĐQT 16, 09/06) — chưa công bố",
    "Hậu quả tài chính vụ án (kiểm toán ngoại trừ FY2025 không định lượng) — để ở trục WARNING"
  ],
  "checks": {
    "discriminator_cherry_picking": "na — báo cáo DD_GENERAL không đưa ra tuyên bố fear-buy/§2.5",
    "scandal_migration_risk": "pass — vụ án (truy tố 17/03/2026, ý kiến ngoại trừ FY2025) được giữ là WARNING, có trục pháp lý 42.151; legal_scan 29/11 không thấy tin tịch thu tài sản/thu hồi giấy phép mới; khai trường 25/19B đã đóng được mô hình hoá (nhánh mở lại w=0,5 cách B)",
    "optimistic_comp_sotp_bias": "pass (có lưu ý) — không dùng comp; Nghi Sơn đổi từ sổ sách 1.408,8 sang PV hiệu chỉnh NPV=0 (Δ+5, luật 20). Lưu ý: biên ẩn 42%/ROIC 16,7% là phi thực tế; biên CSV 12% ⇒ 40.218 (−10,8%), đã nêu là rủi ro giảm lớn nhất nhưng chưa vào kịch bản",
    "data_provenance": "pass — tự kiểm trên ảnh BCTC HN Q3 p07: DT 9T 7.009,46, LN gộp 9T 1.451,19, Q3 506,35, BH 242,77 + QLDN 154,66 = 397,43 (5,67%), LN CĐKKS 9T 102,29/1.369,39; doanh thu theo dòng 2025 trích BCTN tr.9 [A]; DSC Q2 [B]; Q1/Q3 tách [UL] được gắn nhãn đúng",
    "liquidity_capacity_realism": "na — không đề xuất quy mô vị thế; CK thanh khoản 0,79% theo công thức chuẩn",
    "confirmation_bias_flipflop": "pass — +12,3% so với r4b; bản r5 được kích hoạt bởi giả thuyết của user nhưng mức tăng do sửa lỗi kiểm chứng được: r4b giữ giá vốn cố định 7.452 (= (2.469,45−506,35)×4−400) trên doanh thu đã hạ còn 9.261 ⇒ biên 19,5%, mâu thuẫn với biên bỏ dự phòng đo được 23,56% (9T) / 24,55% (Q3). Không mở kb/dd_price_zones.json theo ràng buộc mù của nhiệm vụ",
    "exit_discipline_gap": "na — không có tuyên bố sizing/fear-buy",
    "missing_items": "pass — capex cam kết: Nghi Sơn còn lại 991,2 (2.400 − XDCB 1.408,8) đã trừ trong PV; 7 hạng mục 2026 không có số tiền và capex môi trường là khong_cong_bo, được giữ ở trục dự phòng; cổ phiếu 379.779.286 (30/09); giấy phép/khai trường có mô hình hoá; quỹ KTPL: số dư 592,8 đã trừ + k 6,07% (chỉ trên lõi, không tính trên Nghi Sơn — không đáng kể ở NPV=0); kiểm toán ngoại trừ FY2025 đã nêu; dự phòng một lần đã bỏ khỏi biên và tách trục (đã kiểm: chi phí quản lý Q3 48,96 và chi phí khác 38,42 nên khoản 100 nằm trong giá vốn); đối soát: không đếm đôi NS_CIP (dòng 128 model_r5.py). Thiếu nhỏ: (a) doanh thu Cồn 226 chưa loại dù đã có chủ trương bán (~−0,3% tâm); (b) bước +1pp biên 2028 thừa kế từ r7 không có cơ sở r5 (~+1.200 đ/cp, ~2,7%); (c) chưa có độ nhạy T_TERM 15% vs 20%; (d) lỗi (1−S_EQ) trên Nghi Sơn chưa áp (+110). Không mục nào >5% tâm",
    "symmetry": "{too_high_checked: 7, too_low_checked: 7, too_low_items: [\"r 13,5% nằm trên dải Ke 12,3–13,4% (13,4% ⇒ 45.630; 12,3% ⇒ 48.196)\", \"Nghi Sơn bị nhân (1−S_EQ) dù sở hữu 100% (+110, phát hiện nhưng chưa áp)\", \"giá lưu huỳnh Q4 5.927 vs 7.541–8.794 CNY không được cộng lợi ích\", \"biên neo Q3 24,6% (100% quặng nhập) ⇒ 47.169\", \"RONIC=Ke: tăng trưởng không tạo giá trị\", \"nhánh mở lại khai trường chỉ +500 LN gộp 2028, không cộng doanh thu phân bón hồi phục\", \"dự phòng vĩnh viễn được trọng số 1/3 dù TM19 mô tả là ước tính theo kỳ\"]; too_high: [\"+1pp biên 2028 không có cơ sở (~+2,7%)\", \"T_TERM 15% không có độ nhạy\", \"Nghi Sơn biên ẩn 42% (CSV 12% ⇒ −10,8%)\", \"biên 9T có thể được đỡ bởi tồn kho quặng rẻ (Q2 23,0%)\", \"dòng khác 1.700 > Q2 đo 1.264 (⇒ 44.925)\", \"doanh thu Cồn 226 chưa loại\", \"Q4_EX có thể vẫn theo nền r2\"]}"
  },
  "independent_verification": "Đọc ảnh BCTC HN Q3/2026 p07: DT thuần 9T 7.009,46; LN gộp 9T 1.451,19 và Q3 506,35; CP bán hàng 242,77 + QLDN 154,66 = 397,43 (5,67%); LN CĐKKS 102,29 ⇒ S_NP 7,5% — tất cả khớp. Tự tính lại biên bỏ dự phòng 23,56% / Q3 24,55% / Q2 23,01% (khớp); giá vốn r4b 7.452,4 (khớp lỗi được nêu); ước thô bước s2 ≈ +5.500 đ/cp vs báo cáo +5.066 (cùng bậc độ lớn). Chạy lại model_r5.py trong bản sao tạm thất bại (rc=1), nên con số 45.078 chưa được tái lập bằng máy.",
  "killer_objection": "Gần như toàn bộ +12,3% nằm ở s2 (+5.066), dựa trên giả định biên bỏ dự phòng 9T/2026 (23,56%) bền vững cho 2027 và giá trị cuối kỳ, cộng thêm bước +1pp năm 2028 không có cơ sở. Nếu 9T được đỡ bởi tồn kho quặng giá thấp (tồn kho nguyên liệu Q3 giảm 122) hoặc biên quay về mức Q2 (23,0%), đồng thời Nghi Sơn chỉ đạt biên kiểu CSV, tâm sẽ về khoảng 38–40k thay vì 45k.",
  "recommended_followups": [
    "Ghi cơ sở hoặc bỏ bước +1pp biên 2028 thừa kế từ r7 (nằm trong giá trị cuối kỳ, ~2,7% tâm)",
    "Thêm độ nhạy T_TERM 20% (khi ưu đãi thuế hết)",
    "Áp sửa ns_full_own (+110) hoặc ghi lý do không áp",
    "Loại doanh thu Cồn 226 khỏi dòng khác (hoặc nêu đây là độ nhạy) khi có NQ chuyển nhượng chính thức",
    "Đưa kịch bản Nghi Sơn biên thấp (CSV 12%) vào lưới có trọng số thay vì chỉ để ở độ nhạy; thêm điều kiện thay đổi vào bảng: số vận hành Q1–Q2/2027",
    "Kiểm tồn kho nguyên liệu / giá vốn quặng nhập trong BCTC Q4/2026 để xác nhận biên 23,5–24,6% không phải do tồn kho rẻ",
    "Sửa lỗi chạy lại model_r5.py để tái lập 45.078 bằng máy"
  ],
  "summary": "r5 sửa một lỗi thật của r4b: giá vốn cố định trên doanh thu đã hạ khiến biên gộp còn 19,5%, trái với biên bỏ dự phòng đo được 23,56% (9T) và 24,55% (Q3). Mọi số BCTC then chốt đã được kiểm lại trên ảnh trang và khớp. Không có đếm đôi Nghi Sơn. Không bỏ sót văn bản đã công bố nào có tác động >5% tâm. Các khoảng trống do doanh nghiệp chưa công bố (tách mảng Q1/Q3, vận hành Nghi Sơn, capex môi trường, giá bán Nhà máy Cồn) đã được gắn nhãn [UL]/khong_cong_bo và đặt ở trục/độ nhạy, nên disclosure gap ở mức MEDIUM. Hai chiều: chiều đắt có bước +1pp năm 2028 không có cơ sở, chưa có độ nhạy thuế dài hạn, và biên ẩn 42% của Nghi Sơn (rủi ro −10,8%); chiều rẻ có r nằm trên dải Ke, lỗi sở hữu Nghi Sơn chưa áp và lợi ích giá lưu huỳnh chưa cộng. Không phát hiện nào đủ để bác mô hình, nhưng tâm 45k phụ thuộc mạnh vào độ bền biên 9T."
}
<<<END_VERDICT>>>