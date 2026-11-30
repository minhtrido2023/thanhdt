# PVP r6 — giả định KHOÁ trước khi tính (01/12/2026, job Taylor_20261130_170230)
Nền: mô hình r3 (calc/tree/, khôi phục git, không sửa file; control = center_pre của r3). Chỉ đổi 2 mục A1, A2.
Khai báo mù giá: KHÔNG chạy qua dd_blind_valuer_run; người dựng đã thấy giá tham chiếu cũ trong sổ trước khi khoá; không giả định nào chọn theo giá.

## A1. EBITDA đội tàu dựng từ doanh thu vận tải (tỷ đồng/năm), giá vốn co giãn
Số đo (BCTC Q1-Q3/2026, 9T/2025): DT vận tải Q1 232,6 / Q2 365,5 / Q3 224,4; LN gộp 76,0 / 146,5 / 70,4; khấu hao đội tàu ~42,7/quý; 9T/25 DT 501,1, LN gộp 140,7, khấu hao đội tàu 164,1 (275,2 - FSO 111,1; ước lượng FSO 2025 = 2026).
Chi phí tiền mặt/quý = F + v x DT, khớp 3 quý 2026 bằng bình phương tối thiểu (ước lượng, 3 điểm).
Mốc trước cú sốc cước (cùng đội tàu): DT 9T/25 x 4/3 = 668; EBITDA đo = (140,7 + 164,1) x 4/3 = 406 (đã gồm trích sửa chữa lớn định kỳ trong giá vốn, 53,1/9T).
Cơ sở chi phí 2026 không còn trích sửa chữa (TT99) => từ năm 2 trừ thêm 70,8/năm (53,1 x 4/3) cho nhánh dùng cơ sở 2026; năm 1 đã có dự phòng 232,9 trên bảng cân đối.
| Nhánh (trọng số giữ r3 0,275/0,45/0,275) | Năm 1 | Năm 2 trở đi |
| xấu | DT 668, chi phí cơ sở 2026 | như năm 1, trừ 70,8 |
| cơ sở | DT Q3 x 4 = 897,7; EBITDA = Q3 x 4 | DT 668; EBITDA 406 (đo 9T/25) |
| tốt | DT 9T x 4/3 = 1.096,7; EBITDA 9T x 4/3 | như năm 1, trừ 70,8 |
Căn cứ chiều giảm: đọc ngành Bobby 29/10 khoá trước (BDTI trung vị -41% tới 31/03/2027, -61% tới 30/09/2027; nhãn CYCLICAL 0,55).
Tuổi đời còn lại 4-8 năm đều (giữ r3). Lá chắn khấu hao 25% EBITDA (giữ r3).

## A2. Trích quỹ khen thưởng hằng năm 6,0 tỷ [bậc A]
NQ ĐHĐCĐ 23/06/2026 Phụ lục 05: LNST 2025 trích quỹ khen thưởng phúc lợi 6,0 tỷ (3,0% LNST). Trừ 6,0/năm trong 10 năm (cùng kỳ chi phí công ty).

## Giữ nguyên r3 / không đưa vào base
Tàu mới: trọng số mua 0,50/0,35/0,15 (116 / 56,5 / 0 tr USD), NPV -30% chỉ ở nhánh xấu, 0 ở cơ sở/tốt. Tiền ròng, VLĐ, FSO, dự phòng, chi phí công ty, r 13,5%.
NQ ĐHĐCĐ bất thường 30/11: CHƯA có bản gốc (website công ty chỉ có dự thảo + bài tin; chưa tra được cổng HOSE) => không vào base; dự án 80 tr USD chỉ là độ nhạy.

## Bổ sung sau phản biện r1 (khoá trước khi chạy lại)
A3. Thuế đội tàu = 20% x max(EBITDA_t - khấu hao_t, 0), thay lá chắn cố định 25% EBITDA. Khấu hao_t = Pacific Era + Pacific Pride: 170,9/năm (9T 54,468 + 73,716, x 4/3) cho tới hết giá trị còn lại 30/09/2026 (342,5 + 495,7 = 838,2; BCTC Q3 TM6) [bậc A]. Apollo đã khấu hao hết.
Giá trị phế liệu/thanh lý tàu hiện hữu: giữ 0 trong tâm (không có LDT/giá phế liệu có nguồn, bậc C); in bảng độ nhạy 8/13/16 triệu USD.
