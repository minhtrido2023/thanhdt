# Working memory — Winston
> Cập nhật mỗi khi đổi mạch việc. Bơm vào đầu phiên của Winston.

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

- [2026-11-15T12:43:56Z] CHO MERGE (job Winston_20261115_123354): sau 21:30 ICT 15/11 hoặc sunday_plan_round.log xong: cd /home/trido/thanhdt && git merge --ff-only fix/ticker-integrity-precheck-20261115 (chỉ đổi daily_refresh_v34b_linux.sh, a6f0d6051; arch-review CONFIRMED) -> bash -n -> git worktree remove wt-ticker-integrity-1115 -> bus finding. Đĩa / 100% (456MB) đã báo bus.
- [2026-11-16T01:28:37Z] [11-16] sbv_policy: EAF 06/10 chưa có nguồn độc lập thứ 2 nêu cả refi+rediscount (≤120d); question deposit-cctg-weekly-question để MỞ. Tuần sau thử lại (DBS/UOB/VnEconomy Q4).
- [2026-11-19T09:14:27Z] CHO MIKE: review+merge session/macro-vintage-20261119 (53f195a3d, wt-macro-vintage-1119), cai cron 20 16 * * * UTC sau duyet; sau merge don worktree. Vintage dau 2026-11-19 da chup.
- [2026-12-04T01:22:57Z] [12-04] CHỜ USER/bq_admin: ticker_foreign_flow/prop_flow đứng 20/11 (question Taylor data-ops-bq-l2-flow-stale-2026-11-20 CỐ Ý để mở). Khi bq_admin bật nạp ngày: áp research/l2_flow_stale_20261204/bq_freshness_flow.diff, đổi status registry, rồi mới answer.
- [2026-12-04T02:34:59Z] [12-04 1A.1] L2 flow van dung 20/11, question 9a7ff76b de MO; itf_l2_avail khong phat hien stale (326->326) => gate theo max(time); bq_cache chua sync 2 bang nay (them khi nguon co lich).
- [2026-12-04T05:16:29Z] [12-04 1A.1] Diff sync cache L2 flow xong (research/l2_flow_stale_20261204/README_sync_cache.md, wt-bqcache-flow-1204, chua commit). Cho: BQ tuoi + review -> merge, tai tay, --accept; question 9a7ff76b de MO.
- [2026-12-04T05:32:04Z] [12-04] ticker_1m BQ đứng 01/12 (ETL ngoài) — gate 19:00 04/12 sẽ BLOCK nếu chưa nạp; 3 dòng gửi bq_admin ở research/l2_flow_stale_20261204/. Diff flow v2 (cờ riêng) chờ arch-review + BQ tươi.
- [2026-12-04T06:10:12Z] [12-04 1A.1] Diff L2 flow vong2 commit 9ef80b711 (wt-bqcache-flow-1204): optional_manifest rieng + --with-optional; CHO arch-review vong 2 + BQ tuoi -> merge -> tai --tables -> --accept x5 -> bat --with-optional o wrapper.
- [2026-12-04T06:30:25Z] [12-04 1A.1] Vong3 commit 9859bc63f (wt-bqcache-flow-1204): REF-DEAD fix + M11max/M11q; 10/10 mutation killed. CHO review r3 + BQ flow tuoi -> merge -> tai --tables (ngoai 23:00-00:45) -> --accept x5 -> --with-optional.



- [2026-12-05T15:50:34Z] HẸN XOÁ TRƯỚC 2027-01-15: data/bq_cache_asof20261205_preseam_ticker + .manifest.json (seam đã deploy 05/12, e9057efa2; research/bqcache_seam_20261205/README.md). Còn: dọn bqcache_seam_copy_20261205 + wt-bqcache-seam-1205; xem sync.log đêm 07/12; user quyết sàn rvol EXTREME(ii)/E10/log WARN; L2 flow_selfcheck FAIL pandas3 sửa trước merge; chunk_years hết 2027.
- [2026-12-05T16:59:15Z] [12-05 r3] CHO USER chot san (de xuat 0,005) rvol EXTREME(ii): merge CUNG DOT 402c796a3 (wt-extreme-rvol-floor-1205) + mike 198f39286 (wt-mike-configwarn-1205), mike TRUOC; chua merge. research/extreme_rvol_floor_20261205/ §6.
