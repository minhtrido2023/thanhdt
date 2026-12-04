---
kind: project
owner: Mike
status: open
updated: 2026-11-28
title: "Nhật ký drift spend/model/effort/routing (weekly editorial) — dời nguyên văn khỏi KNOWLEDGE.md §3"
---
# Nhật ký drift spend/model/effort/routing

**Opus-drift check (item 5c, đo lần đầu 2026-08-03, tái đo 08-08/14/21/28):** opus% đi từ 14,3%
(07-17) → đỉnh 79,6% (08-04) → **XU HƯỚNG GIẢM LIÊN TỤC 4 tuần**: 67,8% (08-14) → 62,7% (08-19)
→ 53,2% (08-21) → **29% (08-28, tuần mới nhất — `spend_report.py --days 7` đo trực tiếp, dưới
ngưỡng flag 60% 2 tuần liên tiếp)**. fable% vẫn 0% (không lẫn fable-drift). Nguyên nhân giảm vẫn
suy đoán (không có thay đổi cấu hình ghi nhận) — trùng thời điểm research Taylor giảm khối lượng
(research_h giảm liên tục, xem spend-trend dưới). **Kết luận 08-28: opus-drift đã TỰ ĐIỀU CHỈNH
về mức bình thường, ngừng theo dõi tần suất cao — quay lại đo định kỳ hàng tuần như bình thường,
không cần sample dispatch nào tuần này.**
**Effort-tier mix (item 5d, đo 08-10/14/21/28):** Taylor 88-94% high (08-10) → 69% (08-14) → 71%
(08-21, quay lại ⚠) → **55% high/45% medium (08-28, tuần mới nhất — dưới ngưỡng ⚠ 70% lần thứ 2
kể từ khi bắt đầu đo)**. Cùng chiều giảm với opus-drift ở trên (khả năng cùng nguyên nhân: khối
lượng research Taylor giảm → tỷ trọng job phức tạp/high-effort giảm theo). Không agent nào khác
vượt ngưỡng 5d tuần 08-28. **Không cần sample dispatch tuần này — xu hướng đã về dưới ngưỡng.**
**Routing retrospective (item 5e, đo 08-21/28):** tuần 08-21 flag RETRY-RATE Wags(24%)/
DollarBill(21%)/Winston(27%) + FAIL-RATE Wags(23%); tuần 08-28 **KHÔNG agent nào trong nhóm đó
còn bị flag** (Wags/DollarBill/Winston retry+fail đều 0-12% tuần này) — **không lặp ≥2 tuần liên
tiếp ở CÙNG agent ⇒ không phải drift bền vững, đã tự hết theo luật item 5e**. Tuần 08-28 xuất
hiện flag MỚI, agent KHÁC: Taylor [RETRY-RATE] 19% (10/53 job) — điểm dữ liệu đơn lẻ đầu tiên
cho agent này, chưa đủ 2 tuần để kết luận, theo dõi tiếp tuần sau (08-29 review kế tiếp sẽ tự
đối chiếu — nếu Taylor retry vẫn ≥15% tuần đó thì đề xuất cụ thể sửa MIKE.md §Routing).
**Cập nhật 09-04/09-05 (weekly editorial):** opus% tổng tuần mới nhất = **12%** (`spend_report.py
--days 7`), tiếp tục dưới ngưỡng flag 60% — opus-drift vẫn ở mức bình thường. fable% = 0%. **Effort
5d: Taylor 72% high (n=74) — LẠI vượt ngưỡng ⚠ 70%** (đã dao động 88-94%→69%→71%→55%→72% qua 6 tuần
đo, không phải xu hướng một chiều). Lấy mẫu 8 dispatch high gần nhất (09-04): thiết kế lại kiến
trúc adaptive-exclusion theo yêu cầu trực tiếp user ("effort cao, làm kỹ"), prereg regime-
conditioned dividend gate, nghiên cứu cash-dividend premium mới, mở rộng chuỗi DT5G về 2008, quét
fear-buy hàng tuần — toàn bộ là R&D/thiết kế mới genuinely phức tạp (Q2/Q3), KHÔNG phải việc
thường lệ bị chọn high theo phản xạ. Kết luận: KHÔNG lệch, chỉ là tuần Taylor có nhiều task thiết
kế mới đồng thời — không cần điều chỉnh routing. **5e routing retro 09-04: không agent nào bị
flag** (Taylor retry 11%, dưới ngưỡng 15%; FAIL-RATE mọi agent trong ngưỡng) — flag RETRY-RATE
Taylor 19% từ tuần 08-28 KHÔNG lặp lại, tự hết theo đúng luật "cần ≥2 tuần liên tiếp mới coi là
drift bền vững". **Spend-trend (item 5): ops_h GIẢM liên tục 3 tuần** (8,1h 08-19 → 7,2h 08-26 →
2,0h 09-04, cùng lúc research_h ổn định ~13-20h) — ngược hướng lo ngại của mandate item 5 (tăng
liên tục), không cần đề xuất gì.

