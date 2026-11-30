# Working memory — Mike
> Cập nhật mỗi khi đổi mạch việc. Bơm vào đầu phiên của Mike.

## Cuối ngày 29/11 (retro: kb/incidents/retro/retro-2026-11-29.md — 5 sự cố, 2 pattern)

### GẤP
- ORB VN30F: user hỏi nộp 100tr sáng 30/11 — chờ nhắn 'nộp rồi, bật LIVE' (trước 09:15) mới kiểm ký quỹ + bật cờ; topic 1575315280035315874. Spec orb-futures-sleeve-20261116.md chưa ghi việc nộp thử 5tr.
- Login Claude hết hạn trong khoảng 03–06/12: nhắc user `claude auth login`/`setup-token` TRƯỚC 03/12.

### Chờ user
- DGC r5b (topic 1576636771675017388): sổ rev6 tâm 44.166, Sheet 1ZGTbmkgHAiyP_R930VmTUYcgJWrANVr6eYfXlPNTUZE, PDF dry-run, CHƯA email bản mới (bản email 14:22 + Sheet 14:36 mang 40.127 cũ). Chờ: gửi email? duyệt đề xuất brief skeptic/fundamental-skeptic/cổng code?
- DD VGS/FPT/NNC/SIP (topic 1571131291649449984): đã ghi sổ + PDF dry-run, CHƯA email; chạy TRƯỚC bản vá V10 ⇒ rà doanh thu/biên gộp theo V10 trước khi gửi.
- CAPIT min3 5ba948ff8 (nhánh cq/capit-min3-20261129) chờ 'bắt đầu' (capit-min3-merge-approval-20261129).
- POW: skeptic r4 REFUTED (tâm ≈8.549) — chờ duyệt rev5-sửa + center_adj E17 + sổ + báo cáo; bản NĐT KHÔNG gửi. Topic 1575064839301365845.
- ticker_financial 44 dòng lỗi + sổ forward OOS 8L 94 dòng: chỉ điều tra, chờ duyệt.
- auto-resume Discord: chờ user Close topic test 1575408554289143828.

### Còn mở
- Giao Wags: sửa bin/retro_precollect.py (_git_has_commit bỏ qua repo wc_root lồng trong repo cha; regex coi md5 là commit) + ca selfcheck.
- 9 mục busq đã đóng vẫn status=active trong cây việc (work_tree_build/ledger).
- Báo cáo tuần 23–27/11 đã gửi; còn bq_admin lấp dòng AMY.
- Selfcheck đỏ: loan_package_multi_account, phs_flash_api (chưa triage, Mafee), oshares_dcf TIMEOUT (suppress 14d).
- 16 CSV dd_vs_radar_20261124 thiếu (khôi phục từ 5912851ac). Cron vn_realestate chết im 07/11 (chưa thêm cảnh báo/retry). watchdog "no enabled". legal-vn room ngoại.
- HNX->HOSE đã áp; cron nhắc 20/12 09:00; đọc thông báo gốc HOSE/VNX rồi đặt VNINDEX_INCLUDES_TRANSFERRED; ZaloPay VGS không giao dịch 24-27/12.
- Plan 30/11 đã có (2 TK; ZaloPay HOLD ALL).
- Nâng mốc config/trading_calendar_confirmed.json (đến 04/12) rồi chạy selfcheck đọc nó.
- Taylor capit-select-v2: PREREG_P2 khoá 27/11. DCF-VN: topic 1575099485153927261.
- pit2: 01/12 08:23 lượt thật đầu -> logs/paper_cell_monthly_pit2.log (giữ worktree wt-dcf-lvens2-pit2-20261126).
- DD chờ: NT2 (BCTC 2026), TCH/DRI/VGS (dữ kiện), PVP (sau ĐHĐCĐ 30/11).
- Tồn: prevention retro 22/11, ngưỡng cứng 200, plan-gate P3 logs/plan_gate_recovery.log; send_plan_report sau 00:00 kèm --plan-date.

### Quyết định giữ nguyên
- DRI bán hết/TV1 không giữ; 4 quy tắc 02/11; park 0%. Email DD chỉ khi user báo.
- Retro 30/11+: nếu còn ca guard-by-proxy phát sinh SAU checklist mục 8 thì escalate lại.

