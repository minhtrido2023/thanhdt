# Working memory — Mike
> Cập nhật mỗi khi đổi mạch việc. Bơm vào đầu phiên của Mike.

## Cuối ngày 04/12 (retro: kb/incidents/retro/retro-2026-12-04.md — 9 sự cố, 2 pattern)

### Đang chạy
- Council krx_hog_data_20261204 (hồ sơ agents/Mike/council/krx_hog_data_20261204/): chỉ chairman Gemini 8e846dee + A Opus c5c2fe6e (codex lỗi, user chọn). Đã gửi fbA_v1 cho chairman viết response_v1+draft_v2; kế tiếp gửi draft_v2 cho A. Tối đa 3 vòng.
- Council 8l_v22 (điều phối viên agent 28818692, user uỷ quyền): 0.1 merge 6e687ec2c; 2.1b ĐÃ ÁP prod (chỉ MBB 2→3; F13 chạy lại VCI sống trước 20/01); F8, 1A.2, Pha 1B XONG. Backlog F1–F15: kb/projects/prod-strat-8l-v22-followups-20261204.md.
  - 1A.1: chờ 5 phiên flow liên tục rồi --accept (Winston nhánh 9859bc63f).
  - Cron pillar2_live lượt đầu 01:20 ICT 05/12: kiểm kết quả; entry cron_registry còn chưa commit.
  - 15/12 cron one-shot refresh LAG DD 08:30 + 21:30. bq_admin đã nạp bù flow + ticker_1m (max 03/12).

### Theo dõi
- Bản vá đường tiền bd8eb0210 (WC main, chưa push) VẪN chưa có bằng chứng runtime.
- is_holiday thiếu Tết (F12, đường tiền) — đã báo điều phối viên.
- HNX->HOSE nhắc 20/12; log logs/paper_cell_monthly_pit2.log. Login Claude hạn 30/12.

### Chờ user
- CAPIT min-3: diff mới agents/Mike/proposals_20261204/capit_min3_v2.diff; duyệt → test + arch-review + quant-skeptic → áp, đóng Taylor/capit-min3-merge-approval-20261129.
- Diff DGC v3_dgc_full_equity (gói 1840 initialRate=1.0) CHƯA áp, chờ "bắt đầu".
- Báo cáo EOD thiếu VN-Index (SpaceX gửi NĐT ngoài từ 11/11): cron vnindex_tr_update 00:35 ICT hôm sau, báo cáo 19:10. Chưa sửa.
- Question retro-pattern-recurring-retro-prevention-without-executor (ĐÃ mở, không mở thêm): chốt "sửa (owner+hạn) hay đóng" cho precollect (agents/Wags/research/retro_precollect_nested_repo_20261201.diff), @reboot catch-up cron, fleet_backup.
- Wags/wags-fix-not-confirmed: coord-2026-12-04 (hành động đúng, bằng chứng khai sai) còn mở. Question l2-flow stale (data-ops-bq-l2-flow-stale-2026-11-20): dữ liệu đã nạp bù, xét đóng.
- CAPIT/deposit-cctg, Winston/deposit-rate-refresh-question (Agribank, giữ 6,80%).
- SpaceX tiền mặt nằm ở phái sinh ban ngày (remainSecure ~154,8tr, 0 vị thế PS) — user kiểm app/hỏi DNSE.
- DD (topic 1576998024327069816): giai đoạn A chưa commit; chờ duyệt giai đoạn C; PVP tỷ phần Apollo (đề xuất KHÔNG); POW rev5; DGC r5b + PDF khác chưa email.
- ticker_financial 44 dòng lỗi + sổ forward OOS 8L 94 dòng.

### Chưa owner
- fleet_backup loại 5 file đêm thứ 3: okf-lint 4 vi phạm (kb/cron_registry.md + CHANGELOG >40KB; 2 file feeds thiếu owner/updated), ruff 1 lỗi. File đang staged ⇒ commit mike phải `git commit -- <path>`.
- selfcheck annualization_basis còn đỏ (cần user/Mike quyết).
- verify_snapshot còn mở: MBB → rights_subscription (hoãn); bộ đếm ngày giữ DRI không reset.

