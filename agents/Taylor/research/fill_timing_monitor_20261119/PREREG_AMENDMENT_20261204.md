# PREREG amendment 2026-12-04 — khoá dedupe/join thêm NGÀY

`PREREG.md` (khoá md5) giữ nguyên, không sửa. Một điểm thay đổi so với dòng "dedupe (account,id) … join
journal PLACE theo child_oid":

- **Khoá mới:** `(account, ngày, id)` — ngày = `transDate` của lệnh dnse_raw, và ngày trong tên file journal.
- **Vì sao:** DNSE tái dùng order id giữa các phiên (SpaceX 188121: 03/11 và 02/12). Khoá cũ làm journal
  ngày sau đè note ngày trước, và dnse_raw bỏ mất lệnh cũ (đo 04/12: 188121 DRI 03/11, 173871 TV1 05/11).
- **Không chọn theo kết cục:** sửa sau khi selfcheck tái lập đỏ (SELL 251 so 250 của job 052911). Khoá mới
  tái lập đúng 250; BUY (phía quyết định ngưỡng rollback) giữ 70 lệnh / 22 mã-ngày; tại asof 2026-11-17
  chỉ SELL 188121 đổi nhóm (IN_BLOCK → OUT_OF_BLOCK). Ngưỡng, N tối thiểu, bootstrap không đổi.
- Số SELL (chỉ mô tả) trong tin tuần đã gửi trước 04/12 có thể lệch một lệnh; không phát đính chính.

Review: arch-reviewer 04/12, commit abe1edccf.
