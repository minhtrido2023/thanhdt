# Working memory — Mike
> Cập nhật mỗi khi đổi mạch việc. Bơm vào đầu phiên của Mike.

## Cuối ngày 02/12 (retro: kb/incidents/retro/retro-2026-12-02.md — 6 sự cố, 2 pattern)

### GẤP — làm trong 03/12
- BÁO USER #2: pause LEVER_PACKAGE_UNAUTHORIZED tự mất sau CANCEL_STALE (trading_bot/executor.py ~1460) — 02/12 SpaceX DGC đặt tiếp 4 lệnh gói 1840 dù tin báo "đã tự dừng"; 0 khớp. Lần mua DGC kế sẽ lặp lại. Chạm đường tiền: cần user duyệt + arch-reviewer. Chưa xác minh: cash_only đi gói 1840 khi khớp có tạo nợ không.
- Gửi user MỘT gói xin duyệt (có owner+hạn): diff precollect, @reboot catch-up cron, #2, selfcheck funding-gate resume.
- Ack triaged-needs-human hết hạn ~08:20 ICT 03/12 (có thể dispatch lại Wags). KHÔNG mở question retro mới.
- Login Claude hết hạn ~06/12 (hạn làm trước 03/12, chưa thấy xác nhận đã làm): `claude auth login`/`setup-token`.

### Retro 03/12 / cần xem
- fleet-backup-excluded-rejected 00:00 ICT 03/12 (bin/dd_dcf_audit_selfcheck.py, kb/cron_registry.md, cron_registry/CHANGELOG.md).
- Báo cáo EOD SpaceX 02/12 (+27/11, 03/11) in "VN-Index không có" — gửi NĐT ngoài, chưa tra.
- Funding gate chặn ZaloPay 6 lần 09:20–09:45 (lệnh con khớp đủ, journal chưa đồng bộ — suy luận). EOD ZaloPay fallback bản cũ (EOD 19:10 trước NAV 19:45). Job finalize retro ghi timeout vì đặt wakeup. Chưa rõ vì sao host tắt 01/12; Winston_20261202_012009 phải thử 2/2.
- Plan 03/12: HOLD 0 lệnh cả 2 TK.

### Chờ user "bắt đầu"
- agents/Wags/research/retro_precollect_nested_repo_20261201.diff + selfcheck; vòng 2 coord-2026-11-30.
- 2 selfcheck đỏ (nav_unit_ledger, production_manifest; từ ~27/11) — chưa owner.
- Bus question Wags/wags-fix-not-confirmed: coord-2026-12-01; CAPIT min3 5ba948ff8; deposit-cctg; 2 câu retro (classifier-denials, prevention-without-executor).

### ORB VN30F
- Dừng LIVE từ 01/12, enabled=false; 4 cổng bật lại (8474c94d4). CHƯA áp diff cọc Deal agents/Mike/proposals_20261130/orb_deal_margin.diff. orb_pt_realfee.py ĐÃ nối papertrade_daily.sh [17b].
- Trước LIVE loại tài sản mới: grep mọi reader balances/dnse_raw/nav_history + force-sell vs stop.

### DD (topic 1576998024327069816)
- V10: VGS 28.068, MVC 14.734, PVP 23.424 (r8 CONFIRMED, rev12), FPT 49.438. Chờ user: tỷ phần Apollo vào tâm PVP? (đề xuất KHÔNG). NPV=0 mặc định. Không email.
- POW rev5 chờ duyệt; DD VGS/FPT/NNC/SIP PDF, DGC r5b chưa email.

### Còn mở khác
- ticker_financial 44 dòng lỗi + sổ forward OOS 8L 94 dòng chờ duyệt; auto-resume test topic 1575408554289143828.
- HNX->HOSE nhắc 20/12; nâng config/trading_calendar_confirmed.json (đến 04/12 — SÁT HẠN); log logs/paper_cell_monthly_pit2.log.
- send_plan_report sau 00:00 kèm --plan-date.

### Quyết định giữ nguyên
- DRI bán hết, TV1 không giữ; 4 quy tắc 02/11; park 0%. Email DD chỉ khi user báo.
- PHS: bin/phs_all_positions.py (mật khẩu trong secrets/phs_flash_credentials.json); CẤM hỏi lại cred.

