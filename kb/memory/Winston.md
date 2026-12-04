# Working memory — Winston
> Sổ tay việc ĐANG MỞ. File này bơm vào đầu MỌI phiên/dispatch của Winston ⇒ mỗi dòng thừa là
> context phải trả tiền lại từ đầu, mỗi lần.

## Ghi gì vào đây (đọc 1 lần)
- Chỉ 2 loại: (a) việc CÒN TREO — đang chờ ai, chờ gì; (b) chốt làm ĐỔI CÁCH LÀM về sau.
- KHÔNG ghi "job X XONG, commit Y". git log + bus + `agents/Winston/research/` đã giữ đủ; chép lại
  vào đây chỉ làm mọi phiên sau phải đọc lại một lần nữa.
- Mỗi entry ≤ 2 dòng: KẾT LUẬN trước, bỏ quá trình.
- Việc treo mà xong rồi thì XOÁ dòng đó, đừng ghi đè một dòng "đã xong" lên trên.
- Quy tắc dùng cho CẢ ĐỘI ⇒ đề xuất vào `kb/coding_guidelines.md` (§13: ghi ra `.proposed`),
  không nuôi riêng trong file này.
- Quá 12 entry thì phần cũ tự sang `kb/memory/archive/Winston_history.md` — không mất, không auto-load.

- [2026-11-10T01:22:35Z] [11-10] CON TREO: vnstock bao the he 4/5 ngung tu 10/11/2026 (ND 363 hieu luc 11/11) -> cross-check vnstock_adj_close trong update_shares_live.py co the hong; neu gate fail vi vnstock thi can nguon thay (DNSE/BQ).
- [2026-11-14T02:04:03Z] [11-14] Job 020203: ticker thieu V*-Y 11-09..13 -> backfill tu ticker_1m (503 dong), VNH dup 11-13 CON TREO; hoi bq_admin nguyen nhan ETL cat cut
- [2026-11-14T02:06:50Z] [11-14] CHO MIKE/USER: plan 16/11 chua co (pipeline-4 khong dispatch 13/11) - neu can thi chay sync_bq_cache -> daily_refresh -> bq_freshness. Treo: dedupe VNH 13/11 (kaffa_v2); de xuat gate raw-vs-ticker_1m 5 phien + siet fa_ratings_ticker_gate.
- [2026-11-15T12:43:56Z] CHO MERGE (job Winston_20261115_123354): sau 21:30 ICT 15/11 hoặc sunday_plan_round.log xong: cd /home/trido/thanhdt && git merge --ff-only fix/ticker-integrity-precheck-20261115 (chỉ đổi daily_refresh_v34b_linux.sh, a6f0d6051; arch-review CONFIRMED) -> bash -n -> git worktree remove wt-ticker-integrity-1115 -> bus finding. Đĩa / 100% (456MB) đã báo bus.
- [2026-11-16T01:28:37Z] [11-16] sbv_policy: EAF 06/10 chưa có nguồn độc lập thứ 2 nêu cả refi+rediscount (≤120d); question deposit-cctg-weekly-question để MỞ. Tuần sau thử lại (DBS/UOB/VnEconomy Q4).
- [2026-11-19T09:14:27Z] CHO MIKE: review+merge session/macro-vintage-20261119 (53f195a3d, wt-macro-vintage-1119), cai cron 20 16 * * * UTC sau duyet; sau merge don worktree. Vintage dau 2026-11-19 da chup.
- [2026-12-04T01:22:57Z] [12-04] CHỜ USER/bq_admin: ticker_foreign_flow/prop_flow đứng 20/11 (question Taylor data-ops-bq-l2-flow-stale-2026-11-20 CỐ Ý để mở). Khi bq_admin bật nạp ngày: áp research/l2_flow_stale_20261204/bq_freshness_flow.diff, đổi status registry, rồi mới answer.
- [2026-12-04T02:34:59Z] [12-04 1A.1] L2 flow van dung 20/11, question 9a7ff76b de MO; itf_l2_avail khong phat hien stale (326->326) => gate theo max(time); bq_cache chua sync 2 bang nay (them khi nguon co lich).
- [2026-12-04T05:16:29Z] [12-04 1A.1] Diff sync cache L2 flow xong (research/l2_flow_stale_20261204/README_sync_cache.md, wt-bqcache-flow-1204, chua commit). Cho: BQ tuoi + review -> merge, tai tay, --accept; question 9a7ff76b de MO.
- [2026-12-04T05:32:04Z] [12-04] ticker_1m BQ đứng 01/12 (ETL ngoài) — gate 19:00 04/12 sẽ BLOCK nếu chưa nạp; 3 dòng gửi bq_admin ở research/l2_flow_stale_20261204/. Diff flow v2 (cờ riêng) chờ arch-review + BQ tươi.
- [2026-12-04T06:10:12Z] [12-04 1A.1] Diff L2 flow vong2 commit 9ef80b711 (wt-bqcache-flow-1204): optional_manifest rieng + --with-optional; CHO arch-review vong 2 + BQ tuoi -> merge -> tai --tables -> --accept x5 -> bat --with-optional o wrapper.
- [2026-12-04T06:30:25Z] [12-04 1A.1] Vong3 commit 9859bc63f (wt-bqcache-flow-1204): REF-DEAD fix + M11max/M11q; 10/10 mutation killed. CHO review r3 + BQ flow tuoi -> merge -> tai --tables (ngoai 23:00-00:45) -> --accept x5 -> --with-optional.
