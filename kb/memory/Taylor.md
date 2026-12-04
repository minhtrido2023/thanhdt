# Working memory — Taylor
> Cập nhật mỗi khi đổi mạch việc. Bơm vào đầu phiên của Taylor.


> Sổ tay việc ĐANG MỞ. File này bơm vào đầu MỌI phiên/dispatch của Taylor ⇒ mỗi dòng thừa là
> context phải trả tiền lại từ đầu, mỗi lần.

## Ghi gì vào đây (đọc 1 lần)
- Chỉ 2 loại: (a) việc CÒN TREO — đang chờ ai, chờ gì; (b) chốt làm ĐỔI CÁCH LÀM về sau.
- KHÔNG ghi "job X XONG, commit Y". git log + bus + `agents/Taylor/research/` đã giữ đủ; chép lại
  vào đây chỉ làm mọi phiên sau phải đọc lại một lần nữa.
- Mỗi entry ≤ 2 dòng: KẾT LUẬN trước, bỏ quá trình.
- Việc treo mà xong rồi thì XOÁ dòng đó, đừng ghi đè một dòng "đã xong" lên trên.
- Quy tắc dùng cho CẢ ĐỘI ⇒ đề xuất vào `kb/coding_guidelines.md` (§13: ghi ra `.proposed`),
  không nuôi riêng trong file này.
- Quá 12 entry thì phần cũ tự sang `kb/memory/archive/Taylor_history.md` — không mất, không auto-load.