- [2026-11-30T02:06:31Z] ORB VN30F SpaceX LIVE BẬT 30/11 09:0x (user duyệt), ký quỹ 100tr đã xác nhận, cron funding-alert đã cài. SAU PHIÊN trước 19:00: probe balances.derivative + positions (phí/thuế, NAV rc=2?), verify lệnh/phí thật, cập nhật spec orb-futures-sleeve + current_ops.
- [2026-11-30T02:33:27Z] ORB LIVE 30/11: long 1 HĐ 41I1GC000 @1766.0, stop 1721.8, bot đang giữ. Probe 09:33 có vị thế: remainSecure 67.343.059 + usedSecure 32.656.941 = 100tr (used NẰM NGOÀI remain) ⇒ cần cho công thức NAV.
- [2026-11-30T07:32:38Z] ORB 30/11 phiên LIVE 1 xong: -1,01tr gộp; 14:32 remain 98.947.563 + used 1.052.437 (lỗ+phí 42.437), hold=0. Tối 19:50 NAV SpaceX nhiều khả năng rc=2 nếu used chưa về 0; sửa derivative_margin cần user duyệt. Spec §11 đã ghi, CHƯA commit.
- [2026-11-30T07:42:38Z] 30/11 14:4x: việc ORB/derivative_margin CHUYỂN sang topic mới 1576866025214054440 (user đóng topic 1575315280035315874). Topic cũ không làm tiếp.
- [2026-11-30T10:30:41Z] 30/11 17:3x: derivative_margin ĐÃ ÁP + commit (user duyệt), topic 1576866025214054440. Còn: 19:55 kiểm NAV SpaceX; D+1 đối chiếu remain; phiên lãi đầu tiên sẽ rc=2.
- [2026-11-30T16:00:03Z] 30/11 23:0x topic 1576636771675017388: user duyệt đề xuất 1+2 (đòn 9 vào dd_skeptic_run brief + fundamental-skeptic.md) — XONG; DGC KHÔNG gửi email. Chờ user: có hiện mã đang giữ (DGC/VGS/FPT/NNC kèm % so tâm) trong khối ứng viên E không (sửa code, chưa làm). Cổng code giá vốn (đề xuất 3) không làm.
- [2026-11-30T16:27:10Z] 30/11 23:3x: topic 1576636771675017388 ĐÓNG; mục E (mã đang giữ) + định giá lại 9 mã theo V10 chuyển sang topic 1576998024327069816 (brief agents/Mike/handoff_ddE_20261130.md). Topic cũ không làm tiếp.
- [2026-11-30T16:39:32Z] 30/11 23:4x topic 1576998024327069816: mục E xong (71fad4165). V10: Bước 0 9 mã + pilot VGS rev7 CONFIRMED tâm 28.068 (0307cdb48), không email. Chờ user: chạy MVC? PVP dựng lại EBITDA đội tàu? FPT có bắt dựng theo mảng?
- [2026-11-30T17:04:39Z] 01/12 00:0x topic 1576866025214054440: đã áp+commit sửa EOD/cash_identity tính ORB. Còn: user chuyển tay 100tr ký quỹ trước 09:15 01/12 (cron funding-alert nhắc); phiên ORB lãi đầu tiên NAV rc=2; đối chiếu phí 42.437 với sao kê.
- [2026-11-30T17:09:19Z] 01/12 00:1x: topic 1576866025214054440 ĐÓNG; điều tra cảnh báo ký quỹ DNSE chuyển sang topic mới (brief agents/Mike/handoff_dnse_margin_warning_20261201.md).
- [2026-11-30T17:11:25Z] 01/12 00:2x cảnh báo ký quỹ DNSE: đã xác minh = cọc theo DEAL (18,48/17,71/17,35), 67tr rảnh không tính; stop ORB 2,5% nằm DƯỚI mức force-sell (long -1,37%, short +0,96%). Đã khuyên user bật 'Tăng tỷ lệ Deal tự động' + nộp thêm cọc ~5tr sau khớp. Chờ user duyệt làm diff cảnh báo/code.
- [2026-11-30T17:25:30Z] 01/12 00:3x topic 1576998024327069816: V10 XONG 4 mã (VGS 28.068 CONFIRMED; MVC 14.734 REFUTED_OPEN; PVP 22.820 CONFIRMED; FPT 49.438 CONFIRMED), không email. Chờ user: MVC mỏ mới giữ NPV0 hay định giá theo kịch bản; PVP chờ NQ ĐHĐCĐ gốc.
- [2026-11-30T17:32:02Z] 01/12 00:5x topic 1577008633827434579: diff cảnh báo cọc Deal ORB (agents/Mike/proposals_20261130/orb_deal_margin.diff, bản mới ở orb_deal_new/) arch-review vòng 2 CONFIRMED, selfcheck PASS 4 TZ, CHƯA ÁP — chờ user 'áp' (trước 09:30 để hiệu lực hôm nay); áp xong cập nhật spec orb-futures-sleeve + commit.
