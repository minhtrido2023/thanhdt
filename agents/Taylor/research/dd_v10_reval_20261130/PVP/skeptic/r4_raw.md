Kết quả: **CONFIRMED, độ tin cậy trung bình.** Tôi không tìm thấy lỗi tính toán, lỗi đếm hai lần hay hạng mục đã công bố mà r8 bỏ sót với tác động trên 5% tâm. Tuy vậy, cách giữ tâm ở mức r7 không nhất quán, chi tiết ở dưới.

**Đã tự kiểm lại**
- **Chạy lại mô hình** (không ghi file): tâm r7 ra 23.879,04, khớp. Ô giữa ra −857,86 và ô s=0,25/nA=3/LDT 0 ra −1.161,49, đều khớp báo cáo.
- **Cầu vốn chủ sở hữu** (`calc/reconcile.json`): 1.931,285 + 278,029 − 103,702 − 6,0 = 2.099,611, khớp đúng.
- **Tiền ròng:** tiền và đầu tư giữ đến đáo hạn trừ nợ vay ra 1.125,55. Lấy số này trừ ứng trước bị hạn chế 109,5 và số dư quỹ khen thưởng 4,45 ra 1.011,6, khớp số mô hình dùng.
- **Số cổ phiếu:** cổ tức 103,702 tỷ ứng với 103.702.452 cổ phiếu, khớp.
- **Nguồn tờ trình dự thảo DT-08:** đã đọc file txt. Tuổi khai thác tối đa 23, 17.000 LDT và giá 437 USD/LDT đều đúng. Các dự thảo ĐHĐCĐ 30/11 không có điều khoản phát hành cổ phiếu.

**Điểm yếu chính (chưa đủ ngưỡng 5% để bác bỏ)**
- **Chiều đắt:** tâm vẫn ngầm cho Apollo (đóng năm 2006) chạy 4–8 năm, tức tới tuổi 24–28. Dữ kiện có nguồn (năm đóng cộng tuổi tối đa 23 của công ty) cho thấy dấu âm ở 35/36 ô. Ô giữa là −858 (−3,6%), các ô s=0,55 ở mức −1,5 đến −2,6 nghìn.
- **Chiều rẻ:** tâm vẫn giữ khoản trừ −30% cho Aframax số 2. Con số này chỉ là ước lượng, và NPV công ty công bố là dương. Bỏ khoản này thì tâm tăng 995 (4,2%). Thanh lý MR cũng đang để 0, ước khoảng +0,9 nghìn.
- **Không nhất quán:** báo cáo loại tham số s khỏi tâm vì "không có nguồn", nhưng lại giữ khoản −30% cũng không có nguồn. Hai sai lệch này gần triệt tiêu nhau, nên tâm có thể đúng một cách tình cờ.