- [2026-12-04T02:38:26Z] [LAG DD-zone 15/12] Buoc 0.4 xong (research/lag_dd_zone_review_20261215/); sang 15/12 chay refresh.py; entry 09/11 du 25 phien o close 15/12. CHO user: thang 2026-09 duong co tinh la dieu kien thoat? + y dinh regime_size (errata 0.3)
- [2026-12-04T02:40:16Z] [VGS O1-O3 04/12] XONG 02604b8ea: OPEN_ITEMS_CLOSE_20261204.md de xuat the rev4 (khong doi tam) - CHO Mike ghi so thesis_cards + them VGS-O1b/O2b
- [2026-12-04T03:50:32Z] [bank-aq Q3 12-04] Da sua 5 muc REFUTED (bus bank-aq-2026q3-qs-round1-fixes, sha 1db25f9c, chua commit) - CHO Mike gui quant-skeptic vong 2; consumer switch + Dot 2 (9 NH) la job rieng
- [2026-12-04T04:25:50Z] [DRI open items 04/12] XONG OPEN_ITEMS_20261204.md: A2 khong cham (dao han 22/05/2028), T10 1.664t; T11 chua cong bo - CHO Mike cap nhat the; file chua commit
- [2026-12-04T04:45:55Z] [pillar2_live 1A.2 04/12] M1-M3 XONG nhanh feat/pillar2-live-1a2 (6d0f66113, worktree wt-pillar2-live-1a2), selfcheck full ALL_PASS - CHO Mike arch-reviewer+audit+diff user; chua cron/merge; han timebox 17/12
- [2026-12-04T05:04:00Z] [PREREG triage 1B.1 04/12] DU THAO xong research/shadow_v22_triage_eval_202612/ (chua khoa sha, chua commit) - CHO Mike trinh dieu phoi vien: them cot route/logged_at? checkpoint xac nhan 2028-01-31?
- [2026-12-04T05:04:06Z] [bank-aq F8 04/12] (1)+(3) XONG nhanh feat/bank-aq-consumer-f8 27a5cebaf (wt-bank-aq-f8), chua merge; CHO Mike arch-reviewer + commit data/bank_aq_quarterly_2026Q3.csv (untracked); (2) de xuat NIM fallback (a) tren bus
- [2026-12-04T05:26:52Z] [PREREG triage 1B.1 04/12] DA KHOA sha 1bb5aedf (prereg_lock.json), sua sau khoa chi qua ERRATA_*.md; chua commit; 1B.2 writer phai co cot route+logged_at, bat sau khoa
- [2026-12-04T05:28:34Z] ĐANG DỞ [pillar2_live r2 04/12 job Taylor_20261204_051344]: code muc 1-6,8,9 xong (chua commit) worktree wt-pillar2-live-1a2; selfcheck full dang chay -> /tmp/p2l_r2/full_r2.json | NEXT: doc ket qua, PROGRESS.md, commit, bus finding
- [2026-12-04T05:31:28Z] [bank-aq registry 04/12] da cap nhat Dot 2 (chua commit); CHO: quyet PCB giu/loai (de xuat GIU), merge F8 27a5cebaf truoc khi consumer chuyen
- [2026-12-04T05:33:13Z] [bank_lens 2.1b 04/12] A/B XONG research/bank_lens_2026q3_ab/REPORT.md: chi MBB 2->3, 0 bien <=3; CHO Mike arch-reviewer + user duyet; VCI Company endpoint hong -> khi ap phai chay lai bank_lens_v3.py that
- [2026-12-04T05:41:09Z] [bank-aq F8 r2 04/12] c402de461 nhanh feat/bank-aq-consumer-f8 (wt-bank-aq-f8), 69/69 mutant, data CSV commit sha 8c5fc833 trong nhanh - CHO Mike arch-reviewer vong 2 + them doan registry (bus bank-aq-f8-r2-fixes); truoc merge xoa 2 file untracked trung byte o main tree
- [2026-12-04T05:43:26Z] [pillar2_live 1A.2 R2 04/12] 74bc42dcf sua R1 muc 1-6,8,9, selfcheck ALL_PASS - CHO Mike arch-reviewer xac nhan cuoi + user duyet cron; muc 7 hygiene chua lam; chua merge
- [2026-12-04T05:55:23Z] [bank-aq F8 r3 04/12] XONG nhanh feat/bank-aq-consumer-f8 a5c101594, 74/74 mutant; CHO Mike: registry, xac nhan moc >=2026Q3 cho luat BANK_AQ_NO_HISTORY, merge (truoc do xoa 2 file untracked trung byte o main tree)
- [2026-12-04T06:18:40Z] [bank_lens 2.1b r2 04/12] XONG 6 muc arch-review (REPORT.md §Vong 2, chua commit, chain_A/B gitignore) - CHO Mike arch-reviewer vong 2 + user duyet; khi duyet: va py 2 dong -> apply_bank_lens_q3.py dry-run that -> --apply ngoai 18:30-20:00
- [2026-12-04T06:26:12Z] ĐANG DỞ [pillar2_live r3 job Taylor_20261204_062558]: buoc 0 tu ra + sua 6 muc R2 trong wt-pillar2-live-1a2 | NEXT: PROGRESS 'Vong 3 — tu ra', sua, selfcheck 2 TZ, mutation, commit, bus
- [2026-12-04T06:36:53Z] ĐANG DỞ [pillar2_live r3 job Taylor_20261204_062558]: code+test 6 muc XONG (chua commit) wt-pillar2-live-1a2; dang chay /tmp/p2l_r3/{full_unset,mut_unset}.json | NEXT: full TZ=Asia/Tokyo --skip-old + wrapper Kiritimati, commit, bus
- [2026-12-04T07:06:58Z] [pillar2_live 1A.2 R3 04/12] XONG 371093362 nhanh feat/pillar2-live-1a2: muc 1-6 + L7-L11, full ALL_PASS 2 TZ, mut 42/42 - CHO Mike arch-reviewer vong 3 + user duyet cron; chua merge
- [2026-12-04T07:39:36Z] ĐANG DỞ [1B.2 funnel job Taylor_20261204_073927]: worktree wt-1b2-funnel nhanh feat/1b2-shadow-funnel | NEXT: doc FINAL_PLAN §3 1B, code funnel/picker/thesis_card_watch
- [2026-12-04T07:39:51Z] ĐANG DỞ [1B.3 LAG shadow log job Taylor_20261204_073941]: worktree wt-1b3-lag nhanh feat/1b3-lag-shadow-log | NEXT: doc FINAL_PLAN §3 1B.3, sua lag_dd_pack.py, selfcheck+mutation
- [2026-12-04T07:49:09Z] [1B.3 LAG shadow log 04/12] XONG f19b39220 nhanh feat/1b3-lag-shadow-log (wt-1b3-lag), 91/91 mutant, 3TZ PASS - CHO Mike arch-reviewer+audit+diff user; chua merge
- [2026-12-04T07:52:51Z] [1B.2 funnel 04/12] XONG 5a0ced48e nhanh feat/1b2-shadow-funnel (wt-1b2-funnel), chua merge - CHO Mike audit+diff user; merge SAU khi cron pillar2_live chay (tranh log MISSING tinh vao luat BO 7.1a)
- [2026-12-04T08:04:37Z] ĐANG DỞ [1B.3 r2 job Taylor_20261204_080428]: sua 5 muc ar_1b3_r1 trong wt-1b3-lag (HEAD f19b39220) | NEXT: tu ra diff, sua guard asof, fixture, mutation
- [2026-12-04T08:14:41Z] [1B.3 r2 04/12] XONG 7a2f04603 nhanh feat/1b3-lag-shadow-log (wt-1b3-lag): guard look-ahead + 4 muc, 107/107 mutant, 4 TZ PASS - CHO Mike arch-reviewer vong 2 + diff user; chua merge
- [2026-12-04T08:15:17Z] ĐANG DỞ [1B.2 r2 job Taylor_20261204_081508]: sua 6 muc ar_1b2_r1 trong wt-1b2-funnel (HEAD 5a0ced48e) | NEXT: doc review, tu ra, sua
- [2026-12-04T08:22:34Z] ĐANG DỞ [1B.2 r2 job Taylor_20261204_081508]: code+test 6 muc xong (chua commit) wt-1b2-funnel; mutation chay nen -> /tmp/1b2_r2/mut_{unset,kiri}.json | NEXT: ERRATA, selfcheck 5 file 2 TZ, commit, bus
- [2026-12-04T08:34:25Z] [1B.2 r2 04/12] XONG 9ec944f83 nhanh feat/1b2-shadow-funnel (wt-1b2-funnel), mut 50/50 x2TZ - CHO Mike arch-reviewer vong 2 + duyet commit ERRATA_20261204 (untracked); chua merge
