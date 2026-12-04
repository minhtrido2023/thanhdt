# Working memory — Mike
> Cập nhật mỗi khi đổi mạch việc. Bơm vào đầu phiên của Mike.

# Working memory — Mike
> Cập nhật mỗi khi đổi mạch việc. Bơm vào đầu phiên của Mike.

## Cuối ngày 03/12 (retro: kb/incidents/retro/retro-2026-12-03.md — 6 sự cố, 2 pattern)

### Sáng 04/12
- BÁO USER: báo cáo EOD bản đầy đủ thiếu VN-Index, SpaceX (NĐT ngoài) đã gửi nhiều lần từ 11/11 (03-06/11 chưa xác nhận gửi). Nguyên nhân: cron vnindex_tr_update 00:35 ICT hôm sau, báo cáo 19:10. Sửa: kiểm giá ngày D đủ trước 19:10 chưa rồi dời/thêm cron, chờ user.
- Theo dõi phiên 04/12: bản vá bd8eb0210 (WC main, chưa push) chưa có bằng chứng runtime (MARGIN_NOT_APPROVED, pause mua bền, gate cộng phần bán treo).

### Chờ user
- diff DGC v3_dgc_full_equity (mua gói 1840 initialRate=1.0 khi đủ tiền mặt) — CHƯA áp, chờ "bắt đầu".
- Chốt "sửa (owner+hạn) hay đóng": diff precollect (agents/Wags/research/retro_precollect_nested_repo_20261201.diff), @reboot catch-up cron. Question retro-pattern-recurring-retro-prevention-without-executor ĐÃ mở, không mở thêm.
- Vòng 2 coord-2026-11-30; bus question Wags/wags-fix-not-confirmed: coord-2026-12-01, CAPIT min3 5ba948ff8, deposit-cctg; Winston/deposit-rate-refresh-question (Agribank, đang giữ 6,80%).
- ticker_foreign_flow/prop_flow đứng ở 20/11 (question Taylor data-ops-bq-l2-flow-stale-2026-11-20).

### Chưa owner
- fleet_backup loại 3 file hằng đêm: kb/cron_registry.md + CHANGELOG.md (>40KB, cần tách OKF), bin/dd_dcf_audit_selfcheck.py (1 lỗi ruff). Hai file kb đang staged — commit mike phải dùng `git commit -- <path>`.
- Selfcheck đỏ: failopen_telegram_refresh, annualization_basis, commodity_sue_decomp_forward_tracker, fill_timing_monitor (ack ẩn 14 ngày từ 03/12); nav_unit_ledger, production_manifest.

### ORB VN30F
- Dừng LIVE từ 01/12, enabled=false; 4 cổng bật lại (8474c94d4). CHƯA áp agents/Mike/proposals_20261130/orb_deal_margin.diff.
- Trước LIVE loại tài sản mới: grep mọi reader balances/dnse_raw/nav_history + force-sell vs stop.

### DD (topic 1576998024327069816)
- Plan DD v5: giai đoạn A (cổng khoá/round, SKILL V11f/g) + B xong, FPT@2026-12-03#2 CONFIRMED tâm 52.766 (dưới vùng @45.100), DGC/VGS giữ. A chưa commit — hỏi user. Chờ duyệt giai đoạn C (NNC, DRI→MVC, PVP, SIP; HHS/TCH skeptic; 6 mã Q4; 20 legacy; bank RI). Lint L9 bắt nhầm khoá adv_*.
- V10: VGS 28.068, MVC 14.734, PVP 23.424, FPT xem trên. Chờ user: tỷ phần Apollo vào tâm PVP (đề xuất KHÔNG). Không email.
- POW rev5 chờ duyệt; DD VGS/FPT/NNC/SIP PDF, DGC r5b chưa email.

### Còn mở khác
- ticker_financial 44 dòng lỗi + sổ forward OOS 8L 94 dòng chờ duyệt; auto-resume test topic 1575408554289143828.
- HNX->HOSE nhắc 20/12; log logs/paper_cell_monthly_pit2.log.
- send_plan_report sau 00:00 kèm --plan-date.

### Quyết định giữ nguyên
- Login Claude hạn 30/12. Lịch giao dịch: không hỏi, cron calendar đã tắt.
- DRI bán hết, TV1 không giữ; 4 quy tắc 02/11; park 0%. Email DD chỉ khi user báo.
- PHS: bin/phs_all_positions.py (mật khẩu trong secrets/phs_flash_credentials.json); CẤM hỏi lại cred.

