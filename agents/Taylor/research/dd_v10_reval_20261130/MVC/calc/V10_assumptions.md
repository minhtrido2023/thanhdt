# MVC r4 — giả định KHOÁ trước khi tính (30/11-01/12/2026, job Taylor_20261130_170230)
Nền: mô hình r3 (calc/tree/, khôi phục git, KHÔNG sửa file; control = 16.241 sau CK 5 tỷ). Chỉ đổi các mục dưới.
Khai báo mù giá: KHÔNG chạy qua dd_blind_valuer_run; người dựng đã thấy giá tham chiếu cũ trong sổ trước khi khoá; không giả định nào chọn theo giá.

## A1. Chân NNC = NNC r4b (sổ rev8) thay NNC r3 [bậc A/B, kế thừa nguyên dd_NNC_20261129]
KT_NNC 0,10; NPU 0; G capex duy trì vượt khấu hao {0/2/5} w {0,25/0,5/0,25}; CASH -5,669128432 - 27,5; LNST Q4/26 NNC {55/69,29/88} w {0,25/0,5/0,25}; r 13,5%.
Cách ráp: bọc N3._nnc_ex6 như dd_NNC_20261129/calc/base_r3/run_pre.py (HOOK). Bỏ hạng mục "truyền dẫn NNC" của adj.json cũ (đã nằm trong chân NNC).

## A2. Sản lượng đá Tân Lập: cơ sở riêng [bậc C+, ước lượng]
Kịch bản giá "co_so": 1,30 triệu m3/năm phẳng 2027 → hết hạn GP ở cả ba nhánh hành chính. Bỏ việc mượn trục sản lượng NNC (1,05 / 1,10-1,20 / 1,20-1,30).
Cơ sở: công suất 1,4 triệu m3/năm (website công ty); công ty nói sản lượng bị giới hạn theo giấy phép (BCTN 2025, tài liệu ĐHĐCĐ 2026);
1,30 là mức hiệu chỉnh khớp lãi gộp 9T/2026 (giả định). MVC không công bố sản lượng (searched: BCTN 2025, BCTC Q3/26 HN+riêng, tài liệu và biên bản ĐHĐCĐ 2026).
Mức giảm của NNC đến từ mỏ Núi Nhỏ/Mũi Tàu, không phải Tân Lập. Kịch bản xấu/rất xấu/tốt giữ nguyên (1,30→1,05 / 0,90 / 1,40).
Độ nhạy: 1,20 phẳng; 1,40 phẳng; trục NNC cũ.

## A3. Trích quỹ từ LNST của MVC: 11% (NQ ĐHĐCĐ 17/04/2026: KTPL 7% + HĐQT/BKS 2% + BĐH 2%) [bậc A tỷ lệ]
(a) LNST riêng 9T/2026 chưa trích: 211,898625586 tỷ (BCĐKT riêng 30/09/2026, TK 421b; biến động VCSH chỉ có phân phối LNST 2025) ⇒ trừ 11% một lần [A].
(b) 11% × LNST trực tiếp Q4/2026 (50 tỷ, giữ r3) [B].
(c) 11% × giá trị dòng tiền hoạt động trực tiếp 2027+ (Tân Lập, BOT, gạch/xăng) [A tỷ lệ].
(d) 11% × cổ tức nhận từ NNC: xấp xỉ f × s × giá trị hoạt động NNC, f = phần LN NNC về MVC dưới dạng cổ tức {0 / 0,5 / 1} w {0,25/0,5/0,25} [B, ước lượng].
Không trừ trên mỏ mới/cụm CN (đặt theo sổ, không ghi lãi tương lai).

## A4. Giữ nguyên r3
Giá đá, biên Tân Lập {30/~NNC/38}, hạn GP, thuê Núi Nhỏ, trần, trọng số nhánh/kịch bản, mỏ mới và đất theo sổ (NPV 0), BOT, gạch/xăng EBIT, NETFIN, CK holding 0% (độ nhạy 20%), r 13,5% (lãi huy động 12T hiệu dụng 7,40% = neo).
Chiết khấu thanh khoản: cùng công thức, đo lại SAU khoá.
