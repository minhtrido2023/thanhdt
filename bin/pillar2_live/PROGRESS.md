# pillar2_live — PROGRESS (Bước 1A.2, FINAL_PLAN council prod_strat_8l_v22)

Job gốc: `Taylor_20261204_041241` · nhánh `feat/pillar2-live-1a2` · worktree `/home/trido/thanhdt/WorkingClaude/wt-pillar2-live-1a2`
Timebox: 10 ngày làm việc từ 04/12/2026 → **hạn 17/12/2026** (quá hạn chưa parity <1e-12 ⇒ DỪNG, báo cáo).
Cổng: arch-reviewer (bắt buộc) + audit worktree + diff user. KHÔNG cron, KHÔNG merge.

## Thiết kế (chốt M1)
- **Port verbatim theo closure AST** của `export_shadow_v21.main()` — `tools/closure.py` liệt kê, `tools/gen_port.py`
  sinh thân hàm, giữ nguyên byte + chú thích `[src file:dòng]` + sha256 nguồn ở đầu khối.
  - `itf_compute.py` ← p1_itf_features (18 khối). Ngoại lệ verbatim duy nhất: đường `VNINDEX.csv` → biến `VNINDEX_CSV`.
  - `features_p2.py` ← p2_build_panel_v2 (20 khối). `WC` đổi lúc chạy qua `set_root()`.
  - `score_v2c3.py` ← p4_scorecards_v2 (20 khối, gồm cả C1..C5 nội bộ; `potential_score` = C3, KHÔNG phụ thuộc ITF).
  - `run_shadow_v22.py` ← p6 (2 hàm, dán verbatim) + thân `export_shadow_v21.main()` bước 1-5 (bỏ `assign_operational_label_v21`
    = bỏ `recommended_strategy`) + logic r3 (quartile route-IG, insider_sell_warning, risk_flags_summary).
- Lib prod import chỉ-đọc: `rating_8l_history` (eff_date_of, release_date_untrusted), `capital_raise_lib`, `oshares_live`
  (offline `_cache`, không gọi BQ). sha256 của chúng ghi vào `.meta.json` (`code_sha256`) — lib đổi ⇒ parity phải chạy lại.
- Nguồn thô (BQ, research pull p0) đọc từ `--raw-dir` (mặc định `data/pillar2_live/raw/`): `ca_snapshot_v2`, `foreign_flow_v2`,
  `prop_flow_v2`, `insider_v2`, `panel_p2_v2` (chỉ cột ticker/ym/time/N_pit làm mốc 36 tháng cho dil_osh_3y).
- **2 tần suất**: `--daily` luôn tính đủ frame (38s), khối P2 (`P2_COLS`) lấy từ `state/p2_cache.parquet` trừ khi
  (a) chưa có cache, (b) cache ≥7 ngày, (c) max(Release_Date ≤ asof) đổi (BCTC mới), (d) `--p2-refresh force`.
  ITF/insider/in_universe luôn tươi. meta tách `p2_asof` (TTL 35d) và `itf_asof` + `itf_l2_max_date[_by_src]` (TTL 5d).
- **Guard stale L2**: max(time) THỰC từng nguồn (ff, pf) ≤ asof; đếm PHIÊN (ngày có VNINDEX) trong (max, asof];
  nguồn trễ hơn quyết định; > 5 phiên ⇒ `itf_l2_stale=True`, `L2_STALE` trong risk_flags, `itf_badge_status=HIDDEN_L2_STALE`,
  `itf_archetype_display=""`. `ITF_ARCHETYPE` thô giữ để parity — **consumer phải đọc `itf_archetype_display`**.
  Cột `itf_l2_stale_days` (lịch, semantic cũ) giữ nguyên cho parity.
- `read_latest()` cho consumer Pha 1B: sha CSV khớp meta, p2 ≤35d, itf ≤5d (quá ⇒ ẩn ITF/insider), ngược lại None (no-op).
- Bank AQ: chỉ `fiinprox` (choices CLI chỉ có 1 giá trị). Mở `bank_aq_quarterly_2026Q3.csv` = việc sau khi Mike báo CONFIRMED.
- Ghi: atomic (`mkstemp` cùng thư mục + fsync + `os.replace`); `guard_out_path` từ chối 3 thư mục khoá hash.