<<<VERDICT_JSON>>>
{
  "case_topic": "PVP DD r8 (khối đội tàu hiện hữu theo từng chiếc, mốc BCTC 30/09/2026)",
  "verdict": "CONFIRMED",
  "confidence": "medium",
  "mode": "DD_GENERAL",
  "model_integrity": "CONFIRMED",
  "disclosure_gap_tier": "MEDIUM",
  "disclosure_gap_items": [
    "Tỷ phần EBITDA/doanh thu của Pacific Apollo trong đội tàu (khong_cong_bo). Đã bao bằng dải s 0,25/0,40/0,55 và có trong bảng điều kiện đổi số §5, nhưng chỉ ở độ nhạy, không vào kịch bản có trọng số",
    "LDT của Apollo, Era, Pride (chưa có nguồn registry/Equasis)",
    "Năm đóng của Pacific Era và Pacific Pride",
    "Nghị quyết ĐHĐCĐ 30/11/2026 đã ký (mới có dự thảo; DT-08 ≤80 tr USD, theo r7 đến −414)",
    "Cơ cấu hợp đồng định hạn/giao ngay theo tàu và doanh thu vận tải cả năm 2025 theo mảng"
  ],
  "checks": {
    "discriminator_cherry_picking": "na — DD_GENERAL; báo cáo không tuyên bố fear-buy hay §2.5",
    "scandal_migration_risk": "pass — r8 không có cảnh báo pháp lý mới. Các WARNING kế thừa r7 §8 (giao dịch bên liên quan 63,3% doanh thu 6T, phụ lục FSO chưa ký, đổi ban điều hành) đã nêu, không có dấu hiệu ảnh hưởng pháp nhân hay tài sản lõi",
    "optimistic_comp_sotp_bias": "pass — không dùng comp. Đã chạy lại: tâm r7 23.879,04, ô giữa −857,86, ô s=0,25/nA=3/LDT0 −1.161,49, khớp. Lỗi nhỏ: cột 'LDT 0' không phải cận hợp lệ khi đã giả định Apollo dừng năm 2029, vì khi dừng thì phải có thu thanh lý. Cận dưới thực ở nA=3 là LDT 14–19k, cho −26 đến −1.796",
    "data_provenance": "pass — 23 tuổi tối đa, 17.000 LDT, 437 USD/LDT đã kiểm trong dự thảo tờ trình DT-08 (dd_PVP_aframax_20261125/src/4-*.txt §III, §VII). NBV 342,5 + 495,7 và khấu hao 170,9 truy về BCTC Q3 TM6. Năm đóng 2006 của Apollo chỉ từ một bài vietstock trích công ty, bậc B. Cước 70.000 USD/ngày (cận trên của s) gắn cờ [web, chưa kiểm] và chỉ dùng làm cơ sở dải, không vào tâm",
    "liquidity_capacity_realism": "na — báo cáo không có claim về quy mô vị thế",
    "confirmation_bias_flipflop": "pass (có lưu ý) — r6 23.263, r7 23.879 (+616, do đổi luật phạm vi trừ NPV, không có dữ kiện mới), r8 23.879. r8 không đổi tâm dù dữ kiện mới có nguồn (năm đóng 2006) cho dấu âm ở 35/36 ô. Có bất đối xứng: khoản ước lượng −30% (không nguồn) vẫn nằm trong tâm, còn s (không nguồn) bị loại. Báo cáo khai đã thấy tâm r7 và phản biện r3 trước khi khoá; không đọc sổ vùng giá theo ràng buộc mù",
    "exit_discipline_gap": "na — không có claim fear-buy hay sizing",
    "missing_items": "pass — capex tăng trưởng 116 tr USD (NQ 23/06) ghi NPV0; DT-08 ≤80 chỉ là độ nhạy vì NQ chưa ký. Dự thảo 30/11 không có phát hành cổ phiếu. Số cổ phiếu 103.702.452 khớp cổ tức 103,702 tỷ. Quỹ khen thưởng phúc lợi 6 tỷ/năm đã trừ. Cầu vốn clean-surplus khớp đúng. Cầu EV-to-equity: 1.125,55 − 109,5 − 4,45 = 1.011,6, khớp. NCI = 0. Dự phòng lên đà 232,9 trừ riêng. Còn thiếu nhưng nhỏ: (a) số ngày dừng tàu tăng theo tuổi (15 ngày/năm ở tuổi 20–23 theo tờ trình) và chi phí SS tuổi 20 (2,2 tr USD) chưa nối riêng vào khối Apollo, có thể trùng một phần với 232,9, cỡ dưới −100; (b) chi phí tuân thủ CII/EU ETS cho tàu 2006 chưa nêu, không có cam kết đã công bố. Không có hạng mục đã công bố nào bị bỏ sót với tác động trên 5% tâm",
    "cost_and_margin": "pass — r8 kế thừa EBITDA đội tàu của r7, chỉ đổi thời điểm kết thúc từng phần (s×E và (1−s)×E), giá vốn không giữ tuyệt đối. (i) Đối chiếu doanh thu vận tải (tỷ): 2025 chỉ có 9T/25 501,1 (quy năm 668, cả năm theo mảng chưa trích); 9T/26 quy năm 1.097; Q3×4 898; kế hoạch 2.700 chỉ có tổng, không tách mảng. Dự báo năm 1 là 898, năm 2+ là 668, thấp hơn run-rate; lý do định lượng là đọc ngành khoá trước (BDTI −41%/−61%). (ii) Biên gộp ngụ ý: nhánh xấu 24,1%/13,5%, cơ sở 31,3%/35,2%, tốt 35,6%/29,2%; so 9T/26 35,6% và Q3 31,4%. Chi phí = 6,44 + 0,4646×DT/quý (chạy lại khớp). (iii) Bước biên cơ sở năm 2+ 60,8% có cơ sở là cặp đo 9T/25 (668; 406). Rủi ro: F chỉ 6,4 tỷ/quý là gần như toàn biến đổi, fit từ 3 điểm; độ nhạy chi phí cố định −2.427 đã in. Tàu mới: NPV0 trừ khoản −30% kế thừa (xem symmetry)",
    "symmetry": {"too_high_checked": 6, "too_low_checked": 7, "too_low_items": [
      "Khoản −30% NPV Aframax số 2 trong nhánh xấu là ước lượng; NPV dự án/vốn CSH công ty công bố dương (+43.719 / +2,24 tr USD). Bỏ thì +995 (4,2%). Mâu thuẫn với luật V4 và với cách r8 loại s không nguồn khỏi tâm",
      "Thanh lý MR = 0 trong tâm dù công ty có giá 435–437 USD/LDT; +88/1.000 LDT mỗi tàu, MR ~10–11k LDT cho ~+0,9 nghìn (không có nguồn LDT)",
      "Apollo bán tàu cũ trên giá phế liệu (quyền chọn chưa tính)",
      "nA có thể là 4 nếu Apollo đóng cuối năm 2006: −254 thay vì −858 ở ô giữa",
      "Cột LDT 0 phóng đại chiều âm vì khi dừng tàu chắc chắn có thu thanh lý",
      "r 13,5% so dải Ke 12,3–13,4%: +38 đến +472",
      "Trừ sửa chữa năm 2+ có thể trùng với dự phòng 232,9: tới +903"
    ], "too_high_items": [
      "Tâm vẫn cho Apollo (2006) chạy 4–8 năm, tới tuổi 24–28: ô giữa −858, s=0,55 tới −2,6 nghìn",
      "Hàm chi phí gần như toàn biến đổi (F 6,4/quý) giữ biên EBITDA ~50% khi doanh thu giảm",
      "Biên cơ sở năm 2+ 60,8% cao hơn mức 2026 (~50%)",
      "Số ngày dừng tàu tăng theo tuổi và chi phí SS tuổi 20 chưa riêng cho Apollo",
      "Chi phí tuân thủ CII/EU ETS cho tàu 2006 chưa nêu",
      "Năm đóng MR chưa rõ, nếu ≥18 tuổi thì lưới 4–8 năm là quá dài"
    ]}
  },
  "independent_verification": "Chạy lại model_r8 trong thư mục tạm (không ghi file): tâm 23.879,04, ô giữa −857,86, ô s0,25/nA3/LDT0 −1.161,49, đều khớp. Cầu vốn 1.931,285 + 278,029 − 103,702 − 6,0 = 2.099,611, khớp đúng BCTC. Tiền ròng 718,16 + 1.015,87 − 134,95 − 473,53 − 109,53 − 4,45 = 1.011,6, khớp. Tuổi tối đa 23, LDT 17.000, giá 437 USD/LDT khớp nguyên văn tờ trình DT-08.",
  "killer_objection": "Báo cáo áp luật 'chỉ dữ kiện có nguồn vào tâm' không đối xứng. Tâm r8 vẫn ngầm cho Apollo chạy 4–8 năm, trái với dữ kiện có nguồn (2006 + trần 23 tuổi), dù chính r8 chứng minh dấu âm ở 35/36 ô (giữa −3,6%). Cùng lúc tâm giữ khoản ước lượng −30% không nguồn cho Aframax số 2 (+995 nếu bỏ). Hai sai lệch gần triệt tiêu nhau, nên tâm 23.879 đúng một phần do tình cờ, không phải do nhất quán phương pháp. Nếu s thực ≥ 0,55 thì tâm cao hơn 7–11%.",
  "recommended_followups": [
    "Xin user quyết: hoặc đưa ô giữa (s 0,40, nA 3, LDT 17.000 lớp Aframax) vào kịch bản có trọng số, hoặc đồng thời bỏ khoản −30% không nguồn, để áp luật nhất quán hai chiều",
    "Tra Equasis/registry: năm đóng và LDT của Era, Pride, Apollo (xác nhận IMO 9332810)",
    "Bỏ cột LDT 0 khỏi các cận khi nA < n, hoặc ghi rõ đây chỉ là cận phi thực tế",
    "Đối chiếu dự phòng 232,9 với kỳ SS tuổi 20 của Apollo (2,2 tr USD theo tờ trình) để tránh đếm hai lần",
    "Lấy NQ ĐHĐCĐ 30/11 đã ký"
  ],
  "summary": "r8 tái lập đúng tâm r7 (23.879 trước chiết khấu thanh khoản); lưới độ nhạy theo từng tàu và các nguồn then chốt đều kiểm lại khớp, cầu vốn và tiền ròng khớp BCTC. Không có lỗi tính toán, đếm hai lần hay bỏ sót hạng mục đã công bố trên 5% tâm, nên model_integrity = CONFIRMED. Tỷ phần EBITDA của Apollo, LDT và năm đóng MR chưa được công bố; báo cáo đã bao chúng bằng dải và ghi điều kiện đổi số, nên khoảng trống thông tin ở mức MEDIUM. Điểm yếu thực sự là áp luật nguồn không nhất quán: loại s (dấu âm đã rõ, giữa −3,6%) khỏi tâm nhưng giữ −30% NPV tàu mới không nguồn (+4,2% nếu bỏ). Hai bên gần bù nhau nên tâm hiện tại hợp lý theo kết quả nhưng chưa vững về phương pháp. Không tra giá thị trường; báo cáo cũng không chứa giá thị trường."
}
<<<END_VERDICT>>>