# DD PVP r8: dựng khối đội tàu hiện hữu theo từng chiếc · mốc BCTC 30/09/2026 (lập 02/12/2026)

Mô hình: `calc_r8/model_r8.py` (import nguyên văn r7; control s=0 tái lập tâm r7 23.879 bằng assert) → `calc_r8/model_r8_out.json`. Giả định khoá trước khi tính: `calc_r8/R8_assumptions.md` (md5 trong `calc_r8/LOCK_r8_pre.txt`). Đơn vị đ/cp trước chiết khấu thanh khoản, trừ khi ghi khác. Báo cáo không chứa giá/bội số thị trường. Khai báo: người dựng đã thấy tâm r7 và phản biện r3 trước khi khoá.
Mọi giả định khác giữ r7 (`REPORT_r7.md`): khoản trừ NPV chỉ Aframax số 2 (−30%, nhánh xấu), NPV tàu khác = 0.

## 1. Kết luận
- **Tâm r8 = tâm r7: 23.879 (trước CK) / 23.424 (sau CK 5 tỷ); vùng P10–P90 16.323 – 28.574.** Lý do: luật "chỉ dữ kiện có nguồn mới vào tâm" — tỷ phần EBITDA của Apollo và LDT từng tàu **không có nguồn**, nên không vào tâm.
- Khối đội tàu chuyển từ "một lưới 4–8 năm, thanh lý 0" thành **dải hai chiều có cơ sở**. Điều tra trả lời câu hỏi dấu của phản biện r3: trong 36 ô của dải, **35 ô âm** (−26 … −3.763 đ/cp), 1 ô dương (+292, ở cực dưới). Ô giữa (Apollo 40% EBITDA, hết 2029, 17.000 LDT) **−858 (−3,6%)**. Phản biện nói dấu chưa xác định; số liệu cho thấy dấu thiên về **âm**, tức tâm r7 có thể **cao**, không thấp.
- **Rủi ro số 1:** tỷ phần EBITDA của Apollo (chưa công bố) — một mình nó đổi kết quả từ −145 đến −2.633 ở cùng năm đóng.

## 2. Bảng tàu hiện hữu (nguồn đã tìm 02/12)
| Tàu | Năm đóng / tuổi | DWT | LDT | Nguồn / thiếu |
|---|---|---|---|---|
| Pacific Apollo (Aframax) | **2006** · tuổi 20 năm 2026 · tối đa 23 ⇒ hết 2029 (**3 năm**) | không có nguồn công ty. Web: ~115.577 (IMO 9332810; chủ đăng ký trên trang đó khác công ty, nhận dạng **không chắc**) | **không có**. Chỉ có 17.000 LDT cho Aframax ≤120k DWT là giả định công ty cho tàu **mua mới** (dự thảo DT-08 §VII) | năm đóng: vietstock 08/04/2025 trích công ty ("đóng từ năm 2006, năm thứ 19"). NBV 0, hết khấu hao giữa 2025 (BCTC) |
| Pacific Era (MR) | **không tìm được**; vào sổ ~2023 (suy luận khấu hao) | không có | không có | NBV 342,5 tỷ (BCTC Q3 TM6) |
| Pacific Pride (MR) | **không tìm được**; vào sổ ~cuối 2024 (suy luận) | 50.697 (chú thích ảnh một báo, 1 nguồn) | không có | NBV 495,7 tỷ |
Còn thiếu để nâng bậc: số IMO/năm đóng/DWT/LDT từng tàu từ nguồn công ty hoặc cơ sở dữ liệu tàu trả phí (Equasis không truy cập được trong phiên; trang công ty không kết nối được; MagicPort chỉ cho tổng 5 tàu, 324.739 DWT, đội tuổi 6–15: 40%, 16–25: 60%, danh sách tàu sau tường trả phí). Tuổi tối đa 23 là tham số công ty cho tàu dự án, áp cho tàu hiện hữu là giả định.

