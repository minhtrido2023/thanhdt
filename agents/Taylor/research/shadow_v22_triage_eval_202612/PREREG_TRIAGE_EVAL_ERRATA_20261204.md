# ERRATA (append-only) — PREREG_TRIAGE_EVAL.md

Ngày viết: 2026-12-04. Job: Taylor_20261204_081508 (Bước 1B.2 vòng 2, theo arch-review r1
`mike/agents/Mike/council/prod_strat_8l_v22_20261203/exec/ar_1b2_r1.out.txt`, mục 3–4 và required_change 5).
PREREG_TRIAGE_EVAL.md và prereg_lock.json **không bị sửa một byte**. Mọi đính chính chỉ nằm ở file này.

| SHA-256 | trước khi viết errata | sau khi viết errata |
|---|---|---|
| `PREREG_TRIAGE_EVAL.md` | `1bb5aedfa3da52a1fbc0dbeb28c30e9c1e05844d1efdd3838c8e25c9055c5ae8` | `1bb5aedfa3da52a1fbc0dbeb28c30e9c1e05844d1efdd3838c8e25c9055c5ae8` |
| `prereg_lock.json` | `9eb153372534ef80b57ab203eebc06b42e43ea19b89b371fdc5845e4009a1833` | `9eb153372534ef80b57ab203eebc06b42e43ea19b89b371fdc5845e4009a1833` |

Phạm vi: chỉ §8 (`shadow_stale`) và cột `shadow_stale` / `shadow_asof` của §9.1. Không đổi giả thuyết, metric,
nhóm G, N, luật quyết định hay schema 17 cột (thứ tự cột giữ nguyên `prereg_lock.json` "log_schemas").

## E1 — (a) `P2` và `BOTH` không phát sinh: P2 quá TTL rơi về `MISSING`

Chỗ sai: §8 dòng 167 và §9.1 cột `shadow_stale` liệt kê `NONE` / `P2` / `ITF` / `BOTH` / `MISSING`, ngầm hiểu writer
phân biệt được "P2 stale nhưng ITF tươi".

Thực tế: writer chỉ đọc qua đường duy nhất `bin/pillar2_live/run_shadow_v22.py::read_latest()` (FINAL_PLAN §3, "Đường
đọc duy nhất"). Hàm này trả `None` khi `p2_asof` quá `READ_P2_TTL_DAYS = 35` ngày (`run_shadow_v22.py:1200`), cùng giá
trị trả về với các ca thiếu file, sha lệch meta, schema lệch. Khi P2 quá TTL thì cả khung bị trả `None`, nên writer không
thấy được phần ITF dù ITF còn tươi.

Đính chính:
- Trong `triage_eval_log.csv` thật, `shadow_stale` chỉ nhận `NONE` / `ITF` / `MISSING` / `ABSENT` (E2). **`P2` và `BOTH`
  không bao giờ được ghi.**
- `MISSING` = `read_latest()` trả `None` tại mốc point-in-time của `asof` (thiếu / hỏng / sha lệch / quá TTL P2). Theo §8
  ("cả hai stale"), `MISSING` được coi là stale **cả hai khối**: episode không vào CLEAN, cũng không vào G_Q1/G_OIG/G_RLM.
- Hệ quả đã biết, chấp nhận: ngày P2 quá TTL làm mất luôn nhãn ITF còn tươi, nên G_RLM mất dữ liệu ở những ngày đó.
  Tỷ lệ ngày `MISSING` vẫn phải báo cáo ở mọi checkpoint (§8, luật BỎ 7.1(a)); scorer cộng nó vào tỷ lệ stale của
  **cả** khối P2 lẫn ITF.
- Muốn tách lại P2/ITF thì phải đổi `read_latest()` (Pha 1A, cần arch-review riêng). PREREG này không yêu cầu việc đó.

## E2 — (b) Mã vắng trong shadow: `shadow_stale = ABSENT` (tách khỏi `NONE` và `MISSING`)

Chỗ sai: §8 không định nghĩa trường hợp file shadow đọc được (`read_latest()` khác `None`) nhưng mã ứng viên funnel
**không có dòng** trong shadow (vd mã ngoài universe tính shadow, mã mới niêm yết). Bản 1B.2 r1 ghi các dòng này là
`shadow_stale = NONE` với mọi trường nhãn rỗng. Scorer đọc `NONE` + nhãn rỗng sẽ xếp nhầm episode vào CLEAN, vi phạm
nguyên tắc "Stale ≠ sạch" của §8.

Đính chính:
- Thêm giá trị enum **`ABSENT`**: file shadow hợp lệ tại `asof` nhưng không có dòng cho `ticker`.
- Dòng `ABSENT` ghi `shadow_asof` = `p2_asof` của file đọc được. Mọi trường nhãn (`p2_q_route`, `p2_score`, `itf_arch`,
  `out_of_ig`, `dilution_3y`, `crp`, `insider_warn`) ghi `""`.
- Scorer: `ABSENT` = `UNKNOWN` cho **cả hai khối**, xử lý giống `MISSING` (không vào CLEAN, không vào bất kỳ nhóm G
  nào). Báo cáo riêng số dòng `ABSENT` (khác `MISSING`: `ABSENT` là khoảng trống phủ mã, `MISSING` là sự cố feed).
- `NONE` từ nay chỉ có nghĩa: mã có trong shadow, P2 tươi, ITF `itf_badge_status == "OK"`.

Code ghi log dùng đúng giá trị này: `mike/bin/shadow_v22_view.py::triage_rows` (nhánh `elif r is None` ⇒
`shadow_stale="ABSENT"`), nhánh `feat/1b2-shadow-funnel`. Selfcheck: `shadow_v22_view_selfcheck.py` ca "mã vắng trong
shadow ⇒ ABSENT"; mutant N4 (`ABSENT ⇒ NONE`) bị giết.

## Ghi chú cài đặt §5.1 (không phải đính chính — PREREG đúng, r1 cài sai)

§5.1 yêu cầu `p2_asof ≤ asof` và `itf_asof ≤ asof`. Bản r1 so `p2_asof`/`itf_asof` với giờ chạy thay vì với `asof`.
Bản sửa: writer gọi `read_latest(now = asof 23:59 ICT)` (`shadow_v22_view.pit_view`), để chính guard
`p2a > today or itfa > today` của `read_latest` áp theo `asof`. Nếu shadow mới hơn `asof` (rating trễ so ngày chạy),
writer ghi **0 dòng** và in ra stderr. Nó **không** ghi `MISSING`, vì first-write-wins sẽ khoá các dòng đó và chặn lần
chạy lại đúng point-in-time. PREREG không đổi.
