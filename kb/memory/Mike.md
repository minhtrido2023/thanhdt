# Working memory — Mike
> Cập nhật mỗi khi đổi mạch việc. Bơm vào đầu phiên của Mike.

## Cuối ngày 01/12 (retro: kb/incidents/retro/retro-2026-12-01.md — 4 sự cố, 2 pattern)

### Gấp / có hạn
- Login Claude hết hạn ~06/12: `claude auth login`/`setup-token` TRƯỚC 03/12.
- Ack `triaged-needs-human` (Wags) hết hạn ~03/12 ⇒ ops_health có thể dispatch lại.

### Chờ user "bắt đầu" (gom 1 gói xin duyệt — Pattern 1 retro)
- Áp diff agents/Wags/research/retro_precollect_nested_repo_20261201.diff (precollect báo missing giả) + selfcheck ca repo lồng/lọc UUID; vòng 2 coord-2026-11-30 chưa làm.
- 2 selfcheck đỏ mới (nav_unit_ledger, production_manifest; đỏ từ ~27/11) — chưa owner.
- Bus question: Wags/wags-fix-not-confirmed: coord-2026-12-01 (đóng khi fix xong, close_bus_question.py).
- CAPIT min3 5ba948ff8 (capit-min3-merge-approval-20261129); deposit-cctg; 2 câu retro (classifier-denials, prevention-without-executor — đã ack phủ, KHÔNG mở question mới).

### ORB VN30F
- User dừng LIVE 01/12; 02/12 duyệt 4 cổng bật lại + phí thật (8474c94d4, registry orb_intraday.reactivation_gates_20261202). enabled=false vẫn; CHƯA áp diff cọc Deal (cổng 4: agents/Mike/proposals_20261130/orb_deal_margin.diff). Chưa nối orb_pt_realfee.py vào papertrade_daily.sh.
- Prevention: trước LIVE loại tài sản mới, grep mọi reader balances/dnse_raw/nav_history + force-sell vs stop.

### DD (topic 1576998024327069816)
- V10: VGS 28.068, MVC 14.734, PVP 23.424 (r8 CONFIRMED, sổ rev12), FPT 49.438. Chờ user: tính tỷ phần Apollo vào tâm PVP? (đề xuất KHÔNG). Không email. NPV=0 mặc định (user 01/12).
- Khác: POW rev5 chờ duyệt; DD VGS/FPT/NNC/SIP PDF chưa email; DGC r5b chưa email.

### Còn mở khác
- ticker_financial 44 dòng lỗi + sổ forward OOS 8L 94 dòng chờ duyệt; auto-resume Discord topic test 1575408554289143828.
- HNX->HOSE cron nhắc 20/12; nâng config/trading_calendar_confirmed.json (đến 04/12); pit2 log logs/paper_cell_monthly_pit2.log.
- Tồn: prevention retro cần job_id/owner; send_plan_report sau 00:00 kèm --plan-date.

### Quyết định giữ nguyên
- DRI bán hết/TV1 không giữ; 4 quy tắc 02/11; park 0%. Email DD chỉ khi user báo.

- [2026-12-02T04:23:50Z] PHS: đọc 5 TK bằng bin/phs_all_positions.py (mật khẩu chung trong secrets/phs_flash_credentials.json); CẤM hỏi lại user cred
- [2026-12-02T15:49:46Z] 02/12 22:5x ĐÃ nối orb_pt_realfee.py vào papertrade_daily.sh [17b] (user duyệt) — mục ORB 'chưa nối' hết hiệu lực.
