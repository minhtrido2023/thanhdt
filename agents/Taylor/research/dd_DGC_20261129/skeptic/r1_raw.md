**Kết luận: CONFIRMED, độ tin cậy trung bình.** Tôi tái lập được đúng tâm 40.814 đ/cp. Hai số nguồn then chốt khớp với ảnh BCTC. Có một lỗi phương pháp ở bước trừ quỹ khen thưởng phúc lợi (KTPL) làm tâm cao hơn thực khoảng 1,5–2%, chưa tới ngưỡng 5% nên không bác bỏ mô hình.

**Đã kiểm độc lập (khớp)**
- TM20 p37 (BCTC HN Q3/2026): trích KTPL phần mẹ là 181.585.141.762 đ; LNST mẹ 2025 là 2.990.397.053.977 đ.
- Cầu vốn chủ phần mẹ: 15.370,8 − 344,2 + 1.267,1 − 3.038,2 − 181,6 = 13.073,9, bằng 13.474,6 − 400,7.
- Tiền ròng: 9.761,2 − 1.391,0 − 592,8 = 7.777,4.
- Chạy lại `model_r4.py` ra đúng 40.814 đ/cp.

**Điểm yếu chính (làm tâm quá CAO)**
1. **Hệ số KTPL nhân vào dòng tiền sau tái đầu tư thay vì vào LNST.** Code tính `core *= (1 − k)`, mà `core` là NOPAT × (1 − g/r) = NOPAT × 0,778. Quỹ trích trên LNST trước tái đầu tư, nên phần trừ bị thiếu một hệ số 0,778. Chạy lại với k/0,778 thì tâm giảm 383 đ/cp (−0,94%).
2. **KTPL không trừ trên thu nhập lãi tiền gửi.** Tiền gửi 9.761 tỷ được tính theo mệnh giá, ngoài phần lõi. Nhưng tỷ lệ 6,07% lấy trên tổng LNST, mà tổng này có cả lãi tiền gửi. Phần rò này khoảng −385 đến −500 đ/cp (lãi 5–6,5%, giả định giữ tiền vĩnh viễn, nên đây là cận trên).
3. **Bù một phần theo chiều ngược lại.** Tờ trình 04/2026/TT-HĐQT (NQ ĐHĐCĐ p20) quy định quỹ KTPL bằng 6% của "lợi nhuận để phân phối" 2.848,6 tỷ. Tỷ lệ chính thức vì vậy là 5,72% LNST, không phải 6,07%, tức +79 đ/cp. Báo cáo §9 tự nhận chưa đọc NQ này, dù file có sẵn trong `src/`.
4. **Tổng hợp:** khoảng −700 đến −800 đ/cp (≈ −1,8%), dưới ngưỡng 5%.

**Đòn 8 (hạng mục thiếu)**
Đã đi hết danh sách kiểm. Các mục đều có mặt hoặc là `khong_cong_bo` đã ghi nguồn đã tìm (`searched`) và được chặn biên đúng chuẩn:
- giấy phép và trữ lượng mỏ KT25/19B;
- capex tuân thủ D3;
- hậu quả vụ án;
- 7 hạng mục đầu tư 2026 không có số tiền;
- chuyển nhượng Nhà máy Cồn Đức Giang.

Không phát hiện hạng mục đã công bố bị bỏ sót.

**Không kiểm được:** đòn 6 (đối chiếu với các lần định giá trước) vì nhiệm vụ cấm mở `kb/dd_price_zones.json`. Tôi chỉ dựa vào cầu nối r3b → r4 trong chính báo cáo.

