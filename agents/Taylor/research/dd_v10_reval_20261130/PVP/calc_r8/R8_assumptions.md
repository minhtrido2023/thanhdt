# PVP r8 — giả định KHOÁ trước khi tính (02/12/2026, job Taylor_20261202_001941; user duyệt 02/12 07:19 "Làm")
Nền: r7 (calc_r7/model_r7.py) nguyên văn. Control: s=0 (Apollo không tách) phải tái lập tâm r7 trước CK 23.879,3 bằng assert. Mọi giả định khác r7 giữ (khoản trừ NPV chỉ Aframax #2 -30% nhánh xấu; r 13,5%; lưới 270 kết cục).
Khai báo: người dựng đã thấy tâm r7 và phản biện r3 trước khi khoá; không giả định nào chọn theo giá thị trường (không đọc giá).

## B1. Bảng tàu hiện hữu (nguồn tìm được, 02/12)
| Tàu | Năm đóng | DWT | LDT | Nguồn |
| Pacific Apollo (Aframax) | 2006 | KHÔNG có nguồn công ty (web: ~115.577 DWT, IMO 9332810 — nhận dạng không chắc, chủ đăng ký khác) | KHÔNG có (chỉ có 17.000 LDT cho Aframax <=120k DWT là giả định công ty cho tàu MUA MỚI, DT-08 §VII) | vietstock 08/04/2025 trích công ty: "đóng từ năm 2006, năm thứ 19 hoạt động; tuổi 20 vào 2026" |
| Pacific Era (MR) | KHÔNG tìm được | KHÔNG | KHÔNG | BCTC Q3/26 TM6: NBV 342,5 tỷ; vào sổ ~2023 (suy luận khấu hao, ADDENDUM_5F) |
| Pacific Pride (MR) | KHÔNG tìm được | 50.697 (chú thích ảnh báo, 1 nguồn) | KHÔNG | NBV 495,7; vào sổ ~cuối 2024 (suy luận) |
Quy ước tuổi theo nguồn công ty: tuổi = năm hiện tại − năm đóng. Tuổi khai thác tối đa 23: tham số công ty cho tàu dự án (DT-08 §III), dùng làm cận cho tàu hiện hữu (giả định áp dụng, không phải công bố riêng cho Apollo).

## B2. Quy tắc dùng trong TÂM (đúng lệnh user)
- Chỉ dữ kiện có nguồn mới vào tâm. Apollo: năm đóng 2006 + tuổi tối đa 23 => khai thác hết 2029 => 3 năm kể từ cuối 2026 (nA=3).
- Thanh lý 435 USD/LDT (AGM 23/06 tr.43; dự thảo 437): LDT từng tàu hiện hữu KHÔNG có nguồn => salvage hiện hữu = 0 trong tâm; chỉ độ nhạy (điểm tham chiếu 17.000 LDT của công ty cho lớp Aframax; đơn vị +1.000 LDT).
- Tỷ phần EBITDA đội tàu của Apollo (s): KHÔNG công bố (khong_cong_bo). Không có nguồn => không vào tâm. Dải độ nhạy s = 0,25 / 0,40 / 0,55; cơ sở dải (không phải nguồn): cận trên = 0,55 ~ nếu cước Apollo 70.000 USD/ngày [web, chưa kiểm] x 365 x 26,04 = 665 tỷ trên doanh thu vận tải năm 1 898 (74%) trừ phần tàu thuê ngoài; cận dưới 0,25 = 1 trong 3 tàu sở hữu xấp xỉ đều nhau rồi giảm do Apollo 20 tuổi. Dải chỉ để cho thấy dấu và độ lớn.
- MR (Era/Pride): không có năm đóng => giữ lưới 4-8 năm r7 (tuổi vào sổ 2-3 năm và hết khấu hao sau 4,9 năm cho thấy tàu không quá già; không tuyên bố khác).
=> Hệ quả khoá trước: tâm r8 = tâm r7 NẾU không có tham số nào chưa nguồn được phép vào tâm. Tâm r8 được báo là r7; khối đội tàu chuyển thành dải hai chiều.

## B3. Cơ chế mô hình độ nhạy
Tách EBITDA đội tàu: Apollo = s x E_t (không khấu hao, thuế 20% x phần của Apollo), còn lại (1-s) x E_t cho Era+Pride (khấu hao 170,9/năm tới hết NBV 838,2; thuế max(.,0) tách). Apollo ngừng sau nA năm (độ nhạy nA 2/3/4). Salvage Apollo tại cuối năm nA: LDT x 435 x 26,04 (tỷ) sau thuế 20% (NBV 0), chiết khấu r^nA. Salvage MR: đơn vị 1.000 LDT/tàu x 2 tàu tại năm n, thuế 20% x (thu - NBV còn lại).
Chi phí/doanh thu co giãn như r7 (không đổi E_t).
