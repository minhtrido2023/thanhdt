---
kind: incident
date: 2026-12-05
topic: cron-health-relative-log-cd-after-guard
title: "2026-12-05 — cron_health_check resolve log tương đối sai gốc khi `cd` đứng sau guard (LOG_MISSING trỏ /home/trido/mike/logs)"
owner: Mike
status: "fixed"
updated: 2026-12-05
---
# cron_health_check: `cd` sau guard bị bỏ qua

status: fixed (weekly ops audit job `Mike_20261204_222225`).

**Triệu chứng.** LOG_MISSING cho 2 one-shot `lag_dd_zone_review_20261215/refresh.py` báo đường dẫn
`/home/trido/mike/logs/lag_dd_zone_refresh_20261215.log` — thư mục không tồn tại.

**Root cause.** Dòng cron dạng `[ "$(date -u +%Y)" = 2026 ] && cd /home/trido/thanhdt/WorkingClaude && ... >> mike/logs/x.log`.
`bin/cron_health_check.py` tìm `cd` bằng `re.match(r"^\s*cd ...")` (neo đầu dòng) ⇒ không thấy ⇒ resolve
theo `$HOME`. Bản thân cron ĐÚNG (shell resolve theo `cd`), chỉ bộ kiểm sai ⇒ sau 15/12 job này sẽ
mãi là LOG_MISSING giả và lỗi thật trong log của nó sẽ KHÔNG được quét (điểm mù, cùng lớp sự cố 2026-11-14).

**Fix.** Lấy `cd` CUỐI ở ranh giới lệnh (`^`, `&&`, `;`, `||`). Verify chạy thật: output trước/sau chỉ
khác đúng 2 dòng đường dẫn (nay `/home/trido/thanhdt/WorkingClaude/mike/logs/...`); `cron_health_check_selfcheck.py` rc=0.
LOG_MISSING còn lại là HỢP LỆ (job chưa tới lần chạy đầu 15/12, 20/12).
