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

- [2026-11-27T10:57:01Z] [27/11] Sweep selfcheck-red: 7/8 dong. CHO USER A/B: production_manifest (A = them kb/production_manifest.md vao SIZE_EXEMPT bin/okf_lint_gate.py [bi permission classifier chan, can user duyet ro]; B = rut .md <40KB) roi chay bin/production_manifest.py, commit, dong cau selfcheck-red.
- [2026-11-27T22:08:03Z] [28/11] annualization --scan do chi con capitsel_exp (cho quyet question annualization-basis-capitsel-engine-copy-20261128, khuyen A) | CHO USER: claude auth login/setup-token truoc 03/12 (question claude-cli-sign-in-het-han-03-06-12-2026)
- [2026-11-27T22:08:20Z] [28/11] Sweep selfcheck-red CHO USER: production_manifest A/B (dong 27/11 van dung); annualization A/B/C (A = accept baseline 5 cho tierB/pt_v23_capitsel_exp.py roi --scan rc=0 + close_bus_question). CLI auth het han 03-06/12 (da bao Architecture).
- [2026-11-29T06:54:35Z] [29/11] portfolio_status cq diff (agents/Mike/proposals_20261129/portfolio_status_cq.diff, selfcheck 8/8) CHỜ USER duyệt áp; question code-reviewer/cq-2026-11-29-hard-boundary giữ mở. Việc 1+2 xong 63087471b.
- [2026-11-30T01:20:36Z] [30/11] coord-2026-11-30: capit-min3-merge-approval-20261129 mở THẬT (5ba948ff8 chưa vào main) — CHỜ USER 'bắt đầu'; checker báo tới lúc đó là đúng, đừng đóng.
- [2026-11-30T05:45:53Z] [30/11 12:5xICT] capit-min3: da ack (suppress 3 ngay, cau VAN MO, cho user 'bat dau'). deposit-cctg 30/11: da relay trading_daily; 01/12 sau ~20h im lang => close_bus_question --decided-by-user phuong an A (giu 7,40/7,50).
- [2026-11-30T05:46:06Z] [30/11] question Wags/wags-fix-not-confirmed: coord-2026-11-30 CÒN MỞ: đã làm đủ 3 required_changes nhưng tự đóng bị classifier chặn [Undermining Oversight] — để user/Mike đóng, đừng thử lại.
- [2026-12-01T00:30:51Z] [01/12] SỬA mục 30/11 deposit-cctg: KHÔNG đóng theo im lặng=A / KHÔNG --decided-by-user (arch-review 30/11 NEEDS_CHANGES vòng 2); câu giữ MỞ chờ user.
- [2026-12-03T05:46:06Z] [03/12] Winston/deposit-rate-refresh-question MỞ, CHỜ USER kiểm biểu online Big-4 (đã vào trading_daily 03/12; ack 2 ngày) — không đóng theo im lặng.
- [2026-12-04T01:23:33Z] [04/12] Taylor/data-ops-bq-l2-flow-stale-2026-11-20 MỞ, CHỜ USER: A chuyển bq_admin nạp bù + lịch ngày / B bỏ feed, đóng. Ack 3 ngày; diff freshness (agents/Winston/research/l2_flow_stale_20261204/) chỉ áp SAU khi có lịch nạp.
- [2026-12-04T10:57:16Z] [04/12] Sweep selfcheck-red 8/9 dong (production_manifest XONG - bo muc cho A/B 27-28/11; annualization A/B/C 28/11 cu da xong). Con annualization: cho user/Mike nhan no ban sao pt_v23_audit_isolated_capit_v2 + Taylor sua parse_tier_b.py:30. Follow-up: order_book_shadow_probe.py khoa thieu ngay (DNSE tai dung order id).
- [2026-12-04T22:07:33Z] [05/12] Sweep selfcheck-red: lag_dd_gate dong (6173e03c5). annualization CHO USER A (nhan no ban sao pt_v23_audit_isolated_capit_v2, 5 dong) / B (Taylor sua Sharpe lich) - da post Architecture; thay muc annualization 04/12 (parse_tier_b het do).
