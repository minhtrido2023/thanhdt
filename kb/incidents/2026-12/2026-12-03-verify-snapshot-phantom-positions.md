---
kind: incident
date: 2026-12-03
topic: verify-snapshot-phantom-positions
title: "2026-12-03 — verify_account_snapshot.py sinh vị thế ma SCL/DRI (bỏ sót lệnh tay order_history)"
owner: Mike
status: "fixed"
updated: 2026-12-04
---
# 2026-12-03 — `verify_account_snapshot.py` sinh vị thế ma (SCL, DRI)

**Phát hiện:** Hội đồng `prod_strat_8l_v22_20261203` (đối chiếu `verified_snapshot_*_2026-12-03.json` với `dnse_raw_2026-12-03.jsonl`).
**Xử lý:** Mike, 2026-12-04 — Bước 0.1 FINAL_PLAN (nhánh `fix/snapshot-order-history-20261204`).
**Ảnh hưởng tiền thật:** KHÔNG. `active_nav_*.json` và NAV báo cáo đọc thẳng broker; sizing không dùng snapshot.

## Triệu chứng
Snapshot 03/12: SpaceX còn `SCL 800` (broker 0), `DRI 4.500` (broker 3.300); ZaloPay `SCL 500`, `DRI 2.900` (broker 0 / 2.300). MTM SpaceX 401,25M so với broker 368,92M.

## Nguyên nhân gốc (3 lỗi chồng nhau)
1. `dnse_fill_events()` chỉ đọc kind `orders`/`place_order` (lệnh bot), bỏ qua `order_history` — nơi DUY NHẤT ghi lệnh user đặt TAY trên app:
   - `dnse_raw_2026-10-21.jsonl`: DRI bán 1.200 (SpaceX) / 600 (ZaloPay) @15.400.
   - `dnse_raw_2026-10-29.jsonl`: SCL bán 800 / 500 @29.600.
   `order_history` để `accountNo` ở cấp payload (lệnh con `accountNo=None`), id dạng `YYYYMMDD_<id>` trùng lệnh bot.
2. `--dates` do caller lấy từ journal bot (`trading_dates_with_fills`) ⇒ ngày CHỈ có lệnh tay (21/10) bị bỏ hẳn.
3. Không có bất biến "KL sổ dựng lại == KL broker". `dnse_raw` (orders) và journal cùng thiếu lệnh tay nên khớp nhau ⇒ snapshot 21/10→30/11 `verified=True` mà vẫn sai. Từ 01/12 snapshot đã `verified=False`, nhưng là vì MBB (khai báo lệch hết hạn 30/11), KHÔNG phải vì SCL/DRI.

## Sửa
- `_norm_order_id`, `dnse_fill_events_tagged`: đọc `order_history` (tag account cấp bản ghi/payload phải khớp, lọc `transDate` đúng ngày file), chuẩn hoá id, giữ bản ghi `fillQuantity` lớn nhất (hoà ⇒ bản sau). `dnse_fill_events` giữ chữ ký cũ.
- `external_fill_dates`: main() tự bổ sung ngày có lệnh tay.
- Lệnh chỉ có ở `order_history` và không có trong journal ⇒ cộng vào cả 2 nguồn + `INFO`.
- `broker_qty_invariant()` (hàm thuần), chạy trên MỌI mã sổ còn giữ TRƯỚC khi lọc giá BQ: lệch KL broker ≥1cp ⇒ `WARN qty mismatch vs broker` ⇒ `verified=False`; thiếu bản ghi positions ngày asof mà sổ có vị thế ⇒ WARN qty; lệch khớp `known_position_discrepancies.json` còn hạn (cùng dung sai 1cp) ⇒ INFO.
- Lệch candidate legacy-reopen GIỮ tiền tố cũ `WARN reconstructed…` (KHÔNG làm verified=False): mã đó bị loại khỏi P&L, không hiện trong positions, đã làm `pnl_coverage_complete=False`. Thử đổi sang `WARN qty` (r1) ⇒ replay cho 45 ngày ZaloPay verified=False giả vì lô lẻ VPB legacy — đã hoàn nguyên (r3).
- Ts lệnh tay (UTC `Z`) đổi sang ICT naive trước khi trộn vào journal; bản ghi `order_history` thiếu/mâu thuẫn tag ⇒ `WARN:` (không im lặng).
- Quyền mua đã khai trong `rights_subscription` ⇒ dòng journal tay cũ `<MÃ>-RIGHTS-*` cùng KL bị bỏ khỏi journal (INFO), không đếm 2 lần.
- `legacy_majority_guard` nhận danh sách ngày ĐÃ bổ sung.
- Selfcheck mới `bin/verify_account_snapshot_broker_qty_reconcile_selfcheck.py`: 47 assertion; mutation M1–M13 (r1–r3) đều bị bắt; dọn tmpdir.
- `reconcile_equity.py` dùng chung `dnse_fill_events` ⇒ lãi/lỗ đã thực hiện nay TÍNH lệnh bán tay DRI 21/10, SCL 29/10 (trước đây thiếu).
- Sửa comment sai ở `bin/report_v2/data_sources.py` (id hai kind CÙNG lệnh, khác dạng).