## Fixture đóng băng
`/home/trido/thanhdt/WorkingClaude/data/pillar2_live/fixtures/fx_20261204/` (1,8G, read-only, `MANIFEST.sha256` 32 file):
bq_cache {ticker/*, ticker_1m, ticker_financial, risk_rating, universe_pit/2026} + data CSV/JSON + mike/data 2 CSV + raw/ 5 parquet.
Pipeline CŨ chạy trên fixture qua `tools/old_harness/build_old_harness.sh <FX> /tmp/...` (bản sao + sed WC, 0 ghi thư mục khoá).
Ghi nhận: old-on-fixture asof 2026-12-01 vs CSV tĩnh 12-01 (`pillar2_v22_descriptive_shadow_current.csv`): quartile/ITF/insider/
rating/route 0 lệch, nhưng 5 mã lệch score (max 8,70) ⇒ bq_cache đã restate sau 01/12 ⇒ parity chuẩn = cũ vs mới trên CÙNG fixture (A20).

## Mốc
- [x] **M1** (04/12) thiết kế + fixture + port P2 — parity PASS (xem dưới).
- [x] **M2** (04/12) ITF 5-axis + insider + guard stale + `pull_raw.py` — xem "Kết quả M2/M3".
- [x] **M3** (04/12) `--daily`/`--lock-cohort` + `selfcheck_parity.py full` ALL_PASS + 3-TZ + freshness.
- [x] **R2** (04/12) sửa arch-review R1 mục 1–6, 8, 9 — selfcheck ALL_PASS (xem "Vòng 2").
- [x] **R3** (04/12) sửa arch-review R2 (NEEDS_CHANGES) mục 1–6 + lỗi tự rà L7–L11 — xem "Vòng 3 — sửa". Chờ arch-reviewer vòng 3.

## Kết quả parity M1 (04/12, đo trong phiên)
`selfcheck_parity.py compare /tmp/p2live_work/new/frame_1201.csv <old r3 csv>` → PASS, PASS_ALL_COLS:
rows 1280/1280, 0 ticker lệch, 108/108 cột cũ có mặt và trùng (num |Δ|<1e-12, obj 0 lệch); max|Δpotential_score| = 3,55e-15;
key mismatch p2_quartile_route_ig/ITF_ARCHETYPE/insider_sell_warning = 0/0/0; 0 token chiến lược.
3 thư mục khoá: sha256 65 file không đổi; 6 file prod: OK; fixture MANIFEST OK.

## Kết quả M2/M3 (04/12, đo trong phiên)
- `pull_raw.py --bootstrap-ref-panel` (SELECT-only, ghi atomic qua staging) → `data/pillar2_live/raw/`: foreign_flow 3.187.218 dòng
  & prop_flow 160.062 dòng **byte-identical** bản pull nghiên cứu 12-02 (sha 9f4592f7…, d5585bea…) — port p0 đúng; max(time) cả hai
  = 2026-11-20 (registry: TRAP, nạp một lượt). CA/insider khác bản 12-02 (vintage mới, đúng kỳ vọng). Slim panel 157.939 dòng, ym ≤ 2026-12.
- `selfcheck_parity.py full --work /tmp/pillar2_live_selfcheck` → **ALL_PASS** (log `/tmp/p2live_work/selfcheck_full2.json`):
  (i) parity cũ↔mới @12-01: 108/108 cột, max|Δscore| 3,55e-15, key mismatch 0/0/0, 0 token;
  (iv) 3-TZ (inherit/unset/NY/ICT) cùng sha256 26d4b957…;
  (ii) guard: @11-25 (2 phiên) badge hiện, 0 L2_STALE; prop_flow cắt 11-10 ⇒ toàn bộ HIDDEN_L2_STALE; @12-01 (6 phiên) ẩn;
  (iii) flow cắt về 2018-12-31 ⇒ potential_score/quartile/c1..c5/engine_label 0 lệch (P2 độc lập L2);
  (v) daily: @11-27 no_cache→refresh, chạy lại cache_hit byte-identical; @12-01 cache_hit: p2_asof 11-27 giữ nguyên, ITF/insider
      trùng frame 12-01; force @12-01 byte-identical frame emit (đường parity);
  (vi) lock-cohort dry-run: cohort parquet trùng 100% cohort_2026-12 cũ; lần 2 bị từ chối (immutable); ledger sha khớp;
      baselines trùng 100% trên 801 mã giao, +444 mã ngoài panel cũ (cũ NaN; panel cũ còn có time 12-02 > asof 12-01);
  (vii) 65 file khoá + 6 prod không đổi; fixture MANIFEST OK trước/sau.
- Freshness live (`--daily` → /tmp/p2live_work/live_fresh): asof = 2026-12-01 dù `ticker` có 12-03, vì `ticker_1m` (BQ) max = 12-01
  (cache sync 03/12 23:49 OK ⇒ upstream) — quy tắc asof = min(ticker_1m, ticker) giữ y hệt v21. ⇒ báo Winston.
  read_latest() trả 1280 dòng; quartile/insider (HSL,KOS,PNJ,PVP,SBT,TNH) = bản tĩnh 12-01. ITF L2 stale 6 phiên ⇒ badge ẩn.

## Giới hạn / ghi chú cho arch-reviewer
- `dil_osh_3y` dùng mốc N_pit 36 tháng từ panel nghiên cứu đóng băng (ym ≤ 2026-12) ⇒ hợp lệ tới asof ym 2029-12.
- Lib prod import (`oshares_live`, `capital_raise_lib`, `rating_8l_history`) đổi ⇒ phải chạy lại `selfcheck_parity.py full`.
- `BANK_AQ_STALE_2026Q2` hardcode `time > 2026-08-14` (verbatim p4) — đổi nguồn AQ (2.1a) cần sửa cùng lúc.
- Lock-cohort ghi `ITF_ARCHETYPE` thô (y như r3) kể cả khi L2 stale; cột display chỉ ở latest.
- Daily tốn ~38s CPU, đọc full ticker/*.parquet; pull_raw kéo full flow (~180MB) mỗi lần — tối ưu incremental để sau.

## Vòng 2 — sửa arch-review R1 NEEDS_CHANGES (job Taylor_20261204_051344, 04/12)
Verdict gốc: `ARCH_REVIEW_R1.json.txt`. Sửa mục 1–6, 8, 9 trong 1 lượt (mục 7 hygiene .gitignore repo ngoài: NGOÀI phạm vi dispatch).
1. **Cờ sự kiện ra khỏi cache** — `DAILY_EVENT_COLS` (CRP+detail, forensic_excl_pit, dil_unknown_flag/cnt, RE_LIQ_GATE_FAIL(+cov),
   Close/pe/pb/tv, bank_aq_stale + BANK_AQ_STALE_2026Q2) luôn lấy từ frame trong ngày; `P2_COLS = P2_COLS_ALL − DAILY_EVENT_COLS`.
2. **read_latest** — try toàn hàm ⇒ None; asof rỗng/NaT/sai/tương lai/p2>itf ⇒ None; TTL hằng số consumer (`READ_P2_TTL_DAYS=35`,
   `READ_ITF_TTL_DAYS=5`, bỏ qua meta); rows/cột bắt buộc lệch ⇒ None; projection bỏ `ITF_ARCHETYPE`, `itf_l2_stale_days`,
   `itf_l2_max_date`. Quá TTL ITF ⇒ che display + insider + bỏ INSIDER_SELL_WARNING (+ITF_TTL_STALE); L2 stale (meta hoặc cột,
   thiếu khoá = stale) ⇒ che display; raw insider stale (thiếu khoá = stale) ⇒ che insider (+RAW_STALE_INSIDER).
   **Lệch có chủ ý so với chữ R1**: `itf_l2_stale` KHÔNG che insider_sell_warning — insider đến từ insider_transaction (không phải
   L2 flow); độ tươi của nó do raw guard (mục 5) lo. Che theo L2 sẽ tắt vĩnh viễn cảnh báo insider vì L2 (TRAP) đứng từ 11-20.
3. **Guard L2** — `l2_guard()` hàm thuần: ngày hiệu lực = ngày mới nhất có n_ticker ≥ 50% median 20 ngày trước (nạp thiếu ⇒ lùi);
   đếm PHIÊN trên lịch độc lập `session_calendar` = thứ 2–6 trừ `trading_bot.vn_market.is_holiday` ∪ ngày có giao dịch; nguồn trễ
   nhất quyết định. **2026-11-24 = ngày nghỉ lễ khai báo** (vn_market: Ngày Văn hoá VN, NQ 28/2026/QH16) chứ không phải ngày thiếu
   dữ liệu ⇒ đếm cũ không hụt; VNINDEX.csv dừng 2026-05-26 nên không dùng làm lịch. `calendar_gaps` cảnh báo phiên thiếu trong
   bq_cache/ticker (45 ngày). Cột/meta mới `itf_l2_guard_date/src`, `itf_l2_stale_sessions`; `itf_l2_max_date`/`itf_l2_stale_days`
   = DEPRECATED (meta `deprecated_cols`). Wording FINAL_PLAN 1B (file council, không thuộc Taylor) cần Mike sửa: consumer đọc
   `itf_archetype_display` qua `read_latest()`.
4. **Invalidation P2** — `decide_p2_cache`: force → no_cache → meta hỏng → sha cache lệch → asof lùi → tuổi ≥7 → fingerprint
   (`fin_known_sha256` = tập (ticker,time,known≤asof) — bắt dòng RD NULL; `code_sha256`; sha `P2_INPUT_FILES` + bank AQ).
   `ca_snapshot` cố ý KHÔNG vào fingerprint (nạp hằng ngày ⇒ cache vô nghĩa; dil_ca_3y theo nhịp weekly). Restatement giá trị cùng
   (ticker,time,known) KHÔNG kích refresh (theo đặc tả R1) — tối đa trễ 7 ngày.
5. **Guard raw** — `raw_manifest.py` (sha256 + max ngày từng nguồn + pulled_at); `raw_guard()`: thiếu/hỏng manifest, thiếu file, sha
   lệch ⇒ ❌ RAW_INVALID, không ghi. Trễ phiên: pull >1, insider snapshot >3, CA ingest >10 ⇒ che insider_sell_warning / CRP,
   cờ RAW_STALE_INSIDER / RAW_STALE_CA, rc 3; lock-cohort từ chối. ticker_1m chậm ≥2 phiên so với ticker ⇒ meta `ticker_max`,
   `ticker_1m_max`, `asof_lag_sessions`, `asof_lag_warn` + rc 4 (asof vẫn = min). `n_in_universe` ngoài [200, 600] ⇒ dừng.
6. **Khoá + atomic** — `pipeline_lock` (flock, chờ ≤1800s) chung pull_raw / --daily / --lock-cohort tại `data/pillar2_live/pipeline.lock`;
   raw_guard chạy TRONG khoá. pull_raw xoá manifest cũ trước khi thay file, ghi manifest mới sau cùng ⇒ bị giết giữa chừng =
   không manifest ⇒ run_shadow từ chối. `--daily` ghi out/state prod mặc định với `--asof` lùi ⇒ TỪ CHỐI trừ `--allow-backfill`.
   ⚠️ Migration: raw-dir prod hiện có manifest định dạng M2 ⇒ lần chạy đầu sau merge PHẢI `pull_raw.py` trước (wrapper đã làm vậy).
8. **Bank AQ stale** — `score_v2c3.bank_aq_stale_by_quarter`: stale khi bank_quarter < quý kỳ vọng (known = cuối quý + KD_Q/KD_Y ≤ time).
   Tên cột `BANK_AQ_STALE_2026Q2` giữ (deprecated) cho parity. Ảnh hưởng parity: trùng bản cũ mọi ngày ≥ 2026-11-14; chỉ khác trong
   (2026-08-14, 2026-11-14) (cũ stale, mới không). Parity @12-01 vẫn PASS_ALL_COLS (đo trong phiên).
9. **Wrapper** `run_daily.sh` (CHƯA CÀI): flock `run_daily.sh.lock` + `timeout` 1800s + `nice 10`; chỉ chạy khi asof tự giải > `itf_asof`
   trong meta; pull_raw → run_shadow --daily; rc≠0 ⇒ 1 dòng `❌`. **Dòng cron đề xuất (cần user duyệt + kb/cron_registry.md):**
   `20 18 * * 1-5  /home/trido/thanhdt/WorkingClaude/mike/bin/pillar2_live/run_daily.sh >> /home/trido/thanhdt/WorkingClaude/data/pillar2_live/run_daily.log 2>&1`
   (UTC 18:20 = 01:20 ICT thứ 3–7). `--lock-cohort` chỉ chạy tay.

### Kết quả selfcheck vòng 2
`env -u TZ selfcheck_parity.py full --work /tmp/pillar2_live_selfcheck --skip-old` → **ALL_PASS** (bản lưu `selfcheck_full_r2.json`;
code sha256 không đổi suốt lượt chạy). `selfcheck_parity.py unit` ALL_PASS dưới TZ kế thừa / unset / America/New_York.
- u1 lịch: 11-24 không là phiên; (11-20, 11-30] = 5, (11-20, 12-01] = 6; thiếu 11-25 ⇒ gap ["2026-11-25"].
- u2 l2_guard: 5 phiên hiện / 6 ẩn; nguồn trễ (pf cắt 11-10) quyết định; hồi phục ⇒ 3 phiên hiện; pf 11-20 chỉ 10/70 mã ⇒ lùi 11-19 ⇒ 6 ẩn; nguồn rỗng ⇒ ẩn.
- u3 read_latest: 27 nhánh (meta thiếu/hỏng/list, sha thiếu/lệch, p2/itf rỗng/None/NaT/sai/tương lai, p2>itf, TTL consumer 35/5 kể cả biên,
  meta TTL 9999 bị bỏ qua, ITF TTL che + ITF_TTL_STALE, L2 stale meta/cột/thiếu khoá, raw insider stale/thiếu khoá, rows lệch, thiếu cột,
  CSV rỗng, thư mục không tồn tại, now=None) — 0 exception lọt.
- u4 bank AQ: 08-14 chưa stale, 11-14 trở đi Q2 stale, Q3 không stale, thiếu quý không stale. u5 flock: tiến trình khác giữ ⇒ từ chối,
  nhả ⇒ lấy lại; khoá mặc định pull_raw = run_shadow. u6 manifest: thiếu/sha lệch/thiếu file đều báo lỗi.
- (i) parity cũ↔mới @12-01: PASS_ALL_COLS 1280/1280, max|Δscore| 3,55e-15, key mismatch 0/0/0, 0 token. (iv) 3-TZ sha fae2d4ad… trùng 4/4.
- (v5) fixture ticker_max 12-03 / ticker_1m_max 12-01 ⇒ asof_lag_sessions 2 (cảnh báo, rc 4); n_in_universe 328.
- (ii) e2e: @11-30 5 phiên hiện; @12-01 6 phiên ẩn; pf cắt 11-10 @11-25 ẩn (guard_src pf); pf nạp thiếu 11-20 @11-30 ⇒ guard_date 11-19, 6 phiên, ẩn.
- (iii) L2 cắt về 2018 ⇒ 0 lệch 9 cột P2.
- (v) daily: s1 11-20 no_cache → s2 11-27 skip:weekly_age_7d → s3 weekly_age_7d → s4 cache_hit (byte = s3) → s5 12-01 cache_hit
  (p2_asof 11-27): **cờ sự kiện + risk_flags_summary 0 lệch so frame đủ 12-01** (nếu đóng băng như R1 thì CRP lệch 9 mã — đo lại khớp R1);
  ITF/insider trùng frame 12-01; P2 trùng s3. s6 cache sửa 1 byte ⇒ cache_sha_mismatch; s7 thêm dòng RD NULL (AAA, time 11-30) ⇒
  fingerprint_changed:fin_known_sha256 trong khi max(Release_Date) vẫn 11-20; s8 @11-25 ⇒ asof_before_cache; s9 force ⇒ byte = emit 12-01.
- (v2) raw: pulled_at 11-25 @12-01 (4 phiên) ⇒ rc 3, che 100% insider/CRP + RAW_STALE_INSIDER/CA (bản tươi có 6 insider / 87 CRP);
  sha insider lệch ⇒ rc 1 RAW_INVALID, không ghi gì; thiếu manifest ⇒ rc 1, không ghi.
- (v3) --daily --asof 11-27 với state-dir prod mặc định ⇒ TỪ CHỐI rc 1, prod không bị tạo/chạm.
- (vi) lock-cohort: cohort trùng 100% harness cũ; lần 2 bị từ chối; ledger sha OK; baselines giao 801 mã 0 lệch.
- (vii) 65 file khoá + 6 prod không đổi (71 sha), latest/state prod không đổi, fixture MANIFEST OK trước/sau. ruff sạch; shellcheck run_daily.sh sạch.

## Việc kế tiếp (phiên sau bắt đầu từ đây)
0. Mike: arch-reviewer xác nhận cuối nhánh `feat/pillar2-live-1a2` (vòng 2); trình diff user; user duyệt dòng cron (mục 9).
1. Sau merge: `pull_raw.py` một lần (manifest r2) rồi `run_daily.sh` tay một lần trước khi bật cron.
2. ~~Mục 7~~ XONG ở vòng 3 (xem "Vòng 3 — sửa" mục 5).

## Vòng 3 — tự rà (job Taylor_20261204_062558, 04/12, TRƯỚC khi sửa)
Rà lại toàn bộ phần code MỚI của nhánh (phần port verbatim đã có parity 1e-15 nên chỉ rà chỗ ghép): `run_daily.sh`,
`run_shadow_v22.py` (resolve_asof_info, lịch, l2_guard, raw_guard, build_frame, cache, run_daily, read_latest, main),
`raw_manifest.py`, `pull_raw.py::main`, `selfcheck_parity.py unit/full`. Đối chiếu verdict R2 (`ARCH_REVIEW_R2.out.txt`).

**Lỗi (R2 đã nêu):**
- L1 (A, chí mạng) `run_daily.sh` nhánh SAME `exit 0` không kiểm độ trễ ⇒ ticker_1m kẹt = im lặng vĩnh viễn; wrapper 0 test.
- L2 (B) `read_latest` lọc theo danh sách LOẠI TRỪ ⇒ trả trục ITF thô phụ thuộc L2 khi L2 stale.
- L3 (C) ngưỡng insider 3 / CA 10 phiên của `raw_guard` không có test biên.
- L4 (D) lịch phiên dựa `vn_market.is_holiday` (thiếu Tết 2026/2027) ⇒ RAW_STALE_INSIDER / CALENDAR_GAP giả quanh Tết.
- L5 `read_latest` đọc CSV 2 lần (sha rồi read_csv) — kẽ hở TOCTOU.
- L6 `pull_raw` bị SIGTERM (timeout của wrapper) ⇒ bỏ lại `.staging_<pid>` ~180MB; không dọn khi khởi động.

**Lỗi TỰ tìm thêm (R2 chưa nêu):**
- L7 `read_latest` khi raw insider stale chỉ che `insider_sell_warning`; các cột `ins_*`, `INSIDER_REVERSAL_FLAG`,
  `insider_bear_watch_flag` vẫn trả nguyên ⇒ cùng lớp rò với L2. Quá TTL ITF cũng không che `ins_*`/`ITF_*`.
- L8 Danh sách trục L2 của R2 chưa khớp code: theo `itf_compute.score_itf_cross_sections`, phụ thuộc L2 thật là
  `ITF_FLOW_TYPE`, `ITF_HERD_MANIP` (phân tầng theo `itf_l2_avail`), `itf_flow_type_l2prop`, `ITF_Behavioral_L1L2`
  (dùng flow_strat/herd_strat), `itf_l2_avail`, `itf_prop_avail`, và `ITF_ARCHETYPE` (dùng flow+herd). `ITF_PERSIST_vs_MR`,
  `ITF_MACRO_SYNC`, `ITF_LIQ_FRICTION`, `*_L1`, `ITF_CleanRisk_L1` chỉ dùng giá (L1). ⇒ cần kiểm bằng THỰC NGHIỆM (cắt L2 rồi
  xem cột nào đổi), không tin đọc code. Quyết định: che theo tập đo được ∪ danh sách R2 (che dư trục L1 = fail-closed, rẻ).
- L9 `resolve_asof_info` đếm `asof_lag_sessions` bằng lịch is_holiday (không quan sát) ⇒ cùng lỗi Tết với L4.
- L10 Wrapper chưa từng chạy thật lần nào (chỉ shellcheck) — `source wc_env.sh` dưới `set -u`, đường dẫn cứng WC/PY/META
  không thay được ⇒ không test được.
- L11 `itf_archetype_display` khi che = chuỗi rỗng ở producer nhưng `read_csv` đọc thành NaN ⇒ consumer gặp 2 dạng; cần 1 luật
  (che = NaN/None) + helper `itf_archetype_display()` (FINAL_PLAN dòng 255: consumer 1B CHỈ đọc qua read_latest()).

**Mutation còn sống (đã suy ra từ test hiện có, sẽ chạy thật sau khi sửa):**
- M1 `RAW_INSIDER_MAX_LAG_SESSIONS` 3→2/4, `RAW_CA_MAX_LAG_SESSIONS` 10→9/11, `RAW_PULL_MAX_LAG_SESSIONS` 1→0/2 (chỉ có ca pull 4 phiên).
- M2 `insider_stale` / `ca_stale` tráo nhau trong `descriptive_daily` (ca pull cũ che CẢ HAI ⇒ không phân biệt).
- M3 `ASOF_LAG_WARN_SESSIONS` 2→1 (chỉ có ca lag 2).
- M4 `L2_COVERAGE_MIN_RATIO` 0.5→0.1 (ca thin là 10/70 = 0,14 — xa biên).
- M5 `P2_REFRESH_DAYS` 7→6 (không có ca tuổi 6 ⇒ cache_hit).
- M6 `N_IN_UNIVERSE_RANGE` (không test nào chạm).
- M7 Bỏ bất kỳ phần tử nào khỏi danh sách che của read_latest (u3 chỉ kiểm display/insider_sell_warning).
- M8 Mọi mutant trong `run_daily.sh` (0 test).

**Ghi nhận, KHÔNG sửa (ngoài phạm vi/đúng thiết kế):**
- Cả ticker lẫn ticker_1m cùng kẹt ⇒ asof không tăng, lag 0 ⇒ wrapper không báo. Đây là lỗi sync bq_cache toàn cục — thuộc
  `bq_freshness_check`/Winston; consumer vẫn được `read_latest` TTL ITF 5 ngày che. Ghi để Mike biết.
- L2 kẹt (TRAP từ 11-20) ⇒ rc 0 + cờ L2_STALE trong dữ liệu, KHÔNG ❌ — fail-soft theo FINAL_PLAN 1A.1(d); đóng ở 1A.1 (data-ops).
- TTL ITF của read_latest tính NGÀY LỊCH (5) ⇒ kỳ nghỉ Tết dài sẽ che ITF/insider vài ngày đầu sau Tết — fail-closed, chấp nhận.
- Mã mới xuất hiện giữa tuần (chưa có trong cache P2) ⇒ P2 NaN tới lượt refresh kế (≤7 ngày) — chấp nhận.

## Vòng 3 — sửa (job Taylor_20261204_062558, 04/12)
| Mục | Chỗ sửa |
|---|---|
| 1 KILLER wrapper SAME im lặng | `run_shadow_v22.wrapper_check()` + CLI `--check-new --meta` (in `STATE asof last lag itf_lag tk_max t1m_max`, KHÔNG ghi): NEW / SAME / **LAG** (không ngày mới VÀ `asof_lag_sessions ≥ ASOF_LAG_WARN_SESSIONS` HOẶC itf_asof chậm ticker_max ≥ ngưỡng). `run_daily.sh`: LAG ⇒ đúng 1 dòng `❌ … ASOF_LAG …`, exit 4. Tham số hoá `PILLAR2_WC/PY/META/ENV_FILE/TIMEOUT_S`; mọi đường dẫn ghi truyền TƯỜNG MINH (`--root/--raw-dir/--out-dir/--state-dir`) — prod = mặc định cũ. Env file không đọc được ⇒ ❌ rc 2. Test: `selfcheck_parity.wrapper_checks()` (u12, extract-and-test tmpdir, PY = stub chặn pull/--daily, `--check-new` chạy python THẬT trên bq_cache giả). Dữ liệu THẬT hôm nay (`--check-new` meta tạm itf_asof 12-01): `LAG 2026-12-01 2026-12-01 2 2 2026-12-03 2026-12-01`. |
| 2 read_latest | ALLOWLIST `CONSUMER_COLS` (thiếu cột nào ⇒ None); `L2_DEP_COLS` (đo) ⊆ `L2_MASK_COLS` (= đo ∪ danh sách R2) che NaN khi L2 stale + `itf_archetype_display`; quá TTL ITF ⇒ che mọi `ITF_VALUE_COLS` + `INSIDER_VALUE_COLS` (ins_*, INSIDER_REVERSAL_FLAG, insider_bear_watch_flag) + display; raw insider stale ⇒ che INSIDER_VALUE_COLS (L7). Đọc CSV 1 lần thành bytes → sha → `read_csv(BytesIO)`. Helper `itf_archetype_display(ticker, latest=None, **read_kw)` → nhãn hoặc None (dùng chính output read_latest + chặn badge≠OK). Che = NaN thống nhất (L11). Full (iii) ĐO tập trục ITF đổi khi bỏ L2 và assert ⊆ L2_MASK_COLS. |
| 3 raw_guard biên | `raw_guard(raw_dir, asof, observed=None)`; u7: insider trễ 3 (không che) / 4 (chỉ insider); CA 10 / 11 (chỉ CRP); pull 1 / 2; `descriptive_daily` che riêng (insider-only giữ CRP; CA-only giữ insider). |
| 4 Lịch | `observed_trading_days()` (bq_cache/ticker Close>0); `session_calendar(..., observed)`: ≤ max(observed) = ngày QUAN SÁT, > max = thứ 2-6 trừ is_holiday. Dùng ở `resolve_asof_info` (L9), `raw_guard`, `wrapper_check`, l2_guard (đã có). `calendar_gaps` → `{gaps, closures}`: chuỗi ngày thiếu liền nhau (tính cả lễ khai báo) ≥3 = closure (chỉ meta), <3 = gap (cảnh báo). KHÔNG sửa `trading_bot/vn_market.py` (đo: 2026 khai 7 ngày, 2027 khai 3 ngày, 0 ngày Tết) — Mike báo riêng. Test u8: Tết 02/2027 5 phiên chưa khai ⇒ 2 phiên (lịch độc lập 7), gaps [], closures [[02-08, 02-12, 5]], lỗ thật 02-03 vẫn báo; raw_guard / l2_guard sau Tết không stale; wrapper s7 SAME không ❌. |
| 5 Mục 7 | `.gitignore` repo `/home/trido/thanhdt` commit `cedef0347` (Mike); `git check-ignore -v` khớp `data/pillar2_live/` (dòng 153, gồm raw/.staging_*), `pillar2_v22_shadow_latest.*` (154), `.pillar2_v22_shadow_latest.*` (155, file .tmp). **Chính sách fixture `fx_20261204` (1,8G)**: giữ ĐÚNG 1 fixture; là chuẩn parity bắt buộc chạy lại khi lib prod trong `code_manifest` đổi hoặc port verbatim bị sửa. Chỉ thay khi dựng fixture mới VÀ `selfcheck_parity.py full` PASS trên fixture mới (khi đó xoá cũ cùng lượt, ghi PROGRESS). Xoá hẳn chỉ khi gỡ module pillar2_live (rollback FINAL_PLAN 1A.2 d). Không cron xoá; không sao lưu GitHub (ignore). |
| 6 pull_raw | `cleanup_stale_staging()` trong pipeline.lock lúc khởi động (`.staging_*`, `.*.tmp`); SIGTERM ⇒ `SystemExit(143)` để finally rmtree chạy. Test u11: dọn `.staging_99999` cũ; SIGTERM giữa lúc kéo ⇒ rc 143, thư mục raw rỗng. |
| Tự rà thêm | M4 biên độ phủ 35/70 vs 34/70 (u2); M5 tuổi cache 6 ⇒ hit / 7 ⇒ weekly (u9); M6 `check_n_in_universe` 199/200/600/601 (u10). |

## Vòng 3 — kết quả đo (04/12, mọi lượt chạy SAU lần sửa code cuối 13:35)
| Lượt | Kết quả thô | Artifact |
|---|---|---|
| full `env -u TZ` | `ALL_PASS: true`, rc=0; vii_guard `n_files: 71, locked_and_prod_unchanged: true, prod_latest_state_unchanged: true, fixture_manifest_after: true`; v5 `ticker_max 2026-12-03, ticker_1m_max 2026-12-01, asof_lag_sessions 2` | `/tmp/p2l_r3/full_unset.json` |
| full `TZ=Asia/Tokyo` | `ALL_PASS: true` (cùng 13 check) | `/tmp/p2l_r3/full_tokyo.json` |
| unit (gồm u8 lịch Tết, u12 wrapper) `TZ=Asia/Tokyo` / `TZ=Pacific/Kiritimati` | `ALL_PASS: true` / `ALL_PASS: true` | `/tmp/p2l_r3/unit_*.json` |
| mutation `tools/mutation_r3.py` (`env -u TZ`) | `total 42, killed 42, ALL_KILLED: true, survivors []` — phủ run_shadow_v22.py, run_daily.sh, pull_raw.py | `/tmp/p2l_r3/mut_unset.json` |
| `shellcheck run_daily.sh` | sạch | — |

stderr của full (2 dòng, CỐ Ý — ca u3 meta JSON hỏng / CSV rỗng ⇒ None): `read_latest: JSONDecodeError … ⇒ None`, `read_latest: EmptyDataError … ⇒ None`.
Mutation chỉ chạy dưới `env -u TZ` (không lặp lại TZ khác — mutant là đổi hằng/luật, không phụ thuộc TZ).