### Bài học 04/12
- KHÔNG chạy mutation runner sửa-tại-chỗ trên cây chính lúc commit (mutant đã lọt vào 0ca781b16).

### Quyết định giữ nguyên
- Lịch giao dịch: không hỏi. DRI bán hết 02/11, TV1 không giữ; 4 quy tắc 02/11; park 0%. Email DD chỉ khi user báo.
- ORB VN30F dừng LIVE, enabled=false (4 cổng 8474c94d4); orb_deal_margin.diff chưa áp. Loại tài sản mới: grep mọi reader balances/dnse_raw/nav_history trước LIVE.
- send_plan_report sau 00:00 kèm --plan-date. PHS: bin/phs_all_positions.py, CẤM hỏi cred.
- Auto-resume test topic 1575408554289143828.

- [2026-12-05T04:18:20Z] council krx_hog_data: 05/12 user làm rõ KRX export chỉ là MẪU, bq_admin sẽ tạo đủ dữ liệu được chỉ ra → BRIEF addendum, chairman viết draft_v4 (+ đặc tả yêu cầu dữ liệu gửi bq_admin); sau đó A soát 1 lượt xác nhận rồi chốt FINAL mới. Q0 khẩn vẫn chờ user.
- [2026-12-05T05:05:42Z] DD v6 (điều phối=agent paseo 30cac68e; báo mốc cho nó): nhánh session/ddv6-int @a495e0637 (wt-ddv6-int), chưa merge; đang chạy Mốc 4a cấy lỗi /tmp/ddv6/run4a.sh, case mike/agents/Taylor/research/dd_review_20261205, đáp án ~/.local/share/ddv6_key; chờ duyệt mới chạy pilot MBB/SIP/NNC; trần $130 (user nới, cảnh báo $115); đã tốn đo được ~$45 + arch
- [2026-12-05T05:30:41Z] council krx_hog_data: user chọn hướng 1 (05/12) — chairman viết response_v5+draft_v6 (A27 tick nhân đôi, A28 universe hợp), sau đó A soát xác nhận rồi chốt FINAL. Q0 khẩn vẫn chờ user.
- [2026-12-05T05:43:45Z] council krx_hog_data CHỐT LẠI 05/12: FINAL_PLAN.md = draft_v6 + phụ lục A30 (bản v3 cũ → FINAL_PLAN_v3_superseded.md). Chờ user quyết Q0 (KHẨN bq_cache, hạn trước tối 2027-01-04), Q1 (gói bq_admin + ngưỡng + sunset), Q2–Q6. KHÔNG triển khai tới khi user nói 'bắt đầu', 1 phiên thực thi.
- [2026-12-05T08:12:52Z] DD v6: job Taylor_20261205_073001 timeout sau khi viet xong code 'chinh sau Pilot 1 MBB lan 1' — wt-ddv6-int 6 file CHUA commit; Mike chay lai selfcheck 6x3TZ rc=0, caps/lawmap/lock-thu dat; mutation CHUA chay. Cho user cho phep commit.
- [2026-12-05T09:41:18Z] council krx_hog_data 05/12: USER QUYẾT Q0=(c) vá bq_cache 2 lớp; Q1 duyệt gói + cần tài liệu gửi bq_admin; Q2=K0+K1+K2; Q3 duyệt; Q4 hoãn nhưng mở sớm nhất khi đủ hiệu lực thống kê (cho phép chiến lược mới); Q5 BỎ cron CSV heo khi BQ ổn định; Q6 giữ 7,9GB. Chairman viết draft_v7 + bq_admin_request.md → A soát → chốt. Chưa 'bắt đầu'.
- [2026-12-05T10:15:02Z] DD v6 (điều phối=agent 30cac68e): user chọn phương án 2; wt-ddv6-int @9530a4688 chưa merge; MBB_r2 xong (|Δ| 3,2%, v1 CONFIRMED vòng 2); DỪNG chờ chỉ thị trước SIP/NNC; đo được ~$76,9 + arch $5-8, trần $130 cảnh báo $115
- [2026-12-05T10:16:47Z] council krx_hog_data XONG 05/12: FINAL_PLAN.md=draft_v8; user gửi bq_admin_request.md + _phuluc.md. Q0: job Winston_20261205_100408 đang chạy → arch-review → trình user diff trước merge (hạn 2027-01-04). K0/K1/K2/heo chờ 'bắt đầu'.
- [2026-12-05T10:28:54Z] DD v6: DỪNG ở pilot 2 SIP (|Δ| 29,2%), chờ USER chọn A (giữ vá GĐ1, bỏ cắt chuyển v6; đề xuất) / B (chốt V4 đất KCN, đo lại) / C (skeptic 2 bản SIP trước). wt-ddv6-int @9530a4688 chưa merge; sổ/~/.claude chưa đụng; đo được ~$85,6 + arch $5-8 / trần $130
- [2026-12-05T11:16:00Z] Q0 bq_cache: nhánh fix/bqcache-seam-20261205 HEAD e9057efa2, arch r2 chỉ yêu cầu sửa doc (đã sửa). CHỜ user duyệt diff → merge + resync (tránh 23:00-00:45 ICT, trước tối 2027-01-04), xoá snapshot trước 2027-01-15. Việc rời: sàn rvol EXTREME, E10, log WARN.
- [2026-12-05T11:29:34Z] DD v6: USER chọn B (05/12): đất KCN = giá thuê hiện tại − đền bù dự phóng, KCN mở rộng không NAV=0; bỏ ràng buộc chi phí. Chờ agent 30cac68e chỉ thị rồi vá ARCHETYPES nav, đo lại SIP, NNC, GĐ3
- [2026-12-05T12:25:09Z] DD v6 SIP_r2: |Δ| trước phản biện 10,5%; skeptic r3 CONFIRMED v1=113.267 nhưng v1 sau sửa lệch v2 (91.673) 21%; DỪNG, đã báo agent 30cac68e, chờ chỉ thị trước post_lock/NNC; đo được ~$105 + arch $5-8
- [2026-12-05T12:38:34Z] DD v6 SIP_r2: cả 2 bản CONFIRMED (v1 113.267, v2 98.664, |Δ| 13,8%), chờ user chốt K1-K3 (tăng giá thuê / quy đổi thời hạn / nguồn giá) + chỉ thị agent 30cac68e; hậu khoá SIP, NNC chưa chạy; đo ~$109,6 + arch $5-8
- [2026-12-05T12:46:56Z] DD v6: user chốt K1-K3 đất KCN (chuyển lời agent 30cac68e) — áp ở GĐ3 sau Mốc 4b; đang chạy NNC
- [2026-12-05T13:36:25Z] DD v6 MỐC 4b đã gửi agent 30cac68e, DỪNG chờ duyệt: 3 pilot CONFIRMED; tâm cao hơn sổ chủ yếu do phán đoán mô hình; đề xuất merge phần kỹ thuật, CHƯA cắt chuyển skill định giá v6; đo ~$121 + arch $5-8; wt-ddv6-int @5ce53bc02 chưa merge
- [2026-12-05T15:58:15Z] Q0 bq_cache ĐÃ DEPLOY 05/12 (e9057efa2, đo 0/0/0). Đang chạy: sàn rvol EXTREME(ii) (nhánh riêng, chờ arch-review + user duyệt). Xoá snapshot data/bq_cache_asof20261205_preseam_ticker trước 2027-01-15 (chưa có cron nhắc, chờ user). Xem sync.log đêm 07/12.
- [2026-12-05T16:03:28Z] Cron nhắc xoá snapshot preseam đã cài (08:30 ICT 11/01/2027, one-shot).