## Kiểm kê báo cáo (bảng đầy đủ: `agents/Mike/council/prod_strat_8l_v22_20261203/exec/snapshot_inventory_20261204.txt`)
- Snapshot sai từ **21/10** (DRI) và **29/10** (SCL) tới 03/12, cả 2 TK. Lệch MTM SpaceX −17…−42M; lệch lãi/lỗ chưa thực hiện tối đa +7,49M (0,80% NAV) ngày 03/12.
- **Báo cáo SpaceX đã phát hành (ngày/tuần/tháng): KHÔNG có vị thế ma, KHÔNG sai giá vốn/lãi-lỗ.** Lý do:
  - bảng vị thế lấy KL từ broker (vd DRI 1.250 ngày 30/10, không có SCL);
  - NAV/lãi-lỗ đầu tư lấy từ broker;
  - thiếu lệnh BÁN không đổi giá vốn bình quân. Giá vốn mọi mã trùng khớp tới 30/11.
- Chỉ DRI từ 02/12 lệch giá vốn (12.879 vs đúng 12.739, −1,1%) do lô ma trộn vào lô mua mới — chưa vào báo cáo SpaceX nào.
- ⇒ Theo ngưỡng Q6 (FINAL_PLAN §9.1): **phương án (A)** — chỉ chuẩn hoá kỳ tới, không phát hành lại.

## Replay 01/09→03/12 (code cuối + ack gia hạn `exec/apply_on_merge/known_position_discrepancies.json`, WC_ROOT đặt đúng)
- SpaceX: verified=True **79/82** ngày (bản cũ 62/82). 3 ngày False: VIB 09/09, VPB 23/09, TPB 01/10 — broker đổi KL trước ex-date corp-action (WARN đúng luật KB "cổ tức CP/tách vẫn chặn").
- ZaloPay: verified=True **82/82** (bản cũ 71/82).
- Artifact: `agents/Mike/council/prod_strat_8l_v22_20261203/exec/verified_replay_0901_1203.txt`.

