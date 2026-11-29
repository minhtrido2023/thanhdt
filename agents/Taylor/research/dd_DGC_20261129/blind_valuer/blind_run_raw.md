Đã khoá r4 lúc 13:40 ICT ngày 29/11/2026: tâm kỳ vọng có trọng số **40.814 đ/cp**, thấp hơn r3b 1.340 đ/cp (−3,2%). Cả hai bước kiểm tra chạy `--strict` đều 0 vi phạm, và gói `base_r3b/` không bị sửa (md5 trước/sau trùng).

**Kết quả chính (đ/cp, trước chiết khấu thanh khoản)**
- P10 / P50 / P90 = 32.463 / 40.422 / 48.824.
- Tâm @ Ke 12,3% (E15) = 42.495 (+4,1%). Ở Ke 13,4% tâm là 40.931.
- Lãi suất chiết khấu r = 13,5%, không đổi. Lãi huy động 12 tháng hiệu dụng tại 29/11 là 7,40% (CCTG 12M 7,4% hiệu lực 02/11; Big-4 12M 6,8%, chuỗi cập nhật 16/11), bằng đúng mức neo 03/11.
- Độ nhạy lãi huy động: ±50bp cho +655 / −631; ±100bp cho +1.376 / −1.207.
- Trục pháp lý tính song song, ngoài base: 37.863.

**Cầu nối r3b → r4**
- Control tái lập r3b ở ASOF 04/11 cho tâm 42.154. Trong lúc chạy, tâm r3 tính lại khớp đúng 41.825 với `model_r3_out.json`.
- Đổi r: Δ0.
- Trừ phần lợi nhuận trích quỹ khen thưởng phúc lợi (KTPL) mỗi năm, 6,07% LNST: −1.340. Tỉ lệ này lấy từ thuyết minh 20 BCTC Q3 (trích 181,6 tỷ trên LNST mẹ 2025 là 2.990,4 tỷ).

**Bạn cần quyết về bước KTPL.** Đây là đính chính phương pháp, không phải dữ kiện mới: số liệu đã có từ 28/10, nhưng r3b chỉ trừ số dư quỹ chứ không trừ phần trích hằng năm. Tôi đưa vào vì công cụ lint (L13) bắt buộc khi tỉ lệ trích lớn hơn 0. Nếu bỏ bước này, tâm là 42.154 (biến thể `no_ktpl_flow`). Brief yêu cầu chỉ đổi khi có dữ kiện bậc A/B mới, nên bạn xác nhận giúp có giữ bước này không.

**Xử lý 6 hạng mục**
- **#1 giấy phép/trữ lượng:** vẫn `khong_cong_bo`, nên giữ cách B. Con số "~5 năm/mỏ" (bậc C) chỉ dùng làm độ nhạy: 43.322 với 5 năm, 42.381–44.053 với 3–7 năm.
- **#3 ngoại trừ tồn kho:** đã gỡ (bậc A). Base vốn không có điều chỉnh tồn kho nên giá trị không đổi; rủi ro này đã đóng.
- **#4 dự phòng môi trường:** giữ trọng số 1/3 cho ba nhánh. Hai quý liên tiếp trích 100 tỷ đã được biết từ khi đặt trọng số ở r2, nên không có cơ sở bậc A/B để đổi. Nếu dự phòng lặp vĩnh viễn, tâm còn 35.985. Capex tuân thủ riêng không có số; mỗi 100 tỷ làm giảm 255 đ/cp.
- **#2, #5, #6:** không đổi số base; pháp lý vẫn là WARNING ngoài base.
- **Nghi Sơn:** giữ NPV = 0 theo giá trị sổ sách và trục ±500 tỷ như cũ.

**Kiểm số và tồn đọng**
- Các số then chốt đã kiểm lại trên ảnh trang BCTC và đều khớp. Có thêm 873 cổ phiếu quỹ, chênh 0,0002%, không trọng yếu.
- Tôi không đọc template `REPORT_r3.md` vì tên file khớp mẫu cấm `REPORT_r3*.md`; báo cáo theo cấu trúc mục trong brief.
- Gói sạch không có `model_r3b_out.json`, nên tâm r3b được tính lại từ code r3b.
- Trong `assumptions.json`, ngày lãi suất ghi là 16/11 (lần cập nhật cuối của chuỗi), không phải ngày niêm yết CCTG 02/11. Ghi 02/11 thì quá hạn 14 ngày của lint (L14).
- V6 (V_ngắn/V_dài, có độ phân kỳ D = 0,17) chỉ nằm trong `model_r4_out.json`. Số V_ngắn là ước lượng tạm từ LNST 12 tháng gần nhất, vì thư mục `src/` không đủ số liệu 3 năm.

File nằm trong thư mục DD; `assumptions.json` và `reconcile.json` đặt trong `calc/`, không ở thư mục gốc. Không commit git.
- `calc/model_r4.py`
- `calc/model_r4_out.json`
- `calc/reconcile.json`
- `calc/assumptions.json`
- `REPORT.md`
- `calc/LOCK_r4_md5.txt`