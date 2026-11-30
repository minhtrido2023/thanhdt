# Working memory — Mike
> Cập nhật mỗi khi đổi mạch việc. Bơm vào đầu phiên của Mike.

## Cuối ngày 30/11 (retro: kb/incidents/retro/retro-2026-11-30.md — 5 sự cố, 2 pattern)

### GẤP sáng 01/12
- Cảnh báo ký quỹ DNSE (topic 1577008633827434579; brief agents/Mike/handoff_dnse_margin_warning_20261201.md): cọc theo DEAL, stop ORB 2,5% nằm DƯỚI force-sell (long -1,37%, short +0,96%). Đã khuyên bật 'Tăng tỷ lệ Deal tự động' + nộp thêm ~5tr sau khớp (user quyết, trước 09:00).
- Diff agents/Mike/proposals_20261130/orb_deal_margin.diff (bản mới orb_deal_new/): arch-review vòng 2 CONFIRMED, CHƯA ÁP — chờ user 'áp' trước 09:30; áp xong cập nhật spec orb-futures-sleeve + commit.
- User chuyển tay 100tr ký quỹ phái sinh trước 09:15 (cron funding-alert nhắc).
- Login Claude hết hạn 03–06/12: nhắc `claude auth login`/`setup-token` TRƯỚC 03/12.

### ORB VN30F (LIVE SpaceX từ 30/11)
- Topic 1576866025214054440 ĐÓNG. derivative_margin + EOD/cash_identity tính ORB đã commit (ccd0aedbb, chưa soát lại sau sửa).
- Còn: đối chiếu phí 42.437 với sao kê, D+1 remain; phiên lãi đầu tiên NAV rc=2 (cố ý). Báo cáo SpaceX 30/11 đã gửi ghi 'không giao dịch' sai, chưa gửi lại — cân nhắc đính chính nếu đã chuyển NĐT ngoài.
- cash_identity SpaceX: phần dư trôi -475.810đ (20 cửa sổ, 18/20 cùng chiều), lãi vay ước 146.038đ chưa xác minh.

### Chờ user
- V10 (topic 1576998024327069816): VGS 28.068, PVP 22.820, FPT 49.438 CONFIRMED; MVC 14.734 REFUTED_OPEN; không email. Hỏi: MVC mỏ mới giữ NPV0 hay kịch bản; PVP chờ NQ ĐHĐCĐ gốc.
- DGC r5b (topic 1576636771675017388, ĐÓNG): chưa email bản mới. POW: skeptic r4 REFUTED (≈8.549), chờ duyệt rev5; bản NĐT không gửi (topic 1575064839301365845).
- DD VGS/FPT/NNC/SIP PDF dry-run chưa email (topic 1571131291649449984).
- CAPIT min3 5ba948ff8 chờ 'bắt đầu' (capit-min3-merge-approval-20261129).
- ticker_financial 44 dòng lỗi + sổ forward OOS 8L 94 dòng: chờ duyệt.
- Winston deposit-cctg-weekly-question (không nguồn mới, giữ số cũ; >45 ngày fail-closed).
- retro-pattern-recurring-classifier-denials-mike; retro-pattern-recurring-retro-prevention-without-executor.
- auto-resume Discord: chờ user Close topic test 1575408554289143828.

### Còn mở
- wags-arch-review-round2-unresolved coord-2026-11-30 (+wags-fix-not-confirmed): 5 required_changes vòng 2 CHƯA làm; thiếu ack deposit-cctg ⇒ 08:20 01/12 có thể dispatch lại. KHÔNG đóng khi chưa xử.
- 4 selfcheck đỏ mới 30/11 (freshness_ops, now_injection, thesis_cards, thesis_cards_sync_ddref; ack 14d) + phs_flash_api, loan_package_multi_account; oshares_dcf TIMEOUT.
- bin/retro_precollect.py báo missing giả (ngày thứ 3) — chờ trả lời escalation. Prevention retro phải kèm job_id/owner.
- Prevention ORB: trước khi LIVE loại tài sản/dòng tiền mới: grep mọi reader balances/dnse_raw/nav_history + mục force-sell broker vs stop.
- 9 mục busq đã đóng vẫn active trong cây việc. bq_admin lấp dòng AMY. 16 CSV dd_vs_radar_20261124 thiếu (5912851ac). Cron vn_realestate chết im 07/11. watchdog "no enabled". legal-vn room ngoại.
- HNX->HOSE đã áp; cron nhắc 20/12 09:00; đọc thông báo gốc rồi đặt VNINDEX_INCLUDES_TRANSFERRED; ZaloPay VGS không giao dịch 24-27/12.
- Nâng config/trading_calendar_confirmed.json (đến 04/12) rồi chạy selfcheck đọc nó.
- Taylor capit-select-v2 PREREG_P2 khoá 27/11. DCF-VN topic 1575099485153927261. pit2: 01/12 08:23 lượt thật đầu → logs/paper_cell_monthly_pit2.log (giữ worktree wt-dcf-lvens2-pit2-20261126).
- DD chờ: NT2 (BCTC 2026), TCH/DRI/VGS (dữ kiện), PVP (ĐHĐCĐ 30/11).
- Tồn: prevention retro 22/11, ngưỡng cứng 200, plan-gate P3; send_plan_report sau 00:00 kèm --plan-date.

### Quyết định giữ nguyên
- DRI bán hết/TV1 không giữ; 4 quy tắc 02/11; park 0%. Email DD chỉ khi user báo.
- Guard-by-proxy: ca mới sau checklist mục 8 thì escalate lại.

- [2026-11-30T17:42:33Z] 01/12 00:4x user chốt: NPV=0 mặc định (MVC). Đề xuất vá brief skeptic + fundamental-skeptic.md + V10(d) rồi phản biện lại MVC — chờ 'bắt đầu', CHƯA sửa file.
- [2026-11-30T18:04:29Z] 01/12 01:0x topic 1576998024327069816: MVC r5 CONFIRMED tâm 14.734 (7c7f5726d), brief skeptic V4 (796913d03); PVP NOTE_V4. Chờ user: PVP nhánh xấu tàu mới -30% giữ hay NPV0 (+1.611 trước CK; đề xuất giữ vì IRR công ty 7,67%<11%). VGS/PVP/FPT CONFIRMED, không email.
