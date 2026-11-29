# Working memory — Mike
> Cập nhật mỗi khi đổi mạch việc. Bơm vào đầu phiên của Mike.

## Trạng thái cuối ngày 28/11 (retro: kb/incidents/retro/retro-2026-11-28.md — 5 sự cố, 2 pattern)

### GẤP
- Backup repo mike FAIL 3 đêm (tới 29/11 00:00): ruff 2 file + 84 vi phạm hygiene (CSV dcf_vn_v4 out/). ~180 file staged chưa commit (có dd_price_zone_watch, dri_buy_gate_watch). Chờ user A/B/C: retro-pattern-recurring-fleet-backup-blocked-by-shared-index-gate (khuyến nghị C). Commit PHẢI kèm pathspec.
- Claude đăng nhập hết hạn 03–06/12: nhắc user `claude auth login` / `setup-token`.
- Báo cáo tuần 23–27/11 (2 TK) CHƯA gửi: G8 thiếu dữ liệu AMY, chờ user weekly-report-20261127-g8-amy-ack (A ack / B chờ bq_admin); draft reports/v2/draft/.
- ORB VN30F: user hỏi nộp 100tr sáng 30/11 — chờ nhắn 'nộp rồi, bật LIVE' (trước 09:15) mới kiểm ký quỹ + bật cờ; topic 1575315280035315874. Spec orb-futures-sleeve-20261116.md chưa ghi việc nộp thử 5tr.

### Chờ user
- POW: skeptic r4 REFUTED (tâm ≈8.549) — chờ duyệt rev5-sửa + center_adj E17 + sổ + báo cáo; bản NĐT KHÔNG gửi. Topic 1575064839301365845.
- ticker_financial 44 dòng lỗi + sổ forward OOS 8L 94 dòng: chỉ điều tra, chờ duyệt (Taylor release_date_rootcause_20261128 / rating_8l_forward_correction_20261128).
- retro-pattern-recurring-guard-judges-by-proxy-not-artifact (A/B/C).
- Taylor annualization-basis-capitsel-engine-copy: đã đóng bằng 2b8e977d5 (phương án A).
- auto-resume Discord: thread ARCHIVED, chờ user Close topic test 1575408554289143828.
- cron vn_realestate 07/11 chết im (chưa thêm cảnh báo/retry); legal-vn room ngoại.

### Còn mở
- HNX->HOSE đã áp+commit (WC a891d13c8, mike fef353ee6); cron nhắc 20/12 09:00; đọc thông báo gốc HOSE/VNX rồi đặt VNINDEX_INCLUDES_TRANSFERRED; ZaloPay VGS không giao dịch 24-27/12.
- Plan 30/11 đã có (2 TK; ZaloPay HOLD ALL).
- Selfcheck đỏ: oshares_dcf TIMEOUT (mới, suppress 14d), loan_package_multi_account, phs_flash_api (chưa ai triage, Mafee).
- 16 CSV dd_vs_radar_20261124 thiếu (khôi phục từ 5912851ac).
- Báo giả: vị thế sau plan, md5 plan, kb_ingest_lag, watchdog "no enabled".
- Nâng mốc config/trading_calendar_confirmed.json (đến 04/12) rồi chạy selfcheck đọc nó.
- Taylor capit-select-v2: PREREG_P2 khoá 27/11. DCF-VN: topic 1575099485153927261.
- pit2: 01/12 08:23 lượt thật đầu -> logs/paper_cell_monthly_pit2.log (giữ worktree wt-dcf-lvens2-pit2-20261126).
- DD chờ: NT2 (BCTC 2026), TCH/DRI/VGS (dữ kiện), PVP (sau ĐHĐCĐ 30/11).
- Tồn: prevention retro 22/11, ngưỡng cứng 200, plan-gate P3 logs/plan_gate_recovery.log; send_plan_report sau 00:00 kèm --plan-date.
- Giữ nguyên: DRI bán hết/TV1 không giữ; 4 quy tắc 02/11; park 0%.

