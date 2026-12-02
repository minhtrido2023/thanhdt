---
kind: incident
date: 2026-12-02
topic: host-downtime-missed-nightly-crons
title: "2026-12-02 — host tắt 01/12 21:52 → 02/12 05:30 ICT: retro 01/12 + loạt cron đêm bị bỏ lỡ (không phải bug script)"
owner: Winston
status: "recovered"
updated: 2026-12-02
---
# 2026-12-02 — host tắt ~7,6 giờ, cron đêm 01→02/12 không fire

status: recovered (ops-autofix job `Winston_20261202_012009`). Tái diễn lớp
`2026-08/2026-08-25-host-downtime-missed-nightly-crons.md`.

**Triệu chứng.** ops_health_check (account=ZaloPay, 08:20 ICT) báo thiếu RETRO 2026-12-01; checker
đã phân đúng nhánh "log KHÔNG có dòng START ⇒ cron không fire" (fix `52eb62ea` từ 08-25 hoạt động đúng).

**Bằng chứng (đọc thật):**
```
$ journalctl --list-boots
-1 ... Tue 2026-10-20 22:23:35 +07—Tue 2026-12-01 21:52:08 +07
 0 ... Wed 2026-12-02 05:30:05 +07—...
$ grep START logs/daily_retro.log | tail -1   # lần cuối: 2026-12-01T00:30 (review 30/11)
$ find mike/logs -newermt "2026-12-01 21:52" ! -newermt "2026-12-02 05:29"   # rỗng
```
Log cuối trước khi tắt: `late_plan_catchup.log` 21:45; đầu tiên sau khi bật: `work_tree_tunnel.log` 05:30.

**Cron bị bỏ lỡ (crontab chạy giờ UTC, cửa sổ 14:52→22:30 UTC):** `fleet_housekeeping` 22:00,
`bq_monthly_pin` 22:00 ngày 1, `late_plan_catchup`/`plan_gate_recovery` 22:00–23:30,
`send_plan_report --second-chance` + `ai_momentum` 23:00, `snapshot_macro_commodity_vintage` 23:20,
**`sync_bq_cache_daily` 23:45**, `fleet_backup` 00:00, `c1_shadow`/`nav_loss_brake`/`capit_v2_shadow`
00:20–00:25, **`daily_retro` 00:30**, `vnindex_total_return` 00:35, `nav_sleeve_ZaloPay` 00:50,
`dcf_rstar_refresh` 01:23, `kb_nightly` 02:00, `disk_guard` 03:20, `selfcheck_baseline` 04:30.
KHÔNG bị ảnh hưởng: DT5G `daily_refresh_v34b` (18:30 ICT, chạy trước khi tắt); plan 02/12 đã có
(DollarBill decision 12-01 12:04Z + amend 01:05Z).

**Đã chạy bù (thuộc remit data-ops, idempotent):** `sync_bq_cache_daily.sh`, `daily_retro.sh`
(review 01/12), `bq_monthly_pin.sh --month 202612`. Kết quả: xem bus finding
`ops-autofix-done: ops-health-ZaloPay` (trace `Winston_20261202_012009`).
Bổ sung 12:4x ICT (trace `Winston_20261202_054530`): `nav_loss_brake_monitor.py` (cả 22:05 lẫn
00:20 đều lỡ) — job đầu bỏ sót, ops_health SpaceX bắt được "file trạng thái CŨ (phiên 30/11)".
Chạy bù lệnh cron nguyên văn (script tự chọn phiên 01/12, NAV 01/12 đã có từ 21:30) ⇒ rc=0, cả 2
account ✅, `--health-line` hết cũ. Bài học: monitor an toàn tự chọn phiên ⇒ đưa vào nhóm chạy bù.

**KHÔNG chạy bù — để Mike/chủ job quyết:** `kb_nightly`, `fleet_backup` (backup 00:00 hằng ngày sẽ
tự chạy đêm nay), các paper tracker (`c1_shadow`, `capit_v2_shadow`, `dcf_rstar_refresh`,
`vnindex_total_return`, `nav_sleeve`) — chạy bù có thể ghi sai ngày/vintage nếu script không nhận ngày tường minh.

**Còn hở (giữ nguyên từ 08-25, chạm crontab ⇒ ngoài quyền autofix):** chưa có `@reboot` catch-up
liệt kê cron đã bị bỏ lỡ; lần thứ 2 phải dò tay.
