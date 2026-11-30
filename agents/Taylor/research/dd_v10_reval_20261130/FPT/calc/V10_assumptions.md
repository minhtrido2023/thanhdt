# FPT r7 — giả định KHOÁ trước khi tính (01/12/2026, job Taylor_20261130_170230)
Nền: mô hình r4b (calc/tree/, chép nguyên, không sửa; control = tâm r4b trước CK 52.043). CHỈ đổi đường lợi nhuận lõi 5 năm.
Khai báo mù giá: KHÔNG chạy qua dd_blind_valuer_run; người dựng đã thấy giá tham chiếu cũ trong sổ trước khi khoá; không giả định nào chọn theo giá.

## Cách dựng
LNST lõi năm t = LNST lõi TTM của r4b (6.631 tỷ) x EBIT_t / EBIT_0; EBIT_t = tổng (doanh thu mảng x biên hoạt động mảng); EBIT_0 = 9T/2026 x 4/3.
Biên hoạt động = (doanh thu bộ phận - chi phí bộ phận)/doanh thu bộ phận (BCTC bộ phận, không gồm lãi liên kết). Chi phí co giãn theo doanh thu (giữ tỷ lệ).
Số đo (tỷ): 9T/26 CNTT nước ngoài 28.538 / 24.186; CNTT trong nước 6.977 / 6.535; GD-đầu tư-khác 5.109 / 3.984; loại trừ -601 / -582. 9T/25: 25.574/22.043; 5.376/5.214; 5.416/4.132.

| Kịch bản (trọng số giữ 0,275/0,45/0,275) | Tăng DT CNTT ngoài | Biên | Tăng DT CNTT trong | Biên | GD/khác tăng | Biên |
| Cơ sở | n1 11,6%; n2-5 8,1% | 15,25% | n1 29,8%; n2-5 8,1% | 6,34% | 0% | 22,0% |
| Tốt | n1 18,4%; n2-5 11,6% | 15,25% | n1 29,8%; n2-5 11,6% | 6,34% | 0% | 22,0% |
| Xấu | n1 8,1%; n2-5 1,5% | 13,81% | 0% | 3,02% | n1 -5,7%; n2-5 0% | 22,0% |

## Căn cứ từng con số
- 11,6% và 29,8%: tăng trưởng đo 9T/26 của từng mảng (BCTC bộ phận Q3; thông cáo 9T).
- 8,1% = 11,6 - 3,5: xói mòn giá do AI ~3,5%/năm khi tái ký (Kotak, trong đọc ngành khoá trước 01/11 sector_read_cntt_vienthong_giaoduc_vn_20261101.md; nguồn thứ cấp, bậc B). Hợp đồng ký mới +23,1% là lực ngược, để ở nhánh tốt.
- 18,4%: kế hoạch ĐHĐCĐ 2026 khối Công nghệ; 11,6%: mức đo hiện tại.
- 1,5%: mức tăng/hướng dẫn thấp của hãng dịch vụ CNTT lớn Ấn Độ (Infosys Q2 FY27 +1,5%, cùng đọc ngành).
- Biên xấu: biên đo 9T/25 của chính mảng. Biên cơ sở/tốt: 9T/26 (Q3 riêng: 15,16% / 7,33% / 22,8%).
- GD-khác: 9T/26 doanh thu bộ phận -5,7%; kế hoạch 2026 -3,3%; đầu tư khuôn viên mới đặt NPV 0 nên không ghi tăng trưởng từ vốn mới.
- conv, gT, trục dg/conv/FRT/liên kết, ESOP, KTPL, r 13,5%, các khối SOTP: giữ r4b (FOX/FRT theo giá trị 27/11; cổ tức 1.000 đ GDKHQ 27/11 đã trừ).