## MBB — xử lý (user xác nhận 04/12/2026, cấm hỏi lại)
- Sự thật: quyền mua 10:1 @10.000đ (event BQ `69e6c30a9a7ad2360023b0bd`), SpaceX 110cp / ZaloPay 20cp, broker ghi vào openQuantity NGAY 28/08 (positions 1565→1675 / 632→652) — khai báo cũ "broker chưa ghi có" là sai. Lô CHƯA bán được (tradeQuantity 65/32 vs open 175/52 ngày 03/12).
- Áp KHI MERGE (sau khi user duyệt diff): gia hạn `data/known_position_discrepancies.json` (MBB, cả 2 TK) tới 2027-01-31 với lý do đúng (bản áp: `exec/apply_on_merge/known_position_discrepancies.json`) ⇒ ngày 03/12 cả 2 TK `verified=True`. Chỉ `verify_account_snapshot` đọc file này. Theo dõi tiếp: `mbb_rights_tradeable_watch.py:64` vẫn nhắc hạn 30/11 và chỉ nhắc 1 lần — cần cập nhật theo hạn mới (việc riêng).
- HOÃN (việc riêng): chuyển MBB sang `rights_subscription`. Đã thử: verify đúng (verified=True) nhưng arch-review r3 tái hiện `park_holdings` đếm trùng (sổ 285/72 vs broker 175/52 ⇒ MBB unverified ⇒ chặn sizing PARK) vì dòng journal tay `MBB-RIGHTS-*` vẫn được cộng. Cần helper khử trùng journal-rights dùng chung (park_holdings._fill_deltas, daily_nav_snapshot.net_fills_between, exdate_frame.net_fills_journal_and_broker, verify) + selfcheck park_holdings trước. `listing_date` phải khai khi tradeQuantity == openQuantity (theo dõi bởi `mbb_rights_tradeable_watch.py`, user duyệt A1 19/11). Bản ghi nháp: `exec/deferred/rights_subscriptions_MBB.json`.

## Giới hạn còn lại — ĐỌC TRƯỚC KHI TIN `verified`
- Trước bản vá, `order_history` chỉ được ghi khi chạy `bin/manual_actions.py ... --verify` (cả lịch sử 4 bản ghi). **User duyệt 04/12/2026 cron thu cuối ngày:** `bin/collect_order_history.py` (tái dùng `manual_actions._dnse_fetch` đọc hết trang + `_archive_raw`, idempotent theo (id, fillQuantity)), 18:50 ICT T2–T6 qua `for_each_live_account.sh` — trước EOD 19:10; mặc định chạy bù 5 phiên T2–T6 gần nhất (ca host tắt 01/12); lỗi ⇒ dòng `❌` (cron_health_check bắt) + rc=2; bất biến KL broker vẫn là chốt chặn.
- Quét ngược 01/07→03/12 (đọc-only, thư mục tạm): KHÔNG có lệnh tay nào khác bị sót. (Ca ZaloPay VHC 10/07 lệnh 502431 từng tưởng là lệnh tay — thực ra là lệnh ATC của bot, journal có, đã nằm trong seed `missing_fills_broker_confirmed` của reconcile_equity ⇒ KHÔNG nối, nối vào sẽ đếm 2 lần.)
- Lần khớp ATC bot bị poll `orders` hụt (như VHC 10/07) nay sẽ được `order_history` lấp ⇒ raw đúng; nếu journal cũng hụt sẽ ra WARN raw↔journal — chưa có quy trình sửa journal (ghi nhận, xử khi gặp).
- Không consumer nào dừng theo `verified`/rc: `daily_nav_snapshot` coi là tham khảo, `eod_trading_report.sh:430` thay rc bằng câu chung. Cảnh báo mới chỉ có giá trị khi `verified` trở lại True (xem MBB).

## Việc còn mở (không thuộc bản vá này)
1. Chuyển MBB sang `rights_subscription` (xem mục MBB — hoãn).
2. Báo cáo ngày ZaloPay ghi "DRI 78 phiên từ 2026-08-11": bộ đếm thời gian giữ không reset sau khi bán hết 03/11 rồi mua lại 02/12 ⇒ nhắc "chờ ý kiến PM về exit" sai.

## Lưu ý tái lập
Chạy `verify_account_snapshot.py` từ worktree PHẢI đặt `WC_ROOT=/home/trido/thanhdt/WorkingClaude`, nếu không corp-action bị mất im lặng (ZaloPay MBB ra 2 thay vì 32).

## Bài học
Hai nguồn "độc lập" cùng mù một lớp sự kiện (lệnh tay) thì khớp nhau vẫn sai. Đối chiếu phải có một neo thật sự độc lập (KL broker) — giống bài học custom30V double-count 27/09.
