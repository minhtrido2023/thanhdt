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

- [2026-12-05T02:39:32Z] ĐANG DỞ [DDv6 1A job Taylor_20261205_023924]: worktree wt-ddv6-1a nhanh session/ddv6-1a | NEXT: doc FINAL_PLAN muc 4 GD1 + M1-M6, code dd_common + 6 script
- [2026-12-05T02:39:46Z] ĐANG DỞ [DD v6 1C job Taylor_20261205_023928]: soan .proposed skill v6 + LAW_MAP trong wt-ddv6-1c (agents/Mike/proposals_dd_v6_20261205/) | NEXT: kiem ke luat SKILL+SKILL_ext, viet file, wc -c, commit
- [2026-12-05T02:46:47Z] ĐANG DỞ [DDv6 1B job Taylor_20261205_023926]: code 4 file + bin/dd_ddv6_1b_selfcheck.py (73/73) trong wt-ddv6-1b chua commit | NEXT: mutation harness, 3 TZ, commit, bus
- [2026-12-05T02:52:06Z] ĐANG DỞ [DDv6 1A job Taylor_20261205_023924]: code xong trong wt-ddv6-1a (chua commit), bench o research/ddv6_1a_blind_lint_bench_20261205 | NEXT: selfcheck dd_common + mo rong, 3 TZ, commit, bus
- [2026-12-05T02:56:07Z] [DD v6 1C 05/12] XONG f3fa89865 nhanh session/ddv6-1c (wt-ddv6-1c): .proposed skill v6 + LAW_MAP 136 dong 0 neo thieu - CHO Mike arch-reviewer; deploy skeptic v6 cung luc 1A (flip-flop) + fearbuy
- [2026-12-05T02:56:54Z] ĐANG DỞ [DDv6 0b-B fade job Taylor_20261205_025644]: do nhay Q2 fade DGC/FPT/VGS -> dd_v6_prereq_replay_20261205/step0b/fade/ | NEXT: doc plan Q2/4.2, pilots, viet script
- [2026-12-05T02:59:07Z] [DDv6 0b-A 05/12] XONG research/dd_v6_prereq_replay_20261205/step0b/rerun/ - Q6 cho user chot co so >=10% VCSH (so sach/thi gia) + cua so gia; chua commit
- [2026-12-05T03:00:46Z] [DDv6 0b-B fade 05/12] XONG step0b/fade/FADE_Q2.md: delta tam DGC +0,35..0,66%, FPT +1,55..2,50%, VGS khong du dk; CHO User chot dinh nghia dieu kien co hoc (DGC lot o FY20-25, FPT sat nguong)
- [2026-12-05T03:01:32Z] [DDv6 1C-b 05/12] XONG nhanh session/ddv6-1c (kb/dd_watchlist_lane_a.json 28 ma) - CHO Mike/user duyet: san VCSH 500 ty, DRI/VEF; chua merge
- [2026-12-05T03:01:48Z] [DDv6 1B 05/12] XONG ee17dd641 nhanh session/ddv6-1b (wt-ddv6-1b), 76/76x3TZ, mut 46/46 - CHO Mike arch-reviewer + merge; luu y merge them ~3,3MB dd-investor-report vao repo qua sync dem
- [2026-12-05T03:02:29Z] [DDv6 1A 05/12] XONG d83c87170 nhanh session/ddv6-1a (wt-ddv6-1a), 54/54 selfcheck 3TZ, bench research/ddv6_1a_blind_lint_bench_20261205 (chua commit) - CHO Mike arch-reviewer + diff user; chua merge
- [2026-12-05T03:38:06Z] ĐANG DỞ [DDv6 int fix job Taylor_20261205_033751]: sua 2B/14M/9m arch.out trong wt-ddv6-int | NEXT: doc file, sua, accept_int.sh, commit, bus
- [2026-12-05T03:55:16Z] ĐANG DỞ [DDv6 int fix job Taylor_20261205_033751]: sua xong 2B/14M/9m trong wt-ddv6-int (chua commit), dang chay accept_fix + mutation nen | NEXT: doc ket qua, commit, bus finding
- [2026-12-05T04:19:32Z] [DDv6 int fix 05/12] XONG 817d8e136 nhanh session/ddv6-int (wt-ddv6-int), 2B/14M/9m - CHO Mike arch-reviewer vong 2 + merge; Q2/Q6 tien-GD4 cho user chot
- [2026-12-05T04:49:24Z] ĐANG DỞ [DDv6 cấy lỗi job Taylor_20261205_044914]: chuẩn bị 8 case dd_review_20261205 (key ở ~/.local/share/ddv6_key) | NEXT: đọc plan GĐ2.1, kiểm MVC src
- [2026-12-05T05:03:11Z] [DDv6 postlock fix 05/12] XONG a495e0637 session/ddv6-int (wt-ddv6-int), 122/122 + mut 72/72 x3TZ - CHO Mike review/merge
- [2026-12-05T05:04:06Z] [DDv6 GĐ2 cấy lỗi 05/12] XONG chuẩn bị 8 case research/dd_review_20261205 (key ngoài repo, chưa chạy reviewer, chưa commit) | NEXT: chờ Mike chạy reviewer cũ/mới
- [2026-12-05T05:21:51Z] [DDv6 Pha0 05/12 job Taylor_20261205_051216] XONG src+BRIEF+SRC_INDEX research/dd_v6_pilots_20261205/{MBB,SIP,NNC}, chua commit; CHO Bobby viet SECTOR_READ.md 3 ma (hoac Mike duyet dung ban cu); lint --mode report lot 'vốn hóa' (chua sua)
- [2026-12-05T10:19:12Z] [DDv6 MBB hậu khoá 05/12] XONG ghi thử sổ bản sao (MBB_r2/v1/ledger_trial, chưa commit); sổ thật không đụng. CHỜ Mike: 5 chỗ vướng đường ghi 1 bước (format quý lọt cap hạn; +48% không flip-flop)
- [2026-12-05T11:43:06Z] [DDv6 KCN + SIP_r2 05/12 job Taylor_20261205_113029] XONG 5ce53bc02 session/ddv6-int (chua merge) + research/dd_v6_pilots_20261205/SIP_r2 (chua commit, KHONG dinh gia) - CHO Mike review/chay valuer mu SIP_r2
- [2026-12-05T13:17:56Z] [DDv6 hau khoa NNC + phan ra delta tam 05/12 job Taylor_20261205_131008] XONG, chua commit (dd_v6_pilots_20261205/{NNC/v1,PHAN_RA_V6_VS_SO.md}); CHO Mike: MBB v6 bo ro Quy khac 2,56%
- [2026-12-05T14:13:07Z] ĐANG DỞ [DDv6 GĐ3-TECH job Taylor_20261205_141257]: 5 muc trong wt-ddv6-int (session/ddv6-int) | NEXT: muc 1 KCN K1-K3, commit tung muc
- [2026-12-05T14:24:11Z] ĐANG DỞ [DDv6 GĐ3-TECH job Taylor_20261205_141257]: muc 1-3 commit (6cac101f3,d7c63b363,+1) | NEXT: muc 4 duong ghi so, muc 5 lane_a_report, nghiem thu 3TZ
- [2026-12-05T14:37:59Z] ĐANG DỞ [DDv6 GĐ3-TECH job Taylor_20261205_141257]: 5 muc commit tren session/ddv6-int (c0319c679) | NEXT: doc /tmp/ddv6/acc3 + mut1b_{UNSET,NY,gd3}.log, bus finding
- [2026-12-05T15:11:59Z] [DDv6 GĐ3-TECH 05/12 job Taylor_20261205_141257] XONG 5 muc tren session/ddv6-int (99d7bf572, chua merge) - CHO Mike review/merge; moc v6 M20261221 la date TAM phai dat lai = ngay cat chuyen
- [2026-12-05T16:07:32Z] ĐANG DỞ [DDv6 GĐ3-COMP job Taylor_20261205_160723]: goi canh tranh trong wt-ddv6-int | NEXT: doc ADDENDUM, muc 1 MARKET_KEY_RE
- [2026-12-05T16:19:55Z] ĐANG DỞ [DDv6 GĐ3-COMP job Taylor_20261205_160723]: 6 commit tren session/ddv6-int (77d227351..2f4925a44), dang chay /tmp/ddv6/accept_comp.sh nen | NEXT: doc /tmp/ddv6/accept_comp.out, bus finding