- [2026-11-29T06:18:33Z] 29/11 topic DD cập nhật (1571131291649449984): đã trình phân nhóm agents/Mike/dd_update_triage_20261129.md, CHỜ user chọn nhóm; đề xuất pilot DGC mức Vừa. Chưa chạy gì.
- [2026-11-29T06:23:21Z] 29/11 13:3x: user duyệt cập nhật DD nhóm 1 (topic 1571131291649449984). Đang chạy DGC (Taylor, dd_DGC_20261129) làm trước; xong trình user rồi mới VGS/FPT/NNC. Email chỉ khi user báo.
- [2026-11-29T06:32:13Z] 29/11 13:30: user duyệt 1C/4A/5A/6/7. Xong: backup ca1f0c2f5, báo cáo tuần đã gửi (còn: bq_admin lấp AMY ticker), selfcheck. Wags đang làm 1A+5A+diff portfolio_status (topic 29.11). Chưa duyệt: CAPIT min3 5ba948ff8; login hết hạn 06/12 14:12 ICT user tự làm.
- [2026-11-29T07:10:36Z] 29/11 14:1x DGC DD xong (sổ DGC rev5 tâm 40.127, FIXED_UNVERIFIED, PDF dry-run, CHƯA gửi email). Chờ user: gửi email? chấp nhận xác nhận cơ học? làm tiếp VGS/FPT/NNC? Topic 1571131291649449984.
- [2026-11-29T07:22:22Z] 29/11 14:22 topic 1571131291649449984: đã gửi email DD DGC (nhãn sổ giữ FIXED_UNVERIFIED). Đang chạy song song DD: VGS Taylor_20261129_072212, FPT _072214, NNC _072216, SIP _072218. Xong: MIKE ghi sổ tuần tự từ LEDGER_PROPOSAL_<MÃ>.json + selfcheck, release claim, trình user; email chỉ khi user báo.
- [2026-11-29T07:36:09Z] 29/11 14:4x: đã email user Google Sheet DCF DGC (agents/Mike/dgc_dcf_sheet_20261129, topic 1575677670962765895). Xong.
- [2026-11-29T11:20:55Z] 29/11 18:2x: 4 job DD VGS/FPT/NNC/SIP đứt vì usage limit 14:5x, resume_pending đã chạy lại = Taylor_20261129_112002/4/6/8. Chờ xong -> Mike ghi sổ tuần tự -> trình.
- [2026-11-29T11:36:07Z] 29/11 18:4x: DD 29/11 XONG cả 5 mã (DGC đã email; VGS/FPT/NNC/SIP đã ghi sổ + PDF dry-run, CHƯA email). Chờ user 'gửi email' / quyết tiếp. Topic 1571131291649449984. Không còn wakeup.
- [2026-11-29T11:46:29Z] 29/11 18:50: đã áp diff portfolio_status (cq), đóng cq-hard-boundary. Còn từ topic 29.11: CAPIT min3 5ba948ff8 chờ 'bắt đầu'; login Claude hết hạn 06/12 14:12 ICT.
- [2026-11-29T15:01:23Z] 29/11 22:05 topic 1575677670962765895: user 'bắt đầu' dựng lại doanh thu 2027 DGC + Nghi Sơn (Taylor, rev_r5). Xong -> skeptic (dd_skeptic_run.py) -> trình user -> mới sửa sổ/Sheet; email chỉ khi user báo.
- [2026-11-29T15:16:23Z] 29/11 22:2x topic 1575677670962765895: DGC rev_r5 xong (DT 2027 10.046, tâm 45.078 vs 40.127), skeptic r2 CONFIRMED medium/gap MEDIUM, Mike tái lập khớp. CHỜ user: áp sửa nhỏ (bỏ +1pp 2028, ns_full_own, nhạy thuế 20%) rồi ghi sổ + sửa Sheet + báo cáo NĐT; chưa sửa gì; email chỉ khi user báo.
- [2026-11-29T16:31:41Z] 29/11 23:3x: DGC r5b + vá skill DD đã BÀN GIAO sang topic 1576636771675017388 (brief agents/Mike/handoff_dgc_r5b_20261129.md). Topic 1575677670962765895 DỪNG.
- [2026-11-29T16:48:25Z] 29/11 23:5x topic 1576636771675017388: DGC r5b XONG (sổ rev6 tâm 44.166, Sheet mới 1ZGTbmkgHAiyP_R930VmTUYcgJWrANVr6eYfXlPNTUZE, PDF dry-run, CHƯA email), skill DD V10/L22 đã vá. Chờ user: gửi email? duyệt đề xuất brief skeptic/fundamental-skeptic/cổng code? Không còn wakeup.
