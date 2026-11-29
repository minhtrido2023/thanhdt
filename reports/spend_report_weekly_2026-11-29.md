# Tổng kết sử dụng tuần qua (2026-11-29)

Báo cáo cho CEO — quản lý chi phí token/compute của đội. Số liệu được lấy từ `bus/jobs/*.json` và `git log` trong 7 ngày gần nhất; biểu đồ và so sánh tuần trước được tạo tự động.

## Tóm tắt

| Chỉ số | Giá trị |
|---|---|
| Số job headless dispatch | 198 |
| Compute ước tính | 29.4h |
| Log KB | 448 |
| Offload provider khác Claude | 0 job (0%) |
| Retry / compute thêm | 12 attempt |
| Commits | 552 |

## So sánh với tuần trước

| Chỉ số | Tuần này | Tuần trước (2026-11-22) | Thay đổi | % |
|---|---|---|---|---|
| Số job | 198 | 135 | +63 | +47% |
| Compute h | 29.4 | 14.3 | +15.1 | +105% |
| Log KB | 448 | 320 | +128 | +40% |
| Commits | 552 | 328 | +224 | +68% |
| Claude haiku | 0 | 0 | +0 | N/A |
| Claude sonnet | 29 | 19 | +10 | +53% |
| Claude opus | 98 | 42 | +56 | +133% |
| Claude fable | 3 | 2 | +1 | +50% |
| Claude default | 68 | 69 | -1 | -1% |

## Phân bổ compute / job theo nhóm

![Compute hours by category](charts/spend_report_weekly_2026-11-29_hours.png)

![Jobs by category](charts/spend_report_weekly_2026-11-29_jobs.png)

## Chi tiết theo nhóm

| Nhóm | Jobs | Compute h | Log KB | Model mix |
|---|---|---|---|---|
| Research | 128 | 24.5 | 354 | default=12%, fable=2%, opus=64%, sonnet=21% |
| Production | 10 | 0.1 | 12 | default=100% |
| Ops | 42 | 4.1 | 61 | default=60%, opus=36%, sonnet=5% |
| Other | 18 | 0.6 | 21 | default=94%, opus=6% |

## Model / provider mix

![Model/provider mix](charts/spend_report_weekly_2026-11-29_models.png)

## Commits by type

![Commits by type](charts/spend_report_weekly_2026-11-29_commits.png)

## Chi phí theo tầng model / effort

| Model (default≡sonnet) | Effort | Job | Chi phí | % | TB/job | Chạy lại |
|---|---|---|---|---|---|---|
| opus | medium | 91 | $405.4 | 77% | $4.45 | 7/91 |
| sonnet | medium | 95 | $72.1 | 14% | $0.76 | 4/95 |
| fable | high | 2 | $24.5 | 5% | $12.26 | 0/2 |
| opus | high | 7 | $19.6 | 4% | $2.80 | 1/7 |
| fable | medium | 1 | $6.8 | 1% | $6.79 | 0/1 |
| sonnet | high | 2 | $0.7 | 0% | $0.34 | 0/2 |

Opus chiếm **80%** chi phí. Luật 2026-10-18: Opus chỉ cho phản biện / chạm tiền-cổng an toàn / thiết kế mới / lỗi chưa rõ nguyên nhân; việc còn lại Sonnet.

## Token / retry watch

- Cache hit: **96%** của prompt tokens (1,638,014,714 read / 1,703,234,953 total).
- Retry / duplicate compute: **12 job** chạy attempt >1, **12 attempt** thêm; 23 job có prompt resume/re-dispatch.
- Toàn cảnh `~/.claude/projects` (5 nhóm, ~$**813.9** / **1,714.4M tok**): Headless/agents $494.9 (61%, 902.1M), Mike human $57.3 (7%, 182.1M), Mike wakeup $104.9 (13%, 346.3M), Isolated reviewers $3.1 (0%, 2.7M), Subagents $153.8 (19%, 281.2M).
- Subagents (USD ước tính): Mike/opus: $122.7, Mike/fable: $12.6, Taylor/sonnet: $8.9, Taylor/opus: $6.4, Wags/opus: $1.9.

## Cảnh báo effort / model / retry

- Không có cảnh báo nào vượt ngưỡng effort, fable hoặc retry.

## Nhận xét của quản lý

Với góc nhìn quản lý chi phí, tôi đánh giá tuần này như sau:

- **Mức sử dụng**: tổng compute ước tính là **29.4h** trên 198 job, offload provider khác Claude chiếm 0% job.
- **So với tuần trước**: job tăng 63 và compute tăng 15.1h. Cần theo dõi nếu compute tăng nhanh hơn số job.
- **Tiến bộ**: pipeline đo lường đã tách provider offload khỏi quota Claude, báo cáo tuần đã tự động so sánh WoW và có biểu đồ. Việc này giúp CEO nhìn xu hướng thay vì chỉ đọc bảng số.
- **Bất thường**: chưa phát hiện bất thường lớn ngoài biến động thường theo khối lượng công việc.
- **Đề xuất**: giữ mặc định `effort=medium` cho việc audit/fix thường; chỉ dùng `effort=high` hoặc model cao hơn cho việc thực sự phức tạp. Tuần sau script sẽ tự so tiếp với tuần này để phát hiện drift sớm.

---
Báo cáo tự động bởi `bin/spend_report_weekly.py`. Nếu email miss, kiểm tra `state/spend_report_emailed.json` và `logs/spend_report_weekly.log`.
