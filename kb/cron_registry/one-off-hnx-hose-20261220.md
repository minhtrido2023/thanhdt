---
kind: registry-ref
title: Cron một lần — nhắc đợt chuyển HNX→HOSE (20/12/2026)
owner: Mike
status: active
updated: 2026-11-28
---

# Cron một lần 20/12/2026 — HNX→HOSE

Để ở đây thay vì bảng chính vì `cron_registry.md` đã quá ngưỡng 40KB (okf-lint chặn mọi lần phình thêm).

| Giờ ICT | Script | Đọc | Ghi |
|---|---|---|---|
| 09:00 ngày 20/12 (host UTC `0 2 20 12 *`), cài 2026-11-28, user yêu cầu | `mike/bin/fund_bench_cron.sh hnx_transfer_reminder` → `hnx_transfer_reminder.py` | VNDirect bảng HNX, `trading_bot/hnx_transfer.py` | 1 dòng lên Trading Daily; log `logs/hnx_transfer_reminder.log` |

- Chỉ đọc; script tự im ngoài năm 2026. Backup crontab trước khi cài: `logs/crontab_backup_20261128_hnx.txt`.
- Gỡ dòng cron + script sau khi đợt chuyển xong.
