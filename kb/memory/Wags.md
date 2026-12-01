# Working memory — Wags
> Cập nhật mỗi khi đổi mạch việc. Bơm vào đầu phiên của Wags.

# Working memory — Wags
> Sổ tay việc ĐANG MỞ. File này bơm vào đầu MỌI phiên/dispatch của Wags ⇒ mỗi dòng thừa là
> context phải trả tiền lại từ đầu, mỗi lần.

## Ghi gì vào đây (đọc 1 lần)
- Chỉ 2 loại: (a) việc CÒN TREO — đang chờ ai, chờ gì; (b) chốt làm ĐỔI CÁCH LÀM về sau.
- KHÔNG ghi "job X XONG, commit Y". git log + bus + `agents/Wags/research/` đã giữ đủ; chép lại
  vào đây chỉ làm mọi phiên sau phải đọc lại một lần nữa.
- Mỗi entry ≤ 2 dòng: KẾT LUẬN trước, bỏ quá trình.
- Việc treo mà xong rồi thì XOÁ dòng đó, đừng ghi đè một dòng "đã xong" lên trên.
- Quy tắc dùng cho CẢ ĐỘI ⇒ đề xuất vào `kb/coding_guidelines.md` (§13: ghi ra `.proposed`),
  không nuôi riêng trong file này.
- Quá 12 entry thì phần cũ tự sang `kb/memory/archive/Wags_history.md` — không mất, không auto-load.

- [2026-11-13T12:28:36Z] [13/11] book_clearing fix 36ffb5449 (arch APPROVED) CHỜ USER A/B qua question Wags/selfcheck-red-sweep-20261113-book-clearing-merge-approval; A ⇒ merge vào master + close_bus_question 'Wags/selfcheck-red: mike/bin/book_clearing_g3_selfcheck.py'. Đĩa / 96% cần dọn.
- [2026-11-17T01:20:57Z] [2026-11-17] Câu Mike/retro-pattern-recurring-bq-raw-gap-wire-0b-unmerged CHỜ USER A/B (relay 16/11 17:31Z). A ⇒ wire [0b] ticker_integrity_precheck vào bq_freshness_check.sh sau step [0] + arch-reviewer, rồi close_bus_question --decided-by-user. Checker báo tới lúc đó là đúng.
- [2026-11-20T10:07:07Z] [2026-11-20] Chờ user A/B: weekly_orphan_review bảo vệ cả thư mục ⇒ TRIM_DD gần tắt cho 36/57 dd_* (~1,9GB); B = guard mức file trong nhánh is_dd (weekly_orphan_review.py ~125). Nêu trong finding selfcheck-red-owner-sweep-2026-11-20-Wags.
- [2026-11-25T02:32:19Z] [25/11] Plan-gate VÒNG CUỐI xong nhánh wags/plan-gate-rootfix-20261125 (mike 60bbabfa7, outer bbecd22bd), CHƯA merge — chờ arch-reviewer + user; merge mike trước outer; cron theo kb/cron_registry.md (có source wc_env.sh).
- [2026-11-27T10:57:01Z] [27/11] Sweep selfcheck-red: 7/8 dong. CHO USER A/B: production_manifest (A = them kb/production_manifest.md vao SIZE_EXEMPT bin/okf_lint_gate.py [bi permission classifier chan, can user duyet ro]; B = rut .md <40KB) roi chay bin/production_manifest.py, commit, dong cau selfcheck-red.
- [2026-11-27T22:08:03Z] [28/11] annualization --scan do chi con capitsel_exp (cho quyet question annualization-basis-capitsel-engine-copy-20261128, khuyen A) | CHO USER: claude auth login/setup-token truoc 03/12 (question claude-cli-sign-in-het-han-03-06-12-2026)
- [2026-11-27T22:08:20Z] [28/11] Sweep selfcheck-red CHO USER: production_manifest A/B (dong 27/11 van dung); annualization A/B/C (A = accept baseline 5 cho tierB/pt_v23_capitsel_exp.py roi --scan rc=0 + close_bus_question). CLI auth het han 03-06/12 (da bao Architecture).
- [2026-11-29T06:54:35Z] [29/11] portfolio_status cq diff (agents/Mike/proposals_20261129/portfolio_status_cq.diff, selfcheck 8/8) CHỜ USER duyệt áp; question code-reviewer/cq-2026-11-29-hard-boundary giữ mở. Việc 1+2 xong 63087471b.
- [2026-11-30T01:20:36Z] [30/11] coord-2026-11-30: capit-min3-merge-approval-20261129 mở THẬT (5ba948ff8 chưa vào main) — CHỜ USER 'bắt đầu'; checker báo tới lúc đó là đúng, đừng đóng.
- [2026-11-30T05:45:53Z] [30/11 12:5xICT] capit-min3: da ack (suppress 3 ngay, cau VAN MO, cho user 'bat dau'). deposit-cctg 30/11: da relay trading_daily; 01/12 sau ~20h im lang => close_bus_question --decided-by-user phuong an A (giu 7,40/7,50).
- [2026-11-30T05:46:06Z] [30/11] question Wags/wags-fix-not-confirmed: coord-2026-11-30 CÒN MỞ: đã làm đủ 3 required_changes nhưng tự đóng bị classifier chặn [Undermining Oversight] — để user/Mike đóng, đừng thử lại.
- [2026-12-01T00:30:51Z] [01/12] SỬA mục 30/11 deposit-cctg: KHÔNG đóng theo im lặng=A / KHÔNG --decided-by-user (arch-review 30/11 NEEDS_CHANGES vòng 2); câu giữ MỞ chờ user.
