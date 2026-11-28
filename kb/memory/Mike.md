# Working memory — Mike
> Cập nhật mỗi khi đổi mạch việc. Bơm vào đầu phiên của Mike.

## Trạng thái cuối ngày 27/11 (retro: kb/incidents/retro/retro-2026-11-27.md — 8 sự cố)

### GẤP
- Commit backup repo mike FAIL 2 đêm (27+28/11): đêm 28 ruff 2 file (dd_accounting_reconcile.py, dri_buy_gate_watch_selfcheck.py) + 84 vi phạm hygiene (CSV dcf_vn_v4_dsrim out/). ~177 file staged, gồm code đang chạy và bản sửa selfcheck dd_price_zone_watch chưa commit. Escalation: retro-pattern-recurring-fleet-backup-blocked-by-shared-index-gate (chờ user). Commit phải kèm pathspec.
- Claude đăng nhập hết hạn 03–06/12: nhắc user `claude auth login` / `setup-token`.
- 28/11 09:00 cron báo cáo tuần: kiểm bản ZaloPay dựng được PDF (fix 0f1754910, selfcheck chưa chạy đủ 2 TK).
- 16 CSV dd_vs_radar_20261124 còn thiếu (khôi phục từ 5912851ac).

### Chờ user
- POW: skeptic r4 REFUTED (đếm 2 lần hồi tố, tâm ≈8.549) — chờ duyệt rev5-sửa + center_adj E17 + sổ + báo cáo; bản NĐT KHÔNG gửi. Topic 1575064839301365845.
- auto-resume Discord: chạy thật OK; còn ca thread ARCHIVED chờ user Close topic test 1575408554289143828.
- cron vn_realestate lượt 07/11 chết im (chưa thêm cảnh báo/retry); legal-vn room ngoại + HNX->HOSE 28/12.
- Nâng mốc config/trading_calendar_confirmed.json (đến 04/12); sửa thì chạy lại selfcheck đọc nó.
- selfcheck production_manifest còn OPEN. Escalation retro-pattern-recurring-guard-judges-by-proxy-not-artifact.
- Bus còn treo: Wags/wags-fix-not-confirmed: coord-2026-11-27 (thiếu ack triaged-needs-human).

### Còn mở
- Plan 30/11 đã có (2 TK; ZaloPay HOLD ALL 0 lệnh).
- Báo giả: vị thế sau plan lúc 00:52 (chọn file theo ngày lịch?), send_plan_report md5, kb_ingest_lag, watchdog.sh:119, wakeup_audit MISS dù đã claim-reply.
- [11c] macro_healthcheck base STALE chưa điều tra; vn_interbank_3m cũ.
- Taylor capit-select-v2: PREREG_P2 khoá 27/11 (user).
- DCF-VN hành vi: topic 1575099485153927261.
- pit2: 01/12 08:23 lượt thật đầu -> logs/paper_cell_monthly_pit2.log (giữ worktree wt-dcf-lvens2-pit2-20261126).
- DD chờ: NT2 (BCTC 2026), TCH/DRI/VGS (dữ kiện), PVP (NQ/BB sau ĐHĐCĐ 30/11).
- Tồn: prevention retro 22/11, ngưỡng cứng 200, plan-gate P3 theo dõi logs/plan_gate_recovery.log; send_plan_report sau 00:00 kèm --plan-date.
- Giữ nguyên: DRI bán hết/TV1 không giữ; 4 quy tắc 02/11 (kb/projects/dd-flag-rules-20261102.md); park 0%.

- [2026-11-27T22:38:03Z] 28/11 weekly audit: production_manifest selfcheck ĐÃ XANH (d4435c412, câu hỏi đóng); annualization đóng (A, 2b8e977d5); cron_health giờ báo tái diễn sau ack (c078481ae) ⇒ fleet_backup+kb_nightly sẽ hiện ERRORS_FOUND tới khi user quyết shared-index-gate. phs_flash_api đỏ 11d chưa ai triage (Mafee).
- [2026-11-28T10:09:07Z] 28/11 HNX->HOSE (topic 1575677670962765895): DIFF soạn xong CHƯA ÁP, chờ user duyệt: mike/agents/Mike/proposals_20261126/hnx_hose_transfer_20261128.diff. Mốc: áp trước 23/12; chụp lại 299 mã; VNINDEX_INCLUDES_TRANSFERRED chờ HOSE; ZaloPay giữ VGS (không bán được 24-25/12).
- [2026-11-28T10:28:24Z] 28/11 HNX->HOSE: arch-review v1 NEEDS_CHANGES (book_clearing parity) -> v2 diff sửa xong, selfcheck xanh trên bản gương, CHƯA ÁP, chờ user: proposals_20261126/hnx_hose_transfer_20261128_v2.diff; sau áp: chạy production_manifest.py + commit pathspec 2 repo. Nhắc: chụp lại TRANSFER_TICKERS ~20/12.
- [2026-11-28T11:56:59Z] 28/11 HNX->HOSE XONG: v2 đã áp + commit (WC a891d13c8, mike fef353ee6); cron nhắc 20/12 09:00 ICT. CÒN: đọc thông báo gốc HOSE/VNX (biên 28/12, VN-Index) rồi đặt VNINDEX_INCLUDES_TRANSFERRED; chưa có thông báo khi cổng chặn lệnh; ZaloPay VGS không giao dịch 24-27/12.
- [2026-11-28T15:21:32Z] ORB VN30F: user ĐÃ nộp thử 5tr 17/11 (remainSecure + NAV xác minh, merge 760525131). 28/11 user hỏi nộp 100tr sáng 30/11 — chờ nhắn 'nộp rồi, bật LIVE' (trước 09:15) mới kiểm ký quỹ + bật cờ; topic 1575315280035315874. Spec orb-futures-sleeve-20261116.md CHƯA ghi việc nộp thử.