<<<VERDICT_JSON>>>
{
  "case_topic": "DGC — DD r4 (data 30/09/2026, as-of 29/11/2026), centre 40.814 đ/cp",
  "verdict": "CONFIRMED",
  "confidence": "medium",
  "mode": "DD_GENERAL",
  "model_integrity": "CONFIRMED",
  "disclosure_gap_tier": "HIGH",
  "disclosure_gap_items": [
    "Thời hạn giấy phép + trữ lượng KT25/19B (khong_cong_bo, searched; mở lại w=0,5 cách B, độ nhạy 5 năm +2.509)",
    "Capex tuân thủ môi trường D3 sau vụ án (khong_cong_bo; độ nhạy −255 đ/cp mỗi 100 tỷ)",
    "Bản chất/độ lặp của dự phòng phục hồi môi trường 100 tỷ/quý (nhánh vĩnh viễn −7.228 đ/cp, trọng số 1/3)",
    "Hậu quả tài chính vụ án với pháp nhân (trục pháp lý 37.863 ngoài base, WARNING)",
    "Giá/bên mua Nhà máy Cồn Đức Giang (NQ HĐQT 16) và số tiền 7 hạng mục đầu tư 2026"
  ],
  "checks": {
    "discriminator_cherry_picking": "na — DD_GENERAL, báo cáo không tự nhận fear-buy §2/§2.5",
    "scandal_migration_risk": "pass — vụ án KT25, ngoại trừ kiểm toán và HOSE cảnh báo/hạn chế được nêu là WARNING, có trục song song haircut tiền ròng 3/9/29% (37.863); legal_scan 29/11 không thấy khởi tố pháp nhân hay thu hồi giấy phép; Change-Condition Table có trigger định lượng",
    "optimistic_comp_sotp_bias": "pass — không dùng comp; DCF lõi + tiền ròng theo mệnh giá + Nghi Sơn theo giá vốn (NPV0) với trục ±500; RONIC=Ke (không thưởng moat); bỏ biên vĩnh viễn khi mở lại mỏ (cách B)",
    "data_provenance": "pass — tự kiểm trên ảnh p37: KTPL 181.585.141.762 và LNST mẹ 2025 2.990.397.053.977 khớp; NQ ĐHĐCĐ p20 xác nhận LNST mẹ 2.990,397 và cổ tức 80% = 3.038,2 tỷ khớp dòng chi cổ tức ở p37. Lệch nhỏ: tỷ lệ KTPL chính thức là 6% × LN để phân phối (= 5,72% LNST), không phải 6,07%; báo cáo tự nhận chưa đọc NQ",
    "liquidity_capacity_realism": "na — báo cáo không có khuyến nghị tỷ trọng/sizing",
    "confirmation_bias_flipflop": "pass (giới hạn) — cầu nối r3b 42.154 → r4 40.814 nằm hết ở một đính chính phương pháp (KTPL L13), đi xuống, có biến thể no_ktpl_flow để đối chiếu; không đổi trọng số khi không có dữ kiện A/B. Không mở dd_price_zones.json vì ràng buộc mù của nhiệm vụ",
    "exit_discipline_gap": "na — không có luận điểm fear-buy/sizing; bảng điều kiện đổi số hai chiều có đủ",
    "missing_items": "pass — capex cam kết: Nghi Sơn 2.400 (XDCB 1.408,8 theo giá vốn, NPV0), 7 hạng mục 2026 không số tiền (NQ p21) đã nêu; cổ phiếu 379.779.286 (TM19 p35), không ISS/ESOP sau 30/09; giấy phép/trữ lượng khong_cong_bo có searched; quỹ KTPL: số dư 592,8 trừ + dòng tương lai trừ (cách tính thiếu ~−383 đến −880, xem symmetry); BLQ Văn Minh không trọng yếu; kiểm toán 2025 ngoại trừ vụ án đã nêu, ngoại trừ tồn kho đã gỡ; cổ tức 2025 đã trả (phải trả 0,06 tỷ); chuyển nhượng Nhà máy Cồn có nêu; reconcile A1–A4 tự kiểm A1/A2 khớp. Không thấy hạng mục ĐÃ công bố bị bỏ sót và có tác động >5% tâm",
    "symmetry": {"too_high_checked": 8, "too_low_checked": 8, "too_low_items": [
      "r = 13,5% nằm trên đỉnh dải Ke 12,3–13,4% → @12,3% tâm +4,1% (42.495), @13,4% +117; nghiêng thận trọng nhẹ, chưa vào base",
      "Tỷ lệ KTPL 6,07% so với chính thức 6% × LN để phân phối = 5,72% (NQ ĐHĐCĐ p20) → +79 đ/cp",
      "Nhánh dự phòng 'vĩnh viễn' (−7.228, w 1/3): TM19 ghi chi phí phục hồi 'từ SXKD'; nếu đã nằm trong biên nền R2 2027–28 thì có rủi ro trừ hai lần → tâm quá thấp; không kiểm được e27/e28 có gồm khoản này hay không",
      "Bỏ hẳn biên vĩnh viễn của nhánh mở lại mỏ (cách B); biến thể hữu hạn 5 năm +2.509 (bậc C, đúng là để ngoài base)",
      "RONIC = Ke dù ROIC lịch sử cao (~40% vốn hoạt động theo ghi chú model.py); quyết định đã ghi nhận, không tìm được cơ sở độc lập để nâng",
      "Tiền thu từ chuyển nhượng Nhà máy Cồn chưa có trong mô hình (CIP Đắk Nông 60 tỷ đã về 0); upside nhỏ, chưa công bố",
      "Lá chắn thuế của dự phòng (shield 20%) để ngoài base: +575 đ/cp",
      "Thuế dài hạn 15% so với 13,2% đo 9T: giả định trung gian, không thấy cơ sở để hạ"
    ], "too_high_items": [
      "Hệ số KTPL nhân vào dòng tiền sau tái đầu tư (×0,778) thay vì vào LNST → −383 đ/cp (đã tự chạy lại)",
      "KTPL không trừ trên lãi tiền gửi của khoản tiền tính theo mệnh giá 9.761 tỷ → −385 đến −500 đ/cp (cận trên)",
      "Trục pháp lý để ngoài base (37.863, −7,2%)",
      "Capex tuân thủ D3 = 0 trong base",
      "7 hạng mục đầu tư 2026 (gồm dự án BĐS Đức Giang) không có số tiền: xem là growth trong phần tái đầu tư",
      "Nghi Sơn NPV0 theo giá vốn trong khi giá xút ở đáy 3 năm: trục −500 đã có",
      "Tiền giữ cho vốn lưu động vẫn tính toàn bộ theo mệnh giá",
      "Q4/2026 cộng lại dự phòng vào EBIT 9T ở kịch bản cơ sở/tốt"
    ]}
  },
  "independent_verification": "Tự đọc ảnh TM20 p37 BCTC HN Q3/2026: KTPL phần mẹ 181.585.141.762, LNST mẹ 2025 2.990.397.053.977, cổ tức 3.038.227.304.000, VCSH mẹ cuối kỳ 13.474,6 − 400,7 = 13.073,9 — khớp REPORT §8 A1. NQ ĐHĐCĐ p20 xác nhận LNST mẹ 2025 và cổ tức 80%; tỷ lệ KTPL chính thức 6% trên LN để phân phối. Chạy lại model_r4.py: tâm 40.814 khớp; biến thể KTPL trên LNST 40.431 (−383)",
  "killer_objection": "Bước s2 (đính chính KTPL, nguồn duy nhất của thay đổi r3b → r4) tự áp sai cơ sở: nhân vào dòng tiền sau tái đầu tư và bỏ qua phần lợi nhuận đến từ lãi tiền gửi, nên vẫn ước thấp khoản rò cho người lao động khoảng 1,5–2% tâm. Ở chiều ngược lại, nhánh dự phòng vĩnh viễn có thể trừ hai lần với biên nền; không kiểm được e27/e28 có gồm khoản này không",
  "recommended_followups": [
    "Sửa KTPL: áp k lên LNST (core/reinv) và lên thu nhập lãi tiền gửi dự kiến; dùng tỷ lệ chính thức 6% × LN để phân phối (NQ ĐHĐCĐ 2026 p20)",
    "Ghi rõ biên nền R2 2027–28 có gồm chi phí quản lý/phục hồi môi trường thường xuyên không, để loại rủi ro trừ hai lần với nhánh dự phòng vĩnh viễn",
    "Cân nhắc ghi lý do r = 13,5% nằm trên đỉnh dải Ke 12,3–13,4%",
    "Theo dõi các trigger: BCTC Q4/2026 (dự phòng quý thứ ba), BCTC kiểm toán 2026, văn bản giấy phép KT25/19B"
  ],
  "summary": "Tái lập đúng tâm 40.814 đ/cp; số nguồn then chốt (KTPL, LNST mẹ 2025, cổ tức, cầu VCSH, tiền ròng) khớp ảnh BCTC và NQ ĐHĐCĐ. Lỗi phương pháp ở bước KTPL mới: quỹ trích trên LNST nhưng mô hình nhân hệ số vào dòng tiền sau tái đầu tư (−383 đ/cp) và bỏ phần lợi nhuận từ lãi tiền gửi (−385 đến −500), bù một phần do tỷ lệ chính thức thấp hơn (+79). Tổng khoảng −1,8%, dưới ngưỡng 5%, nên model_integrity vẫn CONFIRMED. Chiều rẻ: r ở trên đỉnh dải Ke (+4,1% @12,3%) và khả năng trừ hai lần dự phòng môi trường vĩnh viễn. Các khoảng trống công bố (giấy phép/trữ lượng mỏ, capex tuân thủ, hậu quả vụ án) đã được ghi nguồn tìm, chặn biên bằng kịch bản và có trigger, nhưng chạm tài sản lõi nên disclosure_gap_tier HIGH."
}
<<<END_VERDICT>>>