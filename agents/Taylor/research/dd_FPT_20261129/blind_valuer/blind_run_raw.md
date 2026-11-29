Đã xong và khoá bản r4: **tâm FPT 51.113 đ/cp** trước chiết khấu thanh khoản, thấp hơn r3 6.307 đ/cp (−11,0%). Kiểm đối chiếu BCTC và lint file giả định đều 0 vi phạm ở chế độ `--strict`.

| | đ/cp |
|---|---|
| Tâm r4 | **51.113** |
| P10 / P50 / P90 (1.080 kết cục) | 40.136 / 51.839 / 61.122 |
| Tâm @ Ke 12,3% (E15) | 54.148 (+5,9% so với tâm base) |
| Kiểm lại tâm r3 ở cấu hình gốc | 57.419,98 (khớp) |

**r = 13,5%, không đổi.** Lãi huy động 12T hiệu dụng tại 29/11 là 7,40% (Big-4 6,8% cập nhật 16/11; CCTG 7,4% từ 02/11), bằng đúng mức neo 03/11.

**Cầu nối r3 → r4:**

| Bước | Δ (đ/cp) |
|---|---|
| s1 r tại 29/11 | 0 |
| s2 giá trị FTEL/FRT ngày 27/11 | +212 |
| s3 cổ tức 1.000 đ đã qua GDKHQ | −1.000 |
| s4 số dư quỹ KTPL 1.476,9 tỷ | −783 |
| s5 trích KTPL hằng năm (k = 5,44%) | −2.565 |
| s6 ESOP | −2.034 |
| s7 lãi liên kết Q4/25 673,9 thay 600 | −324 |
| s8 XDCB khác 371,1 tỷ | +188 |

Hai bước giảm lớn nhất đều có nhánh độ nhạy ngược chiều:
- **KTPL (s5):** k = 5,44% là cận trên vì gồm cả FTEL năm 2025, và 9T/2026 không có dòng trích. Nếu k giảm một nửa thì tâm tăng 1.212; nếu k = 0 thì tăng 2.424.
- **ESOP (s6):** các đợt đã duyệt chỉ khoảng −769. Phần còn lại đến từ nhánh gia hạn vô hạn sau 2029/2030, tôi tự đặt trọng số 0,5 vì có lịch sử gia hạn nhưng không có văn bản. Nếu không gia hạn tâm là 52.379, nếu chắc chắn gia hạn là 49.848. Công thức chuyển giao giá trị khi phát hành ở mệnh giá ghi ở REPORT §2.

**Ba điểm mới phát hiện khi kiểm trên ảnh trang:**
1. Kiểm toán BCTC hợp nhất 2025 (PwC) là chấp nhận toàn phần nhưng **có đoạn nhấn mạnh** về cơ sở hợp nhất FTEL (p07). ITEMS #10 ghi thiếu đoạn này. Không đổi số; file khoá ghi `unqualified_with_emphasis`.
2. Dự phòng phải trả mã 322 và 343, tổng 793,4 tỷ, chưa được phân loại ở cả r3 lẫn r4. Nếu trừ toàn bộ, tâm giảm khoảng 420 đ/cp (ước tay, không chạy lưới). Để ở mục mở, chỉ độ nhạy.
3. Nợ vay xuyên suốt FTEL/FRT ghi `khong_cong_bo`, sở hữu chéo chưa kiểm (`cross_ownership_checked = false`).

g CƠ SỞ 9% và conv 0,75 giữ nguyên sau khi xét hai chiều. Capex tăng trưởng NPV 0, không trừ phần còn phải chi. Pháp lý FTEL là WARNING, ngoài base.

Chưa có phản biện độc lập (fundamental-skeptic) cho r4. Không có git commit. Hai file gốc `base_r3` không sửa, md5 nằm trong file khoá, khoá lúc 29/11/2026 14:41 ICT.

Các file nằm trong thư mục DD:
- `calc/model_r4.py`
- `calc/model_r4_out.json`
- `calc/reconcile.json`
- `calc/assumptions.json`
- `REPORT.md`
- `calc/LOCK_r4_md5.txt`