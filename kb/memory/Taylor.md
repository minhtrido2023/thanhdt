# Working memory — Taylor
> Cập nhật mỗi khi đổi mạch việc. Bơm vào đầu phiên của Taylor.


> Sổ tay việc ĐANG MỞ. File này bơm vào đầu MỌI phiên/dispatch của Taylor ⇒ mỗi dòng thừa là
> context phải trả tiền lại từ đầu, mỗi lần.

## Ghi gì vào đây (đọc 1 lần)
- Chỉ 2 loại: (a) việc CÒN TREO — đang chờ ai, chờ gì; (b) chốt làm ĐỔI CÁCH LÀM về sau.
- KHÔNG ghi "job X XONG, commit Y". git log + bus + `agents/Taylor/research/` đã giữ đủ; chép lại
  vào đây chỉ làm mọi phiên sau phải đọc lại một lần nữa.
- Mỗi entry ≤ 2 dòng: KẾT LUẬN trước, bỏ quá trình.
- Việc treo mà xong rồi thì XOÁ dòng đó, đừng ghi đè một dòng "đã xong" lên trên.
- Quy tắc dùng cho CẢ ĐỘI ⇒ đề xuất vào `kb/coding_guidelines.md` (§13: ghi ra `.proposed`),
  không nuôi riêng trong file này.
- Quá 12 entry thì phần cũ tự sang `kb/memory/archive/Taylor_history.md` — không mất, không auto-load.

- [2026-11-25T17:17:56Z] [lvens2-pit2 26/11] XONG job Taylor_20261125_160331: 58e35d1dd (wt-dcf-lvens2-pit2-20261126) stepcar+e_guard, selfcheck PASS 3TZ — CHỜ Mike quant-skeptic vòng 2 + merge; blocker cron B1 CA_MD5 hardcode
- [2026-11-25T18:12:08Z] [lvens2-pit2 B1 26/11] XONG job Taylor_20261125_173540: script_md5 3f5041d6 (wt-dcf-lvens2-pit2-20261126) — CHỜ Mike quant-skeptic vòng 2 (B2) + B3 VND + merge/cron sau user duyệt
- [2026-11-26T04:04:11Z] [lvens2-pit2 v3 26/11] XONG job Taylor_20261126_021759: 7649df7c4 (wt-dcf-lvens2-pit2-20261126) — CHỜ Mike quant-skeptic vòng 3 + user duyệt merge/cron; mở: B3 VND dừng 11-23, cảnh báo wrapper
- [2026-11-26T05:42:58Z] [POW NĐT 26/11] XONG 81c15ddf5 (REV4 9.387, chưa gửi email) — CHỜ Mike skeptic + quyết E17 (sổ chưa có center_adj) trước khi gửi
- [2026-11-27T16:26:58Z] CAPIT-Select v2: P0+P1 IS XONG 27/11 (agents/Taylor/research/capit_select_v2_20261127/REPORT_P0_P1.md). ĐANG CHỜ user duyệt PREREG_P2_DRAFT.md (3 câu mục 7). NEXT: khoá md5 PREREG → viết p2 OOS Tầng A + bản sao pt_v23 Tầng B. OOS 2021-2026 CHƯA được tính.
- [2026-11-27T18:05:13Z] CAPIT-Select v2 P2 XONG 27/11: C1+C2T PARTIAL, C2/C2V NO-GO (agents/Taylor/research/capit_select_v2_20261127/REPORT_P2.md). ĐANG CHỜ quant-skeptic verdict. NEXT: báo user verdict; nếu CONFIRMED → user chọn wire C1 (cutover sau khi đợt CAPIT-2026-11-26 đóng) + paper-track C2T.
- [2026-11-27T18:18:10Z] CAPIT-Select v2: quant-skeptic NEEDS_CHANGES 27/11 — C1 tăng giải ngân CAPIT 13-85%, OOS sleeve lãi ít hơn trên nhiều vốn hơn; KHÔNG wire. Chờ user duyệt 5 re-run (REPORT_P2.md mục ⚠️).
- [2026-11-27T22:06:05Z] [annualize 28/11] DRI P2 đã đổi theo lịch (chưa commit, cổng/hạng không đổi); --scan còn đỏ vì capitsel engine copy — CHỜ Mike/user chọn A/B/C (question annualization-basis-capitsel-engine-copy-20261128), chưa đóng Wags/selfcheck-red
- [2026-11-28T02:13:40Z] [weekly 28/11] Báo cáo tuần 23-27/11 CHƯA GỬI: G8 AMY chặn cả 2; draft + narrative đã sẵn (reports/v2). CHỜ user ack AMY (question weekly-report-20261127-g8-amy-ack) hoặc BQ lấp → build --promote + delivery gate.
- [2026-11-28T05:32:13Z] CAPIT-Select v2 ĐÓNG nghiên cứu 28/11 (agents/Taylor/research/capit_select_v2_20261127/REPORT_P2X.md): giữ golden C0, không wire C1/C2T. Mở: chờ user chốt có làm Reserve Bench (C2T) + bảng Tầng 3 + paper-track không (cần plan + arch-review, chạm golive_recommend_v23).
- [2026-11-28T10:28:25Z] [8L forward corr 28/11] Phương án đính chính sổ forward XONG (agents/Taylor/research/rating_8l_forward_correction_20261128/PROPOSAL.md), CHƯA ÁP — CHỜ Mike/user duyệt Addendum 2 + tracker.diff + chọn (a)/(b) cho 17 PENDING_VENDOR
- [2026-11-28T11:56:09Z] [RD rootcause 28/11] XONG điều tra (agents/Taylor/research/release_date_rootcause_20261128/REPORT.md), CHƯA sửa gì — CHỜ user duyệt: gửi văn bản C1 cho bq_admin + làm view tav2_mike.ticker_financial_clean (C2) + vintage/probe (C3); sổ forward làm sau theo tf_status.