## 3. Cách dựng độ nhạy
- Apollo = s × EBITDA đội tàu (không khấu hao, thuế 20% toàn phần); Era+Pride = (1−s) × EBITDA, khấu hao 170,9/năm tới hết NBV 838,2, thuế tách.
- Apollo dừng sau nA năm (3 là giá trị có nguồn; 2 và 4 là độ nhạy); thanh lý Apollo = LDT × 435 USD × 26,04, sau thuế 20% (NBV 0), chiết khấu về hiện tại. 435 USD/LDT: AGM 23/06 tr.43 (dự thảo 437).
- MR giữ lưới 4–8 năm r7 (không có năm đóng); thanh lý MR chỉ đơn vị.
- Giá vốn co giãn như r7: EBITDA tổng không đổi, chỉ đổi thời điểm kết thúc từng phần.
- Dải s 0,25/0,40/0,55: cơ sở chứ không phải nguồn — cận trên: cước Apollo 70.000 USD/ngày [web, chưa kiểm] × 365 × 26,04 = 665 tỷ trên doanh thu vận tải năm 1 là 898 (74%, trước phần tàu thuê ngoài); cận dưới: một trong ba tàu sở hữu rồi giảm vì tàu 20 tuổi.

## 4. Kết quả: Δ so tâm r7 (đ/cp, trước CK)
| s (Apollo / EBITDA) | nA | LDT 0 | 14.000 | 17.000 | 19.000 |
|---|---|---|---|---|---|
| 0,25 | 2 / 3 / 4 | −1.675 / −1.161 / −709 | −726 / −325 / +29 | −522 / −145 / +187 | −387 / −26 / +292 |
| 0,40 | 2 / 3 / 4 | −2.696 / −1.874 / −1.149 | −1.747 / −1.037 / −412 | −1.543 / **−858** / −254 | −1.407 / −738 / −149 |
| 0,55 | 2 / 3 / 4 | −3.763 / −2.632 / −1.636 | −2.813 / −1.795 / −899 | −2.610 / −1.616 / −741 | −2.474 / −1.496 / −635 |
- Đơn vị: +1.000 LDT Apollo = +60; +1.000 LDT mỗi tàu MR (2 tàu) = +88.
- LDT 14.000/19.000 là cận minh hoạ quanh điểm 17.000 của công ty, không có nguồn riêng cho Apollo.
- Control: s=0 và s=0,25 với nA=8 đều tái lập 23.879 đúng.
- Cột "LDT 0" cho thấy chỉ rút ngắn tuổi Apollo (không thanh lý) đã làm tâm thấp hơn r7; phản biện r3 có lý ở chiều xuống và lớn hơn chiều lên của thanh lý (+0,3 đến +1.100).
Lưu ý: lưới r7 vốn đã cho cả đội chạy 4–8 năm (trung bình 6); Apollo 3 năm là cắt ngắn so với trung bình đó.

## 5. Còn mở / điều kiện đổi số
| Dữ kiện | Chiều |
|---|---|
| BCTC/BCTN công bố doanh thu hoặc EBITDA theo tàu (hoặc nhóm Aframax) | thay dải s bằng số đo; nếu s ≥ 0,4 tâm giảm ~−0,9 đến −2,6 nghìn đ/cp |
| LDT từng tàu có nguồn (registry/Equasis) | vào tâm phần thanh lý: +60/1.000 LDT Apollo, +88/1.000 LDT MR |
| Năm đóng Era/Pride | nếu già ≥ 18 tuổi: rút lưới MR, thêm âm; nếu ≤ 10 tuổi: lưới 4–8 là cận thấp |
| NQ ĐHĐCĐ 30/11 đã ký | như r7 (dựng rev mới, đến −414) |
| Apollo thanh lý/bán trước hạn | thanh lý 17.000 LDT tại năm bán; bán tốt hơn phế liệu thì có quyền chọn lãi (chưa tính) |
Giữ nguyên các độ nhạy khác của r7 (§6 `REPORT_r7.md`).

## 6. Giới hạn
Không có nguồn công ty cho tỷ phần EBITDA từng tàu; MR chưa có năm đóng; DWT/LDT Apollo không có nguồn; tuổi tối đa 23 cho tàu hiện hữu là giả định. Tâm r8 không được tuyên bố là đã "gỡ" phản biện: nó **định lượng** phản biện và cho thấy dấu âm, nhưng không đưa vào tâm vì thiếu nguồn.