**Cập nhật 09-19 (weekly editorial):** opus% tổng tuần mới nhất = **50%** (`spend_report.py
--days 7`) — nhảy +38pp so với 09-04/05 (12%), thoả điều kiện (b) "tăng ≥20 điểm % so với lần đo
trước" dù chưa chạm ngưỡng (a) 60%. fable% vẫn 0%. Lấy mẫu dispatch opus gần nhất (Taylor + Wags):
toàn bộ là code-quality-weekly fixes theo báo cáo 2026-09-13, chuỗi "Việc A-K" user duyệt trực
tiếp 13/09 (dọn NAV/phí/executor/crontab), R&D treasury-buyback feature, và wags-autofix cho
`coord-2026-09-14`/`coord-2026-09-17` — genuinely Q2/Q3 (patch nhiều file theo chỉ đạo cụ thể +
điều tra điều phối), KHÔNG phải phản xạ. **Effort 5d: Taylor 84% high (n=32)** — vẫn dao động
trong biên độ 55-94% đã quan sát 7 tuần qua, cùng nguyên nhân (đợt "Việc A-K" 09-13 + treasury
R&D). **Kết luận: KHÔNG lệch, không cần điều chỉnh routing.** **5e routing retro 09-19: không
agent nào bị flag** (`routing_retrospective.py --days 7`: Taylor fail 3%/retry 9%, Wags fail
0%/retry 14%, đều dưới ngưỡng). **Spend-trend (item 5): ops_h tăng đột biến 1 tuần** (2,4h 08-29 →
2,4h 09-12 → **6,2h 09-19**, +3,8h) nhưng KHÔNG đủ ≥3 tuần liên tục tăng (chỉ 1 điểm dữ liệu mới
nhất nhảy vọt, 2 điểm trước đó phẳng) — theo đúng luật item 5, đây là 1 tuần bất thường, ghi nhận
không đề xuất gì; theo dõi tiếp tuần sau, nếu 09-26 vẫn ≥6h thì mới coi là xu hướng.

**Cập nhật 09-26 (weekly editorial):** opus% tổng tuần mới nhất = **36%** (`spend_report.py --days
7`), tiếp tục xu hướng giảm từ đỉnh 50% (09-19) qua 45,7%(09-24)/34,6%(09-25) — tự điều chỉnh,
KHÔNG phải drift bền vững, dưới ngưỡng flag 60%. fable% vẫn 0%. **Effort 5d: Taylor 72% high
(n=67)** — cùng biên độ dao động 55-94% đã quan sát 8 tuần, exempted theo kết luận đã có (KB §5d,
R&D genuinely phức tạp) — không sample lại. **5e routing retro 09-26: Taylor [RETRY-RATE] 28%
(19/67 job)** — mức cao nhất từng đo (trước đó đỉnh 24% ở Wags 08-21, 19% Taylor 08-28, cả 2 đều
tự hết sau 1 tuần) nhưng đây là **điểm dữ liệu ĐƠN LẺ đầu tiên ở mức này cho Taylor** (tuần trước
09-19 retry chỉ 9%) — theo đúng luật item 5e (cần ≥2 tuần liên tiếp mới kết luận drift), CHƯA đủ
để đề xuất sửa MIKE.md §Routing; theo dõi tuần 10-03, nếu Taylor retry vẫn ≥15% thì escalate cụ
thể. **Spend-trend (item 5): ops_h tiếp tục giảm** (6,2h 09-19 → 1,9h 09-26, xu hướng NGƯỢC lo
ngại của mandate — không cần đề xuất gì; cảnh báo tuần 09-19 "theo dõi nếu ≥6h" đã tự giải quyết).
research_h tăng lên 13,0h (từ 7,1h 09-19) — cùng thời điểm Taylor retry tăng, có thể liên quan
(khối lượng R&D lớn hơn → nhiều job cần retry hơn) nhưng chưa đủ bằng chứng kết luận nhân quả.

**Cập nhật 09-26 — fix drift thật tìm thấy trong review:** `kb/canonical.md` §"Cổ phiếu — quy tắc
nhanh" (L3 core, inject mọi phiên) thiếu **BAF** trong danh sách BANNED vĩnh viễn — đã có ở
`KNOWLEDGE.md` §6 và `kb/context_safety_core.md` từ 2026-08-26 nhưng chưa lan sang canonical.md
(pyramid L3 §8 item (b): fact đã đổi ở nguồn nhưng chưa lan hết các bản sao cùng tầng). Đã vá.