- [2026-12-04T02:32:44Z] 2026-12-04 council prod_strat_8l_v22: đã gửi trả lời Q1-Q6 (uỷ quyền user) cho paseo agent 28818692 'strategy review council', chờ FINAL_PLAN_READY + §9 rồi Mike thực thi Pha 0 trước. RCA 0.1 xong (chưa sửa): verify_account_snapshot.dnse_fill_events bỏ qua kind=order_history (lệnh tay: DRI 21/10 1200/600, SCL 29/10 800/500; accountNo ở payload-level) + _dates_with_fills chỉ lấy ngày có bot journal (21/10 bị bỏ).
- [2026-12-04T02:34:10Z] 2026-12-04 FINAL_PLAN_READY (§9). Jobs: Taylor_20261204_023356 (0.3 errata+0.4 LAG DD-zone, hạn 12/12), Taylor_20261204_023358 (VGS-O1..O3, opus), Winston_20261204_023400 (1A.1 ITF L2), Taylor_20261204_023402 (2.1a đợt 1, antigravity). Mike tự làm 0.1 trong worktree; sau đó báo council agent 28818692.
- [2026-12-04T02:46:49Z] 2026-12-04 ~10:10 ICT: 0.1 fix ở wt /home/trido/thanhdt/wt-snapfix-20261204 (chưa commit/merge), inventory exec/snapshot_inventory_20261204.txt ⇒ Q6=(A) (báo cáo SpaceX không bị ảnh hưởng). arch-reviewer chạy lại (max-turns 70). Xong: 0.3 errata (sha PREREG giữ nguyên), 0.4 REPORT (chưa mã nào đủ 25 phiên tại 15/12, 0 nhóm qua cổng), VGS-O1..O3 (tâm không đổi), nháp thẻ DRI/SIP (4 câu user). Winston: ITF L2 chưa khôi phục, cần user chọn bq_admin nạp bù. Taylor_20261204_023402 OCR bank còn chạy.
- [2026-12-04T03:05:24Z] 2026-12-04 ~10:05 ICT(03:05Z): 0.1 arch-review r2 NEEDS_CHANGES đã sửa hết (ack dung sai QTY_TOL, ts UTC→ICT, WARN tag, test legacy-reopen; selfcheck 40/40, 12 mutation KILLED). Đang replay 01/09→03/12 (/tmp/snapinv2, task b37g9sl44) để công bố thay đổi verified lịch sử rồi arch-review r3 (vòng cuối; nếu còn mới ⇒ chế độ B). 2.1a đợt 1 xong 17/18 (VIB thiếu) nhưng NPL Q3 gross vs lịch sử net ⇒ dispatch fix Taylor_20261204_030517, sau đó quant-skeptic.
- [2026-12-04T03:22:52Z] 2026-12-04 ~10:50 ICT: user duyệt (1) MBB rights đã xác nhận — cấm hỏi lại (đã soạn exec/apply_on_merge/rights_subscriptions_MBB.json), (2) cron collect_order_history 18:50 ICT (exec/apply_on_merge/cron_line.txt). Backfill 01/07→03/12: chỉ thêm ZaloPay 10/07 VHC bán 600 (apply_on_merge). arch-review r3 (cuối) đang chạy /tmp/ar_snapfix_r3.out. 2.1a: NPL net-basis fix xong, NIM Q3 để trống (sha 1db25f9c), quant-skeptic đang chạy /tmp/qs_bank.out.
- [2026-12-04T03:36:44Z] 2026-12-04 ~11:05 ICT: arch-review r3 NEEDS_CHANGES ⇒ thu hẹp: MBB dùng gia hạn known_position_discrepancies (apply_on_merge), rights_subscription MBB hoãn (exec/deferred, cần helper khử trùng journal-rights cho park_holdings...), bỏ nối VHC (là ATC bot, có seed). Đang chạy xác nhận cuối chế độ B /tmp/ar_snapfix_r4.out. 2.1a: quant-skeptic REFUTED → Taylor_20261204_032644 (Opus) sửa 5 mục.
- [2026-12-04T03:50:08Z] 04/12 10:50: user hỏi tiền SpaceX hằng ngày nằm ở phái sinh. Đo: remainSecure 154.760.207 (=gần hết tiền mặt), 0 vị thế/lệnh PS; 02/12 08:03-14:04 cũng vậy, 19:03 về lại tiền cơ sở. Fleet không có API chuyển tiền ⇒ phía DNSE; chờ user kiểm app/hỏi DNSE; đề xuất cảnh báo (chưa làm).
- [2026-12-04T04:22:10Z] 2026-12-04 ~11:25 ICT: điều phối viên council (user uỷ quyền, đã xác minh) duyệt. ĐÃ: merge 0.1 commit 6e687ec2c (+ack MBB tới 2027-01-31, cron collect_order_history 18:50, tz baseline), tắt cron dri_buy_gate_watch, thẻ DRI/SIP rev1+VGS rev4 + luật sizing commit efb03ff8b, xoá .whl VGS, cron one-shot refresh LAG DD 15/12 08:30+21:30, backlog kb/projects/prod-strat-8l-v22-followups-20261204.md (F1-F7). Lưu ý: pre-commit từng làm mất unstaged của người khác — đã khôi phục 0 thiếu (backup /tmp/precommit_patch_backup_20261204.keep). ĐANG: quant-skeptic r2 2.1a (/tmp/qs_bank_r2.out), Taylor_20261204_041241 1A.2 pillar2_live (timebox 17/12), Winston_20261204_042109 sync_bq_cache diff, Taylor_20261204_042111 DRI open items. bq_admin text: exec/bq_admin_request_itf_l2_20261204.md (user chuyển tay).
- [2026-12-04T04:27:50Z] 2026-12-04 ~12:50 ICT: F5 xong — FPT rev4/VGS rev5/NNC rev4(stale_reason)/DRI rev2, selfcheck thẻ 100% PASS (commits 45049947f, aa7894e49). Đang chờ: Taylor_20261204_041241 (1A.2 M1) → báo điều phối viên; Winston_20261204_042109 (sync_bq_cache diff). Sau M1: Taylor làm F8 (consumer switch bank AQ, đợt 2 = 6 mã IU).
- [2026-12-04T05:00:28Z] 2026-12-04 ~13:00 ICT: 1A.2 Taylor xong M1-M3 (wt /home/trido/thanhdt/WorkingClaude/wt-pillar2-live-1a2, commits f7893432a 6d0f66113). Đang: arch-reviewer /tmp/ar_1a2.out + audit /tmp/audit_1a2.out. Phát hiện: WC repo data/pillar2_live/ (2G fixture) untracked KHÔNG ignore ⇒ thêm .gitignore khi merge. Dispatch: Taylor_20261204_050016 (1B.1 PREREG nháp, chờ điều phối viên duyệt trước khoá), _050018 (F8 lag_dd_pack worktree), _050020 (2.1a đợt 2, 6 mã IU, antigravity). Winston_20261204_042109 còn chạy; theo dõi ticker_1m stale 01/12.
- [2026-12-04T05:14:00Z] 2026-12-04 ~13:20 ICT: 1A.2 arch-review r1 NEEDS_CHANGES (CRP bị cache đóng băng, read_latest 0 test fail-open, guard mutation sống...) ⇒ Taylor_20261204_051344 (Opus high, chế độ B, 1 lượt) sửa 1-6,8 + soạn wrapper run_daily.sh (không cài). Đã thêm /home/trido/thanhdt/.gitignore 2 dòng pillar2_live (chưa commit; backup /tmp/outer_gitignore.bak_20261204). Chờ audit /tmp/audit_1a2.out.
- [2026-12-04T05:26:43Z] 2026-12-04 ~13:35 ICT: điều phối viên duyệt 1B.1 khoá PREREG (Taylor_20261204_052612), Winston tách cờ verify flow + điều tra ticker_1m (Winston_20261204_052614), 2.1b A/B dry-run (Taylor_20261204_052616, 18 mã). Đang chạy: quant-skeptic đợt 2 /tmp/qs_bank_d2.out (sha 8c5fc833), arch-reviewer F8 /tmp/ar_f8.out (wt-bank-aq-f8 27a5cebaf), Taylor_20261204_051344 sửa 1A.2 r1 → sau đó arch-review r2 (nhắc 30 vs 32 file). Lưu ý merge F8: data/bank_aq_quarterly_2026Q3.csv chưa commit master.
- [2026-12-04T05:31:55Z] 2026-12-04 ~13:45 ICT: 2.1a đợt 2 CONFIRMED (sha 8c5fc833) — registry fix Taylor_20261204_052927. F8 NEEDS_CHANGES → Taylor_20261204_053137 (opus high, chế độ B). Thứ tự merge F8: commit data file + registry trước, code sau arch-review r2. Còn chờ: 051344 (1A.2 fix), 052612 (PREREG lock), Winston_20261204_052614, 052616 (2.1b A/B).
- [2026-12-04T05:48:41Z] 2026-12-04 ~14:00 ICT: 1B.1 commit 48fb233b8 (PREREG sha 1bb5aedf LOCKED). Review đang chạy (background): arch-reviewer F8 r2 /tmp/ar_f8_r2.out; 1A.1 Winston diff /tmp/ar_1a1.out; 2.1b A/B /tmp/ar_2_1b.out (KHÔNG áp bank_lens_v3). Chờ Taylor_20261204_051344 (1A.2, commit 74bc42dcf) đóng ⇒ arch-review r2 (nhắc: insider warning giữ khi L2 stale = điều phối viên đồng ý; soát r1 1-6,8,9; 30 vs 32 file; thứ tự pull_raw đầu tiên). Nếu F8 r2 PASS: Mike tự hoàn tất registry + index pointer, byte-equal, dọn untracked trùng, commit data+registry rồi merge F8, selfcheck main. 1A.2 r2 PASS ⇒ trình điều phối viên diff+cron 20 18 * * 1-5 + wording §9.3, CHƯA merge. PCB: NaN + BANK_AQ_NO_HISTORY (điều phối viên duyệt).
- [2026-12-04T05:53:07Z] 2026-12-04 ~14:20 ICT: F8 r2 NEEDS_CHANGES nhỏ (no blocker) ⇒ Taylor_20261204_055236 (chế độ A) sửa snapshot_test WC_ROOT, PIT Q4/biên + mutants, PCB rule chung, flag split '|'. Merge F8 plan: nhánh đã chứa data csv (8c5fc833) + build script byte-equal main untracked ⇒ commit data+registry trước rồi áp code bằng diff+pathspec (index main có staged người khác). 1A.2 r2 arch-review chạy /tmp/ar_1a2_r2.out. Còn: /tmp/ar_1a1.out, /tmp/ar_2_1b.out.
- [2026-12-04T05:56:42Z] 04/12 13:00 council 8l_v22: 2.1b NEEDS_CHANGES→Taylor_20261204_055615 (vẫn cấm áp bank_lens_v3); 1A.1 NEEDS_CHANGES(killer verify_all optional)→Winston_20261204_055602 opus high; F8 r3 arch-review chạy /tmp/ar_f8_r3.out; 1A.2 r2 chờ /tmp/ar_1a2_r2.out. Báo coordinator 28818692 khi có kết quả.
- [2026-12-04T05:57:27Z] 04/12: 2.1b chuyển chế độ B theo coordinator → Taylor_20261204_055720 (opus high), huỷ 055615.
- [2026-12-04T06:07:03Z] 04/12: F8 MERGED main (e5522ae94 data+registry, dab4945dc code, d131412a2 backlog), worktree gỡ. Còn chờ 1A.2 r2, Winston_20261204_055602 (1A.1), Taylor_20261204_055720 (2.1b).
- [2026-12-04T06:20:19Z] 04/12: 1A.2 r2 NEEDS_CHANGES (killer run_daily SAME nuốt ASOF_LAG). Vòng 3 chế độ B bị cầu chì exit 7 — đã xin coordinator duyệt override; prompt sẵn /tmp/p_1a2_r3.txt. .gitignore outer cedef0347; FINAL_PLAN dòng 255 thêm 'đường đọc duy nhất read_latest'. is_holiday thiếu Tết = đường tiền, đã báo coordinator.
- [2026-12-04T06:26:33Z] 04/12 13:30: 1A.2 r3 Taylor_20261204_062558 (override duyệt, KHÔNG vòng 4); 1A.1 r3 Winston_20261204_062600; 2.1b arch-review r2 → /tmp/ar_2_1b_r2.out; F12 is_holiday Tết. Xong job ⇒ arch-reviewer r3 tương ứng, báo coordinator.
- [2026-12-04T06:37:29Z] 04/12 13:45: 2.1b arch-review r2 APPROVED (chưa áp, coordinator trình user; dọn /tmp + chain_A/B→chain_outputs). 1A.1 r3 review → /tmp/ar_1a1_r3.out. 1A.2 r3 Taylor_20261204_062558 chạy.
- [2026-12-04T07:13:39Z] 04/12 14:15: 2.1b ĐÃ ÁP prod qua cache VCI (user duyệt; csv 2933732c, py 888810bd, outer 06cecd6c3, mike 7027d1cbf, F13 chạy lại VCI sống trước 20/01). Chỉ MBB 2→3. ticker_1m được bq_admin nạp lại 13:16 (MAX 12-03). 1A.2 r3 review → /tmp/ar_1a2_r3.out (vòng cuối).
- [2026-12-04T07:34:23Z] 04/12 14:35: 1A.2 r3 APPROVED — đã trình coordinator merge + cron '20 18 * * 1-5' run_daily.sh; CHỜ duyệt. Sau duyệt: merge → pull_raw tay → run_daily tay rc=0 → cài cron + cron_registry → Pha 1B.
- [2026-12-04T07:40:10Z] 04/12 14:45: 1A.2 merged main 84aecb72d; pull_raw OK; run_daily tay đang chạy (bg) → kiểm CSV/meta/read_latest → cài cron 20 18 * * 1-5 + cron_registry + commit F14. Pha 1B: Taylor_20261204_073927 (1B.2 wt-1b2-funnel), Taylor_20261204_073941 (1B.3 wt-1b3-lag). Gỡ worktree wt-pillar2-live-1a2 sau khi xác minh.
- [2026-12-04T07:42:14Z] 04/12 14:50: 1A.2 XONG (cron 20 18 * * 1-5 cài, lượt đầu 01:20 ICT 05/12; registry working-tree chưa commit). bq_admin nạp bù flow 14:27 (max 12-03) ⇒ 1A.1 chờ 5 phiên liên tục rồi --accept. Chờ Taylor_20261204_073927 (1B.2) + _073941 (1B.3) → arch-reviewer.
- [2026-12-04T08:04:49Z] 04/12 15:06: 1B.3 r2 Taylor_20261204_080428 (wt-1b3-lag) → sau đó arch-review r2 /tmp/ar_1b3_r2.out; 1B.2 arch-review r1 → /tmp/ar_1b2.out. Chưa merge.
- [2026-12-04T08:15:16Z] 04/12 15:16: 1B.2 r2 Taylor_20261204_081508 (wt-1b2-funnel, ERRATA PREREG append-only) → arch-review r2 /tmp/ar_1b2_r2.out; 1B.3 r2 Taylor_20261204_080428 → /tmp/ar_1b3_r2.out.
- [2026-12-04T08:43:37Z] 04/12 15:40: 1B.3 MERGED main d2dde3b77 (wt gỡ). 1B.2 r2 arch-review → /tmp/ar_1b2_r2.out; uỷ quyền điều kiện: APPROVED ⇒ commit ERRATA + merge 1B.2 (8 file) + 5 selfcheck ×2 TZ + gỡ wt-1b2-funnel; NEEDS_CHANGES ⇒ báo coordinator, không merge.
- [2026-12-04T08:56:31Z] 04/12 16:00 topic 29.11: user '3 bắt đầu merge' CAPIT min-3 nhưng 5ba948ff8 xung đột (golive đổi sang C4 selector 02/12). CHƯA merge; diff mới agents/Mike/proposals_20261204/capit_min3_v2.diff chờ user duyệt -> rồi test + arch-review + quant-skeptic -> áp, đóng Taylor/capit-min3-merge-approval-20261129.
- [2026-12-04T11:08:12Z] 04/12 18:10: Pha 1B XONG (1B.2 0ca781b16+fix 37321f418, 1B.3 d2dde3b77, ERRATA 5c0c48d4a). Bài học: KHÔNG chạy mutation runner sửa-tại-chỗ trên cây chính lúc commit. Còn: 1A.1 chờ 5 phiên flow rồi --accept (Winston nhánh 9859bc63f); cron pillar2_live lần đầu 01:20 05/12; backlog F1–F15; cron_registry entry working-tree chưa commit.
