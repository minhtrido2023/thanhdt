---
kind: incident
date: 2026-11-28
topic: cron-health-ack-masked-recurrence
title: "2026-11-28 — `cron_health_check.py`: ack 22/11 che lỗi TÁI DIỄN (fleet backup FAIL 27+28/11 ICT, kb_nightly 27/11) — báo \"0 cần chú ý\""
owner: Mike
status: "fixed"
updated: 2026-11-28
---
# 2026-11-28 — `cron_health_check.py`: ack 22/11 che lỗi TÁI DIỄN, báo "0 cần chú ý"

status: fixed (mike commit `c078481ae`, weekly ops audit job `Mike_20261127_222246`)

**Phát hiện:** weekly ops audit 28/11. `cron_health_check.py` báo "164 job, 0 cần chú ý", trong khi
`logs/backup.log` có `FAIL fleet commit` ở lượt 26/11 và 27/11 (17:00Z, tức 27/11 và 28/11 ICT;
ruff 2 file + 84 vi phạm hygiene) và `FAIL main backup` ở lượt 24/11. Cả ba nằm dưới ack 22/11
(`match_substr: "FAIL fleet"`, ghi chú "Đã vá 70eeb517d", hạn 12 ngày).

**Nguyên nhân:** `find_job_ack()` khớp ack theo chuỗi con ở mức job, KHÔNG xét ngày. Một ack viết
cho phần lỗi cũ còn sót trong log của sự cố đã sửa che luôn mọi lần lỗi quay lại trong suốt
`expires_days`, kể cả khi nguyên nhân mới khác hẳn. Probe trên crontab thật: 6/13 ack đang che dòng
lỗi có ngày SAU ngày ack: fleet_backup, kb_nightly (production_manifest FAIL 27/11), hit_details,
merge_park, selfcheck_baseline, dri_buy_gate_watch. Lỗi phụ: có nhiều ack khớp thì lấy ack ĐẦU
TIÊN (cũ nhất), nên triage lại cũng không thay được ack cũ.

**Fix (`c078481ae`):** `scan_errors(with_dates=True)` giữ ngày của lần xuất hiện muộn nhất. Dòng
lỗi có ngày > ngày ack thì ack không áp, trạng thái thành ERRORS_FOUND "TÁI DIỄN SAU NGÀY ACK".
Ack cho dòng lặp lại theo thiết kế (phán quyết cổng, báo selfcheck đỏ) khai `"recurring": true`.
`find_job_ack` chọn ack MỚI NHẤT.

**Verify bằng chạy thật:** selfcheck 22/22 PASS. Mutant: chạy cùng selfcheck trên code cũ thì
FAIL ở ca tái diễn. Chạy trên crontab production: 6 ERRORS_FOUND; sau khi triage
(`state/cron_health_ack.json`: 2 ack thêm `recurring`, 2 ack mới cho hit_details/merge_park là dư
âm ngày lễ 24/11 + plan trễ 26/11) còn 2 ERRORS_FOUND, đều là lỗi THẬT đang mở: fleet_backup
(đã escalate `retro-pattern-recurring-fleet-backup-blocked-by-shared-index-gate`, chờ user) và
kb_nightly/production_manifest (đã sửa trong cùng audit, `d4435c412`).

**Bài học:** ack phải gắn với một khoảng thời gian (lỗi tới ngày X), không gắn với một chuỗi ký
tự. "Đã sửa" chỉ đúng cho những lần lỗi xảy ra TRƯỚC lúc sửa.