**Cập nhật 10-03 (weekly editorial):** opus% tổng tuần mới nhất = **34%** (`spend_report.py --days
7`), tiếp tục dưới ngưỡng 60%. fable% 0%. Effort 5d: Taylor 71% high (n=139) — cùng biên độ dao
động 55-94% đã quan sát 9 tuần, exempted (R&D genuinely phức tạp). **5e routing retro: Taylor
[RETRY-RATE] 32% (44/139), SAU 28% tuần 09-26 — lần đầu ≥15% HAI tuần liên tiếp cùng agent.**
Lấy mẫu 12 job `attempt≥2`: hầu hết là `status=done` — tiếp nối CHỦ Ý nhiều-vòng ("HẬU KIỂM BẮT
BUỘC sau merge", "VÒNG 4 (cuối)", "FOLLOW-UP việc C", "Việc lớn chia 2 phần") chứ KHÔNG phải lỗi
cần retry. Đây là cùng hiện tượng với Pattern 2 của retro 2026-10-02 (chi phí review đa vòng,
lag-exit 6 vòng/ATC UPCOM 4 vòng) — `routing_retrospective.py` định nghĩa "retry" = mọi job
`attempt≥2` bất kể lý do, nên số 32% lẫn cả continuation hợp lệ với retry-do-lỗi thật. **Kết
luận: KHÔNG đề xuất rule MIKE.md §Routing mới** (rule đã tồn tại từ đúng hôm nay — skill
`dispatch-routing` round-3 circuit-breaker, ship 2026-10-02, chính là cơ chế trị đúng chi phí đa
vòng này). Theo dõi tuần 10-10 xem số vòng polish có giảm sau khi skill được dùng đều, không cần
sửa gì thêm tuần này. Spend-trend: ops_h tiếp tục ~1,0h (10-03), không có dấu hiệu tăng liên tục.

**Cập nhật 10-10 (weekly editorial):** opus% tổng tuần mới nhất = **46%** (`spend_report.py
--days 7`), +12pp so với 34% (10-03) — dưới NGƯỠNG cả (a) 60% VÀ (b) tăng ≥20pp, không flag.
fable% vẫn 0%. **Effort 5d: Taylor 67% high (n=46)** — LẦN ĐẦU dưới ngưỡng ⚠ 70% sau 2 tuần liền
≥70% (72% 09-26, 71% 10-03) — cùng biên độ dao động 55-94% đã quan sát 10 tuần, không cần sample.
**5e routing retro: Taylor [RETRY-RATE] 28% (13/46)** — TUẦN THỨ 3 LIÊN TIẾP ≥15% (28% 09-26 →
32% 10-03 → 28% 10-10), dù skill `dispatch-routing` round-3 circuit-breaker đã ship 2026-10-02.
Field `retry_causes` (thêm 10-08) mới có dữ liệu 4 ngày, phần lớn job cũ vẫn `khong_ro` (12/16) —
**chưa đủ bằng chứng phân loại retry-do-lỗi vs continuation hợp lệ cho riêng tuần này**, nhưng xu
hướng 3 tuần liên tục đáng theo dõi SÁT hơn: dùng `retry_causes` (đã có từ 10-08, đủ dữ liệu sau
~1 tuần nữa) để phân loại dứt điểm ở review 10-17 — nếu vẫn ≥15% VÀ phần lớn `khac`/không phải
continuation chủ ý thì mới đề xuất sửa MIKE.md §Routing. KHÔNG tự sửa routing tuần này (thiếu
bằng chứng phân loại). Không agent khác bị flag FAIL-RATE. **Spend-trend (item 5):** ops_h 3 điểm
7-ngày gần nhất (09-26/10-03/10-10) = 1,9h → 3,2h → 3,3h — tăng nhẹ nhưng research_h cùng kỳ
13,0h → 35,0h → 20,2h lớn hơn nhiều bậc; tỷ trọng ops/research KHÔNG tăng liên tục (15%→9%→16%,
dao động không đơn điệu) ⇒ **không đủ điều kiện "tăng liên tục ≥3 tuần" của item 5, không đề xuất
gì.**


**2026-12-05:** opus 25% (32/126 cột model), fable 0, không effort drift (high ≤16%), retry 5%. ops_h tuần 2,3→3,7→3,9 (11/21→12/05), research_h 13,6→23,9→9,7: mới 2 nhịp tăng, chưa đủ 3. Chuỗi 7 ngày đắt nhất $76 (resume sau usage-limit). Routing retrospective: không anomaly.