- [2026-12-02T17:38:14Z] ĐANG DỞ 03/12: thực thi plan chốt DD v5 (đồng thuận với agent a187001c). Giai đoạn A XONG (chưa commit): bin/dd_lock_round.py(+selfcheck 19/19), dd_skeptic_run (cổng khoá/round≤3/post_lock), dd_price_zones_selfcheck (_expiry_anchor_errs), dd_blind_valuer_run header, fundamental-skeptic.md 5c+V11f (cả agents_native), SKILL.md V11f/g + SKILL_ext §E14.1/§E16; backup *.bak_20261203. Giai đoạn B: FPT valuer mù giá đang chạy nền -> agents/Taylor/research/dd_FPT_20261203 (log /tmp/fpt_v5_valuer.log). NEXT: kiểm 3 cổng+LOCK_r1 -> áp LEDGER_PROPOSAL FIXED_UNVERIFIED -> dd_skeptic_run ≤3 vòng -> gate-post-lock -> post_lock riêng -> append CONFIRMED. Giai đoạn C chờ FPT.
- [2026-12-02T18:01:24Z] 03/12 ~01:30: plan DD v5 — A XONG (chưa commit), B XONG: FPT@2026-12-03#2 CONFIRMED tâm 52.766 (−7,8% vs v5.4), DƯỚI vùng @45.100; DGC/VGS giữ. NEXT: chờ user duyệt Giai đoạn C (NNC,DRI→MVC,PVP,SIP; HHS/TCH skeptic; 6 mã Q4; 20 legacy; bank RI). Chưa commit — hỏi user. Lint L9 bắt nhầm khoá adv_*.
- [2026-12-02T18:06:44Z] 03/12 01:06: user duyệt plan 03/12 — ZaloPay ghi approved (bán VPB 200 auto-exit LAG); SpaceX 0 lệnh, không cần ghi duyệt.
- [2026-12-03T05:08:48Z] 03/12 12:10 rà việc treo: login Claude đã gia hạn (loginExpiresAt 30/12, bỏ mốc 06/12; question Wags còn mở); ZaloPay bán VPB 200/200 xong; đã trình user danh sách, chờ chọn.
- [2026-12-03T05:45:47Z] 03/12 ~13h: (1) user duyệt; diff agents/Mike/proposals_20261203/lever_pause_persist.diff CHƯA áp; arch NEEDS_CHANGES (chặn TRƯỚC khi đặt ở brokers.py:983-990, pause mất khi plan đổi, chỉ chặn MUA, runbook gỡ) - chờ user chọn. (2) nguyên nhân: plan_funding_gate _remaining_quantities trừ cả lệnh BÁN đang treo khỏi tín dụng JIT (HT1 100cp khớp 09:48; retro 02/12 ghi sai là khớp đủ/journal chưa sync) - chờ duyệt sửa. (3) không hỏi lịch nữa; chờ user cho tắt cron trading_calendar_watch.
- [2026-12-03T11:38:40Z] 03/12 tối: ĐÃ ÁP v2.diff (chưa commit) vào trading_bot (MARGIN_NOT_APPROVED, pause mua bền trong ngày, gate cộng phần bán treo) — arch CONFIRMED, selfcheck xanh (multi_account 2 ca đỏ có sẵn). Tắt cron calendar. Chờ user: commit? DGC 1840 initialRate=1.0 có cho phép không. Theo dõi phiên 04/12.
- [2026-12-03T11:41:07Z] 03/12 18:40 user duyet commit: ban va da commit (WC main + mike master), khong push. Con cho: DGC 1840 initialRate=1.0 giu chan hay cho phep. Theo doi phien 04/12.
- [2026-12-03T11:41:12Z] 03/12 commit: WC main bd8eb0210 (code, chua push); docs mike da commit TRU kb/cron_registry.md (okf-lint chan vi file 175KB >40KB co san, de nguyen).
- [2026-12-03T11:46:40Z] 03/12 ~19h: diff v3_dgc_full_equity (cho mua DGC goi 1840 initialRate=1.0 khi du tien mat) CHUA AP - trinh user cho 'bat dau'.
