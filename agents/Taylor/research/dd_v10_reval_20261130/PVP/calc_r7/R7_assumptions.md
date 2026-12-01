# PVP r7 — giả định KHOÁ trước khi tính (01/12/2026, job Taylor_20261201_092728; user duyệt 01/12 16:27)
Nền: r6 (calc/model_r6.py, calc/V10_assumptions.md), không sửa file. Control = tâm r6 trước CK 23.263.
Luật user: dự án mới NPV = 0 mặc định; trừ NPV chỉ khi có bằng chứng cụ thể, chỉ phủ đúng đối tượng có bằng chứng.

## Đổi DUY NHẤT: đối tượng bị -30% (nhánh cước xấu)
Vốn bị phủ = min(vốn mua của nhánh, 56,5 tr USD): ca_hai (116) -> 56,5; chi_2 (56,5) -> 56,5; khong -> 0.
Phần còn lại (59,5 tr USD: Aframax số 3 hoặc 2 MR) NPV = 0.
Mức -30% giữ nguyên [ước lượng]; trọng số mua 0,50/0,35/0,15, trọng số cước, r, mọi khối khác giữ nguyên r6.

## Kiểm hồ sơ bằng chứng (trước khi tính)
- NQ 01-2026 ngày 23/06/2026 (bản quét công ty, md5 0373e073c6bb5ffc2728eb2551f5e170): Phụ lục 04 (tr.21) liệt kê 2 dự án (56,5; 59,5). Báo cáo khả thi chỉ có Phụ lục 11 (tr.37-45), DT-07/26/TBD, Aframax 56,5: IRR 7,67%, NPV dự án 43.719 USD, NPV vốn CSH 2.237.928 USD, IRRmin 10%+1% (tr.43-44). Tàu #3/MR 59,5: không có báo cáo khả thi => không có bằng chứng riêng => NPV 0.
- Tàu dầu thô <=80 tr USD (DT-08/26/TBD): CÓ chỉ tiêu riêng trong DỰ THẢO tờ trình ĐHĐCĐ 30/11 (dd_PVP_aframax_20261125/src/4-*.pdf): IRR 7,67%, NPV dự án 33.856 USD, NPV chủ đầu tư 1.865.664 USD. Chưa có NQ ký => như r6, KHÔNG vào base; chỉ độ nhạy. In cả hai cách: (a) phủ 56,5 theo lệnh; (b) phủ đủ 80 theo bằng chứng riêng của nó.
