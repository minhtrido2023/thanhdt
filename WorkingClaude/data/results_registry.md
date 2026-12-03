# RESULTS REGISTRY — nguồn-sự-thật cho mọi con số đã công bố (chống "không tái lập được")

> **VÌ SAO CÓ FILE NÀY:** backtest chạy live-forward → `END_DATE = detect_end_date()` (data mới nhất) DỊCH mỗi ngày,
> và các bảng as-of (`custom30v_8l`, `fa_ratings_8l`) được republish → CÙNG config nhưng KHÁC session ra số khác
> (vd baseline 30.96 → 31.69 sau 5 phiên). Đó là lý do "session trước không tái tạo được kết quả".
> File này KHỬ vấn đề đó: mỗi kết quả công bố được PIN với (a) lệnh chạy ĐẦY ĐỦ, (b) AUDIT_END cố định,
> (c) đường dẫn CSV đông cứng. **ĐỌC FILE NÀY TRƯỚC khi tái chạy/đối chứng — đừng tái dựng config từ trí nhớ.**

> ⚠️ **ĐỪNG `Read()` cả file này (548KB, 135 mục)** — đây là sổ cái append-only theo thời gian
> (~1,5 mục/ngày), không phải danh mục fact độc lập; đọc tuyến tính quanh 1 mục là cách duy nhất
> thấy được chuỗi supersede (số cũ bị thay vẫn giữ lại có gạch ngang, KHÔNG xoá — đừng trích số cũ
> làm số hiện hành). Điều hướng đúng cách:
> ```bash
> grep -n "^## " data/results_registry.md | grep "<ngày hoặc từ khoá>"   # tìm mục
> sed -n '<dòng bắt đầu>,<dòng kết thúc>p' data/results_registry.md       # đọc đúng đoạn cần
> ```
> Số R3 (chiến lược production V2.4) hiện hành: xem khối `## ⭐ CONFIG TỐT NHẤT = V2.4` ngay dưới —
> LUÔN lấy dòng **KHÔNG bị gạch ngang/SUPERSEDED**, các dòng có gạch ngang là lịch sử, không phải
> số hiện hành. Trích dẫn từ registry này ở nơi khác nên nêu **TÊN MỤC** (`## ...`), không phải số
> dòng — số dòng trôi mỗi lần có mục mới chèn vào giữa (bài học 2026-07-30: 3 tham chiếu số dòng ở
> nơi khác đã sai vì lý do này, xem `mike/agents/Taylor/research/okf_results_registry_assessment_20260730.md`).

## QUY TẮC TÁI LẬP (bắt buộc từ 2026-06-19)
1. **Số "công bố" PHẢI pin `AUDIT_END`** (vd `AUDIT_END=2026-06-19`). Không pin = số sẽ trôi theo data → vô nghĩa để đối chứng.
2. **CSV LÀ ARTIFACT ĐÔNG CỨNG** (ghi ra rồi là bất biến; mỗi dòng TX dò được vs BQ thô). "Đối chứng" = `python extract_peryear.py <csv>` recompute từ CSV (KHÔNG trôi). "Tái lập" = chạy lại lệnh đã pin.
3. **Lưu ý mutation as-of**: kể cả pin AUDIT_END, nếu `custom30v_8l`/`fa_ratings_8l` bị republish sau đó, tái-chạy có thể lệch nhẹ → khi đó **CSV mới là chuẩn**. Muốn đông cứng tuyệt đối: giữ CSV (đã đủ cho đối chứng từng VND).
4. **Mọi số mới đáng nhớ → thêm 1 dòng vào bảng dưới** (label, lệnh, AUDIT_END, CSV, metric, self-check). Đây là việc bắt buộc, không tùy hứng.
5. Self-check 0 VND (BAL+LAG cash-flow identity + final-NAV identity) là điều kiện CẦN để một dòng được ghi.
6. **`BQ_CACHE_THREADS=1` BẮT BUỘC cho mọi số pin (từ 2026-06-25).** Phát hiện: DuckDB cache đa-luồng (threads=4 cũ) trả rows THỨ TỰ NGẪU NHIÊN khi query thiếu `ORDER BY` → ops order-dependent (drop_duplicates keep-first) chọn row khác → CÙNG config + CÙNG AUDIT_END + CÙNG as-of vẫn ra số KHÁC mỗi run (spread ~0.2pp baseline, tới ~2.7pp ở config bull-park). Self-check 0 VND KHÔNG bắt được (mỗi run reconcile nội bộ); CSV-recompute cũng KHÔNG cứu (mỗi run ghi CSV khác). FIX: `BQ_CACHE_THREADS=1` nay là DEFAULT trong `bq_local_cache.py` (Winston commit `1325bf2`) → deterministic (chứng minh R3a==R3b bit-for-bit). Số pin TRƯỚC 2026-06-25 = threads=4 1-sample → coi là ƯỚC LƯỢNG, không tái lập chính xác.

## MÔI TRƯỜNG
```bash
cd /home/trido/thanhdt/WorkingClaude && source ./wc_env.sh   # set $DNA_PYEXE (wc_venv, pandas 3.x đọc được pickle), bq trên PATH
# Harness: pt_v23_audit_2014.py  (T+1 Open, BQ-thuần, self-check, xuất CSV data/v23_golive_audit_*.csv)
```
**argv:** `v23a <cap> <maturity> <ew2d_shrink> <edge>` — production = `v23a none postbull 0 edge`
(MODE=v23a allocator+capit; cap=none; maturity=postbull-gate; shrink=0=hard-block; edge=edge-conditional LAG allocator).
**env:** `NAV_TOTAL_B` | `ETF_LIQ`(parking vehicle: off=E1VFVN30 / custompitg=custom basket) | `BASKET_WT`(capwt/namecap) |
`BASKET_SELECT`(blend=rổ cũ / yieldcombo=custom30V) | `PARK_STATES`("3:0.7"=NEUTRAL-only / "3:0.7,4:0.7"=+BULL) |
`AUDIT_END`(PIN!) | `AUDIT_START`(default 2014-01-02) | `CAPIT_BEAR_OVERFLOW`(0/1) | `CAPIT_DEPTH_SIZING`(0/1).

## ⭐ CONFIG TỐT NHẤT = **V2.4** (đặt tên 2026-06-20, go-live 2026-06-30)
**V2.4 = V2.3A + custom30V parking + gated-overflow + HAG eq_flag fix** (NEUTRAL-only parking <150B; conditional bull-park dormant opt-in). Tên gọi chính thức cho cấu hình deploy lõi.
Họ config = **V2.3A (argv `v23a none postbull 0 edge`) + custom30V parking (ETF_LIQ=custompitg, BASKET_WT=namecap, BASKET_SELECT=yieldcombo)**. Không config nào khác vượt robust (branch-C 32.95 LOẠI: depth-sizing IS −1.60; value-book/megacap-sleeve/panic-sleeve đều LOẠI).
- **DEPLOY (live <150B) = R3: NEUTRAL-only** — CAGR 28.26%/**Sharpe 1.87**/DD−18.8/Cal1.50 @50B. + gated-overflow ON (insurance +1.17pp OOS, paper-gated 2026-06-30).
- **Bull-park (N0.7+B0.7) = tùy chọn ≥150B** — R2 @50B 29.24%/Cal1.56 nhưng **Sharpe THẤP hơn (1.82)** + lumpy (hại 2024/25). KHÔNG mặc định <150B.
- Capacity: nhỏ NAV cao hơn (R1 @20B 31.69 > R2 @50B 29.24), decay theo vốn.

### 🔁 RE-PIN 2026-06-25 — threads=1 DETERMINISTIC (thay số threads=4 1-sample ở trên)
> ⭐⭐ **SỐ R3 HIỆN HÀNH (từ 2026-09-27 mục (sexies)) = CAGR 23,37% / Sharpe 1,88 / MaxDD −14,6% /
> Calmar 1,60** (Final NAV 684,52B, IS 20,00% / OOS 26,50%, ledger md5 `4707bcbe…`, bootstrap 5th
> CAGR 15,5% / DD **−25,2%**, DSR 1,0000, PBO(68) 0,2085). Đây là số SẠCH trên CẢ HAI chiều: nhãn
> edge-health causal (`known_date`) **và** đúng knob park live 0,30. Mọi số R3 khác trong khối này —
> kể cả 24,38% và 23,43% — là LỊCH SỬ. Mục: **"2026-09-27 (sexies) — ⭐ RE-PIN R3 SẠCH NHÃN as-of +
> park 0,30"** cuối file.

> ⭐ **SỐ R3 CHÍNH THỨC HIỆN HÀNH (từ 2026-09-27, RE-PIN sau khi BỎ TĂNG TRƯỞNG SỐ CP khỏi chuỗi
> return custom30V): CAGR 24,38% / Sharpe 1,69 / MaxDD −18,8% / Calmar 1,30** (Final NAV 757,61B,
> IS 19,26% / OOS 29,24%, universe = MIXED `universe_pit` + `ticker_prune`). Mọi trích dẫn MỚI dùng
> số này. **SỬA LỖI ĐO, KHÔNG PHẢI ĐỔI MÔ HÌNH** — không tune tham số nào, chân weight + membership
> byte-identical; −4,48pp là return GIẢ bị gỡ ra (mỗi bước `OShares` theo quý từng thành 1 ngày
> return, trong khi `Close` đã điều chỉnh hồi tố cho cùng sự kiện ⇒ đếm hai lần). Chân control tái
> lập pin 08-03 **byte-identical trừ đúng 1 dòng META provenance**. Section
> **"2026-09-27 — ⭐ RE-PIN R3 — SỬA CHUỖI RETURN custom30V (BỎ TĂNG TRƯỞNG SỐ CP)"** cuối file.
> ⚠️ **CHỜ USER SIGN-OFF — chưa merge master** (branch `fix/custom30v-return-leg-oshares`).
>
> ~~⭐ **SỐ R3 (từ 2026-08-03, RE-PIN theo đúng mặc định production
> `LAG_ADV_BASIS=price`): CAGR 28,86% / Sharpe 1,90 / MaxDD −17,8% / Calmar 1,62** (Final NAV
> 1.178,01B).~~ → **SUPERSEDED 2026-09-27.** Lý do: KHÔNG phải sai về `LAG_ADV_BASIS` — số đó tái
> lập TUYỆT ĐỐI cho tới hôm nay — nhưng nó được đo bằng rổ parking có **return giả từ tăng trưởng số
> CP**. Giữ làm lịch sử; phần nội dung về VÌ SAO mặc định là `price` vẫn còn hiệu lực.
> **KHÔNG phải "hệ tốt lên"** — không có thay đổi mô hình; đây là đồng bộ registry theo code
> production (mặc định ADV book LAG đổi `close`→`price` ngày 08-02, commit `0062aa0`). Toàn bộ chênh
> nằm ở IS (+3,28pp), OOS +0,02pp. Xem section
> **"2026-08-03 — ⭐ RE-PIN R3 THEO ĐÚNG MẶC ĐỊNH PRODUCTION `LAG_ADV_BASIS=price`"** cuối file.
>
> ~~⭐ **SỐ R3 (từ 2026-08-02, RE-PIN sau khi GỠ LOOK-AHEAD cơ sở giá rổ parking):
> CAGR 27,24% / Sharpe 1,81 / MaxDD −18,4% / Calmar 1,48** (Final NAV 1.006,33B).~~ →
> **SUPERSEDED 2026-08-03.** Lý do: KHÔNG phải sai — số đó đúng với `LAG_ADV_BASIS=close`, nhưng
> mặc định production đã là `price` từ 08-02 ⇒ 27,24% không còn tái lập được bằng lệnh pin trên code
> hôm nay. Chân control 08-03 tái lập 27,24% TUYỆT ĐỐI cả 5 chỉ tiêu. Giữ làm lịch sử; nội dung
> section **"2026-08-02 — ⭐ RE-PIN R3 SAU KHI TÁCH VAI CƠ SỞ GIÁ (Price vs Close) TRONG custom30V"**
> (cuối file) vẫn có hiệu lực về mặt CƠ CHẾ look-ahead đã sửa.
>
> ~~⭐ **SỐ R3 (từ 2026-07-29, RE-PIN sau restate DT5G): CAGR 27,60% / Sharpe 1,84 / MaxDD −17,5% /
> Calmar 1,58** (Final NAV 1.041,95B).~~ → **SUPERSEDED 2026-08-02.** Lý do: số đó được đo bằng code
> có **look-ahead THẬT** trong rổ parking custom30V (`Close` đã điều chỉnh hồi tố dùng làm cơ sở
> CHỌN-RỔ và TRỌNG SỐ cross-sectional). A/B contemporaneous 1 biến: **27,60% → 27,24% (−0,36pp)**,
> chân đối chứng tái lập 27,60% TUYỆT ĐỐI. Giữ làm lịch sử; **27,60% là số bị THỔI PHỒNG bởi lỗi**,
> không dùng cho việc mới. quant-skeptic CONFIRMED (high).
>
> ~~⭐ **SỐ R3 CHÍNH THỨC (từ 2026-07-22, CUTOVER `universe_pit`): CAGR 27,16% / Sharpe 1,81 /
> MaxDD −18,1% / Calmar 1,50.**~~ → **SUPERSEDED 2026-07-29.** Lý do: KHÔNG phải đổi mô hình —
> **vintage dữ liệu đã đổi** (restate `vnindex_5state_dt5g_live` 101/3.134 phiên + trôi corp-action
> 7 ngày + `ticker_prune` TRUNCATE+rebuild mất 58 mã). Vintage cache 07-22 **đã bị ghi đè, không
> còn tồn tại** ⇒ 27,16% **KHÔNG TÁI LẬP ĐƯỢC** ở bất kỳ đâu — giữ làm lịch sử, không dùng cho
> việc mới, không so trực tiếp với số vintage khác. Các số `ticker_prune` bên dưới
> (27,84% / 27,95% / 28,82% / 28,05%…) cũng **chỉ là lịch sử**.
>
> ⚠️ **SUPERSEDED cho R3 (2026-07-11, rồi 2026-07-12, rồi 2026-07-22):** baseline R3 đã RE-PIN 2 lần — (a) 2026-07-11 sau DT5G swap trong SIGNAL_V11 (28.82/1.90/−15.7/1.83); (b) **2026-07-12 sau khi ĐÓNG KÊNH MOM_N/MOM_S (Scope A, user sign-off) — số chính thức hiện hành: CAGR 27.84% / Sharpe 1.84 / MaxDD −18.2% / Calmar 1.53**, xem section "2026-07-12 — RE-PIN BASELINE R3 (đóng kênh MOM)" cuối file. R1/R2 (bull-park, nghiên cứu) CHƯA re-run với dt5g swap lẫn MOM-closure.
> ⚠️ **THÊM 2026-07-21 (job Taylor_20260721_162243):** engine backtest có lỗi fidelity — mã `Volume_3M_P50<=0`/không đo được ADV được **mua trọn size** thay vì bị chặn (12,8% vốn quay vòng LAG). Sau khi sửa (mirror gate live `cap_lag_orders`): A/B contemporaneous **27,22% → 31,33%** (+4,11pp), LOO 13/13 dương. ~~**27,84% vẫn là số CHÍNH THỨC cho tới khi chạy lại được với cache verified**~~ → **HẾT HIỆU LỰC 2026-07-22: số CHÍNH THỨC nay là 27,16% (`universe_pit`)**; lỗi fidelity `liq<=0` **VẪN CÒN MỞ** trong pin mới (pin 27,16% là chân fill-lạc-quan) — con số kỳ vọng trung thực vẫn đọc là **khoảng [~27,2% ; 31,3%]** (cận trên chỉ đạt nếu lọc `liq<=0` ở TẦNG TÍN HIỆU, chưa làm). Chi tiết + điều kiện: section "2026-07-21 — RE-PIN R3 (SỬA ENGINE `liq<=0`)" cuối file.
> Chạy lại R1/R2/R3 với `BQ_CACHE_THREADS=1`, CÙNG `AUDIT_END=2026-06-19`, lệnh y hệt. Số dưới là **tái lập được** (R3a==R3b bit-for-bit). Chênh so số cũ = threads-determinism + data-drift 6 ngày gộp; KHÔNG tách được. **Số cũ (threads=4) coi là ước lượng; số này là chuẩn mới.**

| Config | Lệnh (thêm `BQ_CACHE_THREADS=1` vào đầu) | CAGR cũ→mới | Sharpe | MaxDD | Calmar | self-check |
|---|---|---|---|---|---|---|
| **R3 ⭐ LIVE** (NEUTRAL-only @50B, `PARK_STATES="3:0.7"`) | …yieldcombo PARK_STATES="3:0.7" AUDIT_END=2026-06-19 | 28.26 → **28.05** (−0.21, **ROBUST**) | 1.86 | −17.5 | 1.60 | 0 VND, R3a==R3b ✓ |
| R1 (bull-park @20B, `PARK_STATES="3:0.7,4:0.7"`) | NAV_TOTAL_B=20 …PARK_STATES="3:0.7,4:0.7" | 31.69 → **29.01** (−2.68) | 1.77 | −18.1 | 1.60 | 0 VND |
| R2 (bull-park @50B, `PARK_STATES="3:0.7,4:0.7"`) | NAV_TOTAL_B=50 …PARK_STATES="3:0.7,4:0.7" | 29.24 → **28.01** (−1.23) | 1.74 | −17.5 | 1.60 | 0 VND |

**Đọc:** LIVE config R3 BỀN (−0.21pp, Calmar/MaxDD còn TỐT hơn) → go-live không đổi bản chất; ~**28%** là số tái lập được. Config bull-park (R1/R2, nghiên cứu) nhạy hơn với threads (nhiều order-dependent selection ở thêm state BULL) → rớt 1–2.7pp; lợi thế bull-park vs NEUTRAL-only NHỎ hơn từng nghĩ. *(Engine = working-tree có margin-changes của Taylor gated OFF; đã verify byte-identical khi off, FIX4 inert ở config parking vì total_sold_vnd>0.)*

## BẢNG KẾT QUẢ ĐÃ PIN

### R1 — custom30V N0.7+B0.7 @20B, no-C (= "Baseline (no C)" trong bảng so sánh nhánh C)
- **Lệnh:**
  ```bash
  NAV_TOTAL_B=20 ETF_LIQ=custompitg BASKET_WT=namecap BASKET_SELECT=yieldcombo PARK_STATES="3:0.7,4:0.7" \
  AUDIT_END=2026-06-19 $DNA_PYEXE pt_v23_audit_2014.py v23a none postbull 0 edge
  ```
- **CSV:** `data/v23_golive_audit_2014_now_matpostbull_shrink0_edge_etfliqcustompitg_park3-70_4-70_wtnamecap_nav20B.csv`
- **Metric (snapshot 2026-06-19):** CAGR **31.69%** / Sharpe 1.91 / MaxDD −20.1% / Calmar 1.58 | self-check **0 VND** (BAL+LAG)
- **Đối chứng:** `$DNA_PYEXE extract_peryear.py <CSV>` → FULL 31.69% (khớp).
- *Ghi chú:* đây là config NGHIÊN CỨU (bull-park BẬT @20B để vẽ capacity curve), KHÁC config LIVE <150B (NEUTRAL-only). Số cũ 30.96 = snapshot ~2026-06-15 (đã trôi +0.7pp do data dịch — KHÔNG phải lỗi).

### R2 — custom30V N0.7+B0.7 @50B, no-C
- **Lệnh:**
  ```bash
  NAV_TOTAL_B=50 ETF_LIQ=custompitg BASKET_WT=namecap BASKET_SELECT=yieldcombo PARK_STATES="3:0.7,4:0.7" \
  AUDIT_END=2026-06-19 $DNA_PYEXE pt_v23_audit_2014.py v23a none postbull 0 edge
  ```
- **CSV:** `data/v23_golive_audit_2014_now_matpostbull_shrink0_edge_etfliqcustompitg_park3-70_4-70_wtnamecap.csv` (⚠️ @50B = default → KHÔNG có hậu tố `_nav50B`).
- **Metric (snapshot 2026-06-19):** CAGR **29.24%** / Sharpe 1.82 / MaxDD −18.8% / Calmar 1.56 | self-check **0 VND** (BAL+LAG)
- **Đối chứng:** `$DNA_PYEXE extract_peryear.py <CSV>` → FULL 29.24% (khớp); per-year 2021 +102 / 2022 −5 / 2025 +31.
- *Ghi chú:* @20B 31.69 > @50B 29.24 = decay theo NAV (capacity), khớp curve item 13 (20B 30.96 / 50B 28.77 ở snapshot cũ). Config nghiên cứu (bull-park BẬT); live <150B = NEUTRAL-only.

### R3 — custom30V NEUTRAL-only @50B, no-C  ⭐ = CONFIG LIVE <150B (production deploy)
- **Lệnh:**
  ```bash
  NAV_TOTAL_B=50 ETF_LIQ=custompitg BASKET_WT=namecap BASKET_SELECT=yieldcombo PARK_STATES="3:0.7" \
  AUDIT_END=2026-06-19 $DNA_PYEXE pt_v23_audit_2014.py v23a none postbull 0 edge
  ```
- **CSV:** `data/v23_golive_audit_2014_now_matpostbull_shrink0_edge_etfliqcustompitg_wtnamecap.csv`
  - ⚠️→✅ **REGENERATED 2026-07-06 (job Taylor_20260706_174921):** file này đã bị 1 run khác GHI ĐÈ
    17:20 07-06 bằng cấu hình SAI (V2.3C STATIC 50/50 combination, w_lag_tgt trống → CAGR 17.5%, n_tx=1433).
    Đã regenerate bằng ĐÚNG lệnh pinned dưới đây (interpreter = `$DNA_PYEXE`=wc_venv, KHÔNG phải system
    python3 — pandas2.3 hệ thống unpickle `earnings_surprise_data.pkl` lỗi, venv pandas3 đọc OK). Kết quả
    khớp R3-range: **CAGR 27.39% / Sharpe 1.81 / MaxDD −17.6% / Calmar 1.55, self-check 0 VND (BAL+LAG),
    n_tx=11322, w_lag_tgt populated 3107/3107, combination=V2.3A ALLOCATOR** — khớp baseline data-snapshot
    hiện tại (CÂU 0: 27.35/1.81/−17.6/1.55; IS 26.78 / OOS 27.94), chênh với 28.26 snapshot cũ = data-drift
    adjusted-price (so RATIOS not levels, đúng META caveat). File giờ ĐÚNG là R3.
- **Metric (snapshot 2026-06-19):** CAGR **28.26%** / Sharpe **1.87** / MaxDD −18.8% / Calmar 1.50 | self-check **0 VND** (BAL+LAG)
- **Đối chứng:** `extract_peryear.py <CSV>` → FULL 28.26% (khớp); IS 27.84 / OOS 28.62; 2021 +90 / 2022 −5 / 2025 +36.
- *So R2:* NEUTRAL-only Sharpe 1.87 > bull-park 1.82, CAGR 28.26 < 29.24 → bull-park đổi +1pp CAGR lấy −0.05 Sharpe + lag 2024/25. Live <150B chọn R3.

### R5 — conditional bull-park @50B (tùy chọn CAGR-tilt, robust nhưng marginal)
- **Lệnh:**
  ```bash
  NAV_TOTAL_B=50 ETF_LIQ=custompitg BASKET_WT=namecap BASKET_SELECT=yieldcombo PARK_STATES="3:0.7" \
  BULL_PARK_COND=1 AUDIT_END=2026-06-19 $DNA_PYEXE pt_v23_audit_2014.py v23a none postbull 0 edge
  ```
- **CSV:** `data/v23_golive_audit_2014_now_matpostbull_shrink0_edge_etfliqcustompitg_wtnamecap_bullpark60f70.csv`
- **Metric (2026-06-19):** CAGR **28.75%** / Sharpe 1.84 / MaxDD −18.8% / Calmar 1.53 | self-check **0 VND** | fired 356 bull-days
- **vs R3 NEUTRAL-only (28.26/Sh1.87):** IS +0.22 / OOS +0.72 = **PASS chữ-ký** (cả hai dương). Robust nhưng nhỏ (+0.49pp CAGR, −0.03 Sharpe).
- *Cơ chế:* deploy custom30V trong BULL/EXBULL khi breadth≥0.60, soft-taper extension. Default OFF (BULL_PARK_COND unset) = byte-identical R3. **Tùy chọn**, không mặc định.

### R6 — custom30B BULL VEHICLE (faithful dual-vehicle) @50B & @20B  [2026-06-20]
custom30V parking trong NEUTRAL + **custom30B trong BULL/EXBULL** (state-spliced vn30_underlying, ADV cũng splice → 20%-ADV cap ép thật). Spec custom30B = `BASKET_SELECT=pemom MOM_W=1.0 LIQ_FLOOR_B=5 namecap`. env mới: `BULL_VEHICLE_C30B=1 C30B_FLOOR=5`.
- **Lệnh (@50B):**
  ```bash
  NAV_TOTAL_B=50 ETF_LIQ=custompitg BASKET_WT=namecap BASKET_SELECT=yieldcombo PARK_STATES="3:0.7,4:0.7" \
  BULL_VEHICLE_C30B=1 C30B_FLOOR=5 AUDIT_END=2026-06-19 $DNA_PYEXE pt_v23_audit_2014.py v23a none postbull 0 edge
  ```
- **CSV @50B:** `data/v23_golive_audit_2014_now_matpostbull_shrink0_edge_etfliqcustompitg_park3-70_4-70_wtnamecap_c30bfl5.csv`
- **CSV @20B:** `...park3-70_4-70_wtnamecap_c30bfl5_nav20B.csv` (NAV_TOTAL_B=20)
- **Metric @50B:** CAGR **29.23%** / Sharpe 1.81 / MaxDD −18.8 / Calmar 1.56 | self-check **0 VND**
- **Metric @20B:** CAGR **32.26%** / Sharpe 1.94 / MaxDD −20.1 / Calmar 1.61 | self-check **0 VND**
- **VERDICT (vehicle custom30B vs custom30V, cùng PARK 3+4):** @20B **+0.57pp** (R1 31.69 → 32.26, Sh1.91→1.94, edge SỐNG khi capacity chưa ép) | @50B **WASH** (R2 29.24 → 29.23, Sh1.82→1.81 — floor-5B rổ mỏng → 20%-ADV cap ăn hết edge). → custom30B là tính-năng ACCOUNT-NHỎ; ở NAV ref (50B) ngang custom30V. Bull-park lever tổng: @50B +0.98pp vs NEUTRAL-only (R3 28.26→29.24/3).

## KẾT QUẢ THAM CHIẾU phiên 2026-06-19 (số đã verify; chi tiết ở [[settled_decisions_capit_8l_2026]]; ⚠️ CSV có thể đã bị ghi đè bởi run sau — RE-RUN lệnh pinned để tái tạo)
| finding | config khác R1-R3 | số chính | nguồn |
|---|---|---|---|
| Parking ablation @50B (đóng góp NEUTRAL park) | argv `v23a` THUẦN (no postbull/edge) | OFF 19.12 / NEUTRAL 26.51 / NEU+BULL 27.03 | item 17, `run_park_ablation.sh` |
| custom30V vs rổ cũ blend @50B | như trên, BASKET_SELECT=blend | blend 22.81 → yieldcombo 26.51 (**+3.7pp**) | item 17 |
| Branch-C decompose @20B | ETF_LIQ=off (**E1VFVN30** parking), argv `v23a` | baseline 22.53 / gated-overflow IS+0.00 OOS+1.17 / depth IS−1.60 | item 15 |
| Live-config window 2025-06→nay @50B | custompitg+namecap+yieldcombo+NEUTRAL+overflow ON, argv `v23a` | +10.8% vs VNI +37 (grind −26pp) | item 18 |
| Value-book standalone @20B | `pt_value_book.py` | 11.0%/Cal0.29; blend vào prod LÀM TỆ | item 19 |
| Megacap sleeve Stage-1 @20B | `blend_megacap_stage1.py` | regret-cut tối đa +1.3pp → KILL | item 20 |

## 🔬 IC PANEL 8L — bản đồ marginal-IC đồng bộ của mọi lăng kính (2026-06-21, Taylor)
**Vì sao:** trọng số value-v3 + gate rating đang dựa trên IC rải rác trong comment, đo lệch khung. Đây là **một** bảng IC PIT đồng bộ.
- **Lệnh:** `source ./wc_env.sh && $DNA_PYEXE ic_panel_8l.py`
- **Input đông cứng (PIT, không look-ahead):** `data/value_panel_2014.csv` (value lenses+route+forward `profit_2M`=T+40) × as-of rating từ BQ `tav2_bq.fa_ratings_8l` (merge_asof, đúng cái `custom_basket.rating_asof` bisect).
- **Artifact:** `data/ic_panel_8l_2014.csv` (lens×metric) + `data/ic_rating_risk_2014.csv` (rating→fwd+crash).
- **Method:** 1 obs/(ticker,quý)=last → 50 cross-section; Spearman IC/quý; marginal=residualize rank trên value-block {ey,cfy,ps,neg_pbz}; gate=as-of rating≤3. Self-check: rating cov 0.97, profit_2M cov 0.98, inf→NaN.

**KẾT LUẬN (robust IS 2014-19 **và** OOS 2020+, trừ khi ghi rõ):**
1. **1/PE (ey) = lăng kính value VÔ ĐỊCH** — raw IC **+0.125 (t=11.0, hit 94%)**, marginal +0.100, trong-gate +0.079; IS+OOS +0.101/+0.149. Mọi thứ khác phải biện minh *thêm* vào ey.
   - ⚠️ **ĐỀ XUẤT HẠ SỐ NÀY ĐÃ BỊ BÁC BỎ — +0.125 VẪN LÀ SỐ ĐÚNG, KHÔNG SỬA.** Job
     `Taylor_20260802_042110` đề nghị đọc lại ~~"+0.125 → +0.096 (toàn universe, 'đã khử bias giá
     điều chỉnh') / +0.034 (t=1.37, không có ý nghĩa, trong cổng production)"~~ với lập luận rằng
     `tav2_bq.ticker.PE` lưu trên cơ sở **Close đã điều chỉnh** nên phải nhân `Price/Close`.
     **Tiền đề đó SAI.** Job `Taylor_20260802_054825` verify quy mô universe (2014–2021,
     1.419.351 dòng / 23.067 cặp ticker × kỳ báo cáo): `PE/Price` hằng số trong kỳ ở **93,1%** số
     kỳ vs `PE/Close` **11,0%** (PB 94,6/12,6; PCF 86,9/20,3); đối chiếu tay VNM & FPT 2015-06-30
     tái lập `NP_ttm/OShares` **chỉ từ `Price` thô**. ⇒ `PE` đã là point-in-time đúng; **nhân
     `Price/Close` là ĐƯA look-ahead VÀO**. Hai con số +0.096 / +0.034 là số **ĐÃ NHIỄM** — không
     dùng. Số trong-gate đúng vẫn là **+0.079** ở dòng này (job 042110 đo lại độc lập ra +0.088,
     cùng bậc). Chi tiết: `mike/kb/data_registry/fundamentals/valuation_pe_pb_pcf_ps.md` "Bẫy (4)"
     + `mike/agents/Taylor/research/pe_priceadj_refutation_ab_20260802.md`.
2. **Rating = RISK-GATE, KHÔNG phải return-tilt** (trả lời đòn bẩy #1, robust 2 nửa): raw IC full-universe +0.065 (gate hoạt động) NHƯNG **marginal trong-gate ÂM** (−0.024 pooled; IS −0.035 / OOS −0.015). Bảng (C): fwd-2M **lồi** (rating-1 chỉ 2.49% < rating-3 3.21%) trong khi **crash% đơn điệu** 3.3→4.8→6.5→9.8→9.1. ⇒ **Overweight rating-1 (QTILT=1.5) làm LOÃNG return**; cú cắt cứng ≤3 đặt đúng (rating-4 crash vọt 9.8%). *Không có alpha bỏ quên ở tilt rating.*
3. **cfo_normy marginal = 0 (cả 2 nửa: +0.000/−0.002)** — cú swap v3 2026-06-20 sang cfo_normy cho non-cyclical KHÔNG thêm tín hiệu return vs ey+cfy+ps. Ứng viên đơn giản hoá.
4. **PS phải route-conditioned, không pool** — pooled marginal đổi dấu (IS +0.042 / OOS −0.031) nhưng per-route mạnh ở COMPOUNDER +0.082 / BANK +0.119 / RE +0.090, vô dụng POWER −0.007 / CYCLICAL −0.002. ⇒ route-gating PS của v3 ĐÚNG.
5. **pb_z = lens trực giao + thời-đại-mới** — raw yếu (IS −0.006 / OOS +0.068) nhưng **marginal cao thứ 2 sau ey** (+0.050, t=3.5; IS +0.023/OOS +0.065). Giữ làm trục timing/dislocation, không dùng standalone.
6. **FSCORE robustly thêm marginal TRONG gate** (+0.031 pooled; IS +0.059/OOS +0.025) — **nhiều hơn cả rating**. Ứng viên enhancer selection (chưa test trong custom30V).
7. **LEAD chưa chốt:** SECURITIES cfy IC **+0.246** (pooled, n~34/q) — cashflow-yield áp đảo ở chứng khoán; cần IS/OOS split trước khi tin (financials hiện giữ v2, không dùng cfy).

**THREAD (b)(c) REFRAME (2026-06-22): production V2.4 là RATING-BLIND trong cổng + selector yieldcombo đơn giản.** `custompitg = (quality=none, q2m5, gate=3)` ⇒ rating chỉ là CỔNG nhị phân ≤3, **level 1-vs-2 không làm gì** (QTILT chỉ sống ở mode audit `custompitgq`; trọng số namecap; chọn mã = yieldcombo rank(1/PE)+rank(1/PCF), đều rating-blind). ⇒ **nới cap-2 trong bull = mỹ phẩm** (cyclical cap-2 vẫn ≤3 = đã trong cổng); `cfo_normy` (thread b) cũng chỉ ở screener + mode audit, KHÔNG ở yieldcombo. Cả (b)(c) bản gốc đều ngoài production path.

**THREAD (c) ĐÓNG — value thắng MỌI regime, không có edge regime-SELECTION (2026-06-22, `probe_regime_momentum.py`).** fwd-profit_2M IC theo state DT5G: DOWN ey +0.148 / mom **−0.105**; NEUTRAL ey +0.107 / mom +0.030; **BULL ey +0.156 (t13, MẠNH NHẤT) / mom +0.002 (ZERO)**. Momentum(mom200) KHÔNG vượt value trong bull; value(1/PE) áp đảo mọi state, đỉnh ở BULL. ⇒ **không build selector regime-aware momentum**; giải thích R6 custom30B(pemom) WASH @50B (mom200 vô-edge). **Đòn bẩy regime duy nhất có cơ sở = EXPOSURE không phải SELECTION**: value edge đỉnh ở bull ⇒ park NHIỀU hơn ở bull với CÙNG value selection = bull-park (R5 +0.49pp marginal, đã có). *(SECURITIES cfy +0.246 = ẢO, chỉ 4 quý đủ N_MIN, đã loại — lens value chứng khoán thật = ey/ps.)* DT5G encoding: 1=CRISIS 2=BEAR 3=NEUTRAL 4=BULL 5=EXBULL.

**THREAD (b) ĐÓNG — v3 composite là IS-OVERFIT, GIỮ yieldcombo đơn giản cho V2.4 (2026-06-22, backtest thật, drift-controlled).**
- **Lệnh (cùng phiên, chỉ khác `BASKET_SELECT`):**
  ```bash
  # candidate v3latest:
  NAV_TOTAL_B=50 ETF_LIQ=custompitg BASKET_WT=namecap BASKET_SELECT=v3latest PARK_STATES="3:0.7" AUDIT_END=2026-06-19 $DNA_PYEXE pt_v23_audit_2014.py v23a none postbull 0 edge
  # baseline yieldcombo (production): BASKET_SELECT=yieldcombo, còn lại y hệt
  ```
- **CSV:** v3latest = `data/v23_..._etfliqcustompitg_wtnamecap_v3latest.csv` (đã preserve; ⚠️ `BASKET_SELECT` KHÔNG có hậu tố filename → v3latest từng ghi đè CSV R3, đã tách & khôi phục baseline).
- **Metric CONTEMPORANEOUS (cùng data state, đã khử drift):** yieldcombo FULL **28.60%** (IS 27.93 / **OOS 29.18**) Sh1.89 DD−18.9 | v3latest FULL **28.87%** (IS **29.33** / **OOS 28.40**) Sh1.91 DD−18.7 | self-check **0 VND** cả hai; recompute CSV khớp FULL.
- **Verdict:** v3latest +0.27pp FULL nhưng **dồn hết IS (+1.40), OOS THUA −0.78pp** → **IS-overfit, trượt chữ-ký robust** (PASS=cả hai dương). yieldcombo OOS tốt hơn. **GIỮ yieldcombo `rank(1/PE)+rank(1/PCF)`** cho production; KHÔNG nhận v3 composite làm selector.
- *Lưu ý drift:* R3 pinned 28.26 (snapshot 2026-06-15/19) đã trôi → **28.60** phiên này do as-of republish; dùng cặp contemporaneous trên cho đối chứng v3-vs-combo (KHÔNG so v3latest mới với R3 cũ).

## ⭐🟢 RECOVERY-PARK in FULL V2.4 harness — CLEAN WIN (2026-06-22, self-check 0 VND)
Recovery-deploy WIRED into pt_v23 (env `RECOVERY_PARK` via `cash_etf_states_by_date` hook; extend parking into CRISIS/BEAR when median liquid-universe pb_z deep-cheap, depth-scaled; pb_z causal prior-month). Survives ON TOP of the existing capit arm.
- **Lệnh (clean deploy config wmax=0.9):**
  ```bash
  NAV_TOTAL_B=50 ETF_LIQ=custompitg BASKET_WT=namecap BASKET_SELECT=yieldcombo PARK_STATES="3:0.7" \
  RECOVERY_PARK=1 RECOVERY_WMAX=0.9 RECOVERY_PBZ_DEEP=-0.7 AUDIT_END=2026-06-19 $DNA_PYEXE pt_v23_audit_2014.py v23a none postbull 0 edge
  ```
- **CSV:** `data/v23_golive_audit_2014_now_matpostbull_shrink0_edge_etfliqcustompitg_wtnamecap_recpark90z70.csv`
- **Metric (contemporaneous, restored data):** baseline R3 **29.92%**/Sh1.96/DD−18.5/Cal1.61 → **recovery wmax0.9 30.71%**/Sh1.98/**DD−17.5**/Cal1.76 | both self-check **0 VND**. Δ **+0.79pp CAGR, −1.0pp MaxDD (BETTER), +0.15 Calmar**. Fires 59 deep-cheap CRISIS/BEAR days (COVID+SCB).
- **Self-check note:** wmax=1.0 gives 30.97% but cash-flow err 12,628 VND (parking frac=1.0 edge: no cash cushion for JIT sweep). wmax=0.9 leaves cushion → EXACT 0 VND, captures ~all upside (−0.26pp vs 1.0). **Deploy 0.9.**
- **First real V2.4 enhancement of the 2026-06-21/22 session** that adds return AND cuts drawdown AND passes strict audit AND survives capit. Grounded in user conviction + value-IC-strongest-in-DOWN + large-n cheapness→payoff.
- **Caveat:** fires 59 days/2 episodes (COVID+SCB), all OOS (IS had no deep-cheap crisis) → opportunity-capture/fail-safe profile like DT5G, not a statistically-robust re-tunable knob.

**UPDATE 2026-06-22 — BEST CLEAN config + "margin" correction:**
- **Deploy config (clean, leverage-free): `RECOVERY_PARK=1 RECOVERY_WMAX=0.95 RECOVERY_PBZ_DEEP=-0.5`** → CAGR **31.81%** / Sh **2.02** / MaxDD **−16.4%** / Calmar **1.94** | self-check **0 VND**. vs baseline R3 29.92%: **+1.89pp CAGR, −2.1pp MaxDD (BETTER), +0.33 Calmar**. CSV `..._recpark95z50.csv`.
- **CORRECTION:** the parking vehicle CANNOT use margin (engine `simulate_holistic_nav.py` line 197: "ETF parking never uses margin"; buy caps at available cash). So earlier `wmax=1.5` was NOT leverage — it was a STEEPER idle-cash deployment (deploy ~full cash at MODERATE cheap pb_z~−0.5). The +1.9pp/−2.1pp DD is **LEVERAGE-FREE** (no borrow, no margin-call risk) — better than margin.
- **Self-check root:** `etf_frac=1.0` (deploy 100% pool = zero cash cushion) → JIT-sweep rounding residual (12.6k–54k VND, transient, final-NAV exact). Cap at **0.95** (5% cushion) → EXACT 0 VND, captures ~all upside (31.81 ≥ the dirty 1.0/1.5 runs).
- **Robust family (all beat baseline, better DD):** 0.9/−0.7 → 30.71% (gentle) … 0.95/−0.5 → 31.81% (aggressive). Deployment aggressiveness = (wmax, deep); same 59 fire-days. **Deploy 0.95/−0.5 (clean best).**
- **REAL margin (>100%)** would need `max_gross_exposure` on the STOCK book (real borrow, cash<0) — SEPARATE mechanism, riskier, optional future build; idle-cash 0.95 already captures the cheap-deploy edge leverage-free. **trading_rules v1.3 regime-cap 1.5x = for that future margin path, not this idle-cash config.**
- Status: PROPOSED V2.4 add, paper → user go-live approval + Spyros review.

## 🟢 RECOVERY-DEPLOY (valuation-conditioned re-risk) — thesis CONFIRMED, rare-firing opportunity-capture (2026-06-22)
Luận điểm user: cơ hội bất đối xứng ở phục hồi CRISIS→BEAR + định giá rẻ, KHÔNG phải đòn bẩy EXBULL. Validated qua 2 bước:
- **Event-study** (`probe_recovery_signal.py`): deploy trong CRISIS/BEAR fwd-6M VNINDEX = naive +0.2% vs **+cheap(med pb_z≤−0.3) +19.8% win100%**; rate signals (refi/deposit) LAG & không phân biệt. Gate định-giá-vs-lịch-sử tự lọc dao rơi: **né mid-2022 (pb_z +0.75 = vẫn đắt dù −25% từ đỉnh), bắt COVID-2020 (pb_z −0.78)**. ⇒ KHÔNG cần overlay lãi suất; KHÔNG hồi sinh EASING_FLOOR.
- **Allocation backtest** (`backtest_recovery_alloc.py`, VNINDEX-exposure, deposit-thật+borrow10%+T+1+ramp3+TC0.1%): baseline DT5G-curve 14.7%/Sh1.18/DD−18.4 → recovery mild(C.35/B.55) **15.3%/Sh1.21/DD−18.4** → deep(C.70/B.70) 15.8%/Sh1.24. **MaxDD KHÔNG đổi** (deploy chỉ khi rẻ=gần đáy). Self-check: T+1 lag, pb_z/deposit causal, fire 59 phiên.
- **BẢN CHẤT (trung thực):** IS 2014-19 y hệt (14.3%) — signal CHƯA BAO GIỜ fire in-sample; toàn bộ edge = **2 episode/59 phiên (COVID + post-SCB), đều OOS**. Profile = DT5G: opportunity-capture hiếm nổ, DD-free khi nổ, KHÔNG robust thống kê từ 2 sự kiện. **Deploy CONSERVATIVE (mild), đừng tune sâu.** Caveat: VNINDEX-proxy, chưa wire vào custom30V allocator (baseline 14.7≠V2.4 28; đây là increment exposure-timing).

## 🟡 2011-EXTENSION: crisis-buy + MARGIN is REGIME-CONDITIONAL — deposit-gate is the fix (2026-06-22)
Mở rộng recovery-deploy + margin về **2011** (data FA/giao dịch/VNINDEX đã có; regime = base `vnindex_5state` chạy từ 2000 vì DT5G chỉ 2014+; borrow = **deposit+4% era-aware**, vì margin VN 2012 ~18–24%/yr KHÔNG phải 10%). File `backtest_recovery_alloc_2011.py`.
- **PHẢN BIỆN trực giác "2012 great buy" (ở tầng index-timing):** trong **2011–13**, BASELINE (0% trong crisis, **ăn lãi tiền gửi 14%**) **THẮNG mọi biến thể deploy**: baseline **+8.4%** vs recovery-deep +2.9%, margin1.5 +7.1%. Nguyên nhân: deposit 14% (opp-cost tiền mặt khổng lồ) + hồi phục **hình-L chậm** (pb_z rẻ từ giữa-2011 nhưng VNINDEX mài 433→358 suốt 2012, không V-shape như COVID).
- **FIX = DEPOSIT-GATE:** scale deploy theo điều kiện tiền tệ `m=clip((dep_ceil−deposit)/(dep_ceil−dep_floor),0,1)`, floor6%/ceil12%. Lãi rẻ→deploy đủ; lãi cao→giữ tiền mặt dù pb_z rẻ. Dung hợp 2 lệnh user: bet-khi-rẻ(pb_z) + thận-trọng-khi-macro-xấu(lãi cao).
- **Kết quả `+DEPgate m1.5`:** full 2011–26 CAGR **12.8% (best)** / Sharpe **1.11 (best)** / MaxDD **−18.7% (=baseline, xoá −10pp drawdown của margin trần)** / Calmar **0.68 (best)** | 2011–13 **+8.4% (=baseline, gate chặn dao rơi 2012)** | 2020–26 +17.9% (giữ phần thắng COVID). Bền với borrow spread 8%.
- **FREE INSURANCE:** deposit chưa bao giờ >12% trong 2014–26 → gate **DORMANT** kỷ nguyên DT5G (17.0% vs ungated 17.2%, ~0 chi phí in-sample) nhưng cứu +5.5pp ở crisis lãi-cao 2012. Cùng profile fail-safe như DT5G → **nên port vào production recovery-park làm bảo hiểm forward: 0 thay đổi 31.81% đã pin, bảo vệ một crisis kiểu-2012 tương lai.**
- **Margin AN TOÀN suốt:** worst NAV-drop khi đòn bẩy chỉ −7.4% vs ngưỡng call verified −44%(1.5x)/−61%(1.3x) → buffer 37–54%, không suýt call lần nào, kể cả borrow 8%. Margin nổ 2012-01, 2012-11, COVID-2020, 2021, 2023, 2025.
- **CAVEATS:** (1) tầng VNINDEX-exposure ≠ stock-selection — "2012 great buy" của user vẫn có thể đúng cho stock-picker chất lượng (index bị NH/BĐS kéo); test này chỉ nói index-TIMING nên giữ 14% cash. (2) ngưỡng deposit 6/12% neo-kinh-tế chứ không grid-fit; chỉ 1 crisis (2012) kích cạnh-cao = n=1. (3) **PE pre-2014 VẪN HỎNG** (median liquid PE ~2 → bất khả) → không dùng được Fed-model 1/PE thật, phải proxy bằng LEVEL lãi suất. **Re-flag Winston.**
- Status: R&D finding, paper. Next: port deposit-gate vào `pt_v23` RECOVERY_PARK + thêm `money_condition` vào `trading_rules` deep_cheap_recovery_override.

## 🟢 2012 crisis-buy CONFIRMED at STOCK-SELECTION layer — reconciles the index hold-cash (2026-06-23)
`probe_stockpick_2012.py`: rổ **quality+deep-value top8** (NP_P0>0, FSCORE≥5, ROE5Y≥5%, DebtEq<3, rank pb_z asc), lập hàng tháng, forward 6M/12M vs VNINDEX vs cash(deposit). PE pre-2014 corrupt (không dùng); DY NULL pre-2013-05 (không test được dividend-tilt).
- **12M: MEAN rổ +40.8% vs VNINDEX +16.0% vs cash +9.2%** (14 forms 2011-09…2013-05); vs_cash **+31.6pp, win-vs-cash 86%**. Forms H2-2012/đầu-2013 (lãi rơi 12→9→7.5%): 2012-09 **+43.8%**, 2012-10 **+52.3%**, 2013-01 **+83.0%**, 2013-03 **+75.7%** — đè bẹp index+cash.
- **HÒA GIẢI:** cả hai kết quả đúng — index-timing nói giữ 14% cash (chỉ số là dao rơi do NH/BĐS), stock-selection nói rổ chất lượng+rẻ hồi 40–83%. ⇒ **alpha 2012 ở CHỌN MÃ, không ở canh chỉ số.** Trí nhớ user ĐÚNG ở tầng cổ phiếu. Ủng hộ deploy recovery ở **tầng stock-picker** = đúng cơ chế production recovery-park (`pt_v23` RECOVERY_PARK → custom30V).
- **Ủng hộ deposit-gate:** forms H1-2012 (lãi 12–14%) VẪN LỖ (2011-09 −16.8%, 2012-04 −0.6% 12M); mã thắng dồn **sau giữa-2012 khi lãi đã hạ** → entry tốt nhất khi lãi đã cắt, không phải lần đọc pb_z-sâu đầu tiên.
- **CAVEATS:** (1) **bias sống sót** — `ticker_prune` curated bằng hindsight → +40% **bị thổi lên**, hướng vững/số lạc quan. (2) thanh khoản 2012 mỏng (top8 từ 40–80 mã) + slippage thật ăn bớt. (3) picks tập trung họ **PetroVietnam** (PVS/PVD/PGS/DPM) = theme re-rating 2013, rủi ro tập trung. (4) DY NULL pre-2013-05 → chưa test được carry cổ-tức>lãi-gửi user nhớ.
- Status: R&D finding, paper. Củng cố recovery-park-ở-tầng-stock-picker cho go-live.

## 🟢 DEPOSIT-GATE ported into pt_v23 RECOVERY_PARK — DORMANT floor=7.5 chốt default (2026-06-23)
Wire money-condition `m=clip((CEIL−deposit)/(CEIL−FLOOR),0,1)` vào deploy của RECOVERY_PARK (nhân vào `frac`), deposit causal ffill từ `DEPOSIT_EVENTS`. Đo 3 run (config `RECOVERY_WMAX=0.95 RECOVERY_PBZ_DEEP=-0.5 AUDIT_END=2026-06-19`), **tất cả self-check 0 VND**:
| run | avg m | CAGR | Sharpe | MaxDD | Calmar | NAV |
|---|---|---|---|---|---|---|
| gate OFF (regression) | — | **31.81%** | 2.02 | −16.4% | 1.94 | 1561.18B |
| **DORMANT floor=7.5** | **1.00** | **31.81%** | 2.02 | −16.4% | 1.94 | **1561.18B** |
| ACTIVE floor=6 | 0.85 | 30.83% | 1.98 | −17.4% | 1.77 | 1422.87B |
- **Dormant-7.5 = BYTE-IDENTICAL baseline** (gate chưa cắn lần nào: 2014–26 deposit ≤7.5% → m=1 trên cả 59 ngày fire). **0 thay đổi 31.81%** → bảo hiểm forward thuần.
- **Active-6 BỊ LOẠI:** −0.98pp CAGR + xấu mọi metric, vì cắt nhầm cú deploy SCB-2022 (avg m=0.85) mà 2022 sau đó hồi mạnh (rally 2023).
- **Vì sao floor6 thắng ở test-index nhưng thua ở đây:** giá trị bảo vệ của gate nằm TOÀN BỘ ở môi trường lãi >7.5% kiểu-2012 — `pt_v23` 2014–26 không có; floor6 chỉ chạm cú 2022 (lãi nâng phòng thủ, thị trường vẫn hồi) → thuần chi phí. floor7.5 phân biệt đúng crisis-thật vs nâng-phòng-thủ. Khớp macro-view SBV-hậu-2011 kỷ luật hơn.
- **CHỐT default: `RECOVERY_PARK=1 RECOVERY_WMAX=0.95 RECOVERY_PBZ_DEEP=-0.5`** (deposit-gate ON mặc định floor 0.075). = baseline y hệt hôm nay + tripwire chỉ võ trang khi lãi >7.5%. `trading_rules` v1.5 đồng bộ floor 0.075. Code: `pt_v23_audit_2014.py` (import DEPOSIT_EVENTS, `_dep_asof`/`_dep_m`, env `RECOVERY_DEP_GATE/FLOOR/CEIL`). Status: PROPOSED V2.4 add, paper → user duyệt + Spyros review.

## 🟢 FED-SPREAD-GATE tested + DATA-DRIFT correction (2026-06-23)
- **(A) Fed-spread-gate** (m theo market eyield−deposit = `1/VNINDEX_PE − dep`, dùng `VNINDEX_PE` SẠCH — chỉ per-stock `t.PE` hỏng, Winston xác nhận = Close_adj/EPS understated). Wire vào `pt_v23` `RECOVERY_GATE_MODE=fed` (floor0/ceil1.5%) + index-backtest. **Kết quả pt_v23: fed = deposit = baseline BYTE-IDENTICAL** (NAV 1396.51B/30.63%/Sh1.97/DD−17.5/Cal1.75, 0 VND cả ba). Replicate m trên 59 ngày fire: **m_fed=1.00 VÀ m_dep=1.00 khắp nơi** (fire windows 2020-03 spread+3.2%, 2020-04 +3.0%, 2022-11 +1.8% đều >ceil; deposit ≤7.5% <floor). Hai money-gate **thật sự dormant** — PE thị trường đồng ý "deploy" mọi cửa sổ in-sample. Khác biệt fed-vs-deposit chỉ lộ ở crisis-lãi-cao tương lai (hoặc pre-2014).
- **DATA-DRIFT (quan trọng):** baseline **31.81% (hôm qua/sáng) → 30.63% (giờ)** do `ticker_prune` refresh giữa snapshot (ngày→2026-06-23; corp-action DTD ex-2026-06-22 reset hệ số). Lần đầu tôi đọc fed "−1.18pp" = **so với baseline cũ stale, KHÔNG phải lỗi fed** — controlled same-snapshot 3-run chứng minh cả ba y hệt. **Số tuyệt đối trong registry sẽ trôi theo data; DELTA enhancement mới ổn định.**
- **Delta hiện tại (snapshot 2026-06-23):** R3 baseline 29.00%/Sh1.90/DD−18.5/Cal1.56 → recovery-park 0.95/−0.5 30.63%/Sh1.97/DD−17.5/Cal1.75 = **+1.63pp CAGR, −1.0pp MaxDD, +0.19 Calmar, 0 VND**. (prev +1.89pp; delta bền với drift.)
- **Quyết định:** giữ **deposit-gate-7.5 làm default production** (input DEPOSIT_EVENTS robust, đơn giản, nhanh hơn — eyield của fed LAG crash nhanh vì PE prior-month); **fed-gate giữ lại làm alternative đã-test có doc** (`RECOVERY_GATE_MODE=fed`) tôn trọng ý dùng PE thị trường của user. Cả hai byte-identical in-sample.

## 🟢 REAL-MARGIN self-check FIXED + 1.3x chốt làm trần (1.5x LOẠI: nổ tail COVID) (2026-06-23, cập nhật)
- **Self-check FIX:** engine ghi `interest` (deposit/borrow) mỗi ngày vào nav_history; pt_v23 cash-flow self-check **trừ ra** → margin runs giờ **EXACT 0 VND** (trước 9–21M = đúng lãi vay chưa log, đã chứng minh). **Pin được.**
- **Clean same-snapshot:** leverage-free 30.72%/Sh1.97/DD−17.5/Cal1.76 | **MGE1.3 32.22%/Sh2.03/DD−15.5/Cal2.08** | MGE1.5 31.65%/Sh1.83/**DD−32.5**/Cal0.97 — cả ba 0 VND.
- **⚠️ PHÁT HIỆN RỦI RO then chốt:** −32.5% của 1.5x = **COVID-2020** (đỉnh 2020-01-22 NAV262B → đáy 2020-03-31 177B, hồi 2020-10): 1.5x vay tới **−57.3B** lao vào cú sụp −34% → đòn bẩy khuếch đại đáy (bắt-dao-rơi-bằng-margin). Ở **1.3x cùng cú COVID lại KHÔNG vượt DD thường** (đáy 1.3x là episode 2025 lành −15.5%, chỉ vay −25.6B). 1.5x còn **fragile** (snapshot trước −16.3% → giờ −32.5%).
- **CHỐT: 1.3x = trần margin robust** (+1.50pp CAGR, DD −15.5 TỐT HƠN leverage-free, Calmar 2.08, 0 VND). **LOẠI 1.5x.** `trading_rules` v1.6 siết override 1.50→1.30 (tail DD bind trước cả call-buffer).
- Code: engine `_interest_today` + nav `interest` col; pt_v23 self-check trừ interest; `MGE/MGE_CAPIT_ONLY/BORROW_ANNUAL` env. Vẫn là đòn bẩy THẬT → Spyros + user duyệt; go-live giữ leverage-free. 1.3x margin = nâng cấp hậu-go-live (giờ sạch + DD-bounded).
### (lịch sử) REAL-MARGIN branch (CAPIT-only) — accretive nhưng self-check chưa sạch + là đòn bẩy THẬT (2026-06-23)
Nhánh MỚI `pt_v23`: `MGE` env mở `max_gross_exposure` trên sổ CK + `margin_tiers={CAPIT}` → **chỉ nhóm washout deep-cheap được vay** (đòn bẩy thật, cash<0, charge borrow), CAPIT size được thêm headroom `(MGE−1)×size`. Khác recovery-park (tiền nhàn, gross≤100%): đây là **>100% thật** nhưng chỉ rơi vào washout, không vay ở thường/EXBULL. Env: `MGE`, `MGE_CAPIT_ONLY`, `BORROW_ANNUAL`.
- **Same-snapshot:** leverage-free 30.63%/Sh1.97/DD−17.5/Cal1.75 → **MGE1.3 31.40%/1.99/−16.5/1.90** → **MGE1.5 31.90%/2.02/−16.3/1.95**. Margin **tốt hơn MỌI chiều**: +0.77/+1.27pp CAGR ĐỒNG THỜI MaxDD thấp hơn + Calmar/Sharpe cao hơn (lệnh washout vay được nâng đáy NAV).
- **Bền với lãi vay:** borrow 0/10/14% → NAV 1574.95/1574.92/1574.91B đều 31.90%. Vay ngắn-hạn trong washout, trả khi hồi → carry không đáng kể vs payoff.
- **⚠️ Self-check CHƯA sạch (chưa pin):** cash-flow err 9.0M@1.3x / 15.2M@1.5x@10% / 21.2M@14%, **chứng minh = tiền LÃI VAY** (engine trừ lãi vào cash không tạo tx row; check không cộng). PROOF: borrow=0 → err **0 VND**; err scale tuyến tính theo lãi; final-NAV identity luôn = 0 → **KHÔNG rò tiền**. Để pin: thêm số hạng lãi-vay vào cash-flow self-check (1 fix) hoặc log lãi thành tx row.
- **RỦI RO:** đòn bẩy THẬT (cash<0), gross đỉnh 1.3–1.5x chỉ trong washout. Buffer verified: call ở −44% (1.5x) vs worst washout DD −7.4% → an toàn. **Cần Spyros review + user duyệt** trước mọi dùng ngoài R&D — KHÁC hẳn recovery-park leverage-free.
- Status: R&D, paper, **NOT pinned**. Go-live giữ **LEVERAGE-FREE** (recovery-park 0.95). Real-margin = nâng cấp hậu-go-live tùy chọn, chờ fix self-check + Spyros.

**META — 8L research 2026-06-21/22: 4 enhancement ứng viên ĐỀU trượt OOS/mỹ phẩm** → FSCORE-tilt (âm), rating-tilt (dilutive), momentum-regime (no edge), v3-composite (IS-overfit). **Production simple yieldcombo = robust-optimal đã được xác nhận** → de-risk go-live 2026-06-30 (đừng thêm phức tạp).

**THREAD (a) — FSCORE enhancer: proxy NEGATIVE (2026-06-21, `probe_fscore_select.py`).** Pre-backtest proxy (top-30 of top-60 liquid, gate≤3, equal-wt mean profit_2M, 47 quý): thêm `FS_W*rank(FSCORE)` vào điểm yieldcombo **LÀM TỆ** mọi trọng số (FS_W 0.25/0.5/0.75/1.0 = −0.27/−0.34/−0.24/−0.46pp vs base 3.80%), cả IS(1.55) lẫn OOS(5.79), win%q<50. **Vì sao:** IC-biên +0.041 của FSCORE là hiệu ứng *chiều rộng* (~1000 mã gate); KHÔNG sống trong rổ top-30-value cô đặc giữa 60 mã thanh khoản mà custom30V build (FSCORE bị nén + kéo ngược trục value). ⇒ **Đừng đốt full backtest cho dạng tilt ngây thơ**; chuyển hướng: FSCORE làm GATE đáy (loại bottom-FSCORE khỏi pool trước khi rank value) hoặc dạng interaction, chỉ backtest form nào vượt base trong proxy trước. *(Proxy không NAV/cost; full pt_v23 vẫn là trọng tài cuối.)*

**H1 (R&D Q3 program) — FSCORE BOTTOM-EXCLUSION gate: proxy NEGATIVE, H1 ĐÓNG (2026-07-05, `probe_fscore_exclude.py`, job `Taylor_20260705_020935`).** Đã theo đúng hướng thread-(a) chỉ ra (loại đuôi FSCORE thấp TRƯỚC khi rank value, KHÁC additive-tilt): trong pool top-60 liquid gate≤3 mỗi quý, DROP bottom-q FSCORE (q∈{10%,20%}, 2 điểm — KHÔNG grid) rồi rank yieldcombo=rank(1/PE)+rank(1/PCF) chọn top-30, 47 quý. Kết quả **LÀM TỆ đơn điệu**: base mean2M 3.80% (IS 1.55 / OOS 5.79) → excl-10% 3.42% (−0.38pp; IS 1.21 / OOS 5.36; win%q 32%; drop TB 4.8 mã) → excl-20% 3.03% (−0.77pp; IS 0.62 / OOS 5.15; win%q 26%; drop TB 11.7 mã). **FAIL cả 2 điểm ở CẢ IS lẫn OOS + win%q<<50%.** **Vì sao (diagnostic):** trong pool top-60 liquid+gated, cohort bottom-20%-FSCORE có fwd2M +2.53% ≈ phần còn lại +2.47% (edge +0.06pp = nhiễu) và độ rẻ y hệt (yieldcombo-rank 1.00 vs 1.02) → FSCORE KHÔNG có sức tách trong universe cô đặc này; alpha avoid-low-F của Piotroski là hiệu ứng *chiều rộng* (~1000 mã, phần lớn junk illiquid) đã bị GẠT SẴN bởi gate rating≤3 + lọc thanh khoản top-60 + rank value. Loại tên chỉ làm co pool → pick top-30 phải với sang tên value kém hơn → dilute. ⇒ **KHÔNG lên harness. H1 đóng ở proxy tier** — không đề xuất env `BASKET_FS_FLOOR`. FSCORE (mọi dạng: additive-tilt thread-(a) VÀ exclusion-gate H1) không cải thiện custom30V. *(Proxy không NAV/cost; guardrail: BQ_CACHE_THREADS=1, PIT panel frozen `value_panel_2014.csv`, không dùng profit_* làm filter.)*

**T2 (R&D Q3 program) — IC-PANEL EXTENSION, 4 new lenses: only H6a MAX5_1M survives tier-1 (2026-07-05, `ic_panel_ext_q3.py`, job `Taylor_20260705_075638`).** Extended the frozen 2026-06-21 marginal-IC panel with 4 candidate lenses on the SAME PIT input (`value_panel_2014.csv` collapsed 1/ticker/q, 50 quarters, 53.5k obs / 24.2k in-gate), SAME machinery: marginal IC = residualize rank(lens) on the value block {ey=1/PE, cfy=1/PCF, ps=1/PS, neg_pbz} per quarter, in-gate (as-of rating≤3), split IS(2014-19, 22q)/OOS(2020+, 25q) + crash%(profit_2M<−20) by lens quintile. New file (frozen `ic_panel_8l.py` untouched, imports its `load/marginal_ic_series/summ`; NO production strategy file changed). PIT: financial lenses merge_asof on `Release_Date`≤obs; daily-micro windows strictly backward (end-of-day at obs). Artifacts `data/ic_panel_ext_q3.csv` + `..._quintile.csv`.

| lens | expect | raw IC gate | mIC-gate IS | mIC-gate OOS | t IS / OOS | crash% Q1→Q5 | verdict |
|---|---|---|---|---|---|---|---|
| **H6a MAX5_1M** (mean top-5 daily ret, 21-sess) | −IC | **−0.060** | **−0.047** | **−0.042** | −1.9 / −2.6 | 4.2→4.2→4.4→5.7→**10.1** | **ELIGIBLE tier-2 proxy** |
| H6b limit_freq_1M (freq raw-ret≥0.065, 21-sess) | −IC | −0.057 | −0.026 | −0.049 | −1.2 / −2.9 | 3.8→7.1→1.8→6.0→9.8 | CLOSED tier-1 |
| H4 accruals (Sloan: (NP_TTM−CFO_TTM)/Assets) | −IC | −0.031 | +0.010 | −0.027 | +0.3 / −1.1 | 5.0→4.0→5.6→5.9→7.8 | **INVALID** (unit bug, see below) |
| H5 dividend yield (DY, cash) | +IC | +0.009 | −0.017 | −0.002 | −0.8 / −0.1 | 6.9→9.7→3.9→4.2→3.7 | CLOSED tier-1 |

- **H6a MAX5_1M = the one survivor** — the lottery/MAX effect (Bali-Cakici-Whitelaw 2011) is a REAL marginal risk axis beyond value: names with the largest recent daily-return spikes have LOWER forward 2M return AND >2× the crash rate (top quintile 10.1% vs 4.2% bottom) — the ONLY lens hitting mIC-gate ≤ −0.03 in BOTH halves (−0.047 IS / −0.042 OOS, sign+magnitude both hold). It is a lottery/short-reversal axis, orthogonal to the value block custom30V ranks on ⇒ natural tier-2 form = an **EXCLUSION/penalty overlay** (avoid lottery-like names inside the value basket), NOT a value tilt. NOT yet backtested in custom30V.
- **H6b = same effect, cruder/noisier** — directionally identical (raw −0.057, crash rises to 9.8%) but limit-hit is a sparse count (many zeros; +0.065 raw threshold is a HOSE-only proxy — HNX/UPCOM have wider limits) → IS marginal only −0.026 (misses −0.03) + crash non-monotone. H6a is the continuous, robust form of the same signal; H6b adds nothing over it.
- **H4 accruals CLOSED** — mild raw −0.031 but marginal FLIPS +0.010 in IS: the value block (esp. cfy=1/PCF) already encodes cashflow-vs-earnings quality, so residualized accruals add no return signal. Crash tilts up directionally (5.0→7.8%) but not monotone.
- **⚠️ H4 result INVALID (found 2026-07-20, job `Taylor_20260720_111429` / `Winston_20260720_114006`):** `ic_panel_ext_q3.py:57-60` built `accruals` as `NP_TTM/Assets − CF_OA_P0..P3(summed)`, per the code comment `CFO_TTM/Assets` — but `bigquery_dictionary.json` mislabeled `CF_OA_P0` as a ratio "over assets" when it is actually **raw VND** (same order of magnitude as `NP_P0`, e.g. HPG 2026Q1 CF_OA_P0=6.82e12). So the "accruals" fed into this panel was really `NP_TTM/Assets − CFO_TTM_raw` — not a valid earnings-quality ratio, closer to a scale/size proxy. **Do not cite this H4 row or the CLOSED verdict above as evidence on accruals.** Dict fixed same job. See `mike/agents/Taylor/factor_gap_audit_20260718.md` Việc 2 for the corrected re-run (accruals + gross profitability with proper units) — both came back NO-GO there too, but for the right reasons (signal absorbed by 1/PCF), not this bug.
- **H5 dividend yield CLOSED** — no return edge in-gate (marginal −0.017/−0.002, fails ≥+0.03), BUT crash-protective (high-DY Q5 3.7% vs low-DY Q1-2 6.9-9.7%) — a defensive quality, not alpha; DY correlates with 1/PE cheapness already captured. (Caveat: `DY` field used as-is per data dict = cash-div yield; stock dividends not cleanly separable.)
- **Guardrails met:** direct BQ, `profit_*` used ONLY as IC target never as feature, PIT strict (Release_Date merge_asof + backward-only daily windows), universe = in-gate rating≤3 on the frozen panel = same frame as the 2026-06-21 panel. Proxy tier only (no NAV/cost). **Next if pursued: H6a as a penalty/exclusion overlay in a full `pt_v23` custom30V backtest** (tier-2) — the only candidate worth the compute; H4/H5/H6b do not advance.

**Wave1/H6a (R&D Q3 program) — MAX5_1M LOTTERY-EXCLUSION overlay: proxy NEGATIVE, H6a ĐÓNG (2026-07-05, `probe_max5_exclude.py`, job `Taylor_20260705_085946`).** Đã theo đúng dạng tự nhiên registry chỉ ra (loại đuôi lottery-like TRƯỚC khi rank value, KHÔNG phải value-tilt — đảo chiều lens của H1): trong pool top-60 liquid gate≤3 mỗi quý, DROP top-q MAX5_1M cao nhất (q∈{10%,20%}, 2 điểm — KHÔNG grid) rồi rank yieldcombo=rank(1/PE)+rank(1/PCF) chọn top-30, 47 quý. MAX5_1M gắn as-of mỗi quý (BQ trailing-21-session, end-of-day at obs, backward-only — SQL y hệt `ic_panel_ext_q3.attach_new_lenses`; coverage pool 1.00; fail-safe giữ tên NaN-max5). Kết quả **LÀM TỆ đơn điệu (FAIL cả 2 điểm ở CẢ IS lẫn OOS)**: base mean2M 3.80% (IS 1.55 / OOS 5.79) → excl-10% 3.63% (−0.17pp; dIS −0.10 / dOOS −0.24; win%q 43%; drop TB 6.9 mã) → excl-20% 3.47% (−0.33pp; dIS −0.49 / dOOS −0.19; win%q 49%; drop TB 12.9 mã). **So H1 neg-control: H6a ÍT hại hơn** (H1 excl-10% −0.38pp win 32% / excl-20% −0.77pp win 26%) — "tốt hơn baseline H1" đúng theo tương đối, nhưng **vẫn FAIL luật tuyệt đối ≥base cả IS/OOS** ⇒ đóng. **Vì sao (khác H1 — quan trọng):** cohort edge lottery **CÓ THẬT** trong pool cô đặc (top-20%-MAX5 fwd2M +2.02% vs rest +2.60% = **+0.59pp**, KHÁC H1 nơi FSCORE-edge chỉ +0.06pp nhiễu) — nhưng KHÔNG dịch được thành cải thiện basket vì **value-rank ĐÃ bắt sẵn phần lớn né-lottery**: tên lottery-like sẵn RẺ HƠN (value-rank pct 0.47 vs 0.52) nên yieldcombo top-30 đã under-weight chúng; exclusion cứng chỉ co pool → substitute sang value kém hơn → dilute nhẹ. **Peek EXPLORATORY (non-gating) dạng SOFT-PENALTY** (score = yieldcombo − λ·rank(max5), λ∈{0.5,1.0}) cũng KHÔNG cứu được: λ=0.5 phẳng (−0.01pp, no-op vì penalty quá yếu để đổi pick), λ=1.0 dIS +0.09 nhưng dOOS −0.40 (net −0.17pp) → không vượt ≥base cả 2 nửa. ⇒ **CẢ HAI vehicle (hard-exclusion VÀ soft-penalty) đều fail** dù signal thật → **KHÔNG lên harness. H6a đóng ở proxy tier** — không đề xuất env `BASKET_MAX5_PENALTY`. Lottery/MAX effect là trục risk thật ở *chiều rộng* panel nhưng redundant với value trong universe custom30V cô đặc (giống hệt cơ chế H1). *(Proxy không NAV/cost; guardrail: BQ_CACHE_THREADS=1, PIT `value_panel_2014.csv` frozen + backward-only micro, không dùng profit_* làm filter, không sửa production file.)*

**Wave1/H7 (R&D Q3 program) — EVEB route-aware yieldcombo swap cho D&A_HEAVY: proxy NEGATIVE, H7 ĐÓNG (2026-07-05, `probe_route_eveb_h7.py`, job `Taylor_20260705_100229`).** TIER-2 proxy (bar CAO hơn H1/H6a: phải thắng **≥+0.3pp CẢ 2 nửa**, không chỉ ≥base) vì H7 là họ hàng gần của composite-v3-as-selector đã bị **bác toàn cục** (IS-overfit, −0.78pp OOS) — prior THẤP. Thiết kế: pool top-60 liquid gate≤3 mỗi quý, chọn top-30 theo yieldcombo, 47 quý (`ic_panel_8l.load()` frozen PIT panel). **base** = rank(1/PE)+rank(1/PCF) mọi tên; **H7** = với tên ∈ `DA_HEAVY_SET` (24 tên NAME-level DA/Rev≥5%, copy verbatim từ `rating_8l.py`) thay leg rank(1/PCF)→rank(1/EVEB), tên ngoài route giữ nguyên. **PE/PCF/EVEB kéo TƯƠI từ `tav2_bq.ticker` tại đúng (ticker,time) quý-cuối** — KHÔNG dùng PE/PCF frozen của panel: panel đã drift khỏi live table do adjust giá cộng dồn per-ticker (GMD 2023-01-31 panel PE 12.14 vs live 16.05, PCF 5.18 vs 6.85, cùng rescale 1.32×), nên trộn 1/PE-frozen với 1/EVEB-live sẽ lệch cơ sở cross-section; kéo cả 3 leg tươi ⇒ base & H7 chung MỘT adjustment basis, vẫn PIT (mỗi giá trị đọc tại `time` của nó). DA trong pool TB **4.0 tên/quý** (max 11), pool EVEB>0 cov 0.82, swap đổi top-30 ở **22/47 quý**. Kết quả **FAIL rõ (cả 2 nửa dưới bar, OOS âm)**: base mean2M 2.87% (IS 0.19 / OOS 5.22) → H7 2.88% (IS 0.29 / OOS 5.16); **dIS +0.09pp** (< +0.30 bar), **dOOS −0.06pp** (ÂM), win%q 30%. ⇒ **ĐÓNG ở proxy tier — KHÔNG thử soft-penalty/biến thể khác/NAV harness** (đúng luật đã định trong plan cho prior thấp). **Vì sao:** swap chỉ chạm ~4 tên/quý và chỉ là chỉnh rank leg-2 nhẹ → hầu như không đổi pick; golden-tier IC của EVEB ở nhóm D&A_HEAVY vốn chỉ +0.01 OOS-robust (mỏng) — đúng như prior. v3_da (`rating_8l.py` default 2026-07-04) vẫn giữ nguyên vai trò **diagnostic value-axis/zone**, KHÔNG ai downstream đọc cho NAV; H7 không đề xuất wire gì vào selector. *(Proxy directional không NAV/cost/T+1; guardrail: BQ trực tiếp không cache, PIT nghiêm, không dùng profit_* làm feature, KHÔNG sửa rating_8l.py/production.)*

**Wave1/H3 (R&D Q3 program) — VOL-MANAGED BAL exposure overlay: FULL-NAV harness FAIL, H3 ĐÓNG (2026-07-05, `pt_v23_audit_2014.py` env `VOLMANAGE_BAL`, job `Taylor_20260705_100245`).** Đây là **DD-cutter, KHÔNG phải selector** (Barroso-Santa-Clara 2015 JFE), test đúng cảnh báo phản biện Cederburg-O'Doherty-Wang-Yan 2020 JFE (vol-managed momentum OFTEN FAILS OOS dưới turnover cost). Thiết kế **cap ≤1.0 KHÔNG lever, σ_target=IS-median KHÔNG tune**: khi bật, sleeve BAL tách stock (cb) + cash (cc, deposit=0), `m = min(1, σ_target/σ_realized_126d)`; σ_realized = rolling-126 std của **chính return-series book BAL**, **causal** (`.rolling(126).std().shift(1)` — chỉ dùng returns < ngày scale); σ_target = **MEDIAN của σ_realized trên IS 2014-2019, tính 1 lần** (14.7% ann @1.0x). Env OFF-default → combine loop **byte-identical baseline** (path `not VOLMANAGE_BAL` = code gốc; baseline chạy lại 27.34% khớp họ R3). Config chính 1.0x + sensitivity ±20% (0.8x/1.2x, KHÔNG grid rộng). **Contemporaneous** AUDIT_END=2026-06-19, threads=1, NAV 50B, `PARK_STATES=3:0.7 ETF_LIQ=custompitg BASKET_WT=namecap BASKET_SELECT=yieldcombo`. TC resize 0.075%/side **đã nằm TRONG CAGR báo cáo**.

| config | FULL CAGR | OOS CAGR (give-up) | OOS Sh | OOS Cal | OOS MaxDD | mean m | scaled days | vol turnover | TC drag |
|---|---|---|---|---|---|---|---|---|---|
| **baseline** | **27.34** | **27.89** | **1.80** | **1.58** | **−17.6** | — | — | — | — |
| VM 1.0x | 24.51 | 24.16 (**−3.73pp**) | 1.74 ↓ | 1.50 ↓ | −16.1 | 0.870 | 1605/3107 (52%) | 1,279B | 960M |
| VM 0.8x | 23.02 | 22.93 (**−4.96pp**) | 1.73 ↓ | 1.50 ↓ | −15.2 | 0.778 | 2049/3107 (66%) | 1,274B | 955M |
| VM 1.2x | 25.68 | 25.52 (**−2.37pp**) | 1.75 ↓ | 1.50 ↓ | −17.0 | 0.932 | 1106/3107 (36%) | 1,158B | 868M |

**VERDICT: FAIL mọi điều kiện PASS trừ MaxDD → H3 ĐÓNG.** DD-cutter **chạy đúng cơ học** (MaxDD nông đơn điệu theo target: baseline −17.6 → 1.2x −17.0 → 1.0x −16.1 → 0.8x −15.2; và CAGR giảm đơn điệu khi de-risk mạnh hơn → KHÔNG phải bug, đúng dạng vol-target thật). Nhưng: **(1) OOS Sharpe GIẢM cả 3** (gate cần TĂNG) ❌; **(2) OOS Calmar GIẢM cả 3** (1.58→1.50, gate cần TĂNG) ❌; **(3) CAGR give-up −2.4…−5.0pp OOS** (gate ≤0.5pp) ❌ vượt 5-10×; **(4) MaxDD nông hơn** ✓ (điều kiện DUY NHẤT đạt — không đủ); **(5) IS không âm** (CAGR 26.74→24-25, không âm; IS Calmar thực ra TĂNG 2.01→2.17 vì scaling co DD-nhỏ giai đoạn calm — chính là cái bẫy: cải thiện nằm ở DD benign IS, KHÔNG ở OOS risk-adjusted); **(6) turnover-cost-adjusted:** overlay fire **36-66% MỌI phiên** (1,110-2,058 vol-resizes), turnover ~1,160-1,280B trên book 50B (~2×/năm thêm), TC tích lũy 868-960M VND — nhưng **TC KHÔNG phải thủ phạm chính**: kể cả TC=0, give-up vẫn áp đảo vì opportunity cost chạy 78-93% invested (mean m). **Self-check 0 VND cả 3** (BAL/LAG cash-flow identity 0 + `combination_replay_err_vnd`=0.0 replay 3-sleeve độc lập; max gross combined **1.000** = cap ≤1.0 xác nhận, borrow 0). **Root cause (định lượng):** cửa sổ high-vol của book BAL momentum KHÔNG trùng đủ với cửa sổ low-return của nó ở VN — tradeoff vol/return gần TUYẾN TÍNH nên scale 1/σ chỉ co return tỉ lệ → Sharpe gần như đứng yên, Calmar/CAGR rớt (compounding drag + TC). Lợi ích crash-protection kiểu Barroso KHÔNG hiện ra vì **DT5G đã lo phần de-risk regime tail**; chồng thêm 1 overlay vol chỉ rỉ máu return ở phiên vol-thường. **= Cederburg 2020 OOS-failure tái hiện trên dữ liệu VN, đúng như dự đoán, KHÔNG phải bug.** Env giữ **OFF-default** (baseline byte-identical), KHÔNG đề xuất wire. Artifacts: `data/volmanage_h3_logs/` (4 log + `compute_metrics.py` + progress), CSV `..._volmanw126m{08,10,12}.csv`, code `pt_v23_audit_2014.py` L488-500/1743-1797/1956-1972.

---

## Exp-8 — RECOVERY_CAPIT_ONLY (wait-for-capitulation deploy + MGE=1.3) — 2026-06-24 (Tier-3 BQ, 0 VND)

**Concept:** V2.4-LF instant-deploys on `pb_z≤−0.5`; Exp-8 idles parking until a **volume capitulation spike**
(`Volume[T]/mean[T−BASE..T−1] ≥ 1.7x`) then snaps to depth-scaled full T+1 + HOLDS; 1.3x lever on CAPIT washout arm.

**Calibration (Step1):** 1.7x catches all 6 crises (COVID/2022/2018/2016/2023/2025) at BOTH 63d(3M, fires 2.7%≈P97)
and 126d(6M, 4.3%≈P97). 1.8x misses 2016/2023.

**Results (same-snapshot 2026-06-24, cite DELTA — baseline drifted from brief's 30.63 to 28.04 via VVS/VCS/DTD corp-actions):**

| config | FULL CAGR | Sharpe | MaxDD | Calmar | OOS CAGR | OOS Cal | selfcheck |
|---|---|---|---|---|---|---|---|
| Baseline V2.4-LF (instant, LF) | 28.04% | 1.69 | −31.5% | 0.89 | 30.28% | 0.96 | 0 |
| **Test A — 3M/63d 1.7x + MGE 1.3** | **31.07%** | **1.87** | **−20.5%** | **1.52** | **35.82%** | **1.75** | **0** |
| Test B — 6M/126d 1.7x + MGE 1.3 | 30.14% | 1.81 | −26.3% | 1.14 | 33.97% | 1.29 | 0 |

**Verdict:** 🟢 **Test A (3M) STRONG WINNER** — beats baseline on EVERY metric in EVERY sub-period
(FULL +3.03pp CAGR / +11pp MaxDD / +0.63 Calmar; OOS +5.54pp/+11pp/+0.79; IS +0.58pp, equal DD).
Dominates Test B. Sidesteps early-decline DD by waiting for the capitulation print, deploys at the bottom
+ 1.3x lever on recovery. **REAL leverage → Spyros sign-off + user approval before LIVE; go-live stays LF unless promoted.**
Detail: `data/exp8_capit_only_bq.md`.

### Exp-8 REVISED — reversal-signal triggers A/B/C (Mike exp8-revised + user Q1/Q2/Q3) — 2026-06-24 (Tier-3 BQ, 0 VND)

Revised task expanded the CAPIT-ONLY trigger from vol-only to 3 signals (A=vol-spike, B=RSI oversold-reversal,
C=RSI bullish-divergence); gate unchanged (CRISIS/BEAR + pb_z≤−0.5). Same-snapshot 2026-06-24, all 0 VND:

| config | FULL CAGR | Sharpe | MaxDD | Calmar | vs A_1.7x |
|---|---|---|---|---|---|
| Baseline V2.4-LF | 28.04% | 1.69 | −31.5% | 0.89 | — |
| **A — vol 1.7x (WINNER)** | **31.07%** | **1.87** | **−20.5%** | **1.52** | — |
| A — vol 1.6x (Q2) | 30.14% | 1.81 | −26.3% | 1.15 | −0.93pp, worse DD |
| A∨B — +RSI-reversal | 31.07% | 1.87 | −20.5% | 1.52 | ±0.00 neutral |
| A∨B∨C — full combo | 29.54% | 1.77 | −29.7% | 0.99 | −1.53pp, −9.2pp DD |

**Answers:** **Q1** — 14 deep episodes 2011+; A timing inconsistent (COVID/2013 −12d good; 2011-12 grinds
−129/−166d too early; 2022 +16d late). B rare+precise (COVID bottom +1d), C early/noisy. **Q2** — 1.6x WORSE
(deploys ~3d earlier into COVID crash; 1.6x=P97 only for 21d base, 1.7x=P97 for 63d base) → keep 1.7x. **Q3** —
B NEUTRAL (+0.00pp; opens no new 2014+ episode, subsumed by A; value only pre-harness 2011-13 → keep as cheap
no-volume insurance), C HARMFUL (−1.53pp; fires pre-crash → leveraged early entry) → reject C.
**Verdict:** 🟢 Signal A vol-1.7x/3M ALONE wins = Exp-8 Test A unchanged. Detail `data/exp8_reversal_signals_bq.md`.

### Exp-8 — FORCE_REAL_LEVER measurement (A∧C-confirm K=40, MGE=1.3) — Mike dispatch — 2026-06-25 (Tier-3 BQ)

Goal: force genuine >100% gross (`FORCE_REAL_LEVER=1`, new env knob — scales the WHOLE cash-funded CAPIT
slug by MGE instead of adding a borrow HEADROOM that almost never binds) to MEASURE the true real-borrow cost.
Config: `RECOVERY_CAPIT_ONLY=1 RECOVERY_CAPIT_VOL=1.7 RECOVERY_CAPIT_BASE=63 RECOVERY_SIG_C=1
RECOVERY_C_CONFIRM=1 RECOVERY_C_ARM_K=40 MGE=1.3 MGE_CAPIT_ONLY=1 FORCE_REAL_LEVER=1`.
(Env note: rebuilt `data/earnings_surprise_data.pkl` from BQ — old pkl was `datetime64[us]`, unloadable under
linux pandas 2.3.3/numpy 1.26.4; re-pull is deterministic quarterly NP, identical values, now `[ns]`.)

| metric | FORCE_REAL_LEVER=1 | baseline A∧C-confirm K40 (headroom, no force) |
|---|---|---|
| FULL CAGR | **23.60%** | 31.81% |
| Sharpe(252) | 1.75 | 1.92 |
| MaxDD | **−18.0%** | −20.6% |
| Calmar | 1.31 | 1.54 |
| Final NAV (50B start) | 702.46B | — |

**Total real borrow interest = 45.92M VND** over 12.47y (BAL 0 / LAG 45.92M); max gross BAL 1.000 / **LAG 1.124**
/ **combined 1.000**; borrow-days BAL 11 / LAG 83. **Selfcheck:** final-NAV identity = **0 VND both books** (audit
pass); cash-flow per-session max err BAL 0 / LAG 3.10M VND (~8.5e-6 of the 362B LAG book, real-margin path residual,
washes out — final NAV exact). Audit CSV `data/v23_golive_audit_2014_now_mge130cap_real.csv` (13,463 rows).

**Verdict:** even when FORCED, real >100% leverage barely materialises — combined gross caps at **1.000** (the two
25B books net out; only LAG momentarily hits 1.124), so total borrow over 12.47y is a trivial **45.9M VND** (~0.0007%/yr).
Forcing the ×1.3 slug-scaling is NET-NEGATIVE on returns (CAGR 31.81→23.60, −8.2pp) for ~zero financing benefit —
it is a SIZING/path-drag distortion, not financing. Directly confirms the prior "MGE=1.5 loses = sizing not borrow"
finding at a stronger setting: **real leverage is not the lever**; keep MGE as the cash-funded CAPIT headroom (rarely
binds), do NOT force genuine margin. MaxDD did tighten (−20.6→−18.0%) but at a heavy CAGR cost (Calmar 1.54→1.31 worse).

### Exp-8 MGE sensitivity (Test A frozen: 3M/63d 1.7x, CAPIT-ONLY) — Mike dispatch — 2026-06-24 (Tier-3 BQ, 0 VND)

Sweep MGE ∈ {1.2, 1.3, 1.4, 1.5}, everything else = Exp-8 Test A best config. selfcheck 0 VND all 4 runs.
MGE=1.3 control re-run reproduced published Test A exactly (FULL 31.09/−20.5/1.52) → command verified.

| MGE | FULL CAGR | Sharpe | MaxDD | Calmar | OOS CAGR | OOS Cal | selfcheck |
|---|---|---|---|---|---|---|---|
| 1.2 | 31.08% | 1.88 | −21.5% | 1.44 | 36.05% | 1.67 | 0 |
| **1.3** | **31.09%** | **1.87** | **−20.5%** | **1.52** | **35.85%** | **1.75** | **0** |
| 1.4 | 30.98% | 1.86 | −20.5% | 1.51 | 35.36% | 1.73 | 0 |
| 1.5 | 30.93% | 1.86 | −20.5% | 1.51 | 34.82% | 1.70 | 0 |

**Answer:** Diminishing return = YES (mild); cliff = NONE — robust plateau. FULL Calmar & OOS Calmar both
**peak at MGE=1.3**; 1.3→1.5 loses CAGR (borrow drag, −0.16pp FULL / −1.03pp OOS) with no DD benefit (DD flat
−20.5%, binding window = pre-capitulation decline, leverage-independent). **Verdict: keep MGE=1.3** (sweet spot);
raising toward 1.5 is pure downside (more real leverage, less return). REAL leverage → Spyros sign-off + user
approval before LIVE. Detail: `data/exp8_mge_sensitivity_bq.md`.

### Exp-8 v2 — refined Signal C as CONFIRM (user idea + DT5G BullDvg) — 2026-06-25 (Tier-3 BQ, 0 VND)

User: C is early but flags "bottom approaching" → use as leading ARM, A = capitulation confirm (never deploy C alone).
Refined C per DT5G `_BullDvg`: RSI[T]>RSI[T−63]+0.02 ∧ Close[T]≤Close[T−63]×1.06 ∧ rolling-63d RSI-min<0.40 ∧ RSI<0.60.
Deploy = (A∨B) ∧ C-armed-within-K. Same-snapshot 2026-06-25, all 0 VND:

| config | CAGR | Sharpe | MaxDD | Calmar | vs A-only |
|---|---|---|---|---|---|
| A-only 1.7x | 31.07% | 1.87 | −20.5% | 1.52 | — |
| **A∧C-confirm K=30** | **31.31%** | 1.91 | −20.6% | 1.52 | +0.24pp, =DD |
| **A∧C-confirm K=40** | **31.81%** | 1.92 | −20.6% | 1.54 | +0.74pp, =DD |

**Verdict:** 🟢 A∧C-confirm SUPERSEDES A-only — C-confirm suppressed premature 2022 levered fires (A-only
11-16→12-06 → A∧C only confirmed 12-06) → higher return at equal DD; COVID preserved; and FIXES the 2012
slow-grind early-fire (A-only −166d → A∧C −4d, pre-harness = the Spyros tail-risk, closed at 0 in-sample cost).
Reverses v1 "C harmful" (that was C-as-standalone-trigger w/ crude 10d divergence). K=30 conservative default.
Real leverage MGE 1.3 → Spyros + user before LIVE. Detail `data/exp8_reversal_signals_bq.md`.

### Exp-8 — WHY MGE=1.5 loses 1.03pp OOS CAGR vs 1.3 (user Q via Mike) — 2026-06-25 (decomposed from sweep CSVs, 0 VND)

User: MGE1.5 loses 1.03pp OOS CAGR (35.85→34.82) ≈ 4× the ~0.26%/yr borrow-drag estimate — why? **Answer: the
premise is wrong — the gap is NOT borrow drag; it is a position-SIZING tilt with negative path return.**
- **Leverage almost never fires:** combined gross max **0.995 (1.3) / 0.966 (1.5)** over the WHOLE 2014-2026 run —
  book is cash-covered always. Actual OOS borrow interest: **1.3 = 0 VND; 1.5 = 2.73M VND / 2 borrow-days in 6.5yr
  = 0.0002 %/yr** (~1000× smaller than 0.26%/yr; the estimate prices a borrow that never happens).
- **What MGE is here:** `MGE_CAPIT_ONLY` = an arm SIZE-CAP multiplier funded from idle cash, not >100% financing.
  1.5 deploys a bigger CAPIT recovery position (+13–25B more stocks in 2020-Aug / 2021-Mar up-legs; unwinds −17/−25B in 2021 H2).
- **Mechanism = gain-then-larger-giveback (volatility/path drag), compounded.** navratio 1.5/1.3 ran **+1.59% (2021-03-31)
  → −2.03% (2021-12-31) → −4.79% (2026-06-19)**. Per-yr gap (pp): 2020 +0.25 / **2021 −2.31** / 2022 −0.47 / 2023 +0.06 /
  2024 −0.25 / 2025 −0.56 / **2026-H1 −1.63**. Lumpy & episode-bound (the opposite of a flat 10%/yr carry).
- **Hypotheses:** (1) arm worse in sub-periods = YES, primary. (2) compounding×volatility = YES. (3) capacity/150% gross
  = NO (gross never near 150%, cash-covered). (4) CAPIT_STOP early exit = MINOR (36 vs 34 stops; path artifact).
- **Verdict:** confirms MGE=1.3 sweet spot; MaxDD pins −20.5% flat 1.3→1.5 (no real >100% tail). Past 1.3 you buy MORE
  of a tilt with negative path-return for ~zero financing benefit. Detail: `data/exp8_mge_why_15_loses.md`.

### ⚠️ CORRECTION (2026-06-25, user-verified) — Exp-8 "MGE 1.3" config borrows 0 VND; it is LEVERAGE-FREE

User skeptic-checked the A∧C-confirm K30 MGE1.3 config. Measured from the audit CSV (`...capitonly63cv17Ccf30.csv`):
- **Total borrowed = 0 VND** (BAL & LAG cash min = 0; 26 "cash<0" days are exactly-0 rounding, deepest 0 VND).
- **Total interest 12.5y = 0 VND.** **Gross exposure max = 1.0000** — never exceeded 100%.
- Every CAPIT deploy (2020-03-12 g0.962 / 2020-04-21 / 2022-12-06 g0.951 / 2023-04-06 g0.957) funded from
  **parked idle cash** (cash stayed positive) — no borrow.

**Root cause:** CAPIT-ONLY deploys only in CRISIS/BEAR capitulation = when the book is cash-heavy (custom30
de-risked), so there's always enough cash; gross stays ≤ WMAX 0.95; the MGE 1.3 cap never binds. It would only
bind if the book were already ≥100% invested when CAPIT fires — which never happens in a crisis.

**Reframe:** in CAPIT-ONLY mode, `MGE` is a **CAPIT sizing multiplier** (raises the washout-arm deploy weight,
funded from cash), **NOT real leverage**. Consistent with FORCE_REAL_LEVER (forcing it → only 45.9M VND/12.5y)
and the MGE-sensitivity finding (gap = sizing/path-drag, not borrow). **The 31.31% A∧C-confirm result is
LEVERAGE-FREE (0 VND borrowed)** → no margin risk to clear with Spyros for THIS config. Prior "REAL leverage
MGE 1.3" labels on Exp-8 decisions are corrected to "nominal MGE cap, non-binding / sizing knob".

---
## 🆕 S2 LEVER-AT-BOTTOM via margin-able PARKING (Taylor 2026-06-25) — overturns "structurally infeasible"
> Engine rebuild: parking vehicle (custom30V) made MARGIN-ABLE (`simulate_holistic_nav.py` step 6c `etf_lever_by_date`). On A∧C-confirm deep-bottom days, inject a levered custom30V buy = frac×NAV funded by BORROW (cash<0 → gross>1), capped by MGE, protected by the S4 margin-call, unwinds via the 4c prefill sell. This is the production realization the earlier (b)-thread wrongly called impossible. ALL margin knobs gated OFF by default.
- **LEVER cmd:**
  ```bash
  BQ_CACHE_THREADS=1 RECOVERY_PARK=1 RECOVERY_WMAX=0.95 RECOVERY_PBZ_DEEP=-0.5 RECOVERY_CAPIT_ONLY=1 \
  RECOVERY_CAPIT_VOL=1.7 RECOVERY_CAPIT_BASE=63 RECOVERY_SIG_C=1 RECOVERY_C_CONFIRM=1 RECOVERY_C_ARM_K=30 \
  RECOVERY_LEVER_PARK=1 RECOVERY_LEVER_FRAC=0.30 MGE=1.3 MGE_CAPIT_ONLY=1 MARGIN_CALL=1 MGE_HARD=1.45 MGE_FLOOR=1.30 \
  NAV_TOTAL_B=50 ETF_LIQ=custompitg BASKET_WT=namecap BASKET_SELECT=yieldcombo PARK_STATES="3:0.7" \
  AUDIT_END=2026-06-19 $DNA_PYEXE pt_v23_audit_2014.py v23a none postbull 0 edge
  ```
- **BASE (leverage-free, same recovery, drop RECOVERY_LEVER_PARK/MGE/MARGIN_CALL):** CAGR **28.91%** / Sharpe 1.81 / MaxDD −20.4% / Calmar 1.42 | self-check 0 VND. CSV `..._recpark95z50_depg75_capitonly63cv17Ccf30.csv`
- **LEVER:** CAGR **30.10%** / Sharpe **1.85** / MaxDD **−20.4%** / Calmar **1.47** | self-check **0 VND** (BAL+LAG) | S2 fired **4 bottom-dates**, max gross **1.27**, borrow 336.6M. CSV `..._recpark95z50_depg75_mge130cap_capitonly63cv17Ccf30.csv`
- **Δ = +1.19pp CAGR, +0.04 Sharpe, MaxDD IDENTICAL, +0.05 Calmar** — adds return WITHOUT extra drawdown.
- **Per-year:** edge concentrated 2014 (+7.77) / 2021 (+8.29, COVID-bottom payoff) / 2025 (+4.26); small drag 2024 (−3.24) / 2019 (−1.17) / 2022 (−1.08). Appears in BOTH IS(2014) and OOS(2021/25) — not regime-confined.
- **Caveats:** LOW-SAMPLE (4 bottoms/12y, edge rests on ~2 big correct calls); 1 snapshot; S4 margin-call did NOT fire (gross 1.27 < hard 1.45 — protection is insurance, untested here); needs A∧C-confirm + deposit-gate to avoid false bottoms. **Go-live default stays leverage-free; S2 = opt-in.** threads=1 deterministic.

### S2 follow-ups — MGE sensitivity + capacity + S4 stress (Taylor 2026-06-26, threads=1, self-check 0)
**MGE/lever-depth sweep @50B (frac = MGE−1):**
| MGE | CAGR | Sharpe | MaxDD | Calmar | gross | borrow |
|---|---|---|---|---|---|---|
| lev-free | 28.91 | 1.81 | −20.4 | 1.42 | 1.00 | 0 |
| 1.3 | 30.10 | 1.85 | −20.4 | 1.47 | 1.27 | 337M |
| **1.5 ⭐** | **30.32** | 1.85 | −20.3 | 1.50 | 1.48 | 639M |
| 1.7 | 30.04 | 1.84 | −19.9 | 1.51 | 1.69 | 858M |
→ **Optimal MGE 1.5** (peak CAGR). Plateau 1.3–1.5; **>1.5 degrades** (borrow drag outpaces return — 1.7 CAGR falls, 2021 payoff 93.78<97.37). MaxDD doesn't worsen (lever deploys AT the bottom, after the drawdown).

**Capacity (#10) — DECISIVE:** edge is capacity-bound. @50B LEVER +1.41pp; **@150B LEVER −0.95pp** (BASE 25.97 vs LEVER 25.02; gross still 1.48 but custom30V illiquidity at scale kills the recovery alpha). → **small-account feature (≤~50–100B); OFF above ~100B.**

**S4 stress (#8):** mechanics validated — tight cap (hard 1.10) → S4 fires, force-trims gross→floor, self-check 0. BUT at a sane cap (MGE+0.15) S4 rarely binds: the **regime-prefill unwind deleverages first** (state→CRISIS drops the parking target → sells the levered ETF). A wrong-way lever (bypassing the A∧C gate, levering the 2022 top) cost **MaxDD −20.4→−30.7%** → **the A∧C entry gate is the primary protection, S4 is the backstop.**

**Net verdict:** lever-at-bottom is real + auditable (0 VND), best at **MGE 1.3–1.5, NAV ≤~50–100B**, opt-in. **Go-live default stays leverage-free.**

---
## 🔴 #12 DEEP-DISCOUNT SINGLE-NAME SLEEVE — PROXY-GATE FAIL, do NOT escalate to harness (Taylor 2026-06-26)
Proxy `deep_discount_proxy.py` (cache threads=1, no NAV sim — the cheap gate per registry discipline "proxy first, only harness forms that beat base IS *and* OOS"). Event = QUALITY (ROIC5Y>0.08 & ROE_Min5Y>0 & FSCORE>=5) at own deep discount pbz=(PB−PB_MA5Y)/PB_SD5Y ≤ −1.5; fwd = profit_2M (T+40). Baseline-to-beat = SAME quality universe, non-discount (pbz>0).
- **SCALE BUG FOUND:** `profit_2M` is ALREADY in PERCENT (median 0.93%, p5 −21%, p95 +33%). The earlier `deep_discount_probe.py`/finding multiplied by 100 → reported means were 100× too big (e.g. "1058%"). Winrates unaffected (sign-based); means corrected here.
- **Q1 (IS<2020 / OOS≥2020 × DT5G state) — FAIL both-halves:** the NEUTRAL/BULL edge is **OOS-ONLY**.
  - NEUTRAL(3): deep IS **53.9%/1.37%** vs base **56.1%/4.35%** (deep WORSE in-sample); OOS deep 58.7%/3.34% vs base 50.9%/2.49% (better).
  - BULL(4): deep IS **42.0%/−1.57%** vs base 47.5%/−0.15% (worse, n=119); OOS deep 60.5% win vs 59.0% but **mean 4.55 < 7.25** (deep wins more often, smaller — base quality rallies harder in bull).
  - Where deep-disc DOES shine = CRISIS(1) OOS **78%** / BEAR(2) OOS **64%** — but that is exactly what **recovery-park / CAPIT already capture** (they fire in states 1,2). The "missed NEUTRAL/BULL" thesis does not survive the IS/OOS split.
- **Q2 (LAG additivity):** the LAG-orthogonal subset (YoY NP growth <0.15) actually carries the edge (OOS 62.2% > overlap 54.2%) → signal is orthogonal to LAG's earnings-momentum. A tick, but MOOT given Q1.
- **Q3 (value additivity vs custom30V's 1/PE):** within cheap_PE, deep_pbz 60.2%/**3.78** vs not_deep 57.6%/**5.05** (deep higher winrate but LOWER mean); within exp_PE deep_pbz 50.6% < not_deep 54.1% (deep WORSE). ⇒ own-pbz does NOT add return beyond cheap-by-PE; custom30V's `rank(1/PE)` already sits in the better cell.
- **VERDICT 🔴:** sleeve is **fragile (OOS-recovery-conditional, rests on ~2 dislocation episodes) AND redundant** — with recovery-park/CAPIT for the crisis states where it truly works, and with custom30V's 1/PE value rank for the calm states. Costs/turnover would only worsen it. **Per discipline → NOT escalated to a full pt_v23 harness; PARKED.** Considered-and-rejected refinement: have recovery-park pick single-name-pbz quality instead of the market basket — Q3 shows single-name pbz doesn't beat the 1/PE rank already used, so unpromising too.

---
## 🔴 #11 LIQUIDITY-TILTED custom30 @150B — REFUTED, keep production pool=60 (Taylor 2026-06-26, threads=1, all 0 VND)
Thesis: @150B custom30V parking is capacity-bound → tilt the basket toward liquidity (raise ADV) to free idle-cash deployment. Lever was the wrong fix (registry #10: lever @150B −0.95pp). Tested liquidity-tilt via the EXISTING `BASKET_CFO_POOL` knob (no code change): shrink the value-rank pool 60→30, progressively trading value-alpha for liquidity (pool=30 = pure top-30 liquidity). Absolute liquidity floor (`BASKET_LIQ_FLOOR_B` 10–20) was rejected as inert — gated rank-60 liq is already ~50–125 bn VND/day, the floor never binds.
- **Config:** `BQ_CACHE_THREADS=1 BASKET_CFO_POOL=<P> NAV_TOTAL_B=150 ETF_LIQ=custompitg BASKET_WT=namecap BASKET_SELECT=yieldcombo PARK_STATES="3:0.7" AUDIT_END=2026-06-19 $DNA_PYEXE pt_v23_audit_2014.py v23a none postbull 0 edge` (core V2.4 NEUTRAL-only, no recovery extras — isolates the parking-basket-liquidity variable). Logs `data/liqtilt_logs/`.

| pool | CAGR | Sharpe | MaxDD | Calmar | selfcheck |
|---|---|---|---|---|---|
| **60 (baseline=production)** | **24.54%** | **1.68** | **−15.0%** | **1.64** | 0 VND |
| 45 | 23.88 | 1.66 | −16.6 | 1.44 | 0 |
| 40 | 23.87 | 1.65 | −15.5 | 1.54 | 0 |
| 35 | 21.83 | 1.54 | −17.8 | 1.22 | 0 |
| 30 (pure top-30 liquidity) | 22.19 | 1.60 | −17.5 | 1.27 | 0 |

- **VERDICT 🔴 REFUTED:** liquidity-tilt is **monotonically worse** — baseline pool=60 dominates on EVERY metric; shrinking to more-liquid names loses 0.7–2.7pp CAGR AND worse DD/Calmar/Sharpe. The value-alpha given up (restricting the 1/PE rank to fewer names) exceeds any capacity relief gained.
- **REFRAME (the real insight):** the parking basket was NOT the @150B bottleneck — its top-60 pool is already liquid enough (rank-60 ≈ 50–125 bn/day). The ~3.5pp decay 50B→150B is dominated by the **STOCK BOOKS** (BAL momentum + LAG PEAD at ~75B/book hitting their own name-impact limits) — which liquidity-tilting the *parking* basket cannot fix. ⇒ keep production custom30V (pool=60, full value-rank); do not liquidity-tilt. Above ~100B the right response is accept the known capacity decay (or scale the stock-book breadth — separate work), not degrade the parking selector.
- Combined with #10 (lever @150B −0.95pp): **at 150B neither lever nor liquidity-tilt helps**; the strategy is simply capacity-bound at the stock-book level. Both are small-account features (≤~50–100B).

---
## 🟢 CRISIS-OPPORTUNITY AUDIT 2013→now — "are we missing good entries?" (Taylor 2026-06-26, `episode_recovery_audit.py`)
12 distinct VNINDEX drawdown troughs (local-min, dd≤−12%, confirmed by ≥+12% rebound). For each: fwd 6M/12M index return (the opportunity), valuation at trough (market PE 5y-pctile + liquid-universe median own-pbz = recovery-park's signal), DT5G state, and whether our deep-cheap re-risk gate (CRISIS/BEAR ∧ pbz_med≤−0.5) fires.

| trough | dd% | PE_pctile5y | pbz_med | state | fwd6M | fwd12M | recpark |
|---|---|---|---|---|---|---|---|
| 2014-05 | −15.4 | 0.26 | −0.46 | CRISIS | 17.3 | 7.0 | no |
| 2014-12 | −19.1 | 0.25 | 0.31 | NEUTRAL | 14.2 | 8.9 | no |
| 2015-05 | −17.4 | 0.03 | −0.03 | NEUTRAL | 14.1 | 17.7 | no |
| 2015-08 | −17.8 | 0.00 | 0.08 | NEUTRAL | 6.8 | 25.4 | no |
| 2016-01 | −18.6 | 0.01 | 0.17 | NEUTRAL | 25.7 | 31.7 | no |
| 2018-07 | −25.8 | **0.87** | −0.61 | NEUTRAL | −0.6 | 10.0 | no |
| 2019-01 | −27.1 | 0.46 | −0.69 | NEUTRAL | 11.4 | 9.3 | no |
| 2020-03 | −45.3 | 0.00 | −1.39 | BEAR | 37.5 | **76.4** | **YES** |
| 2022-11 | −40.3 | 0.00 | −1.07 | CRISIS | 16.9 | 20.8 | **YES** |
| 2023-10 | −32.7 | 0.15 | −0.51 | CRISIS | 21.6 | 21.1 | **YES** |
| 2025-04 | −25.9 | 0.05 | −0.75 | **BULL** | 49.9 | **55.4** | **no** ← gap |
| 2026-03 | −16.4 | 0.44 | −0.61 | NEUTRAL | 17.1 | 17.1 | no |

- **VERDICT: NOT missing meaningfully.** Two mechanisms cover the field: (a) in NEUTRAL/BULL we're already ~70–100% invested → we PARTICIPATE in those pullback-recoveries (2015-08, 2016-01, 2025-04) by default; (b) in CRISIS/BEAR we deploy idle cash when cheap. Of the 3 cheap CRISIS/BEAR troughs (2020/2022/2023) recovery-park caught **all 3** — the three deepest dislocations.
- **Gate is DISCRIMINATING, not just absent:** mean fwd12M where recpark fires **39.4%** vs **20.3%** where it doesn't. It correctly SKIPS low-payoff scares (2014-05 +7%, 2018-07 −0.6%/6M while **PE-pctile 0.87 = expensive despite −26%**, 2019-01 +9%) — chasing every −15% dip would be punished by these duds.
- **ONE GENUINE NARROW GAP = fast-crash-in-bull (2025-04 tariff):** deep-cheap (pbz −0.75 ≤ −0.5, PE-pctile 0.05) with a **+55% 12M** rebound, but recovery-park did NOT fire because the crash was too FAST for DT5G to leave BULL (state filter = CRISIS/BEAR only). We still PARTICIPATED at ~100% (fully invested in BULL, rode the recovery) — the only thing missed = LEVERING the bottom (S2/CAPIT lever, which is small-account ≤100B & risk-additive anyway). Among the 4 pbz-cheap-but-state-blocked troughs (2018-07/2019-01/2025-04/2026-03), only 2025-04 was a big-payoff miss; the others were correctly low-payoff → the state filter is mostly right.
- **Stock-pick nuance (positive):** this is INDEX-level participation; our recovery-park/custom30V deploys QUALITY+VALUE names, which historically rebound HARDER than the index (registry 2012 stock-pick: +40–83% vs index +16%). So realized capture ≥ the index fwd-returns shown.
- **Testable follow-up (offered, not built):** make the deep-cheap re-risk trigger **state-BLIND but capitulation-CONFIRMED** (A∧C-confirm vol-spike, regardless of DT5G state) → would catch 2025-04 without re-admitting the 2018/2019 NEUTRAL duds IF the vol-capitulation print distinguishes them. Caveat: n=1 bull-crash, lever is small-account, risk-additive → test before any claim.

---
## 🟢 STATE-BLIND + PE_pctile deep-cheap re-risk — validated refinement to the LEVER config (Taylor 2026-06-26, threads=1, all 0 VND)
User crisis-audit follow-up: drop the CRISIS/BEAR state filter on the recovery deploy/lever, replace with an ABSOLUTE-cheapness gate (VNINDEX_PE 5y-pctile≤0.20) alongside the existing own-pbz≤−0.5 — so deploy fires in genuine fear regardless of DT5G state, catching fast-crash-in-bull that the state filter blocks. **User insight (confirmed): pb_z alone does NOT separate traps** (2018-07 pb_z −0.61 & 2019-01 −0.69 both "cheap" by pbz) — **PE_pctile is the discriminator** (2018-07 PE_pct 0.87=expensive, 2025-04 PE_pct 0.05=cheap).
- **Proxy** `state_blind_gate_test.py` (causal daily event-study): G2 (state-blind & pbz≤−0.5 & PE_pct≤0.20) covers good troughs **4/4**, duds **0/2**, fwd6M mean **18.9% (100% positive)** vs state-gated G0 10.6%/3-of-4. pbz-only (G1) admits both duds. → escalate.
- **Code** (pt_v23, default OFF = byte-identical): env `RECOVERY_STATE_BLIND` + `RECOVERY_PE_PCT_MAX`; causal `_pe_pct_asof` (prior-month VNINDEX_PE 5y rolling pctile); gate `_state_ok = (st in 1,2) or (STATE_BLIND and pe_ok)`. CRISIS/BEAR stay eligible (no regression).
- **Harness @50B same-snapshot** (LF base `RECOVERY_PARK=1 WMAX=0.95 PBZ_DEEP=-0.5`; LEVER adds `CAPIT_ONLY=1 CAPIT_VOL=1.7 BASE=63 SIG_C=1 C_CONFIRM=1 ARM_K=30 LEVER_PARK=1 LEVER_FRAC=0.30 MGE=1.3 MGE_CAPIT_ONLY=1 MARGIN_CALL=1`):

| run | CAGR | Sharpe | MaxDD | Calmar | borrow | selfcheck |
|---|---|---|---|---|---|---|
| A LF state-gated (control) | 29.13 | 1.74 | −30.9 | 0.94 | 0 | 0 |
| B LF state-blind+PE | 29.14 | 1.74 | −30.9 | 0.94 | 0 | 0 |
| C LEVER state-gated (S2) | 29.75 | 1.82 | −20.6 | 1.45 | 297M | 0 |
| **D LEVER state-blind+PE** | **30.21** | **1.84** | **−20.6** | **1.47** | 396M | 0 |

- **VERDICT 🟢 (honest):** **LF state-blind = no benefit** (A≈B; in BULL/NEUTRAL already invested → no idle cash to deploy → needs lever). **LEVER state-blind = +0.46pp CAGR, +0.02 Sharpe/Calmar, MaxDD IDENTICAL −20.6%, 0 VND** — strictly dominates the state-gated lever. **Walk-forward: IS 2014-19 BYTE-IDENTICAL per-year** (state-blind never fires in-sample → no overfit, IS-inert); the entire edge is OOS and concentrates in **2023 (+6.04pp/yr)** — the post-SCB cheap recovery where state-blind+PE levered the NEUTRAL/BULL recovery days the state filter blocked (S2 lever dates 4→7: +2023-04/06/12). The motivating 2025-tariff case nets ~0 (already fully invested by the bounce). 
- **CAVEATS:** REAL margin (borrow 396M, gross 1.27 → **Spyros + user approval before LIVE**); **small-account only** (#10: @150B lever capacity-bound −0.95pp); opportunity-capture resting on ~1-2 OOS episodes (don't re-tune). **Go-live stays LEVERAGE-FREE — unaffected.** Recommendation: IF/when the S2 lever is deployed (small-account, post-go-live), use state-blind+PE — it strictly dominates state-gated. Default stays OFF.

---
## 🔴 KELLY-SIZED LEVERAGE + HOLD-AS-NEUTRAL — both REJECTED by backtest (Taylor 2026-06-26, threads=1, all 0 VND)
User: 'we borrow too little; size with Bayes+Kelly' + 'state-blind → assume NEUTRAL, hold the custom30V core through regime flips, only margin-call trims.' Built `kelly_lever_sizing.py` (Bayes-shrunk Kelly + MAE ruin cap) and `RECOVERY_HOLD_NEUTRAL` (floor parking at NEUTRAL weight in every state), swept MGE {1.3,1.5,1.8,2.0} @50B with state-blind + hold-neutral.
- **Kelly/Bayes analysis:** the bet (deep-cheap+capit, 4 episodes) IS high-quality — mean fwd6M 23.7%, std 10.9%, **Sharpe(6M) 2.17, win 100%, worst episode +11.2%**. Naive full-Kelly 15.6x; Bayes-shrunk half-Kelly 3.5–6.7x (still huge). **Binding constraint = margin-call ruin, not Kelly:** worst MAE63 = **−26.2%** (COVID fell another 26% AFTER the signal) → at 30% maintenance margin, max gross ~**2.0x**.

| MGE (+state-blind+hold-N) | CAGR | Sharpe | MaxDD | Calmar | gross | S4 fires |
|---|---|---|---|---|---|---|
| **D = MGE1.3, NO hold-neutral (KEEPER)** | **30.21** | **1.84** | **−20.6** | **1.47** | 1.27 | — |
| 1.3 + hold-neutral | 29.32 | 1.53 | −28.4 | 1.03 | 1.27 | 0 |
| 1.5 + hold-neutral | 28.13 | 1.47 | −29.3 | 0.96 | 1.49 | 0 |
| 1.8 + hold-neutral | 28.30 | 1.49 | −28.4 | 1.00 | 1.80 | 0 |
| 2.0 + hold-neutral | 27.97 | 1.47 | −28.4 | 0.99 | 2.00 | 0 |

- **VERDICT 🔴 BOTH REJECTED:**
  1. **Hold-as-neutral HURTS** (E vs D: −0.89pp CAGR, −0.31 Sharpe, **MaxDD −20.6%→−28.4%**) — flooring parking at 0.7 in EVERY state holds custom30V THROUGH crises = strips the de-risk that DT5G/parking provide. "Returns to neutral eventually" is true for the index but holding levered through the drawdown is path-punished (compound from a lower base + borrow accrues through the hold).
  2. **Higher leverage does NOT pay** — 1.3→2.0x monotonically WORSE (29.32→27.97%); S4 margin-call NEVER fires (gross < hard cap) so it's "safe" but return-negative. The system is **return-limited at ~1.3–1.5x, well below the ~2.0x ruin cap** — confirms+extends the prior "MGE>1.5 = sizing/path-drag, gain-then-larger-giveback" finding even with reduced forced-selling.
- **Why Kelly said 'big' but reality says 1.3x:** Kelly priced an ISOLATED single-shot bet (Sharpe 2.17 to a fixed horizon); the live portfolio compounds continuously — leverage interacts with the whole book's path (giveback + borrow carry + opportunity cost). The backtest captures this; Kelly doesn't. **Modest leverage (~1.3x) + KEEP crisis de-risk (no hold-neutral) is the disciplined answer.**
- **KEEPER unchanged = D (state-blind + PE gate + lever MGE 1.3, no hold-neutral): 30.21/1.84/−20.6/0 VND.** Go-live stays leverage-free. `RECOVERY_HOLD_NEUTRAL` kept OFF as a documented dead-end knob.

---
## 🟡 CLEAN MGE sweep config D (state-blind+PE, NO hold-neutral) @50B — full 4-point curve (Taylor 2026-06-27, stable cache, all 0 VND)
CORRECTION: an earlier 2-point read (1.3/1.5 only, on an incomplete cache missing financial rows) led me to over-extrapolate "1.3≈1.5, higher MGE useless." The full 4-point curve on the corrected/stable cache (ticker_prune 753,172 + financial 66,386 + all time=DATE, post Winston fix) REFUTES that.

| MGE | CAGR | Sharpe | MaxDD | Calmar | gross | S4 |
|---|---|---|---|---|---|---|
| 1.3 (Spyros-approved) | 30.07 | 1.82 | −20.6 | 1.46 | 1.27 | 0 fires |
| 1.5 | 30.02 | 1.81 | −20.3 | 1.48 | 1.48 | 0 fires |
| 1.8 | 29.96 | 1.82 | −19.9 | 1.50 | 1.80 | 0 fires |
| **2.0** | **30.44** | **1.83** | **−19.1** | **1.60** | 2.00 | 0 fires |

- **2.0 dominates in-sample** (best CAGR/DD/Calmar). MaxDD IMPROVES monotonically with leverage (−20.6→−19.1) — mechanical: the lever deploys AFTER the A∧C capitulation (post-drawdown) so it amplifies the recovery, not the fall; S4 never fires (gross caps cleanly).
- **BUT the edge is LUMPY** (per-year 1.3→2.0): +8.7pp 2014 / +6.9pp 2020 (the big crisis-bottom lever payoffs) but −3.0pp 2021 / −1.2pp 2022 / −3.7pp **2026-H1** (worse in the most recent regime, near go-live). Sharpe ~flat (1.82→1.83) = extra return bought with extra lumpiness. Profile = opportunity-capture (n~2 big episodes), not a smooth edge.
- **BINDING question = OUT-OF-history tail at gross 2.0:** a crash worse than COVID (MAE < −26%, the historical worst) would force-sell hard at gross 2.0 — backtest can't show it. Spyros approved only 1.3 (S4 fires −31.5% from entry). **MGE 2.0 dispatched to Spyros for tail re-review.**
- **Taylor lean (pending Spyros):** **MGE 1.5** as robust default (captures most DD/Calmar gain −20.3/1.48, modest real leverage, far less tail than 2.0); **2.0 = aggressive opt-in IF Spyros clears the gross-2.0 tail AND lumpy/worse-2026-H1 accepted**; **1.3 = conservative Spyros-cleared floor**. Go-live stays leverage-free regardless.

---
## 🔴 #18 DUAL-VEHICLE pbcombo (1/PB-heavy at bottoms) — harness REJECTS (worse risk-adjusted), keep yieldcombo (Taylor 2026-06-27, 0 VND)
Wired regime-conditional deploy vehicle: base parking = yieldcombo, deep-cheap deploy-HOLDING days = pbcombo (0.67·1/PB+0.23·1/PCF+0.10·1/PE, crisis-IC weights). Built at basket-build, spliced AFTER the recovery loop on the actual deploy-holding dates (mirror BULL_VEHICLE_C30B). Env `BOTTOM_VEHICLE_PBCOMBO`, default OFF = byte-identical. Spliced 194 deep-cheap deploy-holding days (all 2020+).
- **@50B MGE1.5 (state-blind+PE), same-snapshot, both self-check 0:**

| | CAGR | Sharpe | MaxDD | Calmar |
|---|---|---|---|---|
| OFF (yieldcombo) | 30.02 | 1.81 | −20.3 | **1.48** |
| ON (pbcombo bottoms) | **30.48** | 1.84 | **−22.3** | 1.37 |

- **VERDICT 🔴 REJECT:** pbcombo deploy = **+0.46pp CAGR but MaxDD −20.3→−22.3 (deeper) and Calmar 1.48→1.37 (WORSE).** Per-year: 2020 COVID −4.3pp (deep-value falls harder in the crash) / 2021 +10.9pp (rebounds harder) — 1/PB names have higher path volatility. The #18 proxy (+1.25%/deploy-day forward return) was REAL but only measured RETURN; the harness exposes the path/DD cost the proxy missed. Risk-adjusted WORSE → not worth +0.46pp CAGR for +2pp drawdown, especially with Spyros risk-first (he rejected MGE 2.0 for the same path-risk logic).
- **KEEP yieldcombo as the deploy vehicle.** `BOTTOM_VEHICLE_PBCOMBO` + `pbcombo` selector kept OFF as a tested-and-documented dead-end (like RECOVERY_HOLD_NEUTRAL). Optional unexplored: a LIGHTER 1/PB tilt (e.g. 0.3 PB) might trade less DD for less return — not pursued (tuning risk + Spyros risk-first + go-live proximity).
- **Meta:** 3rd time this session a return-positive proxy/in-sample signal failed on the risk-adjusted/path dimension (hold-neutral, MGE 2.0, pbcombo). Pattern: chase Calmar/path-robustness, not raw CAGR.

---
## 🟢 V2.4-L BLOCKERS B3 + B4 — implemented + verified (Taylor 2026-06-27, self-check 0)
- **B3 NAV≤100B lever auto-disable** (Spyros condition + #10 capacity): engine `lever_nav_cap` param checks prior-session NAV per lever-date, skips the inject when NAV>cap; pt_v23 `LEVER_NAV_CAP_B` (default 100). Dynamic (works as live NAV grows). **Verified @MGE1.5 yieldcombo:** @150B → gross **1.000** (lever fully OFF, start>cap) ✓; @50B → gross 1.197 (levers only early <100B bottoms, auto-off on 2023/2025 high-NAV bottoms). @50B CAGR **30.05** ≥ uncapped 30.02 (drops capacity-bound late levers that don't help) — safer AND marginally better. Default-safe; engine `lever_nav_cap=None` = byte-identical for non-lever runs.
- **B4 PE-freshness fail-closed:** `_pe_pct_asof` returns NaN when prior-month VNINDEX_PE absent OR feed stale >`RECOVERY_PE_MAX_AGE_M` (2) months → `_pe_ok=False` → state-blind lever DISABLED → falls to leverage-free. Inert historically (PE always fresh → byte-identical); it is the LIVE feed-freeze guard.
- **V2.4-L final @50B (all gates on, MGE1.5, yieldcombo deploy): CAGR 30.05 / Sharpe 1.82 / MaxDD −20.1 / Calmar 1.49 / self-check 0.**
- **Blocker status:** B2 (Spyros episode breaker −15%) DONE; B3+B4 DONE+verified; **B1 (Mafee DNSE margin account / loan_package_id) = only remaining** → if cash-only, V2.4-L runs paper, core V2.4 lives leverage-free.

---
## 📛 NAMING (user 2026-06-27): **V2.5 = V2.4 + leverage** — canonical
- **V2.4** = leverage-free core (custom30V NEUTRAL-only parking + recovery-park leverage-free). **Go-live 2026-06-30.**
- **V2.5** = V2.4 + the LEVERAGE layer (was "V2.4-L"; renamed for simplicity). The ONLY difference vs V2.4 = leverage.
  - = state-blind + PE-gate recovery-LEVER, **MGE 1.5** (Spyros-approved, MGE_HARD 1.65), deploy vehicle = yieldcombo (pbcombo rejected), + safety stack: 4 entry-guards + episode breaker −15% (Spyros) + NAV≤100B auto-disable (B3) + PE-freshness fail-closed (B4).
  - **Account: [SPACEX-ACCOUNT]** (DNSE RocketX margin, loan_package_id=1840, borrow 12.5%/yr, 28 custom30V eligible collateral) — user-confirmed 2026-06-27.
  - **@50B: 30.05% / Sharpe 1.82 / MaxDD −20.1 / Calmar 1.49 / self-check 0** at real 12.5% borrow (lever net +1.00pp vs leverage-free).
  - Risk layering (Mafee-confirmed): Spyros −15% NAV → S4 internal ~−31% NAV → DNSE call −44.4% **portfolio** (=−66.7% NAV @1.5x). System always cuts well before the broker.
  - **Status:** R&D-complete, all 4 blockers cleared. Live-activation = POST-go-live (needs live-recommend integration). Go-live 2026-06-30 = V2.4 leverage-free, unaffected. All V2.5 env knobs default OFF = byte-identical.

## 2026-06-27 — Earnings Responsiveness Beta for LAG/PEAD (Taylor)
**Q:** Should LAG (PEAD book) add a filter favoring stocks that react strongly+correctly to earnings?
**Data:** 22 liquid VN large-caps (custom30V core: banks+HPG/DGC/VHC/FPT/MWG/PNJ...), 924 clean earnings events 2015–2026.
**Method (look-ahead-safe):** SUE proxy = `NP_R` (seasonal-random-walk YoY surprise, NP_P0/NP_P4−1, require NP_P4>0, winsor ±200%). Anchor = `ticker_financial.Release_Date`. react_adj = (Close[+5]/Close[pre]−1) − VNINDEX same window; drift_adj = (Close[+40]/Close[+5]−1) − VNINDEX. Responsiveness beta = OLS slope react_adj~SUE per ticker. CSV: /tmp/earnings_events.csv (regen via BQ query in job Taylor_20260627_065705).
**Results:**
- Responsiveness beta WEAK: mean R²=0.058, only 5/22 names |t|>2. Top responders = big banks (CTG/VCB/MBB), not low-coverage names.
- PEAD drift (pos-SUE tercile, +5→+40d, mkt-adj): LO-responsiveness group +4.97% (t=3.78) vs HI-responsiveness +1.02% (t=1.19, ns). PEAD spread pos−neg: LO +2.93pp (t=1.86) vs HI −0.36pp. → filter runs OPPOSITE to hypothesis (under-reaction → drift).
- Effect is mean-driven/outlier-skewed: baseline pos-SUE drift mean +3.05% but **median +0.66%, %>0=53%** (≈coin-flip); pos-vs-neg median gap ~0. corr(react_adj,drift_adj)≈0 (no event-level continuation).
**Verdict: NO** — do not add high-earnings-responsiveness filter to LAG. Theoretically backwards (PEAD = under-reaction anomaly) and empirically too noisy in liquid universe (PEAD weakest where coverage/liquidity highest — KB illiquidity premium <1B ADV). **CONDITIONAL next lever:** if an earnings tilt is wanted, tilt on **fresh high-SUE** (NP_R top tercile + sessions-since-Release_Date < drift window), NOT responsiveness — and backtest in the actual (broader/less-liquid) LAG universe first; median-flat PEAD here means it needs proper validation.

---

### custom30B BULL-parking vehicle — walk-forward @1B/5B (Taylor 2026-06-27, job Taylor_20260627_103040)
Mike dispatch: at go-live scale (1B-5B), does custom30B out-park custom30V (and cash) in DT5G BULL/EXBULL periods; lower the 150B bull-park threshold? **Method:** isolated BULL-days-only basket return (NOT full V2.4 blend). build_pit top30/gate≤3/q2m5/namecap0.10. custom30V=yieldcombo; custom30B=pemom MOM_W=1.0 LIQ_FLOOR_B=5 (R6 spec). DT5G state from `vnindex_5state_dt5g_live`, bull mask {4,5}. Cash=0%. CAGR annualised over BULL-time only.
- **Script:** `c30b_bull_walkforward.py` | **CSV:** `data/c30b_bull_walkforward.csv` (per-day V/B/cash bull returns) | AUDIT_END=2026-06-19 | **self-check:** custom30B FULL cum recomputed from CSV = 305.2250% vs in-mem 305.2250% (diff 3.2e-12pp ≈ 0) ✓ | BQ_CACHE_THREADS=1.
- **Bull-days in window:** 465 total. **IS 2014-19 = 53 days (≈only 2018 melt-up; 2014/15/16/19 had ZERO bull days)**; OOS 2020-26 = 412 (2021 alone=183). → structurally only ~1 distinct IS bull regime → weak walk-forward by construction.
- **Metrics (CAGR bull-time / Sharpe / MaxDD):** FULL custom30V 87.35%/2.41/−20.8, custom30B 113.47%/2.75/−20.3 (**B−V +26.1pp/+0.34Sh**). **IS** V 278.75%/4.38, B 270.80%/4.11 (**B−V −7.95pp/−0.27 — B LOSES IS**). **OOS** V 71.13%/2.12, B 98.83%/2.54 (**B−V +27.70pp/+0.43 — B WINS OOS**). Both vehicles ≫ cash (cash=0% in bull).
- **Capacity:** NON-binding at go-live. Basket 60-sess ADV ~9–11 **trillion** VND; deploy@1B≈210M total / 21M max single name, @5B≈1050M/105M; per-name 20%-ADV cap ~60–73B ⟹ OK by ~1000×. The 150B gate is NOT a capacity constraint at 1-5B.
- **TC:** per-rebalance turnover V=33.5% / B=30.2% → ~0.24–0.27%/yr drag (quarterly, 2-side, 10bp). Negligible.
- **VERDICT: custom30B vehicle = FAIL walk-forward / do-not-deploy.** Edge sign FLIPS IS(−8pp)→OOS(+28pp); full-period +26pp is entirely the single 2020-21/2024-25 bull regime (regime-luck), not a robust selection edge — consistent with **THREAD(c)** (mom200 IC≈+0.002 in bull = ZERO; value 1/PE dominates) and **R6** (faithful full-system: B vs V +0.57pp @20B, WASH @50B). Reconciliation: +26pp bull-time × ~15% bull-fraction × ~0.21 deploy ≈ +0.8pp/yr full-system ≈ R6's +0.57pp @20B.
- **Threshold recommendation:** (1) Capacity allows bull-park at go-live 1-5B — 150B is a Sharpe/lumpiness gate, not capacity. (2) Default stays **bull-park OFF <150B = R3 NEUTRAL-only** (Sharpe 1.87>1.82, custom30B/V bull-park hurts 2024/25). (3) IF bull-park is ever enabled, use **custom30V** (robust value vehicle), NOT custom30B (no walk-forward-robust edge). Do not lower a threshold to deploy a non-robust feature.

## Delta/momentum signals — IC validation for 8L screener (2026-06-27, Taylor)
**Question:** Do "improving" stocks (positive delta) earn higher forward returns? Validate 4 delta signals.
**Method:** event-panel `/tmp/delta_panel.parquet` — ticker_financial deltas joined ASOF to first ticker_prune session ≥ Release_Date (no look-ahead; signal known at release, fwd return measured forward). Filters: gap≤15d, liq Trading_Value_1M_P50≥3bn. IC = Spearman(signal, profit_1M/2M) — profit_* TRAINING-ONLY, used for IC eval only. n≈7.8k events FULL / 4.2k in 8L rating≤3 (rating_8l.csv whitelist; caveat: snapshot membership → mild survivorship on universe, not on signal). IS=2014-19, OOS=2020-26.
**Signal defs (all: positive=improving):** d_FSCORE=FSCORE−FSCORE_P1; d_NPR=NP_R − NP_R(lag4Q) gated NP_P4>0 (earnings YoY *acceleration*); d_CashCyc=CashCycle_P4−CashCycle_P0 (cycle shortened), fin routes excl; d_Revenue=Revenue_YoY_P0−Revenue_YoY_P4 (rev accel).

| signal | univ | IC_2M | t | IS_2M | OOS_2M | consist | verdict |
|--------|------|-------|---|-------|--------|---------|---------|
| d_NPR | QUAL | 0.083 | 5.1 | 0.021 | 0.104 | 11/13 | **WIRE (strongest)** |
| d_FSCORE | QUAL | 0.057 | 3.7 | 0.017 | 0.073 | 10/14 | **WIRE** |
| d_Revenue | QUAL | 0.051 | 3.3 | 0.086 | 0.041 | 12/14 | optional (redundant w/ d_NPR, corr .34) |
| d_CashCyc | QUAL | 0.002 | ~0 | 0.009 | -0.007 | 7/14 | **REJECT** (no edge) |
| composite2 (z d_NPR+d_FSCORE) | QUAL | 0.073 | 4.7 | 0.014 | 0.097 | — | use for profit_1M; d_NPR alone best for 2M |

Quintile profit_2M (QUAL, monotonic): d_NPR Q1=1.71% Q3=4.58% Q5=6.02% (+4.3pp); d_FSCORE +2.8pp; composite +4.0pp.
**Caveat:** edge concentrated OOS (2020+); IS weak/near-zero for all (regime: post-2020 VN reacts more to earnings). But these are raw economic deltas (NO param fit) → not overfit; PEAD/earnings-momentum is robust anomaly.
**Wiring:** d_NPR (primary) as a SEPARATE `delta_momentum` column → use as tiebreaker sort within a rating bucket and/or bounded ±1 sub-rank notch (never cross rating tiers). Do NOT fold into value_score (contaminates value axis). d_NPR overlaps LAG/PEAD SUE (level) but is acceleration (2nd deriv) — novel use in 8L = quality-trajectory tiebreaker. Live signal uses only point-in-time financials (no profit_* leak).

## Delta_momentum WEIGHT TILT inside custom30V parking basket — IS/OOS backtest (2026-06-27, Taylor, job Taylor_20260627_111639)
**Q (Mike dispatch):** Does tilting custom30V intra-basket weights toward improving-fundamentals names (ΔNP_R + ΔFSCORE, weights 0.6/0.4 from the IC study above) BEAT plain namecap custom30V in V2.4 NEUTRAL parking? WIRE only if BOTH OOS CAGR and OOS Calmar improve (no DD trade-off), net of extra intra-basket turnover.
**Script:** `data/delta_tilt_backtest.py` (new; NO production code touched) | AUDIT_END=2026-06-19 | DT5G state `vnindex_5state_dt5g_live`.
**Method:** `cb.build_pit(yieldcombo, quality=none, gate_rating=3, rebal=q2m5, weight_scheme=namecap)` called ONCE → baseline NAV + membership + raw panel. **Membership UNCHANGED by tilt** (top-30-by-yieldcombo stays; only weights move). PIT delta from `ticker_financial` as-of `Release_Date` (no look-ahead): d_NPR=(NP_P0/NP_P4−1)−(NP_P1/NP_P5−1) [req NP_P4>0 & NP_P5>0], d_FSCORE=FSCORE−FSCORE_P1. Per rebal: z-score within the 30 basket names → dm=0.6·z(dNPR)+0.4·z(dFSCORE) → tilt_factor=1+0.15·clip(dm,±2) (≤±30% weight adj), missing→1.0. NAV reconstructed by me for both variants; tilt pays EXTRA intra-basket turnover TC=0.5·Σ|w_tilt−w_cap|·TC each rebal. Same DT5G overlay + cost model as `custom30v_singlebook_faithful.py` (TC=0.3%, borrow 10%/yr, rebal_turn 0.35).
**Self-check:** reconstructed baseline (tilt_factor=1) vs build_pit level_dict → max daily-return abs diff **3.3e-16 ≈ 0** ✓.

| Window | Metric | Baseline | Delta_Tilt | Diff |
|--------|--------|----------|------------|------|
| FULL | CAGR% | 23.64 | 23.75 | +0.11 |
| FULL | Calmar | 1.19 | 1.21 | +0.02 |
| IS 2014-19 | CAGR% | 20.04 | 20.11 | +0.07 |
| IS 2014-19 | Calmar | 1.31 | 1.31 | −0.00 |
| OOS 2020+ | CAGR% | 27.06 | 27.21 | **+0.15** |
| OOS 2020+ | Sharpe | 1.42 | 1.42 | +0.01 |
| OOS 2020+ | MaxDD% | −19.9 | −19.6 | +0.3 |
| OOS 2020+ | Calmar | 1.36 | 1.39 | **+0.03** |

**Tilt footprint (why so small):** avg intra-basket weight MAE tilt-vs-cap = **0.132%**, avg one-way extra turnover/rebal = 1.98%, avg top-10 set changes/rebal = 0.38 names. The namecap (cap-weight, 0.10 cap) structure leaves almost no room — mega-caps already at the 10% cap can't tilt up; the ±15% lever only nudges the small-weight tail.
**VERDICT: technically PASS the WIRE rule (OOS CAGR +0.15pp AND OOS Calmar +0.03 both improve, IS also +0.07, DD improves, no overfit signature) — BUT magnitude is WITHIN NOISE.** Effect is the SAME signal already validated by the IC study (d_NPR/d_FSCORE PEAD), here applied as a within-basket reweight where the parking vehicle is cap-weighted+capped → the tilt cannot express itself (MAE 0.13%). **Recommendation: DO NOT wire as a standalone custom30V feature** — +0.15pp OOS doesn't justify added production complexity/turnover bookkeeping. The delta_momentum signal pays off where it has room to act = the **8L SCREENER tiebreaker / LAG selection** (per the IC study), NOT as a parking-basket weight tilt. Direction is right; the vehicle is wrong.

## Event-study: ΔNP_R (earnings-acceleration) selection inside LAG/PEAD pool (2026-06-27, Taylor, job Taylor_20260627_120256)
**Q (Mike dispatch):** Within the LAG positive-surprise pool, do accelerating-growth events (d_NPR>=0) earn higher forward T+25 than decelerating (d_NPR<0)? IS=2014-19 / OOS=2020+.
**Script:** `lag_dnpr_event_study.py` (new; NO production code touched) | events `data/earnings_events_classified.csv` | d_NPR from `data/bq_cache/ticker_financial.parquet` | T+25 prices from `data/bq_cache/ticker_prune.parquet`. Pool CSV → `data/lag_dnpr_pool.csv` (6181 events).
**Method (book-faithful):** entry=Release_Date+5 sessions (Open), exit=Release_Date+30 sessions (Open) on GLOBAL session calendar (ffill≤5) = 25-session hold, open-to-open %. d_NPR PIT = (NP_P0/NP_P4−1)−(NP_P1/NP_P5−1), guard NP_P4=0|NP_P5=0→NaN. Pool gate (task) = NP_R>0. Means winsorized 1%/tail; spreads/t-stats on RAW (Welch). NOTE: `earnings_surprise_data.pkl` unreadable in pandas 2.3.3 (2D-datetime block bug) → rebuilt d_NPR direct from BQ-cache parquet (auditable).

| Window | A d_NPR≥0 mean% | A hit% | A Sh | B d_NPR<0 mean% | B hit% | B Sh | spread(raw) | Welch t |
|--------|----------------|--------|------|----------------|--------|------|-------------|---------|
| IS 2014-19  | 4.19 (n=1471) | 58.1 | 0.31 | 2.88 (n=753)  | 57.0 | 0.16 | +0.96pp | 1.27 |
| OOS 2020+   | 6.38 (n=2545) | 63.4 | 0.40 | 4.54 (n=1220) | 57.5 | 0.30 | +1.86pp | **3.49** |
| FULL 2011+  | 5.55 (n=4150) | 61.4 | 0.37 | 3.91 (n=2031) | 57.3 | 0.24 | +1.54pp | **3.59** |

**Robustness on the ACTUAL deployed LAG entry gate (NP_R>=15, not NP_R>0):** IS A 4.12% vs B 3.87% (+0.25pp, hit −0.4pp → ~0 in-sample); OOS A 6.49% vs B 4.96% (+1.53pp, hit +4.6pp). Edge holds OOS but ~vanishes IS once the surprise gate is already tight.
**VERDICT: PASS as an event-level SELECTION signal** — d_NPR≥0 beats d_NPR<0 on forward T+25 with sign-consistent IS+OOS, OOS significant (t=3.5, +1.86pp, hit +5.9pp, higher Sharpe). Confirms the IC-study recommendation (job …105942) that delta_momentum acts where it has room = LAG selection. **BUT do NOT hard-wire as a filter yet:** (1) IS spread not significant (t=1.27); (2) on the live NP_R>=15 gate the IS marginal edge ≈0 (+0.25pp); (3) two analogous tilts were 50B-harness-REJECTED today (finer-3-tier-SUE −0.66pp CAGR; namecap weight-tilt +0.15pp within-noise). → Candidate for a SOFT LAG entry tilt (prefer d_NPR≥0 names when book is capacity-constrained at 12 slots), gated behind a faithful 50B V2.4 harness A/B before any LIVE change.

## V2.4 50B harness A/B: LAG d_NPR>=0 hard filter (2026-06-27, Taylor, job Taylor_20260627_121416)
**Q (Mike dispatch):** Event-study (job …120256) found accel events (d_NPR>=0) beat decel +1.86pp OOS (t=3.49). Harness-confirm before wiring: baseline LAG vs LAG+d_NPR>=0 filter in the production-style 50B two-book system (Book A BAL 25B + Book B SWITCHED 25B with the LAGGED earnings-drift schedule).
**Script:** `data/lag_harness_dnpr.py` (new; NO production code touched). Faithful clone of `pt_v4_full_faithful.py` (same `simulate_holistic_nav` engine, TC=0.3% round-trip, borrow 10%/yr, 20%-ADV/5-day fills, DT5G state `daily_comovement_dt5g.csv`, ETF parking {3:0.7}). Only change: LAG entry schedule built twice — A=prodspec gate (NP_R>=15 & prior_n_good>=4 & pa_HL3>=5); B=same + d_NPR>=0. Book A (BAL) identical → run once; Book B run twice; total=A+B. NAV CSVs `data/lag_harness_dnpr_nav_*.csv`, JSON `data/lag_harness_dnpr_results.json`. AUDIT_END=2026-06-09.
**Recon note:** `earnings_surprise_data.pkl` unreadable (pandas 2.3.3 2D-datetime bug) → surprise_B_MA (HI/LO split) AND d_NPR rebuilt from `data/bq_cache/ticker_financial.parquet` (NP_P0..P5), merged on (ticker,quarter,Release_Date); guard denom==0→NaN. d_NPR=(NP_P0/NP_P4−1)−(NP_P1/NP_P5−1).
**Filter footprint:** LAG schedule 2345→1630 entries (−715, −30.5%). OOS 1577→1125 (−28.7%).

| Window | N_evt A | N_evt B | CAGR_A | CAGR_B | dCAGR | DD_A | DD_B | Cal_A | Cal_B | dCal |
|--------|---------|---------|--------|--------|-------|------|------|-------|-------|------|
| FULL       | 2345 | 1630 | 13.09 | 11.65 | **−1.44** | −21.3 | −28.8 | 0.61 | 0.40 | −0.21 |
| IS 2014-19 |  751 |  497 |  7.87 |  5.00 | **−2.87** | −21.3 | −28.8 | 0.37 | 0.17 | −0.20 |
| OOS 2020+  | 1577 | 1125 | 18.19 | 18.23 | +0.04 | −18.9 | −18.5 | 0.96 | 0.99 | +0.03 |

**VERDICT: DO NOT WIRE.** The literal WIRE rule (OOS CAGR↑ AND Calmar↑ AND drop≤40%) technically passes on OOS — but the OOS gain is **+0.04pp CAGR / +0.03 Calmar = pure noise**, while the filter **destroys IS (−2.87pp CAGR, Calmar −0.20) and FULL (−1.44pp, MaxDD −7.5pp worse)**. A hard filter that breaks even OOS by noise but costs ~3pp IS and worsens full-period DD fails walk-forward robustness in spirit. Mirrors today's pattern (finer-3-tier-SUE −0.66pp; namecap weight-tilt +0.15pp within-noise): d_NPR is a real but SMALL selection signal that does NOT survive as a hard harness event-drop. Dropping 30% of LAG events shrinks the opportunity set/diversification (decel events still hit 57%); the isolated event-study spread doesn't translate through 12-slot limits + sizing + book dilution. **Keep d_NPR at most as a SOFT tiebreaker when the LAG book is capacity-constrained, NOT a hard filter.** Caveat: absolute CAGR here (13% FULL / 18% OOS) is the always-on V4-faithful two-book ensemble level, lower than the V2.4 R3 NEUTRAL-only headline — but the A/B DELTA is what's valid and it is internally consistent.

## WORKFLOW STEP 3.5 — Bootstrap robustness (process decision, 2026-06-29, Taylor)
**Decision:** Bootstrap robustness becomes a **standing workflow step (3.5)**, placed AFTER walk-forward IS/OOS (step 3) and BEFORE/AT wiring (step 4). It is NOT a new screen for exploratory variants — it runs ONLY when a config is one of: (a) being promoted to production/go-live, (b) a leverage/sizing decision, (c) Spyros needs a quantified DD tail to calibrate the breaker. Tool: **`bootstrap_nav.py <audit_csv> [baseline_csv]`** (merged from the now-deleted `bootstrap_robustness.py` + `bootstrap_v25_compare.py`; circular block bootstrap L=21d, B=4000, seed=12345 → deterministic).
**Why add it:** it changed a real decision — V2.4 DD anchor moved from −18% (single historical path) to **~−29% (5th-pct)**; historical MaxDD is one draw and under-states the tail. The 5th-pct MaxDD is the correct sizing/psychological anchor.
**Why placed at the END, not as a screen:** running CIs on every variant = the multiple-testing trap (compute 50 CIs, one looks great by luck). This season 6 rejected variants were NOT bootstrapped; only the 2 real go-live candidates (V2.4, V2.5) were. The cost is near-zero once the audit NAV CSV exists (the audit is run anyway).
**Relation to walk-forward (complement, not replacement):** walk-forward = "edge survives unseen TIME / not period-overfit" (structural, pass/fail GATE). Bootstrap = "given this return distribution, how much could LUCK swing it + where is the DD tail" (sampling, NOT pass/fail).
**Output discipline:** bootstrap is a **sizing/confidence input for Spyros**, NOT an auto-reject threshold. Spyros owns the risk-gate call (precedent: bootstrap quantified the tail → Spyros chose MGE 1.5 ok / 2.0 reject). Always quote the honest limit: sampling-only, regime-blind → a LOWER bound on true uncertainty.
**Pinned reference numbers (`bootstrap_nav.py /tmp/golive_daily_nav.csv`, reproduced 2026-06-29):** V2.4 go-live CAGR act 27.8% / 5th 18.6% / 95th 37.8%; Sharpe 5th 1.22; MaxDD act −17.6% / 5th −28.6%; P(loss)=0%, P(DD<−30%)=3.3%, P(DD<−40%)=0.2%. V2.5 MGE1.5 (small-acct profile, lever-on throughout): CAGR 30.4% / 5th 20.3%; DD_5th −30.5%; P(<−30%)=5.6%, P(<−40%)=0.4%.

## Gap-adaptive fill study (proxy) — Layer-3 should adapt to abnormal open (2026-06-29, Taylor)
**Q (user):** buy-list name shows an abnormal open move vs its ~1M intraday pattern (e.g. +3% at open) — should fill timing adapt? **Script:** `gap_adaptive_proxy.py` (DuckDB on `data/bq_cache/ticker_prune.parquet`, deterministic). Universe = liquid quality-gated, 2014+, liquidity floor 5B/day, |gap|<=0.15 (VN band; beyond=corp-action). gap_z = (Open/Close_T1−1) / trailing-20d causal realized-vol. intraday = Close/Open−1 (maps onto Layer-3 Open-vs-ATC choice). fwd20 = profit_1M (research only). N=408,622 ticker-days, 392 names. Walk-forward IS 2014-19 / OOS 2020+.

**FINDING 1 — EXECUTION (intraday give-back), the headline. STRONG, MONOTONIC, IS+OOS-STABLE:**
| gap_z bucket | N | intraday (Open→Close) | t | fwd20 |
|---|---|---|---|---|
| z<−2 (big DOWN) | 3,395 | **+356 bps** (recovers) | 41 | +1.03% |
| −2..−1 | 10,201 | +189 bps | 46 | +0.95% |
| −1..1 (normal) | 382,428 | −5 bps | −11 | +0.92% |
| 1..2 | 10,392 | −105 bps | −39 | +2.13% |
| z>2 (big UP) | 2,206 | **−246 bps** (gives back) | −33 | +3.35% |
IS up-gap −324bps / down-gap +445bps; OOS up-gap −208bps / down-gap +323bps — direction + magnitude stable both windows. → **Classic intraday overreaction mean-reversion, HUGE (±2.5–3.5%), dwarfs TC ~0.3%.** Decision: on a buy-list name, abnormal **UP-gap → DON'T chase, wait to ATC/limit (save ~2.5%)**; abnormal **DOWN-gap → BUY AT OPEN, capture ~3.5% recovery**. Two-sided.

**FINDING 2 — THESIS/alpha (forward drift), book-specific, secondary:** up-gap fwd20 +3.35% (>normal +0.92%) — but the extra drift is a **MOMENTUM** phenomenon (mom-proxy up-gap +3.64%), **NOT PEAD** (earnings-fresh up-gap fwd20 −0.28%, t=−0.4 = noise). Down-gap fwd20 ≈ normal (not a falling knife on average) → confirms down-gap is a fine entry. So the gap is informative about the thesis ONLY for momentum names; for LAG/PEAD the gap is pure execution noise (drift over weeks swamps it).

**ACTIONABLE DELTA vs current Layer-3:** current rule (non-TOP → 11:15/ATC) ALREADY waits → it is correct on UP-gaps (don't chase). The value is the **DOWN-gap side: current rule pays ~+356 bps vs open by waiting through the recovery.** → Proposed refinement: Layer-3 becomes **gap_z-conditional** — flip to BUY-AT-OPEN on abnormal down-gap (z<−2). Pure execution, zero added risk (alpha call already made by buy-list); free-insurance + small edge.

**CAVEATS:** (1) gap_z is a DAILY proxy for intraday abnormality (full-universe intraday bars absent) — Close/Open−1 IS definitionally intraday, so give-back is real, but the within-day PATH (give back by 11:15 vs only ATC) needs the 16-name true-intraday set (`data/intraday_1m`) to set the exact target time → next step before wiring. (2) Falling-knife risk on down-gap is the ALPHA decision (buy-list), NOT execution — clean separation. (3) Capturability: don't market-buy into up-gap; use ATC/limit. **Gate before LIVE:** Mafee fill-rule tweak, user-approved (real-money execution change).

### Cross-check on TRUE intraday (16 names, 1-min, 2023-09..2026-06) — `gap_path_crosscheck.py`
Confirms the daily-proxy DIRECTION on real intraday + sets the wiring target time. 10,632 ticker-days.
| bucket | N | ATC vs open | t | 11:15 vs open | % move done by 11:15 |
|---|---|---|---|---|---|
| z<−2 DOWN | 162 | **+181 bps** (recovers) | 9.9 | +101 bps | 56% |
| z>2 UP | 83 | **−156 bps** (gives back) | −5.2 | −134 bps | 86% |
Monotonic across buckets (−1..1 ≈ −9bps). Magnitudes smaller than full-universe daily (down +356/up −246) because these 16 are all large/mid liquid names (revert less than the full liquid tail) → **edge SCALES UP on smaller liquid names we actually park in.**
**WIRING SPEC (clean):** DOWN-gap path is POSITIVE at every checkpoint → **OPEN (09:15) is the day's cheapest entry**; waiting to 11:15 costs ~+100bps, to ATC ~+180bps. UP-gap give-back is **86% done by 11:15** → current Layer-3 (non-TOP→11:15) already correct. → **Proposed gap_z-conditional Layer-3:** if `gap_z < −2` on a buy-list name → override to **BUY-AT-OPEN (09:15)**; else keep v4 hybrid (non-TOP→11:15 / TOP→ATC). UP-gap needs no change. Pure execution, zero alpha risk. Did NOT pull vnstock — daily(408k rows) + 16-name intraday triangulate cleanly; more 1-min names would be marginal (vnstock 1-min history ≈ recent window only).
**NEXT:** draft the rule for Mafee (gap_z source = causal T-1 rvol; buy-list membership; LIVE needs user approval). Magnitude-by-liquidity cut available from daily data if needed for EV/blast-radius.

## Fair-value multiples-reversion PROTOTYPE + edge backtest (2026-06-30, Taylor)
Scripts: `gap_fairvalue_backtest.py`, `gap_fairvalue_orthogonality.py` (DuckDB on ticker_prune, deterministic). Quality-gated (ROE_Min3Y>=0 & FSCORE>=5, golden-floor proxy; CF_OA_3Y absent in cache), liquid>=5B, 2014+, ~164k name-days. profit_* = forward LABEL only.
**FINDING 1 — naive own-history multiple reversion FAILS.** fair_mult = the name's own MA5Y multiple; disc = MA5Y/current-1. Rank-IC SIGN FLIPS IS->OOS: d_pe IS -0.026 / OOS +0.030; d_pb IS -0.022 / OOS +0.051. Quintiles HUMP-shaped (cheapest Q5 underperforms middle = value trap). fair-price outputs corrupted (PVD PE_MA5Y=107 from near-zero-EPS years -> fair 104k vs price 30k). This is ~what a generic /valuation ("below historical average") produces -> a value trap. REJECT.
**FINDING 2 — fundamental-anchored justified multiple is STABLE.** fair_PB = ROIC5Y/r (r=0.13 placeholder); d_pb_just = fair_PB/PB-1. Rank-IC POSITIVE both windows (IS +0.021 t3.9 / OOS +0.032 t8.6); cheapest OOS quintile profit_2M +4.67% vs ~2.7% rest (no value-trap hump). d_eveb also stable (EBITDA less corruptible than EPS) but weak.
**FINDING 3 — orthogonality (Fama-MacBeth vs existing composite ey 1/PE + cfy 1/PCF; PS absent in cache).** d_pb_just ADDS incremental signal controlling for composite: b_just|comp +0.197(t6.0)1M / +0.500(t9.2)2M ALL; residual-IC OOS +0.017(t5.0)1M / +0.016(t4.6)2M = NOT redundant. Complementary across regimes: IS the pure-yield composite is weak/negative (IC_comp -0.006) and d_pb_just carries the value load; OOS composite strong and d_pb_just adds modestly. BUT incremental add is SMALL (residual IC ~0.01-0.017).
**KEY REFRAME:** under cross-sectional ranking, d_pb_just_z is IDENTICALLY z(ROIC5Y/PB) — the r=0.13 cost-of-equity and the -1 are affine constants that wash out of the rank. So the SIGNAL = quality-adjusted book yield (ROIC/PB); the "missing cost-of-equity/rates feed" is needed ONLY for an ABSOLUTE VND fair price, NOT for the ranking signal.
**VERDICT / recommendation:**
 (a) SCREENING use — add ROIC/PB (quality x book-cheapness) as ONE more component to the rating_8l value composite (cheap, I own it, NO rates feed needed). Gate: does the AUGMENTED composite beat current rating OOS on actual selection (not just raw IC)? before wiring.
 (b) ABSOLUTE VND fair-price engine — needs cost-of-equity feed + per-archetype justified formulas + FORWARD estimates; given the ranking add is small, NOT worth building as a production alpha source. Value is qualitative (a target price to anchor discussion) -> on-demand per name; this is where an LLM /valuation can assist as a qualitative companion, never as a wired signal.

### Selection-level A/B (2026-06-30) — ROIC/PB does NOT improve actual picks → DO NOT add to rating_8l
Script `gap_fairvalue_selection_ab.py`. Monthly rebalance, quality-gated liquid universe, top-25 by A=z(ey)+z(cfy) vs B=+z(ROIC/PB). (IS pre-2018 degenerate: ROIC5Y 5y-history + >=50-name gate shrinks early universe; effective window 2018-01..2026-05, 70 OOS months.)
| window | h | A | B | delta(B-A) | t | win% |
|---|---|---|---|---|---|---|
| ALL | 1M | 2.34% | 2.31% | **-0.04pp** | -0.2 | 44% |
| OOS20+ | 1M | 2.47% | 2.42% | **-0.05pp** | -0.3 | 44% |
| OOS20+ | 2M | 4.55% | 4.48% | -0.06pp | -0.3 | 41% |
Mean basket overlap 21/25 (84% identical); the ~4 marginal name-swaps add ~0 (slightly negative). Per-year delta noisy/mixed-sign (2019 +0.45, 2022 +0.40 vs 2024 -0.54, 2025 -0.34) = no consistent edge.
**VERDICT: DO NOT add ROIC/PB to the rating_8l value composite.** The small residual-IC (~0.015 OOS) from the orthogonality test does NOT survive portfolio construction — the composite already ranks cheap-quality names at the top, ROIC/PB only reshuffles within an already-good top-25 and the swaps wash. Same pattern as d_NPR / SUE-tilt / stability-floor: a small raw-IC signal that dies at the top-K selection reality. **The value axis is SATURATED.**
**THREAD CLOSED — answer to "fair-value engine / is /valuation better":** (1) naive historical-multiple reversion = value trap (rejected); (2) fundamental-anchored justified multiple (=ROIC/PB) = small stable raw edge but (3) adds NOTHING to existing selection. Net: rating_8l already captures the available value edge; a fair-value RANKING engine gives no new alpha. Absolute VND fair-price is worth keeping ONLY as a qualitative/communication tool (on-demand per name; LLM /valuation can assist there, never wired as signal). The only genuine data gaps (forward estimates, cost-of-equity feed) buy absolute-price PRECISION, not alpha.

## gq_score (growth-quality / "golden eggs") DECISIVE GATE — 2026-06-30, Taylor → FAIL, DO NOT WIRE
Script `gq_score_gate.py` (DuckDB, deterministic; ASOF point-in-time join ticker_financial→ticker_prune monthly, fin.time=release date<=selection day, 0 look-ahead, staleness cap 280d). Design = Taylor_20260630_040305: a THIRD selection axis (growth-WITH-quality) orthogonal to rating(quality)+value. gq_score = z(Revenue_YoY_P0 growth) + z(GPM_P0−GPM_P4 margin-trend), credited only when sustain(YoY_P0>0 & YoY_P4>0) & CF_OA_P0>0 (anti-fiction gate), else floored. Self-check: 8,679 selection rows, 344 names, 150 months 2014-01..2026-06, 0 look-ahead violations, median staleness 42d, gq_score NaN 0.
**GATE 1+2 — IC (raw + RESIDUAL to value_z+quality_z):**
| window | h | raw-IC | resid-IC | t |
|---|---|---|---|---|
| IS14-19 | 1M | +0.006 | +0.003 | 0.2 |
| OOS20+ | 1M | +0.024 | +0.019 | 1.3 |
| OOS20+ | 2M | +0.012 | +0.013 | 0.9 |
Residual-IC OOS technically >0 but WEAK & insignificant (t~1.3). IS≈0 (effect not stable across regimes — wrong shape for a return signal). Bar: fair-value/ROIC-PB also showed ~0.015 residual-IC and still failed selection.
**GATE 3 — selection A/B, top-25 monthly, A=quality+value vs B=+gq_score (overlap 23/25):**
| window | h | A | B | delta(B-A) | t | win% |
|---|---|---|---|---|---|---|
| OOS20+ | 1M | 2.52% | 2.56% | **+0.05pp** | 0.6 | 46% |
| OOS20+ | 2M | 4.56% | 4.56% | **−0.00pp** | -0.0 | 46% |
Per-year delta alternating-sign (2023 −0.16, 2025 +0.13, 2026 −0.27) = no consistency. (IS A/B degenerate: only 3 months clear the 50-name gate pre-2020 — sustained-growth+liquid universe too thin early.)
**SENSITIVITY (decisive) — decompose gq, OOS profit_1M:**
| variant | resid-IC | A/B d1 | win |
|---|---|---|---|
| growth only (z Rev-YoY) | **−0.011** | **−0.127pp** | 46% |
| margin only (z GPM trend) | +0.013 | +0.020pp | 43% |
| cf-gate only (no sustain floor) | +0.007 | −0.065pp | 51% |
**The headline thesis FAILS: revenue-growth ALONE is a NEGATIVE residual signal OOS** (−0.011 resid-IC, −0.127pp A/B) — chasing growth on top of a quality+value top-25 is a drag (overpaying). Only the margin-trend term is mildly +IC, and it evaporates at selection (win 43%). gq_score's faint positive came from margin + the CF floor, NOT from growth (the axis's whole premise).
**Orthogonality:** corr(gq,quality_z)=+0.02 (genuinely orthogonal to quality, as designed), corr(gq,value_z)=+0.11 (mild). Distinct axis — but distinct ≠ additive.
**VERDICT: FAIL → DO NOT wire gq_score into rating_8l.py, and DO NOT patch stability() for growth.** Same shape as fair-value/d_NPR/SUE/stability-floor: a small raw-IC that dies at top-K selection. The design's q2 diagnosis (core_score has no growth term; stability() docks acceleration) is a TRUE description of the scorecard, but adding growth back empirically does NOT improve picks — growth-reward is non-additive and growth-alone is negative. The "proven-5Y bias" is not costing selection return. **Quality+value at top-25 already captures the actionable signal; the growth axis is NOT an edge.**

## 2026-06-30 · Compounder early-detection backlook (Taylor_20260630_042054)
**Source:** ticker_financial, 5 names 2013Q2–2017Q1. CSV `/tmp/compounders.csv` (74 rows). Margins ×100 to %, mcap≈PE×NP_P0×4 (rough; EPS field mis-scaled, do not use EPS×OShares).
**Entry snapshot (approx buy window):**
```
 tk      Q  RevYoY  GPM  NPM  ROE  ROIC CF_OA FSC  PE   PB   mcap_bn
HPG 2014Q1  0.65  21.3 13.4 0.25 0.40 pos  6   9.8 2.26  ~34000
MWG 2015Q1  0.58  14.6  4.2 0.53 1.00 NEG  2  20.6 8.85  ~19000
PNJ 2014Q1  0.39   9.9  3.2 0.15 0.43 pos  5  12.9 1.90   ~4000
VCS 2014Q4  0.89  26.6 18.6 0.24 0.67 NEG  6   6.1 1.64   ~2600
DGC 2016Q1 -0.08  18.4  9.9 0.35 0.31 pos  3   7.3 1.65   ~1700
```
**Trajectory (multi-qtr) signature of genuine ramps (HPG'14, VCS'14-15, MWG'14-15):** sustained RevYoY>30-90%; ROE_TTM rising AND >20% (HPG 22→30, VCS 6→44, MWG 17→56); ROIC_TTM>40%; margin EXPANSION for HPG/VCS (VCS GPM 21→47, NPM 4→18 textbook), FLAT for MWG (retail, edge=volume/ROE); FSCORE 6-8 HPG/VCS.
**DGC 2016 anomaly (honest):** at dispatched entry DGC was DECELERATING (RevYoY−0.08, ROE 0.42→0.21, margins 20→11.5). Real compounding = 2020+ phosphorus supercycle, NOT 2016. A clean screen correctly would NOT flag DGC in 2016.
**Step2 — does 8L catch them?** 8L value-tilt (ey+cfy+ps)+golden floor → catches CHEAP compounders HPG(PE9)/VCS(PE5,PB<1)/DGC(PE7); MISSES growth-priced MWG(PE20-25,PB5-9) and noisy-NP PNJ (DongA writeoff). Consistent w/ prior bus: gq_score growth-only FAILED wired into rating_8l; value axis saturated → compounder screen must be SEPARATE, not re-wired.
**Step3 — proposed standalone Compounder Screen (all point-in-time ticker_financial, no look-ahead):**
1. Revenue_YoY_P0≥0.20 AND Revenue_YoY_P4≥0.15 (2yr persistence, use REVENUE not NP — NP one-off noise).
2. ROE_Trailing≥0.18 AND ROIC_Trailing≥0.15 AND rising (ROIC to avoid leverage-inflated ROE).
3. Quality-of-growth gate: NPM_P0≥NPM_P4−1.0 AND GPM_P0≥GPM_P4−2.0 (margin stable/expanding — KILLS fake share-buying growth).
4. CF_OA_3Y>0 (3yr operating cash positive — filters cash-burn; 3Y not 1Q because retail WC lumpy).
5. FSCORE≥3 (soft; MWG sat 2-4 asset-light).
6. Valuation = SOFT not hard-cheap: PEG<1.5 OR PE<PE_MA1Y. Deliberate departure from 8L hard value tilt → lets MWG-type through.
7. Size tilt (soft, not gate): prefer small/mid mcap percentile for runway (HPG already ~34T → size is tilt not gate).
**Discriminator quality vs fake = margin direction + CF_OA_3Y>0 + ROIC level.** Rev↑ & margin↓ & CF_3Y<0 = fake → reject.

## 2026-06-30 · Compounder Screen — built + backtested (Taylor_20260630_042949)
**Script:** `compounder_screen.py` (arg = ROE_Trailing floor; default 0.18, relaxed run = `python3 compounder_screen.py 0.15`). **Outputs:** `data/compounder_screen_monthly.csv`, `data/compounder_screen_verdict.json`.
**Method:** point-in-time monthly rebalance. Universe = liquid quality names (in `ticker_prune` that day, Trading_Value_1M_P50≥1e9, 484 distinct seen). Financials ASOF-joined (DuckDB `ASOF LEFT JOIN ON ticker AND rebal_date>=Release_Date`, staleness≤180d → names that stop reporting drop out). Selection = the 6 Step-3 gates (Rev persistence, ROE/ROIC + rising, no-margin-sacrifice NPM/GPM [units are FRACTIONS: −1.0pp=−0.01, −2.0pp=−0.02], CF_OA_3Y>0, FSCORE≥3, soft-valuation PEG∈(0,1.5) OR PE<PE_MA1Y). Rank qualifiers by z(RevYoY)+z(ROE_TTM)+z(ROIC_TTM), top-15. Equal-weight, T+1 execution (signal at month-end close, trade next session), TC=0.1% on traded weight. **Self-check 0 VND: PASS** (NAV recompute-from-CSV diff 2.7e-5 VND).
**Universe TOO THIN (key caveat):** even relaxed to ROE_Trailing≥0.15, median **4 qualifiers/month**, 89/144 months <5, **28% of months hold ≤2 names, 63% ≤4, only 1% reach the top-15 target**. This is a concentrated micro-portfolio, not a diversified top-15 book.
| window | Compounder net CAGR | Sharpe | MaxDD | Calmar | B&H CAGR | edge |
|---|---|---|---|---|---|---|
| FULL 2014-2026 | 34.3% | 1.08 | **−51.0%** | 0.67 | 10.7% | +23.7pp |
| IS 2014-2019 | 20.5% | 0.81 | −45.0% | 0.46 | 9.0% | +11.5pp |
| OOS 2020-2026 | 50.3% | 1.31 | −46.8% | 1.07 | 12.5% | +37.8pp |
**Robustness (decisive):** headline rides on TWO low-breadth lucky years — 2014 (+87pp on ~2.5 names) and 2020 (+181pp on ~2.1 names). **Excluding 2014+2020: CAGR 34.3%→19.6%, edge vs B&H +8.3pp** (B&H 11.3%). Still 9/13 years beat B&H → signal is REAL, not pure luck, but magnitude is concentration-inflated and MaxDD −51% is WORSE than market −43%.
**Orthogonality:** mean overlap of Compounder picks vs **custom30V basket = 23%** (mostly distinct), vs **8L top-25 = 25.8%** [SỬA 2026-09-27 · cũ 4% = SỐ THEO BUG chiều sort] — **KHÔNG còn “almost fully disjoint”**: 1/4 số pick trùng 8L top-25. Kết luận “trục growth/compounder trực giao với 8L” KHÔNG còn suy được từ con số này.
**VERDICT (conditional):** signal exists + is orthogonal vs custom30V (**vs 8L: chỉ một phần — 25.8% overlap, xem dòng trên**), BUT **NOT deployable as a standalone top-15 book** — strict 6-gate conjunction yields a median of 4 names → high idiosyncratic variance, MaxDD>market, headline CAGR inflated by 2 lucky years. **Recommended use = compounder WATCHLIST / tilt-overlay feed into a diversified book, not a standalone allocation.** To make it a real book you'd have to widen beyond the liquid `ticker_prune` set (capacity hit) or materially loosen the gates (dilutes the "compounder" definition). Same family as gq_score/fair-value: the growth axis is detectable but doesn't cleanly become a tradeable sleeve.

## 2026-06-30 · Retail Compounder Screen — built + backtested (Taylor_20260630_044929)
**Script:** `retail_compounder_screen.py` (arg `invgate` to turn inventory gate ON; default OFF). **Outputs:** `data/retail_compounder_monthly.csv`, `data/retail_compounder_verdict.json`. Design = `mike/agents/Taylor/retail_valuation_framework.md` (job …044001). DISTINCT from industrial `compounder_screen.py`: P/S-primary (not P/E), two archetypes.
**Universe = retail ICB only:** `ICB_Code IN (5379 general-retail [MWG/FRT/DGW/PET/PSD/PET], 3767 jewelry [PNJ])` ∩ `ticker_prune`. Only **9 names ever seen** (DGW,FRT,LIX,MWG,NET,PET,PNJ,PSD,SBV). Genuinely THIN: **median 1 qualifier/month, max 4, 69/79 months hold <3 names.** "Top-10" is non-binding — always take every qualifier.
**Gates (point-in-time ASOF, staleness≤180d):** PS∈(0,1.5); growth EITHER (A) RevYoY_P0≥0.15 AND (RevYoY_P4≥0.10 OR NaN) [volume/MWG] OR (B) GPM_P0−GPM_P4≥0.02 [margin/PNJ]; inventory InvTurn_P0≥0.85·InvTurn_P4 [ABLATED — see below]; CF_OA_5Y>0 (fallback CF_OA_3Y); ROIC5Y≥0.12 OR ROE5Y≥0.15. NaN policy: young-IPO RevYoY_P4/InvTurn_P4 NaN → "can't eval → pass". **Self-check 0 VND: PASS** (NAV recompute diff 1e-6 VND). Liquidity: relied on `ticker_prune` membership (1e8 floor only) NOT the 1e9 industrial floor — retail compounders are sub-1B ADV at entry (KB illiquidity-premium); median selected-name ADV 45B, 6% of picks sub-1B.
| window | Retail net CAGR | Sharpe | MaxDD | Calmar | B&H CAGR | edge |
|---|---|---|---|---|---|---|
| FULL 2014-2026 | 26.99% | 0.77 | **−52.0%** | 0.52 | 10.34% | +16.6pp |
| IS 2014-2019 | 33.05% | 0.89 | −23.0% | 1.44 | −2.28% | +35.3pp |
| OOS 2020-2026 | 22.53% | 0.69 | **−42.5%** | 0.53 | 21.13% | **+1.40pp (Sharpe −0.18)** |
**Verify known names:** MWG ✓ appears 2015-05..2015-12 (volume archetype). FRT-2018 ✓ correctly EXCLUDED (CF_OA_5Y=−4.2e11 <0, the Long Châu burn). **PNJ ✗ NOT reproducible** — structural, not a bug: (1) PNJ was OUTSIDE `ticker_prune` in 2014/2015 (10/25 rows only; entered curated universe 2016+); (2) PNJ CF_OA_5Y went NEGATIVE in 2015 (−2.65e10) → fails the SAME cash gate that (correctly) kills FRT-2018. **The margin-turnaround archetype (PNJ) is indistinguishable from a value-trap (FRT) on point-in-time cash flow → not isolable without look-ahead.** The screen captures the volume archetype only.
**Inventory-gate ablation:** rigid InvTurn_P0≥0.85·InvTurn_P4 on noisy quarterly data DELAYS MWG from 2015→2016 (MWG InvTurn swings 1.3↔7.5 q/q, cumulative-vs-single-quarter reporting artifact). Headline keeps gate OFF; framework intent was sector-relative trajectory judgement, not a hard quarterly ratio.
**Orthogonality:** vs **8L top-25 = 21.1%** [SỬA 2026-09-27 · cũ 0.0% = SỐ THEO BUG chiều sort] — **KHÔNG “fully disjoint”**, vs industrial Compounder top-15 = 7.5%, vs custom30V = 32.7%. Genuinely new axis.
**VERDICT:** Same family as industrial compounder / gq_score / fair-value. Signal is REAL nhưng **KHÔNG trực giao hoàn toàn với 8L** (21.1% overlap — xem dòng trên), **but NOT a standalone book**: 1–2 names/month, single-name-moonshot dependent (MWG 2015-16, retail 2021 +119%), MaxDD −52% > market, and **OOS edge is marginal (+1.4pp return but WORSE Sharpe −0.18 and DD)** — the spectacular IS (+35pp) is MWG-driven and does not persist. Captures only the volume archetype (MWG-type); the margin-turnaround archetype (PNJ-type) is structurally uncapturable. **Recommended use = retail-compounder WATCHLIST / tilt-overlay, NOT a standalone allocation** — matches the framework's pre-registered "thin → tilt not book" prediction.

## Banking Compounder Screen — Taylor_20260630_051434 (2026-06-30)
- **Script**: `bank_compounder_screen.py` → `data/bank_compounder_{monthly.csv,verdict.json}`. Framework: `mike/agents/Taylor/banking_valuation_framework.md`.
- **Method**: ICB_Code=8355 banks, ticker_prune, TV_1M_P50≥1e9; ASOF point-in-time financials (staleness≤120d); Gordon justified-P/B `(ROE5Y−0.05)/0.08` (COE=0.13,g=0.05); gates ROE_Min3Y≥0.08, ROE5Y≥0.12, (NP_P0/NP_P4≥1.10 OR Rev_YoY≥0.12), PB<justified & PB<2.0; rank z(cheap_margin)+z(ROE5Y)+z(NPgro); top-10 monthly EW T+1 TC0.1%. AUDIT_END 2026-06-26.
- **Result (net)**: FULL 2015-2026 CAGR **31.93%** / Sharpe 1.06 / MaxDD **−44.5%** vs B&H 13.23% (**+18.7pp**). IS2014-19 36.24% (+19.0pp). **OOS2020-26 30.04% (+18.6pp, broad: 2020+70/2021+60/2023+20/2024+19)**. Self-check diff 6e-6 VND PASS.
- **Verify**: MBB caught 2016-17 (12mo) ✓; VCB correctly ABSENT (PB2.54≫Gordon0.61, premium/forward-ROE play, uncapturable w/o look-ahead) ✓; weak tail BVB/KLB/NVB excluded ✓.
- **Orthogonality**: vs 8L top-25 **64.1%** [SỬA 2026-09-27 · cũ 5% = SỐ THEO BUG chiều sort] — **TRÙNG 2/3 với 8L top-25, KHÔNG trực giao**; vs retail/industrial 0% (disjoint ICB); **vs custom30V 74%** (custom30V already holds 10-13 banks since 2018 → redundant).
- **Verdict**: REAL + holds OOS (strongest of 3 sector compounders), BUT high-beta (DD−44%), return concentrated in 2 bank-bull episodes (2017+2020-21 = 79% of cum), early era 1.1-name book (single MBB bet), 74% already in custom30V → **watchlist/tilt + Gordon valuation lens, NOT a standalone leveraged book**.

## RE Compounder Screens (dual) — Taylor_20260630_053151 (2026-06-30)
- **Scripts**: `re_compounder_screen.py` → `data/re_compounder_{resid_monthly.csv, indust_monthly.csv, verdict.json}`. Framework: `mike/agents/Taylor/re_valuation_framework.md`.
- **Why 2 screens**: ICB 8633 holds 2 different businesses. **A Residential developers** (cyclical, handover-lumpy revenue → Revenue_YoY useless, ROIC land-bank-distorted, CF_OA structurally neg) → value=P/B(NAV proxy), survival=Debt_Eq+IntCov, quality=ROE5Y, margin=GPM_traj. **B Industrial parks** (REIT-like, illiquid; Debt_Eq/IntCov MISLEADING = deferred prepaid-lease booked as liability) → value=P/B+DY, quality=ROIC5Y, FLAG ADV<10B. Explicit IP list (no BQ sub-split): KBC,IDC,SZC,BCM,SIP,NTC,LHG,D2D,TIP,IDV,SZL,SNZ.
- **Method**: point-in-time ASOF financials (staleness≤120d), monthly EW, T+1, TC0.1%. Screen A: PB∈(0,1.5) & Debt_Eq<2.0 & IntCov>1.5 & NP_P0>0 & GPM≥0.15; rank z(−PB)+z(ROE5Y)+z(GPM_traj)+z(IntCov_cap), top-10. Screen B: PB∈(0,1.5) & DY>0.04 & ROIC5Y>0.08; rank z(DY)+z(ROIC5Y)+z(−PB), take-all. **Self-check 0 VND: resid diff 1e-6, indust diff 0 → PASS both.** AUDIT_END 2026-04-29.
- **Deviation from dispatch draft (justified by backlook)**: dropped "Debt_Eq_P0<Debt_Eq_P4 YoY-deleveraging" + "CF_OA_P0>0" hard gates — at the trough leverage is at YoY PEAK and CF_OA structurally negative (cash into projects); both gates would exclude the best entries (VHM-2023, NLG-2022). Absolute Debt_Eq<2.0 + IntCov>1.5 + NP_P0>0 still cleanly excludes NVL/PDR.
| screen | window | net CAGR | Sharpe | MaxDD | B&H | edge |
|---|---|---|---|---|---|---|
| A resid | FULL 14-26 | 10.41% | 0.43 | **−61.8%** | 14.57% | **−4.17pp** |
| A resid | OOS 20-26 | 13.00% | 0.50 | −61.8% | 11.45% | +1.55pp (Sharpe −0.10) |
| B indust | FULL (29mo) | 39.58% | 0.78 | −25.6% | 46.00% | −6.42pp |
| B indust | OOS 20-26 | 19.84% | 0.69 | −22.1% | 29.63% | −9.79pp |
- **VERIFY (flawless risk discipline)**: VHM 2022Q4-23 ✓ caught, NLG 2022-23 ✓, TCH 2022-23 ✓; **NVL leverage-trap EXCLUDED ✓** (PB0.62 cheap BUT Debt_Eq4.7/IntCov−0.39), **PDR-2022 EXCLUDED ✓** (IntCov−0.97). NTC-2017 ABSENT-by-design (PB2.5-3.7≫1.5; premium DY+ROE+land-revaluation re-rating, uncapturable w/o look-ahead — parallel banking-VCB/retail-PNJ).
- **Capacity (Screen B)**: median selected ADV **1.7B/day**, 31 pick-months sub-10B, median 1 name/month → un-investable as a book (NTC-type: 10B buy = weeks).
- **Orthogonality (resid A)**: vs custom30V 15.2%, vs 8L top-25 **0.5%** [SỬA 2026-09-27 · cũ 7.9% = SỐ THEO BUG chiều sort] (vẫn trực giao, thậm chí hơn), vs indust B 0% (disjoint).
- **VERDICT**: cleanest NEGATIVE of the 4 sector screens. Residential risk-discipline is REAL+valuable as a **GATE/lens** (separates cheap-quality from leverage traps) but the SECTOR DOESN'T COMPOUND — underperforms B&H −4.2pp full with −61.8% DD because a monthly value screen holds distress straight through 2022 (−48%); marginal OOS edge = pure 2020-21 recovery-beta. RE alpha needs regime TIMING (DT5G), absent from value screen. Industrial = REIT yield-watchlist only. **Deploy = valuation/risk LENS for sizing RE inside V2.4 (P/B-NAV proxy + leverage-trap exclusion), NOT a standalone book.**

## Logistics/Port/Shipping Compounder Screens (dual) — Taylor_20260630_054646 (2026-06-30)
- **Scripts**: `logistics_port_screen.py` → `data/logistics_{port_monthly.csv, ship_monthly.csv}`, `data/logistics_port_verdict.json`. Framework: `mike/agents/Taylor/logistics_port_valuation_framework.md`. AUDIT_END 2026-04-29.
- **Why 2 screens**: maritime/transport = THREE economics under 2 ICB codes. **A Ports/infra** (ICB 2777: GMD,VSC,HAH,ACV,DVP,PHP,SGP,DXP,NCT,SGN... 16 names; concession moat, D&A-heavy → value EV/EBITDA not P/E). **B Shipping** (ICB 2773: PVT,VOS,VIP,VTO,GSP... 7 names; deep cyclical, no moat → trough buy P/B<0.9). GMD = hybrid (kept in Port by ICB).
- **Backlook-driven gate corrections (key)**: (1) **ROIC5Y≥8% kills GMD always** (Gemalink capex suppresses 5yr-avg ROIC to 1.5-7.7% the whole decade) → relaxed to **≥5%**, read ROIC_Trailing as real moat. (2) **IntCov NaN = net-cash = the BEST ports (DVP/VSC)** → NaN must PASS. (3) **DY>4% hard gate wrong for VN** (GMD/PHP/HAH pay 0%, reinvest/state-owned) → **FCF>0 OR DY>4%**.
- **Method**: point-in-time ASOF financials (staleness≤120d), monthly EW, T+1, TC0.1%, **empty pick-months hold CASH** (calendar preserved — correct for wait-for-trough cyclical). Self-check 0 VND: **port diff 0.0, ship diff 5e-6 → PASS both.**
- **Screen A — Ports** gates: EVEB∈(0,10) & ROIC5Y≥0.05 & CF_OA_3Y>0 & (FCF>0 OR DY>0.04) & (IntCov>2 OR NaN) & Revenue_YoY≥−0.10; rank z(−EVEB)+z(ROIC_TTM)+z(FCF_yield), top-10.
- **Screen B — Shipping** gates: PB∈(0,0.9) & CF_OA_P0>0 & Debt_Eq_P0<2.0 & NP_P0>NP_P4; rank z(−PB)+z(CF_OA)+z(NP_turn), take-all. **DEPLOY FLAG: high-beta → only size in DT5G NEUTRAL/BULL.**

| screen | window | net CAGR | Sharpe | MaxDD | B&H | edge |
|---|---|---|---|---|---|---|
| A port | FULL 14-26 | 7.17% | 0.41 | **−58.9%** | 10.23% | **−3.06pp** |
| A port | IS 14-19 | −2.01% | −0.05 | −38.7% | 8.96% | −10.97pp |
| A port | OOS 20-26 | 16.66% | 0.67 | −58.9% | 11.45% | +5.20pp (Sharpe +0.07) |
| B ship | FULL 14-26 | 12.46% | 0.60 | **−31.1%** | 10.23% | +2.22pp (Sharpe +0.00) |
| B ship | IS 14-19 | 4.33% | 0.31 | −26.1% | 8.96% | −4.63pp |
| B ship | OOS 20-26 | 20.74% | 0.82 | **−28.9%** | 11.45% | **+9.28pp (Sharpe +0.22)** |

- **VERIFY**: VSC 2019-21 ✓ caught (33mo, quality port), DVP 2020-21 ✓ (NaN-IntCov net-cash passed), PHP 2021 ✓, PVT-2020 trough ✓, **VOS leverage-trap EXCLUDED 2014-2021 ✓** (cheapest P/B 0.25 but DebtEq5.7/CF_OA<0/NP-loss), VOS-recovered caught 2023-24 ✓ (de-levered DebtEq0.75). **GMD NOT caught (2014 AND 2020+)** — structural, not a bug: the hybrid never simultaneously satisfies cheap-EVEB(<10) AND ROIC5Y≥5% — cheap window = pre-Gemalink-ramp low ROIC, earned-ROIC window = EVEB 15-16 expensive. Uncapturable by point-in-time value+quality conjunction w/o concession foresight (parallel banking-VCB / retail-PNJ / RE-NTC premium re-rate misses).
- **Capacity**: PORT median selected ADV 2.4B/day, SHIP 4.8B — thin (port pure-plays sub-2B), micro-portfolio (PORT median 2 names/mo, 45/148 cash; SHIP median 1 name/mo, 53/148 cash). Never reaches top-10 target.
- **Orthogonality**: PORT vs 8L top-25 **37.1%** [SỬA 2026-09-27 · cũ 0.0% = SỐ THEO BUG chiều sort], vs custom30V 12.9%; SHIP vs 8L **2.3%** [SỬA 2026-09-27 · cũ 1.7% = SỐ THEO BUG chiều sort], vs custom30V 25.7% → **chỉ SHIP còn trực giao; PORT trùng 8L 37%**.
- **VERDICT**: same family as the other 4 sector screens. **Screen A (Ports) = the weakest of all 5** — NEGATIVE full-period (−3.06pp) with −58.9% DD, OOS edge is pure 2020-21 recovery beta, and it MISSES the marquee compounder (GMD). EVEB+ROIC value screen on ports doesn't compound. **Screen B (Shipping) = the more valuable artifact** — REAL OOS edge (+9.28pp, +0.22 Sharpe) with DRAWDOWN BETTER than market (−31% vs −43%) and flawless leverage-trap avoidance (VOS), but thin (1-name median), IS-negative, return rides 2022+2024 freight booms (matches the cyclical-timing flag). **Deploy = valuation/risk LENS, NOT standalone book**: for Ports use EVEB+ROIC_Trailing+net-cash as a quality lens (note GMD needs separate hybrid judgement); for Shipping the P/B<0.9 + Debt_Eq<2.0 + CF_OA>0 trough-buy rule is a clean trap-avoidance + cyclical-entry lens to size maritime inside V2.4 in DT5G NEUTRAL/BULL only.

## Telecom valuation lens (Taylor_20260630_060226) — 2026-06-30
- **Scope:** VN listed telecom — structurally thin. Pure-telecom (FOX/VGI) entered liquid `ticker_prune` only 2026-06 → un-backtestable as a quality-universe book. Lens runs on full `tav2_bq.ticker` (UPCOM tail).
- **Universe (ICB):** 6535 FOX (FPT Telecom, the genuine quality compounder)+TTN(micro); 6575 VGI (Viettel Global, turnaround); 2357 CTR (Viettel Construction, tower-co). FPT/CMG/ELC = IT/tech (95xx), not pure telecom.
- **Primary metric:** EV/EBITDA (`EVEB`) vs global mature-telecom 4-8x. Secondary: FCF=CF_OA_P0+CF_Invest_P0, NPM trajectory, ROIC5Y moat, Debt_Eq+IntCov.
- **Backlook (fwd-12M, full ticker):** EVEB<8 + NPM/ROIC-confirm entry → FOX +44 to +155%, CTR +75 to +141%; expensive (EVEB>9) → flat/negative. Cheap-EVEB alone insufficient (FOX 2017-18 EVEB~6 went flat until margin expansion started 2019).
- **Screen (`telecom_screen.py`, 100 monthly snapshots):** FLAGGED n=10 → +142.7% avg fwd-12M, 100% winrate; UNFLAGGED n=90 → +34.2%, 64%; spread +108.5pp. Output `data/telecom_screen_entries.csv`.
- **Verdict:** REAL & strong valuation lens (cleanest single-metric entry of any sector), but n=10 thin + structural illiquidity → WATCHLIST/lens, NOT standalone book. Sector just became investable (liquidity matured 2026-06). FOX entry discipline = EVEB<8 w/ NPM/ROIC rising (currently ~12-13, not cheap → wait). VGI = momentum book not value. Orthogonal to 8L (no EV/EBITDA term) + custom30V (no name overlap). No NAV sim (no tradeable history) → §3 fwd-return table is the auditable artifact. AUDIT_END 2026-06-29.

## Fertilizer/Chemicals/Rubber triple screen — Taylor_20260630_064517 (2026-06-30)
- **Script**: `fertchem_rubber_screen.py` → `data/fertchem_{fert,chem,rubber}_monthly.csv`, `data/fertchem_rubber_verdict.json`. Framework: `mike/agents/Taylor/fertchem_rubber_valuation_framework.md`. AUDIT_END 2026-04-29.
- **Why 3 screens**: ICB doesn't split the economics — **1357** lumps fertilizer+chemicals, **1353** lumps rubber+plastics → hand-curated sub-universes. A=Fertilizer (commodity, gas-policy urea), B=Specialty chem (DGC phosphorus), C=Rubber land-bank (hidden-asset).
- **Method**: point-in-time ASOF financials (staleness≤120d), monthly EW, T+1, TC0.1%, hold CASH when no qualifier. **Self-check 0 VND: fert 2e-6, chem 1e-6, rubber 0.0 → PASS all 3.**
- **Screen A — Fertilizer** EVEB∈(0,6)&CF_OA_3Y>0&GPM_P0>GPM_P4&Debt_Eq<1.5; rank z(−EVEB)+z(DY)+z(GPM) top-10. Universe 10 (DPM/DCM big-liquid). ADV 29.2B.
- **Screen B — Specialty chem** EVEB∈(0,8)&ROIC5Y≥0.10&Rev_YoY>0.20&CF_OA>0; rank z(−EVEB)+z(ROIC)+z(RevYoY) take-all. ADV 4.3B. **Note: literal ROIC5Y>12% drops DGC 2019-2020 golden window (ROIC was 10.8-11.5%) → 15 of 29 DGC entry-months; used ≥10%.**
- **Screen C — Rubber land-bank** PB∈(0,0.8)&Debt_Eq<0.5&CF_OA>0; rank z(−PB)+z(DY)+z(−Debt_Eq) take-all. DY>4% as SOFT score (annual/lumpy → hard gate kills 22/54 rows). ADV 1.4B micro. ROIC5Y unusable for rubber (corrupt: PHR 515%/DPR 290%).

| screen | window | net CAGR | Sharpe | MaxDD | B&H | edge |
|---|---|---|---|---|---|---|
| A fert | FULL 14-26 | 10.46% | 0.48 | −43.8% | 10.23% | **+0.22pp** (all edge=2021) |
| A fert | IS 14-19 | −0.53% | 0.07 | −26.2% | 8.96% | −9.49pp |
| A fert | OOS 20-26 | 21.98% | 0.74 | −43.8% | 11.45% | +10.53pp (entirely 2021 +204%/yr urea supercycle) |
| B chem | FULL 14-26 | −1.10% | 0.06 | −50.6% | 10.23% | **−11.34pp (NEGATIVE)** |
| B chem | OOS 20-26 | 5.67% | 0.32 | −50.6% | 11.45% | −5.78pp |
| C rubber | FULL 14-26 | 5.63% | 0.47 | **−12.5%** | 10.23% | −4.60pp (Calmar 0.45 > 0.24) |
| C rubber | OOS 20-26 | 4.48% | 0.47 | **−0.1%** | 11.45% | −6.97pp (waited/held cash) |

- **VERIFY**: DGC 2019-2020 **CAUGHT** (15mo) ✓; DGC supercycle 2021-22 only LATE (2022Q3+ — Rev_YoY base-effect ejects it during the actual spike → screen misses own thesis). DPM/DCM 2019-20 troughs CAUGHT ✓. **PHR land-bank NOT caught** (PB re-rated 0.66→2.45 before <0.8 window opened in prune era — land-as-alpha uncapturable, parallel GMD/PNJ/VCB). DPR held 36mo (persistent cheap name).
- **Orthogonality (custom30V | 8L top-25)**: FERT 47%|**33.1%** [SỬA 2026-09-27 · cũ 8% = SỐ THEO BUG chiều sort] (already in c30V parking), CHEM 5%|**25.6%** [SỬA 2026-09-27 · cũ 0% = SỐ THEO BUG chiều sort], RUBB 13%|**6.7%** [SỬA 2026-09-27 · cũ 0% = SỐ THEO BUG chiều sort].
- **VERDICT**: lens not book (same family as prior 6 sectors). **A Fertilizer = cyclical-timing lens** — cheapness predictable, ALL return = one un-forecastable global catalyst (2021 urea), IS-neg, −44% DD, 47% already held → EVEB<6+high-DY = cheap-and-waiting tell, cycle-gate the size. **B Specialty chem = documented capture FAILURE** — caught DGC's pre-entry but net-negative; Rev_YoY gate mistimes + base-effect drops DGC in the actual supercycle → **DGC phosphorus alpha NOT reliably capturable from financials**; watchlist only. **C Rubber land-bank = DEFENSIVE value floor, not land-alpha** — lags B&H (−4.6pp) but DD −12.5% vs −43% market, Calmar 0.45>0.24 (DPR); the land-conversion alpha (PHR re-rate) uncapturable (priced before PB<0.8). Land-as-downside-floor = real; deploy as defensive deep-value lens inside V2.4.

## Steel + Building Materials — triple sub-sector screen (sector #8, job Taylor_20260630_065623, 2026-06-30)
- **Script**: `steel_buildmat_screen.py` → `data/steel_{steel,cement,spec}_monthly.csv`, `data/steel_buildmat_verdict.json`. Framework: `mike/agents/Taylor/steel_buildmat_valuation_framework.md`. AUDIT_END 2026-04-29.
- **Why 3 screens**: ICB lumps steel+cement+pipes; distinct economics → hand-curated. A=Steel cyclical (HPG/HSG/NKG/SMC/TLH/POM), B=Cement value (HT1/BCC), C=Specialty/pipe compounder (NTP/BMP/VCS).
- **Method**: point-in-time ASOF financials (≤120d stale), monthly EW, T+1, TC0.1%, hold CASH when no qualifier. **Self-check 0 VND: steel 0.0, cement 0.0, spec 6e-6 → PASS all 3.**
- **Screen A — Steel** EVEB∈(0,6)&PB<1.5&GPM_P0>GPM_P4&**Debt_Eq<2.0&IntCov>1.5**&CF_OA_3Y>0; rank z(−EVEB)+z(−PB)+z(GPM). ADV 144B (liquid).
- **Screen B — Cement** EVEB∈(0,6)&CF_OA_P0>0&Debt_Eq<1.5; rank z(−EVEB)+z(CF_OA). Only 2 liquid names, ADV 4.6B. **DY uncapturable in BQ (17/251 rows) → classic cement-yield screen unbuildable, pivoted to EVEB+cash.**
- **Screen C — Specialty/pipe** ROIC5Y>0.12&ROE5Y>0.15&PE<PE_MA1Y&CF_OA_3Y>0&Debt_Eq<0.5; rank z(−PE)+z(ROIC)+z(DY). 3 names, ADV 7B.

| screen | window | net CAGR | Sharpe | MaxDD | B&H | edge |
|---|---|---|---|---|---|---|
| A steel | FULL 14-26 | 10.07% | 0.44 | −53.1% | 10.23% | **−0.17pp** |
| A steel | IS 14-19 | −2.58% | −0.24 | −20.5% | 8.96% | −11.54pp |
| A steel | OOS 20-26 | 23.56% | 0.67 | −51.1% | 11.45% | +12.11pp (**entirely 2020 +180%/yr = one HSG COVID-bottom bet**) |
| B cement | FULL 14-26 | 4.17% | 0.29 | **−60.9%** | 10.23% | −6.07pp (worse DD than market) |
| B cement | OOS 20-26 | 10.63% | 0.48 | −60.9% | 11.45% | −0.82pp |
| C spec | FULL 14-26 | 10.04% | 0.47 | −46.8% | 10.23% | −0.20pp |
| C spec | IS 14-19 | 15.95% | 0.76 | −24.8% | 8.96% | **+6.99pp** |
| C spec | OOS 20-26 | 4.71% | 0.29 | −46.8% | 11.45% | **−6.74pp (NO OOS edge)** |

- **KEY FINDING — HPG structurally uncatchable by ANY value-trough steel screen**: HPG's cheap-PB windows always coincide with a disqualifier — negative IntCov in the 2013–14 capex era (IC −6.6), falling margins in 2019 (GPM_P0<GPM_P4), and never PB<1.5 post-2020 (quality floor ~1.0 only at the 2022 crash, where IntCov collapses to −0.6). Sensitivity EVEB<6/<8/<10 → **HPG = 0 months in all three**. The screen instead loads HSG/NKG (20+7 months), the leverage traps it was meant to avoid — they slip the gate when their leverage cyclically heals (HSG 2020 COVID bottom; HSG/NKG 2022 at the steel TOP, then −22.6% in 2022). HPG's return came from quality re-rating, not cheapness → not a value signal at all.
- **Leverage gate audit**: of 58 EVEB/PB/margin-passing steel rows, Debt_Eq<2&IntCov>1.5 keeps 34, rejects 24 (11 are HSG/NKG). The gate works as a VETO but cannot manufacture an HPG entry.
- **VERIFY**: HPG **MISSED** (0mo, structural); HSG leaked 20mo / NKG 7mo (cyclic leverage-heal at wrong times); BMP caught 72mo ✓, VCS 36mo ✓ (textbook compounders); **NTP documented-MISS** (ROIC5Y~10% + ~1.0× debt → fails both ROIC and clean-BS gates: 0/112 clean-BS rows); HT1 cement caught 38mo.
- **Orthogonality (custom30V | 8L top-25)**: STEEL 53%|**0.0%** [SỬA 2026-09-27 · cũ 20% = SỐ THEO BUG chiều sort] (high beta, already in c30V parking), CEMENT 10%|**0.0%** [SỬA 2026-09-27 · cũ 5% = SỐ THEO BUG chiều sort], SPEC 10%|**73.2%** [SỬA 2026-09-27 · cũ 0% = SỐ THEO BUG chiều sort] (**SPEC KHÔNG trực giao — trùng 8L 73%**).
- **VERDICT — weakest sector triple so far; all lens-not-book, steel screen actively FAILS**: **A Steel = capture FAILURE** — cannot own HPG (the only name worth owning), loads HSG/NKG leverage traps; full edge ≈0, the OOS +12pp is one un-repeatable 2020 HSG bounce; high beta. Only durable export = the **leverage VETO (Debt_Eq<2 & IntCov>1.5)** as a risk rule, NOT a stock picker. **B Cement = not investable** — 2 names, ADV 4.6B, DD −61% worse than market, DY uncapturable. **C Specialty/pipe = real IS compounder edge (+7pp) but NO OOS edge (−6.7pp), 3 names** — BMP/VCS are genuine high-ROIC clean-BS compounders (watchlist), but the signal is IS-driven (2015 BMP +66%) and de-rated OOS (2021/2025 negative). Watchlist/lens, not a sleeve.

---
## ENERGY / UTILITIES — triple screen (job Taylor_20260630_070640, 2026-06-30)
Script `energy_screen.py`. Outputs `data/energy_{util,oilsvc,renew}_monthly.csv`, `data/energy_verdict.json`. Framework `mike/agents/Taylor/energy_valuation_framework.md`. AUDIT_END 2026-04-29. Self-check 0 VND PASS (util/oilsvc/renew). Point-in-time monthly EW, ADV≥1B prune, ASOF financials ≤120d, net 0.1% TC.
- **Screen A — Mature utility** (VSH,SJD,NT2,PPC,REE,POW): EVEB∈(0,8)&**FCF>0**&CF_OA_3Y>0&Debt_Eq<2.0&IntCov>2.0; rank z(−EVEB)+z(FCF)+z(DY bonus). FCF=CF_OA_P0+CF_Invest_P0. ADV 9.3B.
- **Screen B — Oil services trough** (PVD,PVS,PVT): PB∈(0,0.8)&CF_OA_P0>0&Debt_Eq<2.0; rank z(−PB)+z(CF_OA). HIGH BETA (design: hold NEUTRAL/BULL only). ADV 44B.
- **Screen C — Renewables** (GEG,PC1,SBA): EVEB∈(0,10)&IntCov>1.5&Revenue_YoY>0&CF_OA_3Y>0; rank z(−EVEB)+z(DY bonus)+z(IntCov). ADV 14B.

| screen | window | net CAGR | Sharpe | MaxDD | B&H | edge |
|---|---|---|---|---|---|---|
| A util | FULL 14-26 | 4.16% | 0.31 | −43.5% | 10.23% | **−6.07pp** |
| A util | IS 14-19 | −3.23% | −0.18 | −31.7% | 8.96% | −12.19pp |
| A util | OOS 20-26 | 11.68% | 0.61 | −21.5% | 11.45% | +0.22pp (flat) |
| B oilsvc | FULL 14-26 | 11.06% | 0.48 | **−68.1%** | 10.23% | +0.82pp |
| B oilsvc | IS 14-19 | −5.99% | −0.04 | −50.6% | 8.96% | **−14.95pp** |
| B oilsvc | OOS 20-26 | 30.06% | 0.96 | −37.3% | 11.45% | **+18.60pp** (2020+21/2022+47/2025+18 oil rallies) |
| C renew | FULL 14-26 | 2.30% | 0.21 | −44.9% | 10.23% | **−7.94pp** |
| C renew | OOS 20-26 | 8.36% | 0.42 | −24.9% | 11.45% | −3.10pp |

- **DY-UNCAPTURABLE (sector-wide)**: DY only populated in dividend-DECLARATION quarters — UTIL 242/699, OILSVC 42/444 (PVD 0/79), RENEW 37/228. A hard DY>4% gate ejects payers in the 70% of quarters DY isn't recorded → DY used as scoring bonus, never a gate. Generalizes the cement-DY gap to all VN dividend-yield screens.
- **FCF>0 maturity gate (the real alpha)**: FCF=CF_OA_P0+CF_Invest_P0 separates paid-off cash machine from expansion capex. VERIFY perfect on VSH — Thượng-Kon-Tum expansion 2017-19 (FCF<0) REJECTED, post-capex 2022-24 (FCF>0) CAUGHT. Rejects 82/267 EVEB/leverage/IC-passing rows.
- **VERIFY**: SJD 44mo / NT2 63mo / POW 45mo CAUGHT; VSH expansion rejected + post-capex caught ✓; PVD 2016 trough CAUGHT (17mo), PVD 2014 pre-crash ABSENT ✓ (PB1.51), PVD 2020 Q2+ negative-CF rejected (of 182 cheap-PB rows CF_OA gate rejects 59); GEG present 36mo.
- **Orthogonality (custom30V | 8L top-25)**: UTIL 12.5%|**0.0%**, OILSVC 33.8%|**5.0%** [SỬA 2026-09-27 · cũ 31.5% = SỐ THEO BUG chiều sort], RENEW 2.5%|**0.0%**.
- **VERDICT — weakest group alongside steel; all lens-not-book**: **A Mature utility = structural LAGGARD** — cash-machine identification real (SJD/NT2/POW) but VN utilities are defensive, don't compound, FAIL IS (−12pp, 2019 thermal crush −30%), ~flat OOS. Park-cash/income tilt only, no alpha. **B Oil services = two-faced high-beta oil-cycle bet** — disaster IS (−15pp, 2017-19 oil malaise), star OOS (+18.6pp, 2020-26 recovery), **−68% DD un-ownable standalone** → tactical risk-on oil-cycle overlay ONLY (the design caveat); trough discipline mechanically sound. **C Renewables = documented capture FAILURE** — expensive+levered+FCF-negative *while* building FIT assets; windfall is a policy event, not a financial signal. Durable exports = DY-uncapturable rule + FCF>0 maturity gate (reusable across capex-heavy/dividend sectors).

---
## PHARMACEUTICALS — defensive P/E mean-reversion screen (job Taylor_20260630_072007, 2026-06-30)
Script `pharma_screen.py`. Outputs `data/pharma_monthly.csv`, `data/pharma_verdict.json`. Framework `mike/agents/Taylor/pharma_valuation_framework.md`. AUDIT_END 2026-04-29. Self-check 0 VND PASS. Point-in-time monthly EW, ADV≥1B prune, ASOF financials ≤120d, net 0.1% TC, CASH when no qualifier.
- **Universe**: DHG,DMC,IMP,TRA,DBD,MKP (generic + distribution; **no innovative R&D** — VN pharma is defensive recurring-demand, moat = brand-at-dispensing + foreign partner Taisho/Abbott/Daewoong). MKP not in prune; 5 names tradeable.
- **Screen (dispatched)**: PE>0 & PE<PE_MA1Y×0.9 (cheap vs own 1Y mean) & ROIC5Y>0.15 & ROE5Y>0.15 & GPM_P0≥GPM_P4−2pp & CF_OA_3Y>0 & Debt_Eq<0.5. Hold top-8 (=take-all, tiny univ); rank z(−PE/MA)+z(DY bonus)+z(GPM).

| window | net CAGR | Sharpe | MaxDD | B&H | edge |
|---|---|---|---|---|---|
| FULL 14-26 | 6.17% | 0.42 | −23.2% | 10.23% | **−4.06pp** |
| IS 14-19 | 5.94% | 0.42 | −0.1% | 8.96% | **−3.01pp** |
| OOS 20-26 | 6.38% | 0.42 | −16.9% | 11.45% | **−5.07pp** |
| **BASELINE B&H qualifying-names (no PE-timing)** | **15.96%** | **0.63** | **−35.4%** | 10.23% | **+5.73pp** |

- **THE DISPATCHED SCREEN FAILS (IS AND OOS).** Root cause: PE<MA1Y×0.9 fires rarely for defensive names that trade at/above their 1Y mean → **holds only 27/148 months**, in CASH 82% of the time → gives up every bull year (2016 +30%, 2017 +56%, 2025 +44% all missed = 0% sys). Mean-reversion timing is the WRONG tool for a compounder.
- **KEY FINDING — names compound, timing destroys it**: B&H the same qualifying names (DHG/DMC/DBD) full-period = **+15.96% CAGR / +5.73pp edge / DD −35% vs market −43%**. VN defensive pharma IS a genuine buy-and-hold outperformer; the "cheap-relative-to-self" entry filter is value-destructive (parks in cash through the compounding). → pharma is a **BUY-AND-HOLD lens, not a timed screen**.
- **IMP CAPTURE FAILURE (documented)**: of 8 PE-cheap IMP rows the ROE/ROIC>15% floor REJECTS 8 (100%); IMP ROE5Y~0.106, ROIC5Y~0.092 — the ETC-growth champion is structurally sub-15% return (EU-GMP capex + hospital-tender working capital) → un-screenable on a backward quality floor. The single best secular story is the one the quality gate ejects.
- **ROIC5Y artifact**: DMC/TRA show ROIC5Y 1.8–2.7 pre-2017 (scale artifact, tiny equity base; normalise ~0.17–0.20 by 2018). The >0.15 gate passes them anyway (no pick corruption) but ROIC value untrustworthy early — don't read as moat strength.
- **Liquidity decay**: DHG/IMP to 2026, DBD from 2017 (ADV 3.7B), DMC stops 2023-09, TRA stops 2022-07 → tradeable universe collapses to ~2–3 names post-2023. Median selected ADV 2.89B (thin).
- **Orthogonality**: vs custom30V **0.0%** | vs 8L top-25 **69.0%** [SỬA 2026-09-27 · cũ 0.0% = SỐ THEO BUG chiều sort] — **KHÔNG trực giao**: pharma (DHG/DBD/IMP/TRA…) là đúng nhóm chất lượng mà 8L top-25 nắm. Vẫn quá mỏng/kém thanh khoản để thành book, nhưng luận điểm “diversifier vì 8L không bao giờ chạm pharma” SAI.
- **VERIFY**: DHG 15mo, DMC 8mo, DBD 16mo CAUGHT; TRA absent (never both cheap+qualifying in liquid window); IMP 0mo (correctly excluded by floor).
- **VERDICT — weakest-class alongside steel/energy; lens-not-book**: the dispatched mean-reversion screen actively FAILS both IS and OOS. Durable exports: (1) **VN defensive pharma compounds via BUY-AND-HOLD** (+5.7pp, lower DD) — DHG/DBD are watchlist holds, not timed trades; (2) **PE-mean-reversion timing is anti-edge for defensive compounders** (reusable warning); (3) **IMP/ETC-growth capture failure** — backward quality floors eject the best forward story.

---
## F&B (Food & Beverage) — dual screen (job Taylor_20260630_071901, 2026-06-30)
Script `fnb_screen.py`. Outputs `data/fnb_{fmcg,seafood}_monthly.csv`, `data/fnb_verdict.json`. Framework `mike/agents/Taylor/fnb_valuation_framework.md`. AUDIT_END 2026-04-29. Self-check 0 VND PASS (fmcg/seafood). Point-in-time monthly EW, ADV≥1B prune, ASOF financials ≤120d, net 0.1% TC.
- **Screen A — FMCG defensive** (VNM,SAB,MSN,MCH,QNS,KDC): PE>0 & PE<PE_MA1Y & ROE5Y>0.18 & gpm_avg8≥0.22 & gpm_CV<0.25; rank z(−pe_rel)+z(ROE5Y)+z(−gpm_CV)+z(DY bonus). ADV 24.9B.
- **Screen B — Seafood cyclical** (VHC,FMC,MPC,ANV,IDI,CMX): PB∈(0,1.2) & GPM_P0>GPM_P4 & CF_OA_3Y>0 & Debt_Eq<1.5; rank z(−PB)+z(GPM yoy)+z(CF_OA_3Y). ADV 3.6B.

| screen | window | net CAGR | Sharpe | MaxDD | B&H | edge |
|---|---|---|---|---|---|---|
| A fmcg | FULL 14-26 | 14.24% | 0.68 | −46.5% | 10.23% | **+4.01pp** (worse DD than market) |
| A fmcg | IS 14-19 | 19.97% | 0.88 | −33.3% | 8.96% | **+11.01pp** (2015 +43/2016 +34 VNM/MSN re-rating) |
| A fmcg | OOS 20-26 | 9.06% | 0.49 | −30.4% | 11.45% | **−2.39pp (NO OOS edge; 2021 −58pp bull miss)** |
| B seafood | FULL 14-26 | 9.47% | 0.44 | −36.4% | 10.23% | −0.76pp |
| B seafood | IS 14-19 | 0.61% | 0.11 | −12.0% | 8.96% | **−8.35pp** (mostly cash, missed 2016-17 bull) |
| B seafood | OOS 20-26 | 18.59% | 0.61 | −24.0% | 11.45% | **+7.14pp but ENTIRELY 2022 +137pp ASP super-cycle** (Sharpe flat +0.01) |

- **DY-UNCAPTURABLE (FMCG)**: DY only in dividend-declaration quarters — VNM 36/83, MSN 7/67, MCH 15/39, universe 359/754. Hard DY>3% gate ejects payers → DY scoring bonus only. Reconfirms energy/cement gap.
- **GPM-stability moat gate**: gpm_avg8≥22% AND CV<25% = high+stable brand margin. Keeps MCH(CV.05)/SAB(.12)/QNS(.11)/VNM(.18), REJECTS KDC(CV.38, serial restructurer). Of 300 PE-cheap+ROE>18% rows rejects 27 — all KDC.
- **Seafood duty-trap filter**: CF_OA_3Y>0 & Debt<1.5 rejects 90/133 cheap-PB+margin-up rows (ANV/FMC/IDI bad quarters; CMX fully excluded, Debt med3.5). **VHC = 0 trough entries** (PB floor 0.91, never <1.2) → quality structurally un-capturable as trough-buy; its return is compounding not cheapness.
- **VERIFY**: VNM 89mo / MCH 37mo / SAB 77mo CAUGHT; KDC 7mo only (GPM gate) ✓; VHC 0 trough mo (correct); ANV 6mo / MPC 4mo duty-troughs CAUGHT; CMX 0mo (Debt) ✓.
- **Orthogonality (custom30V | 8L top-25)**: FMCG 15.1%|**68.8%** [SỬA 2026-09-27 · cũ 0.0% = SỐ THEO BUG chiều sort], SEAFOOD 10.8%|**0.0%** [SỬA 2026-09-27 · cũ 2.6% = SỐ THEO BUG chiều sort] (**FMCG KHÔNG trực giao — trùng 8L 69%**; SEAFOOD vẫn trực giao, thin).
- **Caveat**: SAB/MCH/QNS only in liquid prune from 2017 → FMCG IS leans on VNM/MSN 2015-16 megacap re-rating that doesn't repeat OOS.
- **VERDICT — weak tier (steel/energy company); both lens-not-book**: **A FMCG = IS-driven, NO OOS edge** — real quality/defensive lens (rejects KDC cleanly) but +11pp IS → −2.4pp OOS, worse-than-market DD, lags bull years; watchlist/risk-off park, not an alpha picker (mirrors retail). **B Seafood = single-event OOS** — fails IS −8pp, +7pp OOS is ENTIRELY the 2022 ASP super-cycle, flat Sharpe, ADV 3.6B; cyclical trough LENS (the duty-trap filter is the reusable export) not a standalone book. Durable exports = DY-uncapturable rule (reconfirmed) + GPM-stability moat gate + seafood duty-cycle value-trap filter + "VHC un-capturable as trough-buy".

## Technology (IT Services) screen+backtest — Taylor_20260630_071941 (2026-06-30)
- **Script:** `tech_screen.py` | **Framework:** `mike/agents/Taylor/tech_valuation_framework.md` | **AUDIT_END** 2026-06-26
- **Outputs:** `data/tech_fpt_lens.csv`, `data/tech_basket_{lit,vn}_monthly.csv`, `data/tech_verdict.json`
- **Structural reality:** VN tech = IT services (Infosys/TCS archetype); liquid+quality universe is essentially ONE name (FPT). CMG ROIC5Y 7.8% & liquid only 2024; ELC/ITD low-quality micro-caps; CTR (ROIC 21-24%) is Viettel tower-co/telecom-infra not software.
- **FPT timing lens (real):** flagged (PE<PE_MA1Y×0.9 + ROIC5Y>12 & ROE5Y>15 & NPM stable) n=26 fwd-12M **+50.6% / 88% win** vs unflagged n=105 +24.5% / 76% → **spread +26.0pp**.
- **Tradeable basket (lens-not-book):** G_LIT (dispatch ROIC>18+RevYoY>12) holds **0 names all 2014-2026** (universe collapse). G_VN (ROIC>12) holds FPT 37/148 mo, Full CAGR 2.82% vs B&H 10.23% = **-7.42pp** (IS -10.1, OOS -4.78). Edge lives in 12M-hold, lost to cash-drag in monthly rebal.
- **Self-check:** lit 0.000000 / vn 0.000001 VND → PASS. Orthogonality G_VN 32.4% vs custom30V | **83.3%** vs 8L top-25 [SỬA 2026-09-27 · cũ 0% = SỐ THEO BUG chiều sort] (**trùng gần như hoàn toàn — FPT là tên 8L top-25 kinh điển**). Median sel ADV 96.9B.
- **Durable exports:** (1) ROIC5Y>18 is Infosys/TCS bar — FPT blended 12-17% (Telecom+education dilution), use >12; (2) FPT RevYoY 2015-18 is FRT/Synnex divestment artifact, never gate on it; (3) cheap-vs-own-PE + quality = real FPT entry-timing lens (2018/2022-23/2025-26 windows); (4) CTR = telecom-infra not software.
- **Verify:** 2018 divestment entry CAUGHT G_VN / MISSED G_LIT; 2022-23 slowdown CAUGHT; 2024 euphoria ABSENT; 2025 cheap re-entry caught. All as predicted.

## Securities / Brokerage (sector #13) — cyclical-recovery screen + DT5G overlay (job Taylor_20260630_073104, 2026-06-30)
Script `securities_screen.py`. Outputs `data/securities_{screen,screen_dt5g,basket}_monthly.csv`, `data/securities_verdict.json`. Framework `mike/agents/Taylor/securities_valuation_framework.md`. AUDIT_END 2026-04-29. Self-check 0 VND PASS (screen 1.9e-5 / dt5g 2.7e-5 / basket 1.7e-5). Point-in-time monthly EW top-8, ADV≥1B prune, ASOF financials ≤120d, net 0.1% TC.
- **Universe (17, ADV-liquid):** SSI,VCI,HCM,VND,MBS,SHS,AGR,BSI,CTS,VIX,FTS,VDS,BVS,APG,TVS,ORS,EVS. Median selected ADV **21.2B — genuinely tradeable** (unlike pharma/tech/telecom). Backtestable across IS/OOS (SSI/HCM/VND/SHS/CTS liquid from 2013).
- **Screen:** PB∈(0,1.8) & ROE_Trailing>0.08 & ROE_Trailing>ROE3Y (inflection) & NP_P0>0 & IntCov_P0>1.5(NULL-tolerant); rank z(−PB)+z(ROE_Trailing)+z(ROE_Trailing−ROE3Y). Qual med 2/mo, cash 40/148 mo. **Beta 1.27 (screen) / 1.60 (basket) — highest-beta sector in the 13-sector sweep.**

| view | window | net CAGR | Sharpe | MaxDD | Calmar | bench | edge |
|---|---|---|---|---|---|---|---|
| screen vs **broker basket** (KEY) | FULL 14-26 | 17.74% | 0.57 | −65.7% | 0.27 | basket 21.83% (DD−60.8) | **−4.10pp, worse Sharpe** |
| screen vs broker basket | IS 14-19 | 6.43% | 0.34 | −47.5% | 0.14 | basket 8.63% | **−2.19pp** |
| screen vs broker basket | OOS 20-26 | 29.55% | 0.72 | −65.7% | 0.45 | basket 35.82% | **−6.27pp** |
| screen vs VNINDEX | FULL 14-26 | 17.74% | 0.57 | −65.7% | 0.27 | VNI 10.23% | +7.50pp but DD −65.7 / Sharpe −0.03 |
| **DT5G-gated** screen vs VNINDEX | FULL 14-26 | **27.74%** | **0.79** | **−31.7%** | **0.88** | VNI 10.23% (DD−43.2) | **+17.50pp, +0.19 Sharpe, HALF the DD** |
| DT5G-gated vs VNINDEX | OOS 20-26 | 44.42% | 0.96 | −31.7% | 1.40 | VNI 11.45% | +32.96pp |

- **STANDALONE CROSS-SECTIONAL SCREEN = FAIL**: loses to simply OWNING ALL BROKERS on CAGR **AND** Sharpe across FULL/IS/OOS. The ROE_Trailing>ROE3Y inflection gate is a LATE confirmation (not a trough-buy): it sits in cash through the basket's **+99.1% 2023** (screen 0.0%), and clips the recovery legs (2017 basket +130.5% vs screen +45.4%; 2020 basket +97.2% vs +40.9%). Ungated screen DD −65.7% is WORSE than the always-invested basket −60.8% — the valuation/cash-timing is mistimed (in cash during recoveries, fully loaded into 2022).
- **THE DURABLE EXPORT — brokerage is the ONE sector where DT5G is a RETURN-ENHANCER, not just insurance.** Gating the screen to cash in DT5G {CRISIS,BEAR} transforms it: Full 17.74→**27.74% CAGR**, Calmar 0.27→**0.88**, DD −65.7→**−31.7%** (better than VNINDEX). Per-year proof it is multi-episode (not single-event): 2018 −38.0%→+9.9%, 2022 −49.3%→−19.0%, while keeping the 2021 super-cycle (+298%→+396% via the late-2020 entry). Mechanism: broker beta ~1.3 and its worst-drawdown quarters (2018, 2022) ARE the market's CRISIS/BEAR states → the de-risk gate halves DD and ADDS ~10pp CAGR. Concretely validates the dispatch's "high-beta → needs DT5G gate."
- **Reusable rules:** (1) **PB-primary, not PE** for brokers (NP too cyclical); (2) **IntCov replaces Debt_Eq** — margin debt is by-design, a HARD IntCov>1.5 gate would drop 241/405 passing rows (116 known-bad + 125 NULL-coverage e.g. FTS) so NULL-tolerant; known-bad-IntCov names = SSI/SHS/VND/VIX/BSI/CTS/MBS/VDS/BVS at over-levered points; (3) **ROE_Trailing>ROE3Y = LATE confirmation not trough-pick** (re-crosses above the still-elevated 3Y base only mid-recovery); (4) **brokerage = highest-beta sector** (β 1.27 screen / 1.60 basket).
- **Caveat:** OOS CAGR leans on the 2021 margin-lending super-cycle (+298%/+396%), a once-a-generation event; but the DT5G edge is NOT single-event (also 2018 + 2022). Orthogonality: custom30V 33.5% | 8L top-25 **4.5%** [SỬA 2026-09-27 · cũ 6.9% = SỐ THEO BUG chiều sort]. Median ADV 21.2B.
- **VERIFY:** VND ROE-recovery 2020-21 CAUGHT (9mo from 2020-10); SHS 2021 CAUGHT (4mo); SSI 2025 recovery CAUGHT (6mo); 2021-H2 euphoria-top entries only 1mo (PB>3 cap works); cash through 2022H2-2023 crash 12mo (NP/ROE gates work).
- **VERDICT — lens-not-book as a screen, BUT a genuine DT5G use-case.** The cross-sectional pick fails (own the sector beats it); the *macro de-risk overlay on a high-beta sector* is the real, deployable finding — and it's the strongest evidence in the sweep that DT5G adds return (not just insurance) precisely where beta is highest.

## 2026-06-30 — Sector #14 AVIATION dual screen (job Taylor_20260630_074607)
- **Scripts:** `aviation_screen.py` | framework `mike/agents/Taylor/aviation_valuation_framework.md` | outputs `data/aviation_infra_monthly.csv`, `data/aviation_airline_monthly.csv`, `data/aviation_verdict.json`. AUDIT_END 2026-04-29. Self-check infra 0.000000 / airline 0.000000 VND → PASS.
- **Universe (prune):** airport/cargo infra = ACV, SCS, NCT, SGN (by NAME — ICB is inconsistent: SCS is tagged 5751 'airline' but is a net-cash cargo terminal); airlines = HVN, VJC. YOUNG sector: ACV/HVN/VJC/SCS listed 2017, only NCT has 2015+ → IS 2014-19 ≈ 2017-19 (~3y); OOS 2020-26 = COVID aviation shock (sector-specific, not a market regime). Economics outweigh the short backtest curve here.
- **Screen A (airport/cargo infra, EVEB<12 + ROIC5Y≥10% + CF_OA_3Y>0 + (FCF>0 OR DY>4%) + IntCov NaN-or>2 + Rev_YoY≥−10%):** FULL CAGR **3.98%** vs B&H 10.23% (**−6.25pp**); IS −8.45pp; OOS −4.07pp. FAILS both windows. Holds median **1 name** (NCT 69mo + SCS 43mo + SGN 15mo; **ACV 0mo** — EVEB never<12 + DY=0 + Long-Thanh capex ⇒ perpetual FCF<0, value screen never buys it). Killed by 1-name idiosyncratic drag (2025 SCS −32.3% = −76.5pp) + early cash-drag. Orthogonality custom30V **0.0%** / 8L top-25 **53.4%** [SỬA 2026-09-27 · cũ 0.0% = SỐ THEO BUG chiều sort] (**KHÔNG phải “un-owned”: SCS/NCT là tên chất lượng 8L top-25**) but doesn't beat market. Median selected ADV **1.6B = microcap-thin**.
- **Screen B (airline trough-buy, PB<1 + CF_OA>0 + IntCov>1 + NP>0):** **STRUCTURALLY EMPTY — 0 qualifiers ever.** HVN excluded (PB=0 = NEGATIVE EQUITY 2021-24, near-bankruptcy value trap); VJC excluded (premium LCC, PB never<1, DY=0). **No VN airline trough-buy exists.**
- **Buy-and-hold reality (2017-10 .. 2026-06, vs VNINDEX 10.21%/DD−45%):** SCS **5.50%**/DD−52% (45% ROIC franchise but listed expensive, de-rated), ACV **1.15%**/DD−63% (best franchise, worst stock — perpetual-expensive + Long-Thanh dilution), NCT **17.53%**/DD−51% (ONLY beater — cheapest cargo gem, microcap-illiquid), VJC 8.83%/DD−57%, HVN 6.02%/**DD−80.6%**. Even holding the gems mostly LAGS the index — sharper negative than pharma (where B&H won).
- **Durable exports:** (1) **airline trough-buy does NOT exist in VN** — empty screen; **HVN = permanent-exclude** (negative equity), VJC never cheap; (2) **screen aviation by NAME not ICB** (SCS misclassified 5751); (3) **ACV = best monopoly franchise but value-uncapturable** (EVEB never<12 + DY0 + Long-Thanh FCF drag → GARP/quality-growth, not value); (4) **DY-uncapturable reconfirmed** (ACV DY=0, cargo DY lumpy); (5) cargo terminals (SCS/NCT/SGN) = real net-cash high-ROIC monopolies but microcap-thin (ADV 1.6B) + 1-name concentration + listed-expensive de-rate → buy-and-hold lens for patient single-name, NOT a timed book.
- **VERDICT — weakest sector group alongside steel/energy.** Both sub-screens fail; even the franchise-quality lens mostly fails to beat the index on a hold basis (only illiquid NCT wins). No investable aviation book.

## custom30V × 7-name Permanent-Exclude — IS/OOS/Full NAV backtest (2026-06-30, Taylor, job Taylor_20260630_102153)
**Q (Mike dispatch):** Re-run custom30V (yieldcombo = rank(1/PE)+rank(1/PCF), top-30, namecap0.10, gate_rating≤3, q2m5, PE>0&PCF>0, ticker_prune pool) with the sector-sweep **Permanent-Exclude list = HVN,VJC,NVL,KDC,VHC,HPG,HSG** applied BEFORE rank. Better/worse/wash vs baseline? Wire?
**Method:** `custom30v_exclude_audit.py` — same `cb.build_pit` machinery for both arms, only the gated pool differs (`BASKET_EXCLUDE`). Pure-selection own-NAV (NO DT5G overlay) → isolates the selection effect; DT5G gate scales both NAVs by the identical exposure path so the delta SIGN is overlay-invariant. Self-check: NAV 1000→26246× baseline, 3111 daily rows both arms. Cache `data/c30v_exclude_cache/`. AUDIT_END 2026-06-15.
**Q1 — how often the exclude names even appear in baseline (48 rebals, 1440 slots):** VJC 0% / NVL 0% (yieldcombo gate+PE/PCF>0 already drops them — never selected); HVN 6.2% (3 rebals); KDC 8.3%; **HSG 27.1%, VHC 45.8%, HPG 56.2%** (the three that actually bind). Total flagged = **69/1440 = 4.8% of all basket slots ever**. So the exclude effectively only acts on HPG/VHC/HSG (+ rare KDC/HVN).
**Metrics (pure-selection NAV, CAGR / Sharpe / MaxDD / Calmar):**
- **FULL 2014→now:** baseline 29.94% / 1.24 / −39.2% / 0.76 → exclude 28.94% / 1.23 / −39.6% / 0.73. **Δ −1.00pp CAGR, −0.01 Sh, −0.4pp DD, −0.03 Cal.**
- **IS 2014-2019:** baseline 22.61% / 1.10 / −32.1% → exclude 20.08% / 1.03 / −33.6%. **Δ −2.52pp CAGR, −0.07 Sh, −1.5pp DD — clear HURT.**
- **OOS 2020→now:** baseline 36.94% / 1.34 / −39.2% → exclude 37.59% / 1.39 / −39.6%. **Δ +0.65pp CAGR, +0.04 Sh, −0.4pp DD — marginal HELP.**
- By-year: OOS "help" is **entirely 2021 (+12.3pp** from dropping steel HPG/HSG in the steel-blowoff-then-crash year); every other OOS year flat-to-negative (2020 −4.5, 2023 −2.1, 2025 −1.3). Single-event, not structural.
**VERDICT — DO NOT WIRE (worse-to-wash, anti-robust signature).** Excluding the 7 names HURTS Full (−1.0pp) and HURTS IS clearly (−2.52pp) while only marginally helping OOS (+0.65pp), and that OOS help is one year (2021). Hurt-IS / help-OOS-via-single-year is the classic overfit/noise signature → reject. **Root cause:** the Permanent-Exclude list is a *sector-sweep value-trap* tool; it's too blunt for the custom30V *parking* basket — VJC/NVL never even pass the yieldcombo gate, and the names it does remove (HPG/VHC, 56%/46% of rebals) are legitimately-selected liquid quality cyclicals that contributed positively IS, NOT the negative-equity traps (HVN PB=0) the list was built to catch. Removing them strips real basket return. **custom30V parking stays as-is (production yieldcombo top-30/cap0.10, no name-exclude overlay).** AUDIT_END 2026-06-15.

## 2026-06-30 — REVIEW: "phương án composite mới (thuần methodological)" (job Taylor_20260630_163930)
Scheduled self-note to review whether to evolve the 8L composite via a *purely methodological* candidate (re-weight/drop axes, coverage-aware aggregation — NO new factors/data). **No automated run today** (these are not on cron; last outputs May/Jun). Ran both candidate scripts fresh on existing panels (`value_panel_2014.csv` Jun-19, `fundamental_rating_all.csv` May-10). PY=wc_venv.
- **(1) composite_v3_sweep.py — the VALUE lens that IS live ("v3 lens" ey+cfy+ps, coverage-aware Σwᵢpᵢ/Σwᵢ, no fillna .5 bias).** v3 beats the v2 shape (0.35·pct(−pb_z)+0.65·pct(1/PE)) on IC: BROAD profit_2M **v2 +0.077 → v3 ~+0.090**; per-route COMPOUNDER +0.103 (v2 +0.084) / CYCLICAL +0.113 (+0.052) / CONSUMER +0.129 (+0.091) / SECURITIES +0.072 (+0.047) / RE +0.045 (+0.020). **Weight plateau FLAT** (12 weight sets all IC 0.089–0.091 = robust, not knife-edge). **By-year COMPOUNDER every year 2014–2026 POSITIVE** (IS+OOS both clean, min 2014 +0.02). ⇒ the live value-lens v3 is RE-VALIDATED robust; nothing to change.
- **(2) fa_ic_composites.py — drop negative-IC axes from a 7-axis LINEAR composite (LEGACY; NOT what rating_8l.py v2 runs).** IS per-axis IC: health **−0.091**, valuation **−0.104** (negative) yet carry 18% combined weight in CUR7. Dropping them:
  | composite | IS_IC | OOS_IC | ALL_IC | OOS decile spread |
  |---|---|---|---|---|
  | CUR7 (current 7ax hand-wt) | +0.1119 | +0.0882 | +0.0946 | +6.53pp |
  | EW5 (drop heal+valu) | +0.1376 | +0.0890 | +0.1018 | **+6.83pp** |
  | CORE4 (qual+stab+cash+shar) | +0.1341 | **+0.0927** | **+0.1037** | +5.89pp |
  | ICW (pos-IC, IS-fit, 5ax) | +0.1397 | +0.0894 | +0.1025 | +6.69pp |
  Robust-signed (CORE4/EW5 beat CUR7 in BOTH IS & OOS on IC) AND simpler — opposite of overfit. BUT OOS magnitude tiny (+0.0045), tradeable **decile spread a WASH** (CORE4 5.89<CUR7 6.53; EW5 6.83 marginal), and this 7-axis linear composite is **NOT in production** (rating_8l.py v2 = 2-axis quality-scorecard × pb_z).
- **GO-LIVE VERDICT: NO — keep production as-is for the 2026-06-30 go-live.** (a) Trading selector = yieldcombo (rating-blind); rating gate = binary ≤3 → a rating-composite tweak barely moves NAV. (b) Registry already ruled **v3-composite-AS-SELECTOR = IS-overfit** (OOS −0.78pp, THREAD b 06-22) — settled. (c) The value-lens v3 is already live and re-confirmed robust → nothing to change. (d) The fa_ic "drop health+valuation" is clean IC hygiene but targets a legacy composite, doesn't widen the tradeable spread, immaterial magnitude. (e) META + go-live-today rule: de-risk, don't add complexity. **Durable export:** IF a linear multi-axis rating ever becomes production, DROP health+valuation (negative IC); equal-weight CORE4 is the robust-simplest form. Optional post-go-live hygiene only — must clear a NAV self-check backtest first; NOT a go-live blocker or enhancer.

---
## Composite (8L axis-2 value_score_v2) as ENTRY SELECTOR — NO GO-LIVE (2026-07-01, Taylor)
**Q:** Does 8L axis-2 composite `value_score_v2` (0.35·pb_z-rel + 0.65·(1/PE sector-neutral) + CFO-3Y confirm ± + track-record bonus + TRAP-gate ROE_Min3Y<0), used as a monthly top-N equal-weight ENTRY SELECTOR, beat the production parking basket custom30V (yieldcombo 1/PE+1/PCF top-30)?
**Cmd:** `python3 composite_selector_backtest.py` (self-contained, reads only `data/value_panel_2014.csv`; composite replicated byte-faithful from `rating_8l.py` L466-611). AUDIT_END 2026-06-18. TC=0.1%/side, equal-weight, monthly rebal, 150 month-end snaps.
**Result (gross panel, same engine both):**
| selector | Full CAGR | OOS CAGR | Sharpe(F) | MaxDD(F) |
|---|---|---|---|---|
| custom30V yieldcombo top20 | 57.05% | 64.76% | 2.24 | -26.2% |
| composite+TRAP top20 | 45.83% | 50.11% | 2.12 | -19.2% |
| custom30V yieldcombo top30 | 50.58% | 61.15% | 2.17 | -24.7% |
| composite+TRAP top30 | 43.50% | 50.33% | 2.19 | -19.8% |
- Head-to-head: composite LOSES every window — top20 Full **−11.22pp** / OOS **−14.65pp**; top30 Full **−7.08pp** / OOS **−10.81pp**.
- By-year (top30): composite beats custom30V only **5/13 yrs**; loses the big-return years hard (2016 −20.8, 2017 −24.0, 2020 −25.7, 2021 −71.5pp). Not an IS artifact — OOS gap is WIDER than IS.
- LIQUID variant (turnover≥1bn, parking-realistic): composite 17.9-18.5% vs custom30V 24.9-26.2% — still loses, worse Sharpe (0.74 vs 1.01) and equal/worse DD.
- NOTE: raw 40-65% panel CAGRs are the known curated-panel/survivorship/no-capacity inflation (auditable live ceiling ~25.7%@50B). The **relative** comparison on identical engine is the valid signal.
**Why it loses:** composite is a quality-cheap DIAGNOSTIC (rating-display) design. Sector-neutralizing 1/PE strips the low-PE-sector tilt that earns return in VN; track-record/proven5y bonuses tilt to priced-in quality (rating_8l.py's own note: highest-track-record names underperform on return). It trades ~7-15pp CAGR for modestly lower DD — wrong tradeoff for a parking sleeve whose job is return on idle cash (DD already managed by DT5G gate + book alloc).
**VERDICT: NO GO-LIVE as entry/parking selector. Keep composite as-is = diagnostic/rating display axis. custom30V remains the parking selector. Production V2.4 unchanged.**

## EXTREME-regime execution gate — backtest validation (Taylor, 2026-07-01, job Taylor_20260701_052919)
Validates the mechanism in `exec_extreme_regime_proposal.md` §3 BEFORE production wire. Data: vnstock VCI 15m intraday (only reaches 2023-10-30 → **2022 crash NOT replayable intraday**), 18 Tier-1 names × 8 market-wide crash episodes (2024-04..2026-03). Scripts: `fetch_intraday_cache.py`, `extreme_replay.py`; raw `data/extreme_replay.csv`; doc `data/extreme_regime_backtest.md`.

**SELL side** — static −3% cap strands same-day (gap-lock) on **22/126 down-sells (17%)** [Rev2: NaN pad-bar filter fixed]. On those:
| n=22 | NORMAL static→carry | EXTREME sell-to-floor |
|---|---|---|
| mean exit | −5.55% | −6.55% (**−1.0pp**) |
| worst-case | **−13.4%** | −6.9% |
| std | 3.8pp | **0.3pp** |
| same-day fill | 0% | 100% |
Split: Apr-2025 multi-day CASCADE **+2.63pp** (avoids next −7% day) vs Mar-2026 1-day DIP **−3.08pp** (locks bottom, misses bounce). Beat NORMAL on 9/22 (41%) but losses bounded, wins avoid the fat left tail.

**BUY-pause** — pausing = **−1.07pp** worse mean entry (skips cheapest day), tail p95 +5.6pp protects vs cascade.

**VERDICT: MECHANISM VALIDATED AS TAIL-INSURANCE, NOT a return-enhancer** — trades ~1pp mean for tail compression (worst −13.4%→−6.9%, std 3.8→0.3pp, fill 0→100%). Same profile as DT5G ("insurance, not return"). Causally can't distinguish cascade vs dip → bounds outcome either way. Net-benefit sign is regime-dependent and NOT cleanly establishable (no 2022 intraday, no order-book, thin dip-dominated sample). **→ Code DEFAULT-OFF per approved design; deliberate activation only; do NOT re-tune to history.**

**Step-2 — quant-skeptic verify: CONFIRMED (medium confidence)** [2026-07-01]. First pass was INCONCLUSIVE on 3 audit defects; Rev2 closed all: (1) VCI NaN 23:45 pad-bar dropped → down-day filter fires, denominator corrected 144(mislabelled)→**126** real <−3%-close sells, strand 17%; (2) buy-pause leg now scripted + persisted `data/extreme_replay_buy.csv` (n=126); (3) tautological self-check replaced by a genuine independent recompute from raw parquet vs CSV — **IDENTITY PASS to 1e-9**. Skeptic re-ran extreme_replay.py: every headline number reproduced exactly. Disclosed weakness (thin 2-episode / 14-of-22-from-one-day sample; carry-to-next-close assumption) honestly stated; finding scoped to mechanism-validity/tail-insurance, not a robust return edge → CONFIRMED. Log `mike/logs/verify_20260701_060116.log`.

**Step-3 — coded DEFAULT-OFF** [2026-07-01]. `config.py`: +`extreme_regime_enabled=False`, `extreme_band=0.03`, `extreme_move_z=3.0`, `extreme_slice_mult=0.25`, `extreme_cooldown_min=15`. `executor.py`: `_extreme_regime()` (2-poll confirm + cooldown; trigger (i) within-band-of-floor [backtest-validated] OR (ii) r15 down-move > z×rvol_20d; fail-safe→False), `_extreme_slice_mult()`, sell-to-floor branch in `_limit_price`, buy-pause + faster cadence in `_place_slices`/`_cancel_stale`. **NORMAL path byte-identical when OFF** (diff = 86 ins / 6 gated-line edits, each ×1.0/False-preserving). Regression self-check `extreme_regime_selfcheck.py`: **14/14 PASS** — OFF byte-identical (sell caps at −3%, buy places normally, mult ×1.0), ON fires (2-poll arm, sell→floor, buy paused + EXTREME_PAUSE journaled, cadence ×0.25).

**Paper-trade gate decision (Taylor): 4 weeks (~20 sessions) flag-ON in PAPER only, NOT calendar-wait for a real episode.** Rationale: feature trips only in rare extreme moves → even 3-month calendar paper likely observes ZERO episodes, so calendar time proves nothing about the extreme path. Binding validation instead = (a) episode-level backtest CONFIRMED [done]; (b) **week-1 synthetic stress-injection** through the live paper wiring (feed a fabricated quote sequence to floor / >3σ r15, assert arm→sell-to-floor→buy-pause→cadence, no real crash needed); (c) **~4 weeks / ~20 paper sessions** with the flag ON to prove **ZERO false-triggers on benign days** + zero NORMAL-path interference under real live-data noise; (d) explicit **user sign-off** before any LIVE enable. Why 4 weeks not 2 / not a quarter: 2 wks (~10 sessions) is thin for a zero-false-trigger claim across varied conditions; a quarter is the fleet norm for RETURN edges (must survive OOS) but this is default-OFF insurance, not return — waiting for a possibly-absent tail event adds no info beyond backtest+injection. **Live remains DEFAULT-OFF; Taylor did NOT enable anywhere.**

**Paper-trading START (Taylor, 2026-07-01, job Taylor_20260701_083148) — USER APPROVED live in-session.** Enabled `extreme_regime_enabled=True` **PAPER-ONLY** via the `main` paper-account `overrides` in `secrets/trading_bot_accounts.json` (same paper-only pattern as `gap_adaptive_enabled`). Verified through the REAL `load_config()`/`load_accounts()` resolution: paper `main`=True, `SpaceX`/live=**False**, `RocketX`/`dnse_main`=False, global `DEFAULTS`=**False** (untouched). Approved params unchanged: band 0.03 / z 3.0 / slice_mult 0.25 / cooldown 15.
- **Week-1 stress-injection: 24/24 PASS** (`mike/agents/Taylor/stress_extreme_regime.py`, drives the genuine `Executor` + real `Quote` objects via a recording FakeBroker, not a re-impl). Proven through the real code path: (1) ARM 2-poll confirm on trigger (i) near-floor limit-down AND (ii) r15<−3σ, cooldown≈15min set; (2) armed SELL → `_place_slices` prices at daily **floor 18600** (sell-to-floor) vs NORMAL stranded at ref×(1−3%)=19400; (3) armed BUY → **EXTREME_PAUSE**, no `place_order`; (4) `_extreme_slice_mult`=0.25 → `_cancel_stale` cancels a 3-min child (2-min thresh armed) that OFF (8-min) keeps. **Negative controls:** NORMAL quote never arms over 10 polls; **LIVE (SpaceX) effective cfg never arms** on the same limit-down stress + slice_mult stays 1.0. No real `SpaceX`/`main` execution logs touched (throwaway labels; verified live files unmodified).
- **Window: start 2026-07-01 → target end ~2026-07-28 (~20 T2–T6 sessions).** Remaining conditions before any LIVE enable (all must hold): (a) **ZERO false-triggers** across ~4 weeks / ~20 benign paper sessions under real live-data noise; (b) **zero NORMAL-path interference**; (c) explicit **user sign-off**. **Live stays DEFAULT-OFF — Taylor did NOT enable anywhere on live.**

## Vol-scaled buy chase-cap (patch#3) — NET entry-quality backtest (Taylor, 2026-07-01, job Taylor_20260701_102950)
User-approved direction (from job Taylor_20260701_102033). Proposal: buy chase ceiling
`cap_pct = clamp(k*rvol_20d, floor=0.015, ceil=0.04)`, k=2.0; `cap = ref*(1+cap_pct)`. Monotone-safe
(floor == current static `max_chase_pct_buy` → only widens, never tightens), fail-safe to static 1.5%
when `rvol_20d` missing/≤0, independent of allocator/selection (touches ONLY `_limit_price` buy branch).
Motivation = go-live failure: static 1.5% cap 0-filled a whole 9-bank basket on a gap-up morning.

**Substrate** `data/intraday_1m` — 16 liquid VN names, 1-min bars 2023-10..2026-04, **4487 gap-up
decisions**. Real fill CEILING sim (matches `executor.py::_limit_price`): `L=ref*(1+cap)`; fill iff
intraday_low≤L; fill_price=`min(open,L)` (pessimistic-consistent for BOTH caps → fair comparison).
`rvol_20d` & forward returns from the same daily-close series. Scripts: `mike/agents/Taylor/chase_cap_backtest.py`
(+ `chase_cap_backtest_raw.csv`), self-check `chase_cap_selfcheck.py`. Self-check ALL PASS (identity 0.0,
monotone, raw-recompute err 0.0).

| metric | static 1.5% | vol-scale | Δ |
|---|---|---|---|
| fill-rate on gap-ups | 97.5% | 99.3% | +1.8pp |
| fill-rate on BINDING subset (open>ref×1.015, 12.1% of gap-ups) | 79.4% | 94.5% | **+15pp** |
| entry-price, both-filled (n=4375) | — | +6.6 bps worse (worse on only 9.8%) | cost |
| NET captured fwd20 / decision (miss=0) | +1.65% | +1.69% | +0.04pp (t=1.26, **NOT sig**) |

- **Value is in the TAIL, not the average.** Trades static MISSES but vol CATCHES: n=82, fwd20 mean
  **+5.90%** / median +3.91% / **win 68%** (real breakout winners). Benefit/cost asymmetry **≈1.67×**
  (48380 vs 28888 bps-days). Correlated broad gap-up mornings replay the go-live 0-fill failure:
  **2025-04-10 static missed 12/12 names, 2026-04-08 10/11, 2025-04-11 6/10** (post-tariff V-bounces).
- **Robust plateau** (not overfit): k/ceil grid NET Δ +0.026..+0.054pp flat across k∈[1.5,3.0]×ceil∈[3,5]%;
  k=2.0/ceil=4% sits mid-plateau. `floor=0.015` pinned to the static cap by construction (monotone-safe).
- **Per-year** Δ consistent positive sign +0.03..+0.05pp (2023/24/25/26).
- **Caveats (disclosed):** 16 LIQUID names only — illiquid tail has thinner books, gap-ups less likely to
  dip back → static misses MORE there, so this is a **LOWER bound** on the benefit (untested). Daily-proxy
  fill (zero size-impact — 50B basket chasing +4% into correlated gap-ups may slip beyond model). ~2.5y,
  tail events rare → thin on the exact tail. Single-name fwd return, no allocator interaction (by design).

**VERDICT: TAIL-INSURANCE / fill-reliability fix, NOT an average return-enhancer** (same class as DT5G +
EXTREME-regime). Average NET ~0 but favorable asymmetry + fixes the real correlated-basket 0-fill go-live
failure at trivial common-case cost (+6.6bps, monotone-safe, fail-safe). Do NOT re-tune to history.

**quant-skeptic verify: CONFIRMED (high confidence)** [2026-07-01, log `mike/logs/verify_20260701_103636.log`].
Re-ran the script from scratch → byte-identical headlines; independently reproduced the k/ceil grid; verified
no look-ahead (cap uses only prior-20d vol, fill uses execution-day intraday low), floor pinned to static
(monotone/fail-safe), correctly classed insurance-not-return. Killer objection = zero size-impact in the fill
model / thin tail / liquid-only — disclosed and mitigated by DEFAULT-OFF + paper-validate + sign-off.

**Coded DEFAULT-OFF** [2026-07-01]. `config.py`: +`chase_cap_vol_scale_enabled=False`, `chase_cap_vol_k=2.0`,
`chase_cap_vol_ceil=0.04`. `executor.py`: `_buy_chase_pct()` helper (static when OFF / rvol absent; else
`clamp(k*rvol_20d, static, ceil)`), used in `_limit_price` buy branch; `_load_gap_ref_data` guard widened to
load `rvol_20d` when the flag is on. **OFF byte-identical** (helper returns static → cap path unchanged).
Regression self-check `chase_cap_selfcheck.py`: **ALL PASS** — shipped default OFF, OFF==static exactly,
ON==clamp(k*rvol,static,ceil) across low/mid/high vol, fail-safe (rvol=0/<0/absent→static), monotone+bounded.

**Paper-trade gate (Taylor recommendation): ~2 weeks / ~10 paper sessions flag-ON in PAPER only** — SHORTER
than EXTREME's 4 weeks because this fires on **ordinary gap-ups** (not a rare tail), so dozens of cap-widening
events accrue per week. Validation target = wiring correctness on live quotes + fail-safe when rvol cache
absent + **zero NORMAL-path interference on non-gap days** + skeptic's rerun (REAL fill vs the `min(open,L)`
daily-proxy, esp. correlated broad gap-ups at target NAV).

**Paper-trade ACTIVATED** [2026-07-01, user-approved via Mike dispatch Taylor_20260701_105729]. Set
`chase_cap_vol_scale_enabled=True` in the `main` paper account `overrides` **only** (k=2.0, ceil=0.04 as
coded). Verified through the REAL `load_config()`/`load_accounts()` resolution: paper(main)=True,
**SpaceX/live=False, global DEFAULT=False**, other paper accounts (ab_cross/ab_dip)=False. Backup of the
accounts file: `secrets/trading_bot_accounts.json.bak.20260701`. **Executor-path stress harness
`mike/agents/Taylor/stress_vol_scale_chase_cap.py`: 15/15 PASS** — drives the genuine
`Executor._buy_chase_pct`/`_limit_price` via a recording FakeBroker + real `Quote` objects (not a re-impl):
(0) wiring proof, (1) WIDEN clamps to ceil / returns k*rvol in-band, (2) MONOTONE never below static,
(3) FAIL-SAFE rvol absent/0/<0→static, (4) paper limit sits at ref×(1+ceil)=20800 > static-cap 20300,
(5) **NEG CONTROL: live(SpaceX) effective cfg ignores rvol → static cap 20300** on the identical high-rvol
quote. No real `main`/`SpaceX` exec logs touched (throwaway plan label). **Start 2026-07-01, target end
~2026-07-14 (~10 paper sessions).** Conditions before any LIVE enable: (a) clean paper run — wiring
correct on live quotes + fail-safe when rvol cache absent, (b) zero NORMAL-path interference on non-gap
days, (c) skeptic rerun REAL fill vs `min(open,L)` proxy on correlated broad gap-ups at target NAV,
(d) explicit user sign-off. **Live stays DEFAULT-OFF.**

_(prior status line, now superseded by the activation above:)_ **Live stays DEFAULT-OFF; Taylor did NOT enable
anywhere.** Paper enable = set `chase_cap_vol_scale_enabled=True` in the `main` paper-account `overrides`
(same paper-only pattern as `gap_adaptive_enabled`/`extreme_regime_enabled`) — awaiting user/Mike OK.

---

## Wyckoff distribution/euphoria warning-layer — AUDIT (observe-only) — REFUTED, dashboard-only
**Job Taylor_20260701_171827 · 2026-07-02 · builder `wyckoff_warning_logger.py` · Huong-2 first step (observe-only).**
NOT wired anywhere (not live, not paper). Pure evidence build per the guardrail Taylor self-set: theory-anchored
thresholds, coarse grid, NO fit-to-history; stop at dashboard if the evidence bar fails.

**Two theory-grounded signals** (all inputs lagged 1 session — causal; universe<100 names → no-warn fail-safe),
backfilled 2014→2026-06 from the local BQ parquet cache (composition-robust ratios only):
- **A · breadth divergence** = VNINDEX within 5% of its 6M high WHILE breadth (% of `ticker_prune` > MA200)
  fell ≥ a_delta pp vs 3M ago (distribution near the high). Grid a_delta ∈ {8,10,12}pp.
- **B · effort-vs-result / volume** = B-dry (index +≥5–8% over 3M but market-wide median `Volume/Volume_1M` ≤1
  on the advance → no demand) OR B-climax (median `Volume/Volume_1M` ≥1.6–2.0 on a 10-session advance → blow-off).

**Ground truth** = DT5G onsets from `vnindex_5state_dt5g_live` 2014+: 15 de-risk onsets (enter BEAR/CRISIS from
≥NEUTRAL) + 2 EX-BULL peaks. (DT5G onset lags the actual VNINDEX price peak by a **median 34 sessions**.)

**Verdict: REFUTED — no predictive edge.** The naive hit-rate is high (ANY-signal 13/15) but is a pure
**duty-cycle artifact** — the combined signal is ON **36.5%** of all days, so over any 60-session pre-onset
window it almost always fires by chance. The decisive test is **base-rate lift** (fire-rate in the pre-event
window ÷ fire-rate in benign periods):

| signal | duty | lift vs DT5G onset | lift vs actual price-peak | leads price-peak | med actionable lead |
|---|---|---|---|---|---|
| A breadth-div | 10.9% | **0.15×** | **0.34×** | 5/15 | 10s |
| B volume | 28.6% | **0.74×** | **0.75×** | 13/15 | **1s** (coincident) |
| A∨B | 36.5% | **0.56×** | **0.62×** | 13/15 | **1s** (coincident) |

Every configuration in the whole grid has **lift < 1.0** — the signals fire *less* before tops than in benign
uptrends, and when they "hit" it is at median lead ~1 session (coincident, not leading). EX-BULL climax = 1/2
(n=2, no basis) and **zero fires** at the 2.0× threshold (fragile).
**Root cause:** near-high + breadth-strength + price-up-3M are conditions of *healthy benign uptrends*; by the
time a real top forms breadth has already broken and the index is off its high, so these "strength" preconditions
are actually rarer pre-top. Classic Wyckoff distribution needs price *structure* (trading ranges, up-thrusts,
springs), which breadth+volume aggregates alone do not expose.

**Decision (guardrail-compliant):** STOP at dashboard level. Do **NOT** wire into any gate — not DT5G, not live,
**not even paper**. No auto-trade proposal. Artifacts kept for the observe-only dashboard: `wyckoff_warning_logger.py`,
`data/wyckoff_warning_panel.csv` (daily series + signals), `data/wyckoff_warning_grid.csv` (full grid audit).
"Step 2" (any gating integration) is moot given the refute; would need user/Mike sign-off anyway and there is
no evidence to support it.

## Fixed-window fill-timing edge — go/no-go for LIVE (2026-07-02, Taylor)
**Q (user via Mike):** live SpaceX bot mua ngay 09:15 (vì `fill_timing_live_gate=True` → live bypass, mult=1.0); khung giờ BUY 10:45-11:15 / SELL 09:15-09:45 (`_fill_timing_mult`, executor.py:511) chỉ chạy ở paper. Khung giờ này có edge thật không → có nên tắt gate để bật cho live?
**Mechanism (đọc code):** KHÔNG phải hard-lock — là interval multiplier mềm. Trong cửa sổ mult=1.0 (retry bình thường), ngoài cửa sổ interval×4 (`fill_timing_outside_mult`) → lệnh CHỈ *tập trung* vào cửa sổ, vẫn khớp ngoài cửa sổ nếu treo lâu. Nên capture LIVE < edge backtest sạch. `gap_adaptive_enabled` (default OFF) là override riêng cho down-gap → buy-at-open.
**Prior work:** review 2026-06-30 (`execution_quality_review.py`) CHỈ check MECHANICS (adherence/reject/directional) — theo thiết kế của chính nó, edge 5-17bps KHÔNG đo được trong cửa sổ 2 ngày (noise/ngày 110-220bps >> edge). Edge validate qua NHIỀU TUẦN. Gap studies (dòng 637-664) đã confirm DIRECTION IS/OOS-stable trên daily proxy 408k rows + 16-name intraday.
**Evidence NÀY — `intraday_fill_timing.py` + IS/OOS split inline (16 tên true 1-min, 9670 ticker-days, 2023-09..2026-06), ref=prior-close:**
| edge (bps, +=window giúp) | FULL | IS <2025 | OOS ≥2025 |
|---|---|---|---|
| BUY: open→11:15 rẻ hơn | **+17.6 (t12.0)** | +17.6 (t9.3) | +17.7 (t8.0) |
| SELL: open giàu hơn ATC | +11.8 (t5.6) | +14.7 (t5.2) | +9.3 (t3.0) |
| SELL: open giàu hơn 11:15 | +17.6 (t12.0) | +17.6 (t9.3) | +17.7 (t8.0) |
vs day-VWAP: open +13.8bps (TRÊN trung bình ngày=xấu để mua), 11:15 −5.4bps (DƯỚI trung bình=tốt để mua). Per-name: **15/16 tên buy_edge dương** (chỉ NNC −49bps, tên mỏng). → khung giờ config **đúng hướng CẢ hai chiều, IS/OOS-stable, cross-section nhất quán.**
**CAVEAT (vì sao KHÔNG flip live ngay):** (1) đây là backtest SẠCH giả định giao dịch ĐÚNG giá 11:15/open; cơ chế live là cadence-mềm → capture thực chỉ 1 phần. (2) noise/trade >> edge; 11:15 chỉ là giá rẻ nhất 29% số ngày → edge là mean-tilt mỏng, không phải win/trade tin cậy. (3) 16 tên large/mid; edge scale-up trên tên nhỏ (gap study) NHƯNG capturability tên mỏng chưa test. (4) CHƯA có: NET-of-capturability trên paper fills thật + quant-skeptic verify + user sign-off. EV thô ≈ ~17bps/side × turnover ~ cùng cỡ TC drag 0.32%/yr — real nhưng KHÔNG needle-mover.
**VERDICT:** giả thuyết ĐÃ được xác nhận thực nghiệm (không phải lý thuyết suông) & IS/OOS-robust. NHƯNG **KHÔNG flip `fill_timing_live_gate` ngay** trên evidence sạch này. Paper ĐANG chạy khung giờ (đó là mục đích của live_gate) → đã là vehicle validate. **Path đúng (theo precedent vol-scale/extreme):** để paper tích ~3-4 tuần fills → chạy `execution_quality_review.py` xác nhận (a) mechanics sạch + (b) paper fills THỰC hiện thực ~17bps net capture/slippage → quant-skeptic verify NET-of-noise → user sign-off → khi đó mới flip live. Live-behavior change: KHÔNG tự bật.

## custom30V weekly/monthly 8L-rating OVERLAY (hybrid) — go/no-go (2026-07-02, Taylor)
**Q (user via Mike):** thay vì chỉ rebal quý, thêm overlay TUẦN: mỗi tuần nếu có tên 8L rating≤2 (golden/strong, AAA/AA/A) đang "nổi lên" mà chưa có trong custom30V → swap ra 1-2 tên yếu nhất (theo yieldcombo rank). Mục tiêu: refresh basket nhanh hơn quý. Có nên làm không?
**Method (`custom30v_hybrid.py`, auditable):** BASE = `custom_basket.build_pit(yieldcombo, q2m5, gate3, namecap0.10)` AUTHORITATIVE; overlay chạy trên grid tuần/tháng TRONG mỗi quý, reset về base pick mỗi q2m5 rebal. Candidate = liquid-pool tên rating_asof(gd)≤2, chưa trong basket, có yield score; OUT = ≤2 tên yieldcombo thấp nhất. Swap iff rating(cand) ≤ rating(weak) − NOTCH. Re-chain namecap **byte-faithful** (self-check max rel diff **8.88e-16** vs build_pit). TC swap thêm = 0.1%/side (sum|dw|≈2·nswap/30). Metric = BASKET INDEX (selector-isolated), walk-forward IS(2014-19)/OOS(2020+)/Full — đúng phương pháp `custom30v_select_audit.py`.
**Kết quả — MỌI variant THUA baseline (net-of-swap-TC, ΔCAGR):**
| variant | swaps | ΔFull | ΔOOS | ghi chú |
|---|---|---|---|---|
| baseline custom30V | 0 | — (29.96/OOS36.98) | — | mechanical quarterly only |
| H_wk_n1 (tuần, notch≥1) | 616 | **−3.61pp** | **−6.91pp** | aggressive nhất → tệ nhất |
| H_wk_n2 (tuần, notch≥2) | 117 | −0.39pp | −0.69pp | ít swap nhất → gần baseline |
| H_wk_n1_cheaper (+guard rẻ hơn) | 237 | −1.29pp | −0.89pp | guard cắt ½ damage |
| H_mo_n1 (tháng, notch≥1) | 278 | −1.19pp | −1.21pp | |
**Diễn giải (3 verdict):**
1. **Overlay LÀM XẤU ĐI, không bao giờ cải thiện CAGR** — mọi variant/window đều âm. Monotone: càng swap nhiều càng tệ (616 swaps → −3.61pp; 117 swaps → −0.39pp).
2. **Nguyên nhân = CÙNG cơ chế quality-tilt đã refute sáng nay (composite-as-selector), KHÔNG phải TC artifact.** Bằng chứng: gross vs net-TC chỉ chênh ~0.42pp (H_wk_n1 gross 26.77 vs net 26.35) → damage đến từ SELECTION change, không phải turnover cost. Swap ra tên yieldcombo-thấp (= tên sector-PE-thấp/deep-value = NGUỒN return của VN value) để lấy tên rating≤2 (quality-priced-in) = cắt đúng low-PE tilt. Xác nhận: "cheaper guard" (chỉ swap nếu cand cũng rẻ hơn) giảm damage −3.61→−1.29pp — vì ngừng bán tilt value đi; phần còn âm là whipsaw/redundant swap.
3. **Cadence: GIỮ QUÝ.** Tuần strictly tệ nhất; tháng tệ hơn quý. Lý do NGOÀI backtest: 8L rating chỉ đổi theo QUÝ (per-ticker 48 updates/12yr = 4/năm, staggered theo release date) → poll dưới-quý KHÔNG có thông tin fundamental mới để hành động, chỉ thêm whipsaw quanh các update lệch pha. Premise "refresh nhanh hơn" là ILLUSORY — không thể refresh nhanh hơn dữ liệu nền. Mechanical quarterly rebal đã bắt trọn rating migration ở đúng cadence mà data hỗ trợ.
**VERDICT: DO NOT WIRE.** custom30V giữ nguyên mechanical yieldcombo top-30 / cap0.10 / quarterly. Overlay là liều nhỏ của cùng thuốc quality-tilt đã fail full-dose. (H_wk_n1 có giảm MaxDD Full −39.2→−33.9 & Calmar Full 0.76→0.79 nhưng THUA OOS Calmar 0.94→0.90 + mất 3.6pp CAGR → không phải trade hấp dẫn; custom30V là return-sleeve, DT5G lo risk-gating.)

## NEUTRAL parking exposure 70% (engine) vs 94% (go-live) — 2026-07-03 (job Taylor_20260703_113818)
**Q:** SpaceX go-live sits ~94% invested in custom30V at NEUTRAL / 0 active BAL+LAG picks
("custom30V_parking_full_deploy", DollarBill hand-set). Engine rule ETF_PARK={3:0.7} parks 70% of
IDLE cash → with 0 deals, idle=100% → engine-approved target = 70% invested / 30% cash. 94 is ~24pp
above the tested level and was never backtested. Script: `neutral_exposure_70_vs_94.py`; audit CSV
`data/neutral_exposure_70_vs_94.csv`. Basket = custom30V (yieldcombo) PIT via `custom_basket.build_pit`
(gate_rating=3, namecap 0.10, q2m5); DT5G state `vnindex_5state_dt5g_live`; cash@0%.
- **A (NEUTRAL-day static hold, 70 vs 94):** Sharpe IDENTICAL (FULL 1.57/1.57, IS 1.45/1.45, OOS
  1.76/1.76); Calmar ~equal (1.50/1.53). annRet 22.25→29.88% (×1.34 = 0.94/0.70), MaxDD −14.9→−19.5%.
  → exposure scaling is Sharpe-NEUTRAL: 94 buys ZERO risk-adjusted edge, pure leverage-up.
- **B (fwd path from every NEUTRAL day):** basket drifts up in NEUTRAL (median 1Y +17.8% @70). 94 scales
  both: 1Y med ret +17.8→+24.1, withinDD −11.4→−15.1. Tail 6M/1Y 5th-pct withinDD −23/−24% @70 →
  −30/−31% @94 (bad-case crosses −30%).
- **C (reversal):** from a NEUTRAL day P(hit BEAR/CRISIS) = 12.3%/20s, 21.6%/40s, 31.1%/60s (NEUTRAL is
  a genuine transition state). Reversal-episode worst-DD: STATIC hold median −6.2→−8.3 (Δ−2.1pp),
  5th-pct −23.2→−30.1 (Δ−6.9pp). **DT5G-GATED (realistic — gate cuts parked sleeve on flip): worst-DD
  IDENTICAL 70/94** (median −5.5/−5.5, 5th-pct −14.0/−14.0) → reversal tail of 94 is neutralized IFF
  the gate manages the 94% (engine ETF pre-fill-sell does; a hand-parked position outside gate mgmt does not).
- **Verdict:** No data supports 94>70. Risk-adjusted-equivalent; 94 just runs the NEUTRAL sleeve ~34%
  hotter than the tested/approved V2.4 (whose DD −18.8% / bootstrap 5th-pct −28.6% anchor was built on the
  70%-of-idle rule). RECOMMEND TRIM SpaceX to engine 70% unless user deliberately mandates a hotter risk
  profile (a user decision, not DollarBill's to set). Self-check: annRet ratio 29.88/22.25=1.343=0.94/0.70 ✓.
  Caveat: NEUTRAL day-counts overlap-inflated (not iid); Sharpe-neutrality is a math identity so robust,
  reversal freqs directional. R&D only — no trade/plan change without user+quant-skeptic sign-off.

---
## NEUTRAL exposure sweep + V2.5-stack question (Taylor 2026-07-03, job Taylor_20260703_120555)
Follow-up to the CONFIRMED "70 vs 94" finding. Method: static hold on NEUTRAL days, custom30V
yieldcombo PIT basket (gate3/namecap/q2m5), DT5G state, cash@0%, port=e·rb. Script
`neutral_exposure_sweep.py` → `data/neutral_exposure_sweep.csv`.

**CÂU A — 94% is NOT a special ceiling; the whole 70→100% band is Sharpe-neutral, no inflection.**
| exp | FULL annRet | Sharpe | MaxDD | Calmar | fwd-6M 5th-pct DD |
|---|---|---|---|---|---|
| 70% | 22.25 | 1.57 | −14.85 | 1.498 | −23.27 |
| 80% | 25.43 | 1.57 | −16.83 | 1.511 | −26.21 |
| 85% | 27.02 | 1.57 | −17.81 | 1.517 | −27.64 |
| 90% | 28.61 | 1.57 | −18.78 | 1.524 | −29.05 |
| 94% | 29.88 | 1.57 | −19.55 | 1.529 | −30.16 |
| 100% | 31.79 | 1.57 | −20.69 | 1.536 | −31.80 |
- **Sharpe EXACTLY invariant** 70→100 (FULL 1.57 / IS 1.45 / OOS 1.76 flat) — math confirmed (e cancels).
- **annRet exactly LINEAR** (22.25×e/0.70 reproduces every cell).
- **MaxDD SUB-linear**: DD/exp ratio shrinks monotonically −21.22→−20.69 (FULL) → DD grows *slower*
  than exposure. **No steepening, no knee anywhere.** ΔMaxDD/+step is flat-to-declining (~−1pp/+5pp);
  5th-pct fwd-DD tail smooth & monotone, no discontinuity at 94.
- **Calmar RISES** with exposure (1.498→1.536 FULL; same IS/OOS) — return linear, DD sub-linear → more
  exposure = mildly BETTER Calmar. On risk-adjusted metrics 100% ≥ 94% ≥ 70%; they are equivalent.
- **VERDICT: 94% is an arbitrary point** (DollarBill go-live full-deploy), NOT a risk-optimized ceiling.
  The 70↔94 choice is a pure raw-DD-tolerance decision with ZERO risk-adjusted edge either way —
  consistent with the prior "94 buys zero risk-adj edge → trim to engine 70" finding.

**CÂU B — 94%-NEUTRAL and V2.5 MGE=1.5 are DISJOINT regimes; they do NOT stack to 141% gross.**
- Code proof: `simulate_holistic_nav.py:314` "ETF parking never uses margin"; `:1148-1149`
  `_mg_ok = margin_tiers is None OR play_type in margin_tiers`; `pt_v23_audit_2014.py:1591`
  `margin_tiers={CAPIT plays}` under MGE_CAPIT_ONLY=1 (default). S2 lever (`etf_lever_by_date`) fires
  ONLY on `_lever_dates`, appended ONLY when `_capit_fired` (`pt_v23:1430-31`) = capitulation, which
  fires ONLY in CRISIS/BEAR washout. At NEUTRAL no CAPIT → no lever date → parking gross ≤1.0.
  **94%×1.5=141% is UNREACHABLE** (the parking sleeve is leverage-free by construction). Account cap
  `max_gross_exposure_pct=1.5` (trading_rules) is a Mafee CEILING, not a target.
- **Two MGE=1.5 variants clarified:**
  - *REJECTED (registry 2026-06-23, line 212-214):* MGE=1.5 GENERAL (MGE_CAPIT_ONLY=0, margin_tiers=None)
    → levers WHOLE book always → dove −57.3B into COVID −34% crash → **MaxDD −32.5%, Calmar 0.97**, fragile. LOẠI.
  - *V2.5 "R&D-complete" (trading_rules v1.9 / S2 lever-park):* MGE=1.5 + MGE_CAPIT_ONLY=1 +
    RECOVERY_LEVER_PARK=1, gated A∧C-confirm + pb_z≤−0.5 + PE_pctile5y≤0.20 → leverage lands ONLY at
    confirmed deep bottoms AFTER the drawdown → **MaxDD −20.1%, Calmar 1.49, +1.00pp vs LF @borrow 12.5%.**
  - Same number, OPPOSITE risk — the difference is WHERE the lever lands. A∧C entry gate = primary
    protection (bypass it → MaxDD −30.7%, reverts toward the rejected profile, registry line 401).
- **Total-risk answer:** raising NEUTRAL base to 94 (vs 70) and enabling V2.5 are additive across the
  CYCLE but NEVER simultaneous in gross (NEUTRAL-park vs CRISIS/BEAR-washout-lever are time-disjoint).
  Portfolio MaxDD ≈ max(NEUTRAL-regime DD ~−19.5%, washout-lever DD ~−20%) ≈ −20%, NOT a stacked −30%+.

## 🟢 NEUTRAL-park 70 vs 94 vs 100 — FULL 2-book NAV compounding (Taylor 2026-07-03, job _130720, threads=1, self-check 0 VND ×3)
**Real full-system NAV** (V2.3A: BAL momentum + LAG PEAD + CAPIT sleeve + custom30V parking, 2014-01-02→2026-06-19,
@50B, DT5G state, contemporaneous batch — REPLACES the 2 detached numbers 22.25/29.88/31.79 of earlier findings).
Config: `BQ_CACHE_THREADS=1 NAV_TOTAL_B=50 ETF_LIQ=custompitg BASKET_WT=namecap BASKET_SELECT=yieldcombo PARK_STATES=<X> AUDIT_END=2026-06-19 $DNA_PYEXE pt_v23_audit_2014.py v23a none postbull 0 edge`. IS/OOS sliced from combined_nav DAILY (FULL reproduces script print exactly).

| PARK | FULL CAGR | Sharpe | MaxDD | Calmar | IS CAGR/Sh/Cal | OOS CAGR/Sh/Cal |
|---|---|---|---|---|---|---|
| 0.70 | 26.83% | 1.78 | −16.5% | 1.63 | 25.21/1.71/1.58 | 28.32/1.83/1.72 |
| 0.94 | 28.01% | 1.66 | −18.8% | 1.49 | 26.64/1.56/1.48 | 29.28/1.75/1.56 |
| 1.00 | 29.30% | 1.65 | −19.3% | 1.52 | 26.74/1.49/1.52 | 31.71/1.79/1.65 |

- **Raw CAGR rises monotone** with parking (+1.2pp/step) BUT **Sharpe falls monotone (1.78→1.66→1.65), MaxDD worsens monotone (−16.5→−18.8→−19.3), Calmar drops (1.63→1.49→1.52).** Pattern holds in BOTH IS and OOS halves — not an artifact.
- **70% DOMINATES on every risk-adjusted metric** (best Sharpe+Calmar, shallowest DD) in all 3 windows; 94/100 win only on raw CAGR.
- **Refines the 12:11 static-hold sweep**: that isolated-sleeve sweep showed Sharpe≈invariant/Calmar rising, but in the REAL integrated 2-book compounding the extra NEUTRAL parking beta is CORRELATED with book drawdowns → adds return but MORE-than-proportional risk → 94/100 are risk-adjusted **WORSE**, not neutral. STRENGTHENS the prior quant-skeptic-CONFIRMED "trim 94→70": the +1.2pp raw give-up from 94→70 buys +0.12 Sharpe / +0.14 Calmar / +2.3pp shallower DD. **70 = risk-adjusted-optimal parking; production default 3:0.7 is correct.**
- Drift note: 0.7 here=26.83 vs pin 28.05/28.26 (−1.2..1.4pp) = normal as-of data-drift (registry line 145); used contemporaneous pair per methodology. AUDIT_END=2026-06-19, threads=1, self-check 0 VND all 3 runs.

## 🟢 SINGLE-BOOK custom30V vs FULL 2-book V2.4 — which mechanism made 26.83/28.01/29.30? (Taylor 2026-07-03, job _153738)
**Question (user):** the 26.83/28.01/29.30% table — is that custom30V-as-a-single-book (the thing Taylor once refused), or the full 2-book engine? And what is the HONEST number for SpaceX's current state (running like single-book custom30V)?

**Mechanism that made 26.83/28.01/29.30 = FULL 2-BOOK, not single-book.**
- Cmd: `BQ_CACHE_THREADS=1 NAV_TOTAL_B=50 ETF_LIQ=custompitg BASKET_WT=namecap BASKET_SELECT=yieldcombo PARK_STATES=<0.7|0.94|1.0> AUDIT_END=2026-06-19 $DNA_PYEXE pt_v23_audit_2014.py v23a none postbull 0 edge` (registry table L1264-1275).
- `pt_v23_audit_2014.py` = V2.3A 2-book NAV: **Book BAL 25B (momentum SIGNAL_V11) + Book LAG 25B (PEAD/earnings-drift), BOTH always-on 2014→2026**, active picks most days. custom30V only PARKS idle cash when a book has no deal. `PARK_STATES=3:X` sets the parking % of the IDLE pool in NEUTRAL — it does NOT change the whole NAV. TC=0.1%/side (production audit engine).

**Single-book custom30V (the mechanism Taylor refused) = `custom30v_singlebook_faithful.py`.** WHOLE NAV = custom30V, NO BAL/LAG. DT5G exposure ladder `W_STATE={1:0,2:0.2,3:0.7,4:1.0,5:1.3}`. Costs: TC=0.3% (slippage-incl), borrow 10%/yr on EXBULL leverage, quarterly rebal TC. **RAN 2026-07-03 (contemporaneous, BQ live-fallback, self-consistent w build_pit):**

| Book | Cost | FULL CAGR/Sh/DD/Cal | IS 2014-19 | OOS 2020+ |
|---|---|---|---|---|
| **Single-book custom30V (yieldcombo)** | TC0.3%+borrow | **22.65 / 1.33 / −22.7 / 1.00** | 16.98 / 1.16 / −22.7 | 28.15 / 1.47 / −19.9 |
| Single-book v3comp (full 8L value) | TC0.3%+borrow | 28.37 / 1.63 / −19.6 / 1.44 | 22.83 / 1.56 / −15.0 | 33.74 / 1.71 / −19.6 |
| **FULL 2-book, PARK 0.70** | TC0.1% | **26.83 / 1.78 / −16.5 / 1.63** | 25.21/1.71/1.58 | 28.32/1.83/1.72 |
| FULL 2-book, PARK 0.94 | TC0.1% | 28.01 / 1.66 / −18.8 / 1.49 | 26.64/1.56/1.48 | 29.28/1.75/1.56 |

- **The 26.83 (2-book) beats 22.65 (single-book) by ~4pp CAGR AND is far better risk-adj (Sharpe 1.78 vs 1.33, DD −16.5 vs −22.7).** Two drivers: (a) BAL momentum + LAG PEAD active alpha books (~2-3pp); (b) higher avg exposure (2-book runs 90-100% invested vs single-book NEUTRAL-ladder 70%) + cheaper TC convention (0.1 vs 0.3, ~0.5-1pp). On like-for-like TC0.1%, single-book custom30V ≈ 24-25% FULL.
- **Why single-book was refused before (confirmed):** yieldcombo single-book is a real strategy but strictly DOMINATED by the 2-book (worse CAGR + worse Sharpe + deeper DD), and even single-book v3comp beats yieldcombo — custom30V's value is as the PARKING sleeve inside the 2-book, not standalone. Same family verdict as all 9 sector-compounder sweeps ("real signal, NOT a standalone book").

**HONEST number for SpaceX RIGHT NOW (0 active BAL/LAG, all 23 = custom30V parking, ~94% invested @NEUTRAL):**
- SpaceX is currently running as **single-book custom30V**, NOT the 2-book. So the honest reference is the single-book row, NOT 26.83/28.01/29.30 (those credit BAL+LAG alpha SpaceX isn't harvesting).
- At the 70% NEUTRAL ladder: **~22.6% CAGR / Sh 1.33 / DD −22.7%.** SpaceX runs NEUTRAL at ~94% (not 70%), which adds ~+1-2pp raw CAGR but worsens risk-adj (from the 70→94 sweep: more parking beta correlated w drawdowns). Net honest estimate for current composition: **CAGR ≈ 23-25%, Sharpe ≈ 1.25-1.35, MaxDD ≈ −23 to −25%.**
- **Gap vs the table: the 26.83-29.30% headline OVER-states SpaceX's current expectation by ~3-5pp CAGR, ~0.4-0.5 Sharpe, ~6-8pp shallower DD** — the missing piece is the BAL momentum + LAG PEAD books actually holding active picks. Restore the 2-book (rotate parking→active on signal) to reach the table; stay all-parking and expect the single-book profile.
- Caveat: single-book_faithful is a selector-isolated sim (NAV from build_pit level ×DT5G ladder ×costs), self-consistent w build_pit (delta-tilt recon 3.3e-16), NOT a full 2-book cash-flow NAV; TC0.3% vs the 2-book table's 0.1% — direction robust, exact pp not identical cost basis.

---

## 2026-07-04 — 8L value-axis vs 15-sector framework: EV/EBITDA gap for D&A-heavy names (job Taylor_20260704_072114)

**Question (Mike):** what do 8L golden/strong scoring and the 15-sector-screen framework share in
scoring/gating, and could the shared (or differing) part improve 8L DIAGNOSTIC quality? Research-only,
no production wiring; custom30V/BAL/LAG untouched.

**Premise correction (important):** Mike's summary said "8L uses ONE valuation metric for all sectors
(0.35·pb_z + 0.65·sector-neutral 1/PE)". That is the **v2** docstring. The LIVE default is **VALUE_VERSION=v3**,
which is ALREADY sector-differentiated: route-specific weights `COMPOUNDER(ey.45/cfy.30/ps.25)`,
`CYCLICAL(ey.40/cfy.60)`, `RETAIL(ey.35/cfy.20/ps.45)`, financials/RE/POWER keep v2; AND value ranks are
**sector-neutral** (rank within route — code literally: "sector-neutral is the correct SCREENER design").
So 8L and the framework already CONVERGE: quality floor ROE_Min3Y≥0, CF_OA_3Y>0 confirm, cheap-vs-own-history
(pb_z / golden-cell), route-specific leverage gates (rate_bank/securities/cyclical), retail=PS, cyclical=CF,
banks/RE=PB. The framework's Section-3 lookup ≈ 8L v3 route weights on 5 of 6 rows.

**The ONE genuine gap: EV/EBITDA.** The framework makes EV/EBITDA the PRIMARY lens for all capex/D&A-heavy
concession/infra (ports, telecom/towers, airport, cement, mature utilities, gas). 8L uses NO EV/EBITDA lens
anywhere (only 1/PE, 1/PCF, 1/PS, pb_z). For D&A-heavy names 1/PE is structurally distorted by heavy D&A.

**IC test — D&A-heavy universe** (ICB {2353 cement, 2357 infra-constr, 2771 logistics, 2773 marine-oil,
2777 ports/shipping, 5751 cargo-term, 6535 telecom, 7535 utilities, 7573 gas}; ticker_prune monthly panel,
month-end, 2014-01→2026-03, 8632 rows / 138 tickers / 147 months; forward = profit_3M T+60; monthly rank-IC):

| Lens | IC FULL | IC IS 2014-19 | IC OOS 2020+ |
|---|---|---|---|
| 1/PE (8L lens) | +0.0733 (t5.1) | +0.0247 (t1.3) | +0.1199 (t6.1) |
| **1/EVEB (framework)** | **+0.0834 (t5.9)** | **+0.0400 (t2.1)** | **+0.1250 (t6.5)** |
| pb_z (neg=cheap) | −0.0229 (t−1.4) | +0.0316 | **−0.0753 (t−3.9)** |
| 1/PCF alone (8L already has) | +0.0254 (t1.8) | — | +0.0707 (t3.7) |
| blend PE+PCF (≈8L) | +0.0734 | — | +0.1236 |
| **blend PE+PCF+EVEB** | **+0.0819** | — | **+0.1308** |

**Findings:**
1. **1/EVEB beats 1/PE** for D&A-heavy names in every window (+0.010 IC full, +0.015 IS, +0.005 OOS); both survive OOS.
2. **EVEB is ADDITIVE, not redundant** with 8L's existing lenses: EVEB~PCF rank-corr only 0.37, EVEB~PE 0.60;
   adding EVEB to the PE+PCF blend lifts IC +0.0085 full / +0.0072 OOS. 8L's own 1/PCF is weak here (+0.025 full)
   so it does NOT already capture the D&A add-back. EVEB coverage 1.00 vs PCF 0.78.
3. **pb_z is NEGATIVE-IC** in this universe (−0.075 OOS) — the framework's warning ("generic P/B fails for
   D&A-heavy") is confirmed by data. The **POWER route is the worst-matched**: all 24 rating≤2 utilities are
   scored on **v2 = 0.35·pb_z + 0.65·1/PE**, and their pb_z is systematically negative (mean −0.77, median −0.91),
   so the pb_z term is actively rewarding names on an anti-predictive signal.

**Overlap:** 66/174 golden+strong (rating≤2) names sit in D&A-heavy ICB (38%): COMPOUNDER 42 (on v3, ey-led —
partly protected) + POWER 24 (on v2, pb_z-heavy — the priority fix).

**Verdict (DIAGNOSTIC quality only, NOT a trading wire):** sector-ising the value axis with an EV/EBITDA lens
DOES improve 8L's golden-tier ranking IC for the 38% of names in D&A-heavy sectors — modest (+~0.01 IC) but
consistent and OOS-robust. Recommended scope if pursued: add ONE `D&A_HEAVY` val_route (EVEB co-primary with
1/PE, coverage-aware route-neutral pct; DROP the pb_z linear term, keep golden-cell flag only) — the POWER
route's pb_z-heavy v2 is the single highest-value fix. **Overfit risk LOW** (one economically-motivated lens,
OOS-validated, not a fitted param) PROVIDED we add exactly one D&A sub-route and do NOT proliferate 15
sector branches. Effort moderate; benefit = better BUY-NOW/dashboard ranking of 66 names + removes a
misleading pb_z reward on utilities. Behind VALUE_VERSION flag, paper-diff before default; custom30V/BAL/LAG
untouched. **Not wired — awaiting user go/no-go on diagnostic-only change.**

### 2026-07-04 · D&A_HEAVY route classification — which names/routes actually qualify (job Taylor_20260704_100727)
**Scope:** pre-implementation verification (NO code change) — before wiring a `D&A_HEAVY` val_route into
`rating_8l.py`, empirically confirm WHICH names are D&A-heavy so asset-light tech/retail aren't swept in and
capex-heavy names aren't missed. Liquid universe (Trading_Value_1M_P50 ≥ 2bn), n=174.

**D&A proxy (validated):** no direct D&A field in BQ. `EBITDA_P0` is a **TTM** figure (verified: EBITDA_P0/Rev
≈ 4–5× the single-Q EBIT margin for every clean name), so the correct margin proxy is
`DA_margin = EBITDA_P0/Revenue_TTM − EBITM_P0` (Rev_TTM = Rev_P0..P3). Sanity-ordered correctly: ports VSC 11.3%,
GMD 7.3%, power POW 8.1%, cement HT1 6.5%, telecom FOX 6.6%, steel HPG 5.3% high; retail MWG 1.0%, bank ACB 0% low.
- **DA/Revenue = STABLE structural signal** (denominator can't collapse) → use for CLASSIFICATION.
- DA/EBITDA = distortion magnitude but **NOISY** in thin-margin/trough quarters (CTF 638%, VEA 156%, steel-trough
  SMC 94%) → confirmatory only, reject when EBITDA-margin < 5%.
- Percentiles (clean): DA/Rev p50 2.4% / p75 5.3% / p90 10.6%; DA/EBITDA p50 21% / p75 33%.

**Threshold: DA/Revenue ≥ 5% (≈p73), NAME-LEVEL not ICB-sector.** ICB is too coarse — mixed sectors split:
Construction (ICB2357) holds BOT-toll operators CII 28%/HHV 11.5%/CTI 10.3% (HEAVY) next to pure contractors
CTD/HBC/FCN/CTR (<3%, LIGHT); OilGas-services holds PVD 7.2% (rigs, heavy) at sector-median 2.3%. A name-level
threshold separates them; an ICB route would misclassify both ways.

**Q2 false-positive / false-negative check:**
- **NO asset-light false positives** at DA/Rev≥5%: tech FPT 4.0%/CMG 4.4%/ELC 1.1%, retail MWG 1.0%/PNJ 0.1%/
  FRT/DGW, beverage SAB 2.4%/MCH 2.0% all correctly EXCLUDED.
- **"gas" is a FALSE candidate** (dispatch premise): OilGas-distribution GAS 1.8% / PLX / BSR 1.4% are LIGHT —
  gas distribution is asset-light trading in the P&L, NOT pipeline-heavy. Do NOT put gas in D&A_HEAVY.
- **False negatives avoided only by name-level:** naive ICB routing would MISS CII/HHV/CTI (heavy infra inside a
  light construction sector) and PVD (heavy inside light oil-services).
- **EXCLUDE REALESTATE from D&A_HEAVY:** the proxy is CONTAMINATED there (lumpy project-revenue recognition +
  financial income inflate "EBITDA" — SZC/NVL/VIC/CEO show high DA/Rev artifactually; VIC EBITDA-margin only 11.8%
  yet DA/EBITDA 78% = noise). RE earnings distortion is revenue-TIMING, not depreciation; RE already has its own
  value-dead lens. (5 names auto-dropped by EBITDA-margin>80% financial-income filter; RE kept but flagged.)

**D&A_HEAVY member list (DA/Rev≥5%, operating routes, EBITDA-margin 5–80%):**
- **Prime gap = capital-heavy names now inside COMPOUNDER on PE/PB-led v3** (the fix target):
  Ports: ACV, GMD, HAH, PHP, VSC · Marine/tankers: PVT, PVP, VOS · Toll/infra: CII, HHV, CTI, PC1 ·
  Telecom: FOX, VGI · Oil-drilling: PVD · Utilities/water: BWE, REE · Ind-materials: VGC, CRC · Mining: KSV, MSR ·
  Hotels: VPL · Agri(bio-assets): HAG · Plastics: AAA · Holding: GEX. (borderline/noise, exclude: YEG thin-EBITDA.)
- **POWER route (keep as own route, already uniformly heavy — highest-value pb_z fix):** GEG 30%, POW 8.1%, QTP 5.0%, NT2.
- **CYCLICAL (already cfy/1-PCF-led, cashflow-aware — EV/EBITDA adds least):** rubber DPR/GVR/PHR (plantations,
  heavy), HPG 5.3%. Lower priority.

**Recommendation:** classify D&A_HEAVY by **name-level DA/Revenue ≥ 5% (TTM-smoothed, ideally 4Q-avg EBITM to
de-noise), applied to OPERATING routes (COMPOUNDER + POWER), NOT by ICB-sector name, NOT to REALESTATE.** This
answers the pre-impl question: the route-name intuition ("port/telecom/cement/utilities/gas") is ~70% right but
gas is wrong, cement/construction need name-curation, and RE must be excluded. Still DIAGNOSTIC — not wired.

---

## 2026-07-04 — D&A_HEAVY route WIRED into rating_8l.py (VALUE_VERSION=v3_da, opt-in) — job Taylor_20260704_102937
**User-approved implementation** of the verify job above (Taylor_20260704_100727). Adds an EVEB (EV/EBITDA,
pre-D&A) co-primary VALUE lens for capital/D&A-heavy names, behind a new opt-in flag. **VALUE-AXIS only — the 8L
quality rating (1-5) is UNCHANGED, and nothing downstream (custom30V/BAL/LAG or any trading selector) reads it.**

**What changed (rating_8l.py):**
- `DA_HEAVY_SET` — NAME-LEVEL whitelist (23 names: ports/tankers/BOT-toll/telecom/PVD/BWE/REE/VGC/KSV/MSR/VPL/HAG/AAA),
  NOT ICB-based. `t.EVEB` added to MAIN_SQL; `eveb_yield = 1/EVEB` lens + `eveb_pct` route-neutral percentile.
- New val_route **D&A_HEAVY** (weights ey .35 / cfy .30 / ps .00 / **eveb .35** — EVEB co-primary WITH 1/PE).
  **POWER** moved onto the composite with the SAME weights (drops its v2 pb_z-linear term — pb_z has negative
  value-IC for these capital-heavy names, per the verify job). pb_z retained ONLY as golden-cell flag (kept).
- Gated by `VALUE_VERSION`: default **"v3" is byte-identical** (eveb weight 0 on base routes; D&A_HEAVY/POWER
  keep their prior treatment). **"v3_da"** activates the new route/lens. Not promoted — opt-in until user approves.

**Self-check / paper-diff (v3 default vs v3_da, live snapshot 108 investable names, rating≤3 & liq≥3bn):**
- Quality **rating (1-5): 0 changes** — value axis fully decoupled from quality. ✓
- **value_score changed on exactly 19 names, ALL in-scope**: 15 D&A_HEAVY present in screener (ACV/CTI/FOX/GMD/HAH/
  HHV/MSR/PHP/PVP/PVT/REE/VGC/VGI/VPL/VSC) + 4 POWER (GEG/NT2/POW/TTA). Zero real value_score change on any
  base-route name (COMPOUNDER/CYCLICAL/RETAIL/financials/RE). ✓ (8 DA names — AAA/BWE/CII/HAG/KSV/PC1/PVD/VOS —
  are rating>3 or illiquid, correctly absent from the investable screener.)
- **Zone changes: 3 total.** 1 in-scope (PHP WATCH-RICH→ACCUMULATE, EVEB lifts a cheap port). 2 out-of-scope
  ripple (MSB, VEA) — value_score IDENTICAL, only their global value_pct percentile shifted a hair at a band
  edge because ~19 scores re-ranked (inherent to percentile-band zoning, not a value change). No wild reshuffle.
- Directionally sane: cheap-on-EVEB names lifted (HAH 0.80→0.92 EVEB4.3, PVP 0.92→0.98 EVEB3.3, VGC 0.66→0.80
  EVEB6.7, ACV 0.46→0.59); NT2 1.00→0.91 (mild, still BUY-NOW). Modest re-rankings, nothing inverted.
- Live CSVs restored to default v3 after the diff run (verified live screener == v3). **No production NAV impact.**
Run to reproduce: `VALUE_VERSION=v3_da python3 rating_8l.py` (default `python3 rating_8l.py` = unchanged v3).

---

## 2026-07-04 — VALUE_VERSION=v3_da PROMOTED to DEFAULT in rating_8l.py — job Taylor_20260704_111020
**User-approved promotion** of the opt-in v3_da variant wired above (job Taylor_20260704_102937) to the default.
The D&A_HEAVY + POWER EVEB co-primary value route is now the standing behavior of `rating_8l.py`.

**Code change (rating_8l.py, 1 line + docstring):**
- `VALUE_VERSION = os.environ.get("VALUE_VERSION", "v3_da")` — default flipped `"v3"` → `"v3_da"`.
- **Old "v3" retained for rollback**: `VALUE_VERSION=v3 python3 rating_8l.py` reproduces the pre-promotion
  output byte-identically (verified below).
- Docstring updated at the VALUE_VERSION gate: records v3_da as default-from-2026-07-04, the rationale
  (EVEB co-primary for D&A-heavy/POWER, pb_z-linear dropped there — verify jobs Taylor_20260704_072114 golden-
  tier IC +0.01 OOS-robust / pb_z NEGATIVE-IC there; membership NAME-LEVEL DA/Rev≥5% job Taylor_20260704_100727),
  and the rollback env var. **This is a DIAGNOSTIC / value-axis change ONLY — no NAV impact.**

**Promotion self-check (fresh live snapshot, 108 investable names, rating≤3 & liq≥3bn):**
- (a) 8L quality **rating (1-5): 0/108 differ** between v3 and v3_da — value axis fully decoupled from quality. ✓
- (b) **Exactly 19 in-scope names re-weighted** on value_score: 15 D&A_HEAVY (ACV/CTI/FOX/GMD/HAH/HHV/MSR/PHP/PVP/
  PVT/REE/VGC/VGI/VPL/VSC) + 4 POWER (GEG/NT2/POW/TTA). Zero real value_score change on any base route. ✓
- (c) **Zero NAV impact**: every production selector (custom30/custom30V/BAL/LAG) reads `gate_rating<=3` off BQ
  `tav2_bq.fa_ratings_8l.rating` — NOT value_score/zone. Rating is byte-identical → NAV path provably untouched.
  value_score/zone are consumed only by research/backtest/reporting scripts (zone_backtest, composite_selector_
  backtest, value_zone_robust, bot_8l_commands telegram display, screener_paper_diff). ✓
- Zone migrations: 3 total = 1 in-scope (PHP WATCH-RICH→ACCUMULATE) + 2 knock-on percentile-rank shifts (MSB, VEA)
  whose OWN value_score is unchanged (band-edge re-rank artifact of percentile zoning; display-only, no NAV path
  reads zone). BUY-NOW count 46→45.
**Verification runs**: default (no env)==explicit v3_da IDENTICAL ✓; rollback VALUE_VERSION=v3==original v3
IDENTICAL ✓; live screener CSV restored to the new default (v3_da) after the diff runs.
Run to reproduce: `python3 rating_8l.py` (=v3_da now); rollback `VALUE_VERSION=v3 python3 rating_8l.py`.

---

## DSR / PBO Robustness Annex (2026-07)
> Job `Taylor_20260705_075644` (dispatch Mike, R&D Q3). **Meta-analysis, ZERO production risk:**
> reads only frozen daily-NAV CSVs already pinned above; runs no backtest, touches no live path.
> Reproduce: `python3 dsr_pbo_annex.py` (deterministic, fixed seeds). Method refs: Bailey & López de
> Prado 2014 (Deflated Sharpe); Bailey-Borwein-LdP-Zhu 2017 (CSCV/PBO); Politis-Romano 1994 (stationary
> bootstrap); Harvey-Liu-Zhu 2016 (multiple-testing haircut framing).

**Purpose:** quantify how much of V2.4's headline edge could be a multiple-testing artifact — the risk
that selecting the "best" config out of a large search inflates its apparent Sharpe.

### 1. Trial count N (auditable)
The V2.3A/V2.4 search left a countable artifact trail (each backtest writes a daily-NAV CSV):
- **176** total `data/v23_golive_audit_*.csv` artifacts on disk.
- **104** distinct config *stems* after collapsing NAV-level (`_navXXB`) and period (`_from20XX`) re-cuts.
- **71** survive as full-history (≥2500 daily obs) @50B daily-NAV series → the empirical DSR/PBO trial set.
- Plus the predecessor lineage that fed V2.3A (not double-counted above): `qt_v*` 19, `pt_v4*` 14,
  `v11_nav*` 10, `dt4g/dt5g_nav*` 12 — the search that produced the engine + regime gate.
- Registry-documented **rejected** variants (BỊ LOẠI / REFUTED / walk-forward-bác): ≥17 named families
  (custom30V permanent-exclude, LAG SUE-tilt, hold-neutral exit, stability floor, liq-tilt, pbcombo
  dual-vehicle, gq_score gate, composite-v3-as-selector, …).
- **Working N for DSR: tested at N=71 (empirical), 120, 200** to bracket the true search size. The DSR
  verdict is **invariant** across this whole range (see §2) — so the (unavoidable) uncertainty in the
  exact trial count does **not** change the conclusion.

### 2. Deflated Sharpe Ratio — R3 (LIVE deploy config)
Source: pinned R3 CSV `..._etfliqcustompitg_wtnamecap.csv`, T=3106 daily obs (12.3y), combined BAL+LAG NAV.
- Independent recompute of daily returns: **per-day Sharpe 0.1074 → annualized ≈ 1.70 (log) / 1.78 (arith)**.
  (Registry pins **1.87** from the engine's own calc; the ~0.1–0.17 gap is a return-convention/day-count
  difference, not a data issue. DSR below uses the **conservative** recompute 0.1074 — biases against us.)
- Higher moments (drive the DSR denominator): **skew γ3 = −0.119, kurtosis γ4 = 9.47 (excess 6.47)** —
  fat-tailed, as expected for an equity book; the DSR haircut explicitly penalizes this.
- Trial Sharpe dispersion across the 71 configs: mean ann-SR 1.69, sd ann-SR **0.144**, Var(per-day SR)=8.22e-5.
- **Expected-max Sharpe under the null (SR0, zero-skill benchmark):** ann **0.35** (N=71) → **0.40** (N=200).
- **DSR = P(true SR > SR0):**

  | trials N | SR0 (ann) | DSR |
  |---|---|---|
  | 71 (empirical) | 0.35 | **1.0000** |
  | 120 | 0.37 | **1.0000** |
  | 200 (conservative) | 0.40 | **1.0000** |

  **Verdict: DSR ≈ 1.0000 → NOT a RED FLAG (DSR≥0).** Observed Sharpe (~1.70 ann, 0.107/day) sits ~4.5σ
  above the multiple-testing-adjusted null even at N=200 and after the fat-tail haircut. The edge is not
  explained by trial selection. (Mechanically: the 12.3-year sample T=3106 dominates — a real, persistent
  Sharpe this far above SR0 survives deflation easily.)

### 3. CSCV / PBO (combinatorially-symmetric cross-validation)
Genuine daily-return matrix (not the thin per-year proxy): 3100 aligned daily obs × **71 configs**, split
into S=16 contiguous blocks → C(16,8)=**12,870** in-sample/out-of-sample partitions. Metric = per-obs Sharpe.
- **PBO = 0.198** — in ~20% of splits the IS-best config lands below the OOS median.
- logit λ: median +1.34, mean +1.05, P(λ<0)=0.198.
- **Interpretation:** PBO ≈ 0.20 < 0.5 ⇒ the config *family* is **not** predominantly overfit; the IS-best
  config stays above-median OOS 80% of the time. The residual 20% is honest: picking the single best
  parking/recovery/MGE variant on IS carries a real ~1-in-5 chance of not being best OOS — which is exactly
  why the LIVE choice (R3) was made on **robustness (Sharpe + walk-forward IS/OOS both positive), not
  IS-best CAGR**, and why the bull-park/recovery levers were kept opt-in, not defaulted. PBO 0.20 is a
  moderate, acceptable overfit-risk for a search of this size; it is a caution on *variant-chasing*, not on
  the core edge (which §2 clears).

### 4. Stationary bootstrap (Politis-Romano) vs circular block (L=21)
Cross-check the pinned 5th-pct anchor (CAGR 18.6% / DD −28.6%) against bootstrap-method choice. Both B=4000,
seed=12345, on R3 daily returns:

| method | CAGR 5th | CAGR med | MaxDD 5th | MaxDD med | P(DD<−30%) |
|---|---|---|---|---|---|
| circular block L=21 (`bootstrap_nav.py`) | 17.9% | 27.1% | −29.5% | −19.8% | 4.2% |
| stationary (PR, mean L=21) | 18.0% | 27.1% | −28.4% | −19.4% | 3.6% |

**Verdict: conclusion UNCHANGED.** The two methods agree to within ~0.1pp on 5th-pct CAGR and ~1pp on
5th-pct DD. The registry anchor (**5th-pct CAGR ~18%, DD ~−29%**) is robust to the block-scheme choice —
random block length (PR) does not soften the tail. (Same honest limit as `bootstrap_nav.py`: sampling
uncertainty only; excludes regime-change / structural breaks → true uncertainty is wider.)

### 5. Proposed standard for future wires (recommendation, not yet policy)
1. **Every production wire declares its trial count N** (how many configs were compared to reach it) and its
   **DSR** on the deploy config's daily NAV. **DSR < 0.95 → RED FLAG**, do not wire without explicit sign-off.
   (This complements — does not replace — the existing quant-skeptic + walk-forward IS/OOS gates.)
2. **Report PBO** when a wire is *selected out of a family* of ≥~8 variants (parking/lever/basket sweeps).
   PBO ≥ 0.5 = the selection is likely overfit → prefer the robust-median config over the IS-best.
3. Keep `bootstrap_nav.py` (circular block) as the sizing anchor; a stationary-bootstrap cross-check is
   cheap insurance for any leverage/sizing decision.

**Bottom line for V2.4:** core edge **clears deflation decisively (DSR≈1.0, no red flag)**; the config-family
selection carries a **moderate, disclosed** overfit risk (PBO≈0.20) that the robustness-first deploy choice
already mitigates; the drawdown-tail anchor (~−29%) is **method-robust**. No production change indicated.
Artifacts: `dsr_pbo_annex.py` (reproducible), this section.

## Wave1/H8 — 2 micro-audits data-gated (2026-07-05, Taylor, job Taylor_20260705_085949)
**Scope:** RESEARCH ONLY — reads/counts, NO production touched. New file `probe_lag_capacity_h8a.py` only.

### H8a — LAG capacity tiebreaker (d_NPR): does the ~12-name capacity actually BIND?
**Q (Mike):** Over 2014-2026, how often do LAG PEAD candidates (NP_R≥15 ∧ prior_n_good≥4 ∧ pa_HL3≥5, entry=Release_Date+5 sessions) exceed the LAG book's slot limit? Bind <10% → CLOSE (registry ~L628 allows d_NPR only as a *capacity tiebreaker*, not a hard filter). Bind ≥10% → propose d_NPR TIEBREAKER (un-coded).
**Slot-limit correction (the real answer to "look up the correct slot limit"):** `MAX_POS_V11=12` (pt_v23_audit_2014.py:477) is the **BAL/V11 momentum book** cap ("tier 10%/name, max 12", L11) — **NOT LAG**. The **LAG book is explicitly SLOT-EXEMPT** (`slot_exempt_tiers=set(tiers)`, L1117; header L15 & audit-meta L1960 "stop/slot-exempt", "sized on each book's free cash"). LAG names are sized LAG_HI 10% / LAG_LO 8% of book NAV (L1029) → **effective free-cash capacity ≈ 10-12 concurrent names** before cash exhausts. So there is no hard slot *count*; the binding resource is free cash (~12-name ceiling). The registry "capacity-constrained at 12 slots" language = that ~12 effective ceiling.
**Method (faithful to [4] Building LAGGED schedule):** rebuilt prior_n_good & pa_HL3 EXACTLY (LN2, HL=3.0; good=NP_R≥15 & post_ret notna) from `earnings_events_classified.csv`; gate NP_R≥15 ∧ prior_n_good≥4 ∧ pa_HL3≥5; entry=Release_Date+5 sessions on global calendar (`bq_cache/ticker/*.parquet`, 3364 sessions); hold=25 sessions (audit-meta L1959). Window 2014-01-01..2026-06-15. Compared concurrent demand vs 12-slot effective cap.
**Result — capacity binds ESSENTIALLY ALWAYS (≫10%):**
- Gated LAG entries in window: 5317. **Concurrent-holdings demand: median 74, mean 76, p90 147** (vs ~12 cap). **92.2% of entries** occur when >12 names are already concurrently held; **51.9% of all sessions** hold >12; peak 210.
- Literal reading (new candidates on a single entry-day >12): 22.0% of entry-days (max 132/day).
- **Robustness on count-scale:** current `earnings_events_classified.csv` was regenerated 2026-07-03 to a broader 1225-ticker universe (rows 2011:1477→2025:4417), so 5317 is ~2.3× the 2026-06-27 harness's 2345 FULL entries. **But even at the conservative harness scale, avg concurrent = 2345×25/3105 ≈ 18.9 > 12.** Direction invariant to CSV version. (Illiquid tail partially fills under LAG's 20%-ADV/5-day model → true tradeable oversubscription somewhat lower than 74, still far above 12.)
- **Current implicit tiebreaker when cash is scarce = SURPRISE** (TIER_PRIORITY LAG_HI 88 > LAG_LO 82, L1028) — higher-surprise names funded first. d_NPR would be an alternative/additional funding-priority key.
**VERDICT: bind ≫10% → do NOT close; PROPOSE d_NPR as a SOFT funding-priority TIEBREAKER (un-coded).** The ~12-name free-cash ceiling is oversubscribed by ~6× (median 74 want-to-hold for ~12), so a selection mechanism is *already materially engaged* — a real place for d_NPR (prefer d_NPR≥0 accelerating-growth names, event-study PASS +1.86pp OOS T+25, job …120256). **CAVEATS (why low-confidence):** (1) the d_NPR **HARD FILTER** form was already 50B-harness REJECTED (job …121416: −1.44pp FULL, destroys IS −2.87pp); a TIEBREAKER (reorder scarce-cash funding, do NOT drop events) is a DIFFERENT, untested form. (2) namecap weight-tilt partner study showed the signal "doesn't translate through the ~12-slot + sizing + dilution" → likely small. **Next step (NOT done here, per dispatch "chưa code"): faithful 50B V2.4 A/B of the TIEBREAKER form (reorder LAG funding priority by d_NPR within/above the surprise tier) vs baseline surprise-only ordering — wire only if OOS CAGR↑ ∧ Calmar↑ ∧ no IS damage.**

### H8b — Foreign-flow data audit (PIT foreign buy/sell net flow by ticker/day, 2014+)
**Method:** searched `bigquery_dictionary.json` + full `tav2_bq.INFORMATION_SCHEMA.COLUMNS` (40 tables) for foreign / nn_ / ngoai / khoi / forbuy / forsell / netflow / flow / buy / sell variants.
**Result: NO foreign-flow columns anywhere in tav2_bq.** Zero matches on foreign/investor-flow names. Only "invest/flow"-adjacent hits are `CF_Invest_*` (cash-flow-from-investing) and `LtInvest_P0` (long-term investments) = financial-statement items, NOT investor flow. `ticker`/`ticker_1m`/`ticker_prune` (174 cols each) carry only OHLCV + TA + fundamentals; no foreign-ownership/flow field.
**VERDICT: CLOSED — foreign-flow data is NOT available in tav2_bq. Backlog item if collection is desired (would need a new ingest source, e.g. HOSE/HNX foreign-trade feed); no build here.**

---

## Wave1/H8a-tiebreaker — LAG within-tier d_NPR fill-reorder (FULL-NAV A/B) — CONDITIONAL PASS, LUMPY (2026-07-05, job `Taylor_20260705_135028`)

**What:** the H8a TIEBREAKER proposal (not the rejected hard filter of line 659). Env `LAG_FUND_DNPR` in `pt_v23_audit_2014.py` (L471/780-806/1056-1058/1660): when a LAG entry-day has more same-tier candidates than free cash allows, **reorder within the tier by `_fund_tb` (d_NPR = accelerating net-profit YoY)** so accelerating names fill first. **Reorder-only inside a tier — never crosses tiers, never drops an event.** OFF-default → combine loop byte-identical baseline (verified). NaN (first event) treated neutral(0).

**Config (contemporaneous):** `LAG_FUND_DNPR=1 BQ_CACHE_THREADS=1 NAV_TOTAL_B=50 ETF_LIQ=custompitg BASKET_WT=namecap BASKET_SELECT=yieldcombo PARK_STATES="3:0.7" AUDIT_END=2026-06-19 $DNA_PYEXE pt_v23_audit_2014.py v23a none postbull 0 edge`. threads=1 pinned. Logs `data/h8a_logs/{baseline,treatment}_h8a.log`; CSVs `..._etfliqcustompitg_wtnamecap.csv` (baseline) / `..._dnprREORDER.csv` (treatment). IS/OOS sliced from `combined_nav` daily (FULL reproduces script print exactly).

| Metric | Baseline (DNPR off) | Treatment (DNPR=1) | Δ |
|---|---|---|---|
| FULL CAGR / Sharpe / MaxDD / Calmar | 27.34% / 1.81 / −17.6% / 1.55 | 28.07% / 1.87 / −17.5% / 1.60 | +0.73pp / +0.06 / +0.1pp / +0.05 |
| IS (2014-19) CAGR / Sharpe / Calmar | 26.74% / 1.81 / 2.01 | 26.52% / 1.82 / 1.98 | **−0.22pp** / +0.01 / −0.03 |
| OOS (2020+) CAGR / Sharpe / Calmar | 27.89% / 1.80 / 1.58 | 29.50% / 1.90 / 1.68 | **+1.61pp** / +0.10 / **+0.10** |

- **Self-check 0 VND both** (BAL/LAG cash-flow identity + final-NAV identity = 0; borrow 0; max gross combined 1.000). Baseline FULL 27.34% == H3-family R3 baseline (byte-identical family confirmed). LAG book final 441.4B → 515.0B; LAG stock events 6692 → 6897 (reshuffle changes which names hold when cash exhausts → compounds over 12y).
- **WIRE-rule literally MET:** OOS CAGR↑ (+1.61pp) ∧ OOS Calmar↑ (+0.10) ∧ IS not materially hurt (−0.22pp CAGR, +0.01 Sharpe = within-noise flat).
- **BUT LUMPY — the trap:** per-year OOS delta = **2021 +12.24pp and 2023 +10.27pp CARRY EVERYTHING**; the other 5 OOS years are net-negative and **2024 gives back −4.68pp**. Drop either 2021 or 2023 (per-year LOO) → OOS edge flips negative. A within-tier fill-reorder firing only under cash scarcity is inherently **order-of-fill dependent** (threads=1 pinned) → a 2-year concentration reads as reshuffle-luck, not a durable signal edge. Same pattern the registry already flags (d_NPR hard-filter line 659; H3 single-year carry).

**VERDICT: CONDITIONAL PASS — do NOT auto-wire on the literal rule. Route to quant-skeptic + explicit per-year LOO (does edge survive dropping 2021 AND 2023?) before any production wiring.** Env kept OFF-default (baseline byte-identical). No production change this job. If it survives LOO+skeptic, deploy as a SOFT within-tier tiebreaker (matches earlier H8a proposal "TIEBREAKER not filter"), never a hard event-drop.

### Wave1/H8a-tiebreaker LOO (leave-one-out) — **CONFIRMED-LUMPY, DO-NOT-WIRE** (2026-07-05, job `Taylor_20260705_143219`)

**Method (ZERO re-run):** recomputed OOS (2020-01-02→2026-06-19) CAGR/Sharpe/Calmar from the two **frozen** DAILY `combined_nav` series (`loo_h8a_dnpr.py`, reads baseline + `_dnprREORDER` CSVs only). Metrics follow `calc_metrics` convention (Sharpe×√252, Calmar=CAGR/|MaxDD|); LOO annualizes by retained trading days ÷ OOS sessions/yr (spy=249.2, constant across subsets so the trt−base delta is method-invariant). No backtest re-run, env OFF-default, no production file touched.

| OOS subset | base CAGR / Calmar | trt CAGR / Calmar | Δ CAGR / Δ Calmar | trt vs base |
|---|---|---|---|---|
| Full (2020+) | 27.89% / 1.58 | 29.50% / 1.68 | **+1.61pp / +0.10** | WINS (reproduces prior) |
| drop 2021 | 17.46% / 0.99 | 17.93% / 1.02 | +0.47pp / +0.03 | marginal win (level collapses ⇒ 2021 dominates level) |
| drop 2023 | 28.97% / 1.64 | 28.96% / 1.65 | **−0.00pp / +0.01** | edge VANISHES (2023 carried the CAGR edge) |
| **drop 2021+2023 (CORE test c)** | **16.43% / 0.93** | **14.90% / 0.85** | **−1.53pp / −0.08** | **trt LOSES** |
| drop 2024 | 28.89% / 1.64 | 31.75% / 1.81 | +2.86pp / +0.17 | wins BIG (removing the giveback year inflates apparent edge — the overfit tell) |

- **CORE test (c) fails:** with both boom years removed, treatment is **strictly worse** than baseline on both CAGR (−1.53pp) and Calmar (−0.08). The entire OOS edge is reshuffle-luck concentrated in 2021+2023.
- **Mirror-image confirmation:** dropping the giveback year 2024 *inflates* the edge to +2.86pp — the classic sign of an unstable, year-dependent effect rather than a durable signal. Drop the good years → edge dies; drop the bad year → edge balloons.
- **MaxDD is inert** (−17.5% vs −17.6% in every subset): reorder-only changes *which* names hold when cash exhausts, not the risk path — the only lever is CAGR, and that lever is 2-year lumpy.

**VERDICT: CONFIRMED-LUMPY-DO-NOT-WIRE.** H8a-tiebreaker LAG_FUND_DNPR closed. The literal WIRE-rule (OOS CAGR↑ ∧ Calmar↑) was met on full OOS but is an artifact of 2021+2023; it does not survive leave-one-out. Env `LAG_FUND_DNPR` stays OFF-default permanently (baseline byte-identical). No production wiring. Matches the registry's standing pattern (d_NPR hard-filter line 659; H3 single-year carry) — a within-tier fill-reorder under cash scarcity is order-of-fill dependent and not a robust edge.

#### Full per-year LOO — year-sensitivity annex (2026-07-05, job `Taylor_20260705_144651`, completeness only)

Per quant-skeptic's optional suggestion at verify time (job `Taylor_20260705_143219`): leave-one-out for **every** individual OOS year, not just the 2021/2023/2024 hand-picked set. Same ZERO-re-run method / same frozen CSVs / same `spy=249.2` convention (`loo_h8a_dnpr_yearsens.py`, reads only the two audit series). **This does NOT change the verdict — it only documents year-sensitivity in full.** Full-OOS edge = **+1.61pp** CAGR; "edge vs full" = how the drop-one-year edge shifts relative to that (negative shift ⇒ dropped year *carried* the edge; positive shift ⇒ dropped year *dragged* the edge down).

| Drop year | base CAGR / Calmar | trt CAGR / Calmar | Δ CAGR / Δ Calmar | edge vs full (Δpp) | reads as |
|---|---|---|---|---|---|
| 2020 | 27.99% / 1.59 | 29.95% / 1.71 | +1.96pp / +0.12 | +0.36 | ≈ neutral |
| **2021** | 17.46% / 0.99 | 17.93% / 1.02 | +0.47pp / +0.03 | **−1.14** | **CARRIES edge (runner-up)** |
| 2022 | 35.04% / 1.99 | 37.38% / 2.13 | +2.33pp / +0.15 | +0.73 | drags edge down |
| **2023** | 28.97% / 1.64 | 28.96% / 1.65 | −0.00pp / +0.01 | **−1.61** | **CARRIES edge (primary — full edge collapses to ~0)** |
| 2024 | 28.89% / 1.64 | 31.75% / 1.81 | +2.86pp / +0.17 | **+1.25** | **biggest DRAGGER (giveback year — edge balloons when removed)** |
| 2025 | 26.41% / 1.72 | 28.59% / 1.95 | +2.18pp / +0.23 | +0.57 | drags edge down |
| 2026 (partial→06-19) | 30.86% / 1.75 | 32.46% / 1.85 | +1.60pp / +0.10 | −0.01 | ≈ neutral |

- **Concentration confirmed at full resolution:** the two edge-carrying years are exactly **2023 (primary, −1.61pp shift)** and **2021 (runner-up, −1.14pp shift)** — dropping either single-handedly guts the edge. Every other year *drags the edge down* or is neutral: **2024 is the biggest single dragger** (+1.25pp shift — remove the 2024 giveback and the apparent edge balloons to +2.86pp), with 2022 (+0.73) and 2025 (+0.57) also dilutive, and 2020/2026 ≈ neutral.
- **Single-year-drop caveat (why the CORE test is a 2-year drop):** dropping 2023 *alone* leaves the edge at −0.00pp (not negative) because 2021 still props up the level; it takes removing **both** 2021+2023 to push trt strictly below base (−1.53pp, core test c above). The two boom years jointly — not either individually — are the whole story.
- **Verdict UNCHANGED: CONFIRMED-LUMPY-DO-NOT-WIRE.** The full 7-year LOO adds resolution, not a reversal: the edge lives in 2 boom years and every non-carrier year is neutral-to-dilutive. No production wiring; env `LAG_FUND_DNPR` stays OFF-default.

---

## Sector #16 — Textile / Garment EXPORT (2026-07-05, job `Taylor_20260705_154537`)

**Framework:** `mike/agents/Taylor/textile_valuation_framework.md` · **Script:** `textile_screen.py` ·
**Artifacts:** `data/textile_{qualityvalue,basket}_monthly.csv`, `data/textile_verdict.json`.
First sector outside the 2026-06-30 15-sector sweep. Distinct economics: **USD revenue (export) / VND cost
(labor) + order-book-driven demand**. Universe (hand-curated, ICB lumps textile+apparel): liquid export core
TCM/TNG/MSH/GIL/VGT (ADV>5B); thin tail STK/EVE/ADS/HTG/GMC/VGG. Method: point-in-time monthly, ASOF ≤120d,
T+1, TC 0.1%, threads=1, hold cash when empty. **Self-check 0 VND: PASS** (qualityvalue 1e-6, basket 2e-6).

### FX-sensitivity test — hypothesis REFUTED (the headline)
Dispatch hypothesis: VND depreciation (USD/VND↑) lifts VND-translated export revenue → forward tailwind.
Tested causally (USD/VND 3M/6M momentum at *t* vs `profit_1M/2M/3M`, EVALUATION-ONLY), 17.8k name-days.
**Result is the OPPOSITE and significant:** Spearman(fx6m, profit_3M) = **−0.177** (textile) vs **−0.118**
(whole market). VND_weak regime (fx6m>+1%) → fwd-3M **−0.8%**; VND_strong → **+8.0%**. The "weak-VND-helps-
exporters" thesis is **dominated by the risk-off confound** — USD/VND spikes are a global-tightening proxy
that crushes all VN equity, and textile (high-beta cyclical exporter) gets hit *harder*. **FX depreciation is
NOT a tradeable long signal; it flags macro stress ("size down").** (Fertilizer-2021 pattern: the metric ≠ the
catalyst.) NB: `data/vcb_fx_rate.csv` live feed (Winston 2026-07-05) is forward-monitoring only, not backtestable.

### Backtest (net vs B&H VNINDEX)
| screen | window | net CAGR | Sharpe | MaxDD | Calmar | B&H CAGR | edge |
|---|---|---|---|---|---|---|---|
| **A quality-value** | FULL 14-26 | **−0.78%** | 0.09 | −59.1% | −0.01 | 10.23% | **−11.01pp** |
| A quality-value | IS 14-19 | 2.00% | 0.19 | −29.4% | 0.07 | 8.96% | −6.96pp |
| A quality-value | OOS 20-26 | −3.34% | 0.03 | −44.3% | −0.08 | 11.45% | −14.80pp |
| **B basket EW** | FULL 14-26 | 10.04% | 0.44 | −56.8% | 0.18 | 10.23% | −0.19pp |
| B basket EW | IS 14-19 | 4.32% | 0.28 | −32.5% | 0.13 | 8.96% | −4.64pp |
| B basket EW | OOS 20-26 | 15.76% | 0.56 | −56.6% | 0.28 | 11.45% | +4.30pp |

- **Screen A (quality-value) FAILS** — worse than B&H both IS (−6.96pp) and OOS (−14.80pp). Cash 90/140 months
  (margin-stable quality names rarely *also* cheap-vs-history) → concentrated 1-name whipsaws (2020 caught
  MSH/TCM but they lagged −8.4%; 2022 order-collapse −37.7%). **Not a book.**
- **Screen B (basket)** ≈ B&H CAGR but −57% MaxDD (vs −43%), lower Sharpe. OOS "+4.30pp" is **entirely** 2020
  (+124%) + 2021 (+75%) COVID reopening/PPE order-surge — un-repeatable (2022 −44.7%, 2025 +1.6% vs mkt +44%).
  **High-beta cyclical, not a durable book.**
- **Gate = alpha (as a lens):** GPM-CV(P0..P7)<0.15 + IntCov>1.5 + ROE5Y>0.15 correctly ranks MSH (elite) >
  TCM (margin-stable, ROE now faded <0.15) >> TNG (thin-CMT trap: NPM~0, Debt_Eq 2-4, IntCov<0); ejects GIL
  (CV 0.38), STK (losses), VGT (ROE 0.07), EVE (0.04). **Verify:** MSH CAUGHT 18mo (incl 2020 COVID), TCM
  CAUGHT 33mo (incl 2018-19 IntCov-turn window pre-2020-21 surge), TNG/STK/VGT REJECTED, GIL leaked 11mo
  2021-22 (transiently-stable margin pre-Amazon-loss, documented). Ortho 34% c30V / **1.0%** 8L [SỬA 2026-09-27 · cũ 2% = SỐ THEO BUG chiều sort]; median ADV 15.8B.

### Verdict: **LENS, not a BOOK** (sweep Rule 3 holds). Do NOT wire a textile sleeve.
Durable artifacts: (1) FX thesis refuted — don't size up on VND weakness. (2) GPM-CV+IntCov+ROE gate = a
single-name evaluation lens. (3) **MSH = the one genuine quality compounder** (ROE5Y 25-34%, IntCov 8-60),
buy-and-hold-on-weakness (like DHG pharma; timing destroys it) — and **cheap-vs-own-history right now**
(2026Q1: PE 6.5 < PE_MA1Y 7.6, PB 1.78, ROE5Y 24.9%). No HPG/DGC/MWG-style catchable compounding book exists.

---

## Sector #17 — Livestock / Animal-Feed (HOG CYCLE) (2026-07-05, job `Taylor_20260705_160724`)

**Framework:** `mike/agents/Taylor/livestock_valuation_framework.md` · **Script:** `livestock_screen.py` ·
**Artifacts:** `data/livestock_{troughbuy,basket}_monthly.csv`, `data/livestock_verdict.json`,
`data/livestock_prices.csv` (full-ticker panel — prune cache stale for BAF/HNG). Second sector outside the
2026-06-30 sweep. A genuine **protein/hog commodity cycle** (opposite of defensive F&B #10): margins swing on
hog price (supply, ASF disease) vs imported feed cost. **P/E goes NEGATIVE at the trough** (DBC 2023Q1 PE −19.8,
2023Q3 −87.1) → value on **P/B-trough + margin-turn**, not P/E. Universe (hand-curated): liquid core
DBC/BAF/HAG/HNG (ADV>5B); thin tail MML/VLC/VSN/APF/HKB/AGM (<3B). Aquaculture (VHC/ANV/MPC) deliberately
excluded (export-FX cycle = textile #16 story). Method: point-in-time monthly, ASOF ≤120d, T+1, TC 0.1%,
threads=1, hold cash when empty. **Self-check 0 VND: PASS** (troughbuy 0.0, basket 0.0).

### Hog-cycle signal test — SIGNAL CONFIRMED (the headline; contrast with textile's refuted FX)
No hog-price field in BQ → GPM as cycle proxy. Causal, 22.4k name-days. Mean forward return by regime:
`trough_up` (PB<MA1Y AND GPM turning up) = **+8.3% fwd-3M** vs `rich_down` +1.1% vs `mixed` +0.4%. BUT the
work is the **margin inflection**, not the cheap multiple: Spearman(GPM_turn, profit_3M) = **+0.117**, while
`pb_rel` alone = **+0.002 ≈ whole-market −0.003** → **P/B-trough alone is a value trap** (steel lesson).
**Rule: buy hog names only when margin is turning up off a trough (GPM_P0>GPM_P4) AND cheap-vs-history.**

### Backtest (net vs B&H VNINDEX)
| screen | window | net CAGR | Sharpe | MaxDD | Calmar | B&H CAGR | edge |
|---|---|---|---|---|---|---|---|
| **A trough-buy** | FULL 14-26 | **10.07%** | 0.46 | −27.0% | 0.37 | 10.27% | −0.19pp |
| A trough-buy | IS 14-19 | 10.41% | 0.53 | −7.2% | **1.45** | 8.96% | **+1.45pp** |
| A trough-buy | OOS 20-26 | 9.76% | 0.43 | −27.0% | 0.36 | 11.51% | −1.75pp |
| **B basket EW** | FULL 14-26 | **−1.30%** | 0.17 | **−82.9%** | −0.02 | 10.27% | −11.57pp |
| B basket EW | IS 14-19 | −20.61% | −0.37 | −80.9% | −0.25 | 8.96% | −29.57pp |
| B basket EW | OOS 20-26 | 20.99% | 0.63 | −54.3% | 0.39 | 11.51% | +9.48pp |

- **Screen A trough-buy ≈ B&H CAGR (−0.19pp) at HALF the DD (−27% vs −43%)**, IS +1.45pp / Calmar 1.45. But
  holds **cash 121/151 months** (margin-turn rarely fires; 30 mo in market, median **1 name**) → edge is
  **extremely lumpy** (DBC 2018 +98.7pp, 2020 ASF +50.8pp, 2023 +18.7pp; cash through 2016/17/21 bulls; 2026
  −22.6pp). **Valid single-name timing LENS, not a book** (OOS −1.75pp — Wave1/H8a boom-year-lumpiness lesson).
- **Screen B basket un-investable** — **−82.9% MaxDD**, FULL −1.30% CAGR (HAG near-default + HNG losses
  2015–19); OOS "+9.48pp" is entirely the 2020-21-23-24 hog up-cycles.
- **Verify:** DBC CAUGHT 14mo incl 2019Q4→2020 pre/into-ASF (PB 0.68<MA1Y 0.75) → the explosion · BAF leaked
  9mo 2023 (post-IPO multiple deflating PB 5.4→1.5 misread as cheap; later ejected by CF_OA_3Y<0 — honest
  documented leak, like GIL) · HAG 6mo/HNG 3mo. Ortho 33% c30V / **0.0%** 8L [SỬA 2026-09-27 · cũ 12% = SỐ THEO BUG chiều sort]; median selected ADV **56.9B**.

### Verdict: **LENS, not a BOOK** (sweep Rule 3 holds). Do NOT wire a livestock sleeve.
Durable artifacts: (1) **Hog-cycle entry signal is REAL** (vs textile FX refuted) — but the **GPM-turn
(IC +0.117), not the P/B-trough (IC +0.002 ≈ market), carries it**; buy on margin-inflection-off-trough only.
(2) **DBC = the one catchable name** (HPG-analog: integrated 3F, survives cycle, P/B-trough+GPM-turn entry
works) — but a **cyclical, NOT a secular compounder** (ROE5Y swings 0.11–0.19, IntCov negative 2012–17). It is
timed cyclical-trough-trading, not a hold. (3) **BAF = levered-growth bet** (never cheap on PE, thin margin,
CF_OA_3Y<0) a value screen correctly declines (TNG-analog). **Current read (2026Q1):** DBC cheap-vs-history
(PB 1.03<MA1Y 1.34, PE 6.3) but **GPM-turn NOT firing** (0.17=0.17 flat) + ROE5Y faded 0.11 → **WATCH; buy on
next confirmed GPM turn-up, not the cheap multiple alone.** No MWG/DGC/HPG-style compounding *hold* exists here.

## Hog price → GPM leading-indicator test (DBC/BAF) — 2026-07-06 (job Taylor_20260706_014930)
Follow-up to livestock #17: real weekly hog feed now exists (`data/hog_price_vn.csv`, Winston; North 2019+,
Central/South 2024+). Q: does the weekly hog price LEAD reported quarterly GPM (early-warning vs waiting for the
financial statement)? Script `mike/agents/Taylor/hog_gpm_leadlag.py`. North (Bắc) series (DBC is North-based),
quarterly mean, PIT (hog-quarter known ~30–45d before GPM `Release_Date`). Spearman, DBC 25–29q / BAF 17–19q.

**Verdict: YES — hog-price TURN is a genuine leading/coincident indicator for GPM (economically sound, not FX
noise), but ONE-SIDED (misses feed cost) → EARLY-WARNING overlay, NOT a standalone forecast or GPM-turn
replacement.**
- DBC `hog_yoy` vs `GPM_P0−GPM_P4`: **+0.45 (L0, ~45–90d mechanical early read), +0.55 (L1), +0.68 (L2 peak)**;
  hog level vs GPM level +0.50→+0.62. **Turn-sign agreement 76% (L0) / 71% (L1)** — hog rolls first, GPM follows.
- BAF (purer pure-play) tighter contemporaneous: hog-lvl vs GPM-lvl **+0.76**, hog_yoy vs GPM-turn +0.60/+0.62.
- **QoQ useless (sign 50%)** — quarter-avg too smooth QoQ; only the **YoY transform** carries signal.
- Cycle consistency: 2019–20 ASF (hog +65→96% ↔ GPM-turn +0.036→0.122), 2021 roll-over (hog neg 2021Q2 → GPM
  neg same q, ~5wk before 2021-08 filing), 2024 recovery. 2025→26: hog_yoy neg 2025Q3–Q4 → GPM rolled over
  2026Q1 (0.184→0.170), lead ~1–2q as predicted.
- **CAVEAT (2022):** hog recovered (+16→21%) but GPM-turn stayed −0.083→−0.112 (corn/soy feed spike) → hog =
  half the spread; necessary-not-sufficient. Small-sample, North-only history, no hard IS/OOS; exact lag (L1–2)
  = supportive-not-proven (YoY autocorr); the **76% L0 turn-sign match is the solid mechanically-guaranteed part.**
- **NOW (data ≤2026-06-27):** North hog 2026Q2 = 66,113 (**yoy −2.5%, qoq −5.9%**, faded from Q1 70,230) →
  indicator DOWN → DBC 2026Q2 GPM (files ~late-Jul) flat-to-soft, **no inflection imminent → WATCH holds** (now
  confirmed a quarter EARLY by hog, independent of the financial statement). No early buy-trigger.
- **Rule added (Part 7, overlay only):** Amber = `hog_yoy` turns positive/rising off trough → WATCH→ARMED
  (fires ~1q early); Green = reported `GPM_P0>GPM_P4` still required to act (feed-cost can veto, 2022); feed
  stale → no amber, fall back to pure GPM-turn. RESEARCH-only, no production change.

## Hog−FEED margin-spread proxy (completes the GPM signal) — 2026-07-06 (job Taylor_20260706_022555)
Follow-up to the hog leading-indicator test above: Winston built the feed side (job Winston_20260706_021459) —
`data/maize_monthly.csv` + `data/soybean_meal_monthly.csv` (World Bank Pink Sheet, USD/mt, monthly 2006-04+).
Q: does `spread = hog − feed_cost` explain GPM BETTER than hog alone, and does it FIX the 2022 false-positive
(hog recovered but GPM stayed deeply negative because corn/soy spiked)? Script `mike/agents/Taylor/hog_feed_spread.py`.
**Unit-safe:** feed (USD/mt) & hog (VND/kg) never mixed in levels — all YoY / rolling-z. Feed basket = physical-
tonnage-weighted $/mt of the pig-feed mix, base **corn:sbm 60:40** (sensitivity 50:50 & 70:30). `spread_yoy =
hog_yoy − feed_yoy`, tested at feed_lag 0 & 1q (imported-feed inventory pass-through). DBC 25q, BAF 17q. Self-check
n/a (correlation study, no NAV sim). 0 look-ahead (hog+feed of quarter Q known before GPM_Q `Release_Date`).

**Verdict: feed overlay is a REAL value-add — but ONLY for DBC (integrated 3F). BAF (pure farmer) REFUTED.**
- **DBC:** hog-alone corr(GPM-turn) +0.445 / sign-agree 76% → **spread_yoy feed_lag=1q +0.617 / 84%** (spread_z
  +0.637). Weight-robust: corr +0.512→+0.522, sign-agree 76→80% across 50:50 / 60:40 / 70:30.
- **THE 2022 TEST PASSED (the point):** hog-alone WRONGLY said margin-UP 2022Q3/Q4 (hog_yoy +15.7%/+20.5%);
  spread correctly said DOWN (feed_yoy +16.9%/+24.0% → spread −1.1%/−3.5%) matching actual GPM-turn −0.083/−0.112.
  Both quarters flip WRONG→OK. Feed clearly outran hog → margin clearly fell = arithmetic, not a fitted lag → the
  **non-overfit, mechanically-solid part of the finding.** (One new near-flat miss: 2023Q2 spread +13% vs turn
  −0.012.)
- **BAF: overlay HURTS** — sign-agree 76%→59%, corr +0.598→+0.407. Pure-play farmer margin maps directly to hog;
  world feed adds noise not signal (different sourcing). **→ feed overlay is DBC-only; BAF keeps hog-alone.**
- **Caveats:** small n (DBC 25q/BAF 17q); world feed ≠ DBC delivered input cost (FX/hedge/milling/inventory — the
  corr-max feed_lag=1q is itself a crude inventory-lag proxy); no hard IS/OOS. Exact +0.617 = supportive; the 2022
  fix = proven.
- **NOW (data ≤2026-06-27):** spread MORE cautious than hog-alone. 2026Q2 hog_yoy −2.5% AND feed_yoy turned back
  UP +10.1% (maize+sbm bottomed 2025Q3, recovering) → **spread_yoy −12.6%, most negative since 2023** → cost side
  now adding to the squeeze. **Reinforces WATCH a notch harder; no up-inflection; DBC WATCH holds.**
- **Rule upgrade (Part 8):** DBC Amber now = `spread_yoy` (hog_yoy−feed_yoy, feed lag1, 60:40) turns positive &
  rising off trough (won't arm on a hog rally a feed spike is eating — the 2022 trap). Green unchanged (reported
  `GPM_P0>GPM_P4` required to act). BAF keeps Part-7 hog-alone. Fail-safe: feed/hog stale → hog-alone → pure
  GPM-turn. RESEARCH-only, no production change.

## Construction contractors (civil/industrial EPC) — sector #18 — 2026-07-06 (job Taylor_20260706_033659)
Framework `mike/agents/Taylor/construction_valuation_framework.md`; screen `construction_screen.py` →
`data/construction_{arquality,basket,pbtrough}_monthly.csv` + `data/construction_verdict.json`. Universe (hand-
curated, liquid ADV-2024+>5B): CTD VCG HBC FCN LCG C4G HTN DPG VC3 DC4 G36. EXCLUDES BOT-toll asset-owners
CII/HHV/CTI/PC1 (→ rating_8l D&A_HEAVY) + telecom-infra CTR (ICB trap) + RE developers (sector #3). Monthly EW,
TC 0.1%, hold-cash-when-empty, ASOF financials (STALE≤120d), threads=1. **Self-check 0 VND PASS** (arquality 0.0,
basket 4e-6, pbtrough 3e-6). IS 2014-19 thin (liquid breadth only from ~2019: C4G/HTN'19, G36'20, DC4'21).

**VERDICT: LENS, NOT A BOOK (Rule 3). No watchlist buy candidate. Deliverable = a RISK/EXCLUSION framework.**

**PART 1 signal test** (Spearman IC vs fwd profit_1M/2M/3M, eval-only; 25,341 name-days):
- **`pb_rel`=PB/PB_MA1Y (trough proxy): IC(3M) −0.065 WRONG-SIGNED** — cheaper-vs-history → WORSE fwd return =
  the P/B-trough TRAP. **20× more negative than whole-market baseline (−0.003)** → sector-specific, sharper than
  steel. `dso_chg` −0.030 (correct sign, weak). `ar_rev` +0.002 (noise; AR level is structural). **`cfoa`=CF_OA_P0
  +0.052 = the ONLY reliably correct-signed factor** (cash-generative outperform), but weak.
- Regime mean fwd-T60: clean 5.5% / mixed 6.3% / stressed 3.8% (n 2754/7112/15475) → quality gate avoids the worst
  tercile, does NOT beat mixed → **edge is risk-reduction, not return.**

**PART 2 backtests** (Full 2014-2026 / OOS 2020-26 edge vs B&H VNINDEX):
| Screen | Full CAGR | Full MaxDD | Full Calmar | OOS edge | Months held | Read |
|---|---|---|---|---|---|---|
| A — AR-quality (cheap ∧ CF_OA>0 ∧ CF_OA_3Y>0 ∧ DSO_P0≤DSO_P4·1.15 ∧ IntCov>1.5 ∧ DE<2.5) | 3.1% | **−18.0%** | 0.17 | +0.2% CAGR (≈flat), −11.2pp | **25/148 (cash 84%)** | RISK FILTER not a book |
| B — sector basket (EW beta) | 15.0% | **−62.7%** | 0.24 | −3.1pp, Sharpe −0.20 | 147/148 | pure high-beta; Calmar=B&H |
| C — naive P/B-trough (no quality gate) | 1.3% | **−70.4%** | 0.02 | −9.8pp | 134/148 | the documented TRAP |

**Counterfactual (the point):** Screen A **REJECTED HBC through the entire 2022-24 crisis (0 months)**; Screen C
(naive value) **walked into HBC Oct-2022→Apr-2023 = INTO the −1.2T loss + equity wipeout**. Screen A distinct picks
ever = {VCG,LCG,FCN,DPG} (never HBC, never CTD). Ortho vs custom30V 4% / 8L-top25 **0.0%** [SỬA 2026-09-27 · cũ 16% = SỐ THEO BUG chiều sort]; median sel ADV 32B.

**HBC crisis anatomy + early-warning (confirmed):** the tell fired ~3q before the 2022Q4 −1,202B loss = **CF_OA_P0
persistently NEGATIVE while P&L still showed profit (2022Q1-Q3), Debt_Eq already >3 & rising** (POC profit =
fictional receivables, Carillion-UK-2018 parallel). P/B a DOUBLE trap: cheap-P/B (0.84-1.03) led into the wipeout,
then P/B mechanically SPIKED to 5.5 mid-crisis as equity collapsed (DSO 139→386, Debt_Eq 3→162). **Read distress via
CF_OA + leverage trend + DSO *trend*, never P/E (POC noise: CTD PE swung −65.6→+140→+322) or P/B.**

**⚠️ LIVE 2026 finding — HTN (Hưng Thịnh Incons) = HBC-repeat in progress.** 2026Q1: DSO **2,425d** (was 1,485 yoy),
AR/Rev **49×**, PE −114, DE 3.66 — receivables collapse tied to a stressed captive developer. **P/B 0.46 is the trap,
not a value entry. AVOID.** HBC still stressed (DSO 473 rising, DE 7.14). No construction name is a catchable
compounder; best discretionary action = WATCH VCG/CTD for a cash-confirmed working-capital turn (tactical, DT5G-gated,
small), never a core sleeve. **Not wired; production untouched.**

## State-Owned-Enterprise (SOE) GOVERNANCE archetype — sector #19 — 2026-07-06 (job Taylor_20260706_040038)
Framework `mike/agents/Taylor/soe_governance_framework.md`; screen `soe_governance_screen.py` →
`data/soe_{broad,privpeer,cashcow}_monthly.csv` + `data/soe_governance_verdict.json`. **NOT a sector — a
cross-cutting GOVERNANCE NOTE** (like 5F moat): state-controlled names (state>50%/de-facto) scattered across
already-screened sectors (GAS/PLX energy#9, POW/NT2 power, VCB/CTG/BID banking, BVH insurance). No BQ ownership
field → state% hand-curated from public structure. Monthly EW, TC 0.1%, ADV≥10B gate, hold-cash-when-empty,
ASOF financials (STALE≤120d), threads=1. **Self-check 0 VND PASS** (broad 4e-6, privpeer 7e-6, cashcow 2e-6).

**VERDICT: GOVERNANCE LENS, NOT A BOOK and NOT a gate (Rule 3). State ownership = a mild return DRAG + a risk
lens; it does not select, does not discount-harvest. Do NOT wire.**

**PART 0 — FLOAT SIGNATURE (the one cleanly-measurable feature):** annual share turnover = ΣVolume/OShares (2024-25).
SOE median **0.181** vs private **0.443** (~2.4× thinner). **Spearman(state%, turnover) = −0.51** (monotone: more
state → thinner float). Most float-starved = the high-lock flagships **ACV 0.040 · VCB 0.105 · GAS 0.115 · VEA 0.117
· BID 0.124.** Liquid EXCEPTIONS (retail favorites, deep-enough public float): POW 0.691, NT2 0.650, VNM 0.428,
PLX 0.406 → "SOE=illiquid" is true for high-lock flagships, NOT universal.

**PART 1 — SIGNAL TEST (Spearman IC vs fwd profit_1M/2M/3M, eval-only; 63,679 name-days, 25 names):**
- **`state_pct` IC(3M) −0.034 (mildly NEGATIVE)** — governance is a small forward drag, not a factor. Mean fwd
  T+60 **SOE 3.16% vs PRIV 4.25%** (~1pp/quarter drag, consistent at T+20/40/60).
- `turnover` +0.019, `DY` +0.027 ≈ zero (liquidity/yield don't rescue). `PB` −0.174 = generic value factor, NOT
  SOE-specific. `pb_rel` −0.052 weak.

**PART 2 — VALUATION DISCOUNT REFUTED (SOE vs private, same sub-sector, 2014+ avg):** flagship trades PREMIUM,
not discount. power SOE/PRIV PB **1.02×**, banks **1.33×**, insurance **2.12×** (BVH). Index-heavyweight state
flagships (VCB/BVH/GAS/SAB PB5.8/VNM PB6.2) earn a scarcity/blue-chip premium that outweighs the governance+float
discount. **No "buy cheap SOE" edge** — a cheap-PB SOE is cheap for a policy/cyclical reason.

**PART 3 — BACKTESTS (Full 2014-2026 / OOS 2020-26 edge vs B&H VNINDEX):**
| Basket | Full CAGR | Sharpe | Full MaxDD | OOS edge | Read |
|---|---|---|---|---|---|
| A — SOE-controlled broad (GAS/PLX/POW/NT2/BSR/VCB/CTG/BID/BVH/VNM) | 9.45% | 0.48 | −48.1% | +0.06pp | lags B&H −0.78pp, worse Sharpe/DD |
| B — private-peer matched (REE/HDG/GEG/ACB/MBB/TCB/VPB/HDB/BMI/QNS) | **14.50%** | 0.69 | −49.4% | **+9.79pp** | control group CLOBBERS SOE, same sectors |
| C — SOE high-DY cash-cow (GAS/PLX/POW/NT2/BSR/PPC) | **4.53%** | 0.30 | **−58.2%** | +0.44pp | IS −11.67pp, Calmar 0.08 |

**INCOME-TRAP proof (C):** price-only CAGR 4.53% **+ ~4.5pp/yr gross div ≈ 9.0% total-return, STILL lags B&H
10.23%** with −58% DD → the "stable high dividend" does NOT compensate for price stagnation. **A-vs-B (9.45% vs
14.50%, same sectors) = state control is a ~5pp/yr realized drag** (directional — B carries more high-beta banks;
but A & C each lag B&H independently, no matching assumption needed).

**Policy case studies (qualitative event layer):** PLX 2022 (fuel price-ceiling losses in a record-oil year —
policy caps upside); POW/NT2 (EVN single-buyer administered PPA — margin policy-set); SAB 2017 (state divested
53.59% → ThaiBev at premium — event windfall); VCB/CTG/BID (SBV forced stock-div + retention for CAR — dividend
policy INVERTED vs cash-cow story); GAS/VEA (PVN/MoIT pull cash up — genuine budget-payout cash-cows); VNM (SCIC
~36% divestment overhang = structural seller). **5 governance rules → sector_watchlist_framework.md Section 2.
No buy watchlist add, no exclude-list add** (flagships handled by their own sector frameworks). Production untouched.

---

## Sector #20 — HOLDING COMPANY / CONGLOMERATE SOTP (Taylor_20260706_042831, 2026-07-06)
**LENS-NOT-BOOK — a VALUATION METHOD (SOTP), not a sector, not a gate.** Files: `holdco_sotp_screen.py`,
`mike/agents/Taylor/holdco_sotp_valuation_framework.md`, `data/holdco_{all,discount}_monthly.csv`,
`data/holdco_sotp_verdict.json`. Self-check 0 VND PASS (all 0e0 / discount 0e0), threads=1, walk-forward
IS(2016-19)/OOS(2020-26). Universe = 4 listed parents with BQ-measurable listed subs.

**coverage = ParentMarketCap / Σ(stake × listed-subsidiary MarketCap)**, MC = unadjusted Price × OShares(ASOF).
Stakes = public economic stakes held constant (documented limit; level sensitive, trend/signal-sign invariant).

**PART 0 — SNAPSHOT (2026-06-26): a clean PREMIUM/DISCOUNT split driven by what the UNLISTED part carries.**
| Parent | Parent MC | Listed-stake val | coverage | reading |
|---|---|---|---|---|
| VIC | 1,757tn | 432tn (VHM 64.9%) | **4.07×** | +307% PREMIUM (VinFast optionality) |
| GVR | 128tn | 8.7tn (PHR+DPR+TRC) | **14.8×** | +1376% PREMIUM (landbank; listed subs only ~7% of cap) |
| MSN | 104tn | 149tn (MCH 68%+TCB 15%) | **0.70×** | −30% DISCOUNT (holdco leverage 1.8-2.9 + complexity) |
| GEX | 27tn | 35tn (VGC 50%+GEE 79%) | **0.77×** | −23% DISCOUNT (classic holdco) |

**PART 1 — blended parent multiples are a lie:** VIC NPM went NEGATIVE 2022 (VinFast) vs VHM +0.30-0.50;
VIC Debt_Eq 3.0→6.7, PB 11.3 (option value) vs VHM PB 2.3. Cannot value VIC on any consolidated ratio.

**PART 2/4 — the discount does NOT mean-revert; deep discount is a TRAP (thesis REFUTED):**
- coverage is a TRENDING series: trend-vs-time MSN −0.68 / GEX −0.62 (secular de-rating), GVR +0.55
  (premium re-rating); AR(1) half-lives 51-259d. Emerging-market discount that never closes.
- pooled Spearman(own-history coverage-z, fwd profit_1M/2M/3M) = **+0.073/+0.054/+0.036** — WRONG-SIGNED for
  the thesis = premium-MOMENTUM not discount-reversion. Buying deep discount predicts WORSE returns.
- DISCOUNT-TILT basket (hold deepest-own-discount half) **LOSES**: Full CAGR 4.5% vs naive EW-all 14.0%,
  DD −57.6%, Full edge −8.1pp. Even naive EW-all "+1.4pp Full" is 100% OOS-luck (IS 2016-19 −19.1pp /
  OOS 2020-26 +16.2pp = VIC+GVR run-up), fails per-year-LOO.

**PART 3 — premium = optionality that deflates violently in CRISIS:** GVR coverage 14.7× (BULL) → 7.2×
(CRISIS). A premium holdco = a long unlisted call option, higher downside beta than its listed NAV; size as
optionality. Discount widening is name-specific (MSN coverage RISES in BEAR — defensive MCH), no universal law.

**VERDICT: valuation-DIAGNOSTIC LENS, not a book, not a gate — DO NOT WIRE** (N=4, discount is a trap, edge is
OOS-luck). Use SOTP to understand what you pay for (listed NAV vs unlisted burn/landbank) + size optionality/
leverage risk; never trade the discount. No buy-watchlist or exclude-list changes. Production untouched.
Added as cross-cutting overlay #20 to `sector_watchlist_framework.md` Section 2 (after SOE overlay #19).

---

## Technical-stabilization filter on WATCH universe (job Taylor_20260706_054234, 2026-07-06) — RESEARCH-ONLY, REFUTED as return filter

**Question (distinct from refuted momentum):** does a "downtrend has STOPPED/stabilized" technical
confirmation improve forward return / avoid deeper drawdown when added on top of the WATCH universe
(cheap-vs-history + quality gate), vs plain WATCH alone? Not "buy strength" (mom200 IC~0.002, already
refuted) — the opposite: filter OUT falling knives (cheap but still dropping).

**Setup** (`technical_stabilization_test.py`, threads=1, point-in-time, 2014-2026):
- WATCH base (proxy for rating<=3 / BUY-NOW): golden floor `ROE_Min3Y>=0 & CF_OA_5Y>0` + cheap
  `pb_z=(PB-PB_MA5Y)/PB_SD5Y<=-0.3` + liquid `Trading_Value_1M_P50>=3bn`. **118,395 daily events / 328 tickers.**
- Stabilization flags (all use current/past fields only): `rsi_bounce` (D_RSI>D_RSI_Min3M+0.05),
  `cmb_notbear` (D_CMB>=0), `price_off_low` (C_L1M>=1.05), `reclaim_ma50` (Close>=MA50),
  `combo_rsi_px`, `combo_ma_cmb`; neg-ref `near_1m_low` (C_L1M<=1.02 = still pinned at 1M low).
- Outcome profit_1M/2M/3M (eval only). Falling-knife = forward 40-sess min-drawdown <=-10% / -20%.
- Honest unit = monthly-cohort spread (daily WATCH rows autocorrelated); t over ~140 monthly obs; IS/OOS split.

**RESULT — stabilization HURTS return, only cuts the deep-DD tail (insurance, not alpha):**

*Return spread (flagged − not-flagged), monthly-cohort:*
| flag | profit_1M FULL (t) | IS / OOS 1M | median-robust 1M (t) |
|---|---|---|---|
| rsi_bounce | **-1.50% (t-4.3)** | -1.17 / -1.80 | -1.77% (t-5.4) |
| cmb_notbear | **-1.51% (t-3.9)** | -1.24 / -1.73 | -1.78% (t-4.7) |
| combo_ma_cmb | -0.86% (t-2.1) | -0.34 / -1.33 | -1.33% (t-3.5) |
| reclaim_ma50 | -0.79% (t-2.0) | -0.25 / -1.29 | — |
| price_off_low | -0.46% (t-1.5) noise | — | — |
| **near_1m_low (STILL falling)** | **+0.55% (t+1.7)** | +0.43 / +0.66 | **+0.94% (t+3.2), hitM 62%** |

- Every stabilization flag has NEGATIVE-to-zero forward-return spread, robust to outliers (median==mean)
  and NEGATIVE in BOTH IS and OOS for rsi_bounce/cmb_notbear (t=-3 to -5). Waiting for stabilization
  FORFEITS the mean-reversion premium that IS the cheap-universe edge.
- The negative reference (`near_1m_low` = the still-falling knife) has POSITIVE spread (+0.94%, t+3.2,
  62% of months) — within an already cheap+quality universe, the MORE beaten-down / still-falling names
  earn MORE forward return. Classic VN mean-reversion; "wait for it to stop falling" = buy higher, earn less.
- Per-year LOO (combo_ma_cmb, profit_2M): +6.1%(2017) but -7.7%(2022)/-4.7%(2026)/-2.7%(2020) — sign
  scattered, no durable edge = noise, not signal.

*Falling-knife (fwd 40-sess drawdown) — the ONE real effect:*
| flag | %dd<=-10 f/nf | %dd<=-20 f/nf | mean dd f/nf |
|---|---|---|---|
| rsi_bounce | 28.3 / 33.5 | 9.1 / 13.2 | -7.62 / -9.02 |
| cmb_notbear | 28.5 / 34.8 | 9.4 / 13.9 | -7.71 / -9.13 |
| combo_ma_cmb | 28.1 / 29.7 | 8.1 / 11.1 | -7.45 / -8.12 |

- Stabilization genuinely trims the DEEP-drawdown tail (dd<=-20%: ~13% → ~8-9%). But it trims the RIGHT
  tail too (net return negative). Textbook insurance: lower left tail + lower right tail + net cost.

**VERDICT:** (1) NO technical-stabilization filter improves walk-forward forward RETURN; rsi_bounce /
cmb_notbear are significantly NEGATIVE (t≈-3 to -5, IS+OOS), the rest noise. (2) DO NOT add as a WATCH→BUY
return filter — keep WATCH→BUY on fundamentals as-is. (3) The only real effect is deep-drawdown-tail
reduction = a RISK GATE (insurance, costs return), same profile as DT5G — NOT wired, not requested for
wiring; a risk observation only, un-vetted vs DSR/multiple-testing. Mirrors & extends the momentum-refuted
result: in VN, buying cheap-and-still-falling beats waiting for the bounce. Artifact:
`data/technical_stabilization_events.parquet`. sector_watchlist_framework.md intentionally NOT touched.

---

## sector_lens_monitor.py — Group-A watchlist 6-state monitor (job Taylor_20260706_062405, 2026-07-06)

RESEARCH/MONITOR tool (read-only), NOT a backtest and NOT a production selector. Builds Section 7
("Harvesting Workflow Proposal") of `mike/agents/Taylor/sector_watchlist_framework.md`, user-approved.
Reads BQ DuckDB cache (`data/bq_cache/`, threads=1) latest `ticker` row (PE/PB/EVEB/PE_MA5Y) + latest
`ticker_financial` row (fundamentals + PE_MA1Y/PB_MA1Y/GPM_P0..P7) + latest `vnindex_5state_dt5g_live`
state + on-disk hog/feed feeds (DBC overlay). Evaluates each name against its OWN `*_framework.md`
entry condition (formulas NOT re-invented) → one of 6 states: EXCLUDED / RICH_WAIT / WATCH / ARMED /
BUY(STRONG|ACCUMULATE) / STALE. Writes `data/sector_lens_status_<date>.csv` (history) + diffs vs prior
file → alerts ONLY on a state transition. Fail-safe: stale row/feed → HOLD last status (never fabricate).

**Baseline run 2026-07-06** (DT5G=BULL/3; hog-feed spread_yoy −0.126, hog↓/feed↑ not supportive) —
all 16 names reproduce the documented Section-0/1 statuses:
| State | Names |
|---|---|
| BUY·ACCUMULATE | FPT, MBB, ACB, HDB, TCB, CTR(9.9 mid-bucket), SSI, VCI, PVT, HAH, MSH, DHG |
| WATCH | DBC (value ✓, GPM-turn ✗, spread not supportive), VND (fails ROE inflection) |
| RICH_WAIT | VCB (PB 2.19 ≥ justPB 1.93, archetype-B) |
| EXCLUDED | HCM (PB 2.02 ≥ 1.8 euphoria cap) |

Self-checks PASS: (a) 16/16 match known states; (b) transition diff fires correctly on a synthetic
prior (FPT RICH_WAIT→BUY, DBC ARMED→WATCH); (c) STALE fail-safe holds prior status & is excluded from
the transition-alert list (data-outage ≠ state change). **CTR** is the only lens with a STRONG tier
(EVEB<9); it currently prints ACCUMULATE. **MSH** GPM-CV=0.178 > nominal 0.15 (rising-margin artifact) —
CV used as elite-ranking context per framework line 139, NOT a hard exclude (documented; flag for user if
a strict hard gate is ever wanted). No cron yet — run by hand; Mike to schedule after a few stable runs.
Production untouched (custom30V/BAL/LAG/rating_8l.py unchanged).

---

### STRONG-tier (screaming-buy) calibration — Group-A sector lenses (job Taylor_20260706_070219, 2026-07-06)

`sector_strong_threshold.py` — RESEARCH-ONLY. Defines a quantified STRONG tier (vs default ACCUMULATE)
for the Group-A sectors that previously had none (only CTR had EVEB<9). **Method** (same as CTR<9): pool
the ICB universe (single-name histories too thin), apply the live monitor gate, split the ACCUMULATE-
eligible population by DEPTH into quintiles, measure forward return (profit_1M/2M/3M, EVAL-ONLY), weekly-
sampled to cut overlap, walk-forward IS(2014-19)/OOS(2020-26). STRONG justified ONLY where a real step-up
survives OOS; smooth/no-break/sign-disagreement → NO STRONG (do not fabricate a line).

| Sector | STRONG line | Evidence (depth Q5 vs Q1-Q4) | Verdict |
|---|---|---|---|
| **Banking** (8355) | **discount ≥ 0.45** (PB≤0.55×justPB) | Q5 disc≥0.46: fwd-1M **+3.7%** / 3M **+11.8%** / hit **69%** vs ~+1.6%/+5%/54%. OOS confirms (+3.68%/1M, hit 69%) | ✅ **ADD** — clean OOS-surviving step |
| **Tech/FPT** (9537) | **PE < PE_MA1Y×0.75** (depth≥0.25) | Q5 best in BOTH IS (+3.5%/1M, hit 83%) & OOS (+7.3%/3M); framework's named 2018/2022-23 entries all sit at depth 0.25-0.29 | ✅ **ADD** — thin sample, corroborated-by-episode |
| **Securities** (8777) | **PB < 0.75** (already DT5G-gated) | ALL step Q3→Q4 at PB≈0.75 (2.1→4.5%/1M); Q4 holds both IS(+3.3%)&OOS(+3.5%); Q5/PB<0.42 huge OOS(+9.3%) but weak IS → robust line=0.75 not deeper | ✅ **ADD** — OOS-loaded, crisis-only trigger |
| **Textile/MSH** (3763) | — | IS best = MIDDLE bucket (+3.4%); Q5 weak IS (hit 36%) but best OOS → sign disagreement at extreme | ❌ **NO STRONG** — no break to trust; ACCUMULATE-only |
| **Pharma/DHG** (4577) | — | depth-return FLAT (Q1 ≈ Q5 both regimes; Q1 often best) | ❌ **NO STRONG BY DESIGN** — data confirms buy-and-hold anchor, timing adds nothing |
| **Logistics/PVT+HAH** (2777/2773) | — | deepest bucket UNDERPERFORMS IS (middle pays best); OOS non-clean | ❌ **NO STRONG BY DESIGN** — high-beta tactical, don't size up "cheaper still" |

**Live read 2026-07-06:** exactly ONE name hits a STRONG line — **FPT** (PE 12.4 < 0.75×PE_MA1Y 14.0),
a 2018/2022-class deep entry; flips ACCUMULATE→STRONG in the monitor. Banking tops at ACB 41%/MBB 40%
(<45%); securities all PB≥1.25 (≫0.75). Wired into `sector_lens_monitor.py` (eval_bank/eval_fpt/eval_sec)
+ the 6 `*_valuation_framework.md` docs + watchlist Section 5/table. STRONG here = a NECESSARY-NOT-
SUFFICIENT display conviction upgrade; still routes through Taylor-validate→DollarBill-plan→user→Mafee.
Production untouched (custom30V/BAL/LAG/rating_8l.py unchanged). Note: profit_* are forward-looking
EVAL-ONLY (never a live filter); PE_MA1Y self-rolled 252d from daily PE for the study (STRONG expressed
as a ratio → MA-source washes out).

#### Follow-up robustness (quant-skeptic CONFIRMED → job Taylor_20260706_074228, 2026-07-06)

Two add-ons requested by the verify pass (both display-only; NO threshold VALUE changed, production untouched).
`sector_strong_threshold.py` extended (`tech_universe_check` + `bootstrap_fpt_strong` + `sensitivity_sweep`).

**Việc 1 — Tech/FPT sample thinness.**
- *Universe cannot be widened.* ICB 9537 USABLE (tradeable ≥1bn VND/day AND ever passes ROIC5Y>0.12 &
  ROE5Y>0.15) = **[FPT] only**. ITD (1.12bn/day) & ICT (1.05bn/day) are liquid but quality-pass=0% (not
  compounders); VLA passes quality 8% but 0.01bn/day = untradeable. FPT is the sole liquid quality tech name.
- *Bootstrap CI (STRONG line depth≥0.25 = PE<0.75×PE_MA1Y).* The 26 STRONG weekly obs are only **~5 de-rating
  episodes** (2018, 2020, 2025, 2026), and **IS is literally ONE episode (2018)** → n_eff, not 13. Episode-cluster
  bootstrap (the honest resampler) vs i.i.d.-weekly (optimistic):

  | Seg (n_eff) | horizon | point | iid-weekly 90%CI | **episode 90%CI** | P(>0) episode |
  |---|---|---|---|---|---|
  | ALL (5) | 1M | +3.22% | [+1.3,+5.4] | [+0.6,+14.2] | 0.98 |
  | ALL (5) | 2M | +3.78% | [+0.4,+7.7] | **[−1.9,+14.4]** | 0.90 |
  | ALL (5) | 3M | +5.32% | [+1.7,+9.4] | [−0.1,+17.6] | 0.95 |
  | IS (1) | 1M | +3.68% | [+1.9,+5.4] | degenerate (1 cluster) | — |
  | OOS (4) | 1M | +2.75% | [−0.6,+6.9] | [−0.3,+19.5] | 0.93 |
  | OOS (4) | 2M | +3.01% | [−3.8,+11.7] | **[−3.0,+24.1]** | 0.62 |
  | OOS (4) | 3M | +6.88% | [−3.4,+17.7] | [−2.4,+24.6] | 0.85 |

  Direction is robust at **1M** (P(>0) ≈ 0.9–1.0) but the episode CIs are wide and **span 0 at 2M/3M**, and IS
  rests on a single 2018 event — the magnitudes (+3.5%/+7.3%) are NOT precisely estimable.
- **Verdict — KEEP the line (PE<0.75×PE_MA1Y), DOWNGRADE its confidence.** Loosening would dilute the depth step
  (Q1–Q4 ≈ +0.5–1%); a hard companion-signal gate would over-engineer a necessary-not-sufficient display flag
  (and the one candidate, technical-stabilization, was REFUTED as a return filter 2026-07-06). Fix = relabel
  STRONG(FPT) as **LOW-CONFIDENCE / "watch-close, confirm independently"** (edited `eval_fpt` tag in
  `sector_lens_monitor.py`), not a stat-standalone screaming buy.

**Việc 2 — Banking & Securities plateau sweep** (forward return/hit over the trigger set at each line, IS+OOS):
- *Banking* discount ∈ {0.40, 0.45, 0.50}: OOS p1M **3.08 / 3.39 / 4.72**, hit1M **0.65 / 0.67 / 0.74**, p3M
  **9.5 / 10.9 / 14.2** — **clean MONOTONE ramp** (deeper = better at every step), NOT a spike at 0.45. Line is a
  robust plateau; 0.45 sits mid-ramp with enough signals (OOS n=684) — 0.50 is even stronger but has zero IS
  triggers (banks rarely traded that deep pre-2020) → **KEEP 0.45**.
- *Securities* PB ∈ {0.70, 0.75, 0.80}: p1M ALL **4.40 / 4.48 / 4.14**, hit1M ALL **0.483 / 0.492 / 0.485**, OOS
  p1M **8.12 / 7.79 / 7.00** — **flat plateau** (results barely move across the ±step); 0.70 marginally best OOS
  but all three equivalent → **KEEP 0.75** (robust, not a single-point artifact).

**Net:** no threshold value changes. Banking/Securities lines CONFIRMED as plateaus (robust). Tech/FPT line kept
but relabeled LOW-CONFIDENCE (single-name, ~5 episodes, 1 IS). Still display/monitor only; routes through
Taylor-validate→DollarBill-plan→user→Mafee. Production (custom30V/BAL/LAG/rating_8l.py) untouched.

---

## sector_lens_monitor → daily 8L Telegram + 8L-rating cross-check (job Taylor_20260706_082923, 2026-07-06)

**What shipped** (research/monitor only — production custom30V/BAL/LAG/rating_8l.py UNTOUCHED):
- `pt_8l_daily.sh` step **[9]** `sector_lens_monitor.py --telegram` (runs AFTER step [1] rating_8l so the
  cross-check reads the same-day fresh `rating_8l.csv`; continue-on-error like every other step). User approved
  **DAILY** cadence (was proposed weekly) — transitions matter, the script is light so a daily read is cheap.
- `sector_lens_monitor.py` gains `--telegram`: sends to the **same 8L Telegram channel** (cfg chat_id via
  `telegram_recommend.load_config`/`send_telegram_text`, identical wiring to cheap_pb_floor.py). NOT the Discord
  Trading-report channel (that stays reserved for verified account numbers).
- Message order (dispatch req 3): (a) **TRANSITIONS first** (`FPT: BUY·ACCUMULATE → BUY·STRONG`) or
  "no transitions today"; (b) status table — BUY/ARMED always shown in full, WATCH/RICH_WAIT/EXCLUDED shown in
  full only on a transition day else collapsed to a count line (anti-spam); (c) **8L cross-check** inline.

**New logic worth pinning — DOUBLE-CONFIRM (two independent systems agree):**
- For each Group-A name, look up its 8L composite-v3 rating from the same-day `rating_8l.csv`. Mark
  **"✓✓ DOUBLE-CONFIRM"** iff `rating<=2` (golden/strong tier) AND sector-lens `status==BUY`. The sector-lens
  (per-name valuation/timing screen) and the 8L rating (cross-sectional fundamental-quality rank) are
  independent constructions, so simultaneous agreement is a genuine two-system consensus.
- Deliberately **no narrative on any other combination** (rating>2+BUY, or rating≤2+RICH/WATCH/EXCLUDED): the
  R# is shown next to every name for reference only — no derived interpretation from a single disagreeing data
  point (dispatch req 3c; same discipline as no-over-fit / necessary-not-sufficient).
- Live example 2026-07-06 (NEUTRAL/DT5G=3): ✓✓ on MBB/TCB/ACB (R2), HAH/DHG (R1), SSI/PVT/CTR (R2), FPT (R2,
  STRONG); NO ✓✓ on VCB (R1 but RICH_WAIT), HDB/VCI/MSH (R3 BUY). Real Telegram send confirmed (`ok:True`).

**Discovered (flagged, NOT fixed — out of scope, zero effect today):** `eval_sec` DT5G gate reads
`state not in (0,1)` but the `vnindex_5state_dt5g_live.state` column is **1-based** (CRISIS=1, BEAR=2, NEUTRAL=3
…). So the securities cash-gate closes only at CRISIS, staying **open in BEAR** (intended: cash in both). No
output change at today's NEUTRAL(3); needs its own fix + skeptic re-verify (STRONG-tier calibration was verified
against current behavior). Telegram label map was corrected to the 1-based convention in this job.

## FIX: eval_sec DT5G gate off-by-one (0-based → 1-based) (job Taylor_20260706_083933, 2026-07-06)

**Bug (flagged in job _082923 above, now fixed).** `sector_lens_monitor.py::eval_sec` closed the securities
cash-gate with `state["state"] not in (0, 1)` — 0-based labels — but the `vnindex_5state_dt5g_live.state` column
is **1-based** (1=CRISIS, 2=BEAR, 3=NEUTRAL, 4=BULL, 5=EX-BULL). Net effect: the gate closed only at CRISIS and
stayed **OPEN in BEAR**, whereas the securities lens is a euphoria/de-risk cap meant to hold cash in **both** high-
risk regimes.

**Design intent confirmed (not re-invented).** The source framework backtest `securities_screen.py` is explicit —
L37 "forced to CASH when DT5G state in {CRISIS,BEAR}", L72 "state in {1 CRISIS, 2 BEAR} = de-risk", L92
`derisk = gate_dt5g and st in (1, 2)`. So the correct condition is `not in (1, 2)` (close at CRISIS **and** BEAR),
matching the 1-based `state` column. `eval_sec` had merely copied the intent with 0-based labels.

**Fix.** `gate_open = state["state"] not in (1, 2)` (+ corrected inline comment). No other logic changed;
production custom30V/BAL/LAG/rating_8l.py untouched — this remains a research/monitor display tool.

**Gate test (injected states, fully-qualifying fundamentals so only the gate decides):**
| state | gate | result |
|---|---|---|
| CRISIS(1) | CLOSED | RICH_WAIT → cash |
| BEAR(2)   | CLOSED | RICH_WAIT → cash  ← was BUY before fix |
| NEUTRAL(3)| OPEN | BUY |
| BULL(4)   | OPEN | BUY |
| EX-BULL(5)| OPEN | BUY |

**Re-verify STRONG calibration — UNCHANGED (conclusion holds).** `sector_strong_threshold.py::gate_and_depth`
for Securities applies **only** the valuation gate (`pb>0 & pb<1.8`); it never applied the DT5G regime gate, so the
STRONG=PB<0.75 line is calibrated on the depth-quintile distribution across all regimes and is **logically
independent** of this fix. Re-ran `sector_strong_threshold.py`: output reproduces the pinned numbers exactly —
Securities OOS deepest-PB Q5 = +9.34%/1M, plateau sweep thr 0.70/0.75/0.80 → p1M 4.40/4.48/4.14, p3M
10.60/10.34/9.90, hit1M 0.483/0.492/0.485. PB<0.75 remains on a robust plateau. **STRONG-tier calibration
conclusion stands; no threshold change.**

---

## ConvergePort — double-confirm converge paper portfolio (job Taylor_20260706_093329, 2026-07-06)

**What.** A NEW paper portfolio at the intersection of AlphaLens (per-name sector-lens BUY) and
Golden/Strong (8L rating≤2) = the DOUBLE-CONFIRM set from `sector_lens_monitor.py`. 2-layer like
V2.4: active converge book (double-confirm names) + idle cash parked in custom30V. Script
`converge_portfolio_backtest.py`; NAV audit `data/converge_portfolio_backtest_nav.csv`; paper book
`data/converge_portfolio_paper.json`; framework `mike/agents/Taylor/converge_portfolio_framework.md`.
RESEARCH/PAPER ONLY — production custom30V/BAL/LAG/rating_8l.py untouched.

**Method (point-in-time, no look-ahead).** Sector-lens BUY decided by the EXACT `eval_*` functions
imported from `sector_lens_monitor` (no rewrite); price-current PE/PB/EVEB from `ticker` at t;
fundamentals as-of `ticker_financial.Release_Date≤t`; DT5G state as-of t (securities gate); 8L
rating as-of `rating_8l_history.csv.eff_date≤t`. Weight = min(0.20, share) of NAV, idle→custom30V
(published `custom30v_8l` basket, buy-and-hold drift). T+1 execution, threads=1. Self-check daily
weight-sum max|dev−1| = **2.2e-16** (0 VND leak). 2014-08-05→2026-06-26, 2970 sessions.

**Walk-forward (TC=0.1%):**
| Config | FULL CAGR | Sharpe | Calmar | MaxDD | IS CAGR | OOS CAGR |
|---|---|---|---|---|---|---|
| custom30V thuần (BASELINE) | 18.75% | 0.87 | 0.41 | −45.9% | 12.72% | 24.03% |
| ConvergePort equal-weight | **23.86%** | **1.11** | 0.52 | −46.1% | 14.22% | 32.54% |
| ConvergePort tilt 1.5×STRONG | 23.74% | 1.10 | 0.52 | −46.0% | 14.22% | 32.30% |
| AlphaLens-static (FPT/ACB/MBB/HDB) | 20.68% | 0.95 | 0.46 | −44.7% | 13.82% | 26.74% |

**Deltas vs baseline (FULL):** EW **+5.11pp CAGR / +0.24 Sharpe / +0.11 Calmar**, DD flat. Edge in
BOTH IS (+1.5pp) and OOS (+8.3pp). Dynamic double-confirm beats static 4-name AlphaLens by ~3pp.

**Robustness.** Turnover EW 4.14×/yr; TC sensitivity 23.74%@0.1→22.58%@0.3% (−1.16pp << 5pp edge →
turnover does NOT eat the edge). Leave-one-year-out full-period ΔCAGR ∈ [+3.42, +5.52]pp dropping
ANY single year (even dropping best year 2024 → +3.42pp) → broad-based, NOT 1–2-year carried;
positive yearly delta 9/13 years. DSR standalone EW **0.998** (n=3), **0.973** (n=16) → clears 0.95.
N trials = 3 (tilt/equal/static), minimal multiple-testing.

**Verdicts.** (1) Beats custom30V thuần: +5.0pp CAGR, yes clearly. (2) Turnover TC-robust, edge
intact to 0.3%. (3) STRONG 1.5× tilt NOT worth it — equal-weight marginally better + lower turnover
→ **launch equal-weight, drop tilt**. (4) → LAUNCH paper (9-name seed, entry 2026-07-06 @ 06-26
prices, review 2026-10-06, benchmark VNINDEX 1871.91), wired as §3 of `newdeals_daily_report.py`.

**Honest caveats.** Backtest parking = RAW ungated custom30V (DD −46%); production custom30V is
DT5G-gated (lower DD) — relative comparison clean (same basket both sides), absolute DD not a gated
book. Excess-over-baseline spread DSR=0.775 (<0.95): marginal edge over parking is statistically
softer than the robust standalone book — expected (shared equity beta). PAPER, not a production wire.

---
## Macro "confidence-loss" combined-regime study — job Taylor_20260706_100438 (2026-07-06, RESEARCH/DISPLAY-ONLY)
Follow-up to macro-corr job _094519. Tests user's SPECIFIC joint hypothesis (not pairwise corr):
"gold↑ AND USD/VND↑ AND (CPI high OR deposit rate rising) = confidence-loss regime → bad for
stocks: thin liquidity + broad decline." Scripts: `macro_confidence_regime.py`, `cpi_vn.py`,
`deposit_rate_vn.py`. Data: VNI+fwd (macro_features.csv 2011+), market turnover SUM(Trading_Value)
ticker_prune (BQ, 2011+), gold world (/tmp, 2016+), CPI YoY (**PROXY anchor** cpi_vn.py — no clean
GSO monthly fetchable: FRED err / WorldBank+TE blocked), deposit rate (**PROXY** deposit_rate_vn.py).

Results (fwd60 = 60-session fwd VNINDEX %, turn_rel = turnover/1y-median, baseline fwd60 +2.60% / turn 1.13x):
| regime (all 6m-momentum) | fwd60 T / F | diff | fwd60 +% T | turn_rel T | vol20 T | n days / episodes |
|---|---|---|---|---|---|---|
| REG_A (gold↑&usd↑&(CPIhot OR dep↑)) | 2.58 / 3.26 | -0.68pp | 61% | 1.15x | 15.3% | 827 / many (weak) |
| **REG_A_strict (gold↑&usd↑&CPI>4 AND dep↑)** | **-2.70 / 3.22** | **-5.92pp** | **35%** | **0.96x** | **23.4%** | **78 / 5** |
| REG_B (drop gold: usd↑&stress) | 3.04 / 2.22 | +0.82pp (REVERSES) | 65% | 1.08x | 15.7% | 1753 / — |
| REG_C (monetary stress alone) | 2.58 / 2.65 | -0.06pp (nil) | 61% | 1.12x | 15.6% | 2777 / — |

REG_A_strict 5 lifetime episodes: 2018-05/06 (fwd60 **-9.9%**), 2019-07 (1d), 2022-12→2023-02
(**+5.2%**, went UP), 2026-01 (fwd60 **-6.3%**), 2026-04/05 (pending). Outcomes MIXED, not uniformly bad.

**Verdict:** user hypothesis SUPPORTED only in strict all-4-binding form (rare days genuinely show
neg fwd return + thin liq <1x + high vol) — economically sensible. BUT thin & fragile: only ~5
episodes (gold→2016+), mixed outcomes, effect collapses/reverses if ANY condition relaxed (OR→AND,
drop gold, drop FX). Welch t=-11 is an OVERLAPPING-window artifact; true evidence = 5 episodes = too
few to call a tradeable regime. Extends prior finding (only SBV rate had stable single-var link);
conjunction beats single vars only in extreme form = flagging 2 known bad patches (2018-Q2, 2026-Q1),
not a repeatable edge. USD/VND is a managed crawl-peg (≈always "up") → weak discriminator. **NOT wired**;
largely redundant with DT5G (already de-risks 2018/2020/2022 via price+US/VIX). CPI/deposit = proxies —
refine if clean GSO/Big-4 series surfaces before any reconsideration.

---
## ConvergePort AS FULL ACTIVE-BOOK REPLACEMENT (2-book V2.4 → 1 ConvergePort book) — 2026-07-06 (job Taylor_20260706_095725, audited by Taylor_20260706_103815)
**Config:** `converge_fullharness_test.py` (production simulate() engine), `CONVERGE_BOOK=1 CONV_WPN=0.11`,
50B, DT5G-gated custom30V parking {3:0.7}, CAPIT ON, TC 0.15/0.15/0.1, borrow 10%, threads=1, T+1 Open fills.
Output: `data/v23_golive_audit_2014_now_CONVERGEPORT_wpn110.csv` (4,350 rows, self-check 0 VND both books).

**What it tests:** replace BOTH active books (BAL momentum SIGNAL_V11 + LAG PEAD) with ONE active book =
ConvergePort double-confirm (sector-lens BUY ∧ 8L rating≤2; 15-name watchlist; per-name fixed weight WPN=0.11).
Wiring: ConvergePort carried in the BAL slot @50B (`sig_f`/`RS` overwritten at code lines 708/709), LAG made
inert (1 VND, `sig_lag` zeroed line 1141), combine = static-sum (single active book). Everything else
byte-identical to R3.

**Result (FULL 2014-01-02→2026-06-19, 12.46y):** CAGR **12.05%** · Sharpe 0.85 · MaxDD **-38.4%** · Calmar 0.31.
IS 2014-19 CAGR 14.84%/Sharpe 1.27/DD -18.5%; OOS 2020-now CAGR 9.51%/Sharpe 0.61/DD -38.4%.
vs VNINDEX B&H CAGR 10.87%/Sharpe 0.66/DD -45.3%.

**VERDICT — DO NOT WIRE (strong REFUTE).** As a full replacement for both active books, ConvergePort is
FAR WORSE than production 2-book V2.4 R3 (CAGR 28.05% / Sharpe 1.86 / MaxDD -17.5% / Calmar 1.60, same
engine/parking/50B/TC): **-16pp CAGR, ~½ the Sharpe, ~2× the drawdown.** Root cause = thin breadth: the
double-confirm book is active on only ~83% of days, mean 3.9 names when active (17% of days 0 names →
100% parking/cash), nowhere near enough names to carry a 50B active allocation. The momentum+PEAD 2-book
engine is materially superior. ConvergePort's value (if any) is as a standalone paper sleeve / lens
(see 2026-07-06 09:47 equal-weight paper launch vs custom30V), NOT as the production active book.

**AUDIT NOTE (why this needed re-verification):** the run's printed labels were STALE and triggered a
false "only BAL ran alone" alarm — header said "25B BAL + 25B LAG", "[6] BOOK A — BAL 25B", "[7] BOOK B —
LAG 25B", and Book B logged "0 stock / final 0.0000B" while combined == BAL exactly. All EXPECTED artifacts
of the single-active-book design (LAG inert at 1 VND → rounds to 0.0000B; combined == BAL because LAG≈0).
Verified 3 independent ways the active book IS ConvergePort (not momentum): (a) code — sig_f/RS overwritten
with ConvergePort at 708/709, no re-overwrite before simulate(), line-1254 re-empty skipped since
IS_SINGLEBOOK=False in converge mode; (b) CSV play_types = only C_<ticker> (ConvergePort tiers) + CAPITB_* +
ETF_PARK, ZERO momentum tiers; (c) all 330 C_ stock trades in BAL book, LAG 0 stock trades, nav_bal_ref
50.0B→206.32B. The misleading labels were fixed (made CONVERGE_BOOK-conditional, lines 529/1257/1750) so
future runs don't misread — NO re-run needed, the 12.05% number is the true correctly-wired result.

## ConvergePort AS-ACTIVE-BOOK — DT5G STATE-GATE ON THE ACTIVE BOOK (does gating fix the deep MaxDD?) — 2026-07-06 (job Taylor_20260706_121242)
**Question (Mike follow-up to _103815):** the as-active-book run has a deep MaxDD. Does the double-confirm
**active** book throttle exposure by DT5G state, does CAPIT apply to it, and would adding a state-gate on
the active book fix the drawdown?

**Code-verified answers (converge_fullharness_test.py, not guessed):**
1. **Active book state-throttled? NO.** Entry/exit is purely double-confirm membership-driven;
   `tier_weights_by_state=None` (L1709), stops/hold/sector-caps disabled. The DT5G regime-size halving BAL
   uses is NOT applied to ConvergePort names → the active book does not scale down in CRISIS/BEAR.
2. **CAPIT applies? YES.** `add_capit_arm(sig_f,…)` (L1737) grafts the washout-buyer onto the SAME BAL-slot
   frame carrying ConvergePort — the `CAPIT=ON` washout events are part of this book, not a separate sleeve.
3. **`{3:0.7}` parking = ONLY total-exposure throttle? YES.** custom30V idle-cash parking follows DT5G
   `{1:0,2:0.2,3:0.7,4:1.0,5:1.0}` on *unused* cash only — it does nothing to money already in active
   positions, so a fully-invested book rides the drawdown in CRISIS/BEAR.

**MaxDD provenance:** dispatch's −46.1% = the STANDALONE paper sleeve (converge_portfolio_backtest.py, §3,
simpler sim). The full production harness as-active-book = **−38.4%** (both active-book-ungated). DD is
dominated by **universe concentration** (16 candidates, double-confirm breadth mean 4 / max 9, 17% zero-name
days), NOT the missing gate.

**State-gate test (added opt-in `CONV_STATE_GATE=1`, default-OFF, L1712-1732):** active book obeys DT5G
ceiling — `tier_weights_by_state` caps new entries; `state_exit_map={1:1.0,2:0.8,3:0.3}` trims held positions
to CRISIS-flush/BEAR-80%/NEUTRAL-30%. Caveat (disclosed): trim also flushes the CAPIT crisis-buyer in
CRISIS/BEAR (sells the bottom-fisher when it's meant to buy).

| Config (50B, CAPIT ON, same parking, threads=1) | CAGR | Sharpe | MaxDD | Calmar |
|---|---|---|---|---|
| Ungated active book (baseline) | **12.05%** | 0.85 | **−38.4%** | 0.31 |
| State-gated (`CONV_STATE_GATE=1`) FULL | **5.74%** | 0.66 | **−19.4%** | 0.30 |
| — IS 2014-19 | 6.14% | 0.76 | −13.1% | 0.47 |
| — OOS 2020-now | 5.38% | 0.58 | −19.4% | 0.28 |
| *(ref)* 2-book V2.4 R3 | 28.05% | 1.86 | −17.5% | 1.60 |

**VERDICT — state-gate is NOT the fix (keep default-OFF, nothing wired).** The gate halves MaxDD
(−38.4%→−19.4%, to production's ~−17.5% neighborhood) but more-than-halves CAGR (12.05%→5.74%): ~1:1
return-for-DD → **Calmar flat (0.31→0.30), Sharpe WORSE (0.85→0.66)**. No risk-adjusted gain — it just
scales the (already-losing-to-R3) book down. Root cause of the give-up: forcing de-risk on a
value/mean-reversion + CAPIT book in CRISIS/BEAR sells into washouts and misses the recovery (same lesson as
hold-neutral-exit / vol-managed-BAL: throttling a mean-reverting book by regime kills its convexity). The
deep MaxDD is a small-concentrated-universe artifact, not a missing state-gate — and adding the gate proves
it. ConvergePort stays a capacity-limited paper sleeve on idle cash (~10-15B ex-DHG), NOT a 2-book
replacement. Output: `converge_fullharness_test.py` (+`CONV_STATE_GATE`), `/tmp/conv_stategate.log`,
framework §8.

## ConvergePort — CAPACITY-APPROPRIATE STANDALONE-SLEEVE SIZE — 2026-07-06 (job Taylor_20260706_105156)
**Question:** not "replace 2-book production" (already REFUTED at 50B, see above) — instead, what NAV can
ConvergePort absorb as an *independent* sleeve before liquidity (not signal) binds?
**Method:** `converge_capacity_sweep.py` reuses the EXACT capacity formula from
`converge_fullharness_test.py` L2298-2318 (no new logic): `days_build = WPN(0.11)×NAV / (0.20×ADV60)`,
ADV60 = recent-120d median of `Volume_3M_P50×Price` (tav2_bq.ticker, data END 2026-07-05); flag
OK≤1 / WATCH 1-3 / BREACH>3 build-days. Universe = 16 available names (`sector_lens_monitor.NAMES`).
Light (liqdf-only pull, no simulate() engine).

**Per-name ADV60 & onset-NAV (WATCH=0.20·ADV/WPN, BREACH=0.60·ADV/WPN):**
DHG ADV **1.21B/day** → WATCH@**2.2B**, BREACH@**6.6B** (thinnest, ~9× below next name).
MSH 10.57B → WATCH@19.2B, BREACH@57.7B. CTR 32.4B → WATCH@59B. HAH/DBC ~66-67B → WATCH@~120B.
PVT 159B → WATCH@290B. VND/VCI/HCM/ACB/TCB/HDB/MBB/VCB/SSI/FPT all ≥200B ADV → WATCH ≥365B.

**Sweep (days_build, thin names; all others <0.9 at ≤50B):** DHG 1B→0.46, 3B→1.37(WATCH),
5B→2.28, 10B→4.56(BREACH), 50B→22.81. MSH 20B→1.04(WATCH), 50B→2.60. CTR 50B→0.85.
Flag by NAV: 1B all-OK · 3-5B DHG-WATCH · ≥10B DHG-BREACH · ≥20B +MSH-WATCH (matches prior
50B/100B run job 095725: DHG BREACH+MSH WATCH @50B; MSH BREACH+CTR WATCH @100B).

**Answers:** (3) Full-16-name sweet-spot (all OK) = **~2.2B** (DHG binds — it barely trades).
(4) Exclude DHG (buy-and-hold pharma anchor, low turnover → build-rate rule overstates it) →
next binding = MSH: all-OK to **~19B**, or **~57B** tolerating MSH/CTR in WATCH (= the refuted
large-scale regime). (5) **+5.0pp CAGR is SCALE-INVARIANT** — verified `converge_portfolio_backtest.py`
`sim_nav()` is a pure fractional-weight return sim (iterates `r_active+r_park−turnover·TC` on weights
summing to 1.0), carries NO NAV/ADV/capacity term (only 0.20 per-name *weight* cap). Edge holds at any
NAV inside the sweet spot; capacity only *erodes* it above, never creates it.

**VERDICT — recommended standalone-sleeve size: ~10-15B VND with DHG hard-excluded from active
rebalancing** (kept as buy-and-hold anchor sized outside the sleeve — same `excluded_tickers` pattern as
ZaloPay/DGC). Rationale: excluding one thin low-turnover name lifts the deployable ceiling ~9× (2B→~19B);
10-15B sits comfortably below MSH's 19.2B WATCH onset with margin for thin-name ADV drift, so no name is
even at WATCH and every 15-name build completes <1 session; the +5.0pp edge is fully intact. Aggressive:
≤19B (zero MSH-drift margin); 50B only if accepting the refuted large-scale WATCH regime — not
recommended. RESEARCH/PAPER-ONLY, production untouched; current equal-weight paper book unaffected.
Framework: `mike/agents/Taylor/converge_portfolio_framework.md` §6.

---

## ConvergePort — UNION (OR) alternative vs double-confirm (AND) — 2026-07-06 (job Taylor_20260706_114506)
**RESEARCH-ONLY, production untouched (custom30V/BAL/LAG/rating_8l.py + double-confirm paper book unchanged).**
**Question (user via Mike):** double-confirm (AlphaLens Group-A BUY **AND** 8L golden) is thin — mean
3.95 names, **17.3% of days 0 names**. Does switching **AND → OR (UNION)** fix "too few deals" WITHOUT
hurting risk-adj performance? Should the launched paper book switch to UNION?

**UNION definition (no new conditions invented, per dispatch):** member(t) = [name∈sector_lens Group-A
∧ status==BUY] **OR** [name∈rating_8l.py BUY-NOW list]. BUY-NOW = rating_8l.py's OWN pre-defined golden
screen (rating≤3 ∧ liq_bn≥3.0 ∧ pb_z≤−0.3 ∧ NOT ROE_Min3Y<0). *Not* the refuted "rating≤2 anything"
composite-as-selector. Enter when a name appears in UNION, exit when it leaves BOTH arms.
**Engine:** `converge_union_test.py` — same fractional paper-sim as the §3/backtest frame (baseline /
double-confirm / UNION in one identical engine; custom30V parking; DT5G-as-of gate; T+1; threads=1;
min(CAP,1/n) equal-weight, weights sum 1.0 → **scale-invariant** return sim, so NAV=20B only feeds the
ADV overlay, not the return). Self-check 0 VND: max|Σw−1|=2.2e-16 (UNION), 1.1e-16 (double-confirm).

**Breadth — UNION DOES fix "too few deals" completely:**
| book | mean-when-active | max | empty days |
|---|---|---|---|
| double-confirm (AND) | 3.95 | 9 | 515/2970 (**17.3%**) |
| BUY-NOW golden arm alone | 33.1 | 104 | 0 (0.0%) |
| **UNION (OR)** | **36.1** | **107** | **0 (0.0%)** |
Live 2026-06-26: UNION = **65 names** (universe 297 ever) vs double-confirm 9.

**Performance (FULL 2014-08→2026-06, TC=0.1%):**
| book | CAGR | Sharpe | MaxDD | Calmar | turnover |
|---|---|---|---|---|---|
| custom30V thuần (baseline) | 18.75% | 0.87 | −45.9% | 0.41 | ~0 |
| double-confirm (AND) | **23.86%** | **1.11** | −46.1% | **0.52** | 4.14×/yr |
| **UNION (OR)** | **12.07%** | **0.64** | **−55.9%** | **0.22** | **12.89×/yr** |
**Δ UNION vs baseline: −6.68pp CAGR / −0.23 Sharpe / −0.19 Calmar / MaxDD −10pp WORSE**, and −11.8pp
vs double-confirm. Worse in BOTH IS (6.71% vs 12.72% baseline) and OOS (16.76% vs 24.03%). UNION loses
even to *pure parking*. TC sensitivity: 12.07%→9.22% @0.3% (12.9×/yr churn bites hard).

**Why UNION fails (mechanistic):** (1) golden BUY-NOW arm is a broad 8L deep-value list that heavily
overlaps custom30V itself → UNION ≈ a *worse-built* custom30V (equal-weight vs yieldcombo cap-weight) +
churn; (2) equal-weighting 30-100 pb_z≤−0.3 dislocated names = max exposure to the cheapest/most-
distressed right as they fall → falling-knife DD −55.9%; (3) 3× turnover; (4) the double-confirm edge
WAS the AND-selectivity (two lenses agreeing = high conviction) — OR destroys exactly that.

**Capacity @20B — NOT the constraint (but moot):** 65 names × ~1.5% = 0.31B/name → 64/65 OK, only
DHG at WATCH (1.27 build-days), 0 BREACH. Easier than double-confirm, but irrelevant given perf fails.

**VERDICT — DO NOT switch to UNION; keep double-confirm.** UNION "solves" empty-days, but that problem
was never real: an empty double-confirm day = 100% custom30V parking = **automatic safety, not a defect**
(exactly Mike's framing, confirmed). Trading AND-selectivity for OR-breadth turns a high-conviction
concentrated sleeve into a churning broad-value book that loses to plain parking. Launched paper book
(double-confirm equal-weight) stays as-is. Artifacts: `converge_union_test.py`,
`data/converge_union_test_nav.csv`, `data/converge_union_test_summary.json`. Framework §7.

---

### 2026-07-06 · Real NSO CPI YoY fetched (chart-embed) + confidence-loss study re-run — job Taylor_20260706_105930
**RESEARCH/DISPLAY-ONLY, production untouched.** Prior job Taylor_20260706_100438 used a PROXY CPI
anchor series (clean machine-readable GSO CPI could not be fetched then). This job fetched REAL
headline CPI YoY from the NSO/GSO Highcharts **chart-embed** endpoint — no NLP/prose parsing:
`https://www.nso.gov.vn/chart/cpi/embed/?show=chart` (slug "cpi", post id 24238) returns the raw
Highcharts `series.data` array of `["M/YYYY", yoy_pct]` pairs. Method verified, fast, robust.
(TLS cert verify skipped for nso.gov.vn ONLY, per user scope — `curl -k`.)

**Data obtained (REAL, authoritative):** headline CPI YoY, 13 months **2025-06 → 2026-06**:
3.57, 3.19, 3.24, 3.38, 3.25, 3.58, 3.48, **2.53** (Jan-26 dip), 3.35, **4.65, 5.46, 5.60**, 4.69.
Also grabbed NSO "inflation" chart (average/bình-quân YoY, slug "inflation" id 24239), same window.

**HARD LIMIT — history caps at ~13 months.** The NSO CPI chart is a SINGLE evergreen post with a
ROLLING 13-month window (slides monthly); there are NO per-article historical charts (article pages
are prose-only; probing older chart slugs/ids all 404). Real chart data reaches back only to
2025-06. Older history (2011→2025-05) stays on the Tier-2 proxy anchors as documented fallback.
**Gold/USD**: NSO articles are titled "…chỉ số giá vàng và …đô la Mỹ" but publish NO chart for them
(prose only) — NOT fetchable by this method. Kept vnstock gold / macro USD/VND as before (skipped
per job instruction to not stall on this).

**cpi_vn.py updated**: `NSO_CPI_YOY_REAL` dict overlays real values onto the proxy for months present
(`is_real_nso` flag added); proxy retained as fallback. Docstring rewritten with source/method/date/
coverage/limitation. `NSO_CPI_YOY_AVG_REAL` kept for reference.

**What the real data corrected vs proxy:** proxy modeled a smooth 2026 rise (Jan proxy 4.5); real print
**DIPPED to 2.53 in Jan** then spiked LATER & sharper (Mar 4.65 → May 5.60 → Jun 4.69). Jan-2026 was a
LOW, not a step-up. `cpi_yoy_chg3` now shows the true acceleration burst (+2.93 at Apr-26).

**Confidence-loss regime study re-run (macro_confidence_regime.py) — CONCLUSION UNCHANGED.**
The real CPI only touches the recent tail (macro_features ends 2026-05; fwd60 undefined there), so the
strict all-4-binding regime (gold↑ ∧ USD↑ ∧ CPI>4 ∧ deposit↑) still reads the same:
REG_A_strict n=62 (1.6% days), **fwd60 −2.44% vs baseline +2.60%**, fwd60+% 40%, turnover 0.84× (thin),
vol 25.4% (high). Still a genuine risk-off signature. Real CPI cleaned the episode count to **3 distinct
episodes** (2018-05, 2022-12→23-02, and the live/incomplete 2026-04→05) — proxy interpolation had padded
extra in-between days. **Still too rare / incomplete-live to be tradeable → NOT wired** (same verdict as
job _100438). The 2026 spike is REAL and DOES arm the strict regime now, but its fwd60 outcome is not yet
observable (data edge). Frame saved `/tmp/macro_confidence_regime_frame.csv`.

---
## Bottom-recovery regime (symmetric opposite of confidence-loss) — job Taylor_20260706_111335 (2026-07-06, RESEARCH/DISPLAY-ONLY)
Script: `bottom_recovery_regime.py`. Scope: production untouched (DT5G/custom30V/BAL/LAG/rating_8l.py unchanged). Does NOT propose re-enabling the easing floor.

**User hypothesis:** after a high-rate period, when (1) rates ease + (2) real estate cold + (3) gold falls + (4) equities cheap vs own history → VNINDEX bottom/turn-up drawing capital back. Question: does the 4-way combo fire EARLIER / with LESS NOISE than the single "rates falling" signal (which EASING_FLOOR_ENABLED=False deemed untrustworthy alone)?

**Data:** BQ ticker_prune 2007+ (RE sector = ICB 8633/8637 dev+services, 42+ names; VNINDEX_PE off stock rows), SBV refi (2006+), Big-4 deposit proxy, gold world (2016-07+ only — hard limit).

**Result — hypothesis NOT supported as an early/tradeable bottom signal:**
- **flag3** (rates-easing ∧ RE-cold ∧ cheap, no gold, 2008+): fwd60 +16.2% / fwd120 +22.0% / fwd250 +26.5% (hit 95–100%) vs baseline 1.7/3.5/7.4% — eye-popping BUT only **2 episodes ever**: 2012-09..12 and 2023-04..05.
- **Fires LATE, not early:** 2012 episode fires **+248d** after the true price trough (2012-01, price already +15% off low); 2023 episode fires **+163d** after trough (2022-11, price already +14% off low). Missed all 4 classic bottoms (2009 GFC, 2012-01, 2020-03 COVID, 2022-11). It CONFIRMS a recovery already underway — it does not lead it. Directly refutes "fires earlier than rates-only."
- **Single-episode carry:** LOO — drop 2012 → fwd120 collapses to 2.3% (≈baseline); the entire fwd120 edge is one episode. Not distinguishable from luck (same trap as Wave1/H8a & confidence-loss job).
- **flag4 (+gold) NEVER fires** across 2016+ — gold rose during both easing recoveries (2023 banking stress), so the gold condition zeroes all overlap → the 4-way combo is non-operational on the only window where gold data exists.
- **rates-only** baseline: 1112 sessions, fwd250 +18.2% (hit 88%) — noisier per-episode but far more episodes → the combo does NOT reduce noise, it just adds a multi-month LAG and shrinks to 2 lucky clusters.
- **Live 2026-07-06:** flag3=FALSE (PE pctile 0.45 = not cheap; refi flat since 2023-06 + deposit flat = rates_easing FALSE). RE cold + gold falling only.

**Verdict:** REFUTED as an early bottom indicator; NOT wired, NOT recommended for DT5G. Reinforces the standing decision — DT5G price-based re-risk would catch these recoveries EARLIER than this flag (which lags price 5–8 months). No case to re-enable easing floor. Same shape as confidence-loss study: strict combo looks great but too few episodes (2) + single-episode carry = untradeable.

---
## NEUTRAL idle-cash waterfall + SOFT-threshold glide — job Taylor_20260706_125540 (2026-07-06, RESEARCH-ONLY)
User (via Mike) proposed (1) a WATERFALL for NEUTRAL idle cash: BAL/LAG full FIRST → **DC book
(ConvergePort)** → custom30V residual; unwind reverse (sell custom30V first when BAL/LAG re-fill).
Core Q: should DC be ranked BELOW BAL/LAG? (2) NEUTRAL as a SOFT threshold: glide cash 10-30%
(park 0.90-0.70) by how NEUTRAL is "leaning" bear/bull, vs the approved fixed 70/30 (`trading_rules.json`
v2.1 `neutral_parking`). Production untouched (custom30V/BAL/LAG/rating_8l.py/trading_rules.json unchanged).

### PART 1 — Waterfall priority: DC book BELOW BAL/LAG is CONFIRMED CORRECT (decisive, from bracketing backtests)
The ordering is pinned by two already-run full-harness backtests that bracket it:
- **DC given TOP priority** (ConvergePort REPLACES BAL+LAG, job _095725): FULL CAGR **12.05%** / Sharpe
  0.85 / MaxDD −38.4% / Calmar 0.31.
- **BAL/LAG kept on top, R3** (DC absent): FULL CAGR **28.05%** / Sharpe 1.87 / MaxDD −18.8% / Calmar 1.50.
- **DC as PARKING vehicle** (below BAL/LAG, idle-only; job _093329): **+5.0pp CAGR** vs custom30V parking
  (23.86 vs 18.75), DSR standalone 0.998.
⇒ Giving DC priority OVER BAL/LAG costs ~16pp CAGR and doubles DD; DC as the top of the *parking*
waterfall (below BAL/LAG, above custom30V) adds +5pp on the parked sleeve. **User's waterfall ordering
BAL/LAG → DC → custom30V is CORRECT — DC must rank BELOW BAL/LAG. Answer = YES, decisive.**
- **Net effect on full V2.4:** parked sleeve = **19.0% of NAV mean full-history, 30.9% on NEUTRAL days,
  max 69.2%** (measured from R3 audit DAILY `bal_etf_ref`+`lag_etf_ref`/`combined_nav`). Upgrading that
  sleeve custom30V→DC-first ≈ +5.1pp × ~19% ≈ **+0.9-1.0pp/yr on total NAV full-history**; for **SpaceX-NOW
  (BAL/LAG empty since ~04/2026, parked ~70%) ≈ +3.5pp** — the motivating scenario, where it matters most.
- **Honest caveat (unchanged from _093329):** the DC-over-custom30V EXCESS has **DSR=0.775 (<0.95)** —
  softer than the standalone book (shared equity beta). Ordering confirmed & direction positive, but the
  parking-upgrade is insurance-grade, not high-confidence alpha → keep on PAPER (launched 07-06, review
  2026-10-06) before any wire. **Reverse-unwind rule (sell custom30V before DC when BAL/LAG re-fill) is a
  sound corollary** of the ordering (unwind lowest-conviction/most-liquid sleeve first) — no separate
  backtest needed; execution detail (avoid DC↔BAL/custom30V wash-churn) for Mafee/DollarBill.

### PART 2 — SOFT-threshold glide: REFUTED as a risk-adjusted improvement (4 indicators, neg-control clean)
Script `neutral_glide_backtest.py`; output `data/neutral_glide_backtest_output.txt`. Testbed = the NEUTRAL
parking SLEEVE in isolation (deploy park_frac into custom30V on NEUTRAL days, cash else; T+1; TC 0.1%;
2014-08→2026-06, 2969 sessions, 1820 NEUTRAL). Self-check sleeve NAV identity OK (0-VND leak). NB the
~8-10% sleeve CAGR is NOT a strategy return — the sleeve is in CASH on the 1149 non-NEUTRAL days by design;
only the RELATIVE (glide vs fixed) comparison is meaningful.

| config | avgPark | FULL CAGR | Sharpe | MaxDD | Calmar | IS | OOS |
|---|---|---|---|---|---|---|---|
| fixed_70 (APPROVED baseline) | 0.700 | 7.90% | **0.83** | −15.1% | 0.52 | 8.99% | 6.99% |
| fixed_80 | 0.800 | 8.99% | **0.83** | −17.1% | 0.53 | 10.25% | 7.96% |
| fixed_90 | 0.900 | 10.07% | **0.83** | −19.1% | 0.53 | 11.49% | 8.91% |
| GLIDE breadth(%>MA200) | 0.793 | 8.63% | 0.82 | −17.1% | 0.50 | 9.49% | 7.93% |
| GLIDE breadth (exp-pct) | 0.780 | 8.79% | 0.84 | −17.4% | 0.50 | 9.73% | 8.01% |
| GLIDE VNI mom60 | 0.791 | 8.56% | 0.80 | −18.8% | 0.46 | 10.03% | 7.36% |
| GLIDE VNI MA200-dist | 0.791 | 8.98% | 0.84 | −16.5% | 0.54 | 10.25% | 7.93% |
| GLIDE VNI RSI | 0.795 | 8.78% | 0.83 | −17.5% | 0.50 | 9.97% | 7.81% |
| INV-GLIDE breadth (neg ctrl) | 0.807 | 9.05% | 0.81 | −17.3% | 0.52 | — | — |

**The decisive fact: Sharpe is FLAT at 0.83 across the ENTIRE fixed ladder (70→80→90).** Deploying more
idle cash into custom30V in NEUTRAL trades raw CAGR against DD **1:1 (pure beta)** — no free lunch. So any
glide overlay must lift Sharpe ABOVE 0.83 to add value. **None does:** best is MA200-distance (Sharpe 0.84,
Calmar 0.54 — **+0.01 over the ladder = multiple-testing noise** from 4 indicators × mapping variants);
momentum is actively WORSE (0.80/0.46); breadth/RSI ≈ ladder. The breadth glide's +0.74pp CAGR vs fixed_70
is **purely "deploy more on average"** (avg park 0.79) — at the SAME avg deployment it is −0.35pp vs fixed_80,
and the **negative control (park more when breadth LOW) is NOT beaten** (9.05% / 0.81) → breadth carries no
within-NEUTRAL timing edge. **Economic reason: DT5G already does the regime timing; conditional on NEUTRAL,
residual breadth/momentum/trend variation has no forward edge on the defensive custom30V basket.**

**VERDICT Part 2:** the soft threshold is a **disguised risk-dial, not a signal** — it raises return only by
raising average deployment, which the 2026-07-03 decision already settled (fixed **0.70 = risk-adjusted
optimum**; higher park = proportionally worse DD, flat Sharpe/Calmar). **Do NOT wire a breadth/momentum/RSI
glide.** If the user wants more deployment in benign NEUTRAL, that is the existing **`risk_dial_override`**
governance lever (raise fixed park with explicit sign-off), NOT an indicator-driven auto-glide. Keep NEUTRAL
parking at the fixed 0.70.

---
## DC-book waterfall DEEP-DIVE — bảng số đầy đủ + 3 câu mở rộng — job Taylor_20260706_173317 (2026-07-06, RESEARCH-ONLY)
Scripts: `dc_waterfall_deepdive.py` + `dc_waterfall_panel_build.py`; output `data/dc_waterfall_deepdive_output.txt`.
Production + paper sleeve ĐANG CHẠY untouched. **N trials khai báo: 10** (3 state-policy × 4 mix × 3 timing, trừ trùng).

**Phương pháp**: overlay-recomposition trên R3 full-harness DAILY audit (`data/h3_baseline_R3.csv`,
pt_v23_audit v23a, AUDIT_END=2026-06-19, identity 0 VND): `r_new = r_base + w_park(t-1)·(r_wf − r_c30v)`,
với r_wf/r_c30v = vehicle returns cùng framework (job _093329, TC 0.1%, T+1). Self-check 3 tầng PASS:
(A) metrics recompute == METRIC rows trong audit; (B) overlay identity r_wf:=r_c30v → max|Δ|=0.00e+00;
(C) parked>0 CHỈ trên NEUTRAL days, max w_park=0.699 (đúng PARK {3:0.7}). Parked sleeve = 24.1% NAV mean,
39.2% trên NEUTRAL days, max 69.9%.
⚠️ Baseline note: R3 tại data-snapshot này = 27.35%/1.81/−17.6/1.55 (pinned cũ 28.05 @Jun-20 snapshot —
chênh = data-drift adjusted-price, so RATIOS not levels, đúng META caveat). Mọi so sánh dưới đây cùng 1 snapshot.
✅ OPS FLAG RESOLVED (2026-07-06, job Taylor_20260706_174921): file canonical `v23_golive_audit_2014_now_matpostbull_shrink0_edge_etfliqcustompitg_wtnamecap.csv`
đã bị 1 run khác GHI ĐÈ 2026-07-06 17:20 (CAGR 17.5%, w_lag_tgt trống, V2.3C static combination — không phải R3).
ĐÃ regenerate bằng lệnh pinned R3 (interpreter `$DNA_PYEXE`=wc_venv) → CAGR 27.39% / Sh 1.81 / DD −17.6% / Calmar
1.55, self-check 0 VND, khớp R3-range. File giờ đúng chuẩn R3. Chi tiết + convention chống tái diễn: xem R3 block
(§ REGENERATED note) và coding_guidelines §8.

### CÂU 0 — Bảng chuẩn: FULL V2.4 NAV @50B, baseline R3 vs WATERFALL (đúng paper config: DC ex-DHG, equal-weight cap 0.20, daily signal-driven, NEUTRAL-only)
| config | window | CAGR | Sharpe | Sortino | MaxDD | Calmar |
|---|---|---|---|---|---|---|
| R3 baseline (custom30V parking) | FULL | 27.35% | 1.81 | 1.78 | −17.6% | 1.55 |
| | IS 2014-19 | 26.75% | 1.81 | 1.88 | −13.3% | 2.01 |
| | OOS 2020+ | 27.94% | 1.81 | 1.70 | −17.6% | 1.58 |
| **WATERFALL paper cfg (ex-DHG)** | FULL | **27.54%** | **1.83** | 1.84 | **−15.5%** | **1.77** |
| | IS 2014-19 | 26.55% | 1.82 | 1.90 | −13.1% | 2.03 |
| | OOS 2020+ | 28.48% | 1.84 | 1.79 | −15.5% | 1.83 |
| (biến thể DHG-included, cross-check) | FULL | 27.68% | 1.85 | 1.85 | −15.5% | 1.79 |

**Đọc**: giá trị chính của waterfall ở full-NAV = **giảm MaxDD −17.6→−15.5 (+2.1pp) và Calmar 1.55→1.77**,
CAGR chỉ +0.19pp (IS −0.20pp / OOS +0.54pp — CAGR-edge mỏng và nghiêng OOS; riêng DD/Calmar cải thiện Ở CẢ
IS VÀ OOS). **DSR của excess full-NAV (N=10) = 0.111 << 0.95** — khớp kết luận cũ (sleeve-level DSR 0.775):
đây là INSURANCE-GRADE, không phải alpha — **giữ PAPER, không wire**, đúng quyết định event-anchored review.

### CÂU 1 — State coverage: NEUTRAL-only vs +BULL vs +EXBULL → GIỮ NEUTRAL-ONLY
Idle cash trong BULL KHÔNG nhỏ (materiality có thật): 406 ngày BULL, cash mean 30.1% NAV, p90 58.3%.
Nhưng: (b) NEUTRAL+BULL FULL 28.42% (+0.88pp) Sharpe FLAT 1.85, IS ÂM (−0.09pp);
(c) +EXBULL: +0.01pp, Sharpe GIẢM 1.85→1.84 → EXBULL vô giá trị.
**Per-year LOO (quyết định)**: toàn bộ edge +BULL = 2020 (+6.91pp) + 2021 (+9.20pp); 2018 −0.62 / 2024 −0.40 /
2025 −0.75 — 3 năm bull gần nhất đều ÂM. Drop 2020+2021 → tổng delta ÂM. Cùng chữ ký lumpy khiến bull-park
custom30V bị loại (R2<R3) và cùng bẫy reshuffle-luck Wave1/H8a. **VERDICT: KHÔNG mở rộng, NEUTRAL-only đúng.**

### CÂU 2 — Tỷ lệ DC/custom30V trong sleeve: WATERFALL THUẦN THẮNG TUYỆT ĐỐI, không đáng phức tạp hoá
| sleeve split | FULL CAGR | Sharpe | MaxDD | Calmar |
|---|---|---|---|---|
| waterfall thuần (DC ăn hết cap) | 27.68% | 1.85 | −15.5% | 1.79 |
| fixed 70/30 | 27.46% | 1.83 | −15.5% | 1.77 |
| fixed 50/50 | 27.44% | 1.83 | −16.0% | 1.72 |
| fixed 30/70 | 27.44% | 1.82 | −16.7% | 1.65 |
Đơn điệu: càng ít DC càng kém CẢ CAGR lẫn DD (double-confirm chọn lọc hơn custom30V trung bình).
Fixed ratio thêm turnover-phối trộn mà không thêm giá trị. **Giữ waterfall thuần như đã wire.**

### CÂU 3 — Timing rebalance: hiện tại = DAILY signal-driven (xác nhận từ code `dc_book_waterfall_paper.advance()` — recompute target mỗi close); QUARTERLY đáng cân nhắc khi review
| timing | turnover | TC drag (sleeve) | FULL | IS | OOS | MaxDD | Calmar |
|---|---|---|---|---|---|---|---|
| daily signal-driven (paper) | 3.18x/yr | 0.32pp/yr | 27.54% | 26.55% | 28.48% | −15.5% | 1.77 |
| quarterly q2m5-style | 0.76x/yr | 0.08pp/yr | 27.56% | 26.99% | 28.12% | −15.1% | 1.83 |
Event-driven ≡ daily trong frame target-weight (equal-weight không drift-model — không đo tách được ở đây).
Quarterly: turnover ÷4, TC drag −0.24pp/yr, metrics ngang-đến-tốt-hơn (IS +0.44pp, Calmar 1.83 vs 1.77), đổi lại
phản ứng chậm hơn khi 1 tên rớt double-confirm giữa quý. **KHÔNG đổi paper sleeve đang chạy** (per ràng buộc
dispatch); đề xuất đưa "quarterly refresh" vào agenda mốc review event-anchored làm refinement duy nhất đáng thử.

---

## DC-waterfall tinh chỉnh 3 nhánh — overlap cap / liquidity floor / lịch rebal theo thống kê BCTC (2026-07-07, job Taylor_20260707_042827)

**Scope**: RESEARCH-ONLY (paper sleeve + production untouched — input cho mốc review event-anchored).
**Method**: overlay recomposition trên R3 audit (`data/h3_baseline_R3.csv`, self-check 0 VND identity),
panel cache job _173317 (`dc_dbl_panel.csv` 00:42 2026-07-07). **N trials khai báo = 13** (5 timing + 4 overlap
+ 4 floor). threads=1. Scripts: `dc_release_date_stats.py`, `dc_rebal_timing_backtest.py`,
`dc_overlap_cap_backtest.py`, `dc_liquidity_floor_backtest.py`.
**Cache-consistency note (quan trọng cho mọi so sánh tương lai)**: file `converge_portfolio_backtest_nav.csv`
(build 16:41 06/07, TRƯỚC sync BQ 23:45) lệch với rebuild cùng công thức trên cache 07/07 ở 227 ngày (max 8.3e-03
daily — adjusted-Close revision toàn lịch sử). Mọi số dưới đây là SINGLE-CACHE (07/07): r_c30v, panel, vehicle
cùng snapshot. Máy per-name tái lập park_ret đúng 2.8e-17 (self-check A).

### NHÁNH C — Thống kê Release_Date thật (2014-2025, prune 508 tên, 20.575 báo cáo) → q2m5 GẦN TỐI ƯU
Phân phối lag nộp (ngày lịch sau quarter-end) CỰC DỒN quanh deadline pháp lý ~30d:
| mốc | Q1-Q3 đã nộp | Q4 đã nộp |
|---|---|---|
| lag 30d | 48.2% | 54.1% |
| lag 33d | 85.2% | 90.6% |
| **lag 36d (≈q2m5)** | **98.9%** | **96.2%** |
| lag 40d | 99.0% | 99.5% |
- p50/p80/p90/p95 = 31/33/34/34d (Q1-Q3); Q4 KHÔNG muộn hơn (30/33/33/34d) — `Release_Date` trong
  `ticker_financial` là báo cáo QUÝ (chưa audit), giả thuyết "Q4 audited muộn" không áp vào bảng này.
- Ổn định theo năm: p80 dao động 31-35d (2014-15 muộn nhất 34-35d, gần đây 31-32d) → mốc 36d robust mọi năm.
- **Bias nộp muộn = KHÔNG XẤU, hơi ngược**: nhóm nộp sau p80 có NP-YoY median +11.2% vs +6.6% nhóm sớm,
  %NP-giảm-YoY 39.8% vs 42.4%, %lỗ ngang nhau → không có adverse-selection penalty khi rebalance sớm.
- WL16/c30v members: ~10% báo cáo nộp sau 33d (2020-25) — không phải đuôi bỏ qua được.
**Backtest timing DC-refresh (full-NAV)**: daily 27.56%/Calmar 1.77; q2m5 27.60%/1.84; lag40 27.62%/1.85;
lag33 27.77%/1.84; lag30 27.73%/1.85. Cả dải 30-40d nằm trong ±0.2pp, per-year delta đổi dấu liên tục
(2019 +2.4→+3.5pp là sampling-luck 1 năm) → KHÔNG có edge "tươi sớm" thật giữa các mốc.
**VERDICT C**: mốc kinh nghiệm q2m5 của user ĐƯỢC THỐNG KÊ XÁC NHẬN gần tối ưu (98.9% coverage, chỉ 2-3 ngày
sau cụm deadline; sớm hơn không thêm gì, muộn hơn không cần). **Đề xuất: 1 LỊCH THỐNG NHẤT q2m5 cho CẢ DC book
VÀ custom30V** (mã trùng net-out cùng ngày, giảm wash-churn) — khớp đề xuất "quarterly refresh" CÂU 3 job trước.

### NHÁNH A — Mã trùng DC ∩ custom30V trong sleeve: CAP GỘP 0.15 = risk-control gần miễn phí
Control (hiện tại, cộng dồn tự do): max eff-name-weight sleeve 28.7% (p99 28.4%!), = **20.1% NAV khi sleeve
~70% NAV** — xuyên trần name_cap 10% NAV; 30.6% số ngày có tên >20% sleeve.
| variant (full-NAV overlay) | FULL | IS | OOS | MaxDD | Calmar | max name @70%NAV | extraTC sleeve |
|---|---|---|---|---|---|---|---|
| (iii) control cộng dồn tự do | 27.57% | 26.56% | 28.53% | −15.5% | 1.77 | 20.1% NAV | 0 |
| (ii) dedupe DC-loại-khỏi-c30V | 27.47% | 26.39% | 28.51% | −15.5% | 1.77 | 14.0% NAV | 0.04pp/yr |
| (i) cap gộp X=0.20 | 27.53% | 26.49% | 28.52% | −15.5% | 1.77 | 14.0% NAV | 0.04pp/yr |
| **(i) cap gộp X=0.15** | **27.46%** | 26.56% | 28.32% | **−15.3%** | **1.79** | **10.5% NAV** | 0.17pp/yr |
Chi phí kiểm soát rủi ro concentration: −0.04 đến −0.11pp CAGR FULL — trong noise; X=0.15 duy nhất đưa
exposure về đúng tinh thần trần 10% NAV (10.5%) và MaxDD/Calmar tốt nhất nhóm.
**VERDICT A**: đề xuất **cap gộp X=0.15** khi wire (nếu qua review); dedupe = phương án nhì (đơn giản hơn,
14% NAV). Control giữ nguyên cho paper đang chạy (per ràng buộc), nhưng con số 20.1% NAV/name là finding
phải xử lý trước bất kỳ wire live nào.

### NHÁNH B — Floor thanh khoản Trading_Value_1M_P50 ≥ 3B: KHÔNG phải no-op, là robustness CÓ LÃI nhẹ
Kỳ vọng ban đầu ("8 mã hiện tại không đổi, chỉ DHG rớt") SAI một nửa — floor cắt cả lịch sử:
- Floor 3B loại 15.0% name-days double-confirm: DHG 873/1075, **HAH 376/1296 (2016-19)**, **MSH 210/710
  (2020-23)**, VCI 2/12. Floor 5B loại 18.1% (thêm MSH 374/710, VCI 12/12, CTR 12/426) — cắt vào signal thật.
- Floor KHÔNG thay được hoàn toàn hard-exclude DHG: 3B vẫn cho DHG qua 202 ngày, 5B qua 78 ngày.
- Set hiện tại (2026-07-06, 9 tên double-confirm): floor 3B loại đúng DHG (TV 0.4B), giữ 8 tên live (19-447B).
| config (full-NAV) | FULL | IS | OOS | MaxDD | Calmar |
|---|---|---|---|---|---|
| paper (hard-exclude DHG, no floor) | 27.56% | 26.55% | 28.54% | −15.5% | 1.77 |
| **floor 3B (DHG cho lại vào)** | **27.68%** | 26.64% | **28.69%** | **−14.9%** | **1.86** |
| floor 5B | 27.54% | 26.89% | 28.17% | −15.0% | 1.84 |
| floor 3B + DHG vẫn hard-exclude (diag) | 27.67% | 26.59% | 28.70% | −15.0% | 1.85 |
Diagnostic chốt: gain của floor 3B đến từ LOẠI NGÀY KÉM THANH KHOẢN của HAH/MSH thời xưa, KHÔNG phải từ DHG
(3B-có-DHG ≈ 3B-không-DHG). Cải thiện Ở CẢ IS VÀ OOS, nhưng +0.12pp là nhỏ — frame là ROBUSTNESS (loại đúng
những name-day không trade nổi ở size thật), không phải alpha.
**VERDICT B**: đề xuất **floor 3B** vào membership DC khi wire; 5B quá chặt (cắt MSH nửa lịch sử). DHG: floor
3B đủ thay hard-exclude về mặt số (delta ≈0), chọn floor-only cho sạch cơ chế; hard-exclude giữ như double-safety
nếu muốn (không tốn gì).

**Tổng kết đề xuất cho mốc review event-anchored** (không đổi gì trước đó): (1) refresh q2m5 thống nhất
DC+custom30V; (2) cap gộp per-name 0.15 sleeve; (3) floor thanh khoản 3B. Cả 3 = risk-control/robustness với
chi phí CAGR ≈ 0 — nhất quán verdict DSR 0.775/0.111: sleeve là insurance, không phải alpha-engine.

## 2026-07-09 — NEUTRAL park sweep tại NAV nhỏ 20B vs 50B (premise check "NAV nhỏ → đẩy park 70→90 an toàn hơn") — job Taylor_20260709_012737 (kế thừa artifact Taylor_20260708_170202)
**Câu hỏi (user qua Mike):** NAV ~20B có nên đẩy NEUTRAL parking 70% → 90%?
**Cách chạy:** grid contemporaneous 8 run cùng ngày (tránh batch drift −1.2pp đã biết): {NAV_TOTAL_B=20,50} × PARK∈{0.70,0.80,0.90,0.94}, `$DNA_PYEXE pt_v23_audit_2014.py`, threads=1, self-check 0 VND **16/16 pass** (BAL+LAG × 8), borrow cost 0. Logs: `data/run_park_sweep_nav{20,50}_p{70,80,90,94}*.log`. CSVs: `..._nav20B.csv` (suffix mới NAV_TOTAL_B) + `park3-XX` tags; 50B p70 anchor: `data/park70_50B_anchor_20260709.csv`. Recompute độc lập từ CSV (extract-style, FULL/IS/OOS) khớp log ≤0.01. **N trials = 8** (1 họ sweep, quyết định = giữ nguyên status quo, không wire gì → không cần DSR mới).

| NAV | park | FULL CAGR | Sharpe | MaxDD | Calmar | IS CAGR/Sh | OOS CAGR/Sh |
|---|---|---|---|---|---|---|---|
| 20B | 0.70 | 28.93% | 1.84 | −17.9% | 1.62 | 29.38/1.94 | 28.44/1.76 |
| 20B | 0.80 | 29.56% | 1.81 | −19.0% | 1.55 | 29.75/1.85 | 29.32/1.77 |
| 20B | 0.90 | 29.49% | 1.73 | −19.9% | 1.48 | 30.19/1.76 | 28.77/1.69 |
| 20B | 0.94 | 30.03% | 1.73 | −20.4% | 1.47 | 30.18/1.72 | 29.82/1.73 |
| 50B | 0.70 | 26.75% | 1.76 | −17.7% | 1.51 | 26.74/1.80 | 26.70/1.71 |
| 50B | 0.80 | 27.10% | 1.70 | −18.9% | 1.43 | 26.05/1.66 | 28.04/1.73 |
| 50B | 0.90 | 28.01% | 1.67 | −19.6% | 1.43 | 26.35/1.58 | 29.52/1.75 |
| 50B | 0.94 | 28.89% | 1.69 | −19.6% | 1.48 | 27.86/1.61 | 29.80/1.77 |

**Slope risk-cost 70→90:** 20B = **+0.56pp CAGR / −0.12 Sharpe / −0.14 Calmar / −2.0pp DD**; 50B = +1.26pp / −0.09 / −0.08 / −1.9pp. OOS còn rõ hơn: 20B chỉ +0.33pp CAGR với Sharpe −0.07; 50B +2.82pp với Sharpe +0.04.
**Capacity phase-1:** ADV-cap 20%ADV enforce nhưng KHÔNG bind ở cả 2 NAV — 15/15 state-flip unwind xong trong 1 phiên. Kênh capacity không phân biệt 20B vs 50B.
**VERDICT: premise REFUTED (đảo ngược).** Ở NAV nhỏ, tăng park mua ÍT CAGR hơn và trả NHIỀU risk hơn so với 50B — vì 2 book lõi ở 20B đã chạy giàu hơn (28.9% vs 26.8% baseline), phần park thêm chỉ cộng DD. **GIỮ park=0.70 ở mọi NAV hiện hành. Không đổi production/paper.** Nhất quán reference 50B cũ (70→94→100: Sharpe 1.78→1.66→1.65, job _130720; batch này 1.76→1.69, drift ~0.02 đã biết).
**Ghi chú canonical (§8):** run anchor 50B p70 (đúng config pin R3, đúng $DNA_PYEXE) đã regenerate `..._etfliqcustompitg_wtnamecap.csv` as-of 2026-07-09 (drift −1.30pp vs pin 28.05% — đúng cỡ batch/as-of drift đã ghi nhận trong registry). Nội dung cũ (park94 từ job _130720) backup tại `data/park94_50B_job130720_backup.csv`.

## 2026-07-09 — Audit fill thật SpaceX+ZaloPay từ go-live vs fill-timing edge (user nghi "mua xong lỗ ngay trong phiên") — job Taylor_20260709_101602
**Nguồn:** broker raw `dnse_raw_2026-07-0*.jsonl` (final state per order-id, KHÔNG dùng journal-only vì 07-02 double-buy) × OHLC `data/bq_cache/ticker/2026.parquet`. 92 order khớp (59 BUY, 33 SELL); 58 BUY có OHLC (07-09 chưa sync), tổng mua 1.472B VND.
**BUY value-weighted:** vsOpen **+3.4bps** (cơ chế khớp sạch — mua sát giá arrival, chase thấp); vsClose **+41.7bps** (≈ −6.5M MTM cuối phiên); vsLow +110.5bps; range-position 68%. **Per-day vsClose: 07-01 −21.0 / 07-02 +76.7 / 07-07 −32.6 / 07-08 −6.7** → toàn bộ tổn thất = 1 ngày 07-02 (deploy 915.6M lúc 09:15, bank fade cả phiên, ≈ −7.0M); 3/4 ngày mua CÓ LÃI tại close. Day-level mean +4.1bps, sd 49.6, n=4, **t=0.17** = nhiễu thuần. Power: noise 110-220bps cần **~156-625 buy-days** cho t=2 → live/paper KHÔNG BAO GIỜ tự chứng minh edge 17.6bps trong vài tuần; edge đứng trên backtest lịch sử (t=12.0) như thiết kế gate 30-06 (mechanics-gate, không phải edge-gate).
**SELL (07-06 trim):** vsOpen −26.6bps VW, vsClose +105.4bps VW (bán sáng/13:00 trên ngày fade = tốt) — hướng khớp research SELL-at-open.
**Bug đo lường tìm thấy + đã sửa:** `execution_quality_review.py` đếm cả journal LIVE, mà live-gate ép mult=1.0 → nhãn `ft:in-window` VÔ NGHĨA trên mọi lệnh live 09:15 → "98% adherence/410 placements" là GIẢ. Sau filter paper-only (exec_main_*): **6 placements / 1 phiên / 0 fill trong cửa sổ sáng 10:45-11:15** — cơ chế delay-BUY-sáng CHƯA TỪNG chạy thật lần nào (6 lệnh paper 07-07 đặt 14:19 = nhánh chiều mult=1.0 by design; main 07-08/09 không có lệnh). Evidence-rate ≈ 0 → checkpoint cuối-07 sẽ rỗng nếu không sửa lịch paper main chạy phiên sáng có BUY.
**VERDICT:** cảm nhận user ĐÚNG về giá trị (−41.7bps VW) nhưng nguyên nhân = trôi thị trường 1 ngày 07-02, KHÔNG phải lỗi cơ chế khớp (vsOpen +3.4bps). KHÔNG đẩy nhanh flip toàn bộ (chi phí chờ hiện tại ~176k VND/100M mua, buy-volume đang nhỏ; ngày đắt thật là deploy lớn kế tiếp = LAG refill cuối 07 → checkpoint cuối-07 vẫn đúng thời điểm, flip TRƯỚC deploy đó nếu mechanics sạch). Điều kiện flip (mechanics): ≥5 phiên paper có BUY fill trong cửa sổ sáng + 0 reject + không lệnh treo bất thường → quant-skeptic → user sign-off. Option trung gian nếu user muốn sớm: pilot flip CHỈ ZaloPay (cash-only, lệnh nhỏ) trước SpaceX. Quyết định ở user.

## 2026-07-11 — F3 audit money-path: SIGNAL_V11 đọc bảng base thay vì dt5g_live trong pt_v4/pt_v22 — đo tác động, verdict C (cần user quyết) — job Taylor_20260711_051033
**Bối cảnh:** audit `Taylor_20260711_031821` phát hiện `signal_v11_sql.py` forward-fill `state5` từ `tav2_bq.vnindex_5state` (v3.4b BASE) — `golive_recommend_v23.py:77` (LIVE) đã patch `.replace(...)` sang `dt5g_live`, nhưng `pt_v4_dt5g.py`/`pt_v22_dt5g.py` (sổ tín hiệu production) VÀ `pt_v23_audit_2014.py` (baseline R3 pin 28.05%) dùng SIGNAL_V11 thô = base. Docstring golive nói "SAME logic as pt_v22" — không còn đúng.
**Đo (script `data/f3_exp/f3_signal_diff.py`, DuckDB cache, 2014-01-01→2026-07-10, 713.056 signal rows mỗi bên, merge 100% both):**
- State-diff base vs dt5g_live: 1.085/3.121 phiên (34,8%); bucket-diff (play_type-relevant {1,2}/{3}/{4,5}): **882 phiên (28,3%)**, 72 run, mean 12,2 phiên/run. Ma trận bucket: 12→3: 360d, 45→3: 212d, 3→12: 135d, 45←3: 79d, 12→45: 96d.
- play_type flips: 134.166 rows (18,8%) — đa số AVOID_bear↔PASS/WAIT (không actionable). **BUY-relevant: 13.068 rows = ~37% khối lượng BUY-signal** (base 34.776 vs dt5g 33.645 BUY rows, net −3,3%), trải 812/3.122 ngày, mọi năm 2014-2026 (đỉnh 2021: 3.547, 2025: 2.913). → play_type = CHÍNH entry gate BAL book, tác động MATERIAL, không phải phần phụ.
- **Live-era 06-11→nay: 131 BUY rows chỉ tồn tại dưới base, 0 chiều ngược** — toàn DEEP_VALUE_RECOVERY/MOMENTUM_A (tier BULL-only) từ cửa sổ BULL GIẢ 06-29→07-09 (bug EW-leg, base commit BULL(4), dt5g giữ NEUTRAL(3)). Sổ pt_v22 ĐÃ vào PVD/TVN/VCG/TLD/TPB/ASP theo tín hiệu giả; **TVN+TPB (DEEP_VALUE_RECOVERY, ~5,4B paper) đang là open positions**. Đã verify plan SpaceX 07-01→07-13: KHÔNG lệnh live nào từ nhóm này (plan hiện chỉ trade parking sleeve; DollarBill đọc golive recs dt5g-gated) → **lệnh live sạch, nhưng mệnh đề "live không bị ảnh hưởng bởi bug EW-leg" cần đính chính: sổ tín hiệu production đã hành động theo BULL giả 9 phiên**. pt_v22 chạm money-path gián tiếp: w_LAG band-trigger (golive đọc logs pt_v22), bối cảnh plan DollarBill, EOD paper report, V23Strategy mirror (chưa wire cron).
- Tự lành: tracker replay FULL từ START_DATE mỗi run (CSV = output thuần) → sau cron publish base-fix thứ Hai 07-13 18:30, fake entries tự biến mất khỏi sổ (cần verify sau publish). Fix F3 giải quyết lệch CẤU TRÚC 28,3% ngày, không chỉ episode này.
**VERDICT: C — không tự fix, cần user quyết.** Lý do: đây là lựa chọn "giữ nhất quán với AI": fix pt_v4/pt_v22→dt5g_live (1 dòng .replace như golive:77) = khớp LIVE nhưng lệch baseline R3 pin; giữ nguyên = khớp baseline nhưng sổ tín hiệu tiếp tục lệch live 28,3% ngày (đã có bằng chứng hại thật). **Khuyến nghị A cho tracker** + follow-up re-pin baseline (rerun pt_v23_audit 50B với dt5g swap, so 28.05%, quant-skeptic, user duyệt re-pin registry) — vì baseline hiện cũng KHÔNG mô tả config live (golive đã dt5g từ trước), lệch baseline-vs-live tồn tại sẵn, fix tracker không tạo lệch mới mà chỉ dời nó về đúng chỗ. Chưa làm NAV-level sandbox rerun (nguy cơ đè log production §8 + timeout); nếu user chọn A: copy tracker vào sandbox, redirect output, rerun 06-11→nay trước/sau, rồi mới sửa file thật.
**Artifacts:** `data/f3_exp/f3_signal_diff.py` + `.log` + `f3_playtype_flips.csv` (134k rows). Không đổi production/paper/registry-pin nào.

## 2026-07-11 — RE-PIN BASELINE R3 (DT5G swap trong SIGNAL_V11) — user duyệt, job Taylor_20260711_070437 (nối trace Taylor_20260711_064350)
**Việc:** hoàn tất chuỗi F3 — `pt_v23_audit_2014.py:524` (baseline R3) là consumer cuối cùng còn đọc play_type/state5 từ bảng base `tav2_bq.vnindex_5state` (v3.4b) qua SIGNAL_V11 thô. Apply đúng 1 dòng `.replace("tav2_bq.vnindex_5state AS s", STATE_TABLE + " AS s")` — mirror `golive_recommend_v23.py:77` và commit `0537514` (pt_v4/pt_v22). Baseline giờ mô tả ĐÚNG config live (golive đã dt5g từ trước).
**Lệnh regenerate (ĐÚNG lệnh pin, đúng `$DNA_PYEXE`):** `BQ_CACHE_THREADS=1 NAV_TOTAL_B=50 ETF_LIQ=custompitg BASKET_WT=namecap BASKET_SELECT=yieldcombo PARK_STATES="3:0.7" AUDIT_END=2026-06-19 $DNA_PYEXE pt_v23_audit_2014.py v23a none postbull 0 edge` → CSV canonical `data/v23_golive_audit_2014_now_matpostbull_shrink0_edge_etfliqcustompitg_wtnamecap.csv` (log `data/run_r3_repin_dt5g_20260711.log`).

| R3 @50B NEUTRAL-only | CAGR | Sharpe | MaxDD | Calmar | Final NAV |
|---|---|---|---|---|---|
| Pin cũ (snapshot 06-19, re-pin 06-25, base-table play_type) | 28.05% | 1.86 | −17.5% | 1.60 | — |
| Base-table đương thời (probe cùng ngày 07-11, cùng cache) | 27.44% | 1.81 | −17.6% | 1.56 | 1.025,68B |
| **PIN MỚI (DT5G play_type, snapshot 07-11)** | **28.82%** | **1.90** | **−15.7%** | **1.83** | 1.172,70B |

**Phân rã +0.77pp (28.05→28.82):** data-drift as-of (06-25→07-11 cache) = **−0.61pp** (28.05→27.44, cùng cỡ drift −1.30pp đã ghi 07-09) + **hiệu ứng dt5g thuần = +1.38pp** (27.44→28.82, A/B cùng ngày cùng cache, chỉ khác 1 biến = bảng state trong SIGNAL_V11). Hiệu ứng dt5g cải thiện ĐỒNG LOẠT risk-adjusted: Sharpe +0.09, MaxDD +1.9pp nông hơn, Calmar +0.27. Driver lớn nhất: 2025 (base whipsaw EX-BULL → EXBULL-suppress chặn momentum; dt5g giữ BULL/NEUTRAL → +35.64%→+54.78%); đổi lại 2018 35.45→31.36, 2019 16.59→13.10 (dt5g de-risk chậm hơn vào bear) — net dương rõ.
**Verify (§8 đủ 3 bước):** (1) self-check **0 VND** BAL+LAG (cash-flow + final NAV identity), borrow 0, max gross 1.000; (2) recompute độc lập `$DNA_PYEXE extract_peryear.py <CSV>` → **FULL 28.82%** khớp chính xác print (IS 25.86% / OOS 31.59% — OOS > IS, cấu trúc walk-forward giữ nguyên); (3) probe đối chứng cũng self-check 0 VND (`data/f3_exp/pt_v23_basetable_probe_20260711.py` + log + CSV `data/f3_exp/v23_basetable_probe_20260711.csv` — §8 experiment name, không đụng canonical).
**DSR/PBO annex re-run trên pin mới (`dsr_pbo_annex.py`, log `data/run_dsr_pbo_annex_repin_20260711.log` — chạy lại lần 2 cùng ngày để verify, khớp chính xác):** DSR = **1.0000** @ mọi N (80 CSV/120/200), ann-SR (convention annex, daily combined_nav) 1.829; **PBO = 0.209** (~y hệt 0.20 cũ); bootstrap circular-block L=21: CAGR 5th-pct **20.1%** (cũ 18.6%), MaxDD 5th-pct **−26.1%** (anchor cũ ~−29%). Robustness KHÔNG suy giảm. N trials: +1 (swap này không phải tuning — là data-source correctness fix, không chọn từ họ config).
**Backup/revert:** CSV canonical cũ (nội dung 07-09 anchor) tại `data/v23_golive_audit_2014_now_matpostbull_shrink0_edge_etfliqcustompitg_wtnamecap_pre_dt5g_repin_20260711_backup.csv`; revert code = bỏ 1 dòng `.replace` tại `pt_v23_audit_2014.py:524-527`.
**⭐ Số tham chiếu chính thức V2.4/R3 từ 2026-07-11: CAGR 28.82% / Sharpe 1.90 / MaxDD −15.7% / Calmar 1.83.** Mọi so sánh trước/sau ngày này phải nói rõ đang so với pin nào.

## 2026-07-11 — VALIDATE fa_ratings_8l MIGRATION (backtest song song, KHÔNG wire) — job Taylor_20260711_094714 — VERDICT: **KHÔNG MIGRATE as-is**
**Việc:** user duyệt hướng (B) — backtest song song trước khi quyết đổi nguồn `fa_tier` của SIGNAL_V11/pt_v22/pt_v23 từ `tav2_bq.fa_ratings` (STATIC, đóng băng 2026-05-10) sang `tav2_bq.fa_ratings_8l` (as-of PIT, refresh tay 06-20). Đo trước đó: chỉ 34% trùng tier / 80% lệch ≤1 bậc trên 659 mã chung → đây là ĐỔI SIGNAL. Kết quả đo: **đổi làm hệ KÉM ĐI toàn diện, đặc biệt OOS** → giữ nguyên `fa_ratings`.
**Setup (đúng §8, không đụng canonical):** probe copy `data/fa8l_exp/pt_v23_fatier8l_probe_20260711.py` = `pt_v23_audit_2014.py` + đúng 2 swap SQL (`fa_dated` trong SIGNAL_V11 + D1 CTE: `tav2_bq.fa_ratings` → `tav2_bq.fa_ratings_8l`) + AUDIT_PATH override ra `data/fa8l_exp/`. Lệnh = ĐÚNG lệnh pin R3 (`BQ_CACHE_THREADS=1 NAV_TOTAL_B=50 ETF_LIQ=custompitg BASKET_WT=namecap BASKET_SELECT=yieldcombo PARK_STATES="3:0.7" AUDIT_END=2026-06-19 $DNA_PYEXE ... v23a none postbull 0 edge`). 2 mapping thử: **tier8l** = cột `tier` có sẵn của bảng 8l (panel A–E built-for-purpose: compounder = per-quarter percentile core_score, nhóm nhỏ = 1→A..5→E, rating 5 ép E, forensic override E — phân phối ~trùng legacy) và **rating8l** = map thô rating 1→A..5→E.
**Reproducibility:** control legacy chạy lại → **byte-identical CSV canonical** (28.82/1.90/−15.7/1.83); run tier8l được chạy ĐỘC LẬP 2 lần (2 process khác nhau cùng ngày) → **byte-identical nhau** (3.278.611 bytes). Self-check **0 VND** (BAL+LAG cash-flow + final-NAV identity) cả 4 run, borrow 0, max gross 1.000, threads=1.

| Config @50B (A/B đương thời, cùng cache 07-11) | FULL CAGR | Sh(252) | MaxDD | Calmar | IS 2014-19 CAGR | OOS 2020+ CAGR | OOS Calmar |
|---|---|---|---|---|---|---|---|
| **legacy control (= PIN R3)** | **28.82%** | 1.90 | **−15.7%** | **1.83** | 25.86% | **31.59%** | 2.01 |
| tier8l (đề xuất migrate chính) | 27.15% | 1.80 | −17.7% | 1.53 | 26.18% | 28.04% | 1.59 |
| rating8l (map thô) | 27.85% | 1.83 | −17.7% | 1.57 | 26.18% | 29.39% | 1.66 |

**Chữ ký xấu nhất — degradation DỒN VÀO OOS:** IS hai biến thể 8l đều NHỈNH hơn (+0.32pp) nhưng OOS tier8l **−3.55pp** (31.59→28.04), rating8l −2.20pp, MaxDD sâu thêm 2.0pp (đều rơi vào OOS). Per-year delta (tier8l vs control): 2020 **−12.1pp**, 2025 **−12.2pp**, 2026 −4.3pp; bù lại 2015 +3.9/2017 +5.4/2021 +5.0/2024 +3.7. **Per-year LOO (log `data/fa8l_exp/compare_out_20260711.log`): edge tier8l ÂM sau khi bỏ BẤT KỲ năm nào** (min −1.96pp, max −0.54pp) → suy giảm là BROAD, không phải 1-2 năm xui; rating8l chỉ dương (+0.06pp, ~0) khi bỏ đúng 2025. DSR cả 3 =1.0000 (không phân biệt được ở mức Sharpe này — KHÔNG dùng làm lý do); PBO family+2 trials = 0.238 (ổn); bootstrap L=21: 5th-pct CAGR 20.1%→18.3/18.8%, MaxDD 5th −26.1%→−28.2/−28.6%, P(DD<−30%) 1.5%→2.9/3.1% — **tail risk xấu đi rõ**.
**Đọc kết quả:** SIGNAL_V11 bucket logic (C/D momentum, A/B compounder, E avoid, banking ±10 theo tier) được tune trên phân phối/semantics của legacy `fa_ratings`; swap nguồn tier là đổi signal và số đo xác nhận drop-in thay thế làm hệ kém đi (~900 mã trước NULL nay có tier + 66% mã đổi bucket → hành vi BUY đổi material, và đổi theo hướng XẤU ở OOS).
**KHUYẾN NGHỊ (căn cứ số đo, chờ user + quant-skeptic):** (1) **KHÔNG migrate drop-in.** Giữ `fa_ratings` làm nguồn `fa_tier` production. (2) Deadline thật vẫn còn nguyên: `fa_ratings` đóng băng 2026-05-10, đủ phủ mùa Q1/2026, thành SAI DẦN khi BCTC Q2/2026 về (~cuối 07) — cần quyết hướng xử lý TRƯỚC đầu tháng 8 (lựa chọn: giữ static thêm 1 mùa chấp nhận tier cũ dần / hybrid NULL-fallback / re-tune bucket SIGNAL_V11 trên 8L như một dự án signal riêng có validation đầy đủ). (3) Nếu chọn re-tune: phải khai báo N trials + DSR/PBO như mọi thay đổi signal.
**Files:** toàn bộ trong `data/fa8l_exp/` (probe script, 4 CSV experiment, 4 log run, `fa8l_compare_20260711.py` + `compare_out_20260711.log`). Canonical KHÔNG bị ghi đè (verify mtime 14:15 + cmp byte-identical control copy).

## 2026-07-11 — PHASE 2 fa8l RE-TUNE: full-harness validation 3 finalist — job Taylor_20260711_133127 — VERDICT: **CP2 NO-GO CẢ 3 (F1/F6/F12)**
**Việc:** Phase 2 của dự án re-tune SIGNAL_V11 trên `fa_ratings_8l` (plan `mike/agents/Taylor/plan_fa8l_retune_20260711.md`, CP1 PASS 12/12 proxy). Full-harness `pt_v23_audit` 50B ĐÚNG lệnh pin R3 (`BQ_CACHE_THREADS=1 NAV_TOTAL_B=50 ETF_LIQ=custompitg BASKET_WT=namecap BASKET_SELECT=yieldcombo PARK_STATES="3:0.7" AUDIT_END=2026-06-19 $DNA_PYEXE data/fa8l_exp/pt_v23_fa8l_phase2_20260711.py v23a none postbull 0 edge`, env `FA8L_CFG/FA8L_COV/FA8L_RUN`). 9 run (3 finalist × {full_r1, full_r2, legfoot_r1}): self-check **0 VND** cả 9, byte-repro r1==r2 cả 3 finalist, LAG book identical control (đổi đúng BAL). KHÔNG trial mới — N-ledger giữ 16.

| Config @50B (control = PIN R3) | FULL CAGR/Sh/DD/Cal | IS CAGR/Cal | OOS CAGR/Sh/DD/Cal | LOO min edge | ex-2021 edge | P(DD<−30%) |
|---|---|---|---|---|---|---|
| **control legacy** | **28.82%/1.83/−15.7/1.83** | 25.86/1.98 | **31.59%/1.94/−15.7/2.01** | — | — | 1.5% |
| F1_gate_lean full | 25.49/1.60/−18.0/1.41 | 25.84/2.13 | 25.13/1.55/−18.0/1.39 | −3.92pp | −2.99pp | 5.5% |
| F1 legfoot | 27.08/1.69/−16.9/1.60 | 25.79/2.08 | 28.25/1.73/−16.9/1.67 | — | — | — |
| F6_n_strict full | 26.72/1.68/−17.1/1.57 | 24.99/1.78 | 28.32/1.72/−17.1/1.66 | −2.69pp | −2.02pp | 4.2% |
| F6 legfoot | 27.41/1.71/−17.0/1.61 | 25.46/1.82 | 29.22/1.77/−17.0/1.72 | — | — | — |
| F12_dvr_23 full | 27.36/1.71/−16.9/1.62 | 25.90/2.05 | 28.69/1.76/−16.9/1.70 | −2.50pp | −2.50pp | 3.7% |
| F12 legfoot | 27.43/1.72/−16.9/1.62 | 25.74/2.05 | 28.99/1.79/−16.9/1.71 | — | — | — |

**CP2 (5 tiêu chí cứng khai báo trước): cả 3 NO-GO.** Fail #1 (OOS CAGR cần ≥31.09 & Calmar ≥2.01 — tốt nhất F12 28.69/1.70), fail #2 (LOO edge ÂM khi bỏ BẤT KỲ năm nào, cả ex-2021), fail #3 (tail: P(DD<−30%) 3.7–5.5% vs control 1.5%+0.5); pass #4 (PBO 0.199, CSCV 83 config registry+3 finalist) + #5 (edge âm NHẤT QUÁN dưới cả 2 universe-policy — không đảo dấu). DSR N=16 =1.0000 mọi biến thể (không phân biệt ở Sharpe này, không dùng làm căn cứ).
**Per-year signature chung cả 3:** thua đậm 2020 (−8..−10pp), 2022 (−3.5..−7.5), 2025 (−9..−21), 2026 (−4..−8); F12 2021 +20.95pp = outlier 1 năm làm đẹp số full (LOO ex-2021 −2.50 vs full-geo −1.43). Correlation per-year-delta F1↔F6 0.89, F1↔F12 0.41.
**Root cause gap proxy(+1.2..1.7pp OOS) vs harness(−2.9..−6.5pp OOS) — trace bằng TX attribution:** (1) **MOM_N là trục gãy chính**: control +44B OOS → F1 −35B / F12 −33B / F6 −25B (cả gate r≤3 KHÔNG cứu); lỗ dồn 2025–26 vào junk nhỏ (HHS/NNC/TV1/PVC) mà legacy footprint ngầm chặn (MOM_N legacy đòi tier C/D nên NULL-coverage bị loại) — nghiêm trọng nhất cho phối hợp với DT5G vì NEUTRAL là state phổ biến nhất → MOM_N = kênh entry chính; (2) DVR r=3 (F1) sập +193B→+50B OOS, r∈{2,3} (F12) hồi 1 phần +116B; (3) D1 ≤4 flood RE_BACKLOG entries (2020: 123 vs 80) gây displacement trong book 12-slot; (4) proxy signal-level không mô hình slot-displacement/idle-cash/2022 (đã khai caveat từ Phase 1). Đảo chiều đáng chú ý: dưới bucket redesign, **full-coverage 8L thành ÂM so legfoot** (F1 full 25.13 < legfoot 28.25 OOS) — kết quả 0b "coverage +0.88pp" KHÔNG chuyển giao sang bucket mới; footprint legacy tự nó là 1 quality filter.
**Kết luận nghiệp vụ:** hướng (c) re-tune bucket trên thang 8L gốc — như pre-registered — bị bác ở mức full-harness. Đề xuất fallback theo plan (user quyết): giữ `fa_ratings` static + xử staleness riêng / hybrid E-gate-only (CHƯA đo — cần family mới nếu muốn đo) / rebuild legacy builder. Caveat trung thực: backtest control dùng giá trị lịch sử fa_ratings lúc còn fresh — edge của control KHÔNG bảo chứng cho fa_ratings đóng băng sau mùa BCTC Q2/2026.
**Files:** `data/fa8l_exp/pt_v23_fa8l_phase2_20260711.py` (harness §8), 7 CSV `v23_fa8l_retune_phase2_*`, 9 log `run_phase2_*`, `phase2_compare_20260711.py` + `phase2_compare_out_20260711.log`. Canonical không đụng.

## 2026-07-12 — DVR-8L SIZING-TILT (nhánh (b) momentum-deals) — job Taylor_20260711_235305 (backtest) + Taylor_20260712_010527 (đóng) — VERDICT: **CP-DVR1 NO-GO CẢ 3 (R1/R2/R3)**
**Việc:** trial nhánh (b) sau CP1 NO-GO momentum-deals — khai thác insight "8L rating+route phân tách rõ ở kênh DVR" thành sizing-tilt entry-time (plan `mike/agents/Taylor/plan_dvr_8l_sizing_20260712.md`, user duyệt nguyên trạng, N=5 đóng sổ, không tune ngưỡng — rating≥4/route COMPOUNDER+POWER/size 10/5/2.5% đều pre-registered từ prior art). Harness `pt_v23_audit` integrated @50B threads=1 đúng lệnh pin R3, output `_exp_dvr8lbase/r1/r2/r3/r2h75` (không đè canonical). Self-check **0 VND cả 5 run**; base tái lập ĐÚNG R3 re-pinned 28.82/1.90/−15.7/1.83; PIT spot-check 20 signal-rows + 14 TX-entries = 0 FAIL (`data/dvr8l_exp/spotcheck_result_20260712.log`). Số verify độc lập từ CSV (recompute per-year + LOO re-chain), khớp 100% engine log.

| Config @50B | FULL | IS 14–19 | OOS 20+ | OOS Cal | MaxDD | Cal | Sh | LOO min (ex-yr) |
|---|---|---|---|---|---|---|---|---|
| **base (R3 pin)** | **28.82** | 25.86 | **31.59** | 2.012 | −15.70 | 1.835 | 1.90 | — |
| R1 route-tilt | 28.19 | 24.84 | 31.34 | 2.005 | −15.63 | 1.803 | 1.87 | âm CẢ 13 năm |
| R2 fragility-tilt | 29.72 | 25.69 | 33.56 | 2.136 | −15.71 | 1.892 | 1.95 | **+0.014pp (ex-2021)** |
| R3 combined | 27.97 | 25.70 | 30.08 | 1.915 | −15.71 | 1.781 | 1.86 | âm cả 13 năm |
| R2h75 (sens 7.5%) | 29.74 | 25.63 | 33.66 | 2.143 | −15.71 | 1.894 | 1.95 | **−0.077pp (ex-2021, ÂM)** |

**R1/R3 fail thẳng câu chữ** (OOS < base; R1 thêm IS −1.02pp > tolerance 0.3; LOO âm mọi năm) — trục route V=0.259 mạnh nhất ở signal-level KHÔNG dịch thành NAV edge (half-size COMPOUNDER phạt breadth đau hơn phần né được). **R2 pass câu chữ 4/5 gate đo được nhưng NO-GO theo tinh thần** (user quyết định trực tiếp, không cần DSR): per-year delta = 2018 −1.16 / 2020 **−3.91** / **2021 +17.89** / 2022 −0.32 / 2024 +1.88 / 2025 +2.51 / 2026 +1.10 → toàn bộ +0.90pp Full dồn đúng 1 năm 2021 (48% mẫu DVR labeled — caveat khai báo trước §8.2), ex-2021 edge +0.014pp ≈ 0; sensitivity 7.5% flip dấu ex-2021 thành ÂM → letter-pass của R2 là may mắn ranh giới. Đúng chữ ký F12/fa8l-CP2 (2021-outlier làm đẹp full) — chuẩn đã bác F12 thì bác R2. DSR KHÔNG chạy (quyết định user — moot khi NO-GO); N-ledger 5/5 ĐÓNG, không mở thêm.
**Kết luận nghiệp vụ:** toàn chuỗi momentum-deals ĐÓNG (Phase 1 CP1 NO-GO 0/13 feature + nhánh (b) CP-DVR1 NO-GO). Khuyến nghị Phase 1 giữ nguyên hiệu lực: đóng/thu hẹp MOM_N/MOM_S, tái phân bổ về DVR/RE_BACKLOG (chờ user quyết). Bài học lặp lại: signal-level separation (Cliff δ/Cramér V) ≠ NAV-level edge — proxy vs harness gap y hệt fa8l Phase 1→2. Production V2.4/R3 không đổi.
**Files:** 5 CSV `v23_golive_audit_..._exp_dvr8l*`, log+spotcheck `data/dvr8l_exp/`, plan doc section "CP-DVR1 KẾT QUẢ". `data/dvr8l_exp/dsr_dvr8l_20260712.py` tồn tại nhưng không chạy (theo quyết định user).

## 2026-07-12 — ĐO TÁC ĐỘNG ĐÓNG KÊNH MOM TRONG SIGNAL_V11 (production scoping) — job Taylor_20260712_012515 — VERDICT: **Scope A (−MOM_N,−MOM_S) = khuyến nghị đóng (governance); Scope B (−cả family) = BÁC**
**Việc:** đo tác động THẬT của việc đóng kênh MOM lên toàn book V2.4/R3 trước khi sửa code sống (user duyệt chủ trương sau CP1 NO-GO + CP-DVR1 NO-GO). Harness `pt_v23_audit_2014.py` + knob mới `BAL_DROP_TIERS` (env, unset = byte-identical, tag `_exp_drop*` — §8 an toàn, không thể đè canonical). 3 run contemporaneous cache-vintage đúng lệnh pin R3 @50B threads=1; **self-check 0 VND cả 3**; control tái lập pin CHÍNH XÁC 28.82/1.90/−15.7/1.83; engine print == recompute độc lập từ CSV.

| Run @50B | FULL | Sh | MaxDD | Cal | IS | OOS | OOS Cal |
|---|---|---|---|---|---|---|---|
| control (dropnone) | **28.82** | 1.90 | −15.7 | 1.83 | 25.86 | 31.59 | 2.01 |
| Scope A (−MOM_N,−MOM_S) | 27.84 | 1.84 | −18.2 | 1.53 | 23.15 | **32.30** | 1.77 |
| Scope B (−MEGA,−MOM,−MOM_N,−MOM_S) | 26.62 | 1.78 | −18.2 | 1.46 | 23.31 | 29.71 | 1.63 |

**Cửa sổ (delta vs control):** Scope A: OOS +0.74pp, OOS ex-2021 +0.11pp, 2022+ +1.03pp, 2024+ +0.65pp (gain KHÔNG phải 2021-carry — khác chữ ký R2/F12); chi phí dồn IS 2017 −8.5/2018 −7.7/2020 −4.3 (+2025 −3.8). Scope B: ÂM mọi cửa sổ (OOS −1.85, ex-2021 −1.25, 2024+ −1.79) → MOMENTUM/MEGA generic BULL-only vẫn đóng góp thật, CP1 không phủ chúng — **không đóng lây**. MaxDD cả 3 run cùng episode 2020-07-27; era gần DD không đổi (2024+: −12.3/−11.8/−12.5). LOO Scope A: full-delta −0.97pp âm ở cả 13 phép trung-hòa (broad-based, carrier lớn nhất 2017). DSR 1.0000 cả 2 (N=2 pre-registered, PBO n/a <8 → LOO thay). LAG book byte-identical 3 run (allocator không đụng); vốn giải phóng → DVR 710→780 + parking đúng thiết kế; path-dependence: MEGA fire 5× dưới Scope A (control 0×).
**Kết luận nghiệp vụ:** đóng MOM_N+MOM_S = quyết định risk-governance với giá đo được (FULL −0.97pp, DD kịch bản 2020 sâu thêm 2.5pp) nhưng regime hậu-2021 hoà-tới-dương; đóng cả family bị bác. Cơ chế implement đề xuất: bỏ tier khỏi TIER_BAL ở 3 consumer (golive_recommend_v23:47, pt_v22_dt5g:92, pt_v4_dt5g:61), KHÔNG sửa signal_v11_sql.py (label giữ làm diagnostics), rollback 1 dòng/file. Nếu duyệt: re-pin R3 → ≈27.84/1.84/−18.2/1.53 + cập nhật KB. **CHƯA sửa code sống — chờ user duyệt phạm vi + quant-skeptic.**
**Files:** plan `mike/agents/Taylor/plan_close_mom_20260712.md`; 3 CSV `v23_golive_audit_..._exp_dropnone/_exp_dropMOMN-MOMS/_exp_dropMEGA-MOM-MOMN-MOMS`; log + `analyze_momclose.py` + runner trong `data/momdeal_exp/`. Canonical không đụng.

## 2026-07-12 — RE-PIN BASELINE R3 (ĐÓNG KÊNH MOM_N/MOM_S — Scope A, user sign-off CUỐI CÙNG) — job Taylor_20260712_025715
**Việc:** thực thi production change đã duyệt trọn chuỗi quyết định: momdeal Phase 1 **CP1 NO-GO** (0/13 feature qua gate pre-registered, thành công MOM = dồn mẫu 2020-21) → nhánh (b) **CP-DVR1 NO-GO** → đo Scope A/B (job _012515) → tách MOM_N vs MOM_S (job _022816: Scope C backtest + Phase-1b regime-split) — mỗi bước quant-skeptic CONFIRMED — → **user duyệt CUỐI: Scope A** (đóng MOMENTUM_N + MOMENTUM_S, GIỮ MOMENTUM/MEGA generic).
**Code (rollback = revert 1 dòng/file):** bỏ `MOMENTUM_N`,`MOMENTUM_S` khỏi `TIER_BAL` ở 3 consumer production — `deploy_golive_dt5g_v4/golive_recommend_v23.py:47` (**money-path** SpaceX/ZaloPay), `pt_v22_dt5g.py:92` (sổ tín hiệu production), `pt_v4_dt5g.py:61` (paper mirror) — + default `TIER_BAL` của harness canonical `pt_v23_audit_2014.py:499` cùng commit (backtest == production, không lệch). KHÔNG sửa `signal_v11_sql.py` (label MOM giữ nguyên làm diagnostics, đúng plan §2). Safety xác nhận trước khi sửa: BAL/LAG live RỖNG (NEUTRAL parking từ ~04/2026) — không vị thế MOM nào bị ép thoát; PSI MOM_N_W trong sổ paper pt_v22 = case plan §2 đã dự liệu (tự thoát theo exit rule, đóng kênh chỉ chặn entry mới).
**Lệnh regenerate (ĐÚNG lệnh pin + BQ_LOCAL_CACHE bắt buộc):** `BQ_LOCAL_CACHE=data/bq_cache BQ_CACHE_THREADS=1 NAV_TOTAL_B=50 ETF_LIQ=custompitg BASKET_WT=namecap BASKET_SELECT=yieldcombo PARK_STATES="3:0.7" AUDIT_END=2026-06-19 $DNA_PYEXE pt_v23_audit_2014.py v23a none postbull 0 edge` → CSV canonical `data/v23_golive_audit_2014_now_matpostbull_shrink0_edge_etfliqcustompitg_wtnamecap.csv` (log `data/run_r3_repin_momclose_20260712_v2cache.log`).

| R3 @50B NEUTRAL-only | CAGR | Sharpe | MaxDD | Calmar | IS 14–19 | OOS 20+ |
|---|---|---|---|---|---|---|
| Pin cũ (2026-07-11, dt5g swap, TIER_BAL còn MOM_N/S) | 28.82% | 1.90 | −15.7% | 1.83 | 25.86% | 31.59% |
| **PIN MỚI (Scope A, 2026-07-12)** | **27.84%** | **1.84** | **−18.2%** | **1.53** | 23.15% | **32.30%** |

**Verify (đủ chuẩn §8):** (1) self-check **0 VND** BAL+LAG (cash-flow + final-NAV identity), borrow cost 0, max gross 1.000, threads=1; (2) CSV canonical mới **byte-identical** với `..._exp_dropMOMN-MOMS.csv` (run đo Scope A cùng cache-vintage đã quant-skeptic CONFIRMED) → DSR trên NAV daily carry nguyên **1.0000** (z=6.37; N-ledger 3 trial A/B/C pre-registered, PBO n/a <8 — thay bằng LOO 13 phép trung-hòa đã ghi plan §4.4); (3) recompute độc lập `extract_peryear.py`: FULL 27.84 / IS 23.15 / OOS 32.30 khớp chính xác engine print; recompute Sharpe/MaxDD/cửa sổ từ DAILY rows khớp (OOS 32.30 / 2022+ 21.30 / 2024+ 30.87 / OOS ex-2021 ~21.9).
**Sự cố trong lúc re-pin (bắt được nhờ kỷ luật khớp-chính-xác, không phải "gần đúng là được"):** run re-pin ĐẦU chạy thiếu `BQ_LOCAL_CACHE` (rơi về live BQ) → 28.28/1.89/−17.9/1.58 LỆCH số đã đo → DỪNG theo đúng chỉ đạo dispatch, root-cause, re-run với cache → khớp chính xác. Canonical CSV mang nội dung live-BQ sai trong ~15 phút (Chủ nhật ~10:06–10:21 ICT, không cron/consumer nào đọc trong khoảng đó); bản đúng đã đè. **Bài học ghi vào lệnh pin ở trên: `BQ_LOCAL_CACHE=data/bq_cache` giờ là PHẦN CỦA lệnh pin**, không phải env tùy chọn. *(Sửa 2026-07-22: dòng này và lệnh pin L2800 trước đây ghi `BQ_LOCAL_CACHE=1` — SAI, biến này là ĐƯỜNG DẪN nên `=1` âm thầm rơi về live BQ, đúng cái bẫy mà chính dòng này định phòng. Xem L2875/L4002.)*
**Phát hiện phụ + đóng luôn trong job:** run Scope C sáng nay (job _022816, §6.2 plan) hoá ra CŨNG chạy live-BQ — TRÁI khai báo "cùng cache vintage" §6.1. Re-run Scope C sạch (cache-vintage, log `data/momdeal_exp/run_cache_dropMOMN_clean.log`, self-check 0 VND): **28.15/1.85/−18.1/1.56**; cửa sổ OOS 32.38 / OOS ex-2021 21.30 / 2022+ 20.48 / 2024+ 30.34 — so Scope A: 32.30 / **21.92** / **21.30** / **30.87**. **Kết luận GIỮ SCOPE A không đổi và VỮNG HƠN bản báo sáng**: dưới vintage sạch, C kém A ở CẢ 3 cửa sổ hậu-2021 (kể cả 2024+ — bản live-BQ từng cho C nhỉnh ở đó, đảo lại); phần hơn FULL của C (+0.31pp) là 2021-carry thuần (2021: C +112.65 vs A +106.81). Phần 2 regime-split (MOM_S tách riêng 0/13 FDR-pass) độc lập vintage (dataset Phase 0 đông cứng) — 2 chân bằng chứng vẫn đồng thuận.
**Backup/revert:** canonical cũ (nội dung pin 07-11) tại `..._pre_momclose_repin_20260712_backup.csv`; revert code = khôi phục 2 tier vào TIER_BAL ở 4 file.
**⭐ Số tham chiếu chính thức V2.4/R3 từ 2026-07-12: CAGR 27.84% / Sharpe 1.84 / MaxDD −18.2% / Calmar 1.53** (IS 23.15% / OOS 32.30% — OOS > IS giữ nguyên cấu trúc walk-forward). Đây là re-pin **GOVERNANCE** (đóng kênh có edge lịch sử đã bị bác là không lặp lại, chi phí dồn 2017–2020, hậu-2021 hoà-tới-dương) — KHÔNG phải return-enhancer. Mọi so sánh trước/sau phải nói rõ đang so pin nào.

## 2026-07-12 — V2.5 LEVERAGE VERIFICATION (LOO per-episode + DSR, re-pinned config) — job Taylor_20260712_054553 / _063143 — VERDICT: **NO-GO (giữ DISABLED)**
**Việc:** kiểm chứng go/no-go V2.5 (= V2.4 + lever MGE 1.5 CAPIT-only) trên nền config ĐÃ re-pin 2 lần (DT5G swap 07-11 + MOM closure 07-12) — số V2.5 pinned cũ 30.05 LỖI THỜI. Phần 1 (job _054553): xác nhận nhãn "Spyros-approved" trong trading_rules.json = ĐÚNG — bus event 2026-06-27T02:59Z `mge20-tail-review-REJECT-cap-at-1.5`: REJECT MGE 2.0 / APPROVE 1.5 **có điều kiện** ("ANY S4 fire @1.5x trong 6 tháng đầu → stop+review"); phân biệt với event 06-24 "BLOCK vĩnh viễn" = config CŨ margin_tiers full-book. Phần 2-3: 6 run `pt_v25_loo_tmp_20260712.py` (copy pt_v23_audit + env `LEVER_SKIP`/`EXP_TAG`, output non-canonical `_v25chk_*` — §8 an toàn), cache-vintage `BQ_LOCAL_CACHE=data/bq_cache` threads=1, **self-check 0 VND cả 6 run** (BAL+LAG), S4 margin-call ON 0 fires, max gross 1.485 < hard 1.65.

| Run @50B (V2.5-config: R3 + recovery-park CAPIT 1.7x state-blind PE≤0.20) | FULL | Sh(252) | MaxDD | Cal | IS 14–19 | OOS 20+ |
|---|---|---|---|---|---|---|
| LF (leverage-free control) | 29.41 | 1.82 | −20.9 | 1.41 | 23.15 | 35.45 |
| **LEV (prod-spec: MGE1.5 frac.50 cap100B borrow12.5%)** | **30.34** | **1.86** | **−20.6** | **1.47** | 25.03 | 35.40 |
| LOO2020 (skip 3 lever dates 2020) | 30.30 | 1.85 | −20.4 | 1.49 | 25.03 | 35.33 |
| LOO2022 (skip 2022-12-06) | 30.34 | 1.86 | −20.6 | 1.47 | 25.03 | 35.40 |
| LOO2023 (skip 2023-04-06/06-08) | 30.34 | 1.86 | −20.6 | 1.47 | 25.03 | 35.40 |
| LEVnocap (cap 100000B — proxy live NAV nhỏ) | 30.26 | 1.85 | −20.6 | 1.47 | 25.03 | 35.26 |

**Phân rã edge lever (LEV − LF = +0.92pp FULL): KHÔNG PHẢI edge cơ chế, không sống OOS.**
- **IS +1.88pp / OOS −0.04pp** → fail thẳng quy chuẩn "edge rớt OOS = loại". Nghịch lý: cả 6 bottom-dates lever đều nằm OOS (2020-03-12/03-19/04-21, 2022-12-06, 2023-04-06/06-08) nhưng edge dồn hết IS — vì path LEV tách khỏi LF từ **2014-05-09** (~6 năm TRƯỚC lever date đầu tiên): bật machinery margin (MGE=1.5) đổi hành vi từ đầu (borrow-days BAL 54/LAG 107 rải cả IS, tổng borrow cost chỉ 1.07B VND trên NAV 1357B) → excess per-year swing ±5–12pp đổi dấu liên tục (2014 +8.1, 2020 +5.4, 2021 −6.2, 2024 −2.8, 2025 +4.8 log-pts) = **path-divergence noise (butterfly), không phải financed-exposure alpha**.
- **LOO per-episode:** 2022 + 2023 = byte-identical LEV (borrow-audit + NAV trùng từng đồng) — 2 episode này BỊ NAV-cap 100B tự vô hiệu (NAV backtest vượt 100B trước 12/2022, lever auto-disable). Chỉ 2020 (COVID) từng thực sự lever; đóng góp ròng = **+0.04pp** full CAGR (gain trực tiếp 2020 +0.58 log-pts bị noise hậu-path nuốt: LOO2020 hơn LEV +0.85 ở 2021, +0.84 ở 2022). n hiệu dụng = **1 episode cluster**.
- **LEVnocap** (đại diện đúng cho live NAV ~1B, cap không bao giờ bind → mọi episode tương lai đều lever): +0.85pp FULL / **OOS −0.19pp** — 2 episode 2022/2023 khi được phép chạy là net ÂM.
- **DSR trên excess series (LEV−LF):** SR ann ~0.29, skew +1.48, kurt 34.3 → DSR = 0.564 (N=3) / 0.352 (N=7) / 0.184 (N=20, họ lever sweeps từng so) — **RED FLAG < 0.95 ở MỌI mức N**. OOS-only excess: SR ann −0.01, DSR 0.19. DSR trên NAV tuyệt đối LEV = 1.0000 (vô nghĩa cho câu hỏi này — do beta chiến lược gốc, không phải lever). **PBO: n/a** — family 2 config, CSCV không có nghĩa; nói thẳng thay vì báo số ảo. Giới hạn thống kê: 1 episode cluster hiệu dụng → mọi inference về "edge lever" là anecdote, không phải phân phối.
**Kết luận nghiệp vụ: NO-GO — giữ V2.5 DISABLED.** Edge +1.00pp từng đo trên pin cũ không tái lập có ý nghĩa trên config production hiện hành: phần attributable cho cơ chế lever ≈ +0.04pp, OOS ≈ 0, DSR RED FLAG. Điều kiện tái xét (cụ thể): (a) tích lũy episode capitulation MỚI ngoài mẫu — theo dõi S2 trigger fire trên paper trước, KHÔNG cần bật gì ở live; (b) nếu muốn đo lại: thiết kế episode-windowed sim cô lập cơ chế khỏi full-path butterfly (so sánh trong cửa sổ ±60d quanh từng episode, cùng path nền) thay vì diff 2 full-run; gate = DSR excess ≥0.95 + OOS-positive. Nhãn Spyros-approved MGE 1.5 vẫn hiệu lực (có điều kiện S4-6M) NẾU user tương lai muốn bật trên cơ sở risk-appetite — nhưng verdict quant hôm nay: kỳ vọng ≈ 0, chỉ thêm complexity máy móc tail. Số V2.5 tham chiếu mới (nếu cần quote): LF 29.41 / LEV 30.34 (bảng trên).
**Files:** 6 CSV `..._v25chk_{LF,LEV,LOO2020,LOO2022,LOO2023,LEVnocap}.csv`, log + runner + harvest tại `data/v25chk_logs/`; harness tạm `pt_v25_loo_tmp_20260712.py` archive vào `data/v25chk_logs/` (không để repo root — §8/§10). Canonical + trading_rules.json + production KHÔNG đụng.

## 2026-07-12 — FIX SPEC-DRIFT MONEY-PATH: edge-conditional w_LAG gate vào golive_recommend_v23.py — job Taylor_20260712_072039 (nối trace Taylor_20260712_070206)
**Việc:** user duyệt fix bug phát hiện ở plan_lag_weight_20260712.md §4/§9(1): `golive_recommend_v23.py:206` (money-path — DollarBill đọc recs lập plan thật) hardcode `w_tgt = STATE_LAG_WEIGHT.get(state_today, 0.5)` = 65% VÔ ĐIỀU KIỆN ở state 3/4/5, trong khi pinned R3 (argv `v23a none postbull 0 edge`) gate tilt 0.65 theo edge-health LAG (`pt_v23_audit_2014.py:1738-1751`): mean12 (trailing-12M mean post-return LAG, causal, `data/lag_edge_health.csv`, ffill as-of ngày signal) ≥ 4% → 0.65, else 0.50. BEAR=0/CRISIS=0.50 giữ nguyên. `pt_v22_dt5g.py:762-775` ĐÃ có gate đúng từ trước — chỉ recommender drift; chính lệch này tạo REBALANCE flag GIẢ trong output 07-11 (target 65% vs current 49% = breach band ±10pp; spec đúng: 50% vs 49% = trong band).
**Fix:** port hàm `w_lag_target(state, asof)` mirror đúng harness (KHÔNG viết lại khác đi): đọc cùng CSV, `drop_duplicates("entry")`, `Series.asof` (≡ reindex-ffill của harness tại 1 ngày), cùng ngưỡng EDGE_THR=4.0, cùng nhánh notna. CSV unreadable → fail-safe 0.50 (nhánh gate-fail, bảo thủ). 1 thay đổi surgical: docstring + hàm mới + 1 dòng thay ở section 5. KHÔNG đụng gì khác.
**Verify:**
- Mirror logic vs artifact pinned R3 (`..._edge_etfliqcustompitg_wtnamecap.csv`, cột `w_lag_tgt` DAILY): **0/3107 ngày lệch** (2014-01-02 → 2026-06-19; phân bố 0.65×1113 / 0.50×1774 / 0.00×220).
- Hàm production THẬT (extract từ source qua ast): **0/40 flip-days lệch + 0/200 ngày random lệch** vs pinned CSV.
- Chạy thử recommender (BQ_LOCAL_CACHE, signal date 2026-07-10): `[edge-alloc] mean12 = 0.5% < 4% -> w_LAG 0.50` — in đúng **50%**, current 50% → "trong band, không rebalance" (hết REBALANCE giả).
- Selfcheck mới `edge_wlag_gate_selfcheck.py` **13/13 PASS**: gate fail→0.50 (3/4/5), pass→0.65, boundary 4.0→0.65, BEAR→0/CRISIS→0.50 bất chấp mean12, CSV missing→0.50, pre-history NaN→0.50, không còn hardcode (`w_tgt = STATE_LAG_WEIGHT.get` phải vắng mặt trong source), equivalence 40 flip-days vs pinned CSV.
**Tác động thực tế NGAY (kiểm tra thật, không giả định):** BAL/LAG đang rỗng (NEUTRAL parking từ ~04/2026), run hôm nay 0 BAL picks / 0 LAG entries → plan T+1 kế tiếp **không đổi lệnh nào** (vẫn HOLD + park 70%). Thay đổi CÓ hiệu lực ngay ở guidance: status/md giờ báo target 50% (thay 65%) và bỏ flag REBALANCE giả — tránh DollarBill sinh action rebalance không được backtest bảo chứng. Hiệu lực sizing thật: khi LAG refill (dự kiến cuối 07), slot LAG được size trên book = 50% NAV (không phải 65%) chừng nào edge-health còn < 4%. Consumers downstream (`telegram_recommend.py`, `push_recommend_v23_to_bq.py` của Mafee) đọc từ status json → tự nhận giá trị đúng, không cần sửa.
**Caveat còn treo (đã flag ở plan §4, việc Winston):** `lag_edge_health.csv` entry cuối 2026-05-11 (file mtime 07-10) — cần xác nhận writer refresh định kỳ trước khi LAG refill; nếu file đông cứng thì gate sống trên dữ liệu cũ dần. KHÔNG chạy backtest family LAG-WEIGHT (user đã quyết không cần — đây là bug-fix align spec, không phải thay đổi chiến lược).
**Rollback:** revert 1 commit (hàm + 1 dòng). Chờ quant-skeptic verify (Mike dispatch) — thay đổi chạm money-path.

## 2026-07-12 — Q-SLEEVE (rổ nhỏ quality-concentrate thay custom30V parking + thử BULL-extension) — job Taylor_20260712_080114 / _090329 — VERDICT: **NO-GO CẢ 2 TRỤC (đóng nhánh)**
> ⚠️ **ĐÍNH CHÍNH 2026-10-09 (user duyệt):** trục "rổ nhỏ thay custom30V" đo trên engine CÒN bug double-count. Chạy lại trên engine đã sửa: Q8/Q12 HẾT Ý NGHĨA (ngang control), claim "custom30V thắng nhờ breadth" KHÔNG còn đứng (chỉ thắng IS 2014-19, đảo OOS). QF8 + trục BULL-extension giữ NO-GO. Xem mục **2026-10-09 — NHÁNH 4**.
**Việc:** backtest family Q-sleeve N=5 pre-registered (`plan_quality_sleeve_20260712.md`, user duyệt 07-12): thay vehicle parking custom30V (top30, gate≤3, namecap 0.10) bằng rổ NHỎ chất lượng cao hơn — Q8-NEU (top8, gate≤2, ew, liq-floor 5B), Q12-NEU (top12, cùng gate), QF8-NEU (top8, KHÔNG rating-gate, thay bằng Đ2 fundamentals floor ROE_Min5Y≥0.10 ∧ CF_OA_3Y>0 ∧ FSCORE≥5), + trial 4 BULL-ext = winner mở park sang state 4/5 (PARK_STATES=3:0.7,4:0.7,5:0.7). Control = R3 đương thời cùng cache-vintage. Harness `pt_v23_audit_2014.py` + knobs mới env-default-OFF (`BASKET_GATE_RATING`/`BASKET_QFLOOR`/`BASKET_LIQ_FLOOR_B` tag filename theo §8, `EXP_TAG=qsleeve_*` — không đụng canonical). `BQ_LOCAL_CACHE=data/bq_cache` threads=1, **self-check 0 VND cả 5 run** (BAL+LAG), borrow cost 0 VND.
**Control tái lập pin CHÍNH XÁC: 27.84/1.84/−18.2/1.53** (IS 23.15 / OOS 32.30) — sanity đạt.

| Run @50B | FULL CAGR | Sh(252) | MaxDD | Cal | IS 14–19 | OOS 20+ (CAGR/Cal) |
|---|---|---|---|---|---|---|
| **ctrl (custom30V, pin R3)** | **27.84** | 1.84 | **−18.2** | **1.53** | **23.15** | 32.30 / 1.77 |
| Q8-NEU | 24.95 | 1.59 | −22.1 | 1.13 | 16.67 | 33.08 / 1.60 |
| Q12-NEU (winner-ít-tệ-nhất) | 24.91 | 1.63 | −22.1 | 1.13 | 16.39 | 33.29 / 1.78 |
| QF8-NEU (Đ2 floor) | 24.76 | 1.54 | −24.7 | 1.00 | 20.20 | 29.09 / 1.54 |
| Q12-BULLEXT (trial 4) | 25.88 | 1.57 | −22.1 | 1.17 | 16.87 | 34.78 / 1.87 |

**Gate CP-QS1 (§7): FAIL GẦN NHƯ TOÀN DIỆN cả 4 trial.**
- **Per-year LOO (gate quyết định): ÂM Ở MỌI NĂM BỎ-RA, cả 4 trial** (Q12-NEU: −1.5 tới −4.1pp mọi năm; ex-2020+2021 = **−4.46pp**). Phần OOS "cạnh tranh" (Q12-NEU 33.29 vs ctrl 32.30) là **carry thuần từ 2021**: per-year delta 2021 = +24.3pp (Q12) / +20.5 (Q8) / +31.2 (BULLEXT) — đúng chữ ký lỗi regime-2021 đã bác ở dự án MOM (CP1) và fa8l (F12). Bỏ 2021 là trial thua mọi cấu hình cửa sổ.
- **IS 2014-19: kém control 2.95–6.76pp** (gate cho phép tối đa −0.3pp) — rổ nhỏ ew không sống nổi giai đoạn thị trường mỏng.
- **Tail: MaxDD −22.1 tới −24.7% vs control −18.2%** — xấu hơn 3.9–6.5pp, fail.
- **Concentration diagnostic** (per-name attribution offline trên deployed capital, `diag_concentration.py`): tổng excess sleeve-vs-custom30V = **−99.84B (Q12-NEU) / −131.39B (BULLEXT)** — KHÔNG có edge dương để concentrate (test 40%-share moot); max single-name **13.24% NAV** (vượt namecap 10% của incumbent = thêm name-risk không được trả công); NEUTRAL fill-shortfall p95 = **100%** (có ngày không fill được đồng nào, mean 6.08%, 115/1912 ngày >5% — capacity KÉM HƠN control rõ); churn membership 39%/rebal (turnover cao hơn rổ 30).
- **DSR (N=5 khai báo, methodology `dsr_pbo_annex.py`; PBO n/a family<8 theo plan, LOO thay thế):** trên NAV tuyệt đối = 1.0000 (vô nghĩa — beta V2.4 gốc); trên **excess series vs control** (convention V2.5-verification): excess-SR ann **ÂM cả 4 trial** (−0.26 tới −0.48), DSR = **0.020–0.095 — RED FLAG cực nặng**, không có gì để deflate vì edge âm ngay mặt.
- **Trial 4 BULL-ext (gate riêng chặt hơn — tiền lệ 4 lần bác):** chết đúng chỗ tiền lệ chết — per-year delta **2025 = −19.53pp**, 2018 = −4.30pp (gate đòi không-âm ở 2018/2024/2025); ex-2020+2021 = −4.69pp (gate đòi ≥0). OOS 34.78 đẹp nhất bảng nhưng = 2020 +10.6pp và 2021 +31.2pp carry; đây là **tiền lệ bull-park bị bác lần thứ 5**, mạnh hơn các lần trước vì lần này có cả concentration diagnostic âm.
**Kết luận nghiệp vụ — NO-GO cả 2 trục, đóng nhánh:**
1. **Trục "rổ nhỏ chất lượng thay custom30V": NO-GO.** Cơ chế: custom30V thắng nhờ BREADTH (30 tên, namecap 10%, không ép rating quá gắt) — siết xuống 8-12 tên gate≤2/quality-floor làm mất diversification premium trong khi phần chọn lọc thêm không có alpha (attribution per-name: các tên "tốt" DPG/STB/DGC cộng +4-7B nhưng đuôi SSB/HAH/DTD/IDC trừ 9-15B mỗi tên). Đ2 fundamentals-floor (QF8) không cứu — còn tệ nhất tail (−24.7%).
2. **Trục "mở rộng park sang BULL/EXBULL": NO-GO lần 5.** Nhất quán với 4 tiền lệ (bull-park (30,0.15) overfit walk-forward-bác; hold-neutral exit −47B; …): mọi cấu hình đẩy thêm exposure vào BULL đều là bet một-chiều vào việc 2021 lặp lại. Không mở thêm trial BULL-extension nếu không có cơ chế mới thật sự khác biệt — 5 data-point cùng kết luận là đủ.
**N-ledger: 5/5 ĐÓNG** (4 chạy + trial 5 dự phòng không dùng — winner đã fail thì mọi biến thể sâu hơn vô nghĩa; không mở thêm). Kỳ vọng khai báo trước ở plan (+0.2-0.8pp nếu GO) — thực đo −2.9pp FULL: premise "chất lượng cô đặc > breadth" bị số liệu bác thẳng, đúng quy trình.
**Files:** 5 CSV `..._exp_qsleeve_{ctrl,q8neu,q12neu,qf8neu,q12bullext}.csv` (data/), log + runner + analyze/diag/dsr scripts tại `data/qsleeve_logs/`; harness knobs commit cùng ngày (env-default-OFF, control tái lập pin = bằng chứng byte-identical). Prior-attempt CSV (thiếu tag gate/liqf — chính là lỗ hổng §8 đã vá bằng `_qs_tag`) archive ở `data/qsleeve_logs/prior_attempt/`. Canonical + production + trading_rules.json KHÔNG đụng.

## 2026-07-12 — FIX R1 CRITICAL (audit Q2 roll-in): LIVE LAG candidate source point-in-time — job Taylor_20260712_124834 (trace cha Taylor_20260712_121642) — PRODUCTION FIX, backtest KHÔNG đổi
**Gap (R1, `audit_q2_rollin_signal_20260712.md`):** `golive_recommend_v23.py` (money-path 17:30 → DollarBill plan) lấy candidate LAG duy nhất từ `data/earnings_events_classified.csv`, nhưng writer (`refresh_lagged_caches.py`) chỉ ghi event khi đủ CẢ 4 mốc giá (kể cả release+30 phiên) → event mới công bố chỉ xuất hiện sau ~30 phiên, khi entry T+5 đã trôi ~25 phiên — **100% entry LAG mùa BCTC bị miss trong im lặng**. Bằng chứng sống: CSV max Release_Date 2026-05-04 vs pkl (fresh daily) đã có MBS 2026-07-08.
**Fix:** module mới **`lag_live_schedule.py`** — candidacy tính từ dữ liệu biết được NGAY tại ngày release: identity/NP_R/surprise_B_MA từ `earnings_surprise_data.pkl` (re-pull daily), prior_n_good/pa_HL3 từ classified CSV (prior luôn ≥1 quý tuổi → luôn đủ cửa sổ). Wire vào golive_recommend_v23 §4 CHỈ thay nguồn candidate (scheduling loop giữ nguyên); **CSV + writer + backtest semantics KHÔNG đụng** (pt_v23_audit_2014/pt_v22 full-replay giữ nguyên nguồn cũ). DC-book `n_lag_upcoming` (dc_book_waterfall_paper đọc `golive_v23_status.json`) tự nhận nguồn mới qua golive — không cần sửa riêng.
**Verify (chuẩn money-path):**
- **Selfcheck `lag_live_schedule_selfcheck.py` 23/23 PASS**: (A) parity old-vs-new trên toàn bộ 51.209 event lịch sử — **qualify khớp 100%** (0 mismatch, 5.387 qualifier), prior/pa_HL3/surprise/tier khớp tuyệt đối trừ đúng 2 case sibling-cùng-ngày (BOT 2026-01-28, CT6 2026-02-02 — code cũ đếm sibling làm prior bằng post_ret chưa tồn tại tại ngày release = look-ahead 30 phiên + phụ thuộc thứ tự dòng; bản mới strict `<` là định nghĩa point-in-time duy nhất khả thi, qualify 2 case này không đổi); (B) MBS 2026Q2 hiện diện NGAY với gate CHẤM ĐÚNG (NP_R=36.0 ✓, prior_n_good=23 ✓, pa_HL3=4.06<5 ✗ → không qualify — khớp audit R6, không mất trade nào); (C) synthetic event công bố HÔM NAY → qualify + schedule "T+5 phiên tới" ngay, old path mù; negative control 3 prior → reject; (D) wiring guard.
- **Backtest pin R3 re-run** (ĐÚNG lệnh pin `BQ_LOCAL_CACHE=data/bq_cache BQ_CACHE_THREADS=1 NAV_TOTAL_B=50 ETF_LIQ=custompitg BASKET_WT=namecap BASKET_SELECT=yieldcombo PARK_STATES="3:0.7" AUDIT_END=2026-06-19 $DNA_PYEXE pt_v23_audit_2014.py v23a none postbull 0 edge` + `EXP_TAG=r1lagfix_verify` để không đè canonical): **27.84/1.84/−18.2/1.53 khớp pin, self-check 0 VND cả BAL+LAG, CSV md5 `4d736d9169c32f1055ea6c54ee5c6dac` BYTE-IDENTICAL với canonical** (`..._exp_r1lagfix_verify.csv`, log `data/run_r1lagfix_verify_20260712.log`). Lưu ý pin-command: dạng `BQ_LOCAL_CACHE=1` ghi ở L2798 là SAI-IM-LẶNG (manifest không tồn tại ở `workdir/1/` → rơi về BQ sống) — phải dùng `=data/bq_cache` + check dòng `[BQ_LOCAL_CACHE] ready`.
- **pt_v22_dt5g (paper) không re-run có chủ đích**: không import module mới, input files untouched (dependency-verified) — re-run ngoài lịch sẽ đẩy production paper log lệch cron 1 ngày. Semantics full-replay giữ nguyên.
- **Golive end-to-end** (BQ_LOCAL_CACHE, signal date 2026-07-10): `[lag-live] 1090 events in window, 137 qualify, release max 2026-07-08` — nguồn live nhìn thấy tới MBS 07-08 (cũ: 05-04). Hành vi HÔM NAY không đổi (0 upcoming/0 recent — event Q1 đã qua entry, MBS không qualify): fix chỉ kích hoạt khi release Q2 qualify bắt đầu về (~2 tuần tới), đúng mục tiêu "sửa trước khi bị dồn".
**Hạn chế biết trước:** golive_recommend.py (V4, paper benchmark — KHÔNG money-path) vẫn đọc CSV cũ → benchmark V4 vẫn mù event mới; chấp nhận (ngoài scope, không ảnh hưởng plan). **Rollback:** revert 1 commit. Chờ quant-skeptic/risk-auditor phản biện độc lập (Mike dispatch).

## 2026-07-13 — ĐIỀU TRA 2 NGHI VẤN USER (A: "mua cao hơn close"; B: "NAV giảm ~5%/2 tuần") — job Taylor_20260713_040055 — CHẨN ĐOÁN, KHÔNG đổi chiến lược
**Bug fix đi kèm (commit `f8cbb35`):** `execution_quality_review.py` báo "no completed fills" vì chỉ parse `payload.resp` (fillQuantity=0 lúc place), bỏ hẳn `payload.orders` poll records (nơi chứa trạng thái Filled). Fix: ingest cả 2, dedup last-state per (date, order id), fill-ts = poll đầu tiên có fill; thêm `--account LABEL` lọc theo `accountNo` trong order object (top-level `account_no` chỉ có từ file 07-06+, lọc theo nó sẽ mất sạch data go-live). Known limitation ghi trong docstring: lệnh khớp ATC SAU lần poll cuối giữ state cũ (case thật: VHC 600cp ZaloPay 07-10 order 502431 — positions xác nhận đã bán).
**CÂU A — VWAP mua vs close chính thức (Price không điều chỉnh, `tav2_bq.ticker_1m`; DCM/MBB có điều chỉnh giá hồi tố trong cửa sổ nên KHÔNG dùng Close adjusted):** 28 name-days (SpaceX 07-01/02, ZaloPay 07-07..10; 07-13 chưa có close). Mean +25.4bps, **VND-weighted +42.1bps**, median +39.6, 18/28 mua cao hơn close, t=1.63 (KHÔNG đạt significance, mẫu dồn 6 ngày). NHƯNG: vs OPEN chỉ +3.3bps (SpaceX weighted) / +11.0 (ZaloPay) — execution KHÔNG đuổi giá; per-day sign đảo (07-01 weighted **−21.0bps** dưới close, 07-02 +76.7). SELL mirror image: **+92.4bps weighted TRÊN close** (bán sớm trong ngày được giá tốt). Quy VND: buy "đắt hơn close" −6.42M trên 1.527M mua, sell "được hơn close" +7.78M trên 842M bán — net ≈ +1.4M. **Cơ chế: live gate mua ~09:15 (fill_timing_live_gate CHƯA flip → chưa dùng cửa sổ 10:45-11:15) + thị trường 2 tuần này drift XUỐNG trong phiên** → mua đầu ngày cao hơn close là beta trong-ngày, không phải lỗi chiến lược đặt lệnh. Fix đã có sẵn trong pipeline: flip fill-timing window (edge +17.6bps, t=12.0, job Taylor_20260702_031608) chờ đủ mẫu paper ~cuối 07.
**CÂU B — NAV live 11:08 ICT 07-13 (DNSE latest_trade G1, KHÔNG phải quote stale):** SpaceX **960.245.577đ = −3.98%** vs 1B go-live 07-01 (Mike đọc 971.7M lúc 10:57 là STALE — dùng BQ close 07-10; hôm nay VNINDEX đang −1.2% intraday). ZaloPay **964.998.035đ = −4.59%** vs go-live 1.011,47M (07-06) — **đây là con số "gần 5%"**. Đỉnh NAV SpaceX từng ghi: 994,73M (07-02, chưa bao giờ vượt 1B; gross 1.4B ngày 07-02 là exposure double-buy, không phải NAV). VNINDEX cùng kỳ: 1860.01 (06-30) → 1806.42 live = **−2.88%** (SpaceX window) / 1862.08 (07-03) → −2.99% (ZaloPay window).
**Attribution (self-check: giải thích khớp NAV thật residual 0.15M SpaceX / 0.3M ZaloPay):**
- SpaceX −39,8M = P&L cổ phiếu −38,87M (dàn trải: BID −7.4, VPB −4.4, MBB −4.0, TCB −4.0, VCB −3.8, CTG −3.7, VHM −3.1… không có blowup đơn lẻ; tệ nhất %: VIX −12.9% từ VWAP mua) + phí 1.59M + thuế bán 0.71M + lãi margin ~0.83M (409.86M×5d + 188.79M×2d @12.5%) − cổ tức chờ về +2.4M (MBB, chưa vào totalCash). Excess −1.1pp vs index do: (i) 141% gross exposure 07-02→07-06 (double-buy, đã fix) khi index −1.27%, (ii) chi phí giao dịch/margin ~0.31% NAV, (iii) rổ bank-heavy giảm sâu hơn index (riêng hôm nay stocks −1.71% vs index −1.2%).
- ZaloPay −46,5M = **legacy positions −41,3M** (DGC excluded −20.5M = 44% tổng giảm = −2.03pp NAV; VPB −11.6M; VIB −5.7M; VHC −2.9M…) + **V2.4 entry mới chỉ −4.2M trên ~155M deployed (−2.7%, ngang index −3.0%)** + phí/thuế 0.66M. Phần V2.4 thật sự vận hành ĐÚNG beta thị trường.
**KẾT LUẬN:** (A) KHÔNG có lỗi hệ thống trong chiến lược mua — chênh lệch vs close là intraday drift của thị trường giảm, execution vs open sạch (+3-11bps), cải tiến duy nhất (fill-timing window) đã trong pipeline chờ flip đúng quy trình. (B) KHÔNG cần review chiến lược — mức giảm −4.0/−4.6% trong khi index −2.9/−3.0% nằm hoàn toàn trong khung backtest (R3 MaxDD −18.2%, bootstrap 5th-pct −28.6%); phần lệch của ZaloPay chủ yếu là DGC/legacy ngoài chiến lược, của SpaceX chủ yếu là sự cố double-buy (đã fix từ 07-02) + chi phí một lần của đợt trim. Theo dõi tiếp: nếu drawdown vượt ~−10% từ go-live với index đi ngang → lúc đó mới đáng mở điều tra chiến lược thật.
**Files:** `mike/agents/Taylor/fills_dedup_20260713.csv`, `vwap_vs_close_20260713.csv`, `px_cache_20260713.csv`. Số liệu intraday 11:08 — close chính thức 07-13 sẽ lệch nhẹ, không đổi kết luận.

## 2026-07-13 — ECOLOGY DASHBOARD (AMH#4) WALK-FORWARD VALIDATION + P(NEUTRAL→BEAR/CRISIS) REFRESH — job Taylor_20260713_042317 — NGHIÊN CỨU, KHÔNG đổi production
**Câu hỏi user (qua Mike):** có dashboard đo xác suất thị trường nghiêng lên/xuống không? Validate `ecology_dashboard.py` (chưa từng có trong registry) + tính lại P(NEUTRAL→BEAR/CRISIS) với data mới nhất.
**Look-ahead audit `ecology_dashboard.py`:** features (opportunity/uniformity/mood/madness) đều CAUSAL (rolling z/pctile 504 phiên, min 120); `fwd20/fwd60` (shift âm) CHỈ dùng trong `validate()` để báo cáo, KHÔNG lọt vào live reading (`now_block`) — đạt quy tắc "forward-looking chỉ để validate". NHƯNG `validate()` gốc dùng `pd.qcut` full-sample (decile edges nhìn cả tương lai) → bài validate tự thân bị in-sample; đã làm lại đúng chuẩn walk-forward.
**Walk-forward (script `mike/agents/Taylor/ecology_wf_validation_20260713.py`, panel refresh BQ tới 2026-07-10, 3.122 phiên; decile edges chỉ từ IS 2014-19, áp nguyên trạng lên OOS 2020+; N trials = 1 signal pre-existing, không sweep):**
- **VERDICT: REFUTED làm công cụ xác suất/forecast.** Spread fwd60 (panic-decile0 − euphoria-decile9): IS **+1.44pp** (contrarian yếu) → OOS **−2.85pp** (procyclical) — **ĐẢO DẤU IS→OOS**. Spearman IC mood→fwd20: IS −0.111 → OOS +0.061 (đảo dấu); mood→fwd60: IS −0.009 → OOS +0.129. Non-overlap (mỗi 60 phiên): IC không significant cả 2 kỳ (p=0.46/0.65). Decile-profile stability IS-vs-OOS: ρ=+0.32, p=0.365 — KHÔNG ổn định.
- Đặc điểm sống sót duy nhất: hình chữ U — deep-panic decile 0 bounce (+4.5% IS/+4.95% OOS fwd60) và euphoria decile 9 persist (+3.1% IS/+7.8% OOS). Nghĩa là mood cực đoan KHÔNG cho biết HƯỚNG một cách nhất quán (panic sâu = bounce, panic vừa = decile TỆ NHẤT OOS −1.51%); claim AMH "uniformity precedes reversal" bị bác trên VN 2020+.
- Độ nhạy hiện tại: mood 07-10 = **−1.38**, chỉ cách edge decile0/1 (−1.312) đúng 0.07 điểm — lệch 1 sáng là "historical read" nhảy từ +5% (bounce) sang −1.5% (worst) → minh chứng không dùng làm số xác suất cho user quyết định.
**P(NEUTRAL→BEAR/CRISIS trong N phiên) — DT5G live refresh tới 2026-07-09 (49 transitions):** FULL 2014+: **11.8%/20p, 21.0%/40p, 30.9%/60p** (n=1.871/1.851/1.831 ngày-obs; số cũ job 113818: 12.3/21.6/31.1 — trôi nhẹ, cùng bức tranh). 2020+: **11.4%/15.8%/21.8%**. Điều kiện hoá mô tả (descriptive, KHÔNG pre-registered làm rule): NEUTRAL & breadth200≤0.35 (đúng hiện trạng 28.6%): 28.7%/36.9%/41.4% (n=150/130/116 ngày-obs, CỤM vào ít episode); NEUTRAL & run≥90 phiên (hiện tại run 97): 21.1%/38.6%/51.8% — nhưng effective n chỉ **9 run hoàn tất** (7/9 kết thúc xuống BEAR/CRISIS, tập trung 2014-19; 2020+ chỉ 2 run hoàn tất: 2023→CRISIS, 2024-25→BULL = 1/2). Các con số điều kiện là TẦN SUẤT LỊCH SỬ mẫu nhỏ, không phải xác suất dự báo có kiểm định.
**Khuyến nghị (câu 4 dispatch): KHÔNG đưa vào dna_report như "xác suất tham khảo".** Lý do: (1) ecology mood REFUTED walk-forward (đảo dấu IS→OOS — đúng quy chuẩn "rớt OOS = loại"); (2) P-hit-bear là BASE RATE lịch sử của chính DT5G, không phải forecast độc lập — trình bày như xác suất dự báo sẽ lặp bài học "insurance ≠ return-enhancer"; số có ý nghĩa quyết định đã nằm trong DT5G state (production gate). Nếu user vẫn muốn 1 dòng context: chỉ dòng base-rate unconditional (11.8%/20p full-sample) với nhãn rõ "tần suất lịch sử, không phải dự báo" — cần user duyệt riêng, không tự wire.
**Hiện trạng 2026-07-10 (descriptive, causal):** breadth 29% >MA200 / 29% >MA50 (n=192), opportunity pctile 20% (CROWDED/macro-driven), uniformity 61%, mood −1.38 (pctile 9.3% expanding = vùng panic nhưng CHƯA extreme-tail), divergence flag ON (index +60d nhưng breadth 29%). DT5G vẫn NEUTRAL, run 97 phiên.
**Phát hiện phụ:** `tav2_bq.vnindex_5state_dt5g_live` max(time)=**2026-07-09** — thiếu phiên 07-10, khớp chữ ký bug C1 (publish đọc qua BQ_LOCAL_CACHE=T-1) vì fix `4995262` commit 07-12 SAU lần chạy thứ Sáu; cron 18:30 ICT 07-13 với fix sẽ tự recompute (đúng checklist đang chờ) — cần xác nhận tối nay có cả dòng 07-10 VÀ 07-13.
**Files:** `mike/agents/Taylor/ecology_wf_validation_20260713.py` (script tái lập), `data/ecology_dashboard.csv`/`data/ecology_now.md` (refresh 07-10). Self-check: không có NAV sim (nghiên cứu thống kê, 0-VND không áp dụng); recompute độc lập mood từ panel CSV khớp dashboard. Production/paper/trading_rules KHÔNG đụng.

## 2026-07-13 — DEAL QUALITY SCORE 2-TRỤC (self-referential × cross-sectional) — job Taylor_20260713_092636 — NGHIÊN CỨU + 1 DISPLAY FIX, production/paper KHÔNG đụng
**Câu hỏi user (qua Mike):** STRONG của sector-lens chỉ đo "rẻ so với chính nó" — làm sao biết deal nào rẻ-so-với-thị-trường? Watchlist "20 chỉ báo rời rạc, không so sánh chéo được". Kiểm chứng: (1) cơ chế ✓✓ double-confirm hiện có đã giải quyết chưa; (2) composite 2-trục liên tục có dự báo tốt hơn 1 trục không (thực nghiệm).
**Việc 1 — XÁC NHẬN cơ chế ✓✓:** CTR 2026-07-13 = BUY·STRONG (EVEB 8.86<9) + 8L rating **2** → **CÓ ✓✓ thật** (không phải STRONG đơn thuần). FPT STRONG cũng R2 ✓✓. Cơ chế double-confirm (job Taylor_20260706_082923) ĐÚNG là giải pháp 2-trục user cần — nhưng display cũ để STRONG-không-✓✓ hiện trần (chỉ có tag "R4" không giải thích), user phải tự suy luận. **Đã fix display** (`sector_lens_monitor.py`): STRONG thiếu ✓✓ giờ in rõ "⚠️ rẻ vs chính nó, CHƯA xác nhận rẻ vs thị trường (8L rating 3-5)"; footer ghi số backtest. Self-check render PASS (telegram + discord `newdeals_daily_report._html_to_discord`, synthetic CTR-R4 mang warning, CTR thật R2 không mang).
**Việc 2+3 — BACKTEST composite (script `mike/agents/Taylor/deal_quality_score_backtest.py`, family pre-declared N=4 score × 2 horizon, KHÔNG sweep thêm):** trục A = 1 − percentile 3Y lịch sử riêng mã của metric lens (PB bank/sec, PE tech/textile/pharma, EVEB logistics/CTR; weekly, causal, min 52w). Trục B = percent-rank cross-sectional value composite (mean pctrank(1/PE), pctrank(1/PCF)) trong universe thanh khoản ≥1tỷ/ngày (PS không có trong daily cache — B = 2/3 trục value 8L, đã ghi chú). Population: pooled quality-gated 6 ICB + CTR, 84 mã, N=14.785 weekly obs 2014-2026, corr(A,B)=0.23 (2 trục gần trực giao — đo 2 thứ khác nhau thật). profit_1M/3M EVAL-ONLY.
- **Composite liên tục (MEAN/PROD): KHÔNG thắng rõ — FAIL tiêu chí pre-declared.** OOS per-date Spearman IC: B-alone 0.1024 (1M) / 0.1618 (3M) > MEAN 0.0797/0.1358 > PROD > A-alone 0.0272 (1M). Q5-Q1 OOS: 1M B 2.48pp > MEAN 1.95pp; 3M MEAN 6.02pp vs B 5.49pp (thắng đúng 1/4 cell — không đủ). Trục cross-sectional B là trục mạnh nhất đứng riêng (nhất quán "1/PE dominant, IC +0.125" của 8L) → KHÔNG wire điểm số DQS liên tục mới.
- **Binary BOTH-extreme (= chính cơ chế ✓✓): THẮNG RÕ ở đuôi phân phối.** OOS 2020-26 (A≥0.8 ∧ B≥0.8): fwd-1M **+5.63% hit 69%** vs A-only +2.61%/hit 60%, B-only +3.70%/hit 55%; fwd-3M **+16.67% hit 74%** vs +9.61%/+7.50%, neither +5.11%. n=276 weekly obs / **19 mã / 32 episode độc lập (gap>90d) / trải 5 năm OOS**; LOO bỏ từng năm: 3M vẫn +11.7…+20.4% (không carry bởi 1 năm; 2020 lớn nhất +40.7% nhưng ex-2020 vẫn +11.7%).
- **Caveat khai báo:** (i) IS 2014-19 bucket BOTH chỉ n=8 (điều kiện both-extreme gần như không tồn tại pre-2020 trong pool này) → edge OOS-loaded, đúng character đã biết của sector-lens, chấp nhận được cho watchlist display (không phải sổ tự động); (ii) trục A dùng proxy percentile-3Y, không phải đúng từng công thức STRONG per-lens; (iii) fwd-return weekly vẫn overlap (1M ~4x) → hit-rate không phải i.i.d., đọc là descriptive; (iv) BOTH bucket nghiêng Banking (192/276) theo cấu trúc pool.
**Việc 4 — VERDICT: KHÔNG wire composite liên tục** (thua B-alone trên IC giữa-phân-phối); **giữ ✓✓ nhị phân — giờ có backtest chứng minh trực tiếp** (trước đây ✓✓ chỉ là consensus 2 hệ chưa đo). Trả lời câu "deal hời nhất hôm nay xuyên sector": nhìn tầng ✓✓ trước (đã so-sánh-được xuyên sector vì rating 8L là rank toàn thị trường), trong tầng ✓✓ dùng 8L rating rồi mode STRONG làm tie-break — KHÔNG cần điểm số mới.
**Self-check:** không có NAV sim (0-VND n/a — nghiên cứu IC/quintile thuần); toàn bộ IC/quintile/LOO recompute độc lập từ obs CSV persisted (`dqs_backtest_obs.csv`) khớp print. **Files:** `mike/agents/Taylor/deal_quality_score_backtest.py`, `mike/agents/Taylor/dqs_backtest_obs.csv`, display fix `sector_lens_monitor.py` (repo thanhdt). Chờ quant-skeptic phản biện (Mike dispatch) — display fix vô hại production (watchlist tham khảo, không phải money-path).

## 2026-07-13 — ✓✓ DOUBLE-CONFIRM EXPLOITATION AUDIT (5 góc) + TRIGGER-GAP BACKTEST — job Taylor_20260713_100550 — RESEARCH-ONLY, production/paper KHÔNG đụng
**Câu hỏi (user qua Mike):** Waterfall DC-book đang paper đã khai thác HIỆU QUẢ cơ chế ✓✓ (vừa được backtest
xác nhận OOS fwd-3M +16.67%/hit 74%, job _092636) chưa? Còn không gian nào tận dụng tốt hơn?
**Bước 1 — trạng thái paper vs các tinh chỉnh đã nghiên cứu:** paper sleeve (`dc_book_waterfall_paper.py`,
chạy từ 2026-06-26) vẫn là BẢN GỐC: daily signal-driven, cap 0.20/tên, hard-exclude DHG, KHÔNG cap gộp 0.15,
KHÔNG floor 3B, KHÔNG q2m5 — đúng ràng buộc "không đổi giữa trial"; 3 tinh chỉnh (q2m5 thống nhất / cap gộp
0.15 / floor 3B, job _173317+_042827) vẫn là agenda-items cho mốc review event-anchored, chưa wire đâu cả.
**Bước 2 — 5 góc (descriptive từ R3 audit `h3_baseline_R3.csv` + panel `dc_dbl_panel.csv`, single-cache):**
1. **Sizing/depth-weight: KHÔNG còn không gian** — đã bị bác 2 lần độc lập (tilt STRONG 1.5× kém EW, job
   _093329 §4; DQS composite liên tục FAIL vs binary, job _092636). Không test lần 3 cùng giả thuyết.
2. **✓✓ làm tiebreaker/boost trong core BAL/LAG: KHÔNG có bề mặt** — đo thật: BAL 2047 entries chỉ 53 (2.6%)
   thuộc universe lens 16 tên, chỉ **8 (0.39%)** có ✓✓ ON tại entry; LAG 5360 entries → 9 (0.17%). Ràng buộc
   là COVERAGE lens (16 tên) chứ không phải priority; mở rộng lens = chương trình sector-sweep riêng (sweeps
   #1-9 đã kết luận lens = tilt, không standalone).
3. **CRISIS/BEAR coverage: có tín hiệu (618 ngày ✓✓, 16 block 2015-2024) nhưng KHÔNG test** — production cố ý
   giữ cash ở đó (insurance mandate); bài học state-gate §8.3-8.4 (mean-reversion book trong washout); CAPIT
   gated-overflow đã chiếm slot bear-washout mà chỉ có 18 event lịch sử → ✓✓-filter cho CAPIT không đủ power
   cho wire-decision. Để lại như observation, không mở trial.
4. **Sector-lens standalone cho core books: KHÔNG** — DQS đã trả lời: trục A (self-referential lens) IC 1M
   chỉ 0.027 đứng riêng; sức mạnh nằm ở AND-tail với 8L. Không test thêm.
5. **Chi phí cơ hội + TRIGGER GAP (phát hiện chính):** ✓✓ tồn tại 71.8% ngày NEUTRAL (1373/1912). Trigger
   binary của paper (`bal_lag_has_deal` → sleeve FLAT toàn phần) khác HẲN spec overlay đã backtest & pin
   (DC chạy liên tục trên phần tiền park): 57.8% ngày NEUTRAL-có-✓✓ có deal BAL/LAG mới (proxy TX-buy;
   n_lag_upcoming thực còn fire sớm hơn → số thực CAO hơn), tiền park những ngày đó vẫn ~38% NAV → paper
   bỏ **53.1% capital-days** so spec, kèm ~31 vòng whipsaw/năm.
**Bước 3 — backtest trigger-gap (N khai báo = 2: binary+TC, binary-noTC; script `dc_trigger_gap_backtest.py`,
output `data/dc_trigger_gap_output.txt`; self-check A identity 0 VND PASS, self-check C continuous tái lập
CÂU 0 chính xác 27.56/1.77; deal-day proxy lạc quan cho binary; flat modeled = park về custom30V — nếu flat
= cash thật như paper accounting thì binary còn tệ hơn):**
| config (full-NAV overlay R3 @50B, single-cache 07-07) | FULL | IS | OOS | MaxDD | Calmar | turn sleeve |
|---|---|---|---|---|---|---|
| R3 baseline (custom30V parking) | 27.35% | 26.75% | 27.94% | −17.6% | 1.55 | ~0 |
| **CONTINUOUS spec (đã pin, job _173317)** | **27.56%** | 26.55% | 28.54% | **−15.5%** | **1.77** | 3.18×/yr |
| **BINARY trigger (paper wire) +whipsawTC** | **27.26%** | 26.61% | 27.89% | **−17.8%** | **1.53** | **20.72×/yr** |
| BINARY noTC (diagnostic) | 28.00% | 26.93% | 29.03% | −17.5% | 1.60 | — |
**Đọc:** binary-với-TC THUA CẢ BASELINE mọi metric (edge-capture = **−43%**); riêng whipsaw TC ăn 0.74pp/yr.
Kể cả miễn phí giao dịch, binary vẫn mất sạch cải thiện DD/Calmar (−17.5/1.60 vs −15.5/1.77) — mà DD/Calmar
chính là value proposition đã pin của waterfall (CAGR chỉ +0.19pp, DSR 0.111 insurance-grade). Per-year:
continuous thắng binary 2023/2024/2025 (+1.5/+1.9/+3.2pp) — các năm deal-flow dày.
**Bước 4 — VERDICT: paper sleeve hiện tại KHÔNG khai thác hiệu quả cơ chế ✓✓ — không phải vì thiếu ý tưởng
tín hiệu mới, mà vì TRIGGER BINARY under-implement chính spec đã backtest.** Nếu wire live nguyên trạng
trigger này = net-ÂM vs parking thường. 4 góc "ý tưởng mới" còn lại đều KHÔNG có không gian thật (đã bác/
không bề mặt/không power). **Đề xuất cho mốc review event-anchored (~sau LAG refill + settle):** gói wire
ĐÚNG SPEC gồm (1) **trigger continuous-residual** (DC nhận phần idle-cash còn lại sau BAL/LAG lấy phần của
mình, không all-or-nothing) — đây là fix quan trọng nhất, (2) refresh q2m5 thống nhất (turnover 3.18→0.76×,
tự giảm luôn whipsaw), (3) cap gộp 0.15 + floor 3B (risk-control đã đo job _042827). Paper trial hiện tại
GIỮ NGUYÊN chạy tới review — chính cửa sổ LAG-refill sắp tới sẽ phô bày hành vi whipsaw của trigger binary
trên dữ liệu sống, đúng thứ mốc review event-anchored cần quan sát. KHÔNG wire gì bây giờ; DSR mechanism
không đổi (0.775 sleeve / 0.111 full-NAV — insurance, không phải alpha).
**Files:** `dc_trigger_gap_backtest.py`, `data/dc_trigger_gap_output.txt`. N-ledger job này: 2/2 đóng.

## 2026-07-13 — BETA-CAP custom30V (câu hỏi VIX của user): NO-GO cả 2 config, kể cả bản CÓ ĐIỀU KIỆN macro-phòng-thủ (job Taylor_20260713_114905)

**Câu hỏi user:** VIX (Chứng khoán VIX) nằm trong custom30V, beta cao/đầu cơ — khi vĩ mô nghiêng
phòng thủ (lãi suất huy động tăng, CPI tăng, thanh khoản giảm, dù DT5G vẫn NEUTRAL) có nên hạn
chế mã beta cao trong rổ không?

**Premise vĩ mô — CẢ 3 dấu hiệu user nêu ĐỀU CÓ THẬT (verify dữ liệu, không phải cảm nhận):**
- Deposit 12M Big-4 proxy (`deposit_rate_vn.DEPOSIT_EVENTS`): đáy 4.7% (04/2024) → 6.0% (01/2026)
  → **6.8% (06/2026)** — tăng +2.1pp từ đáy, ĐANG TIẾN GẦN floor 7.5% của deposit-gate RECOVERY_PARK
  (dormant từ 2013; nếu vượt 7.5% lần đầu tiên trong kỷ nguyên DT5G, gate tự vũ trang — đúng thiết kế).
  ⚠️ proxy best-estimate, không phải series chính thức.
- CPI YoY (NSO real, `cpi_vn.NSO_CPI_YOY_REAL`): 3.48% (12/2025) → đỉnh **5.60% (05/2026)** → 4.69%
  (06/2026) — tăng thật, tháng 6 hạ nhiệt nhẹ.
- Thanh khoản (ticker_prune, GTGD bình quân ngày): ~38-54T VND/ngày (07-08/2025) → **~16T (06-07/2026)**
  — giảm ~55-70% từ đỉnh.
- DT5G vẫn NEUTRAL(3) vì: Pillar A đọc REFI SBV (4.5% không đổi từ 06/2023 — SBV chưa nâng lãi điều
  hành, chỉ lãi huy động NHTM tăng); re-risk/de-risk theo GIÁ qua DT base. Không phải hệ "mù" — là
  thiết kế cap-only + price-based đã audit (DT5G = insurance).

**VIX beta — xác nhận:** realized beta 2Y = **1.50, #2/30 trong rổ** (sau SHS 1.61; MBS 1.46, VND
1.30 — cả 4 mã brokerage đều top-5 beta). `risk_rating` 2025Q4: Beta bin 5/5, Risk_Rating 4. VIX
nằm trong danh sách known-bad-IntCov của brokerage sweep (registry ~L1000) — đúng, không đổi, nhưng
đó là context screen brokerage (IntCov NULL-tolerant), không phải tiêu chí custom30V. Rổ mean beta
1.05 / median 0.99. custom30V **beta-blind by design** (`custom_basket.py` yieldcombo: liquidity
gate + rating≤3 + rank(1/PE)+rank(1/PCF), không có trục risk nào).

**Probe pre-registered N=2 (`probe_beta_cap_c30v.py`), cùng harness/PIT với H1/H6a (47 quý,
fwd profit_2M, top-30 yieldcombo từ pool top-60 liquid gate≤3, beta bin PRIOR-quarter causal):**
| config | mean2M% | vs base | IS(14-19) | OOS(20+) | win%q | avg_drop |
|---|---|---|---|---|---|---|
| base | 3.80 | — | 1.56 | 5.78 | — | 0 |
| EXCL-B5 vô điều kiện | 2.69 | **−1.11** | 0.92 | 4.26 | 28% | 15.1 |
| EXCL-B5 chỉ quý phòng-thủ* | 3.68 | **−0.12** | 1.35 | 5.74 | 85%† | 3.1 |

\* quý phòng-thủ = deposit 6m-momentum >+0.25pp (causal): 9/47 quý — 2017Q1-Q2, 2018Q1-Q2, 2022Q4,
2023Q1, 2025Q3-2026Q1 (bao gồm đúng giai đoạn hiện tại). † 85% là tie-inflated (38/47 quý identical);
trong 9 quý khác biệt: thua 6/9.
**FAIL cả 2 theo gate khai báo trước (≥base ở CẢ IS lẫn OOS).** Per-year của bản có-điều-kiện:
2017 −0.39 / 2018 −0.78 / **2022Q4 −0.67 (đúng bear lãi-tăng thật cũng THUA)** / 2023 +0.22 /
2025 +0.28 / 2026 −0.20. Cơ chế thua 2022Q4: lúc macro đã xấu rõ thì mã beta-5 ĐÃ rẻ sẵn — loại
chúng là bỏ lỡ rebound, đúng lời nguyền "de-risk theo macro chậm hơn giá". Cùng chữ ký fail với
H1 (FSCORE-excl) và H6a (MAX5 lottery-excl + soft-penalty): pool cô đặc, exclusion co pool →
substitute value kém hơn → dilute.

**Trả lời 3 câu:** (a) premise vĩ mô user ĐÚNG cả 3 dấu hiệu; (b) VIX/beta cao trong custom30V
KHÔNG phải vấn đề cần sửa ở tầng chọn mã — rủi ro beta đã được xử lý ở TẦNG SLEEVE: custom30V là
NEUTRAL-parking vehicle, DT5G chuyển BEAR/CRISIS → exposure về 20%/0% (cả rổ unwind); brokerage
sweep đã chứng minh DT5G gate chính là cơ chế đúng cho sector beta cao (17.74→27.74% CAGR); thêm
deposit-gate floor 7.5% đã wire sẵn làm bảo hiểm trục lãi suất, hiện 6.8% chưa chạm; (c) KHÔNG đề
xuất sửa gì — beta-cap cả vô điều kiện lẫn có điều kiện đều bị số đo bác. Đề xuất phụ DUY NHẤT
(không phải code): theo dõi deposit proxy tiến về 7.5% — nếu vượt, deposit-gate tự vũ trang lần
đầu kể từ 2013, và đó là tin ĐÁNG BÁO macro-view chứ không phải lý do override tay.

**N-ledger job này: 2/2 đóng.** Files: `probe_beta_cap_c30v.py` (repo root). KHÔNG đụng
production/paper. AUDIT date 2026-07-13, panel `value_panel_2014.csv` frozen, BQ_CACHE_THREADS=1,
beta PIT prior-quarter, không dùng profit_* làm filter.

---

## 2026-07-13 — DEPOSIT-RATE-GATE variant D0 (real-premium): **NO-GO** (đúng kỳ vọng pre-registered)
> Job `Taylor_20260713_141712` (tiếp `_131230`). Plan + kết quả đầy đủ: `mike/agents/Taylor/plan_deposit_rate_signal_20260713.md` §10 (family N=6 đóng sổ; D0 tiêu 1/6). quant-skeptic: PENDING (để bước sau theo dispatch).

- **Lệnh**: lệnh pin R3 nguyên văn (`BQ_LOCAL_CACHE=data/bq_cache BQ_CACHE_THREADS=1 NAV_TOTAL_B=50 ETF_LIQ=custompitg BASKET_WT=namecap BASKET_SELECT=yieldcombo PARK_STATES="3:0.7" AUDIT_END=2026-06-19 $DNA_PYEXE pt_v23_audit_2014.py v23a none postbull 0 edge`) + state-view swap in-process (DuckDB) sang overlay `min(published_DT5G, commit(dep_cap,7))`, input `rp_chg6m = 6m-chg(deposit_Big4 − CPI_yoy shifted M+1)`, lag 5, ngưỡng mượn Pillar A {0.5/1.5/3.0}. `EXP_TAG=depgate_D0|control` — không đè canonical (§8).
- **Số** (self-check 0 VND cả 2 run; recompute `extract_peryear.py` + DAILY-rows khớp chính xác):

| Run | FULL | Sharpe | MaxDD | Calmar | IS | OOS |
|---|---|---|---|---|---|---|
| control same-vintage | 27.11% | 1.81 | −18.3% | 1.48 | 23.37% | 30.61% |
| D0 real-premium | 22.05% | 1.57 | −18.4% | 1.20 | 19.64% | 24.27% |
| **delta** | **−5.06pp** | −0.24 | −0.1 | −0.28 | −3.73pp | −6.34pp |

- **Event-audit**: 8 episode / 358 phiên deviate, **100% Pillar-A-im (incremental = phần sai)**; fwd T+60 sau de-risk trung bình **+3.3%** (de-risk vào lúc thị trường khỏe); cú đắt nhất 2020-08→2021-04 cap BEAR 169 phiên xuyên mega-rally = −30.2pp sleeve; **zero deviation trong 2022** (im đúng cửa sổ cần fire). Gate: **N2 auto-NO-GO** + G1 fail (−5.06pp) + G2 fail. Benign-identity PASS (NAV byte-identical 839 phiên tới đúng phiên deviate đầu 2017-05-24).
- **Caveat**: control ≠ pin R3 27.84 (−0.73pp) = mutation as-of (fa_ratings/fa_ratings_8l re-rank 07-12, custom30v_8l republish daily, DT5G re-publish sau EW-leg fix, cache full_only 07-13) — đúng lớp registry quy tắc #3; ablation same-vintage nên delta sạch, verdict bền.
- **Kết luận cơ chế**: trừ CPI khỏi deposit làm tín hiệu TỆ ĐI cả 2 đầu (thêm false-positive disinflation-bull 2017/2019/2020-21/2025, xóa true-positive 2022 khi CPI tăng cùng nhịp rate). Đóng dứt điểm hướng real-premium. Winner nếu có chọn trong {D1,D2,D3} (job song song).

## 2026-07-13 — DEPOSIT-RATE-GATE D1/D2/D3: **NO-GO CẢ 3 → family 0/4 GO, ĐÓNG HƯỚNG B (không shadow-monitor)**
- **Job**: `Taylor_20260713_145605` (family pre-registered `plan_deposit_rate_signal_20260713.md` §4, kết quả đầy đủ §11). Control same-vintage, KHÔNG đè canonical, self-check 0 VND mọi run.
- **⚠️ PHÁT HIỆN HARNESS (áp dụng mọi experiment view-swap `pt_v23_audit_2014.py` từ nay)**: sizing tie-break theo row-order query; DuckDB đổi row-order theo NỘI DUNG parquet swap → NAV lệch từ 2018 giữa 2 run state-identical-tới-2023 (~±0.5pp noise, MWG/PLX swap buy_amount). **Fix: stable-sort (time,ticker) trên BQLocalCache.query** (`run_depgate_variant_sorted.py`) + determinism-pair control (ctlSa≡ctlSb md5 `f4421a17...`). Delta <±0.5pp từ run view-swap KHÔNG sort = vô nghĩa. Pin canonical KHÔNG ảnh hưởng (không swap view); drift control-sorted vs pin chỉ −0.19pp (mutation as-of).
- **Số (sorted, chính thức)**: control 27.65/1.83/−18.3/1.51 (IS 23.37/OOS 31.70); D1 +0.17pp FULL, D2 +0.19pp, D3 −0.02pp; IS identical 23.37 cả 4 (dormant). Benign identity: D1/D2 trùng NAV 2.267 phiên tới đúng 2023-02-07, D3 3.012 phiên tới đúng 2026-01-28.
- **Verdict**: D1/D2 NO-GO ở **N1** (toàn bộ phần thắng = 2023-02→04 nơi Pillar A active/redundant 100%, nằm trong cửa sổ loại trừ; episode ngoài cửa sổ sleeve −1.29/−0.92pp) + G2/G3/G4 fail. D3 NO-GO ở **G2** (incremental thuần = 2 episode chu kỳ 2025-26, cả 2 tốn tiền −1.29pp, VNINDEX fwd60 DƯƠNG sau de-risk; ep 2026-06 truncated/đang diễn ra). **2017 false-positive KHÔNG bind** (fire 126 phiên nhưng DT5G published NEUTRAL cả năm → tier mild cap-NEUTRAL gần như vô hiệu lịch sử; dự đoán N2 pre-registered sai theo hướng informative). DSR non-informative (deviate 30-70 phiên) — khai báo trước, không ép số.
- **Treo**: G5 quant-skeptic verify CẢ CỤM D0-D3 một lần (artifacts `mike/agents/Taylor/exp_depgate/`).

## 2026-07-14 — DIVIDEND_MIN3Y (event-based, VCI ex-dates) → 8L value lens — job Taylor_20260714_033021 — GO opt-in (VALUE_VERSION=v3_div), DIAGNOSTIC-ONLY, production/paper KHÔNG đụng
**Câu hỏi user:** BQ có field cổ tức mới (event-based Dividend_Min3Y, phủ +~45%) — có giúp 8L đánh giá từng cổ phiếu tốt hơn không?
**Verdict: CÓ, tích hợp làm value-LENS opt-in (KHÔNG phải gate). Zero NAV impact (giống D&A_HEAVY).**

Artifacts: `dividend_upgrade_test.py` (repo root), panel `mike/agents/Taylor/exp_dividend/panel_monthly.csv`
(36,408 rows, ticker_prune 2014-01→2026-06, point-in-time monthly, Dividend_Min3Y as-of mỗi ngày), `ic_table.csv`.
Interpreter: `/home/trido/thanhdt/wc_venv/bin/python`. Forward cols profit_1M/2M/3M = TRAINING/eval-only (đúng phép dùng cho IC).

**1. Coverage (monthly panel):** DY_old>0 = **26.9%** → Dividend_Min3Y usable (payer+non-payer=0) = **98.2%** (div>0 60.9%, =0 36.7%, null 1.8%). Con số "+45%" của dispatch thực ra UNDERSTATE.
  - ⚠️ Đính chính quan trọng: so với legacy financial-estimate `Dividend_Min3Y_fin` (BQ), event-based khác biệt LEVEL ~0 (median rel-diff 0%, mean 0.4%), và _fin còn phủ nhỉnh hơn (1283 vs 1190 tên latest-Q). Cú nhảy 27→98% là do đổi sang DẠNG min-3Y dày (thay field DY điểm sparse), + độ chính xác point-in-time ex-date cho backtest — KHÔNG phải coverage/level thắng lớn so _fin.

**2. IC (cross-sectional Spearman, per-date avg, IS 2014-19 / OOS 2020-26):**
| signal (vs profit_3M) | IS_IC (t) | OOS_IC (t) | sign-stable? |
|---|---|---|---|
| real_dy = Dividend_Min3Y/Price | +0.033 (2.6) | +0.055 (2.8) | ✅ dương cả 2 |
| DY_old (field cũ, đã bị bác) | **−0.061 (−4.0)** | +0.029 (2.4) | ❌ SIGN-FLIP (lý do bị loại trước) |
  → Data mới BIẾN 1 tín hiệu sign-unstable (đã reject) THÀNH sign-stable dương. Đây là câu trả lời trực tiếp "data mới có giúp không": CÓ.

**3. Orthogonality vs 1/PE (earn_yield, factor value trội):** xsec rank-corr = **0.18** (gần orthogonal). Residual IC của real_dy sau khi neutralize earn_yield: **+0.031 IS (t2.4) / +0.030 OOS (t1.7)** vs profit_3M → thêm info thật, không redundant.

**4. Weight sweep (composite ey+w·div, IC vs profit_3M):** PARETO improvement — IS +0.0096→+0.016, OOS +0.1057→+0.110 (CẢ 2 tăng, no OOS dilution tới ~w0.35; w0.50 mới bắt đầu loãng OOS). Chọn **w=0.15** (an toàn giữa dải).

**5. Golden-floor GATE test = NEGATIVE (không nới rule 'DY chỉ bonus, không gate'):** golden & payer vs golden & NON-payer, mean fwd-3M gần bằng nhau (OOS 4.21 vs 4.35 — non-payer còn NHỈNH hơn); payer chỉ hơn nhẹ win-rate (53.4 vs 50.6%) + tail p10 (−18.0 vs −22.4). ⇒ đòi track-record cổ tức 3Y KHÔNG add cho ROE_Min3Y≥0 & CF_OA_3Y>0. Giữ là LENS, tuyệt đối KHÔNG làm hard gate.

**6. Bản chất = QUALITY/STABILITY proxy, không phải timing:** div_payer persistence m/m **99.1%**, real_dy autocorr **0.963** — đặc trưng chậm/bền, đúng giả thuyết dispatch. SOE caveat (VEA/QTP/SJD/TVD/IDC top-yield, cổ tức theo chính sách nhà nước) có thật nhưng IC tổng vẫn dương sign-stable + chỉ là lens 0.15 trên value axis (bị pha loãng), không đủ để bác.

**Implementation (rating_8l.py, opt-in):** `VALUE_VERSION=v3_div` = SUPERSET của v3_da (giữ nguyên D&A_HEAVY/POWER+EVEB) + lens div_yield (Dividend_Min3Y/Price, coverage-aware, non-payer→div_rank thấp nhất, truly-missing→NaN). Per-route weight 0.15 (CYCLICAL=0). Default GIỮ v3_da tới khi user duyệt.
**🐛 BUG BẮT ĐƯỢC + FIX (nhờ verify, không tin comment):** phiên trước để sót — dòng gán value_score gate ở `VALUE_VERSION in ("v3","v3_da")` BỎ SÓT "v3_div" → v3_div âm thầm fallback về value_score_v2 (60/61 tên v3-route), lens cổ tức bị VỨT. Fixed (thêm "v3_div"). Sau fix: value_score==value_score_v3 cho 61/61.
**Self-check (giống promotion D&A_HEAVY):** rating(1-5) v3_da vs v3_div **BYTE-IDENTICAL 0/107** → value-axis ONLY, production selectors (custom30V/BAL/LAG) đọc gate_rating≤3 off rating → **ZERO NAV impact**. Default v3_da vs backup trước-đổi: rating 0/785 khác. Div lens dịch value_score 46/107 (max|Δ|0.091), zone shift 22/107 — vừa phải, đúng lens 0.15.
**Không backtest CAGR/Sharpe** vì (như D&A_HEAVY) selector không đọc value_score — đây là trục rating/diagnostic. Muốn wire vào selector là quyết định KHÁC, cần N-budget + backtest riêng.

## 2026-07-14 — PROMOTE VALUE_VERSION=v3_div → DEFAULT (thay v3_da) — job Taylor_20260714_040245 — user-approved, DIAGNOSTIC-ONLY, ZERO NAV impact
**Bối cảnh:** tiếp nối verify job Taylor_20260714_033021 (v3_div = superset v3_da + lens Dividend_Min3Y event-based, IC dương sign-stable IS+OOS, orthogonal 1/PE). User duyệt promote thành default (giống quy trình promote v3_da 2026-07-04).
**Thay đổi code (`rating_8l.py`, commit — xem git):**
1. Default `os.environ.get("VALUE_VERSION", "v3_da")` → `"v3_div"`. v3_da/v3/v2 vẫn chạy được qua env var (rollback: `VALUE_VERSION=v3_da python rating_8l.py`).
2. Docstring cập nhật (v3_div là default từ 2026-07-14, lý do + rollback).

**🐛 BUG THỨ HAI BẮT ĐƯỢC KHI PROMOTE (cùng lớp với bug line-755 phiên trước, verify không tin comment):** golden-cell FLOOR ở `if VALUE_VERSION in ("v3","v3_da"):` **BỎ SÓT "v3_div"** → dưới v3_div golden floor **KHÔNG fire** (BUY-NOW rơi 46→32, 14 dislocation VCB/BID/SAB/ACV/VNM/FPT/CTR/VGC/REE/CMG/TV2/VSC/DGC/SZC mất floor). Nếu promote nguyên trạng = âm thầm ship regression. **Fixed:** thêm "v3_div" (v3_div là SUPERSET của v3_da nên PHẢI kế thừa golden floor). Sau fix: golden floor fire dưới v3_div = 15 tên (thêm LCG — value_score của LCG bị div-lens hạ nên rơi khỏi BUY-NOW rồi được floor lại; zone cuối vẫn BUY-NOW như v3_da, không phải diff thật).
  ⚠️ **Đính chính số phiên trước:** job 033021 báo "zone shift 22/107" — con số đó BỊ NHIỄM bởi golden-floor bug (14 tên mất floor lẫn vào). Sau khi fix line-783, **zone shift thật của div-lens = 7/107** (golden floor fire cả 2 phía, chỉ còn hiệu ứng lens thuần).

**Self-check (fresh live snapshot, 785 rated / 107 investable, interpreter `/home/trido/thanhdt/wc_venv/bin/python`):**
- **rating (1-5): 0/785 khác** ở CẢ 3 cặp: v3_da-vs-v3_div, default-vs-v3_div, default-vs-ORIG(old v3_da default) → **value-axis ONLY**. Production selectors (custom30V/BAL/LAG) đọc gate_rating≤3 off `tav2_bq.fa_ratings_8l.rating`, KHÔNG đọc value_score/zone → **ZERO NAV impact** (đường tiền không đổi 1 đồng).
- **flip xác nhận:** chạy no-env in `[VALUE_VERSION=v3_div]` + golden floor 15 (== explicit v3_div). rollback `VALUE_VERSION=v3_da` in `[VALUE_VERSION=v3_da]` + golden floor 14 (khớp trước-đổi). v3 (floor 14) / v2 (no floor) smoke exit 0.
- **phạm vi div-lens:** value_score re-weight 48/107 tên (max|Δ|0.091) — khớp ~46/107 job trước (chênh 2 = live-snapshot jitter, value_score là composite không do golden floor); zone shift **7/107** (đã sửa, sạch): CTI/VGT/MWG hạ (yield thấp), SHS/DCM/VEA/OIL firm-up (payer) — hợp lý, đúng lens 0.15 coverage-aware.
**Rollback:** `VALUE_VERSION=v3_da python rating_8l.py` (== hành vi cũ trước promote). **Không backtest CAGR/Sharpe** — selector không đọc value_score (trục rating/diagnostic), wire vào selector là quyết định KHÁC cần N-budget riêng.

## 2026-07-14 — DCF ABSOLUTE-VALUATION LENS (2-stage FCFE, VN non-financial) — jobs Taylor_20260714_042622 (build) → _051643 (finish) — RESEARCH TOOL, NOT wired to production
**What:** new absolute intrinsic-value lens complementing the 8L *relative* lenses (PE-vs-history, PB-vs-Gordon, EVEB). Files: `dcf_valuation.py` (model+CLI), `dcf_backtest.py` (2 studies), FV cache `mike/agents/Taylor/dcf_exp/fv_releases.parquet`, run log `dcf_exp/backtest_run.log`, framework `mike/agents/Taylor/dcf_valuation_framework.md`. **No production/trading_rules/allocator/rating_8l touched.**
**Model:** FCFE proxy = CF_OA+CF_Invest (base = norm 3y-avg (CF_OA_3Y+CF_Invest_3Y)/3). r = Big-4 12M deposit (deposit_rate_vn) + ERP 6.5% = 13.30% today. g_term = 5y-avg CPI (cpi_vn) = 3.40%. g_explicit = g_term + 0.50·(g_trailing−g_term), clamp [−2%,+20%]. Gates: exclude financials, CF_OA_3Y>0, norm-FCFE>0, OShares>0.

**STUDY A — recency-weight calibration (REJECTED full extrapolation).** Panel n=6,332 firm-years, 2009-2024, 892 non-fin tickers; predict next-year TTM-earnings growth. rankIC of trailing→next growth is NEGATIVE every window (mean-reversion): equal-1/3 = **−0.104 IS / −0.199 OOS / −0.151 ALL**; recency-tilt (60/25/15) strictly WORSE (−0.118/−0.221/−0.170). MAE: equal 0.641 ALL best. ⇒ use EQUAL weights + shrink-0.50 toward terminal (full extrapolation empirically unjustified). Growth direction is unforecastable; shrink just bounds the assumption.

**STUDY B — margin-of-safety forward-return IC (POSITIVE, stable).** Panel 51,529 rows · 144 months · 959 tickers, non-fin rating≤3, point-in-time FV as-of merged to monthly price panel, stale FV (>15mo) dropped. Cross-sectional Spearman IC of MoS vs forward return, monthly-averaged:
| window | 1M | 2M | 3M |
|---|---|---|---|
| ALL 2014-26 | +0.0444 (t7.3) | +0.0584 (t9.4) | +0.0690 (t11.6) |
| IS 2014-19 | +0.0410 (t4.5) | +0.0508 (t5.4) | +0.0690 (t7.5) |
| OOS 2020-26 | +0.0473 (t5.8) | +0.0646 (t7.9) | +0.0690 (t8.9) |
Quintile monotone (profit_2M, richest→cheapest): 1.70→2.24→2.68→3.24→4.94. **Positive, monotone, IS/OOS-stable, OOS≥IS (no overfit), strengthens with horizon.** Modest magnitude (~0.05-0.07) = real value signal, NOT stand-alone alpha. (authoritative run = `dcf_exp/backtest_run.log`; `/tmp/dcf_ic.log` shows a qcut `inf` edge-artifact in quintile 3, IC/t identical to ±0.001.)

**DEMO — 5 Group-A watchlist names (as-of 2026-07-13, r13.30/g_term3.40):**
| tk | DCF | FV/sh | price | MoS | sector_lens (relative) |
|---|---|---|---|---|---|
| MSH | no FCFE (capex>CFO) | — | 31,750 | — | BUY PE 5.70 cheap |
| PVT | no FCFE (tanker buildout) | — | 18,950 | — | BUY PB 0.83 trough |
| HAH | no FCFE (ship buildout) | — | 50,800 | — | BUY EVEB 4.21 cheap |
| CTR | RICH | 52,564 | 73,800 | −40.4% | BUY EVEB 9.74 accum |
| DHG | RICH | 51,614 | 92,500 | −79.2% | BUY PE 13.4<MA5Y 15.05 |
DCF disagrees with relative lens on all 5 — the point of an absolute lens: (1) 3/5 in DCF blind spot (capex-heavy, FCFE<0 → tool abstains; relative asset/EV lens is right tool = coverage boundary, not contradiction); (2) CTR/DHG compute RICH despite relative-cheap = value-trap flag (DHG archetype: cheap vs own 5Y PE but ~80% above intrinsic, driven by declining earnings g2 −10.2/g3 −16.6); (3) conservative level bias → use ranks/value-trap flags not an absolute buy line.

**SENSITIVITY (CTR/DHG):** ±1% r → FV ~±10%; ±2% g → ~±8%. Verdict ROBUST — even at most-favorable corner (r−1%) both stay RICH (CTR −26%, DHG −61%). Rule: distrust any MoS that flips sign inside the ±1%r/±2%g box.
**LIMITATIONS:** coverage (FCFE-positive gate excludes capex-heavy + all financials); growth unforecastable (Study A); parameter fragility (§sens); net-borrow≈0 simplification; modest IC = interpretive aid not a book; research BQ-cache prices (never for live sizing). **Status: interpretive/reference tool. Wiring into any selector = a separate decision needing its own N-budget + backtest.**

**ROBUSTNESS ADD-ON (job Taylor_20260714_055038, `dcf_rate_robustness.py`):** Spyros flagged that `deposit_rate_vn.py`'s 26 anchors are all calibrated on ONE date (2026-06-19) → discount-rate hindsight, esp. IS 2014-19. Deposit series DOES vary (annual means 6.65→4.78→6.13, spread 2.8pp/std 0.78). **Test: re-run Study B IC with a CONSTANT r=12.47% (window-mean deposit 5.97% + ERP 6.5%) applied to all dates** (removes all date-level rate info incl. hindsight). Result vs pinned: ALL Δ={1M −0.0003, 2M −0.0009, 3M −0.0010}; IS Δ≤−0.0025; OOS Δ≤+0.0003 (panel 51,367 rows/144 mo/952 tk; 4,525 pre-2014 degenerate g_term≥r releases skipped, all outside eval window). **VERDICT: IC NOT sensitive to deposit hindsight** — rate is date-only (same across tickers within a month), so within-month cross-sectional MoS rank differences out the common level. Same argument covers CPI-proxy (terminal g = 100% proxy pre-2025). Residual caveat: robust to rate LEVEL being wrong, does NOT make historical MoS *level* point-in-time-clean → use ranks not the line (§6.3). Also patched `dcf_valuation.py terminal_growth()` to return `frac_real` + CLI prints `terminal g = X% (Y% REAL NSO / Z% PROXY)` with soft WARN when frac_real<15% (Winston: 13/60=21.7% real at 2026-06). FV math unchanged (verified). Framework §7.1 + §8.

**ORTHOGONALITY / RESIDUAL-IC (Pha 1, job Taylor_20260714_061144, `dcf_orthogonality_test.py`) — the gate before ANY wire:** is MoS an independent axis or just 1/PE with more steps (the failure mode that killed composite-as-selector: 1/PE dominant factor absorbed everything)? Reuse Study B panel (51,529 rows/144 mo/959 tk, FV not recomputed) + point-in-time PE/PB/EVEB merged on same rows (98/98/96% cov). **t-stat on MONTHLY IC series n≈144 (time-series t), NOT 51k pooled rows — Spyros' method question, confirmed correct.** (1) Cross-sectional rank-corr rank(MoS) vs rank(1/PE)=**+0.285** ALL / 0.281 IS / 0.288 OOS; vs 1/PB=0.334; vs 1/EVEB=0.346 — all **modest 0.28–0.39, far from collinear** (>0.7 if same thing). (2) Residual IC (neutralize MoS in rank space, IC of residual vs fwd ret): **MoS⟂1/PE** keeps ~55–60% of raw IC, sig BOTH windows all horizons (3M: IS +0.0412 t4.4 / OOS +0.0373 t5.2); MoS⟂1/PB even higher (3M IS 0.0565/OOS 0.0508); MoS⟂1/EVEB sig both (3M IS 0.0425 t4.7 / OOS 0.0294 t3.8); **MoS⟂[1/PE,1/PB,1/EVEB] joint** (hardest) still +sig at 2M/3M both windows (3M IS +0.0261 t2.8 / OOS +0.0212 t3.2), only 1M/2M-IS lose sig (t1.5). **VERDICT: MoS IS an independent information axis → GO qualifies for Pha 2 consideration.** Not 1/PE relabeled; composite-selector failure does NOT repeat. **Honest caveat: residual ≈ half raw IC (meaningful share shared w/ relative lenses); modest incremental axis NOT large new alpha; edge concentrated at 2–3M horizon, weak at 1M once all 3 relatives removed** — bounds Pha 2 weighting. Framework §7.2. Research-only, 0 production touch.

## Pha 2 — DCF check tích hợp vào plan generation (DollarBill, 2026-07-14)

**File thay đổi:** `trading_bot/plan.py` (field mới) + `trading_bot/strategies.py` (hàm `_dcf_check_for_order` + call trong build_plan).

**Tích hợp:** mỗi BUY order trong plan JSON giờ có field `dcf_check` theo schema:
```json
{"status":"RICH"|"CHEAP"|"NOT_COMPUTED","margin_of_safety":<float|null>,"robust":<bool>,"as_of":"YYYY-MM-DD"}
```
+ field `dcf_override_reason` (bắt buộc ghi khi RICH+robust+BUY, nếu trống → WARN note trong plan).

**Nguồn dữ liệu:** `dcf_valuation.fair_value()` đọc từ `data/bq_cache/ticker_financial.parquet` (local, không gọi BQ live). Fail-safe: mọi lỗi → `NOT_COMPUTED` với reason=`dcf_error:...`, plan vẫn build bình thường.

**robust = True** khi MoS không đổi dấu qua sensitivity box (±1pp discount rate, ±2pp growth) — đúng ngưỡng thống nhất Spyros/họp round-table.

**Verified (2026-07-14):**
- CTR @73,800: RICH, MoS=−40.4%, robust=True ✓
- DHG @92,500: RICH, MoS=−79.2%, robust=True ✓
- E1VFVN30 (ETF): NOT_COMPUTED reason=insufficient_history ✓
- VIC: NOT_COMPUTED reason=fcfe_negative_buildout ✓
- Backward compat: old plans load với dcf_check=None ✓
- Save→load round-trip: JSON schema đúng ✓
- bot_prepare_plan.py --dry: KHÔNG crash, plan build bình thường ✓

**Giới hạn:** discretionary/informational only — KHÔNG block/tự động loại lệnh. Quyết định cuối = user khi duyệt plan.

## Pha 2 — DCF echo vào execution audit trail (Mafee, 2026-07-14)

**File thay đổi:** `trading_bot/plan.py` (+ `dcf_check: dict`, `dcf_override_reason: str` vào `PlannedOrder`) + `trading_bot/executor.py` (state parents + bus event trong `_sync_fills`).

**Logic:**
- `load_plan()` tự-preserve `dcf_check`/`dcf_override_reason` từ JSON (field đã trong known set, không cần thay đổi filter).
- `Executor._load_state()` ghi `dcf_check` vào `state["parents"][order_id]` → field tồn tại trong `exec_*_state.json` cho audit.
- `Executor._sync_fills()` khi delta fill > 0 cho BUY với `dcf_check.status=RICH AND robust=True`: publish bus event `finding/dcf-rich-fill` (chứa ticker, order_id, filled_delta, dcf_check, dcf_override_reason). KHÔNG chặn lệnh, KHÔNG thay đổi execution path.
- Backward-compat: plan không có `dcf_check` → `dcf_check=None`, không bus event, không lỗi.

**Selfcheck `dcf_check_selfcheck.py` — 8/8 PASS:**
1. PlannedOrder giữ dcf_check + dcf_override_reason ✓
2. Backward-compat (dcf_check=None) ✓
3. load_plan() giữ dcf_check từ JSON ✓
4. Executor state giữ dcf_check trong parents ✓
5. Executor state dcf_check=None khi order không có ✓
6. _sync_fills publish bus event cho RICH+robust BUY ✓
7. KHÔNG publish khi CHEAP/NOT_COMPUTED/None ✓
8. KHÔNG publish khi SELL side dù RICH ✓

## Pha 4 — DCF-as-gate PLACEBO test (Taylor, 2026-07-14, job Taylor_20260714_080414)

**Mục đích**: trả lời killer objection duy nhất mà quant-skeptic dùng để REFUTED Pha 3
(`mike/logs/verify_20260714_073843.log`): "~3 tên bị hoán đổi trong rổ PARKING 30 tên, chưa ai chứng
minh 1 hoán đổi NGẪU NHIÊN cùng cỡ không tạo ra spread tương đương".

**Control**: `BASKET_DCF_MODE=placebo_random` + `BASKET_DCF_PLACEBO_SEED` (custom_basket.py, mặc định
OFF). Mỗi ngày rebal d loại ĐÚNG n_d tên mà exclude_rich thật sự loại ở chính ngày d (đo từ cùng
`dcf_at`, không ước lượng) nhưng chọn NGẪU NHIÊN. Cùng số lượng / cùng pool / cùng bước / cùng
fail-safe → khác biệt DUY NHẤT vs biến thể A là CHỌN AI. RNG seed theo `(SEED, date.toordinal())`
→ mỗi ngày độc lập, cả path tái lập chính xác. 20 seed = phân phối null.

**Audit** (verified, không giả định): 20/20 run `self-check 0 VND` (cả BAL+LAG); mọi seed loại đúng
740 tên / 48 ngày (mean 15.42/ngày) = y hệt exclude_rich; **regression guard PASS** — chạy lại config
OFF dưới code đã vá cho ra NAV series **identical** với ctrl Pha 3 (`_exp_dcfctrlrerun20260714.csv`)
→ nhánh placebo KHÔNG động vào path selection dùng chung.

**KẾT QUẢ — objection KHÔNG đứng vững. varA là outlier rõ rệt vs null:**
| window | metric | null mean±SD | varA | z | #≥varA |
|---|---|---|---|---|---|
| FULL | ΔCAGR | −0.09 ± 0.43 | **+0.99** | +2.51 | **0/20** |
| FULL | ΔSharpe | +0.012 ± 0.021 | **+0.059** | +2.26 | **0/20** |
| OOS 2020+ | ΔCAGR | −0.14 ± 0.57 | **+1.50** | +2.85 | **0/20** |
| OOS 2020+ | ΔSharpe | −0.012 ± 0.030 | **+0.063** | +2.53 | **0/20** |
| IS 2014-19 | ΔCAGR | −0.03 ± 0.78 | +0.49 | +0.68 | 5/20 |

Hoán đổi ngẫu nhiên cùng cỡ đáng giá ≈ 0 trung bình (±0.43pp CAGR). varA nằm ~2.5 SD ngoài null,
0/20 seed random bằng hoặc hơn. Mạnh nhất Ở OOS (z=2.85) — ngược với dấu hiệu overfit thường gặp.

**KHÔNG PHẢI GO** (4 điều placebo KHÔNG chứng minh): (1) **objection 2017/2021 SỐNG NGUYÊN** — per-year
ΔCAGR 2017 +7.52pp / 2021 +8.71pp = ~100% tổng edge (+16.2pp); "không phải random" ≠ "lặp lại được".
(2) null random ≠ null multiple-testing — câu hỏi DSR/N-trials chưa đụng tới. (3) **DCF-hơn-random ≠
DCF-cụ-thể** — 1 rule hệ thống ĐƠN GIẢN hơn (vd loại các tên PE cao nhất) có thể bắt cùng spread;
**placebo theo value-proxy (thay vì random) là test tiếp theo cần làm, tôi CHƯA chạy** — đề xuất
quant-skeptic đòi test này trước mọi GO. (4) daily-return t=1.02/p=0.31 Pha 3 KHÔNG đổi.

**Trạng thái: REFUTED bị THÁCH THỨC đúng ở killer objection, CHƯA bị lật.** Research-only, 0 chạm
production (`BASKET_DCF_MODE` default OFF → production byte-identical). Route quant-skeptic.

**Artifacts**: `data/*_exp_dcfplacebo<1..20>.csv` (§8: seed trong filename), `dcf_placebo_test.py`,
`data/dcf_placebo_logs/` (runner.sh + 20 log + DONE_MARKS).
Reproduce: `SEEDS="1 2 3" bash data/dcf_placebo_logs/runner.sh` → `$DNA_PYEXE dcf_placebo_test.py`

---

## Sector-cap cho custom30V (yieldcombo basket) — **NO-GO cả 3 biến thể** (2026-07-14, job `Taylor_20260714_095953`)

**Câu hỏi:** basket custom30V dùng `BASKET_WT=namecap` (cap tên 10%, KHÔNG cap ngành). Tại rebal
2026-05-05 sector-8 (ICB/1000=8 = ngân hàng 8355 + BĐS 8633 + CK/DVTC 8773/8777) = **95.5%** rổ.
Cap ngành có cải thiện risk-adjusted không? (`weight_scheme="sectorcap"` có sẵn trong code từ
2026-06-15 nhưng **chưa từng backtest**.)

**Lệnh (§8: mỗi run 1 `EXP_TAG` riêng → CSV R3 pinned KHÔNG bị đụng; đã verify mtime R3 = Jul 12):**
```bash
# baseline / A / B / B×1.5 — chung: NAV_TOTAL_B=50 ETF_LIQ=custompitg BASKET_SELECT=yieldcombo
# BQ_CACHE_THREADS=1 PARK_STATES="3:0.7" AUDIT_END=2026-06-19 $DNA_PYEXE pt_v23_audit_2014.py v23a none postbull 0 edge
EXP_TAG=seccap_base   BASKET_WT=namecap
EXP_TAG=seccap_Afix50 BASKET_WT=sectorcap                                 # A: fixed cap 0.50 (code có sẵn)
EXP_TAG=seccap_Bmkt   BASKET_WT=sectorcap BASKET_SECCAP_MODE=mktcap       # B: cap = mkt-cap w8 PIT
EXP_TAG=seccap_Bx15   BASKET_WT=sectorcap BASKET_SECCAP_MODE=mktx1.5      # B×1.5: value-tilt allowance
```

**Full harness (self-check 0 VND cả 4 run):**

| Biến thể | CAGR | Sharpe | MaxDD | Calmar | IS 14-19 | OOS 20-26 |
|---|---|---|---|---|---|---|
| baseline (namecap = production) | 27.09% | 1.81 | −18.3% | 1.48 | 23.37 | 30.58 |
| A fix50 | 26.88% | 1.81 | −18.1% | 1.48 | 23.30 | 30.23 |
| B mktcap | 26.93% | 1.82 | −18.1% | 1.49 | 23.22 | 30.40 |
| B×1.5 | 27.05% | 1.82 | −18.3% | 1.48 | 23.27 | 30.60 |

Δ vs baseline: A −0.21pp (IS −0.07 / OOS −0.35) · B −0.16pp (IS −0.15 / OOS −0.18) → **chữ ký
IS/OOS ÂM cả hai vế** = trượt chuẩn PASS. (baseline 27.09 ≠ 27.84 pinned = data-drift adj-price;
đã tự chạy baseline cùng snapshot để so cùng thước — đúng META caveat.)

**Vehicle thuần (custom30V level, không pha loãng bởi BAL/LAG) — số quyết định:**

| Biến thể | CAGR | Sharpe | **MaxDD** | Calmar |
|---|---|---|---|---|
| baseline | 29.86% | 1.24 | **−41.0%** | 0.73 |
| A fix50 | 28.71% | 1.22 | **−42.1%** | 0.68 |
| B mktcap | 28.59% | 1.22 | **−42.1%** | 0.68 |

→ **Cap ngành làm XẤU ĐI mọi chiều KỂ CẢ drawdown.** Trực giác "tập trung=rủi ro→cap sẽ giảm DD"
**bị số liệu bác**: đuôi phi-tài-chính của rổ là small-cap beta cao, sập mạnh hơn bank large-cap.
0.2pp DD "cải thiện" ở full harness = nhiễu pha loãng, không phải cơ chế. Turnover A/B 2.72×/năm
vs baseline 2.43× (+0.09pp phí/năm @TC 0.3%) mà harness **không hề charge** (`build_pit`:
`ret=Σ(W×r)`, không có phí nội bộ basket) → −0.21pp của A là **cận trên lạc quan**.

**Task 1 — tập trung ngành là DRIFT dài hạn, không phải cực đoan nhất thời** (48 rebal q2m5,
trọng số dựng lại khớp `custom30v_8l_publish.csv` tới 4 chữ số → LÀ số production):
w8 2014 0.25 → 2016 0.14 → 2018 0.57 → 2020 0.57 → 2022 0.74 → 2024 0.77 → **2026-05-05 0.955**.
**ĐÍNH CHÍNH tiền đề dispatch:** mkt-cap w8 thật của `ticker_prune` **KHÔNG** phải 25-35% —
mean **47.0%**, hiện tại **63.7%**. Thị trường VN thật sự nặng tài chính; basket vượt thị trường
36/48 rebal (tilt thật) nhưng phần lớn mức tập trung là **phản chiếu thị trường**.

**⚠️ Cảnh báo phương pháp:** cap bind 25-26/26 rebal OOS nhưng chỉ 6/22 (A) IS → cơ chế **ngủ đông
in-sample**, walk-forward IS/OOS **là công cụ SAI** ở đây (đúng bài học DT5G "IS = +0.00pp exactly").
Verdict dựa trên vehicle-level + dấu nhất quán mọi chiều, không dựa chữ ký IS/OOS.

**Verdict: NO-GO — không wire gì.** Không phải "edge nhỏ" mà **sai dấu mọi chiều đo**. Không cần
DSR/PBO (chỉ có nghĩa khi có ứng viên dương). Lý do bản chất: tập trung sector-8 là **hệ quả cơ học
của value axis** (1/PE+1/PCF; bank VN PE/PCF thấp cấu trúc) — đúng factor mạnh nhất của hệ (IC
+0.125, "Value dominates ALL regimes"). Cap ngành = cắt chính alpha đó, đổi lấy đuôi small-cap
kém-value + rủi ro hơn. Rủi ro tập trung là THẬT & đáng theo dõi, nhưng **sector-cap không phải
công cụ xử lý nó**.

**Task 3 — lệnh HPG→LPB:** sector-cap là cơ chế TRỌNG SỐ, không phải cơ chế CHỌN TÊN → 30 tên
**giống hệt** dưới mọi biến thể. LPB **là** thành viên dưới cả 3 (baseline 5.25% / A 2.75% /
B 3.50%); HPG **không** là thành viên dưới bất kỳ biến thể nào. → swap vẫn đúng hướng; sector-cap
không đưa ra tên khác thay LPB (chỉ đổi size ~½ + kéo theo rebalance rộng 13 tên đuôi).

**Production KHÔNG đổi gì**: `BASKET_SECCAP_MODE` default OFF = byte-identical (guard
`seccap_dyn_selfcheck.py` 9/9 PASS: OFF byte-identical · dyn bind thật · multiplier · raise khi
sai weight_scheme · đại số `_cap_sector`). `custom_basket.py` default, `BASKET_WT` production,
`trading_rules.json`, plan hiện tại: **không chạm**.

**Artifacts**: `mike/agents/Taylor/sector_cap_framework.md` (phương pháp mcap ngành + cách cap),
`sector_conc_audit.py` + `sector_conc_history.csv` (48 rebal), `seccap_vehicle_compare.py` + `.csv`,
`seccap_dyn_selfcheck.py`, `data/*_exp_seccap_{base,Afix50,Bmkt,Bx15}.csv`, log `mike/agents/Taylor/seccap_logs/`.

## Route-aware custom30V selector `BASKET_SELECT=v3route` — ~~CẦN VERIFY THÊM (lean GO)~~ → **NO-GO, KHÔNG WIRE** (2026-07-14, job `Taylor_20260714_112932` → fix quyết định `Taylor_20260714_121717`)

> ⚠️ **MỤC NÀY ĐÃ BỊ LẬT.** Số `+7.63pp` dưới đây **quy sai công** (so với `yieldcombo` = gộp 2 trục).
> Đóng góp THẬT của fix route = **−2.38pp** (âm cả IS lẫn OOS). Xem mục **`v3route` FIX QUYẾT ĐỊNH**
> ở cuối file. Giữ nguyên phần dưới làm dấu vết audit.

**Tiền đề (user)**: `yieldcombo` (production) xếp hạng bằng `rank(1/PE)+rank(1/PCF)` cho MỌI tên →
so ngân hàng với công ty sản xuất trên cùng thước `1/PCF`. PCF của bank = dòng tiền gửi/cho vay
(bảng cân đối), KHÔNG phải tiền do lõi kinh doanh tạo ra → **không so ngang hàng được**.

**v3route** = `v3latest` + đúng 1 đổi: BANK/INSURANCE/SECURITIES chấm bằng `rating_8l.value_score_v2`
verbatim (`0.65*ey_pct_WITHIN_route + 0.35*(0.5-pb_z/2) + cfo_confirm(±0.05/-0.08) + track_bonus`;
pb_z IC **+0.136** cho BANK, đã validate — không chế số mới). Mọi route khác **byte-identical
v3latest** → ablation sạch 1 trục. REALESTATE/POWER **cố ý giữ** đường v3latest (ablation riêng).

**Config**: NAV_TOTAL_B=50, PARK_STATES=3:0.7, DT5G, threads=1, AUDIT_END=2026-06-19, BASKET_WT=namecap.
**Self-check 0 VND cả 2 arm** (BAL+LAG). Cả 2 arm chạy CÙNG hôm nay/cùng vintage → delta hợp lệ.

| VEHICLE (custom30V standalone) | CAGR | Sharpe | MaxDD | Calmar | CAGR IS | CAGR OOS |
|---|---|---|---|---|---|---|
| yieldcombo | 29.83% | 1.24 | −40.98% | 0.73 | 23.53% | 35.89% |
| **v3route** | **37.47%** | **1.51** | **−36.39%** | **1.03** | **29.68%** | **45.12%** |
| Δ | **+7.63pp** | +0.27 | **+4.59pp tốt hơn** | +0.30 | **+6.15pp** | **+9.24pp** |

| HỆ 2-book V2.4 đầy đủ | CAGR | Sharpe | MaxDD | Calmar |
|---|---|---|---|---|
| baseline yieldcombo | 27.09% | 1.81 | −18.3% | 1.48 |
| **v3route** | **27.96%** | **1.88** | **−18.6%** | **1.50** |
| Δ | **+0.87pp** | +0.07 | **−0.3pp xấu hơn** | +0.02 |

**Multiple-testing (KB §5)**: N trials = 10 selector mode. **DSR = 1.0000 PASS** mọi N (10/25/50/138)
— *nhưng tự hạ trọng số: DSR chấm NAV toàn hệ, Sharpe do V2.4 quyết định chứ không phải cú swap*.
**Per-year LOO: edge CAGR dương 13/13** (min +0.36pp @drop 2017, max +1.48pp @drop 2024); **Calmar
dương 12/13** (drop 2017 = −0.002 ≈ hoà) → **KHÔNG phải reshuffle-luck 1-2 năm** (khác DCF varA).
Recompute độc lập từ CSV: **+0.88pp** vs harness **+0.87pp** (lệch do calendar-time vs 252d) → khớp.

**⚠️ OBJECTION THẬT — 3 năm gần nhất ÂM ở cấp hệ**: 2024 **−5.57pp** / 2025 **−1.24pp** / 2026
**−2.37pp**. Thắng 8/13 năm (mean +0.92 / median +1.08pp); edge tập trung 2016-18 + 2022-23. LOO cho
thấy các năm gần đây **kéo edge xuống** (bỏ 2024 → edge tăng +1.48pp), không tạo ra nó. Edge vẫn
dương 13/13 nên chưa bị lật, nhưng **câu hỏi mở: noise 3 năm hay cơ chế đang xói mòn?** → đây là
killer objection phải giao quant-skeptic.

**Basket rebal 2026-05-05 (overlap 21/30)**: **FINANCIAL 18/30 → 10/30; BANK 13/30 → 6/30.**
OUT: BID·CTG·LPB·MBB·TCB·VCB[BANK], EVF[SEC], DCM[CYC]. IN: FPT·GAS·VNM·PNJ·DGW·GEE[COMPOUNDER],
DIG·HDG[RE], HPG[CYC]. → bỏ thước 1/PCF sai thì **một nửa ngân hàng rơi ra** (chúng vào rổ nhờ chỉ
số vô nghĩa với chúng). **HPG: yieldcombo OUT → v3route IN (liq_rank 29); LPB: IN → OUT** ⇒ **v3route
đảo ngược đúng 180° cả 2 lệnh plan 07-14 (bán HPG / mua LPB)** — user HOLD hôm nay là may; chốt
hướng selector TRƯỚC khi xử nốt basket-drift HPG.

**Selfcheck** `route_selector_selfcheck.py` **6/6 PASS**: OFF byte-identical (default `blend`) ·
bóp PCF của ACB → v3route **0.0000** vs v3latest 0.0353 (trục thật sự đổi) · bóp pb_z → 0.0431 ·
1010 tên phi-tài-chính **0 khác biệt**, 79/79 tài chính ĐỀU đổi · rank WITHIN route (shock PE thị
trường → 0 bank dịch) · thiếu pb_z → **abstain −1**, không bịa 0.5 · v2 tái lập rating_8l đúng 6 chữ
số (ACB 0.538235 vs 0.538235).

**⚠️ SỰ CỐ ĐÃ XỬ LÝ — canonical R3 CSV bị ghi đè**: baseline (`yieldcombo` → `_sel_tag` rỗng theo
thiết kế) ghi đè đúng file pinned `..._wtnamecap.csv` lúc 18:42 (đúng mẫu §8 2026-07-06). **Đã khôi
phục** từ `R3_pinned_backup_20260714.csv`, verify md5 `4d736d91…` khớp lại `_exp_dropMOMN-MOMS.csv`
(= R3 pinned thật). Rerun hôm nay giữ ở `_exp_selbaseline20260714.csv`. Bài học: tag rỗng bảo vệ
*tên file production*, KHÔNG bảo vệ *artifact pinned* khỏi một rerun hợp lệ.

**⚠️ PHÁT HIỆN PHỤ — R3 pinned KHÔNG tái lập được trên vintage hôm nay**: baseline production chạy
lại = **27.09%** vs registry pin **27.84%** (07-12) → **−0.75pp thuần data vintage** (fix cache 8L /
ticker_prune chunked 07-13). Mọi run hôm nay nhất quán với nhau (md5 khớp `_exp_dcfctrl20260714`) nên
A/B vẫn hợp lệ, **nhưng cần quyết định re-pin R3 riêng** — nền so sánh đang trôi.

**Rủi ro tồn dư (pre-existing)**: `build_value_panel.py` khai báo route bằng **port copy-paste** của
`rating_8l.route_of` (dòng 71), không import → 2 nguồn sự thật. Đối chiếu tay: **hiện khớp 100%**.
Đề xuất (ngoài phạm vi job): panel import trực tiếp từ `rating_8l`.

**Production KHÔNG đổi gì**: `BASKET_SELECT` default = `blend`; production set `yieldcombo` tường
minh → không bao giờ vào nhánh v3route. `custom_basket.py` default / `BASKET_WT` / `trading_rules.json`
/ plan hiện tại: **không chạm**. **BẮT BUỘC quant-skeptic CONFIRMED trước mọi cân nhắc wire.**

**Artifacts**: `mike/agents/Taylor/route_aware_selector_framework.md`, `route_selector_selfcheck.py`,
`mike/agents/Taylor/route_exp/` (logs/, vehicle_metrics.csv, members_{v3route,yieldcombo}.csv,
basket_compare.py, route_robustness.py, R3_pinned_backup_20260714.csv),
`data/*_exp_selv3route.csv` + `data/*_exp_selbaseline20260714.csv`.

---

## `v3route` FIX QUYẾT ĐỊNH — **NO-GO, edge KHÔNG TỒN TẠI khi tách bạch** (2026-07-14, job `Taylor_20260714_121717`)

Chạy theo đúng khuyến nghị quant-skeptic (REFUTED, verify 12:07:14) cho finding `Taylor_20260714_112932`.
**Fix đã làm đúng và đủ — edge không sống sót.** REFUTED **giữ nguyên**. Research-only, production **0 chạm**.

### Lỗi lớn hơn cả bug skeptic bắt: arm `v3latest` CHƯA TỪNG ĐƯỢC ĐO
Mọi số cũ quote vs `yieldcombo`, nhưng `v3route3` khác `yieldcombo` ở **2 chiều**: **(a)** trục định giá
→ composite 8L `v3latest` (áp cho MỌI route, **không liên quan route-aware**), **(b)** fix route tài chính
(**premise của user**). Không đo `v3latest` ⇒ (a)+(b) gộp làm một, toàn bộ công ghi cho (b).

### Cấp vehicle — 5 arm, cùng vintage/config (`route_v3latest_arm.py`, `route_fix_compare.py`)
| arm | CAGR | Sharpe | MaxDD | Calmar | IS | OOS | fin/30 |
|---|---|---|---|---|---|---|---|
| yieldcombo (production) | 29.83% | 1.24 | −40.98% | 0.73 | 23.53% | 35.89% | 9.27 |
| **`v3latest`** (trục (a) đơn thuần) | **38.38%** | **1.51** | **−34.96%** | **1.10** | **32.07%** | **44.51%** | 6.98 |
| `v3route` (REFUTED, lệch thang) | 37.47% | 1.51 | −36.39% | 1.03 | 29.68% | 45.12% | 5.08 |
| `v3route2` (pct-norm, quá đà) | 36.22% | 1.47 | −36.29% | 1.00 | 29.49% | 42.76% | 6.19 |
| **`v3route3`** (quantile-match, tham chiếu) | 36.01% | 1.46 | −36.41% | 0.99 | 29.52% | 42.30% | 6.54 |

`v3latest` **thắng mọi arm route ở mọi chiều** → thêm fix route lên trên chỉ làm xấu đi.

### Phân rã sạch của `+7.63pp` (cộng khớp chính xác)
```
 +8.55pp  (a) trục composite 8L    v3latest − yieldcombo   <- KHÔNG liên quan route
 −2.38pp  (b) fix route THẬT       v3route3 − v3latest     <- premise user, đã tách bạch
 +1.46pp  (c) artifact thang đo    v3route  − v3route3     <- đúng bug skeptic bắt
 ───────
 +7.63pp  = headline job 112932    ✓ (8.55 − 2.38 + 1.46 = 7.63)
```
**(b) ÂM CẢ HAI CỬA SỔ** (không phải hiện tượng 1 cửa sổ): IS **−2.56pp** · OOS **−2.20pp**.
*(so sánh: (a) IS +8.54 / OOS +8.62)*

### Đòn kết liễu 2: `v3latest` ĐÃ BỊ BÁC 2026-06-22 — và **cấp vehicle ĐẢO DẤU OOS**
Registry THREAD (b) (dòng ~145-154, drift-controlled, self-check 0 VND) đã đo `v3latest` **ở cấp hệ**:
IS **+1.40pp** / **OOS −0.78pp** → *IS-overfit, GIỮ yieldcombo, KHÔNG nhận v3 composite làm selector*.
Nhưng **cấp vehicle hôm nay nói OOS +8.62pp**. ⇒ **Proxy vehicle không chỉ suy giảm — nó ĐẢO DẤU**
(custom30V chỉ là sleeve park khi NEUTRAL; CAGR vehicle tính cả những đoạn sleeve không được dùng).
**Không bao giờ tuyên GO cho selector custom30V từ số cấp vehicle.**

### Các test phụ
- **§3 ABSTAIN — giả thuyết coverage-artifact BỊ BÁC** (sòng phẳng: điểm finding gốc đứng vững).
  `V3R_ABSTAIN_IMPUTE=1` (gán pb_z trung vị route thay vì loại): CAGR **36.46%** (+6.63pp, fin 7.46/30)
  **> `v3route3` 36.01%** ⇒ ABSTAIN **làm mất −0.45pp**, không tạo edge.
- **§4 SENSITIVITY — plateau THẬT nhưng quanh đóng góp ÂM.** 7 cell (`W_ABS` .55/.65/.75 × cfo off/×2 ×
  track off/×2): edge **+5.72 … +6.65pp**, sd 0.33, default không phải spike. Nhưng mọi cell mang sẵn
  +8.55pp của (a) ⇒ thực chất **−1.9 … −2.8pp so `v3latest`**: robust ở chỗ **hơi có hại**.
- **§2 PLACEBO — CONFOUND, verdict tự in của script SAI, KHÔNG ĐƯỢC TRÍCH.** 20 seed count-matched:
  placebo mean −2.13pp, real +6.18pp, z=+5.12; script in *"WHICH names are dropped carries real
  information"* — **sai**: placebo dựng trên ranking `yieldcombo` còn `v3route3` lấy phi-tài-chính từ
  `v3latest` ⇒ z đang đo **trục (a)**. Placebo đúng (nền `v3latest`) **không chạy**: thứ nó cần giải
  thích (edge dương của (b)) **không tồn tại** (b = −2.38pp).
- **§5 selfcheck `route_selector_selfcheck.py` — 7 nhóm ALL PASS.** Thêm **[7] cross-route scale**:
  gap fin−nonfin P90 mỗi quý → `v3route` **+0.107** (bug REFUTED, test PHẢI thấy) · `v3route2` **−0.064**
  (quá đà, cùng lớp lỗi ngược dấu) · `v3route3` **−0.001** ✅. Spearman trong-route 0.9993/0.9995
  (thứ tự bank-vs-bank không đổi, chỉ phép cắt dịch); 1010 tên phi-tài-chính byte-identical cả 3 arm.
  `basket_compare.py`: vá dòng chẩn đoán "85 names/237 with pb_z" (PANEL daily → lẫn rows-vs-names).

### Verdict + sòng phẳng với premise của user
**NO-GO. Không wire gì.** Kết quả **không** chứng minh "PCF bank = PCF nhà máy"; nó bác một điều hẹp hơn:
**cách hiện thực hoá này** (chấm bank bằng `pb_z` qua `value_score_v2` **trong phép cắt top-30 chéo ngành**)
**không tạo return edge** — mất 2.38pp. Sắc thái: `v3latest` (arm thắng vehicle) **cũng đã** xếp hạng
**TRONG route** ⇒ nguyên tắc "đừng so bank với nhà máy trên cùng thang" **hệ đã làm sẵn ở đó**; thứ gãy
là bước mạnh hơn (**thay 1/PCF bằng pb_z**). Và `v3latest` **cũng đã bị bác ở cấp hệ** ⇒ **không có gì để wire**.
**KHÔNG đảo ngược 2 lệnh HPG/LPB hoãn trong plan 07-14** (quyết định của user; nếu có thì kết quả này càng củng cố không hành động theo v3route).

### Bài học phương pháp (giá trị lâu dài nhất)
1. **Ablation phải neo vào arm LIỀN KỀ, không phải baseline production** — bug này có **trước** bug thang đo và **lớn hơn** (8.55 vs 1.46).
2. **Cấp vehicle custom30V là proxy ĐẢO DẤU cho cấp hệ.**
3. **Verdict tự in của script có thể sai khi thí nghiệm bị confound** — đọc thiết kế, đừng copy dòng kết luận.

### Việc riêng (không thuộc verdict này)
- **Re-pin R3**: vintage hôm nay **27.09%** vs pin **27.84%** = −0.75pp **data-drift, không phải bug** → **chờ Mike/user quyết**, job này KHÔNG tự re-pin.
- **`build_value_panel.py` import `rating_8l.route_of`: KHÔNG LÀM** — `route_of` là **hàm lồng** (`rating_8l.py:443`, closure trên `bank_set`/`power_set`) → cần **refactor production 8L**, sai phạm vi cho job research (guidelines §3). **Đã verify port TƯƠNG ĐƯƠNG hôm nay** (COMMODITY_MAP/SUGAR/CEMENT khớp từng ký tự, cùng lens CSV, cùng thứ tự nhánh) ⇒ **finding không bị nhiễm**; rủi ro trôi tương lai vẫn còn → task refactor riêng nếu muốn.

**Artifacts**: `mike/agents/Taylor/route_aware_selector_framework.md` §10 · `route_exp/`:
`route_v3latest_arm.py` (arm quyết định), `route_fix_compare.py`, `route_abstain_sens.py`, `route_placebo.py`,
`attribution_metrics.csv`, `abstain_sens_metrics.csv`, `placebo_v3route3.csv`, `vehicle_metrics_fix.csv`,
`vehicle_level_*.csv`, `members_*.csv`, `logs/*.log` · `route_selector_selfcheck.py` (7 nhóm ALL PASS).

## 🔬 CƠ CHẾ — vì sao thước đo "sai bản chất" (1/PCF cho bank) THẮNG thước đo "chuẩn hơn" (pb_z) + lời giải cho v3latest IS+1.40/OOS−0.78 (Taylor 2026-07-14, job `Taylor_20260714_132942`)
**NGHIÊN CỨU CƠ CHẾ — KHÔNG có ứng viên wire, KHÔNG chạm production, KHÔNG arm backtest mới.** Trả lời câu hỏi user sau NO-GO `v3route` (job 121717). Doc đầy đủ: `mike/agents/Taylor/route_aware_selector_framework.md` **§11**. Scripts: `route_exp/{mech_bank_pbz,mech_attribution,mech_scale_drift}.py`. Dữ liệu: panel PIT đông băng `data/value_panel_2014.csv` + `members_*.csv` (job 112932).

**TRẢ LỜI:** `1/PCF` **chưa bao giờ làm việc ĐỊNH GIÁ cho ngân hàng — nó làm việc PHÂN BỔ NGÀNH.** CFO ngân hàng = dòng huy động/cho vay (user đúng), nhưng sai **theo MỘT CHIỀU CÓ HỆ THỐNG** → `1/PCF` ngân hàng luôn cao → **bank ngồi percentile 0.711 TOÀN THỊ TRƯỜNG trên trục cfy vs 0.496 của phi-ngân-hàng** (coverage PCF>0: 0.742 vs 0.590). Phép cắt top-30 **CHÉO ngành** biến lệch đó thành **suất nhập rổ** ⇒ `yieldcombo` = **cỗ máy overweight bank đội lốt thước đo định giá**. Bank VN thắng **+1.29pp fwd2M** vs phần còn lại (IS +0.47 / OOS +1.39). ⇒ **thước đo sai đã MUA MỘT VỊ THẾ ĐÚNG; "sửa" phép đo = THANH LÝ vị thế.** Backtest chấm vị thế, không chấm phép đo. Hai mệnh đề cùng đúng, không mâu thuẫn: (1) `pb_z` đúng bản chất bank-vs-bank hơn; (2) thay `1/PCF`→`pb_z` làm hệ tệ (−2.38pp) — vì **leg `1/PCF` bị thay KHÔNG hề đang xếp hạng bank-vs-bank, nó đang giữ tỷ trọng ngành.**

**Bằng chứng A — tiền đề "pb_z dự báo tốt hơn" KHÔNG được dữ liệu ủng hộ** (IC rank cross-section TRONG route BANK, target `profit_2M` T+40, gộp (ticker,quarter)=last, 27 tên/50 quý/TB 19.2 tên/quý):
| lens | IC full | t | hit | IC IS | IC OOS |
|---|---|---|---|---|---|
| `pb_z` (cheap=high) | **+0.065** | **1.17** | 58% | +0.023 | +0.096 |
| `cfy=1/PCF` (thước đo "SAI") | **+0.086** | 1.65 | 49% | +0.140 | +0.033 |
| `ey=1/PE` | **+0.181** | **3.79** | 65% | +0.167 | +0.194 |
⇒ `pb_z` **t=1.17 không phân biệt được với 0**; thước đo "sai" xếp hạng bank **NHỈNH HƠN**; cả hai bị `1/PE` áp đảo — mà **cả 2 arm đều đã có `1/PE`**.
⚠️ **`+0.136` ở `rating_8l.py:649` KHÔNG TRUY VẾT ĐƯỢC** — grep toàn repo: chỉ tồn tại dưới dạng comment (`rating_8l.py:649`, `custom_basket.py:367`), **không artifact/script/dòng registry gốc**. Job 112932 trích nó như "đã validate" — **chưa từng validate ở đâu tìm được**. Đo lại: **+0.065**. → **số không truy vết được, không phải bằng chứng.** (Đề xuất dọn comment = task riêng có skeptic; KHÔNG sửa trong job research.)

**Bằng chứng B — H3 XÁC NHẬN: `pb_z` là cờ ĐUÔI, không phải trục XẾP HẠNG.** `rating_8l.py:646` **tự ghi**: *"pb_z is **LINEAR-DEAD** (golden-cell flag only) + TRAP guard"* / *"RETAIN pb_z (0.35) for its **NON-linear** value the IC can't see"*. `value_score_v2` lại dùng nó qua leg **TUYẾN TÍNH** `0.35·(0.5−pb_z/2)` = **category error**. Bucket trong BANK: `pb_z≤−1` (golden cell) fwd2M **+9.30%** vs `>+1` **+2.06%** — hiệu ứng đuôi THẬT **nhưng chỉ nổ 3.9% bank-quarter** (và **0.0% trong 2017/2018/2021**). Phân phối `pb_z` bank **lệch phải nặng** (median **+0.71**, 30% >+1, chỉ 3.9% <−1) vì **bank VN re-rate LÊN từ nền thấp** → PB gần như luôn TRÊN MA5Y của chính nó ⇒ với bank, `pb_z` **không đo "rẻ"**, nó đo **drift định giá vs quá khứ gần**.

**Bằng chứng C — H6 (mới) XÁC NHẬN: leg TUYỆT ĐỐI trong phép cắt CHÉO = cược thời điểm ngành ẩn.** Mọi leg khác (`ey/cfy/ps`, cả leg `ey` của v2) là **PERCENTILE chuẩn hoá lại mỗi quý**; leg `pb_z` là **TUYỆT ĐỐI**.
| | mean | **sd QUA CÁC QUÝ** | range |
|---|---|---|---|
| leg TUYỆT ĐỐI `(0.5−pb_z/2)` (đang dùng) | 0.343 | **0.235** | 0.000…0.863 |
| leg PERCENTILE của **cùng pb_z** (đối chứng) | 0.573 | **0.083** | 0.519…1.000 |
**38.7% phương sai `pb_z` bank = CÚ DỊCH CHUNG của cả ngành**; mean `pb_z` ngành swing **−0.78…+3.05 = 3.83 z-unit** → leg tuyệt đối dịch cả ngành **1.92 điểm** trong khi **range của leg chỉ 0..1** ⇒ leg bị cú dịch chung lấn át. Hệ quả: PB toàn ngành nhích lên → **MỌI bank cùng bị hạ điểm** → **bị đẩy khỏi top-30 hàng loạt**, không liên quan bank nào hấp dẫn hơn. Percentile miễn nhiễm (median bank luôn ~0.5 → chỉ nói "bank NÀO", không bao giờ nói "BAO NHIÊU bank"). Xác nhận trên rổ thật: Spearman(Δslot do route fix, median `pb_z` ngành) = **−0.153**; 2017Q4–2019Q3 (median +0.9…+2.8) cắt đều −1..−2 slot, 2021Q4 (median +2.33) cắt **−3**. **Và KHÔNG có kỹ năng timing**: Spearman(Δslot bank, bank−nonbank fwd2M quý đó) = **+0.127** (n=47; IS +0.084/OOS +0.145) ≈ 0.

**Bằng chứng D + LỜI GIẢI CHO v3latest IS+1.40/OOS−0.78 (registry L144-154, 2026-06-22).** Bank share THẬT của rổ 30 tên (48 quý, `members_*.csv`):
| arm | bank share FULL | IS 2014-19 | **OOS 2020+** | bank/quý |
|---|---|---|---|---|
| **`yieldcombo` (production)** | **24.1%** | 10.3% | **35.8%** | **7.23** |
| `v3latest` | 15.1% | 7.7% | 21.3% | 4.52 |
| `v3route3` | 13.0% | 4.9% | 19.9% | 3.90 |
Bank vs non-bank fwd2M: FULL **+4.06 vs +2.77 = +1.29pp** | IS **+2.10 vs +1.62 = +0.47pp** | **OOS +4.95 vs +3.56 = +1.39pp**. Ghép lại:
| cửa sổ | Δ bank share (v3latest−yieldcombo) | × (bank−nonbank) | = drag/2M | **≈ drag/năm (×6)** |
|---|---|---|---|---|
| IS 2014-19 | **−2.6pp** | +0.47pp | −0.012pp | **−0.07pp/yr ≈ 0** |
| **OOS 2020+** | **−14.5pp** | +1.39pp | −0.201pp | **−1.21pp/yr** |
⇒ **`v3latest` KHÔNG "hết thiêng" OOS — nó vẫn chọn tên tốt như thường, nhưng nó ĐANG SHORT ngành đã thắng, và OOS ngành đó thắng đậm hơn ×3.** Alpha chọn-tên gần như không đổi giữa 2 cửa sổ; **chi phí underweight bank nhân ba** → dấu lật `+`→`−`. **Không phải "overfit IS" theo nghĩa cổ điển** (fit nhiễu quá khứ) — là một **vị thế ngành ẩn** bị đổi mà không ai khai báo.
*⚠️ Giới hạn (ghi rõ):* ước lượng **equal-weight per-slot ×6**, KHÔNG phải NAV namecap theo ngày; fwd2M chồng lấn nên ×6 là thô. Khớp **CHIỀU + ĐỘ BẤT ĐỐI XỨNG IS/OOS** của số đã pin, **KHÔNG phải tái lập −0.78pp** — dùng làm bằng chứng cơ chế, **đừng quote như số hệ**. *Proxy THẤT BẠI đã ghi lại thay vì giấu:* Brinson equal-weight per-slot (`mech_attribution.py`) cho dR IS **+0.052 = SAI DẤU** vs cấp hệ (−2.56pp) → **không dùng để quy công** (đúng bài học §10.4: proxy equal-weight đảo dấu với đúng họ selector này).

**Phán quyết giả thuyết dispatch:** **H1 XÁC NHẬN** (mạnh hơn dự đoán — không "tình cờ mang tin" mà là **lệch có hệ thống 1 chiều → overweight ngành cơ học**) · **H2 BÁC** (bank `pb_z` thấp nhất mỗi quý fwd2M **+5.08%** vs toàn bank +4.06% = **TỐT HƠN**, không phải bẫy rủi ro; điểm này của finding gốc đứng vững) · **H3 XÁC NHẬN 2 tầng** (linear-dead + số +0.136 không truy vết) · **H4 KHÔNG ủng hộ** (IC `pb_z` theo năm nhảy 2 chiều cả trước/sau 2020 = nhiễu, **không có breakpoint**; cái ĐỔI quanh 2020 là **mức thắng của NGÀNH** +0.47→+1.39pp và **bank share yieldcombo tự chất lên** 10.3%→35.8%) · **H5 BÁC** (vấn đề ĐÚNG ở trục bank) · **H6 mới XÁC NHẬN**.

**⚠️ RỦI RO MỚI VỀ PRODUCTION — cần Mike/user quyết, Taylor KHÔNG tự đề xuất thay đổi:** custom30V production đang mang **vị thế OVERWEIGHT NGÂN HÀNG không ai chủ ý đặt và không ai quản** — **24.1% rổ toàn kỳ, 35.8% OOS 2020+, có quý 15/30 tên** (2025Q2-Q3). Nó **không đến từ quyết định** mà là **tác dụng phụ của lỗi đo lường** (`1/PCF` cho bank) — đúng thứ user chỉ ra. Hai mặt: (a) **đã trả tiền** (+1.29pp/2M, **LOO 13/13 năm dương**, min +0.755 khi bỏ 2017) ⇒ "sửa cho đúng lý thuyết" = phá giá trị thật (đã chứng minh 2 lần: −0.78pp, −2.38pp); (b) **bằng chứng thống kê MỎNG** — spread bank−nonbank theo quý **t=0.80, hit 46.9%** (IS t=0.25/OOS t=0.83) ⇒ **KHÔNG phải alpha đã validate**, là **cú đặt cược ngành dai dẳng sinh ra do tai nạn, đang thắng**. ⇒ **Không arm nào có alpha định giá đã validate ở tầng bank; cuộc so sánh được quyết bởi một cú cược ngành ngoài ý muốn, KHÔNG phải bởi độ chính xác thước đo.** Câu hỏi cho user/Mike: **24-36% rổ đỗ tiền nằm ở ngân hàng — có phải vị thế ta MUỐN giữ có chủ ý không?** CÓ → khai báo tường minh thành rule tỷ trọng ngành kiểm soát được, thay vì để phát sinh như tác dụng phụ của lỗi đã biết. KHÔNG → **cũng đừng "sửa" bằng đổi selector** (đã đo 2 lần, tệ hơn). Đây là câu hỏi **risk-concentration** — hợp lý hỏi thêm Spyros.

**Hướng route-aware duy nhất còn logic (GHI NHẬN, KHÔNG theo đuổi — cần user/Mike quyết mở dự án riêng):** nếu vẫn muốn "chấm bank bằng thước đo của bank" mà **không phá tỷ trọng ngành** → dạng đúng là **percentile TRONG route** (ghim ~0.5, chỉ đổi "bank nào" không đổi "bao nhiêu bank"). **Prior THẤP**: `pb_z` trong bank IC +0.065 (t=1.17) — gần như không có gì để thu hoạch, `1/PE` đã làm hết việc. **Taylor KHÔNG mở.**

---

## `v4final` — thiết kế tổng hợp selector custom30V (bỏ 1/PCF khỏi financial → 1 chỉ tiêu ey → cap 30%) + DY-floor — **KHÔNG WIRE** (2026-07-14, job `Taylor_20260714_140127`)

**Việc:** thiết kế tổng hợp cuối theo 4 ý user sau chuỗi 112932 → 121717 → 132942. Nhánh MỚI trong
`custom_basket.py` (`BASKET_SELECT=eyfin|eyonly`, `BASKET_WT=fincap` + `BASKET_FIN_CAP`), không sửa
nhánh cũ. Harness `pt_v23_audit_2014.py`, `EXP_TAG` mọi arm kể cả baseline (§8), threads=1,
`BQ_LOCAL_CACHE=data/bq_cache`, **self-check 0 VND (BAL+LAG) cả 4 arm**, borrow 0, max gross 1.000.

**⚠️ ĐÍNH CHÍNH QUAN TRỌNG — "bank 24.1% / 35.8% OOS / đỉnh 50%" là ĐẾM TÊN, KHÔNG phải TỶ TRỌNG.**
Đo trên vector tỷ trọng ngày thật của chính custom30V production (`reconcile_finweight.py`):
BANK-only **count-share** full 0.239 / IS 0.102 / OOS 0.354 / đỉnh quý 0.500 → tái lập **chính xác cả
3 con số** đã lưu hành cả ngày. **Weight-share thật gần GẤP ĐÔI: BANK-only 0.444 full / 0.603 OOS;
BANK+INS+SEC 0.474 full / 0.644 OOS / 2026Q2 = 0.827.** ⇒ lời khuyên "cap 30% hợp lý" của risk-auditor
được cho trên nền 24.1% (khi đó 30% = trần rộng, gần như không ràng buộc); trên tỷ trọng thật 47% nó là
can thiệp **cắt ~½ exposure**, ràng buộc 100% ngày từ 2017Q1. **Cần đưa lại số đúng cho risk-auditor/
Spyros trước khi coi "30%" là đã có tư vấn.**

**Chuỗi ablation NEO LIỀN KỀ** (mỗi arm khác arm ngay trước ĐÚNG 1 trục — không so end-state với baseline gộp):

| arm | thay đổi vs arm trước | FULL | IS | OOS | Sharpe | MaxDD | Calmar |
|---|---|---|---|---|---|---|---|
| **A0** `yieldcombo`+namecap (= LIVE) | — | 27.09 | 23.37 | 30.58 | 1.81 | −18.3 | 1.48 |
| **A1** `eyfin` | financial bỏ chân 1/PCF (2×ey giữ range [0,2]) | 27.17 | 23.16 | 30.95 | 1.82 | −18.1 | 1.50 |
| **A2** `eyonly` | mọi route chỉ `rank_pct(1/PE)` pool-wide | 27.04 | 23.00 | 30.85 | 1.81 | −17.6 | 1.54 |
| **A3** `eyonly`+`fincap0.30` | cap BANK+INS+SEC 30% | **26.40** | 22.45 | 30.12 | **1.75** | −17.6 | 1.50 |

- **A1−A0 = +0.08pp FULL (IS −0.21 / OOS +0.37)** — trái dấu IS/OOS, biên độ 0.1-0.4pp/12.5y ⇒ **nhiễu**.
- **A2−A0 (bước 1+2) = −0.05pp FULL / −0.37 IS / +0.27 OOS**; DD −18.3→−17.6; Calmar 1.48→1.54 ⇒
  **return-neutral, rủi ro nhích tốt nhẹ (1 đường NAV)**. **KHÔNG có bằng chứng alpha.**
- **A3−A2 (cap 30%) = −0.64pp FULL / −0.55 IS / −0.73 OOS, Sharpe −0.06, DD ĐỨNG YÊN −17.6.**

**Cap 30% = NO-GO (test lại từ đầu trên pool ĐÃ SẠCH bias PCF, đúng yêu cầu dispatch — không suy diễn
từ sector-cap NO-GO sáng nay).** Cắt exposure tài chính 47%→26% mà **MaxDD không nhúc nhích** ⇒ tập
trung tài chính **không phải nguồn drawdown** của hệ 2014-2026; cap chỉ đổi tên cầm, không đổi rủi ro
đường giá. **Giới hạn phải nói rõ:** kết luận này chỉ phủ mẫu 12.5 năm, **không** bác rủi ro đuôi/kịch
bản (sốc hệ thống ngân hàng VN chưa từng có trong mẫu); điểm risk-auditor nêu về **độ trễ cam kết CRISIS
của DT5G (enC=25 phiên)** vẫn đứng và backtest **không trả lời được**. Muốn cap → cap vì quản trị rủi ro
đuôi có tuyên bố rõ, chấp nhận trả **0.64pp/năm**, KHÔNG phải vì backtest cho thấy an toàn hơn (số nói ngược).

**Ý 4 — DY làm NGƯỠNG CHẶN GIÁ, không phải return-predictor: CLAIM CỦA USER ĐƯỢC ỦNG HỘ (6M).**
`dy_floor_test.py`: 2,878 obs / 262 mã / 48 ngày q2m5 2014-2026; DY = `Dividend_Min3Y`/`Price` (PIT
as-of `Release_Date`); downside = `min(Close)/Close₀−1` trên Close **điều chỉnh** (cổ tức đã nằm trong
đường giá ⇒ không ăn gian được). Gate: (a) downside nông hơn có ý nghĩa **VÀ** (b) return KHÔNG hơn.

| cut | h | d_maxloss (HIGH−LOW) | t | hit/ngày | d_return | t | verdict |
|---|---|---|---|---|---|---|---|
| route×date | 6M | +2.07pp | 2.75 | 77% | +0.48pp | 0.31 | **FLOOR** |
| route×date×**ey-tertile** (khử confound rẻ) | 6M | **+2.34pp** | 2.37 | 68% | +0.35pp | 0.17 | **FLOOR** |
| marginal cohort (ey rank 20-45) | 6M | +2.40pp | 2.37 | 68% | +2.95pp | 1.39 | **FLOOR** |
| (mọi cut) | 3M | +0.80…+1.53pp | 1.40-1.94 | 58-67% | — | — | **không ủng hộ** |

Sống sót **double-sort trong ey-tertile** ⇒ không phải hiệu ứng "rẻ" mà selector đã chấm. **Giới hạn
trung thực:** t lạc quan (cửa sổ 6M chồng lấn + tên tương quan) — số đáng tin hơn là hit-rate theo ngày
68-77% trên 44-48 ngày (p≈0.01); cohort biên có d_return +2.95pp (t=1.39) **không có ý nghĩa nhưng
không nhỏ** — nếu N lớn hơn làm nó significant thì DY tụt về return-predictor và thuộc trục xếp hạng,
không phải rule chặn; DY>0 chỉ 70.4% obs ⇒ rule phải fail-open. **Đề xuất tích hợp (pre-registered,
CHƯA CHẠY): tie-break CHỈ trong dải biên ey rank ~20-45, thiếu DY = no-op** — là arm A4 riêng, cần
selfcheck + N-ledger + skeptic. **Job này KHÔNG chạy A4.**

**Selfcheck `v4final_selector_selfcheck.py` 12/12 PASS** (đo trên vector tỷ trọng thật, không tin code):
fincap@0.30 **max 0.3000 / mean 0.2995 / 1090 ngày / 0 vượt / 0 infeasible**, Σw=1 (err 4.4e-16); full
panel 0.0% ngày >30%. `eyonly` không đọc PCF (đảo toàn bộ PCF → 0 tên đổi); `eyfin` không đọc PCF cho
financial (255 pick, 0 khác) + **negative control**: cùng phép phá CÓ làm `yieldcombo` đổi 17/18 rebal;
OFF-path byte-identical vs `git show HEAD:custom_basket.py`.
**BUG THẬT bắt được nhờ đo:** `weight_scheme=sectorcap` **có sẵn KHÔNG giữ được cap** (`_cap_names`
chạy SAU `_cap_sector`, water-fill phần dư vào mọi tên chưa chạm trần **kể cả financial**) → cap danh
nghĩa 0.30 thực giao **mean 0.427 / max 0.542, vi phạm 1090/1090 ngày**. ⇒ dùng `_cap_group_jointly`
(ngân sách nhóm trước, name-cap water-fill TRONG nhóm) thay vì tái dùng `sectorcap` như dispatch gợi ý;
nếu tái dùng, A3 đã đo nhầm cap 0.43 rồi dán nhãn 0.30.

**Rổ @ rebal 2026-05-05** (`basket_20260505.md`): A0 (LIVE) financial **18/30**; A1 17/30 (giữ 29/30,
IN `HPG` / OUT `MBS`); A2 & A3 **cùng 16/30** (giữ 27/30, IN `HPG`,`PNJ`,`SAB` / OUT `MBS`,`VCB`,`VGC`).
A3 chọn **cùng 30 tên như A2** — cap là rule tỷ trọng, không đổi thành phần: thành phần đổi rất ít
(27/30) trong khi tỷ trọng đổi rất lớn (47%→26%). `HPG IN` trùng hướng plan 07-14/07-15 (bán HPG)
**nhưng KHÔNG phải căn cứ đảo lệnh** (chưa skeptic, delta trong nhiễu, không đề xuất wire).

**VERDICT: KHÔNG WIRE GÌ, production 0 chạm, không đảo lệnh plan.**
- Bước 1+2 (`eyonly`) = ứng viên hợp lệ **về NGUYÊN LÝ** (bỏ thước đo sai bản chất cho bank; 2→1 chỉ
  tiêu; triệt tiêu lớp lỗi thang-đo cross-route đã giết `v3route`) với bằng chứng **"không tốn gì"**
  + rủi ro nhích tốt. **KHÔNG có bằng chứng alpha** — wire (nếu có) phải vì tính đúng đắn mô hình,
  không vì kỳ vọng lãi hơn. **Bắt buộc quant-skeptic.**
- Bước 3 (cap 30%) = **NO-GO**. Ý 4 (DY floor) = **ỦNG HỘ 6M**, chờ quyết mở arm A4.

**Baseline note:** A0 = **27.09** khớp vintage hôm nay (registry mục `Taylor_20260714_121717` dòng
"vintage hôm nay 27.09% vs pin 27.84% = data-drift, không phải bug") ⇒ control tái lập sạch, delta
neo hợp lệ. **Re-pin R3 vẫn TREO** — job này không tự re-pin.

**Artifacts** (`mike/agents/Taylor/v4final_exp/`): `run_arms.sh`, `dy_floor_test.py`,
`basket_picture.py`, `reconcile_finweight.py`, `logs/*`, `dy_floor_{panel,results}.csv`,
`fin_weight_{by_quarter,summary}.csv`, `finweight_definitions.csv`, `basket_20260505.md`.
Code: `custom_basket.py` (nhánh mới `eyfin`/`eyonly`/`fincap`), `v4final_lib.py`,
`v4final_selector_selfcheck.py`. Chi tiết đầy đủ: `mike/agents/Taylor/route_aware_selector_framework.md` §12.

---

## `v4final` A4 (DY tie-break) + quét cap theo ĐỈNH — **NO-GO CẢ HAI** (2026-07-14, job `Taylor_20260714_152605`)

Nối tiếp job `Taylor_20260714_140127` (§12). Hai câu hỏi ĐỘC LẬP, mỗi arm lệch khỏi neo **A2**
(`eyonly`) đúng 1 trục. Cùng vintage/config/session: `NAV_TOTAL_B=50 ETF_LIQ=custompitg
PARK_STATES=3:0.7 AUDIT_END=2026-06-19`, threads=1, `$DNA_PYEXE`. **A2 chạy LẠI trong chính phiên
này làm neo** (số job 140127 là khác phiên → không phải neo hợp lệ). `EXP_TAG` mọi arm ⇒ §8 an toàn
(output `..._exp_v4f_*_exp_sel*.csv`, không đụng tên canonical). **self-check 0 VND (BAL+LAG) cả 6 arm.**

| arm | cap | FULL | IS | OOS | Sharpe | MaxDD | Calmar | DD_IS | vs A2 |
|---|---|---|---|---|---|---|---|---|---|
| **A2** `eyonly` (neo, rerun) | — | 27.04 | 23.00 | 30.85 | 1.80 | −17.6 | 1.54 | −15.3 | — |
| **A4** `eyonly`+DY 20:45 | — | **27.04** | 23.00 | 30.84 | 1.82 | **−18.6** | **1.45** | −15.2 | **−0.00** |
| A3 (job 140127) | 0.30 | 26.40 | 22.45 | 30.12 | 1.75 | −17.6 | 1.50 | — | −0.64 |
| **C45** | 0.45 | 26.20 | 22.63 | 29.54 | 1.75 | −17.5 | 1.49 | −16.0 | **−0.84** |
| **C50** | 0.50 | 26.30 | 22.66 | 29.71 | 1.75 | −17.6 | 1.50 | −16.1 | −0.74 |
| **C55** | 0.55 | 26.72 | 22.84 | 30.37 | 1.78 | −17.6 | 1.52 | −16.1 | −0.32 |
| **C60** | 0.60 | 26.81 | 22.90 | 30.48 | 1.79 | −17.6 | 1.53 | −16.1 | −0.23 |

**Việc 1 — A4 (DY tie-break dải biên ey 20-45) = NO-GO.** Cơ chế đã kiểm chứng TRƯỚC khi đo
(`a4_dy_selfcheck.py` **17/17 PASS**): band-only (rank 1-19 bit-identical vs A2 trên 48 rebal),
**fail-open đúng (140/140 tên không DY>0 giữ NGUYÊN rank)**, permutation-not-recut, OFF-path tái lập
A2 chính xác, negative control **48/48 rebal ĐỔI thành phần** ⇒ luật không trơ. DY>0 coverage 66.0%
(950/1440 name-rebal), khớp 70.4% §12.4. Kết quả: **FULL −0.00pp / IS ±0.00 / OOS −0.01** trong khi
48/48 rebal đổi tên ⇒ **chữ ký reshuffle noise thuần tuý**. Và nó **XẤU ĐI ĐÚNG METRIC nó được mua để
cải thiện**: MaxDD −17.6 → **−18.6** (toàn bộ ở OOS), Calmar 1.54 → 1.45.
⇒ **§12.4 (DY-floor cấp TÊN, +2.34pp t=2.37 hit 68%) GIỮ NGUYÊN HIỆU LỰC.** Cái bị bác là **giả định
ngầm rằng sàn cấp TÊN cộng dồn thành sàn cấp DANH MỤC** — nó không (rổ 30 tên, name_cap 0.10, rebal
quý ⇒ DD bị **beta thị trường** chi phối). **Cùng cơ chế §12.3** đã tìm ra cho tập trung ngành (cắt
financial 47%→26% mà DD không nhúc nhích): 2 job độc lập, 2 giả thuyết khác hẳn, **cùng 1 kết luận
cấu trúc — DD không đến từ thứ nằm trong selector**. A4 đã là biến thể **bảo thủ nhất có thể**
(tie-break / dải biên / fail-open / không cộng điểm) ⇒ hết đường tích hợp DY vào selector.

**Việc 2 — cap theo ĐỈNH = NO-GO mọi mức 0.45-0.60.** ⚠️ **ĐÍNH CHÍNH THIẾT KẾ:** "cap chỉ kích hoạt
khi vượt X" và "cap phẳng tại X" là **MỘT** — cap tại X theo định nghĩa không làm gì khi tỷ trọng đã
dưới X (A3 cũng chưa từng "áp mọi ngày"). Khác biệt duy nhất vs A3 là **MỨC**, không phải cơ chế ⇒
không code mới, chỉ quét `BASKET_FIN_CAP`. Trả lời 3 câu risk-auditor (đo trên vector tỷ trọng THẬT,
`cap_peak_check.py`, tái dẫn xuất độc lập qua `v4final_lib`):
- **(a) Chặn được đỉnh? CÓ về cơ học** — đỉnh uncapped nền A2 = **0.867 ngày / 0.774 quý (2026Q2)**;
  mọi mức giữ đúng trần (sai số 0). **NHƯNG không mức nào "chỉ chạm đỉnh"**: uncapped mean **0.441**,
  **median quý 0.466**, p95 0.696 ⇒ cap RÀNG BUỘC 0.45→**53.6%** ngày (26/48 quý) · 0.50→49.0% ·
  0.55→46.4% · **0.60→34.7% ngày (19/48 quý = 40% mẫu)**. Phân bố nằm NGAY TRONG dải 45-60% được đề
  xuất làm trần ⇒ **không phải rule đuôi, là ràng buộc thường ngày trên ~1/2 mẫu**. Muốn chạm CHỈ đỉnh
  2026Q2 phải đặt trần ~0.75-0.80 (gần như không bao giờ ràng buộc ⇒ gần như vô nghĩa). **Điểm thiết kế
  risk-auditor mô tả — "chặn đỉnh mà hầu như không đụng phần còn lại" — KHÔNG TỒN TẠI trong phân bố này.**
- **(b) Chi phí 0.23-0.84pp/năm, KHÔNG ĐƠN ĐIỆU**: cap **0.45 đắt hơn (−0.84) cả cap 0.30 (−0.64)** dù
  LỎNG HƠN hẳn ⇒ không phải đánh đổi risk-return, là **nhiễu đường đi**. **Đừng đọc bảng như đường cong
  chi phí rồi chọn điểm tối ưu** — thứ tự giữa các mức không có ý nghĩa thống kê (đúng thứ Rule 5 chặn).
- **(c) MaxDD ĐỨNG YÊN mọi mức** (−17.5/−17.6 vs A2 −17.6) **và DD_IS XẤU ĐI −15.3 → −16.0/−16.1 ở MỌI
  mức**. Bảo hiểm làm TĂNG chính tổn thất nó được mua để chặn ⇒ không phải bảo hiểm đắt, là phí không
  mua gì. §12.3 giữ nguyên và **mạnh hơn**: đúng trên **toàn dải 0.30-0.60**, không riêng mức 0.30.

**Khuyến nghị risk-auditor/Spyros — điểm "hiệu quả nhất" KHÔNG tồn tại theo số đo.** Luận điểm còn
đứng vững (backtest không nói được về sốc đuôi chưa từng xảy ra; **độ trễ cam kết CRISIS của DT5G
enC=25 phiên** là khoảng trống thật) **không** tạo ra điểm cap tốt trong dữ liệu. Nếu user vẫn muốn
mua bảo hiểm đuôi theo tuyên bố quản trị → **cap 0.60 rẻ nhất (−0.23pp, trong nhiễu)**, bound đỉnh
86.7%→60% — nhưng mua **bằng khẩu vị rủi ro, KHÔNG bằng bằng chứng**: (i) ràng buộc 40% mẫu chứ không
"chỉ đỉnh"; (ii) không cải thiện DD ở bất kỳ đâu + làm DD_IS xấu ~0.8pp; (iii) **đừng tinh chỉnh mức**
(sẽ fit nhiễu). **Không được mua vì tin backtest cho thấy an toàn hơn — số đo nói NGƯỢC ở cả 5 mức.**

⚠️ **ĐÍNH CHÍNH §12.1 (quan trọng, dễ đọc nhầm):** đỉnh 2026Q2 **82.7% là trên nền A0**; trên nền **A2
là 77.4% quý / 86.7% ngày** ⇒ **`eyonly` KHÔNG làm giảm tập trung tài chính**. Đừng đọc §12 rồi tưởng
bước 1+2 đã xử lý xong việc này.

**Lỗi phụ (đo mới thấy, KHÔNG trọng yếu):** `wsum_err` 0.0096 trên MỌI mức cap (uncapped chính xác
1e-16) ⇒ điều tra (`wsum_leak_diag.py`): **2/2965 ngày (2015-11-03/04)**, đúng ngày rổ chỉ có **1 tên
tài chính** — `_cap_group_jointly` rescale name-cap theo ngân sách nhóm (0.10/0.30=0.333) rồi áp cho
nhóm 1 tên buộc sum=1 ⇒ infeasible ⇒ Σw=0.990 (phần thiếu về tiền mặt ảo). ~1% NAV trong 2 phiên/12.5
năm ⇒ không đổi kết luận nào (và **không** đủ giải thích tính không đơn điệu ở (b) — đó là nhiễu thật).
`fincap` là code **audit-only**; **nếu sau này wire `fincap` vào production thì PHẢI vá trước**
(`gcap_eff` phải floor theo cả năng lực nhóm IN, không chỉ nhóm OUT).

**N-ledger (Rule 5):** họ `v4final` tới hết job này = **9 cấu hình** (A0 `yieldcombo` · A1 `eyfin` ·
A2 `eyonly` · A3 cap0.30 · A4 DY20:45 · C45/C50/C55/C60). Cải thiện tốt nhất toàn họ vs production A0
= **A2 −0.05pp FULL** (= không có cải thiện). **Không tính DSR/PBO** — không phải bỏ qua Rule 5, mà vì
**không có ứng viên nào để wire**; với N=9 và biên độ tốt nhất ≈0.00pp, không gì sống sót nổi bất kỳ
hiệu chỉnh multiple-testing nào.

**VERDICT: KHÔNG WIRE GÌ. Production 0 chạm. Không đảo lệnh plan 07-14/07-15.** Không route
quant-skeptic: skeptic dùng để **thử bác một kết quả SẠCH trước khi wire** — ở đây cả 2 arm **TỰ BÁC**,
không có gì để bảo vệ. (Nếu Mike/user vẫn muốn soi, thứ đáng soi nhất là khẳng định **cơ chế**: "hiệu
ứng cấp TÊN không cộng dồn thành hiệu ứng cấp DANH MỤC" — nó bác một giả thuyết của user.)
Defaults xác minh OFF: `BASKET_DY_TIEBREAK=""` · `BASKET_SECCAP_MODE=""` ⇒ OFF-path byte-identical.

**Treo (giữ nguyên từ §12.7, job này không đụng):** (a) chuyển bảng §14.2 (số tỷ trọng ĐÚNG) tới
risk-auditor/Spyros; (b) **re-pin R3** (vintage hôm nay 27.09 vs pin 27.84 — treo từ §10.9); (c)
sửa/chú thích §11.7 theo đính chính §12.1.

**Artifacts** (`mike/agents/Taylor/v4final_exp/`): `run_arms_a4.sh` (viec1|viec2), `a4_dy_selfcheck.py`,
`cap_peak_check.py`, `wsum_leak_diag.py` · `logs/v4f_{A2_eyonly_rerun,A4_dy2045,C45,C50,C55,C60}*.log`,
`logs/{a4_selfcheck,cap_peak_check,wsum_leak_diag}.log` · `cap_peak_{summary,by_quarter}.csv`.
Code: `custom_basket.py` (`BASKET_DY_TIEBREAK`, nhánh mới; nhánh cũ không đụng).
Chi tiết đầy đủ: `mike/agents/Taylor/route_aware_selector_framework.md` §14 (roadmap dài hạn: §13).

### CAPIT dividend gate (`CAPIT_DIV_GATE`) — NO-GO cả 2 arm (Taylor 2026-07-14, job `Taylor_20260714_173435`)
- **Đề xuất user:** thêm tiêu chí "cổ tức ổn định 3 năm" (`Dividend_Min3Y`) vào universe golden của CAPIT.
- **Lệnh** (self-check **0 VND** cả 3 arm; `AUDIT_END=2026-06-19`; `BQ_CACHE_THREADS=1`):
  ```bash
  NAV_TOTAL_B=50 ETF_LIQ=custompitg BASKET_WT=namecap BASKET_SELECT=yieldcombo PARK_STATES="3:0.7" \
  AUDIT_END=2026-06-19 BQ_CACHE_THREADS=1 AUDIT_EXP_TAG=capdiv_a0 \
    $DNA_PYEXE pt_v23_audit_2014.py v23a none postbull 0 edge        # A0 (gate off)
  # A1: + CAPIT_DIV_GATE=pos   AUDIT_EXP_TAG=capdiv_a1
  # A2: + CAPIT_DIV_GATE=tilt  AUDIT_EXP_TAG=capdiv_a2
  ```
- **CSV:** `data/v23_golive_audit_2014_now_matpostbull_shrink0_edge{,_capdivpos3,_capdivtilt3}_etfliqcustompitg_wtnamecap_exp_capdiv_a{0,1,2}.csv`

| Arm | FULL | Δ vs A0 | IS 2014-19 | OOS 2020-26 | Sharpe | MaxDD | Calmar |
|---|---|---|---|---|---|---|---|
| **A0** golden (gate off) | 26.88% | — | 23.09% | 30.44% | 1.80 | −17.9 | 1.50 |
| **A1** `pos` (Dividend_Min3Y>0) | 26.56% | **−0.32pp** | 23.09% (**+0.00**) | 29.80% (−0.64) | 1.79 | **−17.9 (y hệt)** | 1.49 |
| **A2** `tilt` (dy3 ≥ trung vị rổ) | 26.31% | **−0.57pp** | 22.88% (−0.21) | 29.51% (−0.93) | 1.79 | −17.6 | 1.49 |

- **VERDICT: NO-GO. Không wire. Production `CAPIT_DIV_GATE=off` byte-identical.**
- **Cấp tên tín hiệu CÓ THẬT** (khác claim custom30V sáng nay đã chết sau sửa overlap): dy3 cao → DD
  nông hơn **+2.15pp/3M** (block-bootstrap 8 episode độc lập, **p=0.002**, 7/8; khử confound pb_z:
  +2.84pp t=3.24), return không xấu đi. **Nhưng KHÔNG thu hoạch được.**
- ⚠️ **Δ vs A0 KHÔNG phải ước lượng chi phí đáng tin — verdict KHÔNG đứng trên các số này.** Gate
  `pos` **không cắt gì trong toàn bộ IS** ⇒ **A1 IS = A0 IS chính xác (23.09%)**; toàn bộ −0.32pp =
  hệ quả của **4 lần bỏ tên ở đúng 2 sự kiện OOS** (2020-07-27 bỏ DPG/KSB/MWG, 2024-08-05 bỏ TLG) =
  nhiễu path-dependent 1-2 sự kiện, KHÔNG phải bằng chứng gate có hại hệ thống. NO-GO đứng trên **lý
  do cấu trúc** (dưới). Bằng chứng có ý nghĩa hơn là **A2**: khi gate THẬT SỰ bấm (9/18 sự kiện,
  thường 6→3/8→4) nó **ép tập trung** rổ vốn đã nhỏ → xấu đi đều ở mọi cửa sổ.
- **MaxDD KHÔNG cải thiện (A1 −17.9 y hệt A0)** — đúng metric mà tiêu chí dividend được đề xuất để
  cải thiện. Tín hiệu DD cấp tên KHÔNG chuyển thành DD cấp hệ; cùng kết cục custom30V A4 sáng nay
  nhưng **qua cơ chế khác** (custom30V: beta thị trường át; CAPIT: gate gần như không bao giờ bấm).
- **N thật = 8 episode** (18 sự kiện gom block <180d vì cửa sổ forward chồng lấn), KHÔNG phải 18 sự
  kiện / 84 name-event. p=0.002 chủ yếu do **nhất quán dấu 7/8**, không phải hiệu ứng đo chính xác.
- **Lý do cấu trúc:** golden **không có độ dư lựa chọn** — pool 2–22 tên, rổ chọn 2–8, `nsmallest(15)`
  **chưa bao giờ ràng buộc** ⇒ dividend chỉ CẮT được, không CHỌN được. Thêm nữa **79/84 name-event
  (94%) đã trả cổ tức >0 liên tục 3 năm** (quality-gate ROE_Min5Y≥0.12 ∧ ROIC5Y≥0.10 ∧ FSCORE≥6 đã
  hàm ý) ⇒ gate cứng = **NO-OP** (chỉ loại 5/84). Coverage `Dividend_Min3Y` = **84/84, không null**
  ở mọi giai đoạn kể cả 2014-16 (không có vấn đề độ phủ).
- ⚠️ **A0 26.88% ≠ R3 pinned 27.84%**: A0 chạy fallback **real-BQ** (local cache FAIL verification
  2026-07-14, `ticker` sync timeout) + data-drift AUDIT_END. Ablation anchor A0-relative nên **kết
  luận không phụ thuộc mức tuyệt đối**; KHÔNG dùng 26.88% để re-pin R3.
- **Hạ tầng mới `AUDIT_EXP_TAG`** (coding_guidelines §8): arm A0 có config TRÙNG R3 pinned ⇒ tự resolve
  về đúng tên file canonical và **sẽ ghi đè CSV pinned** (đúng lỗi 2026-07-06). Tag ép arm thí nghiệm
  sang path `_exp_*`; rỗng = production. Chi tiết: `capit_dividend_gate_framework.md`.

---

## `eyrisk` — risk-adjusted earnings yield (vùng giữa sector-neutral ↔ raw 1/PE) — **NO-GO CẢ 2 SCOPE** (2026-07-15, job `Taylor_20260715_025346`)

**Câu hỏi user (qua Mike):** ey (1/PE) xếp hạng cross-sectional thô thiên lệch ngân hàng (PE thấp CƠ CẤU
vì rủi ro nợ xấu tương lai chưa nằm trong E) — có "thang đo công bằng hơn mà vẫn hiệu quả" không?

**(a) Hiện trạng sector-neutral — XÁC NHẬN ĐỌC THẲNG CODE (không suy từ text cũ):**
- `rating_8l.py` (8L SCREENER/diagnostic): value axis rank **WITHIN route** (sector-neutral) — v2
  L617-620 `groupby("route")` + v3 route-specific weights. Đây là tầng PHÂN LOẠI chất lượng/hiển thị.
- `custom_basket.py` custom30V production (`yieldcombo`, L785+): rank **POOL-WIDE THÔ**
  `rank(1/PE)+rank(1/PCF)`, KHÔNG có groupby route nào. Sector-neutrality chỉ chạm production qua
  gate nhị phân `gate_rating<=3` (8L rating sector-aware), KHÔNG qua điểm xếp hạng.
- Composite v2 (full sector-neutral) làm ENTRY SELECTOR = REFUTED 2026-07-01 (−7..−15pp, dòng ~1040).

**(b) 3 ứng viên dispatch → 2 đã đóng bằng chuỗi 07-14, 1 arm mới chạy hôm nay:**
- **Ứng viên 2 (blend within-route)**: chuỗi `v3route`→`v3route3` (jobs 112932/121717) đã đo endpoint
  sạch: fix within-route cho financials = **−2.38pp** (âm cả IS lẫn OOS). Full neutral = −7..−15pp.
  Mọi blend tuyến tính giữa 2 đầu (raw ↔ neutral) nội suy giữa 0 và −2.38pp ⇒ không mở arm mới.
- **Ứng viên 3 (cap sector)**: `fincap` 0.30 (A3) + sweep 0.45-0.60 (job 152605) = NO-GO toàn dải,
  chi phí 0.23-0.84pp/năm, **MaxDD đứng yên, DD_IS xấu đi** ⇒ đã đóng, không chạy lại. (Nhắc user:
  `trading_rules.json` "sector_cap: DELIBERATELY NONE" — user 2026-06-22, lý do performance; lần này
  lý do "công bằng đo lường" KHÁC về động cơ nhưng số đo trả lời Y HỆT: cap không mua được gì.)
- **Ứng viên 1 (risk-adjusted ey liên tục) = ARM MỚI DUY NHẤT** — `BASKET_SELECT=eyrisk`:
  `ey_adj = (1/PE) × clip(0.5 + 5·ROE_Min5Y, 0.5, 1.0)` (ROE_Min5Y PIT từ value_panel, thiếu → 1.0
  fail-open; knobs (0.5, 0.10) CỐ ĐỊNH pre-registered, KHÔNG sweep). Biến gate nhị phân ROE_Min
  thành discount liên tục vào chính ey — "rẻ vì rủi ro chưa lộ" bị trừ điểm, KHÔNG neutral hoá sector.
  Scope `all` (mọi tên) và `fin` (chỉ BANK/INS/SEC — đúng luận đề NPL). **N=2 arm khai báo trước.**

**Selfcheck `eyrisk_selector_selfcheck.py` 12/12 PASS**: OFF-path byte-identical vs `git show HEAD`
(eyonly + yieldcombo), fail-open identity (panel ROE all-NaN → trùng eyonly 100%), wiring thật
(penalty đổi thành phần 16/18 rebal cửa sổ 2022-26), negative control non-uniform, scope fin không
đọc floor của non-fin, unit multiplier. Kỹ thuật doctored-panel qua module exec với `__file__` trỏ
tmpdir (không monkeypatch nguồn thật).

**Harness `pt_v23_audit_2014.py` v23a, NAV 50B, threads=1, AUDIT_END=2026-06-19, EXP_TAG mọi arm
(§8-safe), self-check 0 VND (BAL+LAG) cả 3 arm.** ⚠️ Vintage: BQ local cache UNVERIFIED sáng nay
(hệ quả sự cố ticker_financial 07-14) → cả 3 arm fallback real BQ — cùng nguồn, delta hợp lệ;
anchor rerun cùng phiên (A2 27.03 vs 27.04 hôm qua = trùng khớp).

| arm | FULL | IS 14-19 | OOS 20+ | Sharpe | MaxDD | Calmar | vs A2 |
|---|---|---|---|---|---|---|---|
| **A2** `eyonly` (neo, rerun) | 27.03 | 22.38 | 31.49 | 1.82 | −17.1 | 1.58 | — |
| **R1** `eyrisk` all | 26.75 | 22.91 | 30.42 | 1.79 | **−17.8** | 1.50 | **−0.28** |
| **R2** `eyrisk` fin | 26.64 | 21.90 | 31.19 | 1.80 | −17.0 | 1.56 | **−0.39** |

- **R1 (penalty toàn pool): NO-GO** — thua mọi metric; IS/OOS trái dấu (+0.53/−1.07) = nhiễu về
  return nhưng DD/Sharpe/Calmar đồng loạt XẤU đi. Penalty đẩy tên rẻ-thật ra khỏi rổ.
- **R2 (penalty chỉ financial — đúng luận đề user): NO-GO** — **−0.39pp FULL, âm CẢ IS (−0.48) lẫn
  OOS (−0.30)**, còn MaxDD −17.0 vs −17.1 = KHÔNG mua được giảm rủi ro nào. Trả return thật, nhận về 0.
- **Cùng kết luận cấu trúc lần thứ 3 liên tiếp** (fincap 12.3, A4 DY 152605, nay eyrisk): **DD của hệ
  KHÔNG đến từ thứ nằm trong selector** (beta thị trường + regime gate chi phối); mọi "bảo hiểm" cài
  vào selector đều trả phí return mà không dịch chuyển DD.

**(c) TẠI SAO raw cross-sectional 1/PE "không công bằng" lại đúng thực nghiệm — nói thẳng:** trực giác
công bằng và hiệu quả thực nghiệm MÂU THUẪN thật ở đây, và dữ liệu đứng về phía "không công bằng".
Low-PE-sector tilt (nghiêng vào bank khi bank rẻ) chính là NGUỒN return của selector (đã đo 3 lần độc
lập: neutral-hoá mất 7-15pp, route-fix mất 2.38pp, risk-discount mất 0.3-0.4pp). Trong mẫu 12.5 năm
VN, "rủi ro nợ xấu chưa lộ" của bank KHÔNG vật chất hoá thành drawdown danh mục (mọi cách cắt/phạt
bank đều không cải thiện MaxDD dù chỉ 0.1pp) — trong khi cái giá của việc "sửa cho công bằng" là chắc
chắn và trả ngay. Rủi ro thật còn lại là **rủi ro đuôi ngoài mẫu** (khủng hoảng hệ thống ngân hàng VN
chưa từng có trong mẫu + độ trễ CRISIS enC=25 của DT5G) — backtest KHÔNG trả lời được; nếu muốn phòng
nó thì đó là quyết định quản trị có tuyên bố rõ (trả ~0.23pp/năm cap 0.60 là rẻ nhất), KHÔNG phải kết
luận thực nghiệm. Layer đúng cho "công bằng đo lường" là tầng GATE/SCREENER (8L đã sector-aware) —
không phải tầng RANK.

**VERDICT: KHÔNG WIRE GÌ. Production 0 chạm (`eyrisk` = audit-only mode, default OFF, OFF-path
byte-identical đã chứng minh). Không route quant-skeptic — cả 2 arm TỰ BÁC.** Không còn arm hợp lý
nào chưa thử trong "vùng giữa": neutral-hoá (thua), blend (nội suy giữa 2 điểm thua), cap (thua),
risk-discount liên tục pool-wide lẫn fin-only (thua). Câu hỏi này ĐÓNG trừ khi có instrument rủi ro
nợ xấu MỚI (vd NPL ratio thật per-bank, không phải proxy ROE_Min).

**Artifacts** (`mike/agents/Taylor/eyrisk_exp/`): `run_arms.sh`, `logs/{selfcheck,driver,eyr_*}.log`.
Code: `custom_basket.py` (nhánh `eyrisk` + `roemin_asof`/`eyrisk_mult`), `eyrisk_selector_selfcheck.py`.
CSV: `data/v23_golive_audit_2014_now..._exp_eyr_{A2_anchor,R1_all,R2_fin}_exp_sel*.csv`.

---

## Pha 5 — DCF-as-gate PLACEBO-PE (value-proxy) test → **NO-GO DỨT ĐIỂM** (Taylor, 2026-07-15, job `Taylor_20260715_041608`)

**Mục đích**: killer objection #2 từ Pha 4 (mục (3) entry trên): DCF-exclude có khác gì rule đơn giản
"loại n_d tên PE CAO NHẤT" không? Nếu ≈ nhau → DCF chỉ là 1/PE núp bóng, không thêm gì so với yieldcombo.

**Control**: `BASKET_DCF_MODE=placebo_pe` (custom_basket.py, default OFF). Mỗi ngày rebal d loại ĐÚNG
n_d tên (đo từ cùng `dcf_at` như exclude_rich — cùng pool/bước/fail-safe/NaN-pass-through) nhưng chọn
n_d tên có PE cao nhất (1/PE thấp nhất từ chính `pe_piv` selector dùng). Deterministic, không seed.
Droplog ghi kèm `dcf_drops` vs `pe_drops` từng ngày để đo victim overlap.

**Audit**: self-check 0 VND (BAL+LAG, cả 3 run mới); count-match EXACT 48/48 ngày, 737/737 tên;
diff code 100% nằm trong nhánh `if DCF_MODE` (OFF-path không đụng — mọi counter chẩn đoán ctrl y hệt).

**⚠️ SỰ CỐ VINTAGE phát hiện giữa chừng (quan trọng hơn cả test):** sync bq_cache 23:45 đêm 07-14
(giữa Pha 4 và Pha 5) đổi input (~1.839/703.604 dòng signal = 0,26%; nghi risk_rating/fa_ratings/
dt5g_live parquet — ticker chunks 2013-2025 + ticker_financial local KHÔNG đổi). Hệ quả: ctrl VÀ varA
rerun đều lệch khỏi bản 07-14 từ 2018-01-03. **Ctrl gần như bất động** (CAGR 27,09→27,02, mọi counter
y hệt) **nhưng edge varA BAY SẠCH**: ΔCAGR FULL +0,99pp→+0,07pp (z vs null 20-seed: 2,51→0,37), OOS
+1,50→+0,17 (z 2,85→0,54); per-year 2021 flip +8,71pp→−6,31pp. So sánh 3 nhánh dùng intra-vintage
07-15 (cùng code + cùng cache pin `mike/agents/Taylor/dcf_exp/bq_cache_pin20260715`).

**KẾT QUẢ 3-WAY (intra-vintage 07-15, ctrl / varA(DCF) / placeboPE):**
| window | ctrl CAGR/Sharpe/DD/Calmar | varA | placeboPE | A−PE (ΔCAGR) |
|---|---|---|---|---|
| FULL | 27,02 / 1,719 / −18,33 / 1,474 | 27,09 / 1,734 / −18,94 / 1,430 | 27,47 / 1,745 / −18,22 / 1,508 | **−0,38pp** |
| IS 2014-19 | 23,30 / 1,533 / −18,09 | 23,27 / 1,549 / −18,78 | 23,44 / 1,539 / −18,22 | −0,16pp |
| OOS 2020+ | 30,51 / 1,882 / −18,33 | 30,68 / 1,894 / −18,94 | 31,27 / 1,926 / −18,13 | **−0,59pp** |

varA KHÔNG thắng placebo PE ở bất kỳ cửa sổ nào (A−PE âm FULL/OOS); paired daily t varA-vs-placeboPE
= −0,42 (p=0,68), varA-vs-ctrl t=+0,09 (p=0,93). Victim overlap DCF-vs-PE chỉ 37,9% (Jaccard mean
0,206) — DCF CHỌN nạn nhân khác PE thật, nhưng sự khác biệt đó KHÔNG tạo giá trị.

**VERDICT CUỐI CÙNG cho DCF-as-selector/gate: NO-GO, đóng dự án.** 3 căn cứ độc lập:
1. Test 2 (câu hỏi dispatch (a)/(b)): varA ≈ placeboPE ≈ ctrl trên dữ liệu hiện tại — DCF không có
   giá trị gia tăng so với rule 1 dòng "loại PE cao nhất", và cả 2 đều ≈ 0.
2. Edge Pha 3/4 (z 2,5-2,85, 0/20 seed) KHÔNG SỐNG SÓT qua 1 nhiễu input 0,26% khi baseline đứng
   yên — độ nhạy này tự nó disqualify (path-dependency artifact của ~3 swap/rebal trong rổ 30 tên,
   không phải alpha). Dù vintage 07-15 sau này có bị chứng minh contaminated (sự cố upstream
   ticker_financial đang mở), kết luận không đổi: edge thật không được phép chết vì nhiễu cỡ này.
3. 2 cờ cũ chưa từng gỡ: concentration (Pha 3: 2017+2021 = ~100% edge; giờ chính các năm carry cũng
   đổi chỗ theo vintage — đúng chữ ký reshuffle-luck của bài học Wave1/H8a); DSR/N-trials chưa qua
   (nay moot vì edge ≈ 0). N-budget lũy kế họ DCF-gate: 2 treatment (exclude_rich, tiebreak 0,25)
   + 21 control (20 random + 1 PE) + 3 rerun guard.

DCF echo Pha 1-2 (display-only trong report) KHÔNG bị ảnh hưởng — chưa bao giờ là logic chọn mã.
Production 0 chạm (`BASKET_DCF_MODE` default OFF, byte-identical).

**Flag cho Winston (data-ops, độc lập với verdict):** sim R3-family trên cache sau sync 23:45 07-14
lệch path từ 2018-01-03 (ctrl max |Δ|NAV 4,8%, final −0,7%) → bảng nào đổi lịch sử? (nghi
risk_rating / fa_ratings / dt5g_live). Số R3 pinned có thể xê dịch nhẹ khi re-pin trên cache mới.

**Artifacts**: `data/*_exp_dcf{exrichrerun,ctrlrerun,placebope}20260715.csv`, `dcf_placebo_pe_test.py`,
`data/dcf_placebo_logs/{runner_pe.sh,varA_rerun_pe_guard,placebo_pe,ctrl_rerun_pe}.log`,
`data/dcf_exp_logs/placebo_pe_drops.csv` (dcf_drops|pe_drops từng ngày).
Reproduce: `bash data/dcf_placebo_logs/runner_pe.sh` → `$DNA_PYEXE dcf_placebo_pe_test.py`

## 2026-07-20 — Pillar C (thanh khoản thị trường) làm input macro overlay: **NO-GO** (job Taylor_20260720_091806)
Script: `mike/agents/Taylor/pillarC_liquidity_probe.py` (research-only, không ghi production).
N-budget khai báo trước: 2 định nghĩa (liq_ratio=MA20/MA250 turnover; liq_z=z-score log turnover 250d)
× 3 ngưỡng = **6 trials**; báo cáo cả 6. Universe = `ticker_prune` (turnover = Σ Volume×Price, causal),
target = forward 60-phiên max-drawdown + return của VNINDEX. IS 2014–19 / OOS 2020+.

| Kiểm tra | IS (2014–19) | OOS (2020+) | Kết luận |
|---|---|---|---|
| Spearman(liq_ratio, fwd_dd60) | **−0.018** (≈0) | +0.20 | không có quan hệ IS |
| Spearman(liq_ratio, fwd_ret60) | **−0.002** (≈0) | +0.33 | ĐỔI DẤU / chỉ có ở OOS |
| liq_ratio<0.70, fwd_dd60 | −4.20% vs base −5.24% (**TỐT HƠN**) | −9.65% vs −6.57% | sign-flip |
| liq_ratio<0.70, fwd_ret60 | +4.41% vs +2.02% (**TỐT HƠN**) | −2.24% vs +3.50% | sign-flip |

Cả 6/6 trials cùng mẫu: IS gần như zero-quan-hệ (thậm chí thanh khoản thấp = forward TỐT hơn),
toàn bộ "edge" nằm ở OOS. Per-episode (liq_ratio<0.60): 2015Q4 +0.3% · 2018Q4 **+6.3%** · 2019Q1 **+6.0%**
· 2022Q3 **−12.9%** · 2022Q4 **+5.8%** (đáy) · 2023Q1 −4.4% → **toàn bộ edge = 1 episode 2022Q3**; các
đợt còn lại thanh khoản cạn xuất hiện gần ĐÁY/capitulation, không phải trước khi rơi. Đúng mẫu
reshuffle-luck mà per-year LOO đã bác ở Wave1/H8a → **KHÔNG wire**, không cần DSR/PBO (fail trước gate IS/OOS).

Trạng thái hôm nay (2026-07-17): liq_ratio = **0.543** = **percentile 2.3%** của lịch sử 2013+; thấp hơn
cả ngưỡng thấp nhất từng test (0.70) → kể cả nếu tín hiệu đúng cũng KHÔNG có mẫu lịch sử để hiệu chỉnh
ở mức này (out-of-sample thật sự). Đây là lý do thứ hai để không wire.

---

## DC-book waterfall sleeve — 2 câu cấu trúc: DC-share floor & phạm vi cap 0.15 (job Taylor_20260720_095235)

RESEARCH ONLY — paper sleeve KHÔNG đổi (vừa reset ở job _091731). Tái sử dụng harness có sẵn:
`dc_waterfall_deepdive.py` (job _173317) cho câu 1, `dc_overlap_cap_backtest.py` (job _042827) +
`mike/agents/Taylor/dc_overlap_cap_narrow_exp.py` (mới, experiment-named theo §8) cho câu 2.
Panel cache `data/dc_dbl_panel.csv` / `dc_stock_ret.csv` / `dc_park_ret.csv` (07-07) dùng lại, không build lại.
**N-budget khai báo trước = 7 trials** (4 câu 1 + 3 câu 2), không sweep thêm.

### CÂU 1 — DC book có nên được phép chiếm 100% sleeve, hay cần SÀN cho custom30V?
Mức độ liên quan (grounding): trên 2.397/2.985 phiên có ≥1 mã DC, **44,3% số phiên DC ăn TRỌN sleeve**
(n≥5 → w=min(0.20,1/n) làm park_frac=0); park_frac trung bình 37,0%. Đây là hiện tượng thật, không hiếm.

| Config | FULL CAGR | Sharpe | MaxDD | Calmar | OOS Calmar |
|---|---|---|---|---|---|
| **A. DC-first không trần tổng (pinned)** | **27,68%** | **1,85** | **−15,5%** | **1,79** | **1,83** |
| B. trần tổng DC 70% | 27,46% | 1,83 | −15,5% | 1,77 | 1,83 |
| B. trần tổng DC 50% | 27,44% | 1,83 | −16,0% | 1,72 | 1,76 |
| B. trần tổng DC 30% | 27,44% | 1,82 | −16,7% | 1,65 | 1,69 |

**A thắng mọi metric, mọi cửa sổ (FULL/IS/OOS).** Quan hệ **đơn điệu theo liều**: càng ép nhiều tiền
xuống custom30V, MaxDD càng xấu (−15,5 → −16,0 → −16,7) và Calmar càng giảm (1,79 → 1,65). Đơn điệu
liều-đáp ứng là dấu hiệu cơ chế thật, không phải nhiễu chọn mẫu. Diễn giải: lớp DC (double-confirm =
sector-lens BUY ∧ 8L≤2) trong NEUTRAL là tập con phòng thủ/chất lượng; pha loãng nó về rổ 30 mã rộng
làm TĂNG beta của sleeve chứ không giảm rủi ro. **→ KHÔNG thêm sàn custom30V. Giữ nguyên A.**

### CÂU 2 — trần 0,15/mã: BROAD (mọi mã, đang wired) vs NARROW (chỉ mã trùng DC∩custom30V)

| Config | FULL CAGR | Sharpe | MaxDD | Calmar | max name-w | extraTC |
|---|---|---|---|---|---|---|
| control — không cap (tham chiếu) | 27,68% | 1,84 | −16,1% | 1,72 | 29,7% | 0 |
| **A. BROAD 0,15 mọi mã (đang wired)** | 27,53% | 1,83 | **−15,6%** | **1,77** | 15,0% | 0,174pp/yr |
| B. NARROW 0,15 chỉ mã trùng | 27,58% | 1,83 | −16,0% | 1,72 | 20,0% | 0,079pp/yr |

**A (BROAD) thắng risk-adjusted**, nhất quán IS lẫn OOS (OOS Calmar 1,83 vs 1,79). Trả giá 0,05pp CAGR
để đổi lấy MaxDD chặt hơn 0,4pp và trần tên 15% thay vì 20%.

**Phát hiện then chốt — ý đồ gốc "chống trùng mã" là CHẨN ĐOÁN SAI vị trí rủi ro:** đếm name-days mà
control vượt 0,15 → **DC-only 4.299 / mã TRÙNG 1.120 / c30V-only 0**. Tức **79% lực chặn của trần rơi
vào mã DC-only, không phải mã trùng.** Nguồn tập trung thật là w_dc=min(0,20;1/n) khi n nhỏ (n≤6), chứ
không phải chồng lấn 2 leg. Vì vậy NARROW gần như trùng khít control (Calmar 1,72 = 1,72; MaxDD −16,0
vs −16,1) — nó chặn đúng chỗ ÍT quan trọng. **→ Giữ BROAD như code hiện tại.**

### Giới hạn & self-check (đọc trước khi trích dẫn)
- **SELF-CHECK A = 2,78e-17** (phân rã per-name Σ Wp·ret == park_ret) — đây là identity "0 VND" thật sự
  quan trọng: cả 3 biến thể câu 2 dựng trên cùng phân rã chính xác này, nên chênh lệch giữa chúng là
  cơ chế thuần, không phải sai số tái dựng. SELF-CHECK D (NARROW ≤15,000% trên mã trùng) và E
  (Σw ≤ 1,0) PASS đúng biên.
- ⚠️ **SELF-CHECK B (control vs file NAV `converge_portfolio_backtest_nav.csv`) = 2,82e-02, KHÔNG phải 0.**
  Đây là artifact ĐÃ BIẾT và đã ghi trong chính harness _042827 (file NAV build trước sync 23:45 → lệch
  227 ngày); `overlay()` vì thế rebuild `park_ret` từ cache thay vì đọc file. Không phải lỗi mới phát
  sinh, nhưng **không được nói "self-check 0 VND" cho nhánh này** — chỉ nhánh A đạt machine-zero.
- **Độ tin cậy: THẤP về mặt thống kê.** DSR của toàn bộ excess DC-book (N=10 trials) = **0,111** ≪ 0,95.
  Cả 2 câu ở đây là lựa chọn bậc-2 BÊN TRONG một sleeve vốn đã dưới ngưỡng DSR. Biên độ 0,05–0,24pp CAGR
  nằm trong nhiễu. Lý do vẫn kết luận được: cả 2 câu đều **giữ nguyên hiện trạng**, và lập luận dựa vào
  (a) đơn điệu liều-đáp ứng (câu 1) và (b) cơ chế a-priori "chặn tập trung → giảm DD" cộng chẩn đoán
  name-days (câu 2) — chứ không dựa vào chữ số CAGR.
- **KHÔNG đổi gì ở paper sleeve.** Kết luận của cả 2 câu = giữ nguyên code hiện tại, nên không có hành
  động wire nào cần user duyệt.

## CAPIT fill-timing study (OPEN vs 11:15 vs ATC on the fill day) — 2026-07-21 (job Taylor_20260721_022952)
Script: `agents/Taylor/capit_fill_timing_study.py`. Question: keep the 11:15 ICT CAPIT fill or move
earlier per gap-adaptive down-gap logic? **N-budget: 3 fixed fill times compared on 19 historical
washout episodes — descriptive execution study, NOT a parameter search, nothing wired → no DSR gate.**
- **Fire universe**: production metric `breadth_oversold = mean(D_RSI<0.30)` over ticker_prune, gate 0.30,
  30-day de-cluster → **19 episodes 2014→2026-07-20** (incl. today's 07-20 fire, filling 07-21).
- **CRITICAL framing fix**: CAPIT fires on washout CLOSE (day D); basket FILLS on **D+1** (plan gen EOD,
  exec next session). Timing question is about D+1's intraday path, not D's. (Day-D itself grinds down
  hard: o2c −299bps / day_ret −4.3% — but that's not the execution day.)
- **TRACK A (daily OHLC, D+1, deepest-pbz basket proxy, 18 episodes)**: o2c(Close/Open−1) = **+29.4 bps
  (t=1.8, 49% open<close)** — ATC is on avg ~29bps ABOVE open, i.e. OPEN marginally cheaper than ATC but
  a near coin-flip. Per-episode HIGHLY heterogeneous: 11/18 positive (bounce D+1, open cheap), 7 negative
  (continuation-flush D+1, ATC cheap); range −316 to +544 bps. D+1 day-low sits ~−218bps below D+1 open
  (recovers +252bps into close) — real intraday dispersion but not reliably timeable.
- **TRACK B (1-min bars, D+1, 16 liquid names, 6 dates w/ minute coverage = market-shape proxy)**:
  OPEN→11:15 = **−31.5 bps** (11:15 marginally BELOW open = slightly better entry than open);
  11:15 vs day-LOW = **+211 bps** (11:15 does NOT catch the low); day-low in MORNING (<11:30) on **71%**
  of name-days, mode low-time **09:15** (gap-down-open-then-recover shape).
- **Ranking by avg entry price (lower=better)**: 11:15 (≈−31 vs open) ≲ OPEN (0) < ATC (+29) — spread
  <60bps, ALL within execution noise (110–220bps) and none robust (t<2).
- **VERDICT: KEEP 11:15 (no change).** (1) Gap-adaptive "buy-at-open on down-gap" does NOT transfer:
  a single-name abnormal down-GAP recovers, but a broad breadth-WASHOUT D+1 is a ~50/50 mix of
  continuation-flush vs bounce → OPEN-vs-ATC is a wash. (2) 11:15 is empirically the cheapest of the 3
  fixed times on the (thin) evidence AND avoids open-auction spread/volatility on a panic session.
  (3) The morning-low bias (71%) mildly hints earlier, but 09:15 auction slippage on panic days >> the
  <60bps edge, and n=19 episodes / 6 with intraday is far too small + dispersed to justify a live change.
  RESEARCH ONLY — did not touch today's live 07-21 fills.

### ⚠️ CORRECTION (2026-07-21, job Taylor_20260721_083405) — the "11:15" PREMISE of the study above is FALSE for LIVE; verdict is moot
User/Mike suspicion CONFIRMED: **live CAPIT does NOT fill "at 11:15".** The 10:45–11:15 BUY window
(`_fill_timing_mult`) is **paper-only** and never applies to the live SpaceX/ZaloPay books.
- **Code proof** (`trading_bot/executor.py:672`): `if fill_timing_live_gate(True) and mode!="paper": return 1.0`.
  Default `fill_timing_live_gate=True` (`config.py:66`); SpaceX/ZaloPay (`mode=live`, dnse) carry **no
  override** in `secrets/trading_bot_accounts.json` → the window multiplier is 1.0 on every live order,
  i.e. the 10:45–11:15 concentration is inert on live. (Already documented elsewhere in THIS registry:
  lines ~1202, ~2704, ~2881 — the study above contradicted established knowledge.)
- **What actually governs live fill timing**: continuous slicing in `_place_slices` — one child slice per
  parent every `slice_interval_min=8` min, each capped at `max_participation=10%` of the day's *cumulative*
  traded volume (+ CAPIT hybrid ADV20 floor / 30% realized ceiling, commit 57675a0). Orders pace out from
  market open to close as cumulative volume builds; there is no "wait until 11:15" gate.
- **Empirical proof, today's real fills** (`dnse_raw_2026-07-21.jsonl`, deduped by order id):
  SpaceX first buys PLACED **09:30:02** (PVT/SAB/VNM), PVT+VNM filled by **09:30:22**, SAB sliced 09:30→10:35,
  SIP 09:51→13:00, NCT 13:00→14:20. ZaloPay VNM/SAB/SIP first slices **10:11**, PVT 10:34→13:00, NCT 13:00→14:29.
  ZaloPay VPB **sell** placed 09:15:15 / filled 09:15:35 (at open). **Nothing clustered at 11:15** — 11:15
  timestamps in the place log are merely two of ~40 slice ticks that happened to land there.
- **Consequence for the study above**: TRACK A/B are legitimate *descriptive* market-shape stats, but the
  framing question ("keep the 11:15 CAPIT fill vs move earlier") is **built on a fill time that live never
  uses**. The verdict "KEEP 11:15" is therefore MOOT for live — there is nothing at 11:15 to keep. The one
  thing the finding got right (and which stands): **RESEARCH ONLY, do not change live execution.** No live
  behavior was or should be altered on the basis of it.
- **Correct question, if we ever ask it**: whether to change the live **slicing schedule** (8-min cadence /
  10% participation / start-at-open) — NOT a fixed "11:15" fill. Flipping `fill_timing_live_gate` is a
  separate, still-open item (paper-accrual + skeptic + user sign-off; see registry ~line 1202/1212).
Original finding block RETAINED above for audit trail (not deleted).

## 2026-07-21 — RE-PIN R3 (SỬA ENGINE: `liq<=0` = KHÔNG MUA ĐƯỢC) — job Taylor_20260721_162243 — ⚠️ PIN TẠM (điều kiện dưới)
**Bối cảnh:** gate live mới `trading_bot.plan.cap_lag_orders` (trần 20%ADV/phiên cho lệnh LAG, job `Taylor_20260721_143341`, quant-skeptic CONFIRMED) CHẶN mã không đo được ADV / `Volume_3M_P50<=0`. Engine backtest viết `if liq and liq > 0` (`simulate_holistic_nav.py:1171`) ⇒ đúng những mã đó **KHÔNG bị trần** và được **mua TRỌN size trong 1 phiên**. Nghĩa là pin 27,84% mô tả một đường mà live không đi được (fill ảo trên mã không có thanh khoản).
**Sửa (surgical, default OFF ⇒ canonical byte-identical khi không set env):** thêm kwarg `liquidity_require_positive` vào `simulate()` — khi True, `liq` thiếu hoặc `<=0` ⇒ `daily_max=0` (không mua được phiên đó). `pt_v23_audit_2014.py`: env `LIQ_ZERO_BLOCK=lag|both` (lag = đúng phạm vi gate live; both = chỉ để đo, live KHÔNG gate BAL), có tag filename `_liqzblag`/`_liqzbboth` theo §8. **KHÔNG đụng CSV canonical** (ctrl chạy với `EXP_TAG=liqzbctrl`).
**Lệnh (⚠️ đính chính lệnh pin cũ):** lệnh pin 07-12 ghi `BQ_LOCAL_CACHE=1` — SAI, biến này là ĐƯỜNG DẪN; `=1` ⇒ "no manifest at .../1/manifest.json" ⇒ **âm thầm rơi về live BQ** (đúng sự cố 07-12 mà chính dòng đó định phòng). Đúng phải là `BQ_LOCAL_CACHE=data/bq_cache`. **Nhưng hôm nay cache đang `verified:false`** (`ticker_prune` local 756.091 vs BQ 760.296 — hệ quả corruption upstream còn treo), nên cache KHÔNG dùng được ⇒ **cả 2 chân chạy live BQ, contemporaneous** (so sánh A/B hợp lệ; mức tuyệt đối lệch vintage).
```bash
BQ_LOCAL_CACHE=data/bq_cache BQ_CACHE_THREADS=1 NAV_TOTAL_B=50 ETF_LIQ=custompitg BASKET_WT=namecap \
BASKET_SELECT=yieldcombo PARK_STATES="3:0.7" AUDIT_END=2026-06-19 LIQ_ZERO_BLOCK=lag \
$DNA_PYEXE pt_v23_audit_2014.py v23a none postbull 0 edge
```

| R3 @50B NEUTRAL-only | CAGR | Sharpe | MaxDD | Calmar | IS 14–19 | OOS 20+ | LAG stock events |
|---|---|---|---|---|---|---|---|
| Pin 2026-07-12 (cache vintage 07-12, engine cũ) | 27.84% | 1.84 | −18.2% | 1.53 | 23.15% | 32.30% | — |
| **ctrl** hôm nay (engine cũ, live-BQ vintage 07-21) | 27.22% | 1.82 | −17.8% | 1.53 | 23.34% | 30.87% | 6.825 |
| **treat = ENGINE ĐÃ SỬA** (`LIQ_ZERO_BLOCK=lag`) | **31.33%** | **1.89** | −18.8% | **1.67** | 24.44% | 38.01% | 11.712 |

**Δ đúng nghĩa (contemporaneous ctrl→treat): +4,11pp CAGR / +0,07 Sharpe / −1,0pp MaxDD (xấu hơn) / +0,14 Calmar.** IS +1,10pp và OOS +7,14pp — cùng dấu, walk-forward không gãy. Self-check **0 VND** cả BAL+LAG ở CẢ 2 run, borrow 0 VND, max gross 1.000, threads=1. Recompute độc lập `extract_peryear.py` khớp chính xác engine print (27.22 / 31.33). DSR trên NAV daily: 1.0000 cả 2 (z=6.11 / 6.30). **PBO n/a và DSR không phải câu hỏi ở đây** — đây là 1 sửa lỗi fidelity, N=1, KHÔNG chọn từ họ config nào (không có multiple-testing để deflate).
**Cơ chế (đo từ chính CSV, không suy đoán):** 58 mã chỉ xuất hiện ở ctrl = đúng nhóm microcap không thanh khoản (LAW 142B, TMG 133B, ATS 101B, HHC, BDB, SSH, DAN, HJC…). Chúng nuốt **1.634B / 12.759B = 12,8% tổng vốn quay vòng LAG** (trùng khớp con số 12,8% event đo hôm trước) và **LỖ**: gross −1,11%/vòng (net −28,5B), trong khi phần còn lại +4,82%/vòng. Chặn chúng ⇒ vốn quay lại nhóm mua được ⇒ turnover LAG 12,76T → 19,25T, số lệnh mua 5.460 → 9.806. Vậy +4,11pp = (a) bỏ một sleeve THUA + (b) tái phân bổ vốn sang sleeve +4,95%/vòng.
**⚠️ 2 ĐIỀU KIỆN — VÌ SAO ĐÂY LÀ PIN TẠM, CHƯA THAY 27,84% LÀM SỐ CHÍNH THỨC:**
1. **Vintage**: chạy trên live BQ (cache hỏng). Phải chạy lại đúng 2 chân với `BQ_LOCAL_CACHE=data/bq_cache` sau khi cache `verified:true` trở lại (phụ thuộc việc `ticker_prune` corruption còn treo) trước khi con số tuyệt đối được coi là pin chuẩn.
2. **Giả định THAY THẾ (substitution) — quan trọng hơn**: trong engine, mã bị chặn không giữ vốn ⇒ vốn chảy NGAY sang ứng viên kế tiếp cùng phiên. Trên đường LIVE, gate `cap_lag_orders` chặn ở tầng EXECUTOR, còn sổ mục tiêu (paper book mirror) VẪN chứa mã đó ⇒ tiền **nằm im**, không tự thay bằng ứng viên khác. Nên **31,33% là CẬN TRÊN** (có thay thế); cận dưới ≈ ctrl bỏ sleeve thua mà không tái đầu tư (~27,2% +chút). Kỳ vọng thật nằm trong khoảng **[~27,2% ; 31,3%]**, vị trí trong khoảng phụ thuộc điều 3 dưới.
3. **Việc cần quyết (đề xuất, CHƯA làm)**: muốn thực sự hưởng phần trên của khoảng, phải loại mã `Volume_3M_P50<=0`/không đo được ADV ở **TẦNG TÍN HIỆU** (`golive_recommend_v23.py` / sổ LAG) chứ không chỉ chặn ở executor — khi đó sổ tự chọn ứng viên kế tiếp, đúng như engine mô phỏng. Đây là thay đổi production cần user duyệt riêng.
**Đọc nghiệp vụ:** sửa lỗi này KHÔNG làm chiến lược xấu đi — nhóm bị chặn vốn là nhóm LỖ, nên gate LAG %ADV vừa bật **không đánh đổi return để lấy an toàn** (khác với lo ngại ban đầu). Cái mất là *fill ảo*, không phải alpha thật. Cảnh báo phân bố: phần hơn tập trung 2017/2020/2021 (2021 +136,4% vs +108,8%) — cùng dạng regime-carry đã bắt được ở dự án MOM, đừng ngoại suy +4pp cho mọi năm.
**Per-year LOO trên Δ (bổ sung, cùng job — kiểm tra đúng bài học MOM/Wave1):** bỏ LẦN LƯỢT từng năm rồi tính lại CAGR cả 2 chân — Δ **DƯƠNG ở CẢ 13/13 phép**, biên độ +2,44pp (bỏ 2020) → +4,87pp (bỏ 2015); bỏ 2021 vẫn +2,65pp. ⇒ lợi ích **KHÔNG do 1-2 năm carry**, khác chữ ký reshuffle-luck từng loại ở H8a. (Phần *mức tuyệt đối* thì vẫn phụ thuộc 2021 nặng ở CẢ hai chân — đó là đặc tính sẵn có của R3, không phải của bản sửa này.)
**Annex robustness trên chân treat (`data/liqzb_20260721/annex_liqzb.py`, wrapper §8 trỏ `dsr_pbo_annex` sang CSV treat, KHÔNG đụng canonical):** DSR **1,0000** ở mọi N (163 CSV/120/200), ann-SR (convention annex) 1,812; PBO family-level **0,3713** (family đã phình lên 163 CSV so với 120 lúc đo 0,209 — chỉ số này nói về CẢ họ tìm kiếm, KHÔNG phải về bản sửa fidelity N=1 này); bootstrap circular-block L=21: CAGR 5th-pct **21,1%** (med 31,7%), MaxDD 5th-pct **−30,5%**, **P(DD<−30%) = 5,9%** (pin 07-11 là 1,5%) — **đuôi rủi ro DÀY HƠN**, khớp MaxDD −18,8% vs −17,8%: sổ LAG chạy nhiều vốn hơn trong nhóm mua được thì cũng ăn drawdown thật hơn. Anchor DD dùng cho kỳ vọng: **~−30%**, không phải −19%.
**Files:** ctrl `data/..._wtnamecap_exp_liqzbctrl.csv`, treat `data/..._wtnamecap_liqzblag.csv`, log `data/liqzb_20260721/{ctrl,treat}.log`, annex wrapper `data/liqzb_20260721/annex_liqzb.py`. Canonical `..._wtnamecap.csv` KHÔNG bị đụng.

---

## 2026-07-22 — RE-PIN R3 TRÊN `universe_pit` (G6, ĐÓNG dự án `ticker_prune`→`universe_pit`) — job `Taylor_20260722_151919` + `Taylor_20260722_154334`

**Bối cảnh:** dự án thay `ticker_prune` (universe không tái lập được, curation suy vòng tròn từ chính
deal backtest cũ — bq_admin xác nhận) bằng `universe_pit` (bảng đội tự sở hữu, append-only, point-in-
time, `lithe-record-440915-m9.tav2_mike.universe_pit`). G6 = bước re-pin R3 trên universe mới.
Kế hoạch đầy đủ: `mike/agents/Taylor/research/ticker_prune_replacement_plan.md`.

**Điều kiện đo — CACHE ĐÓNG CỨNG (khác các lần chạy trước trong ngày):** `data/bq_cache` manifest
`verified: true`, **14/14 bảng**, `verified_at = 2026-07-22T14:22:24Z`. Chạy trên cache đã verify là
điều kiện CẦN — 3 chân chạy 21:23–21:51 (giờ máy) cùng ngày đã hỏng vì `BQ_LOCAL_CACHE=1` (biến này
là ĐƯỜNG DẪN, `=1` ⇒ không có manifest tại `./1/manifest.json` ⇒ **âm thầm rơi về live BQ**). Lệnh
pin trong registry đã được sửa (`BQ_LOCAL_CACHE=data/bq_cache`, commit `c592a74`).

**Lệnh (3 chân, khác nhau ĐÚNG 2 biến `UNIVERSE_SRC`/`EXP_TAG`):**
```bash
cd /home/trido/thanhdt/WorkingClaude && source ./wc_env.sh
BQ_LOCAL_CACHE=data/bq_cache BQ_CACHE_THREADS=1 NAV_TOTAL_B=50 ETF_LIQ=custompitg BASKET_WT=namecap \
BASKET_SELECT=yieldcombo PARK_STATES="3:0.7" AUDIT_END=2026-06-19 \
UNIVERSE_SRC=<prune|pit> EXP_TAG=<repinR3control_v2c|repinR3control_v2c2|repinR3pit_v2c> \
$DNA_PYEXE pt_v23_audit_2014.py v23a none postbull 0 edge
```
Driver: `data/g6_repin/chain_after_resync_v2.sh`. Logs: `data/g6_repin/cache_v2_{control,control2,pit}.log`.

| Chân | Universe | Vintage | Final NAV | CAGR | Sharpe | MaxDD | Calmar | self-check |
|---|---|---|---|---|---|---|---|---|
| **control_v2c** | `ticker_prune` | cache 07-22 (đóng cứng) | 1.077,68B | **27,95%** | 1,85 | −18,4% | 1,52 | 0 VND (BAL+LAG) |
| **control_v2c2** (chạy lại) | `ticker_prune` | cache 07-22 (đóng cứng) | 1.077,68B | **27,95%** | 1,85 | −18,4% | 1,52 | 0 VND (BAL+LAG) |
| **pit_v2c** | **`universe_pit`** | cache 07-22 (đóng cứng) | 998,09B | **27,16%** | 1,81 | −18,1% | 1,50 | 0 VND (BAL+LAG) |
| *(tham chiếu)* Pin 2026-07-12 | `ticker_prune` | cache 07-12 (**vintage KHÁC**) | — | 27,84% | 1,84 | −18,2% | 1,53 | 0 VND |

**⚠️ SO SÁNH CÔNG BẰNG = `pit_v2c` (27,16%) vs `control_v2c` (27,95%) — CÙNG VINTAGE.**
**KHÔNG** so `pit_v2c` với pin cũ 27,84% (khác vintage cache ⇒ trộn lẫn hiệu ứng universe với hiệu
ứng dữ liệu trôi ⇒ sai lệch kết luận).
**Δ (pit − prune, cùng vintage): CAGR −0,79pp · Sharpe −0,04 · MaxDD −18,1% vs −18,4% (TỐT hơn nhẹ)
· Calmar −0,02.**

**H1 vs H2 — hai chân control khớp TUYỆT ĐỐI (1.077,68B / 27,95% / 1,85 / −18,4% / 1,52 giống hệt):**
- ⇒ **H1 LOẠI** (giả thuyết "engine không tất định"). **Engine ĐÃ XÁC NHẬN tất định** trên cache đóng cứng.
- ⇒ **H2 XÁC NHẬN**: chênh lệch 0,37pp giữa 2 lần chạy control trên **live BQ** sáng cùng ngày (job
  `Taylor_20260722_112850`) là do **dữ liệu BQ trôi giữa các lần chạy khác giờ**, không phải engine.
- Hệ quả: delta pit −0,79pp đo trên cache đóng cứng là **tín hiệu thật**, không còn bị nhiễu-vintage
  che (khác lần đo live-BQ hôm trước, khi delta 0,49pp < nhiễu 0,37pp ⇒ không kết luận được).

**KẾT LUẬN:** R3 trên `universe_pit` **THẤP HƠN** `ticker_prune` cùng vintage **0,79pp CAGR** — **đúng
như đã pre-register TRƯỚC khi chạy** (plan §8.5: *"nhiều khả năng THẤP HƠN, vì `ticker_prune` mang
thiên vị vòng tròn có lợi cho backtest; nếu CAO HƠN mới là dấu hiệu nghi ngờ"*). Khớp hướng dự kiến
⇒ **KHÔNG cần điều tra thêm.** Đọc nghiệp vụ: phần chênh chính là *look-ahead/curation bias* của
`ticker_prune` bị khử, không phải `universe_pit` chọn universe kém hơn — MaxDD còn tốt hơn nhẹ.

**~~❗ QUYẾT ĐỊNH PRODUCTION — CHƯA QUYẾT~~ → ĐÃ QUYẾT & THỰC HIỆN 2026-07-22 (user):** cutover
baseline R3 chính thức sang `universe_pit`. **Số pin công bố đổi 27,84% → 27,16%.** Chi tiết + verify:
xem section kế tiếp *"2026-07-22 — CUTOVER R3 CHÍNH THỨC"*. (Khoảng kỳ vọng trung thực từ vụ LAG %ADV
**[~27,2%; ~31,3%]** và anchor drawdown **~−30%** (bootstrap 5th-pct) vẫn giữ nguyên, không đổi.)

**Files:** control `data/v23_golive_audit_2014_now_matpostbull_shrink0_edge_etfliqcustompitg_wtnamecap_exp_repinR3control_v2c.csv`
(18.400 dòng) · pit `data/v23_golive_audit_2014_now_matpostbull_shrink0_edge_etfliqcustompitg_wtnamecap_exp_repinR3pit_v2c_univpit.csv`
(18.421 dòng) · logs `data/g6_repin/cache_v2_*.log`. Canonical `..._wtnamecap.csv` **KHÔNG bị đụng** (§8 guidelines).

---

## 2026-07-22 — ⭐ CUTOVER R3 CHÍNH THỨC SANG `universe_pit` (user quyết định) — job `Taylor_20260722_155549`

> ⚠️ **SUPERSEDED 2026-07-29 — con số 27,16% trong section này KHÔNG còn là số pin chính thức.**
> Số hiện hành: **27,60% / 1,84 / −17,5% / 1,58** (section *"2026-07-29 — ⭐ RE-PIN R3 SAU RESTATE
> DT5G"* cuối file). **Quyết định cutover `universe_pit` của section này VẪN CÒN HIỆU LỰC** — chỉ
> con số bị thay do đổi vintage dữ liệu, KHÔNG có thay đổi mô hình/tham số nào. 27,16% đo trên
> cache vintage 07-22 nay **đã bị ghi đè ⇒ không tái lập được**; mọi so sánh với nó là so khác
> vintage (không hợp lệ theo quy tắc #3).

**Quyết định (user, 2026-07-22):** cutover con số R3 **CHÍNH THỨC** trong production sang
`universe_pit` — bước cuối của dự án `ticker_prune`→`universe_pit`, sau khi G6 (section ngay trên)
đo được delta cùng vintage **−0,79pp** đúng hướng đã pre-register.

### ⭐ SỐ PIN CHÍNH THỨC V2.4 / R3 TỪ 2026-07-22

| | CAGR | Sharpe | MaxDD | Calmar | Final NAV | Universe |
|---|---|---|---|---|---|---|
| **R3 NEUTRAL-only @50B (CHÍNH THỨC)** | **27,16%** | **1,81** | **−18,1%** | **1,50** | 998,09B | **`universe_pit`** |
| *(lịch sử, GIỮ tham chiếu)* pin 2026-07-12 | 27,84% | 1,84 | −18,2% | 1,53 | — | `ticker_prune` |
| *(lịch sử)* control cùng vintage 07-22 | 27,95% | 1,85 | −18,4% | 1,52 | 1.077,68B | `ticker_prune` |

**Các số `ticker_prune` KHÔNG bị xoá** — giữ làm lịch sử/tham chiếu. Nhưng **mọi trích dẫn MỚI phải
dùng 27,16%/1,81/−18,1%/1,50**. Δ −0,79pp = khử curation/look-ahead bias của `ticker_prune`
(bq_admin xác nhận `hit_ticker_list` suy từ chính deal backtest cũ), KHÔNG phải `universe_pit` chọn
universe kém hơn — MaxDD còn tốt hơn nhẹ (−18,1% vs −18,4%).

### Thay đổi code

`pt_v23_audit_2014.py` — **default `UNIVERSE_SRC` đổi `"prune"` → `"pit"`** (1 dòng + comment).
Lệnh PIN GỐC (không set `UNIVERSE_SRC`) từ nay chạy trên `universe_pit`. Nhánh `prune` **GIỮ NGUYÊN**,
override `UNIVERSE_SRC=prune` vẫn tái lập được số lịch sử.

**Lệnh pin (cập nhật) — chú ý: KHÔNG còn set `UNIVERSE_SRC`:**
```bash
cd /home/trido/thanhdt/WorkingClaude && source ./wc_env.sh
BQ_LOCAL_CACHE=data/bq_cache BQ_CACHE_THREADS=1 NAV_TOTAL_B=50 ETF_LIQ=custompitg BASKET_WT=namecap \
BASKET_SELECT=yieldcombo PARK_STATES="3:0.7" AUDIT_END=2026-06-19 \
$DNA_PYEXE pt_v23_audit_2014.py v23a none postbull 0 edge
```
(Chạy verify dùng thêm `EXP_TAG=cutoverdefault` để **không đè** canonical CSV — §8 guidelines.)

### Verify bắt buộc (đã chạy, ĐẠT)

Chạy KHÔNG set `UNIVERSE_SRC` (= dùng default mới), cache `data/bq_cache` **đóng cứng**
(`verified:true`, 14/14 bảng, `verified_at 2026-07-22T14:22:24Z`) — cùng vintage với G6:
1. `[universe_pit] coverage OK: 3107 phien >= ticker 3107 phien` — fail-safe coverage gate qua.
2. `[selfcheck BAL] cash-flow identity max err = 0 VND; final NAV identity err = 0 VND`
3. `[selfcheck LAG] cash-flow identity max err = 0 VND; final NAV identity err = 0 VND`
4. `Final NAV 998.09B  CAGR 27.16%  Sharpe(252) 1.81  MaxDD -18.1%  Calmar 1.50` — **khớp CHÍNH XÁC**
   `pit_v2c` của G6.
5. Đối chứng độc lập từ CSV: khối ANNUAL **identical** (diff rỗng) và DataFrame
   `..._exp_cutoverdefault_univpit.csv` (18.421×31) **identical** với `..._exp_repinR3pit_v2c_univpit.csv`
   ⇒ default mới tái lập đúng chân `pit` đã đo, không phải số mới chưa kiểm.

**Log:** `data/g6_repin/cutover_default.log`. **CSV:**
`data/v23_golive_audit_2014_now_matpostbull_shrink0_edge_etfliqcustompitg_wtnamecap_exp_cutoverdefault_univpit.csv`.
Canonical `..._wtnamecap.csv` (chân prune cũ) **KHÔNG bị đụng**.

### Phạm vi — CÁI GÌ KHÔNG ĐỔI

- **KHÔNG** đóng lại quyết định P4: `CAPIT_POOL_SOURCE` + ADV cap **cố ý còn ghim `ticker_prune`**
  (2 điều kiện treo ở commit `dcee252`) — cutover R3 này không đụng vào.
- **KHÔNG** quét/đổi ~496 vị trí `ticker_prune` còn lại trong codebase (việc riêng, G8).
- Khoảng kỳ vọng LAG %ADV **[~27,2%; ~31,3%]** và anchor DD **~−30%** giữ nguyên.

**KB đã đồng bộ:** `mike/kb/canonical.md` (dòng "R3 NEUTRAL-only @50B") sửa sang 27,16%/1,81/−18,1%/1,50
+ ghi chú `universe_pit` + giữ số lịch sử. `ticker_prune_replacement_plan.md` §9 đánh dấu quyết định
production ĐÃ QUYẾT + ĐÃ THỰC HIỆN.

### quant-skeptic — **CONFIRMED (high)**, `mike/logs/verify_20260722_161010.log`

Reviewer tái lập độc lập 27,16%/1,81/−18,1%/1,50 **từ CSV** (không đọc log), xác nhận 2 CSV
**md5 trùng khớp**, xác nhận delta −0,79pp là tín hiệu thật (2 chân control trên cache đóng cứng
bit-for-bit bằng nhau ⇒ khác hẳn nhiễu 0,37pp của A/B live-BQ sáng cùng ngày), self-check 0 VND cả
2 sổ, coverage gate fail-loud, **không cron/production path nào gọi `pt_v23_audit_2014.py`** ⇒ flip
default chỉ đổi các harness R&D, tất cả đều tự gắn hậu tố `_univpit` vào tên file.

**⚠️ Caveat reviewer nêu — GHI RÕ, KHÔNG được bỏ qua khi trích dẫn 27,16%:**
1. **Pin là MIXED-UNIVERSE, không phải point-in-time toàn phần.** `UNIVERSE_SRC=pit` áp cho **cổng
   quyết định** (BAL signal rows, D1) + panel giá/sector; **CAPIT pool, breadth ew2d và maturity vẫn
   đọc `ticker_prune`** (~10 vị trí hardcode). Nhãn đúng khi trích dẫn:
   *"`universe_pit` (decision gates) + `ticker_prune` (CAPIT/breadth/maturity)"*.
2. **Lỗi fidelity `liq<=0` vẫn MỞ** — 27,16% là chân fill-lạc-quan; khoảng trung thực
   **[~27,2%; ~31,3%]** (section 2026-07-21) giữ nguyên hiệu lực.

**Việc treo do reviewer đề xuất (CHƯA làm, ngoài phạm vi job này):** (a) chạy lại pin với
`LIQ_ZERO_BLOCK=lag` trên cùng cache đóng cứng rồi công bố cả 2 chân; (b) cutover nốt ~10 vị trí
residual `ticker_prune` rồi re-pin (trùng G8/P5-P6 trong plan); (c) thêm banner 1 dòng vào các
harness R&D gọi `pt_v23` không pin env (`sweep_basket_size_cap.py`, `run_parkstate_rest.sh`,
`run_depgate_variant*.py`, `eyrisk_exp/run_arms.sh`) — hậu tố `_univpit` chống ĐÈ file nhưng không
chống việc so mắt-thường với CSV trước 07-22 (khác universe).

## Adaptive persistence gate (DT 4-gate) — NO-GO (2026-07-23, Taylor, job Taylor_20260723_054325)
**Q (user):** thay dwell CỐ ĐỊNH (`default=10` NEUTRAL→BEAR) bằng "độ mạnh bằng chứng" — VNINDEX
giảm liên tiếp ~3 phiên → commit de-risk sớm thay vì đợi đủ 10. **Discipline:** PRE-REGISTERED
N_trials=10 (F1 K1∈{3,5}×K2∈{2,3,4,5}=8 + F2 enC-shortcut K1c∈{10,15}=2; primary K1=3/K2=3;
baseline=prod fixed dwell) — decision ghi bus TRƯỚC khi chạy. **Harness:** `run_5systems_prodspec`
STATE_OVERRIDE=dt5g (chính engine đã validate DT5G; macro cap base-independent nên
`adaptiveDT5G=min(adaptiveDT4,cap)` faithful), full 2014-01→2026-05, 50B/hệ.
**VERDICT = NO-GO trên MỌI tiêu chí, KHÔNG wire, DT5G production KHÔNG sửa:**
1. **0 crash-lead**: 4 real ≥15% DD (2014-03/2018-04/2022-01/2026-01) — adaptive chạm defensive state
   CÙNG PHIÊN default=10 (lead=+0). VN crash đi NEUTRAL→raw-CRISIS (enC=25), KHÔNG →raw-BEAR (đường
   user nhắm); enC-shortcut cũng 0 lead vì crash rơi choppy (2018 all CRISIS 2018-05-09; 2022 all 2022-01-04).
2. **Proxy REDUNDANT**: base v3.4b price-derived + nhiễu (raw-CRISIS 713/3130=22.8% ngày, 77% onset
   FALSE=17/22). Fixed dwell = noise-filter hiệu chỉnh đúng mức nhiễu; "giá giảm 3 ngày" là echo trễ
   của chính price đã làm base bearish → 0 info thêm, chỉ cho nhiều 77%-false commit sớm. = lý do THẬT
   `default=10` là robust plateau.
3. **Churn + DD tệ hơn**: +7(primary)..+17(K2=2) transitions, false-panic 2→3, MaxDD V1 −19.8→−22.5%.
4. **Perf âm đều**: V5(Kelly) ΔCAGR primary −0.98pp / aggressive −1.29pp / F2 −0.95pp; V4 −1.09..−1.24pp;
   excess daily t=−0.85..−0.99. V3 LIVE-control unchanged (override isolated đúng).
5. **Bị chính đợt motivating bác**: per-year V5 drag = 2018 −3.32pp, 2024 −1.63pp, **2026 YTD −7.33pp**
   (đợt đang rơi = nơi adaptive HẠI NHẤT). Năm giúp duy nhất 2025 +3.29pp = reshuffle-luck (LOO). 4win/4lose net âm.
6. **DSR/PBO không đạt** — best-of-family excess Sharpe<0, không có gì deflate; không route quant-skeptic.
**Caveat trung thực:** intuition user (bằng chứng ĐỘC LẬP mạnh → commit nhanh) đúng tổng quát; thất bại
Ở ĐÂY vì VNINDEX down-close KHÔNG độc lập với base. Tương lai cần stress signal orthogonal + nhanh hơn giá
(breadth collapse / credit-liquidity stress / intraday volume-spike LEAD price) = chương trình R&D riêng.
**Artifacts:** `mike/agents/Taylor/research/adaptive_persistence_gate_20260723.md` +
`research/adaptive_gate_20260723/` (state_analysis.py, enc_analysis.py, run_ab.py, final_summary.py,
nav_*.csv, out_*.log) — mọi số tái lập từ NAV CSV + base_state.csv.

---
## 2026-07-23 — Signal-search vs DT5G (rate + breadth-momentum + liquidity) = NO-GO (job Taylor_20260723_064214)
Câu hỏi: tìm bộ tín hiệu tốt hơn DT5G (phản ứng qua giá, ~50 phiên) cho tình huống hiện tại
(VNI −13.45% từ đỉnh, lending >10%, spread tín dụng-huy động hẹp ~2pp). **Kết quả: KHÔNG tìm được
gì thắng DT5G trên CẢ 2 tiêu chí (bớt false-alarm VÀ bắt sớm hơn). NO-GO toàn bộ, DT5G không đổi.**
- **Rate signal (Bước 2, `test_rates_regime_signal.py`)**: MOMENTUM>LEVEL đúng, nhưng tín hiệu rate
  mạnh nhất = SBV refi momentum (IC −0.18/−0.19) = ĐÃ là Pillar-A production. Lending momentum
  −0.15 (stale 2023, không live được); deposit-live IC~0 (step-series quá thô). Rate lead 2/10
  crisis → headwind, không phải crisis-timing.
- **Breadth-momentum + liquidity (Bước 3, `agents/Taylor/breadth_liq_momentum_study.py`)**: pre-reg
  16-trial grid. breadth-MOMENTUM SAI DẤU (contrarian/oversold: b_mom40<−0.10 → fwd60 +3.46% ON vs
  +2.54% OFF); lag DT5G 36-53d trên bear thật (2018/2022); false-fire cả 2 benign dip (2014-09,
  2026-01). NAV market-timing overlay proxy 2014-26: Confluence 5.94%/Calmar0.17 < B&H 9.23%/0.20 <<
  **DT5G ref 12.81%/Sharpe0.92/DD−22.0%/Calmar0.58**. Thêm liquidity(S2) vào DT5G làm tệ đi (0.58→0.38).
- **S2 liquidity turn_ratio** = thành phần DUY NHẤT đúng dấu (sep −1.60%) nhưng tự thân yếu (Calmar
  0.14) — đáng chú ý cho R&D tương lai RIÊNG, chưa wire được.
- **Hướng duy nhất còn merit (có điều kiện)**: spread tín dụng-huy động hẹp + market-rate tăng khi
  SBV policy FROZEN = trực giao với mọi thứ production (Pillar-A dormant từ 2023-06). Nhưng không có
  chuỗi LIVE sạch để test → cần user cung cấp feed lending/spread 2024-26 (không tự bịa). Tiền đề,
  chưa phải kết quả.
- **KHÔNG sửa DT5G production dưới bất kỳ hình thức nào trong job này.**

## 2026-07-23 — VN30F futures basis via vnstock: DATA OK (full history) but basis is NOT a leading signal (job Taylor_20260723_073030)
**Data discovery (BUOC1):** vnstock/VCI DOES serve VN30 futures. `Quote(symbol="VN30F1M"/"VN30F2M", source="VCI").history()` → daily OHLCV+volume, **full depth back to 2017-08-10** (VN30 futures launch — 2220 sessions, NOT n=1). VN30 spot ("VN30") from 2016-07-28. Basis computable over the entire 9-yr history. Specific contract codes (VN30F2508) fail; use continuous VN30F1M/VN30F2M. **Open Interest NOT available** (history=OHLCV only; `Trading.price_board` has no OI column — has realtime foreign_buy/sell_volume on futures, not pursued). Script/data: `mike/agents/Taylor/vn30f_basis.csv`.
**Basis stats:** basis_pct=(F−S)/S×100, mean −0.20%, std 0.77%, structural slight discount.
**Signal test (BUOC2) — NEGATIVE:**
- Forward IC (full 2017-2026): spearman(basis, fwd VN30 spot ret) = −0.03/+0.006/+0.037 (h=5/10/20); bp5 = −0.006/+0.030/+0.046. **~0, none significant after multiple-testing.** Basis has NO reliable forward-predictive power.
- Coincident only: 30 worst spot days → basis −0.72% (futures+spot fall together, not leading).
- Episode pre-peak bp5 (10 sess before peak, avg−0.11): 2018 −0.35 / COVID2020 −0.25 / 2022bear −0.60(min−1.04) / 2024 −0.40 → weak discount-before-drop tendency historically, BUT inconsistent (→ zero IC).
- **2026 current episode = OPPOSITE:** bp5 = **+0.02 (contango)** before 05-18 peak; on worst down days futures traded at **PREMIUM** (07-22: +0.59% on the −10.7% spot day). Selloff is **cash/foreign-led, NOT futures-led** → basis gave ZERO warning.
**Verdict:** VN30F basis is NOT a leading indicator for the current decline; no proven historical edge (near-zero IC + fails on the very episode asked about). Data source works w/ full depth → future study possible, but naive basis is a dead end. **NOT wired anywhere; DT5G/production unchanged.**

## 2026-07-23 — LAG (PEAD) weakness: regime-vs-quality decomposition + gate (job Taylor_20260723_131958)
R&D only, wires nothing. LAG-only standalone ledger (5389 signals / 550 trades, 2014-2026), PIT attribution.
Scripts: research/lag_regime_gate/{lag_common,stage1_decomp_ic,stage2_gates,stage3_loo_dsr}.py. Full writeup: research/lag_regime_gate/FINDINGS.md.
- LAG-only baseline: CAGR 16.03% / Sharpe 1.16 / MaxDD -18.3% / Calmar 0.88 (≠ blended V2.4 27%).
- Q2 CORE: surprise IC does NOT die in bad markets — STRONGEST in BEAR (0.125,t4.16) / mild-DD -20..-10 (0.173,t5.95) / falling-6m (0.154,t4.58); WEAKEST in BULL (0.034). What collapses is the LEVEL (BEAR avg +1.96% vs BULL +6.78%), not the ranking. Only DEEP crisis dd<=-20 kills IC (-0.026 n.s.).
- Q4: 2026 decline (avg -0.82% vs +4.6% hist) ≈ 78% REGIME (level compression; DT5G still labeled NEUTRAL/BULL while market fell) + 22% QUALITY (rating>3 tail -2.69%; rating-fail% NOT elevated 39% vs 36-41%).
- Q3 WINNER c4/c5 = half-size LAG in DT5G BEAR/low-neutral: CAGR-neutral (-0.17pp), Sharpe 1.16->1.30, DD -18.3->-15.1%, Calmar 0.88->1.05, improves BOTH IS(0.95->1.08) and OOS, DSR 0.999 (N=10), LOO-robust, 0-VND clean. Rejected: rating<=3 gate IS-NEGATIVE (Sharpe 0.95->0.80); price-trend cut robustly costs ~1.5pp CAGR/yr; combo overfit (worst IS).
- CAVEAT: c4/c5 would NOT have stopped 2026 loss (DT5G slow, entries were state 3/4). Fresh-drawdown protection needs faster price gate that costs return. Current regime 2026-07-23: dd -11.9%, below MA200, RSI 0.30, DT5G NEUTRAL(3) = strongest-IC-but-compressed-level bucket → LAG selection still valid, size down.
- Next: route c4/c5 to quant-skeptic + re-run inside blended V2.4 before any wiring. TRC stays HOLD.

## 2026-07-23 — LAG deep-dive #2: rating-by-regime + continuous-vs-discrete gate (job Taylor_20260723_135623)
Continues Taylor_20260723_131958. Same LAG-only engine, 5,389 PIT events. R&D, wires nothing.
Scripts: research/lag_regime_gate/stage4_rating_by_regime.py, stage5_build_cont_features.py,
stage6_cont_univariate.py, stage7_cont_vs_disc.py. Writeup: FINDINGS2_rating_continuous.md. Pre-reg: PREREGISTER_stage7.md.
- **Q1 (rating gap by regime) — user hypothesis REFUTED**: rating≤3 vs ≥4 return gap is point-estimate
  LARGEST in BULL (+1.53pp) / near-zero in BEAR (−0.03) / FLATTEST in NEUTRAL; NO per-regime gap significant
  (all p>0.10 except early-drawdown dd−10..−5 +2.44pp p=0.022). Rating = binary quality gate, not a
  regime-conditional return tilt → no basis for a NEUTRAL-only rating gate.
- **Q2 (continuous vs discrete) — continuous does NOT beat DT5G c4**: breadth best predicts LAG drift LEVEL
  (IC +0.143) but IS/OOS sign FLIP (−0.049→+0.212) = OOS-only. Within-NEUTRAL breadth split real (+2.19,
  t3.54) but also OOS-only (IS −0.72/OOS +5.33). NAV: disc_c4 CAGR16.63/Sharpe1.33/IS_S1.03↑ beats every
  continuous variant; breadth/combo/smooth FAIL IS (IS_Sharpe<baseline), cont_liq −2.05pp. Only IS-stable
  continuous = roc20<−8 fast-decline (−0.51pp, IS_S0.96) — cheaper fresh-drawdown gate than MA200/6m (−1.5pp)
  but Sharpe gain < c4. Standing candidate UNCHANGED = disc_c4/c5.
- **Q3 (current state 2026-07-23)**: dd −11.9% (19th pctile, not crisis), roc5/10/20 −5.8/−7.7/−8.8% (bottom
  3-5% = very fast decline), liq 0.87× LT-avg (thin), breadth 30.5% >MA200 (Q1, 12th pctile), RSI 0.30. LAG
  drift LEVEL compressed to +0.24% (breadth-Q1)/+0.70% analog (WR46%) but surprise-IC still +0.128 (p0.014,
  ranking intact). roc20=−8.79<−8 → fast-decline gate fires now (DT5G still NEUTRAL(3), doesn't). User right
  about LEVEL (LAG return-thin vs defensive blue-chip here), wrong that signal is dead → size down + keep
  selecting on surprise. TRC also rating-fails → small/cautious. Self-check 0 VND all variants (minNAV +49.6-49.9B).

---
## 2026-07-23 — disc_c4/c5 (LAG half-size in low DT5G) in BLENDED V2.4 → DILUTED, NO-GO wire (job Taylor_20260723_162813)
Follow-up to LAG-only study (Taylor_20260723_131958, skeptic CONFIRMED). Re-ran disc_c4/c5 inside
full V2.4 (BAL+LAG+CAPIT+parking+allocator) via new OFF-default knob `LAG_DISC_STATE` in
`pt_v23_audit_2014.py` (halves LAG_* tier weights in DT5G states {1,2}=c4 / {1}=c5, both LAG passes).
Frozen cache verified:true 14/14, threads=1, self-check 0 VND ×3, §8-compliant EXP_TAG.
**Lệnh:** pin R3 command + `LAG_DISC_STATE={c4|c5}` + `EXP_TAG=discC4|discC5|discC4_control`.

| variant | CAGR | Sharpe | MaxDD | Calmar | IS CAGR/Shrp | OOS CAGR/Shrp/DD/Calm |
|---|---|---|---|---|---|---|
| control(=pin R3) | 27.16% | 1.81 | −18.1% | 1.50 | 23.17/1.59 | 30.91/1.99/−18.1/1.71 |
| c4 | 26.98% | 1.82 | −17.2% | 1.57 | 23.79/1.64 | 29.96/1.95/−16.7/1.79 |
| c5 | 26.84% | 1.81 | −17.2% | 1.56 | 23.64/1.63 | 29.82/1.95/−16.9/1.76 |

**Control reproduces pinned R3 exactly.** Dilution vs LAG-only: Sharpe Δ +0.14→**+0.01** (raw +0.002,
gone); MaxDD Δ +3.2pp→**+0.9pp**; Calmar Δ +0.17→**+0.07**; CAGR Δ −0.17→−0.18pp. **Root cause = allocator
already sets w_LAG=0 in BEAR(2)** (redundant with disc_c4 BEAR-half) + LAG is ½ book + parking/CAPIT
de-risk independently; effective bite ≈ CRISIS-only (16.6% days) on LAG half. Walk-forward asymmetric
(IS CAGR +0.62pp / OOS −0.95pp; DD/Calmar improve both). NAV-level LOO: CAGR edge −0.18pp, small-negative
12/13 drops (not 1-yr driven), i.e. flat-slightly-negative CAGR trade for a small DD shave. DSR of the
*difference* not significant (Δann-SR +0.002, ΔDD within bootstrap band). **Verdict: NO-GO wire** — the
LAG-only win does not survive to portfolio level (allocator already prices the protection). No 2nd
quant-skeptic pass (was conditional on a wire-worthy result). c4≥c5 if ever chosen (pure DD-insurance).
Doc: `mike/agents/Taylor/research/lag_disc_blended/FINDINGS.md`.

---
## 2026-07-24 — Low-Liquidity Discretionary Accumulation playbook (execution mechanism, KHÔNG phải alpha) — job Taylor_20260724_024201
User duyệt (§5 memo `lowliq_execution_playbook_20260724.md`): (a) đổi TV1 tranche 2 (fix 07-27) →
cơ chế **lệnh chờ dai dẳng (resting-bid)**, (b) tổng quát hoá thành playbook + WIRE auto-chèn lệnh
vào plan hằng ngày. **Đây là điều chỉnh THỰC THI (giảm chi phí GD), KHÔNG có edge backtest-able** →
không có bảng metric CAGR/Sharpe; gate là kỷ luật thực thi + audit fill-giá-vs-ceiling + selfcheck.

**Code (thật, không đề xuất):** `trading_bot/discretionary_accumulation.py` (engine thuần) +
`mike/bin/discretionary_accumulation_inject.py` (driver: broker positions LIVE = filled thật + DNSE
quote LIVE = giá/KL phiên gần nhất, KHÔNG BQ §6; chèn `book=DISCRETIONARY_SPECIAL` vào plan atomic) +
`mike/bin/inject_discretionary_orders.sh` (wrapper cron) + `data/trade_plans/discretionary/state_TV1_SpaceX.json`.

**Logic size/phiên:** qty = min(target−filled_broker, floor_lot(cap_pct×adv_ref/limit × opp_boost)).
No-chase: limit ≤ ceiling (bất biến, validate_state raise nếu vi phạm). Opportunistic: turnover phiên
gần nhất ≥ k×adv_ref (k=2) ∧ giá ≤ ceiling → cap ×m (m=2). Dừng khi filled≥target (không mua quá).

**Selfcheck `discretionary_accumulation_selfcheck.py`: 33/33 PASS** — (a) opp trigger đúng điều kiện
(turnover ∧ giá≤ceiling); (b) idempotent 3 lớp (order-id + ticker/book + ledger plan_date), filled
luôn từ broker không cộng dồn ledger; (c) fail-safe thiếu broker/giá/KL → no-op; (d) order V2.4
(CAPIT/BAL/LAG) GIỮ NGUYÊN không bị đụng; (e) đủ target → completed, không chèn.

**Wiring:** DollarBill dispatch là `--bg` async ⇒ chèn ở **bước cron RIÊNG 20:30 ICT** (sau plan ghi,
trước send_plan_report 21:00). **CHƯA CÀI cron** — chờ quant-skeptic verify + user duyệt (chạm lệnh
thật SpaceX). Cron line + đăng ký ở `mike/kb/cron_registry.md`. **hard_expiry (kiểm toán FY2026/đình
chỉ GD) = MANUAL, không auto** (tin pháp lý tương lai) — người set `halted=true`, engine tự dừng.

---

## 2026-07-29 — ⭐ RE-PIN R3 SAU RESTATE DT5G (số pin CHÍNH THỨC hiện hành) — job `Taylor_20260729_155142` + `Taylor_20260729_173621`

**Bối cảnh:** `vnindex_5state_dt5g_live` bị **viết lại lịch sử** (backfill `VNINDEX_PE` 2006+ lan
qua expanding-window — RCA: `mike/agents/Winston/research/dt5g_history_restate_rca_20260729.md`).
101/3.134 phiên (3,22%) đổi nhãn state, lệch tối đa 3 tier. Cùng ngày `ticker_prune` bị
TRUNCATE+rebuild làm **mất 58 mã khỏi toàn bộ lịch sử**. ⇒ Số pin 27,16% (07-22) lỗi thời trong
im lặng, phải re-pin.

### ⭐ SỐ PIN CHÍNH THỨC V2.4 / R3 TỪ 2026-07-29

| | CAGR | Sharpe | MaxDD | Calmar | Final NAV | Universe |
|---|---|---|---|---|---|---|
| **R3 NEUTRAL-only @50B (CHÍNH THỨC)** | **27,60%** | **1,84** | **−17,5%** | **1,58** | **1.041,95B** | MIXED: `universe_pit` (cổng quyết định) + `ticker_prune` (CAPIT pool/maturity) |
| *(SUPERSEDED)* pin 2026-07-22 | 27,16% | 1,81 | −18,1% | 1,50 | 998,09B | như trên, vintage 07-22 (**đã mất**) |

**Δ = +0,44pp CAGR. ĐÂY KHÔNG PHẢI THAY ĐỔI MÔ HÌNH** — lệnh pin **nguyên văn**, không đổi một
tham số nào. Toàn bộ delta là **vintage dữ liệu**.

### Phân rã 3 chân (thiết kế tách được nguyên nhân)

| bước | ΔCAGR | nguyên nhân | cô lập sạch? |
|---|---|---|---|
| 27,16 → 27,63 (chân A) | **+0,47pp** | trôi dữ liệu thường 07-22→07-28 (6 ngày, **chưa** restate) | — (2 vintage khác nhau) |
| 27,63 → 27,99 (chân C) | **+0,36pp** | **restate DT5G thuần** — chân C = bản sao chân A, tráo **đúng 1 file** `vnindex_5state_dt5g_live.parquet` | ✅ **SẠCH** |
| 27,99 → **27,60** (chân B) | **−0,39pp** | trôi 07-28→07-29 **+** `ticker_prune` −58 mã | ❌ **GỘP 2 CÚ SỐC, không tách được** |
| **tổng 27,16 → 27,60** | **+0,44pp** | | |

⚠️ **Hai cảnh báo bắt buộc khi trích dẫn:**
1. **KHÔNG viết "−0,39pp = trôi dữ liệu"** — chân C→B gộp 2 nguyên nhân, job này không tách được
   (quant-skeptic nêu đúng đây là điểm yếu duy nhất). Chỉ chân A→C (+0,36pp) là cô lập sạch.
2. **Tổng +0,44pp là tổng của 3 hiệu ứng LỚN HƠN NÓ và ngược dấu nhau** (+0,47 / +0,36 / −0,39).
   Nếu chỉ chạy 1 chân "cũ vs mới" sẽ kết luận nhầm "gần như không đổi". Không có gì bảo đảm lần
   sau 3 hiệu ứng cũng bù nhau.

**Hiệu ứng single-path (quan trọng cho mọi rerun sau này):** Δ per-year lớn gấp **~21 lần** Δ
headline và rơi vào năm **KHÔNG** bị restate (2021: A→C **+3,46pp**, C→B **−8,34pp**, cả 2 đều
0 phiên restate) — vốn mang sang từ 2020 rồi gộp lãi. ⇒ **Không thể khoanh vùng "chỉ rerun mấy
năm bị ảnh hưởng"**; restate làm bẩn toàn bộ đường NAV từ điểm chạm trở đi.

### Lệnh pin (KHÔNG ĐỔI so với 07-22)

```bash
cd /home/trido/thanhdt/WorkingClaude && source ./wc_env.sh
BQ_LOCAL_CACHE=data/bq_cache BQ_CACHE_THREADS=1 NAV_TOTAL_B=50 ETF_LIQ=custompitg BASKET_WT=namecap \
BASKET_SELECT=yieldcombo PARK_STATES="3:0.7" AUDIT_END=2026-06-19 \
$DNA_PYEXE pt_v23_audit_2014.py v23a none postbull 0 edge
```
(`UNIVERSE_SRC` để mặc định = `pit`. Chạy verify thêm `EXP_TAG=<tag>` để **không đè** canonical CSV — §8.)

### AS-OF DATA VINTAGE

- `run_date`: 2026-07-29T19:28Z→19:35Z (backtest); full re-sync `ticker` 17:37Z→19:27Z
- `cache_dir`: `data/bq_cache` — full re-sync toàn bộ 14 bảng cùng ngày 2026-07-29
- `manifest.verified`: **true** · `verified_at`: **2026-07-29T19:27:45Z** · **14/14 bảng OK**
- `snapshot`: **`data/bq_cache_asof20260729_postrestate/`** (ĐÓNG CỨNG, bản sao THẬT 2,0GB —
  **không** hardlink: `sync_bq_cache.py` ghi `to_parquet` đè inode nên hardlink sẽ hỏng lặng lẽ)
- `reproducible`: **CHỈ TỪ SNAPSHOT** — BQ time-travel đã tắt, `ticker`/`ticker_prune` bị
  TRUNCATE+rebuild mỗi ngày ⇒ chạy lại trên live BQ ngày khác **KHÔNG** tái lập được con số này.

| bảng | rows | max_time | md5 (16 ký tự đầu) |
|---|---|---|---|
| `vnindex_5state_dt5g_live` | 3.136 | 2026-07-29 | `371b79941d685954` |
| `vnindex_5state_tam_quan_v34b_clean` | 6.333 | 2026-07-29 | `2646553d23b441f4` |
| `ticker` | 3.493.441 | 2026-07-29 | `2de5ec9412f5e3dd` |
| `ticker_prune` | 755.751 | 2026-07-29 | `6849d5557218f475` |
| `universe_pit_q` | 3.494.415 | 2026-07-29 | `edc917d05fce0538` |
| `ticker_financial` | 66.906 | 2026-07-29 | `5d836b11948bbf62` |
| `fa_ratings_8l` | 52.966 | 2026-07-29 | `2ad86b94411e1359` |

### Verify (đã chạy, ĐẠT)

1. `[selfcheck BAL] cash-flow identity max err = 0 VND; final NAV identity err = 0 VND` — LAG y hệt.
2. `[universe_pit] coverage OK: 3107 phiên >= ticker 3107 phiên` — fail-safe coverage gate qua.
3. Recompute độc lập từ CSV (`extract_peryear.py`): **FULL 27,60% / IS 23,45% / OOS 31,51%** — khớp
   chính xác bản in. OOS > IS.
4. Cache `verified:true` 14/14 bảng trước khi chạy (không phải override thủ công).

**Log:** `data/g7_restate_repin/legB_new0729.log` · resync `.../full_resync_ticker_0730.log`.
**CSV:** `data/v23_golive_audit_2014_now_matpostbull_shrink0_edge_etfliqcustompitg_wtnamecap_exp_g7_legB_new0729_univpit.csv`
(18.496 dòng). Canonical `..._wtnamecap.csv` **KHÔNG bị đụng**.
**Báo cáo đầy đủ:** `mike/agents/Taylor/research/r3_repin_post_restate_20260729.md`.

### CÁI GÌ KHÔNG ĐỔI

- **Lỗi fidelity `liq<=0` vẫn MỞ** ⇒ 27,60% là chân **fill-lạc-quan**; khoảng kỳ vọng trung thực
  **[~27,6%; ~31,3%]**, anchor DD **~−30%** (bootstrap 5th-pct), **KHÔNG phải −17,5%**.
- Nhãn **MIXED-universe** giữ nguyên (`CAPIT_POOL_SOURCE` + ADV cap vẫn cố ý ghim `ticker_prune`).
  Riêng breadth-decoupling guard của DT5G đã cutover sang `universe_pit` 07-29 (commit `8f95895`,
  ảnh hưởng **0 phiên** lên state cuối).
- Kết luận định tính DT5G không đổi: **51 transitions trước và sau restate** — gate bảo hiểm,
  không phải return-enhancer.
- Verdict các ablation cùng vintage (c4/c5 LAG, depgate, Q-sleeve, momentum-deals…) **không cần
  rerun** — chúng là delta-based, so cùng vintage vẫn hợp lệ (quy tắc #3).

### quant-skeptic — **CONFIRMED (high)**, `mike/logs/verify_20260729_193906.log`

Reviewer **tái lập độc lập cả 3 chân từ CSV** (A 27,63/23,22/31,80 · B 27,60/23,45/31,51 ·
C 27,99/23,48/32,27 — khớp đến 2 chữ số thập phân), **và** tái lập độc lập phân bố state + số
transitions thẳng từ `vnindex_5state_dt5g_live.parquet` trong snapshot đóng cứng (489/241/1924/422/60,
51 transitions — khớp chính xác). Xác nhận lệnh trong `leg.sh` **byte-identical** với lệnh pin
registry (không có knob nào đổi ngầm), md5 snapshot khớp, không có look-ahead (`STATE_TABLE` =
`vnindex_5state_dt5g_live`, zero hit `profit_*`/`O1W..O2Y`/`Pattern_*_3Y`/`_center_`).

**Killer objection (ĐÃ ghi vào cảnh báo #1 ở trên):** chân C→B gộp 2 cú sốc không tách được ⇒
trích dẫn "−0,39pp = trôi dữ liệu" là overclaim. Không làm mất hiệu lực số pin (headline,
self-check, phân bố state đều đã verify độc lập) — reviewer khuyến nghị **duyệt** ghi SUPERSEDED.

**Việc treo reviewer đề xuất (CHƯA làm):** (a) khi `ticker_prune` ổn định, chạy chân tách sạch
drift-vs-co-rổ (giữ `ticker_prune` cố định, chỉ đẩy cửa sổ ngày); (b) **`flock` + `tmp`+`os.replace`
cho `sync_bq_cache.py`** — lần này tránh được va chạm với cron 23:45 ICT là do **may** (thứ tự ghi
manifest), không phải do thiết kế (vi phạm `coding_guidelines` §5); (c) rerun base-rate
P(NEUTRAL→BEAR/CRISIS) trên chuỗi DT5G đã restate (101 ngày đổi tier).

---

## 2026-07-31 — CAPIT SIZING BASE A/B (10 leg) — NGHIÊN CỨU, **CHƯA WIRE**

Job `Taylor_20260731_094324` (nối `_085810`). Doc: `mike/agents/Taylor/research/capit_sizing_backtest_20260731.md`.
Pre-reg: `research/capit_sizing_PREREG_20260731.md`. **N_trials = 10** (pre-reg 6 + 4 leg thêm).
Snapshot đóng cứng `data/bq_cache_asof20260729_postrestate`, NAV_TOTAL_B=50, ETF_LIQ=custompitg,
BASKET_WT=namecap, BASKET_SELECT=yieldcombo, PARK_STATES=3:0.7, AUDIT_END=2026-06-19, threads=1, `$DNA_PYEXE`.
Runner `data/capit_sizing_20260731/run_leg.sh` (env `CAPIT_SIZE_BASE`), log cùng thư mục.
**10/10 EXIT=0, self-check cash-flow identity = 0 VND cả BAL+LAG.**
Control `cash` tái lập ĐÚNG pin R3 cả 4 chỉ tiêu: 27,60% / 1,84 / −17,5% / 1,58.

| base | CAGR | Sharpe | MaxDD | Calmar | IS 14-19 | OOS 20-26 |
|---|---|---|---|---|---|---|
| `cash` (baseline=pin R3) | 27,60% | 1,84 | −17,5% | 1,58 | 23,38% | 28,49% |
| `idle` | 27,92% | 1,85 | −17,4% | 1,60 | 23,68% | 28,59% |
| `booknav` (= công thức LIVE) | 27,34% | 1,82 | −18,0% | 1,52 | 22,37% | 28,76% |
| `nav:0.10` | 26,72% | 1,79 | −17,3% | 1,54 | 22,79% | 27,37% |
| `nav:0.20` | 27,25% | 1,82 | −17,3% | 1,57 | 23,11% | 27,94% |
| `idlecap:0.30` | 27,53% | 1,83 | −17,7% | 1,55 | 23,32% | 28,20% |
| `park:0.25` | 27,69% | 1,84 | −17,5% | 1,58 | 23,49% | 28,42% |
| `park:0.50` | 27,99% | 1,86 | −17,9% | 1,57 | 23,60% | 28,87% |
| `navsize:0.25` | 27,30% | 1,83 | −17,5% | 1,56 | 22,90% | 28,23% |
| `navsize:0.40` | 27,90% | 1,86 | −18,0% | 1,55 | 23,22% | 29,00% |

**Kết luận**: (1) cả họ chỉ trải 1,27pp CAGR / 0,08 Calmar ⇒ cơ sở sizing CAPIT **không phải đòn bẩy
tầng danh mục** (15 sự kiện/12 năm); (2) chỉ `idle` qua cổng pre-reg, biên +0,02 Calmar = nhiễu ⇒
**KHÔNG đủ căn cứ đổi spec đã pin**; (3) bỏ conviction-scaling là thiệt hại rõ duy nhất (`nav:0.10`
−0,88pp, âm cả IS lẫn OOS) ⇒ `state_size` mang thông tin thật; (4) công thức **LIVE `booknav` yếu
nhất họ về rủi ro** (Calmar 1,52 / MaxDD −18,0% / IS −1,01pp) — lẫn hiệu ứng cấu trúc 1-sổ, xem doc §5.
**Đề xuất (chưa wire)**: `navsize:0.25` = `state_size × 25% NAV tổng` — không thắng baseline
(−0,30pp CAGR) nhưng chặn hai đuôi bệnh lý (E17 chỉ vào 0,7% NAV vì hết tiền; `booknav` từng nhắm
54,5% NAV) và tốt hơn cái đang chạy live ở mọi chỉ tiêu rủi ro. Funding: cho bán custom30V, dose-
response Calmar phẳng 1,57–1,60 ⇒ vô hại; loại trước các tên trùng rổ CAPIT (16,7%).
**CỔNG CÒN THIẾU**: `bin/verify_finding.sh` (quant-skeptic) + DSR trên N=10 + đối chiếu trần %ADV thật.

## 2026-07-31 — CAPIT sizing: 4 cổng wire (job Taylor_20260731_111654)
Follow-up verdict quant-skeptic CONFIRMED (`logs/verify_20260731_105431.log`) cho job
`Taylor_20260731_094324`. Doc: `mike/agents/Taylor/research/capit_sizing_wire_gate_20260731.md`.
Snapshot: `data/bq_cache_asof20260729_postrestate` (cùng vintage re-pin R3 07-29), NAV_TOTAL_B=50,
ETF_LIQ=custompitg, BASKET_WT=namecap, BASKET_SELECT=yieldcombo, PARK_STATES=3:0.7,
AUDIT_END=2026-06-19, threads=1, $DNA_PYEXE. Runner `data/capit_sizing_20260731/run_leg.sh`.

**N_trials = 13** (10 leg job trước + 3 leg navsize 0.15/0.30/0.35 job này). 13/13 EXIT=0,
self-check cash-flow identity 0 VND cả BAL+LAG.

| base | CAGR | Sharpe | MaxDD | Calmar | IS 14-19 | OOS 20-26 |
|---|---|---|---|---|---|---|
| `cash` (baseline pin R3) | 27,60% | 1,84 | -17,5% | 1,58 | 23,38% | 28,49% |
| `navsize:0.15` | 26,66% | 1,79 | -17,3% | 1,54 | 22,74% | 27,35% |
| `navsize:0.25` | 27,30% | 1,83 | -17,5% | 1,56 | 22,90% | 28,23% |
| `navsize:0.30` | 27,54% | 1,84 | -17,6% | 1,56 | 23,00% | 28,61% |
| `navsize:0.35` | 27,74% | 1,85 | -17,6% | 1,57 | 23,11% | 28,85% |
| `navsize:0.40` | 27,90% | 1,86 | -18,0% | 1,55 | 23,22% | 29,00% |
| `booknav` (ĐANG LIVE) | 27,34% | 1,82 | -18,0% | 1,52 | 22,37% | 28,76% |

- **DSR = 1,0000 mọi leg nhưng KHÔNG thông tin** — tương quan họ 0,982-0,998 ⇒ DSR đo Sharpe của
  V2.3A, không đo lựa chọn sizing. ~~**PBO (CSCV S=16, 12.870 combo) = 0,732 CAO** ⇒ cấm chọn theo
  thứ hạng backtest; bác `idle` (leg duy nhất qua cổng pre-reg job trước) và `navsize:0.40`.~~
  ⚠️ **SUPERSEDED 2026-07-31 (cùng ngày)** bởi mục **`## 2026-07-31 — CAPIT SIZING: ROBUSTNESS-CHECK
  PBO ⇒ DỪNG, KHÔNG WIRE`** (cuối file): PBO **không ổn định theo đặc tả (0,073–0,814)**, đặc tả
  neo-sự-kiện cho 0,073 (ngược chiều). **ĐỪNG trích 0,732 như một cổng đã qua** — và do đó 2 kết
  luận "bác `idle`"/"bác `navsize:0.40`" ở dòng này KHÔNG còn căn cứ PBO (lý do bác `idle` còn lại
  chỉ là stress washout sâu S3, xem mục mới).
- **Trần %ADV thật KHÔNG binding** ở NAV fleet hiện tại (1,823 tỷ): util median 1,6%, max 21,1%
  (E4 2018-05-28), 0/15 sự kiện vượt. Khả thi tới NAV fleet **~8,6 tỷ** (worst event) / ~23,6 tỷ
  (p10) / ~117,8 tỷ (median). Ở mức sổ 50 tỷ của backtest thì 4/15 sự kiện vượt cho MỌI leg kể cả
  baseline — hiện tượng quy mô, không phải lỗi riêng navsize.
- **Stress washout sâu** (phơi nhiễm = số thật đọc từ TX, chỉ đường giá là giả lập): độ rộng giữa
  công thức ở mẫu lịch sử chỉ 0,46pp nhưng ở kịch bản -30% cắt lỗ tại đáy = **3,86pp (x8,4)**.
  Xếp hạng ĐẢO: `idle` -10,65% và `cash` -10,51% là TỆ NHẤT; `navsize:0.25` -7,16%; `booknav` LIVE
  -7,64%. Đuôi phơi nhiễm max: `cash` 35,05% NAV / `idle` 35,52% / `navsize:0.25` 23,87%.
- **Đính chính job trước**: cột "%NAV cash" §2 (max 87,4%) là MỤC TIÊU `wt`, không phải phần khớp
  lệnh thật (max thật 35,05%). Kết luận định tính không đổi.
- **Giới hạn**: ở 5/15 sự kiện engine triển khai như nhau bất kể `wt` (CAPIT là tier duy nhất tranh
  vốn) ⇒ backtest ƯỚC LƯỢNG THẤP hiệu ứng cắt đuôi thật của navsize khi chạy live.
- **Kết luận**: `navsize:0.25` (= state_size x 25% NAV tổng) ĐỦ ĐIỀU KIỆN đề xuất wire — lý do là
  tính xác định + tốt hơn công thức đang chạy live, **KHÔNG** phải hiệu năng (-0,30pp CAGR vs
  baseline). Kèm gate quy mô: NAV fleet > ~8,6 tỷ thì chạy lại đối chiếu ADV. CHƯA implement/commit.

---

## 2026-07-31 — CAPIT SIZING: ROBUSTNESS-CHECK PBO ⇒ **DỪNG, KHÔNG WIRE** (supersede kết luận mục trên)

**Job** `Taylor_20260731_151958` (re-dispatch của `_121454` chết trắng tay, log 0 byte).
**Báo cáo**: `mike/agents/Taylor/research/capit_sizing_pbo_robustness_20260731.md`.
**Script**: `mike/agents/Taylor/job_20260731_151958_{pbo_episode,pbo_event15,diag}.py` (+ `.log`).
**Nguồn**: 13 audit CSV `data/v23_golive_audit_2014_now_*_exp_capsz_*_univpit.csv` (T=3106 phiên,
2014-01-03 → 2026-06-19) — KHÔNG chạy lại backtest, cùng nguồn/quy ước mục `CAPIT SIZING BASE A/B`.

### PBO KHÔNG ỔN ĐỊNH theo đặc tả — 0,073 đến 0,814

| đặc tả (đều hợp lệ về phương pháp) | PBO | median OOS-rank IS-best |
|---|---|---|
| calendar CSCV S=8 (70 tổ hợp) | 0,8143 | 5,5/13 |
| calendar CSCV S=32 (40.000 mẫu từ 601.080.390) | 0,7360 | 5,0/13 |
| ~~calendar CSCV S=16 — con số wire-gate đang trích~~ | ~~0,7319~~ | 5,0/13 |
| episode-run (5 run khác-baseline) | 0,6000 | 6,0/13 |
| **event-anchored, 15 sự kiện CAPIT thật (C(15,7)=6435)** | **0,0726** | **13,0/13** |
| event-anchored bootstrap 20.000 lần | 0,0736 | 13,0/13 |

Biên độ **0,07–0,81 phủ toàn dải quyết định, cắt ngang ngưỡng 0,5 theo CẢ HAI chiều** ⇒ con số
0,732 trong mục trên **KHÔNG đủ tư cách làm cổng** §Quy chuẩn 5. Không đặc tả nào là chuẩn tắc.

### Chẩn đoán (bác giả thuyết "PBO thấp là hiện vật mẫu")
- 13/15 cửa sổ sự kiện dương, chỉ 2 âm (E6 −5,4%, E17 −9,2%) ⇒ objection gốc (mẫu không có washout
  thất bại sâu) VẪN NGUYÊN. Nhưng tương đối thì `idle` thua `cash` ở **5/15** sự kiện.
- Spearman(Sharpe cửa sổ sự kiện, phơi nhiễm) = **−0,121** ⇒ PBO thấp **KHÔNG** do "càng to càng thắng".
- Leave-best-out: bỏ 1/2/3 sự kiện đóng góp lớn nhất → PBO 0,145 / 0,240 / **0,327**, leg thắng IS
  đổi `idle`→`cash` ⇒ PBO=0,073 mỏng, do vài sự kiện gánh (mẫu hình reshuffle-luck §Quy chuẩn 5).
- Phản chứng tiền đề reviewer: số khối RỖNG = **0/8, 0/16, 0/32** (không phải 4/16) — vì NAV đã lệch
  thì lệch mãi, 90,3% phiên có ≥1 leg khác baseline.

### Xếp hạng Sharpe CHỈ trong cửa sổ 15 sự kiện (nơi công thức sizing có tác dụng)
`idle` 2,4801 (1) · `cash` 2,3857 (4) · **`booknav` LIVE 2,2851 (10)** · **`navsize:0.25` 2,2721 (11)**
· `navsize:0.15` 2,2153 (13). ⇒ `navsize:0.25` **dưới** công thức đang live (ngược toàn mẫu 1,8259
vs 1,8159). Chênh 0,013 SR/945 quan sát = **trong nhiễu**, KHÔNG chứng minh chiều ngược lại.

### QUYẾT ĐỊNH
**KHÔNG implement, KHÔNG commit thay đổi production.** Điều kiện dừng của dispatch đã kích hoạt
(PBO tụt dưới đúng đặc tả reviewer yêu cầu + `navsize:0.25` không còn rõ ràng tốt hơn).
CAPIT giữ nguyên `booknav`; 5 mã đang giữ thật (SAB/SIP/VNM/PVT/NCT) không bị đụng.
`golive_recommend_v23.py` / `trading_rules.json` / `kb/current_ops.md` **không sửa 1 dòng**.

**Còn đứng vững sau khi bỏ hết lập luận PBO** (2 căn cứ độc lập, không dùng PBO):
(1) stress washout sâu S3 — độ rộng ×8,4 (0,46→3,86pp), `idle` TỆ NHẤT −10,65%, `navsize:0.25`
−7,16% vs `booknav` −7,64%; (2) tính xác định (sàn 6,25% / trần 25% NAV vs 0,7%→35% NAV hiện tại).
3 phương án trả user: **A** giữ `booknav` · **B** wire `navsize:0.25` (chỉ được trình là "thiết kế
xác định + phòng thủ đuôi", CẤM trình kèm PBO như cổng đã qua) · **C** chờ thêm mẫu (~10 năm, loại).

---

## 2026-08-01 — CAPIT QUALITY-EXIT (rớt sàn chất lượng giữa kỳ hold) ⇒ **KHÔNG WIRE, giữ hold 60 phiên** — job `Taylor_20260801_073610`

**Câu hỏi (dispatch Mike, từ `kb/projects/capit-sizing-bug-0721.md`):** khi 1 vị thế CAPIT rớt dưới
sàn chất lượng của chính bộ lọc CAPIT SAU khi mua (ca thật NCT/SAB đợt washout 07-20) — nên giữ đủ
60 phiên hay bán sớm? So (a) baseline / (b) exit ngay / (c) exit sau K kỳ xác nhận / (d) trim 50%.

**Điều kiện:** snapshot `data/bq_cache_asof20260729_postrestate` (cùng vintage số pin R3 hiện hành),
`BQ_CACHE_THREADS=1`, NAV 50B, `AUDIT_END=2026-06-19`, `$DNA_PYEXE`. Nguồn (tra
`kb/data_registry/` trước): sàn chất lượng + giá = `ticker_prune` (CAPIT pool CỐ Ý còn ghim
`ticker_prune`, chưa cutover `universe_pit` ⇒ nhất quán production); 8L = `fa_ratings_8l` (phủ
2014-07-09→); regime = `vnindex_5state_dt5g_live`.

**Mẫu thật, không nguỵ trang:** **14 sự kiện CAPIT** (2014-05-09 → 2026-03-10), **85 vị thế mã-cấp**
(cặp BAL/LAG tương quan ~1 ⇒ N hiệu dụng ~45-50), **11 sự kiện** là nơi luật thực sự hành động.

### Kết quả tầng vị thế (lưới 24 ô, `data/capit_qexit_20260801/strategy_grid.csv`)
Baseline (a) = **+19,34%** lợi suất cost-weighted/vị thế. **MỌI ô ≤ baseline, không ô nào dương.**
(b) exit K=1 **−6,64pp** · (c) K=5 phiên −5,65pp · (c) K=20 phiên −2,87pp · (d) trim50 K=1 −3,32pp ·
(d) trim50 K=20 −1,43pp · (b) 8L>3 −0,28pp · **`floornf` (chỉ ROE_Min5Y/ROIC5Y) = no-op 0/85**.

### Ba phát hiện cơ chế (giá trị bền nhất)
1. **"Rớt sàn" trong cửa sổ hold = 100% do FSCORE.** 0/85 vi phạm `ROE_Min5Y>=0,12 ∧ ROIC5Y>=0,10`;
   37/85 (43,5%) vi phạm `FSCORE>=6`. FSCORE = Piotroski đo *biến động YoY* → lật theo quý, là nhiễu.
2. **Cờ đến SAU cú giảm, TRƯỚC cú hồi.** Nhóm bị cờ giữ tới hết hạn +13,72% (vs không cờ +22,81%) —
   cờ chọn đúng nửa yếu — nhưng **bán tại ngày cờ chỉ được +2,72% ⇒ bỏ lại 11,0pp**; giá đi tiếp có
   lợi ở 23/37 ca. Đuôi bất đối xứng: MWG E8 −45,4pp, GIL E8 −42,6pp, TNG E15 −37,2pp; ô tốt nhất +1,35pp.
3. **(c) "N kỳ liên tiếp" theo QUÝ là bất khả thi về cấu trúc**: hold 60 phiên ≈ 1 kỳ công bố ⇒ N≥2
   quý **đồng nhất với (a)**. Chỉ xác nhận theo PHIÊN (K) cài được — và K dài → thiệt hại nhỏ dần
   (dấu vân tay của nhiễu).

### Kết quả tầng danh mục (engine V2.4/R3 đầy đủ, 5 leg)
**5/5 `EXIT=0`, self-check cash-flow + NAV identity = 0 VND cả 2 sổ. Control tái lập ĐÚNG pin R3
27,60% / 1,84 / −17,5% / 1,58.**

| Leg | CAGR | Sharpe | MaxDD | Calmar | ΔCAGR |
|---|---|---|---|---|---|
| ctrl (a) `off` | **27,60%** | **1,84** | −17,5% | **1,58** | — |
| (b) `floor:1:1.0` | 27,25% | 1,82 | −17,5% | 1,55 | −0,35pp |
| (d) `floor:1:0.5` | 27,43% | 1,83 | −17,5% | 1,57 | −0,17pp |
| (c) `floor:20:1.0` | 27,44% | 1,83 | −17,5% | 1,57 | −0,16pp |
| (b) `r8l:1:1.0` | 27,60% | 1,84 | −17,5% | 1,58 | −0,00pp |

**`MaxDD −17,5%` GIỐNG HỆT ở cả 5 leg** ⇒ luật KHÔNG mua được bảo hiểm rủi ro nào để bù CAGR mất đi;
không có đánh đổi return-vs-risk để cân nhắc.

### Độ tin cậy — nói thẳng phần yếu
- Tầng vị thế: sign test 11 sự kiện **p=0,549 (KHÔNG có ý nghĩa về TẦN SUẤT)**; bằng chứng nằm ở ĐỘ
  LỚN: bootstrap-theo-sự-kiện 10k → Δ **−4,05pp, CI90% [−7,32; −1,33], P(Δ>0)=0,001**; LOO **0/14 đổi dấu**.
- Tầng danh mục: **per-year LOO KHÔNG bền** — (b) tổng Δ theo năm −2,24pp nhưng **riêng 2025 −8,86pp**
  (bỏ 2025 ⇒ hoà/dương); (c) K=20 tổng Δ theo năm **+0,16pp**, ngược dấu ΔCAGR compound; **2021 luật
  LÃI +7,94pp** (cơ chế *tái triển khai* vốn thoát sớm vào bull, không phải cờ chọn đúng mã). Đúng
  khuôn mẫu "1-2 năm gánh hết hiệu ứng = reshuffle-luck" (§Quy chuẩn 5) — lần này nó bác **độ tin cậy
  của con số ÂM**. ⇒ **KHÔNG trích −0,35pp CAGR như hằng số.**
- Walk-forward IS/OOS **bỏ qua có chủ ý**: 14 sự kiện chia 6/8 thì mỗi nửa không kết luận được gì hơn
  tổng thể; LOO-theo-sự-kiện là công cụ đúng cho n nhỏ và đã chạy đủ (bài học 07-31: không ép chia block).
- **N_trials = 28** (24 ô panel + 4 leg engine). **Không ô nào dương ⇒ không có gì để chọn ⇒ DSR/PBO
  không áp dụng** (là cổng cho cấu hình sắp deploy; ở đây khuyến nghị là KHÔNG deploy).
- Khiếm khuyết quy trình đã ghi nhận: **chưa pre-register** trước khi nhìn số (khác job 07-31 có
  `capit_sizing_PREREG`); lưới metric × K mở rộng SAU khi thấy `floornf` không bắn.

### QUYẾT ĐỊNH
**GIỮ NGUYÊN production: hold cố định 60 phiên, KHÔNG cơ chế quality-exit.** Knob `CAPIT_QEXIT`
(`pt_v23_audit_2014.py`) + kwarg `quality_exit_dates` (`simulate_holistic_nav.py`) cài **env-gated,
mặc định `off`/`None` = production byte-identical** (control tái lập đúng pin R3 là bằng chứng chạy
thật, không phải đọc code). 0 file production đổi hành vi; 5 mã CAPIT đang giữ thật không bị đụng.

**Đối chiếu ca NCT/SAB (07-20, NGOÀI mẫu vì > `AUDIT_END`):** cả hai **không hề mất chất lượng** —
ROE_Min5Y/ROIC5Y đạt, **8L rating vẫn ≤3**; rớt sàn CHỈ vì FSCORE (NCT 3, SAB 5). Đúng dạng 37 ca
nhiễu ⇒ base rate nói **đừng bán** (kỳ vọng thiệt ~11pp).

**Điều nên nhớ:** khi ai đó nói "mã X rớt sàn chất lượng rổ CAPIT", câu hỏi đầu tiên là **"rớt leg
nào?"** — FSCORE = nhiễu kế toán quý; chỉ ROE/ROIC nhiều năm mới là chất lượng, và leg đó **chưa từng
bị phá** trong 12 năm cửa sổ hold CAPIT.

**Đề xuất quant-skeptic verify** (mẫu nhỏ + kết luận dựa vào độ lớn chứ không phải tần suất).
Báo cáo đầy đủ: `mike/agents/Taylor/research/capit_quality_exit_20260801.md`.
Log/CSV: `data/capit_qexit_20260801/` (`strategy_grid.csv`, `holdings_panel.csv`, `event_rollup.csv`,
`qx_*.log`).

## 2026-08-01 — FSCORE làm ENHANCER cho custom30V (yieldcombo) ⇒ **NO-GO, KHÔNG WIRE** — job `Taylor_20260801_131833`

**Lead được test** (mở từ IC PANEL 8L, mục 2026-06-21): *"FSCORE robustly thêm marginal TRONG gate
(+0,031 pooled) — ứng viên enhancer selection, CHƯA test trong custom30V"*. Nay **đã test đúng bài
và ĐÓNG**: âm ở tier quyết định (NAV danh mục).

**Config** = lệnh pin R3 hiện hành (mục `2026-07-29 RE-PIN R3`) **nguyên vẹn**, chỉ thêm
`EXP_TAG`/`AUDIT_EXP_TAG` để output rơi vào tên non-canonical (coding_guidelines §8):
`BQ_LOCAL_CACHE=data/bq_cache_asof20260729_postrestate BQ_CACHE_THREADS=1 NAV_TOTAL_B=50
ETF_LIQ=custompitg BASKET_WT=namecap BASKET_SELECT=yieldcombo PARK_STATES="3:0.7"
AUDIT_END=2026-06-19  $DNA_PYEXE data/fscore_c30v_20260801/engine_fsx.py v23a none postbull 0 edge`

**Harness hợp lệ**: ctrl `fsctrl` tái lập số pin R3 **tuyệt đối** — CAGR **27,600%** / Sharpe
**1,843** / MaxDD **−17,463%** / Calmar **1,580** (pin: 27,60/1,84/−17,5/1,58). Self-check
**0 VND × 2 (BAL+LAG) trên 17/17 leg**. Module audit OFF == production (`members_identical=True,
levels_max_abs_diff=0.0`). `fsctrl2` (chạy lại ctrl sau khi vá thêm nhánh placebo) = delta 0,000
mọi cột ⇒ 11 leg chạy trước bản vá vẫn hợp lệ. PIT audit 1.440 ô: `rows_effective_after_d=0`,
`stale_pick=0`; FSCORE coverage rổ 99,9%.

**N_trials = 11** biến thể thật (tiebreak K=5/10/20 · blend w=0,1/0,2/0,4/0,8/2,0 · wtilt
T=0,3/0,6/0,9) + 4 leg placebo (hoán vị NGẪU NHIÊN cùng dải K=10, seed 1-4) + 1 ctrl lặp.
N độc lập = **48 kỳ rebalance** (46-47 kỳ có swap), KHÔNG phải 1.440 ô hay 3.107 phiên.

**Δ CAGR (pp) vs ctrl — engine tier, OOS là trọng tài:**

| leg | Full | IS 2014-19 | OOS 2020+ | | leg | Full | IS | OOS |
|---|---:|---:|---:|---|---|---:|---:|---:|
| tieb_k05 | −0,22 | −0,52 | +0,07 | | blend_w080 | +0,06 | −0,83 | +0,96 |
| tieb_k10 | +0,07 | −0,59 | +0,72 | | blend_w200 | −0,57 | −1,38 | +0,24 |
| tieb_k20 | +0,09 | −0,44 | +0,61 | | wtilt_t030 | +0,08 | +0,07 | +0,08 |
| blend_w010 | +0,14 | +0,02 | +0,25 | | wtilt_t060 | −0,19 | +0,20 | −0,56 |
| blend_w020 | −0,03 | +0,02 | −0,08 | | wtilt_t090 | −0,11 | +0,31 | −0,51 |
| blend_w040 | −0,03 | −0,42 | +0,36 | | *placebo s1-s4* | *−1,09…+0,03* | *−0,87…−0,26* | *−1,59…+0,33* |

**Kết luận: KHÔNG biến thể nào thắng cả 2 nửa ở mức phân biệt được với nhiễu.** Hai leg dương cả
2 nửa (`blend_w010` +0,02/+0,25; `wtilt_t030` +0,07/+0,08) là hai leg **liều nhỏ nhất**, biên độ
= 0,07–0,25 lần sd placebo. Bốn lý do độc lập:
1. **Placebo null**: `tieb_k10` vs 4 seed ngẫu nhiên — Δ**IS** z=−0,27, **hạng 3/5** (2 seed ngẫu
   nhiên còn tốt hơn FSCORE thật); ΔOOS z=+1,77 hạng 1/5 nhưng n=4 ⇒ p≥0,20. Đảo ngẫu nhiên ở
   đường cắt tự nó tốn **−0,60pp Full** (phí churn) — đó là mốc so đúng, không phải 0.
2. **Dose-response ngược dấu, bù trừ nhau**: blend IS đơn điệu GIẢM theo w (+0,02→−1,38); wtilt IS
   TĂNG theo T (+0,07→+0,31) nhưng OOS GIẢM (+0,08→−0,51). Tín hiệu thật cho dose-response
   **cùng dấu** ở cả 2 nửa.
3. **Ngược chiều phơi nhiễm**: rổ = 33,0% NAV trong IS vs 19,8% OOS ⇒ cải thiện thật phải lộ ra
   MẠNH HƠN ở IS; quan sát ngược lại (IS âm / OOS dương) ⇒ path noise.
4. **Tier vị thế mâu thuẫn tier engine + phân rã swap giết nhân quả**: `tieb_k10` ở tier rổ thắng
   cả 2 nửa (basket +1,88pp Full) nhưng engine IS lật −0,59pp; và ở **OOS**, các mã FSCORE THÊM
   VÀO chạy **kém hơn** các mã nó LOẠI RA (−1,24pp, hit 40%, t=0,92 toàn kỳ) — lãi OOS ở engine
   **không đến từ chọn mã tốt hơn**. `blend_w080` OOS +0,96pp: bỏ riêng năm 2021 ra → **−0,70pp**.

**DSR/PBO KHÔNG chạy** (skill §12: khuyến nghị là "không đổi gì", không có config nào được chọn
để deploy). **quant-skeptic không bắt buộc** (kết quả âm, không đề xuất đổi production).
Production `custom_basket.py` / `pt_v23_audit_2014.py` / `rating_8l.py`: `git status` **sạch**.

**Vì sao IC +0,037 (job Taylor_20260801_082823) không chảy vào NAV**: mặt cắt rộng ≠ biên của một
lát cắt hẹp đã lọc; FSCORE là số nguyên 0-9 nên hoà điểm rất phổ biến trong dải quanh đường cắt;
rổ chỉ 26% NAV ⇒ pha loãng ~4 lần; và phí đảo danh mục (−0,60pp theo placebo) ăn hết phần còn
lại. FSCORE giữ nguyên chỗ nó có ích: trục 2/12 trong `core_score()` + gate `FSCORE>=6` trong
`capit_basket()` (tái xác nhận GIỮ NGUYÊN cùng ngày).

Báo cáo đầy đủ: `mike/agents/Taylor/research/fscore_custom30v_enhancer_20260801.md`.
Log/CSV: `data/fscore_c30v_20260801/` (`SELFCHECK.log`, `tier1_basket_metrics.csv`,
`tier1_swap_decomp.csv`, `tier2_engine_metrics.csv`, `tier2_peryear.csv`, `tier2_loo.csv`,
`eng_*.log` 17 leg, `patch_fsx.py`/`analyze_*.py`).

---

## 2026-08-02 — BÁC BỎ "look-ahead giá điều chỉnh trong PE" + A/B NAV custom30V — job `Taylor_20260802_054825`

**Kết luận 1 câu:** `tav2_bq.ticker.PE/PB/PCF` đã ở **cơ sở `Price` thô, point-in-time ĐÚNG**;
"phép sửa" nhân thêm `Price/Close` do job `Taylor_20260802_042110` đề xuất là **ĐƯA look-ahead
VÀO**, và nếu áp vào selector custom30V thì **làm XẤU R3 −1,70pp CAGR**. **KHÔNG sửa
`custom_basket.py`. Số pin R3 27,60% và IC 1/PE +0,125 GIỮ NGUYÊN.**

### (a) Bằng chứng cơ sở dữ liệu (quyết định — A/B chỉ là hệ quả)

| phép thử (BQ, 2014-01-01→2021-12-31) | `X/Price` hằng số trong kỳ báo cáo | `X/Close` hằng số |
|---|---|---|
| `PE` (1.419.351 dòng / 23.067 cặp ticker×kỳ) | **93,1%** (TB 1,22 giá trị/kỳ) | 11,0% (TB 17,8) |
| `PB` (1.104.345 dòng / 17.944 cặp) | **94,6%** | 12,6% |
| `PCF` (cùng mẫu) | **86,9%** | 20,3% |

Đối chiếu tay: VNM 2015-06-30 `Price`=113.000 / `PE`=18,116 ⇒ EPS hàm ý 6.237,5 = **đúng**
`Σ(NP_P0..P3)/OShares`=6.237,5 (`ticker_financial` 2015Q1); từ `Close`=32.510 sẽ ra 1.795 (vô lý).
FPT 2015-06-30: 46.400/10,900 = 4.256,9 = `NP_ttm/OShares`. (Phần dư ~7% kỳ không hằng số = `OShares`
đổi giữa kỳ, không phải giá.)

### (b) A/B NAV custom30V trên snapshot ĐÓNG CỨNG (cùng vintage cả 2 chân)

Lệnh = **lệnh pin R3 nguyên văn**, chỉ thêm `EXP_TAG` (§8) và biến `BASKET_PEADJ`:
```bash
cd /home/trido/thanhdt/WorkingClaude && source ./wc_env.sh
[BASKET_PEADJ=1] BQ_LOCAL_CACHE=data/bq_cache_asof20260729_postrestate BQ_CACHE_THREADS=1 \
NAV_TOTAL_B=50 ETF_LIQ=custompitg BASKET_WT=namecap BASKET_SELECT=yieldcombo PARK_STATES="3:0.7" \
AUDIT_END=2026-06-19 EXP_TAG=peadj_ctrl|peadj_on $DNA_PYEXE pt_v23_audit_2014.py v23a none postbull 0 edge
```

| leg | công thức yield | CAGR | Sharpe | MaxDD | Calmar | Final NAV | IS 2014-19 | OOS 2020+ | self-check |
|---|---|---|---|---|---|---|---|---|---|
| **A — ctrl (production)** | `AVG(1/PE)`, `AVG(1/PCF)` | **27,60%** | **1,84** | **−17,5%** | **1,58** | **1.041,95B** | 23,45% | 31,51% | 0 VND BAL+LAG |
| B — `BASKET_PEADJ=1` | `AVG(1/(PE×Price/Close))` | 25,90% | 1,78 | −18,6% | 1,39 | 881,89B | 20,88% | 30,69% | 0 VND BAL+LAG |
| **Δ (B−A)** | | **−1,70pp** | −0,06 | **+1,1pp xấu** | **−0,19** | **−160,06B** | −2,57pp | −0,82pp | |

- **Chân A tái lập CHÍNH XÁC số pin 07-29** — 27,60 / 1,84 / −17,5 / 1,58 / NAV 1.041,95B / 18.496
  dòng, và recompute độc lập `extract_peryear.py` ra **FULL 27,60% / IS 23,45% / OOS 31,51%**, khớp
  từng chữ số với mục "RE-PIN R3 SAU RESTATE DT5G". ⇒ harness sạch, Δ đo được là thật.
- **Xấu đi đồng thời trên CẢ 4 trục** + **11/13 năm xấu hơn** (chỉ 2015 +2,26pp và 2021 +8,49pp khá
  hơn; bỏ 2021 ra thì khoảng cách còn rộng hơn) ⇒ **KHÔNG phải nhiễu**, khác hẳn pattern
  PE-2006-2008 hôm 07-29.
- Cả 2 chân chạy `BQ_CACHE_THREADS=1` trên **cùng** snapshot `bq_cache_asof20260729_postrestate`
  ⇒ Δ **không** lẫn vintage. Cache là lớp DuckDB-trên-parquet (thực thi SQL cục bộ), không phải
  cache theo chuỗi SQL ⇒ query đổi vẫn đọc đúng vintage đóng cứng.
- ⚠️ **A/B này KHÔNG phải bằng chứng về CHIỀU ĐÚNG** — một look-ahead có thể làm đẹp *hoặc* làm xấu
  backtest tuỳ nó tương quan thế nào với return. Bằng chứng quyết định là (a); (b) chỉ định lượng
  **cái giá** của việc làm sai. (Cơ chế xấu đi: `F` lớn ⇔ mã sẽ chia cổ tức/thưởng NHIỀU về sau
  ⇒ nhân vào làm yield nhỏ đi ⇒ đẩy TỤT hạng đúng nhóm đó.)

### (c) R3 có phụ thuộc custom30V không — ĐỌC CODE XÁC NHẬN (không giả định)

**CÓ.** `ETF_LIQ=custompitg` → `pt_v23_audit_2014.py:199-205` bật `_IS_CUSTOM` → `custom_basket.build_pit(...)`
với `BASKET_SELECT=yieldcombo` → `_yield_piv("PE")` + `_yield_piv("PCF")`. Đây chính là rổ parking
NEUTRAL custom30V mà KB mô tả "+7,4pp Full". Nên A/B trên `_yield_piv` **đo thẳng vào R3**, không
phải một nhánh phụ.

### (d) Việc CÒN MỞ (không tự sửa — chạm production)

- **`rating_8l.py:521-524` (`_pe_adj_factor`) đang thực hiện đúng phép nhân sai này** kèm comment sai
  "PE_stored = Close_adj/EPS". Tác động **LIVE ≈ 0** (hôm nay `Price≈Close` ⇒ hệ số ≈1) và bảng
  `fa_ratings_8l` là snapshot **ghi nối tiếp từng ngày** (mỗi dòng viết khi hệ số ≈1) nên lịch sử
  chưa nhiễm; **rủi ro thật = bất kỳ lần rebuild lịch sử nào**. Gỡ 3 dòng này = **thay đổi
  production**, cần user duyệt + quant-skeptic ⇒ **ĐỀ XUẤT, chưa phải quyết định.**
- `rating_8l.py` `ps` tự tính = `Close × OShares / Revenue_ttm` (Close **đã điều chỉnh** × OShares
  **kỳ hiện hành**) — cùng họ vấn đề, chiều ngược lại, **chưa đo tác động**.

**Artifact:** `data/peadj_ab/{legA_ctrl.log,legB_peadj.log}` · CSV
`data/v23_golive_audit_2014_now_matpostbull_shrink0_edge_etfliqcustompitg_wtnamecap_exp_peadj_{ctrl,on}_univpit.csv`
(canonical `..._wtnamecap.csv` **KHÔNG bị đụng**) · báo cáo
`mike/agents/Taylor/research/pe_priceadj_refutation_ab_20260802.md`.
**N_trials = 1** (một A/B đã khai báo trước, không sweep). Không tính DSR/PBO vì **không có đề xuất
wire nào** — khuyến nghị là GIỮ NGUYÊN production.

---

## 2026-08-02 — ⭐ RE-PIN R3 SAU KHI TÁCH VAI CƠ SỞ GIÁ (Price vs Close) TRONG custom30V — job `Taylor_20260802_141725` + `Taylor_20260802_150945`

**SỐ CHÍNH THỨC MỚI: CAGR 27,24% / Sharpe 1,81 / MaxDD −18,4% / Calmar 1,48 / Final NAV 1.006,33B.**
Thay cho 27,60% / 1,84 / −17,5% / 1,58 (pin 07-29). **KHÔNG phải đổi mô hình, KHÔNG phải đổi vintage
dữ liệu** — lần này là **SỬA LOOK-AHEAD THẬT trong code**: số cũ cao hơn vì lỗi.

### Lỗi được sửa (2 commit, 2 tầng)

| Commit | File | Lỗi | Đường LIVE? |
|---|---|---|---|
| `ebeacad` | `custom_basket.py` | `Close` (điều chỉnh hồi tố) ghép với đại lượng PIT thô (`Volume_3M_P50`, `OShares`) ở 2 vai **cross-sectional** (chọn rổ + trọng số), trong khi chính file đó đã dùng đúng `COALESCE(Price,Close)` cho ADV — tự mâu thuẫn | backtest |
| `be6b976` | `custom30_history.py` | **Publisher** của `tav2_bq.custom30v_8l` dùng `mcap` (= chân LỢI SUẤT) làm **TRỌNG SỐ công bố** | **CÓ — chạy mỗi phiên** |
| `2c098c1` | — | self-check 2 chiều + knob `BASKET_PRICE_BASIS` (`split` = production, `legacy` = rollback 1 chữ) | — |

Cơ chế: hệ số `Close/Price` phụ thuộc sự kiện quyền **SAU** ngày t và khác nhau theo mã (median
0,219 năm 2007 → 1,000 năm 2026) ⇒ **sắp lại thứ tự cross-section bằng thông tin tương lai**.
Bằng chứng: `Trading_Value == Volume * Price` tái lập **100,0%** số dòng mọi năm 2010-2026 (n~850k);
`Volume * Close` chỉ 1,1-69,8%.

### A/B NAV (bước 4) — `data/basis_ab_20260802/run_leg.sh`

Đúng **1 biến** (`BASKET_PRICE_BASIS`), snapshot đóng cứng `data/bq_cache_asof20260729_postrestate`
(= đúng vintage số pin 07-29), `BQ_CACHE_THREADS=1`, `$DNA_PYEXE`, lệnh pin R3 nguyên văn.

| | CAGR | Sharpe | MaxDD | Calmar | Final NAV | self-check |
|---|---|---|---|---|---|---|
| **legA `legacy`** (tiền-sửa, đối chứng) | **27,60%** | **1,84** | **−17,5%** | **1,58** | **1.041,95B** | 0 VND (BAL+LAG) |
| **legB `split`** (bản sửa = production) | **27,24%** | 1,81 | −18,4% | 1,48 | 1.006,33B | 0 VND (BAL+LAG) |
| **Δ (fix − cũ)** | **−0,36pp** | −0,03 | −0,9pp | −0,10 | −35,6B | |

**legA khớp số pin 07-29 TUYỆT ĐỐI cả 5 chỉ tiêu** ⇒ A/B hợp lệ, engine tất định, −0,36pp là chênh
lệch thật do bản sửa. IS 2014-19: 23,45% → **23,81%** (+0,36). OOS 2020-26: 31,51% → **30,46%** (−1,05).

**Δ per-year KHÔNG quy kết được** (đã kiểm dose-response): năm Δ âm lớn nhất (2025, −6pp) lại là năm
mức lỗi ~0 (`Close≈Price`) ⇒ về cơ chế **không thể** do cơ sở giá; `corr(dose,Δ)=+0,347` (n=13, không
ý nghĩa). Đây là **single-path carry** — đúng hiện tượng bản re-pin 07-29 đã ghi. Headline −0,36pp
hợp lệ (A/B contemporaneous 1 biến); **phân rã theo năm thì không**. Dose-response ở tầng CƠ CHẾ thì
sạch: **4,60 mã/rebal đổi ở cửa sổ cũ vs 1,50 gần đây**.

### DSR (bước 6)
`N_trials = 1` — khôi phục tính đúng đắn, **không** dò tham số. DSR = 1,000000 cả 2 chân; ép stress
N=199 (toàn họ tìm kiếm V2.4) vẫn ≥ 0,9995. Câu hỏi data-mining **moot**: bản sửa làm số **XẤU ĐI**,
tức ngược hướng data-mining. Không báo PBO (1 bản sửa, không phải chọn giữa nhiều biến thể).

### Tác động LIVE (bước 5)
Rổ 30 mã tại rebal hiện hành 2026-05-05: **THÀNH VIÊN KHÔNG ĐỔI (0/30)** ⇒ **không phát sinh mã
mua/bán**. Chỉ lệch trọng số: **Σ|Δw| = 1,6526pp**, lớn nhất **ACB +0,478pp**, 18/30 mã có
`Close/Price ≠ 1,00`, 4 mã ghim trần 10% (CTG/BID/VCB/VHM) không đổi. Chân tiền-sửa tái lập **bảng
`custom30v_8l` đang publish** tới 5 chữ số thập phân (ACB 0,038783 vs 0,03878) ⇒ chẩn đoán neo vào
artifact THẬT. Rebal kế tiếp **2026-08-05** dựng lại toàn bộ trên cơ sở đã sửa.

### Gate
quant-skeptic **CONFIRMED (high)** — `mike/logs/verify_20260802_151136.log`. Reviewer **tự chạy lại**
cả 2 self-check, `extract_peryear.py` trên CSV thô (khớp tới từng chữ số), và 1 truy vấn BQ độc lập.

### Giới hạn PHẢI đọc kèm
1. ~~**−0,36pp là CẬN DƯỚI về độ phủ.**~~ → **ĐÃ ĐÓNG 2026-08-02** (job `Taylor_20260802_154231`
   chạy mô phỏng, `Taylor_20260802_161942` đọc kết quả + viết kết luận).
   **Với ĐÚNG cấu hình R3 production, −0,36pp là số ĐẦY ĐỦ; khoảng cách CAPIT-membership = 0,00pp.**
   ⚠️ **Đọc kỹ LÝ DO** — 0,00pp KHÔNG phải "đã đo và ra xấp xỉ 0", mà vì **R3 (mặc định
   `CAPIT_BEAR_OVERFLOW=0`) KHÔNG HỀ ĐỌC bảng `custom30v_8l`**: đường dẫn đọc duy nhất
   (`pt_v23_audit_2014.py:1214 _c30v_asof`) nằm TRỌN trong nhánh `if CAPIT_BEAR_OVERFLOW and ...`
   (dòng 1203), cờ mặc định OFF (dòng 105). Bất biến, không phải trùng số ngẫu nhiên.
   Xem mục **"2026-08-02 — ĐÓNG KHOẢNG CÁCH CAPIT-MEMBERSHIP"** cuối file.
2. Lỗi fidelity `liq<=0` **VẪN MỞ** ⇒ khoảng kỳ vọng trung thực vẫn đọc kèm, **anchor DD ~−30%**
   (bootstrap 5th-pct), **không phải −18,4%**.
3. **KHÔNG đụng** `lag_liquidity_filter.py:100` — `Volume_3M_P50*Close` ở đó là 1 trong **5 điểm**
   giữ bất biến parity live==sim có chủ đích; sửa 1/5 sẽ phá bất biến trong im lặng. Job riêng.
4. Cùng họ lỗi, **chưa sửa vì là script audit/nghiên cứu** (không production):
   `basket_concentration.py:28`, `basket_scheme_concentration.py:23`,
   `custom30_core_select_audit.py:101`, `v4final_lib.py:103`.

Báo cáo đầy đủ: `mike/agents/Taylor/research/basket_price_basis_ab_20260802.md`.

---

## 2026-08-02 — ĐÓNG KHOẢNG CÁCH CAPIT-MEMBERSHIP (giới hạn #1 của bản re-pin R3) — job `Taylor_20260802_154231` (chạy) + `Taylor_20260802_161942` (đọc kết quả, viết kết luận)

**KẾT LUẬN: khoảng cách = 0,00pp. Số pin R3 GIỮ NGUYÊN `27,24% / 1,81 / −18,4% / 1,48 /
1.006,33B` — KHÔNG đổi một chữ số nào.**

⚠️ **LÝ DO mới là phần quan trọng, đừng chép mỗi con số 0,00pp:** đây **KHÔNG phải** "đo được một
chênh lệch rồi nó xấp xỉ 0". Đây là **BẤT BIẾN CƠ CẤU** — cấu hình R3 production **không đọc**
bảng `custom30v_8l`, nên nội dung bảng đó (dựng bằng cơ sở giá cũ hay đã sửa) **không thể** ảnh
hưởng tới số R3, dù chênh lệch đầu vào lớn tới đâu.

### Khoảng hở cần đóng là gì (nhắc lại)
Bản re-pin R3 (mục ngay trên) sửa look-ahead cơ sở giá trong `custom_basket.py` + `custom30_history.py`,
đo được **−0,36pp** (27,60% → 27,24%). Nhưng A/B đó chỉ đổi cơ sở giá ở **đường dựng rổ trực tiếp**;
còn **1 kênh thứ hai** chưa phủ: `pt_v23_audit_2014.py:1214` (`_c30v_asof`) đọc **THÀNH VIÊN** rổ từ
**bảng đã publish** `tav2_bq.custom30v_8l` cho nhánh **CAPIT** — mà bảng ấy trong A/B vẫn là bảng dựng
bằng cơ sở **CŨ**. Vì vậy −0,36pp khi đó phải ghi là **CẬN DƯỚI**. Đây đúng là *killer objection*
quant-skeptic nêu. Mục này đóng nó.

### Bằng chứng 1 — CƠ CẤU (đọc code, mạnh nhất)
`custom30v_8l` chỉ được đọc ở **ĐÚNG 1 chỗ** trong toàn engine (`grep -n "_c30v_asof\|custom30v_8l"
pt_v23_audit_2014.py` → 3 hit: định nghĩa dòng 121/124, gọi dòng 1214):

```
105:  CAPIT_BEAR_OVERFLOW = os.environ.get("CAPIT_BEAR_OVERFLOW", "0") == "1"   # MẶC ĐỊNH OFF
1203: if CAPIT_BEAR_OVERFLOW and len(golden) < CAPIT_OVERFLOW_MIN:
1214:     vmems = _c30v_asof(d)          # <-- lần đọc DUY NHẤT, nằm TRỌN trong nhánh trên
```

⇒ R3 production chạy với `CAPIT_BEAR_OVERFLOW` mặc định **OFF** ⇒ dòng 1214 **không bao giờ thực thi**
⇒ bảng không được đọc ⇒ **gap ≡ 0,00pp theo cấu trúc**, không phụ thuộc dữ liệu.

### Bằng chứng 2 — NEGATIVE CONTROL (thực nghiệm: làm bảng RỖNG hẳn)
Overlay cache: symlink toàn bộ snapshot pin `bq_cache_asof20260729_postrestate`, **chỉ thay đúng 1
file** `custom30v_8l.parquet`.

| Chân | `custom30v_8l` đầu vào | md5 CSV kết quả | CAGR | Final NAV |
|---|---|---|---|---|
| **legB `split`** (số pin R3) | bảng gốc trong snapshot | `51a1ec0f…` | **27,2438%** | 1.006,325830B |
| **nc — bảng RỖNG** (`data/bq_cache_ov_c30v_empty/`) | **0 dòng** | `51a1ec0f…` | **27,2438%** | 1.006,325830B |
| **fix — membership ĐÃ SỬA** (`data/bq_cache_ov_c30v_fix/`) | **1.440 dòng**, cơ sở `split` | `51a1ec0f…` | **27,2438%** | 1.006,325830B |

**Ba chân BYTE-IDENTICAL** (`md5sum` trùng khít, không chỉ trùng ở chỉ tiêu tổng hợp mà trùng **toàn
bộ 3.107 dòng DAILY + 10.750 dòng TX**). Sharpe 1,807656 / MaxDD −18,4094% / Calmar 1,479883 /
self-check `final_nav_identity_err_vnd` = **0,0 VND** cả BAL lẫn LAG ở cả 3 chân.

**Đầu vào THẬT SỰ khác nhau** (chống phản bác "chạy trùng 1 cấu hình 2 lần"):
- overlay `empty` = **0 dòng** vs overlay `fix` = **1.440 dòng** (4.025 B vs 21.073 B trên đĩa);
- overlay `fix` khớp **CHÍNH XÁC** `data/c30v_regen_split.csv` (đã verify bằng so khớp DataFrame), và
  **KHÁC** `data/c30v_regen_legacy.csv`;
- legacy vs split lệch **346/1.613 dòng thành viên**, `max|Δweight| = 0,0656` — chênh lệch đầu vào
  **rất lớn**, mà đầu ra **không nhúc nhích một VND nào**.

### Bằng chứng 3 — POSITIVE CONTROL (bật cờ lên thì bảng CÓ tác dụng thật)
Nếu thiếu bước này, negative control ở trên vô nghĩa (không phân biệt được "bất biến thật" với
"đường ống hỏng / overlay không được đọc"). Chạy lại đúng 2 chân trên nhưng **`CAPIT_BEAR_OVERFLOW=1`**:

| Chân (cờ **BẬT**) | CAGR | Sharpe | MaxDD | Calmar | Final NAV |
|---|---|---|---|---|---|
| `pc_ovf_oldtable` (bảng cơ sở CŨ) | **29,0938%** | 1,8606 | −18,409% | 1,5804 | 1.204,606B |
| `pc_ovf_fixtable` (bảng ĐÃ SỬA) | **29,0749%** | 1,8520 | −18,409% | 1,5793 | 1.202,418B |
| **Δ (fix − cũ)** | **−0,0188pp** | −0,0086 | 0,0pp | −0,0010 | −2,188B |

⇒ Hai chân **KHÁC nhau** (md5 khác: `c6d56907…` vs `58208ffa…`) ⇒ đường ống overlay **hoạt động
thật**, engine **thực sự đọc** bảng khi cờ bật. Vậy việc 3 chân R3 trùng byte ở Bằng chứng 2 là
**bất biến thật của cấu hình R3**, không phải artifact.

**⚠️ 29,09% / 29,07% CHỈ LÀ SỐ THAM CHIẾU CỦA MỘT CẤU HÌNH KHÔNG DÙNG — TUYỆT ĐỐI KHÔNG trích dẫn
lẫn với số R3 hiện hành.** Ý nghĩa duy nhất: **nếu tương lai** có ai bật `CAPIT_BEAR_OVERFLOW=1`
thì cơ sở giá của bảng **mới bắt đầu** ảnh hưởng, và ảnh hưởng đó đo được là **−0,019pp CAGR**
(nhỏ hơn 1 bậc so với −0,36pp của kênh dựng rổ trực tiếp). Con số này **chưa** qua quant-skeptic
và **chưa** là kết quả được pin — chỉ là tài liệu tham khảo cho job tương lai.

### Self-check (bước 5)
`extract_peryear.py` (đúng công cụ dùng suốt saga) chạy trực tiếp trên CSV thô, `$DNA_PYEXE`:

```
basis_legB_split      FULL 27.24%  IS 23.81%  OOS 30.46%
nc_c30v_empty         FULL 27.24%  IS 23.81%  OOS 30.46%
fix_c30v_membership   FULL 27.24%  IS 23.81%  OOS 30.46%
```
Per-year trùng khít cả 13 năm. **Khớp tuyệt đối số pin 27,24% / IS 23,81% / OOS 30,46%.** Chân đối
chứng `basis_legA_legacy` vẫn tái lập **27,60% / 1,8428 / −17,463% / 1,5805 / 1.041,95B** ⇒ engine
tất định, bộ CSV không bị lẫn.

### Gate quant-skeptic (bước 6) — KHÔNG chạy lại, có lý do
Số cuối cùng **không đổi một chữ số** (27,24% / 1,81 / −18,4% / 1,48) so với bản đã được
quant-skeptic **CONFIRMED (high)** (`mike/logs/verify_20260802_151136.log`). Mục này **không đề xuất
thay đổi production nào**, không đổi tham số, không wire gì mới — chỉ **đóng một luận cứ** (biến
"cận dưới" thành "đầy đủ, có lý do cơ cấu"). Bằng chứng lại thuộc loại **cơ học, tự kiểm chứng
được trong vài giây** (`md5sum` 3 file + `grep -n` 3 dòng code), không phải suy luận thống kê cần
phản biện. ⇒ Không thuộc diện bắt buộc gate. **Nếu sau này có ai bật `CAPIT_BEAR_OVERFLOW=1` để
dùng thật thì bắt buộc gate lại** — lúc đó số 29,07% mới rời khỏi diện tham chiếu.

### Tệp bằng chứng (giữ làm audit trail)
- `data/v23_golive_audit_..._exp_nc_c30v_empty_univpit.csv` (negative control, bảng rỗng)
- `data/v23_golive_audit_..._exp_fix_c30v_membership_univpit.csv` (membership đã sửa)
- `data/v23_golive_audit_..._exp_pc_ovf_oldtable_univpit.csv` / `..._exp_pc_ovf_fixtable_univpit.csv`
  (positive control, cờ BẬT)
- `data/c30v_regen_legacy.csv` / `data/c30v_regen_split.csv` (2 bản regen bảng theo 2 cơ sở giá)
- `data/bq_cache_ov_c30v_empty/` + `data/bq_cache_ov_c30v_fix/` — **GIỮ**, không xoá: mỗi thư mục chỉ
  ~4 KB/~21 KB dữ liệu thật (phần còn lại là symlink tới snapshot pin, **không** tốn ~2 GB), và là
  bằng chứng DUY NHẤT chứng minh negative/positive control chạy trên đầu vào khác nhau thật
  (coding_guidelines §8 — artifact audit-trail, không phải script chạy nhầm được).

---

## 2026-08-02/03 — HAI BẢN SỬA FIDELITY THANH KHOẢN LAG (`liq<=0` fail-closed + cơ sở giá ADV) — job `Taylor_20260802_163657` → kết luận lại ở `Taylor_20260802_175754`

> ### ⚠️ ĐỌC TRƯỚC — quant-skeptic chấm **INCONCLUSIVE**, KHÔNG có số pin mới nào ra đời từ mục này
> `mike/logs/verify_20260802_173456.log`. **KHÔNG được trích 31,32% / 32,71% làm cơ sở kỳ vọng**
> ở bất kỳ đâu. Pin R3 chính thức **VẪN LÀ 27,24%** (mục 2026-08-02 RE-PIN). Mục này ghi lại một
> phép đo hợp lệ về mặt cơ học nhưng **chưa giải thích được về mặt kinh tế** — xem "Verdict" dưới.
> Bản viết đầu tiên của mục này (soạn TRƯỚC khi có verdict) từng kết luận "chân trung thực =
> 32,71%"; **kết luận đó SAI và đã bị gỡ** — không phải vì số tính sai, mà vì nó trả lời nhầm câu hỏi.

**Bối cảnh:** hai lỗi fidelity ĐỘC LẬP trong nhánh thanh khoản sổ LAG, tách khỏi saga Price/Close
(khác tầng: đây là *khả năng khớp lệnh*, không phải *chọn rổ/định giá*).
Báo cáo: `mike/agents/Taylor/research/liq_fidelity_and_adv_basis_20260802.md` ·
Incident: `mike/kb/incidents/2026-08/2026-08-02-lag-liquidity-fidelity-two-fixes.md`

**Hai việc này có số phận KHÁC NHAU — đừng gộp** (đây chính là chỗ bản viết đầu bị lẫn):

| | Bản sửa code | Mặc định engine | Trạng thái |
|---|---|---|---|
| **Việc 1** `LIQ_ZERO_BLOCK` | GIỮ (logic đúng) | **`""` = TẮT (opt-in)** | ⏸️ TREO — Δ +4,08pp chưa phân rã cơ chế |
| **Việc 2** `LAG_ADV_BASIS` | GIỮ | **`"price"` = BẬT** | ✅ Merge trên căn cứ RIÊNG (point-in-time + parity live) |

- **Việc 1** — `LIQ_ZERO_BLOCK` (`pt_v23_audit_2014.py`). Mã `Volume_3M_P50<=0`/không đo được ADV
  thì **KHÔNG mua được** (engine gốc: bỏ qua trần ⇒ mua trọn size 1 phiên). Logic ĐÚNG và đường
  LIVE thật sự đã chặn nhóm này ở **cả 2 tầng** từ 07-21 (tín hiệu `lag_filter_illiquid` +
  executor `cap_lag_orders`). **NHƯNG mặc định giữ TẮT**: bật cờ này là toàn bộ nguồn của Δ
  +4,08pp đang bị chấm INCONCLUSIVE ⇒ để mặc định BẬT thì mọi backtest sau này mặc nhiên mang Δ
  chưa phân rã vào số của nó — "wire" số NAV bằng cửa sau. ⇒ **Chấp nhận một độ lệch fidelity ĐÃ
  BIẾT, ĐÃ ĐO (cận trên +4,08pp) giữa engine và live**, cố ý, cho tới khi phân rã xong. Bật lại:
  `LIQ_ZERO_BLOCK=lag` (có tag filename `_liqzblag`).
- **Việc 2** — cơ sở giá ADV `Close` → `COALESCE(Price, Close)`, sửa **ĐỒNG THỜI 3 điểm**
  (`lag_liquidity_filter.py` SQL · `trading_bot/due_diligence.py:adv_vnd` · `pt_v23_audit_2014.py`
  `liq_lag`) để giữ bất biến *trần live == trần đã mô phỏng*. Căn cứ: `Volume_3M_P50` là số lượng
  CP THÔ — `Trading_Value == Volume × Price` khớp **100% số dòng**; `Close` đã điều chỉnh hồi tố ⇒
  vừa sai độ lớn vừa look-ahead. Knob `LAG_ADV_BASIS=close` giữ lại để tái lập lịch sử.
  **Mặc định BẬT (`"price"`)** trên căn cứ ĐỘC LẬP với mọi con số NAV: (a) gỡ look-ahead đúng
  cùng logic đã CONFIRMED cho PE/ps/`custom_basket` cùng ngày; (b) **đường LIVE đã dùng `price`**
  (`due_diligence.adv_vnd`) ⇒ nếu hoàn nguyên riêng engine về `close` thì **phá bất biến
  *trần live == trần đã mô phỏng*** — engine sẽ đo một ràng buộc mà sổ live không hề chịu.
  quant-skeptic **không nêu phản đối riêng nào cho Việc 2**: cả 2 check FAIL đều trỏ về Δ
  +4,08/+4,11pp của Việc 1 (xem "Verdict" dưới). Tác động live thật đo được = **0 lệnh đổi**.

  ⚠️ **HỆ QUẢ PHẢI BIẾT — chạy engine mặc định KHÔNG còn tái lập số pin 27,24%.** Mặc định nay
  gắn tag `_advprice` và ra **28,86%** (chân L2). Pin R3 chính thức 27,24% đo trên cơ sở `close`
  ⇒ muốn tái lập pin phải **`LAG_ADV_BASIS=close`**. Tag filename khác nhau nên **không thể đè**
  CSV canonical (coding_guidelines §8 OK). **Việc re-pin R3 sang cơ sở `price` là món NỢ, CHƯA
  LÀM** — 28,86% chưa qua cổng re-pin riêng của nó và **không được coi là pin**.

### A/B 4 chân — snapshot đóng cứng `bq_cache_asof20260729_postrestate` (ĐÚNG vintage số pin), threads=1

| Chân | `LIQ_ZERO_BLOCK` | `LAG_ADV_BASIS` | CAGR | Sharpe | MaxDD | Calmar | NAV cuối | IS 14–19 | OOS 20+ |
|---|---|---|---|---|---|---|---|---|---|
| **L0** đối chứng | off | close | **27,24%** | 1,81 | −18,4% | 1,48 | 1.006,33B | 23,81% | 30,46% |
| L1 chỉ Việc 1 | lag | close | 31,32% | 1,88 | −18,8% | 1,67 | 1.490,21B | 24,67% | 37,75% |
| L2 chỉ Việc 2 | off | price | 28,86% | 1,90 | −17,8% | 1,62 | 1.178,01B | 27,09% | 30,48% |
| **L3 cả hai** | lag | price | **32,71%** | **1,95** | −19,1% | **1,71** | 1.699,09B | 27,22% | 37,96% |

**L0 tái lập số pin hiện hành CHÍNH XÁC** (kể cả NAV cuối) ⇒ A/B hợp lệ; không tái lập được thì
mọi kết luận L1/L2/L3 vô hiệu. Self-check **0 VND** cả BAL+LAG ở **CẢ 4 chân**; coverage
`universe_pit` OK 3107/3107; `extract_peryear.py` recompute độc lập khớp chính xác cả 4 chân.

⚠️ **Δ KHÔNG cộng tuyến tính** (+4,08 + 1,62 = 5,70 > 5,47 thực đo): hai bản sửa **giao thoa**
(cùng tác động lên khả năng/tốc độ fill sổ LAG) ⇒ **phải chạy L3 thật**, cấm cộng L1+L2.

### Per-year LOO trên Δ — dương 13/13 ở CẢ BA cặp
Việc 1 `+2,59…+5,54pp` · Việc 2 `+0,86…+1,98pp` (rất ổn định) · cả hai `+4,01…+6,76pp`.
Không phép nào đảo dấu ⇒ **không do 1–2 năm carry**. (Mức *tuyệt đối* vẫn phụ thuộc 2021 nặng ở
**mọi** chân — đặc tính sẵn có của R3, không phải của hai bản sửa.)

### DSR / PBO / bootstrap trên L3 (`data/liqadv_ab_20260802/annex_L3.py`, wrapper §8)
ann-SR **1,871**; **DSR = 1,0000** mọi N (232 CSV / 120 / 200). PBO family-level **0,4430** —
nói về **cả họ tìm kiếm 232 CSV**, KHÔNG phải về hai bản sửa fidelity **N=1** này (sửa lỗi, không
chọn config thắng ⇒ không có multiple-testing để deflate). Bootstrap circular-block L=21:
CAGR 5th-pct **22,2%** (med 33,0%); MaxDD 5th-pct **−30,2%**; **P(DD<−30%) = 5,2%**.

⇒ **ANCHOR DD GIỮ NGUYÊN ~−30%**, KHÔNG dùng −19,1% làm kỳ vọng. Điểm ước lượng MaxDD xấu đi nhẹ
(−18,4% → −19,1%) là ĐÚNG KỲ VỌNG: sổ LAG chạy nhiều vốn hơn trong nhóm **mua được thật** thì cũng
ăn drawdown thật hơn — fidelity, không phải suy giảm chất lượng.

⚠️ **DSR=1,0000 KHÔNG giải cứu được vấn đề cơ chế** (nói rõ để không ai đọc nhầm theo hướng có
lợi): DSR/PBO chỉ trả lời *"chuỗi lợi nhuận này có phải sản phẩm của việc dò nhiều config
không"* — và câu trả lời là không, vì đây là sửa lỗi N=1. Chúng **hoàn toàn không** kiểm được
liệu bản thân chuỗi NAV ấy có sinh ra từ một **hiện vật của mô hình fill** hay không. Một Δ do
capacity-artifact vẫn sẽ cho DSR≈1,0 y hệt. Đây cũng chính là lý do cả LOO 13/13 lẫn
dose-response đều **không** phải bằng chứng bác bỏ objection của quant-skeptic đối với Việc 1.

### Dose-response — kiểm chứng falsifiable cho Việc 2 (median `Close/Price` theo năm, n=156k–316k dòng/năm)
| 2014 | 2015 | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0,443 | 0,487 | 0,530 | 0,586 | 0,643 | 0,686 | 0,731 | 0,784 | 0,833 | 0,887 | 0,934 | 0,979 | **1,000** |

**Đơn điệu 13/13 năm, hội tụ đúng 1,000 ở 2026** (không còn sự kiện quyền tương lai). Năm 2014 ADV
bị hạ **2,26 lần**. Đây là lời giải cho bất đối xứng IS/OOS của Việc 2 (IS +3,28pp, OOS +0,02pp):
phần hơn **tỉ lệ thuận với độ lớn của chính lỗi đang sửa**, ~0 đúng nơi lỗi ~0 ⇒ **ngược hẳn**
chữ ký reshuffle-luck (bài học MOM/Wave1), KHÔNG phải overfit.

### HAI ĐIỀU KIỆN TREO CỦA PIN 07-21 — đóng 2/3, **điều kiện thứ BA mới là điều kiện chặn**
1. **Vintage** — chạy trên snapshot đóng cứng đúng vintage số pin (07-21 phải chạy live BQ vì cache hỏng). ✔
2. **Substitution** — 07-21 lo engine cho vốn chảy ngay sang ứng viên kế tiếp còn live để tiền nằm
   im (vì chỉ chặn ở executor) ⇒ 31,33% chỉ là *cận trên*. Nhưng từ 07-21 live **đã có** lọc tầng
   tín hiệu `lag_filter_illiquid` ⇒ sổ live tự chọn ứng viên kế tiếp **đúng như engine**. Đây chính
   là "việc cần quyết #3" của 07-21 và **đã làm rồi**. ✔
3. **PHÂN RÃ CƠ CHẾ của Δ** — ❌ **CHƯA ĐÓNG, và đây mới là điều kiện quyết định.** Job này ban
   đầu bỏ sót nó vì chỉ đi kiểm 2 điều kiện đã liệt kê sẵn từ 07-21.

⇒ Khoảng `[~27,2%; ~31,3%]` **HẾT HIỆU LỰC** (nó dựng từ pin tạm 07-21 sai vintage) — **NHƯNG
KHÔNG CÓ KHOẢNG MỚI THAY THẾ. Mục này để TREO, không phải đã đóng.** Ai cần một con số để dùng:
**dùng pin R3 = 27,24%**, và biết rằng nó nằm trên một engine có độ lệch fidelity đã đo (Việc 1
tắt, cận trên +4,08pp) — tức 27,24% nhiều khả năng là **cận DƯỚI**, nhưng cận trên thì **chưa
biết** vì chưa rõ phần nào của +4,08pp là thật.

### 🔴 VERDICT quant-skeptic: **INCONCLUSIVE** (confidence medium) — `mike/logs/verify_20260802_173456.log`

**5/7 check PASS** và đều được tái tính ĐỘC LẬP, không tranh cãi gì: `look_ahead_leak` (SQL
`t.time <= DATE asof`, không chạm cột forward), `oos_robustness` (chạy lại `extract_peryear.py`
trên cả 2 CSV, khớp chính xác), `panel_curation_bias` (cả 2 chân cùng `universe_pit` + cùng bộ
forensic-exclude), `reproducibility_selfcheck` (`err = 0 VND` cả BAL+LAG; L0 tái lập pin
bit-for-bit), `param_overfit` (cờ nhị phân mirror gate live, không phải tham số quét từ 1 họ).

**2 check FAIL — CẢ HAI cùng một nội dung, và đều chỉ trỏ vào Việc 1:**
- `capacity_adv_realism` — sổ LAG 25B có thực sự hấp thụ nổi size mục tiêu của chính nó không?
- `arithmetic_mechanism` — Δ này **đã bị review 2 lần trước và CẢ HAI cách giải thích đều bị REFUTED**.

> **Killer objection (nguyên văn):** *"The +4.08/+4.11pp delta this finding certifies as
> 'reproducible and robust' is the SAME number the codebase's own `lag_liquidity_filter.py`
> docstring already flags as mechanism-undecomposed after two prior refuted explanations: TREAT
> enters 30% more LAG orders but completes 16% fewer positions, with abandonment rising
> 59.2%→73.8%. If that's driven by the 25B LAG book being unable to fill its own target sizing
> (a capacity artifact) rather than genuine capital reallocation to better opportunities, the
> entire delta is a fill-model artifact, not a real edge."*

**Đây là RỦI RO CŨ, không phải phát hiện mới** — chính docstring `lag_liquidity_filter.py:28-31`
đã ghi "CHƯA PHÂN RÃ ĐƯỢC… RỦI RO CÒN MỞ" và dặn thẳng *"ĐỪNG dùng +4,11pp làm cơ sở kỳ vọng cho
tới khi tách xong"*. **Job này là lần thứ BA câu hỏi đó không được trả lời.** Toàn bộ chứng cứ cơ
học ở trên (self-check 0 VND, LOO 13/13, DSR, dose-response) đều ĐÚNG — nhưng chúng trả lời câu
"phép đo có tái lập được không", **không** trả lời câu "Δ này có phải alpha thật không". Hai
giả thuyết — *vốn chảy sang event LAG tốt hơn* (edge thật) vs *sổ 25B không fill nổi* (hiện vật
mô hình fill) — **để lại CÙNG một dấu vết trên CSV**, nên không phép thử nào ở trên tách được chúng.

⚠️ Lưu ý phân định: verdict là INCONCLUSIVE cho **toàn bộ finding**; hai objection cụ thể thì
truy được về **Việc 1**. Điều đó **KHÔNG** đồng nghĩa quant-skeptic đã CONFIRM riêng Việc 2 hay
số 28,86% — nó **không xét riêng** phần đó. Việc 2 được merge trên **căn cứ thiết kế** (look-ahead
+ parity live), **không phải** trên uy tín của một con số NAV.

### Tác động LIVE (đo, không suy đoán)
Việc 2 **nới** trần `cap_lag_orders` theo hệ số `1/(Close/Price)`. Rổ ứng viên LAG thật
(asof 2026-07-31, 152 mã): **1 mã duy nhất — DNN (0,7%)** có `Close≠Price` (trần ×2,215), và DNN
**đã bị loại ở tầng tín hiệu** ⇒ **0 lệnh thật đổi**. Đúng như dose-response dự báo (2026 ratio=1,000).
Self-check `lag_liq_signal_filter_selfcheck.py --live`: **22 PASS / 0 FAIL**, gồm **positive control
2 chiều** mới (`ADV(CLL) == Volume×Price` VÀ `!= Volume×Close`). ⚠️ Chạy KHÔNG có `--live` chỉ ra
13 PASS — toàn bộ kiểm cơ sở giá nằm sau cờ `--live`.

### Residual đã biết, CỐ Ý chưa sửa (ngoài phạm vi)
6 harness R&D còn dùng `Volume_3M_P50 * Close`: `build_state_free_signals.py`, `build_v21_and_test.py`,
`pt_lagvn30_audit_2014.py`, `pt_dt4_vs_tq34b_ab.py`, `fa_bank_integrated.py`, `sim_v5_dt4_transparent.py`
(+`simulate_lh_v2.py`). Đã verify **0/7 nằm trên cron/production path** (grep crontab + `cron_registry.md`
+ `bin/*.sh`) ⇒ không chạm số pin R3. Sửa sau nếu có ai dùng lại chúng để ra số mới.

### QUYẾT ĐỊNH CODE (2026-08-03, job `Taylor_20260802_175754`)
| Thành phần | Quyết định | Căn cứ |
|---|---|---|
| `LAG_ADV_BASIS` (3 điểm: SQL lọc · `due_diligence.adv_vnd` · engine) | **GIỮ, mặc định `price`** | Look-ahead thật + parity live==sim; 0 lệnh live đổi |
| `LIQ_ZERO_BLOCK` code + knob | **GIỮ** | Logic đúng, cần cho lần phân rã sau |
| `LIQ_ZERO_BLOCK` **mặc định** | **HOÀN NGUYÊN `"lag"` → `""` (opt-in)** | Kỷ luật INCONCLUSIVE: không để Δ chưa phân rã chảy ngầm vào mọi backtest sau |

⚠️ **Cách 2 bản sửa lọt vào repo** (ghi lại để không tái diễn): cả hai bị commit auto-backup
`11d28ca` (cron 17:00) **cuốn vào repo TRƯỚC KHI có verdict** — không ai chủ động merge. Đúng
pattern coding_guidelines §13 (sweeper blanket `git add`), nhưng ở nhánh **code**, không phải
`kb/`. Bài học: sửa code đang chờ verdict cũng cần chỗ đậu an toàn, không để trong working tree.

### BƯỚC TIẾP THEO — ĐỀ XUẤT, CHƯA LÀM (Mike/user quyết có mở sprint riêng không)
Mục tiêu duy nhất: **tách capital-velocity thật khỏi capacity/fill-shortfall artifact.** Cả 3 việc
dưới đây **không cần chạy lại backtest** — dữ liệu đã nằm sẵn trong 2 CSV audit L0/L1.
1. **Phân rã Δ trên chuỗi `ENTRY_FILL` / `ABANDONED_REFUND`** (chính việc quant-skeptic yêu cầu):
   với mỗi lệnh bị `LIQ_ZERO_BLOCK` chặn ở L1, truy vốn đó **thực sự đi đâu** — (a) vào một event
   LAG khác *hoàn tất*, (b) vào một event khác rồi *cũng bỏ dở*, hay (c) **nằm im**. Nếu (c)+(b)
   chiếm phần lớn thì Δ là hiện vật, kết thúc tranh luận theo hướng bác bỏ.
2. **Kiểm chất lượng vốn được giải phóng**: vốn ở L1 có rơi vào event LAG *tốt hơn thật* không
   (phân tầng theo earnings-surprise tercile), hay chỉ là parking/idle-cash? Idle-cash return
   trong cửa sổ này tự nó đã giải thích được một phần uplift.
3. **Phép thử quyết định nhất — hạ NAV**: chạy L0/L1 ở quy mô **NAV nhỏ** (vd 5–10B) nơi
   capacity **không** phải ràng buộc. Nếu Δ **teo về ~0** ⇒ artifact (capacity), nếu Δ **giữ
   nguyên** ⇒ edge thật. Đây là phép thử **falsifiable** rẻ nhất và cắt trực diện đúng câu hỏi;
   đề nghị làm việc này TRƯỚC (1)/(2).
4. (Nếu sau đó vẫn muốn tiến) cross-check `ticker_prune` live-BQ cho L1 — quant-skeptic lưu ý
   31,32% vượt trần auditable ~25,7–27,7% của doctrine cho quy mô NAV này.

**Files:** harness `data/liqadv_ab_20260802/run_leg.sh` · LOO `.../loo_delta.py` · annex `.../annex_L3.py` ·
log `.../{L0_legacy,L1_liqzb,L2_advprice,L3_both}.log` · CSV `data/v23_..._exp_L{0..3}_*_univpit.csv`.
Canonical `..._wtnamecap.csv` **KHÔNG bị đụng**.

---

## 2026-08-03 — ⭐ RE-PIN R3 THEO ĐÚNG MẶC ĐỊNH PRODUCTION `LAG_ADV_BASIS=price` — job `Taylor_20260803_035250` (user duyệt; phát hiện gốc: `Taylor_20260803_015850`)

**SỐ CHÍNH THỨC MỚI: CAGR 28,86% / Sharpe 1,90 / MaxDD −17,8% / Calmar 1,62 / Final NAV 1.178,01B.**
Thay cho 27,24% / 1,81 / −18,4% / 1,48 / 1.006,33B (pin 08-02, mục ngay trên — giữ làm **lịch sử,
SUPERSEDED**, KHÔNG xoá).

⚠️ **ĐÂY KHÔNG PHẢI "hệ tốt lên +1,62pp".** Không có thay đổi mô hình nào giữa 2 lần pin. Đây là
**sửa DRIFT giữa registry và code**: mặc định `LAG_ADV_BASIS` đã đổi `close` → `price` ngày
2026-08-02 (job `Taylor_20260802_163657`, giữ lại bởi commit `0062aa0`) mà registry chưa cập nhật ⇒
số pin 27,24% **KHÔNG còn tái lập được** bằng lệnh pin chạy trên code production hôm nay. Re-pin này
chỉ đưa registry về đúng thứ production ĐANG chạy.

### Vì sao mặc định là `price` (căn cứ, KHÔNG phải chọn theo số đẹp)
Ghi lại ở đây vì đây mới là lý do nền của con số mới (chi tiết ở commit `0062aa0`):
(a) **gỡ look-ahead thật** — ADV phải dùng giá thô point-in-time (`COALESCE(Price,Close)`), cùng
logic đã CONFIRMED cho PE/ps/`custom_basket.py` cùng ngày; (b) **giữ bất biến "trần live == trần đã
mô phỏng"** — đường LIVE (`due_diligence.adv_vnd`, `cap_lag_orders`) vốn đã dùng `price`, hoàn nguyên
riêng engine sẽ PHÁ bất biến này. Selfcheck `--live` 22 PASS / 0 FAIL; tác động live đo được: **0
lệnh đổi**. quant-skeptic (`mike/logs/verify_20260802_173456.log`) **không nêu objection nào riêng
cho phần này** — verdict INCONCLUSIVE của phiên đó nhắm vào `LIQ_ZERO_BLOCK` (Việc 1), đã được xử lý
riêng bằng cách trả mặc định về opt-in (`""`).

### A/B 1 biến trên ENGINE PRODUCTION (`data/.../lag_repin_20260803/run_repin.sh`)
Snapshot đóng cứng `data/bq_cache_asof20260729_postrestate` (đúng vintage 2 lần pin trước),
`BQ_CACHE_THREADS=1`, `$DNA_PYEXE`, lệnh pin R3 nguyên văn, engine = **`pt_v23_audit_2014.py` bản
production, `git status` sạch** (không bản sao nghiên cứu nào).

| Leg | `LAG_ADV_BASIS` | CAGR | Sharpe | MaxDD | Calmar | Final NAV | IS 14-19 | OOS 20+ | self-check |
|---|---|---|---|---|---|---|---|---|---|
| **PIN MỚI** | `price` (mặc định) | **28,86%** | **1,90** | **−17,8%** | **1,62** | **1.178,01B** | 27,09% | 30,48% | 0 VND (BAL+LAG) |
| control | `close` (= pin 08-02) | 27,24% | 1,81 | −18,4% | 1,48 | 1.006,33B | 23,81% | 30,46% | 0 VND (BAL+LAG) |
| Δ | | +1,62pp | +0,09 | +0,6pp | +0,14 | +171,68B | +3,28 | +0,02 | |

- **Chân control tái lập số pin 08-02 TUYỆT ĐỐI cả 5 chỉ tiêu + cả 2 số IS/OOS** ⇒ harness hợp lệ,
  engine tất định, Δ là chênh lệch thật do đúng 1 biến.
- **Đối chứng độc lập từ CSV thô** (`extract_peryear.py`): price FULL 28,86% / IS 27,09% / OOS 30,48%;
  close FULL 27,24% / IS 23,81% / OOS 30,46% — khớp bản in.
- **CSV kết quả chân `price` BYTE-IDENTICAL** (`md5 7d053e6201c9d107685ff4d1dd9d2d2a`) với 2 lần chạy
  độc lập của job trước (`exp_lagq_L0_control`, `exp_lagq_L0b_prodrepro`) ⇒ tái lập được ở phiên khác,
  không phải một lần chạy may mắn.
- **Đọc Δ cho đúng**: toàn bộ chênh nằm ở **IS (+3,28pp)**, OOS gần như bằng nhau (**+0,02pp**). Đúng
  cơ chế: hệ số `Close/Price` lệch xa 1 ở giai đoạn cũ (median 0,22 năm 2007) và hội tụ về 1,00 gần
  đây ⇒ cơ sở giá chỉ còn khác biệt ở nửa đầu mẫu. **KHÔNG được đọc +1,62pp như "edge mới"** — nó là
  hệ quả kế toán của việc đổi cơ sở giá trong công thức ADV, và nó nằm ở phần mẫu đã cũ nhất.

### Multiple-testing
`N_trials = 1` (không dò tham số; đây là đồng bộ registry theo một quyết định code đã có căn cứ độc
lập). **DSR/PBO không áp dụng** — không có cấu hình nào được CHỌN từ một họ biến thể ở bước này.

### Giới hạn PHẢI đọc kèm (không đổi so với pin trước)
1. Lỗi fidelity `liq<=0` **VẪN MỞ** ⇒ **anchor DD vẫn ~−30%** (bootstrap 5th-pct), **KHÔNG phải
   −17,8%**. Khoảng `[~27,2%; ~31,3%]` của pin 07-21/07-22 **đã HẾT HIỆU LỰC** từ 2026-08-03 (A/B
   `LIQ_ZERO_BLOCK` bị quant-skeptic chấm INCONCLUSIVE lần thứ ba) và **chưa có khoảng thay thế** —
   dùng 28,86% như một CẬN DƯỚI, đừng gắn thêm cận trên nào chưa được verify.
2. Universe vẫn **MIXED**: `universe_pit` cho cổng quyết định, `ticker_prune` cho CAPIT pool/maturity.
3. Số lịch sử KHÁC VINTAGE / CÓ LỖI, **không so trực tiếp**: 27,24% (pin 08-02, cơ sở ADV `close`);
   27,60% (pin 07-29, có look-ahead cơ sở giá rổ); 27,16% (pin 07-22, không tái lập được);
   27,84% (pin 07-12, `ticker_prune`).
4. Gate quản trị BANNED/forensic thêm vào đường live cùng ngày (mục dưới) **KHÔNG đụng con số này**:
   mọi cờ `exclude` đều ghi ngày 2026-06-20 > `AUDIT_END=2026-06-19` ⇒ 0 event trong cửa sổ pin
   (đã verify cơ học trong `lag_forensic_filter_selfcheck.py`).

**Files:** `mike/agents/Taylor/research/lag_repin_20260803/{run_repin.sh,repin0803_price.log,repin0803_close.log}` ·
CSV `data/v23_golive_audit_2014_now_matpostbull_shrink0_edge_etfliqcustompitg_wtnamecap_advprice_exp_repin0803_price_univpit.csv`
(17.660 dòng) và `..._wtnamecap_exp_repin0803_close_univpit.csv` (18.553 dòng).
Canonical `..._wtnamecap.csv` **KHÔNG bị đụng**.

## 2026-08-04 — GATE CỨNG ADV 2 TỶ/PHIÊN CHO BOOK LAG: **NO-GO (vì lợi nhuận)** — job `Taylor_20260804_080547`

**Câu hỏi (user John):** nâng `ADV_THIN_VND=2e9` (hiện CHỈ hiển thị cảnh báo trong
`trading_bot/due_diligence.py:45`) thành **gate cứng** loại ứng viên LAG có ADV3T < 2 tỷ tại ngày tín
hiệu — R3 đổi thế nào, mất bao nhiêu deal?

**KẾT LUẬN: KHÔNG WIRE VÌ LỢI NHUẬN.** Toàn bộ Δ đo được là **hiệu ứng ĐÃ BIẾT** (chặn mã ADV≤0 =
không fill nổi), **không phải** do ngưỡng 2 tỷ. ⚠️ **KHÔNG trích 32,4% như số mới của R3** — pin R3
giữ nguyên **28,86%**.

### Bảng 7 chân (snapshot `bq_cache_asof20260729_postrestate`, threads=1, `$DNA_PYEXE`, lệnh pin R3 nguyên văn, `EXP_TAG` mọi chân, self-check **0 VND** cả 7)

| Chân | engine chặn ADV≤0 | gate độ lớn @ngày tín hiệu | CAGR | Sharpe | MaxDD | Calmar | IS 14-19 | OOS 20+ |
|---|---|---|---|---|---|---|---|---|
| **control = pin R3** | không | không | **28,86%** | 1,90 | −17,8% | 1,62 | 27,09% | 30,48% |
| gate 0,5 tỷ | không | 0,5 tỷ | 32,38% | 1,92 | −18,3% | 1,77 | 27,31% | 37,21% |
| gate 1 tỷ | không | 1 tỷ | 32,41% | 1,92 | −18,3% | 1,77 | 27,58% | 37,02% |
| **gate 2 tỷ (câu hỏi)** | không | **2 tỷ** | **32,44%** | 1,93 | −18,2% | 1,78 | 27,52% | 37,12% |
| gate 5 tỷ | không | 5 tỷ | 32,23% | 1,92 | −18,5% | 1,74 | 26,77% | 37,45% |
| **L1** (`LIQ_ZERO_BLOCK=lag`) | **CÓ** | không | **32,71%** | 1,95 | −19,1% | 1,71 | 27,22% | 37,96% |
| **L1 + gate 2 tỷ** | **CÓ** | **2 tỷ** | **32,45%** | 1,93 | −18,2% | 1,78 | 27,63% | 37,04% |

**Chân đối chứng tái lập TUYỆT ĐỐI 2 số đã pin**: control = 28,86/1,90/−17,8/1,62/1.178,01B (pin
08-03) và L1 = 32,71/1,95/−19,1/1,71/1.699,09B (job `Taylor_20260803_052705`) ⇒ harness hợp lệ.

### 3 căn cứ NO-GO (độc lập nhau)
1. **Phần GIA TĂNG bằng ~0**: L1 → L1+gate2tỷ = **−0,26pp CAGR, −0,02 Sharpe, −0,92pp OOS**. Đổi lại
   MaxDD −19,1→−18,2% và Calmar 1,71→1,78. Tập ADV<2tỷ là **tập cha** của ADV≤0 nên `gate2tỷ` một
   mình (32,44%) ≈ `L1+gate2tỷ` (32,45%), lệch 0,01pp — cơ chế khớp cơ học.
2. **Thang liều PHẲNG**: bước 0→0,5 tỷ ăn **98%** hiệu ứng; 0,5→5 tỷ biên độ chỉ 0,21pp (5 tỷ còn
   thấp hơn 2 tỷ). Ngưỡng 2 tỷ **không có nội dung kinh tế riêng**.
3. **Δ không bền theo năm**: gate thắng **6/13 năm** (sign test p=0,709); LOO-1-năm 13/13 dương
   nhưng **bỏ đồng thời 2017+2020+2021 ⇒ Δ ĐỔI DẤU −1,24pp** (bỏ 2020+2021 còn +0,40pp). Đúng dạng
   reshuffle-luck (`KNOWLEDGE.md` §8).

### Deal LAG mất bao nhiêu
Ứng viên 5.317 → 2.085 (**−3.232 = −60,8%**, 653 mã); vị thế mở 1.901 → 1.465 (−436); **bỏ dở**
853 → 464. ⇒ **deal HOÀN TẤT chỉ 1.048 → 1.001 = −47 (−4,5%)**, vì **89,2% (389/436) vị thế bị cắt
vốn đang BỎ DỞ không fill nổi**. Mã giao dịch phân biệt 522 → 300.
Phân rã tầng vị thế trên sổ lệnh control: nhóm bị gate loại **n=918, hút 4.539B vốn (28% tổng) sinh
1,682%/chu kỳ, bỏ dở 68,1%** vs nhóm giữ lại **n=983, 11.560B, 4,234%/chu kỳ, bỏ dở 23,2%**.
ADV trung vị nhóm bị loại = **0,043 tỷ/phiên** (p90 1,017 tỷ) ⇒ gate chủ yếu bắt nhóm gần-như-không-
giao-dịch, KHÔNG phải vùng "mỏng". Ví dụ: VSI, CAP, DNC, TYA, SFN, TV3, MAC, PRC, BED, GDT.

### Multiple-testing
`N_trials=5` ngưỡng cùng họ (+2 chân L1 kiểm cơ chế = 7 lần chạy). **DSR=1,0000 cả 5 chân nhưng VÔ
NGHĨA để phân biệt** (SR/quan sát cả 5 nằm trong 0,11538–0,11665, chênh <1,1%). **PBO (CSCV, S=16,
12.870 tổ hợp, Ncfg=5, T=3.104) = 0,916**, median logit −1,609; **kiểm khối suy biến trước khi chạy:
0/16 khối sd≈0 hoặc NaN** (bài học CAPIT navsize 07-31). PBO≫0,5 ⇒ **không ngưỡng nào trong họ được
chọn theo số IS**.

### Ràng buộc kế thừa
Mọi số CAGR ở đây dùng chung mô hình fill 20%ADV/phiên **chưa neo vào fill thật** (live chỉ xác nhận
tới 3,86%ADV/phiên) ⇒ chịu nguyên cảnh báo của `lag_liquidity_filter.py` docstring + 2 mốc cứng
**2026-12-15 / 2027-03-31** (`kb/projects/lag-adv-filter-tracking.md`). **Không tạo khoảng thay thế,
không re-pin.** Production: engine dùng bản sao `pt_v23_advgate.py` (khác đúng 3 khối ghi
chú, no-op khi `LAG_ADV_MIN_VND=0`); `git status` SẠCH trên `pt_v23_audit_2014.py`,
`lag_liquidity_filter.py`, `trading_bot/due_diligence.py`, `simulate_holistic_nav.py`,
`trading_bot/plan.py`. ⚠️ Đính chính (quant-skeptic bắt đúng): `deploy_golive_dt5g_v4/golive_recommend_v23.py`
CÓ diff chưa commit — của job KHÁC cùng ngày (`ETF_PARK {3:0.7}→{3:0.8}`, F1 park, 11:33 ICT), không
liên quan và không được backtest này import (chân chạy đặt `PARK_STATES="3:0.7"` tường minh).

**Báo cáo:** `mike/agents/Taylor/research/lag_hard_adv_gate_2ty_20260804.md` ·
**Hiện vật:** `mike/agents/Taylor/exp_lag_advgate_20260804/` (7 log + `dropped_*.json` + `dsr_pbo_advgate.py`).

## 2026-08-04 — GATE ĐỘNG THEO NĂNG LỰC FILL (executability) CHO BOOK LAG: **KHÔNG WIRE VÌ LỢI NHUẬN**, nhưng luật có nội dung cơ học thật — job `Taylor_20260804_085248`

**Câu hỏi (user John, follow-up của `Taylor_20260804_080547`):** thay gate ADV bằng một số VND **cố
định** (2 tỷ — đã NO-GO) bằng gate **scale theo slot thật của từng lệnh**:
`required_ADV = slot_size_vnd / (fill_pct_live × N_sessions)`, neo vào `%ADV/phiên` **đã xác nhận
LIVE** (3,86%), **không** phải tham số model `LAG_ADV_PCT=0,20`.

**KẾT LUẬN: KHÔNG WIRE VÌ LỢI NHUẬN.** Luật ĐÚNG về cơ chế và làm được đúng việc nó hứa — vị thế
**kẹt-không-fill-nổi 35,0% → 0,0%** bằng **quan hệ định danh** (số học), không phải thống kê — nhưng
phần gia tăng CAGR **đổi dấu** khi bỏ 2020+2021 (**−0,22pp**), sign test **8/13 năm (p=0,291)**.
⚠️ **KHÔNG trích 33,75% như số mới của R3** — pin R3 giữ nguyên **28,86%**.

### Tham số hoá: MỘT hệ số `K = 1/(f × N)`, `required_ADV = K × slot_size_vnd`

| K | = f × N | Ý nghĩa |
|---|---|---|
| 1,00 | 20% × 5 | chính mô hình engine tự nói là fill được (`LIQ_LAG` nguyên văn) |
| 2,59 | 3,86% × 10 | neo fill LIVE, cửa sổ rộng 10 phiên |
| **5,18** | **3,86% × 5** | **neo fill LIVE, đúng `max_fill_days=5` của engine** ← chân chính |
| 12,95 | 3,86% × 2 | neo LIVE, cửa sổ ngắn 2 phiên |
| 44,4 | 0,45% × 5 | neo **chỉ-sổ-LAG** (T4: sổ LAG thật chỉ xác nhận tới 0,45%ADV, N=2) |

⚠️ **ĐÍNH CHÍNH một con số của mục 08-04 gate tĩnh ở trên:** "ở NAV 50B, LAG_HI ≈3,25B" là **SAI cơ
sở** — nó dùng trọng số allocator `w_LAG=0,65`, nhưng engine mô phỏng sổ LAG trên sổ cái tham chiếu
riêng `LAG_NAV = TOTAL_NAV/2 = 25B` (`pt_v23_audit_2014.py:57`). Slot **engine** tại t=0 là **2,5B**.
Không đổi kết luận nào của mục đó (nó không dùng số này để chạy gì).

### Bảng 12 chân (snapshot `bq_cache_asof20260729_postrestate`, threads=1, `$DNA_PYEXE`, `LAG_ADV_BASIS=price`, `EXP_TAG` mọi chân, self-check **0 VND** cả 12, `EXIT=0` cả 12)

**@ NAV 50 tỷ** (so apple-to-apple với job gate tĩnh):

| Chân | CAGR | Sharpe | MaxDD | Calmar | NAV cuối | vị thế mở | bỏ dở | %bỏ | deal xong |
|---|---|---|---|---|---|---|---|---|---|
| **control = pin R3** | **28,86%** | 1,90 | −17,8% | 1,62 | 1.178,0B | 1.498 | 848 | **56,6%** | 650 |
| **L1** (`LIQ_ZERO_BLOCK=lag`) | **32,71%** | 1,95 | −19,1% | 1,71 | 1.699,1B | 2.004 | 1.395 | **69,6%** | 609 |
| K=1,00 | 31,88% | 1,89 | −18,6% | 1,71 | 1.571,3B | 516 | 15 | 2,9% | 501 |
| K=2,59 | 29,93% | 1,85 | −19,1% | 1,57 | 1.305,2B | 328 | **0** | **0,0%** | 328 |
| **K=5,18** | 27,52% | 1,77 | −18,8% | 1,46 | 1.033,8B | 233 | **0** | **0,0%** | 233 |
| K=12,95 | 24,86% | 1,69 | −17,2% | 1,44 | 794,9B | 126 | **0** | 0,0% | 126 |
| K=44,4 | 21,97% | 1,62 | −16,5% | 1,33 | 593,6B | 28 | **0** | 0,0% | 28 |

**@ NAV 1 tỷ** (≈ `active_nav` THẬT: SpaceX ~950tr, ZaloPay cỡ tương tự):

| Chân | CAGR | Sharpe | MaxDD | Calmar | NAV cuối | vị thế mở | bỏ dở | %bỏ | deal xong |
|---|---|---|---|---|---|---|---|---|---|
| control (production) | 25,90% | 1,67 | −17,7% | 1,46 | 17,64B | 795 | 200 | 25,2% | 595 |
| **L1** (`LIQ_ZERO_BLOCK=lag`) | **32,13%** | 1,87 | −19,3% | 1,66 | 32,20B | 932 | 326 | **35,0%** | 606 |
| K=1,00 | 32,62% | 1,88 | −19,6% | 1,66 | 33,72B | 591 | 16 | 2,7% | 575 |
| **K=5,18** | **33,75%** | **1,90** | −19,3% | **1,75** | 37,45B | 541 | **0** | **0,0%** | 541 |
| K=44,4 | 31,03% | 1,81 | −17,8% | 1,75 | 29,00B | 458 | **0** | 0,0% | 458 |

**Chân đối chứng tái lập TUYỆT ĐỐI (lần thứ 4 cho L1), qua ĐƯỜNG NẠP MODULE KHÁC HẲN job trước**
(bản sao `simulate_holistic_nav.py` thay vì bản sao `pt_v23`): control = 28,86/1,90/−17,8/1,62/1.178,01B
và L1 = 32,71/1,95/−19,1/1,71/1.699,09B ⇒ mọi Δ là chênh lệch thật do đúng biến can thiệp.

### ⚠️ Chân so sánh chính ĐANG BỊ TREO — đọc trước mọi số ở trên
Phép so **quyết định** là vs **L1**, và L1 (32,71% / 32,13%) chính là con số mà mục *"PHÂN RÃ CƠ CHẾ
của Δ"* (quant-skeptic **INCONCLUSIVE**, `mike/logs/verify_20260802_173456.log`) ghi thẳng:
***"KHÔNG được trích 31,32%/32,71% làm cơ sở kỳ vọng ở bất kỳ đâu"***. Báo cáo này dùng L1 làm **mốc
đối chiếu nội bộ** (để đo phần GIA TĂNG), **không** làm cơ sở kỳ vọng. Chiều sai số **bảo thủ**: nếu
L1 bị thổi phồng bởi hiện vật thì kết luận "không có edge gia tăng trên nền L1" chỉ càng **chắc hơn**.
**Đừng trích 32,71% / 32,13% / 33,75% ra khỏi ngữ cảnh này.**

### 3 điều bảng số nói (theo thứ tự quan trọng)
1. **Vị thế kẹt bị xoá SẠCH, bằng SỐ HỌC.** Gate đòi `ADV ≥ K × slot`; engine fill `0,20 × ADV`/phiên
   và coi xong khi đạt 95%. Với K=5,18: fill ngay phiên đầu = `0,20 × 5,18 × slot = 1,04 × slot > 0,95`
   ⇒ **không thể bỏ dở** trừ khi ADV sụp sau ngày vào lệnh. Vì thế K≥2,59 cho **đúng 0**, còn K=1,00
   vẫn còn 15-16 ca (biên bằng 0). Khớp ở **cả hai thang NAV** — quan hệ định danh, không cần p-value.
2. **`LIQ_ZERO_BLOCK` LÀM TỆ ĐI hồ sơ thi hành** (chi tiết chưa từng đo): L1 bỏ dở **nhiều hơn**
   control (69,6% vs 56,6% @50B; 35,0% vs 25,2% @1B), vốn kẹt **×3** (773,7B → 2.305,9B). Cơ chế: chặn
   nhóm ADV≤0 (vốn fill TRỌN trong 1 phiên vì không bị trần) dồn vốn sang nhóm **đo được ADV nhưng
   mỏng** — chính nhóm này mới bị bóp 20%/phiên rồi bỏ dở. ⇒ thêm một lý do độc lập để **không** đọc
   +3,85pp của L1 như "cải thiện".
3. **@50B gate PHÁ giá trị, @1B gate CẢI THIỆN — đó là CAPACITY, không mâu thuẫn.** `required_ADV`
   trung vị theo năm (đo trên chính ứng viên bị loại), K=5,18:

   | | 2014 | 2017 | 2020 | 2023 | 2026 |
   |---|---|---|---|---|---|
   | @NAV 50B | 14,0 tỷ | 23,4 tỷ | 33,7 tỷ | 94,9 tỷ | **209,3 tỷ** |
   | @NAV 1B | 0,34 tỷ | 0,69 tỷ | 1,04 tỷ | 4,67 tỷ | 12,98 tỷ |

   Sổ cái LAG compound **25B → 590B (23,6×)** trong mẫu ⇒ gate tỉ-lệ-NAV **tự siết 23,6 lần** dọc mẫu
   trong khi ADV cổ phiếu VN thì không. ⇒ **chuỗi @50B KHÔNG đo "luật tốt hay xấu", nó đo "chiến lược
   LAG đã vượt sức chứa của chính rổ tên nó mua"**. Hệ quả phải nói thẳng: **pin R3 28,86% @50B đạt
   được nhờ mua những mã mà một tài khoản 50B không bao giờ fill nổi — 56,6% vị thế của chính chân pin
   bị bỏ dở.**

### Δ CAGR có bền không? — KHÔNG (giống kết luận gate tĩnh, dù cơ chế khác hẳn)
Phép so quyết định `K=5,18` vs `L1` @1B. **N khai đúng = 13 năm dương lịch** (không phải 3.522 lần
loại ứng viên, không phải 3.106 phiên NAV).
- Δ = **+1,62pp CAGR** / +0,03 Sharpe / 0,0pp MaxDD / +0,09 Calmar / **−65 deal xong (−10,7%)** / **−326 vị thế bỏ dở**.
- **Sign test 8/13 năm, p=0,291** ⇒ không có ý nghĩa trên tần suất.
- **LOO/bỏ-nhóm** (ghép từ tỷ suất năm ⇒ +1,53pp thay vì +1,62pp, sai số làm tròn): bỏ 2021 → +0,56pp;
  bỏ 2020 → +0,85pp; **bỏ 2020+2021 → −0,22pp (ĐỔI DẤU)**; bỏ 2014+2020+2021 → **−0,72pp**.
  2 năm (2020 +10,77pp, 2021 +22,23pp) gánh gần trọn Δ ⇒ chữ ký **reshuffle-luck** (`KNOWLEDGE.md` §8).
- **KHÁC BIỆT THẬT so với gate tĩnh, phải ghi nhận:** thang liều ở đây **có dose-response đơn điệu**
  (@50B: 31,88 → 29,93 → 27,52 → 24,86 → 21,97 khi K tăng; @1B có cực đại nội tại tại K=5,18), trong
  khi gate tĩnh 2 tỷ có thang **phẳng** (biên độ 0,21pp từ 0,5→5 tỷ). ⇒ luật này **có nội dung kinh tế
  riêng**; nó chỉ không có **edge lợi nhuận bền**.

### Multiple-testing
`N_trials = 12 lần chạy engine` (@50B: K∈{0, 1,00, 2,59, 5,18, 12,95, 44,4} + L1; @1B: K∈{0, 1,00,
5,18, 44,4} + L1).

| Họ | DSR | PBO (CSCV, S=16, 12.870 tổ hợp) | median logit | khối suy biến |
|---|---|---|---|---|
| @50B, Ncfg=6, T=3.104 | 1,0000 | **0,301** | +0,288 | **0/16** |
| @1B, Ncfg=4, T=3.104 | 1,0000 | **0,299** | +0,405 | **0/16** |

- **DSR = 1,0 VÔ NGHĨA để phân biệt** (như job trước): SR/quan sát cả họ nằm trong 0,098–0,115 ⇒ DSR
  chỉ nói "chiến lược nền có Sharpe dương chắc chắn", **không** nói chân nào hơn chân nào.
- **PBO ≈ 0,30 < 0,5**, khác hẳn gate tĩnh (**0,916**). Đọc đúng: PBO thấp nói **thứ hạng cấu hình ổn
  định IS→OOS** — hệ quả trực tiếp của dose-response đơn điệu — **không** nói "edge có thật". Cấu hình
  xếp hạng ổn định vẫn có thể có Δ không bền theo năm, và đúng là như vậy.

### Ngưỡng VẬN HÀNH thật hôm nay (số học trực tiếp, không qua backtest)
```
slot_live    = 0,95 tỷ (active_nav) × 0,65 (w_LAG) × 0,10 (LAG_HI) = 61,7 triệu
required_ADV = 5,18 × 61,7tr = 0,32 tỷ/phiên          (f=3,86%, N=5)
```

| Ngưỡng | Nguồn gốc | Ứng viên bị loại (rổ 5.317) | % rổ |
|---|---|---|---|
| **0,32 tỷ** | **executability tại NAV THẬT hôm nay** | 2.401 | **45,2%** |
| 0,62 tỷ | biên an toàn 2× (K=10) | 2.673 | 50,3% |
| 1 tỷ | — | 2.904 | 54,6% |
| **2 tỷ** | gate tĩnh (**đã NO-GO**) | 3.232 | 60,8% |
| **17 tỷ** | con số mục trước, neo ở **NAV 50B** | >3.751 | **>70,5%** |

⚠️ **Đính chính quan trọng cho mục gate tĩnh ở trên:** câu *"2 tỷ vẫn lỏng hơn ~8 lần yêu cầu vận
hành"* **chỉ đúng cho tài khoản 50 tỷ**. Áp vào tài khoản đang chạy thì **ngược dấu hoàn toàn**: gate
tĩnh 2 tỷ **CHẶT HƠN 6,3×** nhu cầu thật, và **17 tỷ chặt hơn 53×** (sai số **hai bậc độ lớn**).
Ngay cả ngưỡng "lỏng" 0,32 tỷ vẫn cắt 45,2% rổ (đuôi ứng viên LAG cực mỏng: trong nhóm ADV<5 tỷ, phân
vị 25 = **0,002 tỷ**, trung vị 0,088 tỷ) ⇒ về tác động, **gate động tại NAV thật ≈ gate tĩnh 0,5 tỷ**.
Ưu điểm thật của bản động: **tự siết khi tài khoản lớn lên** (NAV 5 tỷ → 1,7 tỷ; NAV 20 tỷ → 6,7 tỷ).

### Bằng chứng MỚI (HẬU-KIỂM) cho câu hỏi treo 3 vòng "L1 là edge thật hay hiện vật fill?"
Job này vô tình tạo **trục tách mới: thu nhỏ sổ 50 lần** (`LAG_NAV` 25B → 0,5B). Áp lực sức chứa giảm
đo được (bỏ dở của control 56,6% → 25,2%). Nếu Δ của L1 thuần tuý là hiện vật sức chứa thì nó phải **co lại**.

| | Δ CAGR của L1 vs control | %bỏ dở của control |
|---|---|---|
| Sổ LAG 25B (`NAV_TOTAL_B=50`) | **+3,85pp** (28,86 → 32,71) | 56,6% |
| Sổ LAG 0,5B (`NAV_TOTAL_B=1`) | **+6,23pp** (25,90 → 32,13) | 25,2% |

**Δ KHÔNG co lại — nó LỚN HƠN 1,6 lần ở sổ nhỏ hơn 50 lần** ⇒ chứng cứ **nghịch chiều** giả thuyết
"thuần hiện vật sức chứa". **Giới hạn, không đọc quá:** (a) **hậu-kiểm**, không phải phép thử đăng ký
trước, N=2 điểm thang NAV; (b) cơ chế sinh hiện vật (mã `liq≤0` không bị trần) **không tắt** khi thu
nhỏ NAV, chỉ giảm tương đối ⇒ trục **làm nhạt**, không phải trục **tắt hẳn**; (c) một quan sát cùng
job lại **thuận chiều** giả thuyết cũ (L1 làm hồ sơ thi hành tệ đi). ⇒ **KHÔNG đóng được câu hỏi
treo**, nhưng lần đầu có phép đo **phân biệt được** hai giả thuyết. **Phép thử đăng ký trước để đóng
hẳn** (rẻ, tái dùng đúng harness): quét `NAV_TOTAL_B ∈ {1,5,10,25,50,100}` × {có/không `LIQ_ZERO_BLOCK`}
= 12 chân — "hiện vật" dự báo Δ **tăng đơn điệu theo NAV**, "edge thật" dự báo Δ **phẳng/giảm**.

### Khuyến nghị
**KHÔNG wire vì lợi nhuận** (3 căn cứ độc lập): Δ vs L1 @NAV thật đổi dấu khi bỏ 2020+2021 (−0,22pp);
sign test 8/13 (p=0,291); @50B gate **phá** giá trị đơn điệu theo K.

**CÓ căn cứ cân nhắc như LUẬT VẬN HÀNH** (mạnh hơn đề xuất 2 tỷ ở 3 điểm): (a) xoá **100%** vị thế kẹt
bằng quan hệ định danh, không bằng thống kê; (b) **tự scale theo NAV**, không cần chỉnh tay; (c) neo
vào đại lượng **đo được** (`%ADV/phiên` fill thật) thay vì số mượn từ rổ CAPIT. Nếu đi tiếp — **đây là
đề xuất, CHƯA phải khuyến nghị wire**: ngưỡng `required_ADV = slot_live/(0,0386 × 5)` tính lại mỗi
phiên từ `active_nav` thật; đặt ở **tầng ORDER** (`trading_bot/plan.py`, cạnh `cap_lag_orders`),
**không** ở tầng tín hiệu (slot chỉ biết được khi có NAV live); chế độ **WARN_ONLY ≥10 phiên** trước
(như P0 buying-power shadow). **Việc user phải chốt, backtest không chốt thay được:** neo **3,86%**
(suy rộng từ sổ CAPIT ⇒ ngưỡng 0,32 tỷ) hay **0,45%** (chỉ-sổ-LAG, N=2 ⇒ ngưỡng **2,7 tỷ**, và khi đó
**gate tĩnh 2 tỷ lại gần đúng**). Chênh nhau **8,4 lần**.

### Ràng buộc kế thừa
Mọi số CAGR ở đây chịu nguyên 2 mốc cứng **2026-12-15 / 2027-03-31** (`kb/projects/lag-adv-filter-tracking.md`).
**Không tạo khoảng thay thế cho `[~27,2%; 31,3%]` (đã hết hiệu lực), không re-pin.** Production KHÔNG
bị đụng: engine dùng **bản sao** `exp_lag_dyngate_20260804/simulate_holistic_nav.py` (khác đúng 2
khối: khai báo knob + gate; **no-op khi `LAG_EXEC_GATE_K=0`**), `pt_v23_audit_2014.py` nạp qua
`run_leg.py` pre-seed `sys.modules` + assert cứng. `git status` SẠCH trên `simulate_holistic_nav.py`,
`pt_v23_audit_2014.py`, `trading_bot/plan.py`, `lag_liquidity_filter.py`, `trading_bot/due_diligence.py`.
File duy nhất còn diff là `deploy_golive_dt5g_v4/golive_recommend_v23.py` (`ETF_PARK {3:0.7}→{3:0.8}`)
— **việc của job khác cùng ngày**, không được backtest này import (mọi chân đặt `PARK_STATES="3:0.7"` tường minh).

**quant-skeptic: CONFIRMED, confidence cao** (7/7 check pass — skeptic tự chạy lại `analyze.py`
end-to-end tái lập TOÀN BỘ bảng kết quả cả 2 thang NAV đến từng chữ số, tự kiểm `[selfcheck]`=0 VND +
`EXIT=0` trong cả 12 log thô, tự tái dựng sign test/LOO từ log năm, tự kiểm mọi công thức trích dẫn
đối chiếu source live).

**Báo cáo:** `mike/agents/Taylor/research/lag_dynamic_adv_gate_executability_20260804.md` ·
**Hiện vật:** `mike/agents/Taylor/exp_lag_dyngate_20260804/` (12 log `n50_*`/`n1_*` + `drops_*.json`
ghi mọi lần loại: ticker/ngày/ADV/slot/required + `analyze.py` + `dsr_pbo_dyngate.py` + `run_leg.py`).
CSV audit: `data/v23_golive_audit_..._exp_n50_*_univpit.csv` và `..._exp_n1_*_univpit_nav1B.csv`.
CSV canonical `..._wtnamecap.csv` **KHÔNG bị đụng**.

## 2026-08-04 — ĐƯỜNG CONG CAPACITY CỦA V2.4 R3 THEO QUY MÔ NAV: **độ lệch NGƯỢC DẤU với giả định — không có "chi phí capacity" đo được ở tầng vào lệnh** — job `Taylor_20260804_102015`

**Câu hỏi (user John):** ở các mốc `NAV_TOTAL_B` khác nhau, **CAGR THẬT** (đã tính vị thế bỏ dở /
`ABANDONED_REFUND`) lệch **CAGR LÝ TƯỞNG** (fill hoàn hảo, bỏ trần thanh khoản) bao nhiêu — cho cả
3 sổ BAL/LAG/CAPIT? Điểm NAV nào độ lệch vượt 1pp (= "capacity ceiling" để cân nhắc bơm vốn)?

**KẾT LUẬN: nghiên cứu thuần, KHÔNG đề xuất gate, KHÔNG re-pin.** Pin R3 giữ nguyên **28,86%**
(chân `cap50b_real` tái lập TUYỆT ĐỐI pin đó). ⚠️ **Câu hỏi "điểm vượt 1pp" không áp dụng được
theo chiều dispatch giả định**: chân LÝ TƯỞNG cho CAGR **THẤP HƠN** chân thật ở **8/8 mốc**.

### Cơ chế fill-capacity — đã ĐỌC CODE, không giả định
`ABANDONED_REFUND` áp cho **CẢ BA** sổ. Trần = `20% ADV/phiên × max_fill_days=5`; `fill_pct <
min_fill_pct=0,30` → hoàn tiền (`simulate_holistic_nav.py:1202-1210`, `:1281-1306`).
- `LIQ_FULL` (`pt_v23_audit_2014.py:990`) → sim **BAL** (`:1952`, `:1983`).
- `LIQ_LAG` (`:1333`, `LAG_ADV_BASIS=price` mặc định production) → sim **LAG** (`:2011`, `:2037`).
- **CAPIT không phải sim riêng** — `add_capit_arm()` gộp `CAPITB_*` vào sim BAL và `CAPITL_*` vào
  sim LAG, nên chịu đúng trần của sim tương ứng (tách ra được bằng `play_type`).
- `NAV_TOTAL_B` (`:55-57`): `TOTAL_NAV = NAV_TOTAL_B × 1e9`, chia đôi **cứng** `BAL = LAG = /2`.

### BẢNG 1 — đường cong chính (16/16 chân self-check **0 VND** cả 2 sổ + EXIT=0)

| NAV | CAGR **thật** | CAGR **lý tưởng** | lệch (lt−thật) | Sharpe | MaxDD | Calmar | IS 14-19 | OOS 20+ | **%bỏ dở TỔNG** |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1B | 25,90% | 23,81% | **−2,09** | 1,67 | −17,7% | 1,46 | 24,19% | 27,38% | 17,5% |
| 5B | 29,50% | 23,36% | **−6,14** | 1,86 | −17,9% | 1,65 | 28,37% | 30,42% | 28,6% |
| 10B | 28,57% | 23,18% | **−5,39** | 1,81 | −17,3% | 1,65 | 26,47% | 30,42% | 33,0% |
| 20B | 28,14% | 22,95% | **−5,19** | 1,83 | −17,4% | 1,61 | 25,80% | 30,25% | 40,7% |
| 30B | 29,26% | 22,89% | **−6,37** | 1,91 | −18,0% | 1,63 | 25,64% | 32,64% | 44,2% |
| **50B = pin R3** | **28,86%** | 22,79% | **−6,07** | 1,90 | −17,8% | 1,62 | 27,09% | 30,48% | 50,8% |
| 75B | 28,05% | 22,86% | **−5,19** | 1,87 | −18,3% | 1,53 | 26,23% | 29,73% | 54,6% |
| 100B | 27,17% | 22,83% | **−4,34** | 1,83 | −18,9% | 1,43 | 25,02% | 29,16% | 58,2% |

### BẢNG 2 — %vị thế bỏ dở TÁCH THEO SỔ (chân thật) — đơn điệu tăng ở cả 3 sổ, không ngoại lệ

| NAV | BAL | **LAG** | CAPIT | vốn kẹt B (BAL/LAG/CAPIT) |
|---:|---:|---:|---:|---:|
| 1B | 0,4% | **25,2%** | 0,0% | 0,3 / 5,0 / 0,0 |
| 10B | 14,0% | 41,0% | 2,0% | 59,3 / 95,9 / 2,6 |
| 50B | 40,7% | **56,6%** | 11,3% | 616,8 / 773,7 / 36,1 |
| 100B | 53,3% | 62,0% | 22,7% | 1407,8 / 1764,7 / 113,0 |

Ngưỡng vượt 10% bỏ dở: **LAG đã vượt từ TRƯỚC 1B** (25,2% @1B = tại NAV LIVE hôm nay) · **BAL**
giữa 5B–10B · **CAPIT** giữa 30B–50B. (`LAG 56,6% @50B` khớp job `Taylor_20260804_085248`.)

### Vì sao "lý tưởng" lại TỆ hơn — đo, không lập luận
Nhóm `ONLY_IDEAL` (mã **chỉ** mở được vị thế khi bỏ trần) hút **11,0% → 33,1%** tổng vốn quay vòng
(NAV 1→100B) nhưng chỉ lãi **+1,55 / +0,63 / +2,60 / +2,24 %/vòng** so với **+7,02 / +7,41 / +7,42
/ +7,65** của nhóm chung ⇒ chênh **−4,82 đến −6,78pp mỗi vòng**, chủ yếu sổ LAG (175/206 vòng
@50B). Dose-response rõ theo NAV. ⇒ **trần thanh khoản đang hoạt động như BỘ LỌC CHỌN MÃ có lợi,
không phải chi phí.** Trùng khớp hiện vật đã đo độc lập 2026-07-21 (microcap `liq<=0`: −1,11%/vòng
vs +4,82%). ⚠️ Bộ lọc này **rẻ phi thực tế**: `ABANDONED_REFUND` bán lại ngay trong ngày theo giá
hôm đó, chỉ mất phí — ngoài đời lệnh mua dở không tự hoàn tiền ⇒ **"lợi ích" này không chuyển
thành tiền thật được.**

### Robustness — cái nào thật, cái nào reshuffle-luck (per-year LOO, 1B→100B)
- **Chân LÝ TƯỞNG: 13/13 năm cùng dấu** ⇒ hiệu ứng THẬT. **Chi phí capacity SẠCH** (kênh còn lại:
  `exit_slippage_tiered` theo %ADV + trần ADV rổ parking + ngưỡng lệnh tối thiểu), so với 1B:
  **−0,45pp @5B · −0,63 @10B · −0,86 @20B · −0,92 @30B · −1,02 @50B · −0,95 @75B · −0,98 @100B**
  → **vượt 1pp ở ≈50B rồi BÃO HOÀ** (không xấu thêm tới 100B).
- **Chân THẬT: chỉ 5/13 năm** ⇒ **RESHUFFLE-LUCK**. Mức "50B > 1B" (+2,96pp) là hiệu số ròng của
  dao động lớn ngược chiều (2014 +11,45pp, 2021 +25,93pp bù trừ 2024 −10,39pp, 2019 −5,40pp).
  ⚠️ **KHÔNG đọc "28,86% @50B > 25,90% @1B" là "bơm vốn thì lãi hơn"**, và **KHÔNG đọc "5B =
  29,50% là mốc NAV tối ưu"** — cả hai nằm gọn trong biên độ hiện vật.
- **DSR/PBO KHÔNG tính, CÓ Ý**: không cấu hình nào được CHỌN để wire, 16/16 chân báo cáo hết,
  không lọc. Kiểm định đúng cho câu hỏi này là per-year LOO — đã làm, đã bác bỏ chân THẬT.

### Trả lời "khi nào đừng bơm thêm vốn"
Ràng buộc đang cắn **KHÔNG PHẢI lợi nhuận mà là THI HÀNH**, và nó cắn **ngay ở quy mô hiện tại**
(LAG 25,2% bỏ dở @1B). Chi phí lợi nhuận đo được khi bơm tới 50B chỉ **~1pp CAGR**.
**Không con số nào ở đây đủ tư cách làm căn cứ DUY NHẤT cho quyết định bơm vốn thật.**

### Giới hạn (phải đọc cùng mọi số ở trên)
1. **Toàn bộ đường cong treo trên MỘT tham số CHƯA NEO**: trần **20% ADV/phiên**, trong khi fill
   THẬT của DNSE mới xác nhận tới **~3,86% ADV/phiên** và 90-96% phiên-fill mô phỏng nằm **Ở
   TRẦN** (`kb/projects/lag-adv-filter-tracking.md`, mốc cứng 2026-12-15 / 2027-03-31) ⇒ Bảng 2 là
   **cận dưới**.
2. **%bỏ dở là cận dưới lần 2**: lệnh khớp **0 cổ** không sinh dòng log nào (chỉ
   `skipped_for_liquidity += 1`).
3. **Không tách được capacity ở tầng VÀO lệnh** khỏi hiệu ứng chọn mã — thuộc tính CẤU TRÚC của
   engine (bỏ trần đồng thời đổi cả tập mã giao dịch được). Muốn tách phải lọc thanh khoản ở
   **tầng TÍN HIỆU** — thí nghiệm khác, **chưa chạy**.
4. `NAV_TOTAL_B` chia đôi cứng BAL/LAG 50/50 ⇒ **không** trả lời "đổi tỷ lệ 2 sổ theo quy mô".

### Môi trường & tính toàn vẹn
Snapshot `bq_cache_asof20260729_postrestate`, `BQ_CACHE_THREADS=1`, `$DNA_PYEXE`,
`AUDIT_END=2026-06-19`, `universe_pit`, `LAG_ADV_BASIS=price`, `ETF_LIQ=custompitg BASKET_WT=namecap
BASKET_SELECT=yieldcombo PARK_STATES="3:0.7"`. **`EXP_TAG` set trên MỌI chân** ⇒ CSV canonical
`..._wtnamecap.csv` **KHÔNG bị đụng** (coding_guidelines §8). Cổng chống no-op im lặng
(`[CAPACITY] LIQ_UNCAP=… | BAL cap=… | LAG cap=… | NAV_TOTAL_B=…` + `assert`): **16/16 chân xác
nhận đúng cấu hình**. Chân control tái lập TUYỆT ĐỐI: `cap1b_real` = 17,64B/25,90%/1,67/−17,7%/1,46
(trùng `n1_ctrl` job `Taylor_20260804_085248`), `cap50b_real` = 1.178,01B/28,86%/1,90/−17,8%/1,62
(trùng pin R3). **Production KHÔNG đụng**: `git diff` sạch trên `pt_v23_audit_2014.py` và
`simulate_holistic_nav.py`; knob `LIQ_UNCAP` chỉ tồn tại trong bản sao nghiên cứu
`exp_capacity_20260804/pt_v23_capacity.py` (diff = **đúng 3 hunk**).

**quant-skeptic: ✅ CONFIRMED (high)** — tự tái lập độc lập 4 hạng mục: diff 3 hunk chỉ chạm
`liquidity_volume_pct`; `cap1b_real` byte-identical với `n1_ctrl`; `cap50b_real` byte-identical với
pin R3; tự chạy lại `decomp.py 1 50` khớp §5 và tự tính lại per-year LOO từ khối `ANNUAL` thô
(lý tưởng 13/13 âm, thật đúng 5/13 — mọi giá trị pp khớp tới 2 chữ số thập phân).

**Báo cáo:** `mike/agents/Taylor/research/capacity_curve_nav_20260804.md` ·
**Hiện vật:** `mike/agents/Taylor/exp_capacity_20260804/` (16 log `cap{NAV}b_{real|ideal}.log` +
`capacity_curve_raw.csv` + `collect.py` + `decomp.py` + `run_cap.sh` + `pt_v23_capacity.py`).
CSV audit: `data/v23_golive_audit_..._exp_cap{NAV}b_{real|ideal}_univpit_nav{NAV}B.csv` (16 file).

### BỔ SUNG attempt-2 cùng ngày — ĐỘ NHẠY THEO TRẦN FILL: trần capacity ĐÃ ĐỊNH VỊ ĐƯỢC ở **~10–20B**, KHÔNG phải ≈50B

quant-skeptic CONFIRMED mục trên nhưng nêu `killer_objection`: cả đường cong treo trên trần **20%
ADV/phiên** (≈5× fill THẬT DNSE ~3,86%) mà **chưa chân nào chạy ở trần chặt hơn**. Đã chạy chân
THẬT ở **`LIQ_PCT=0.04`** cho **cả 8 mốc** ⇒ **24 chân (8 NAV × 3 biến thể), self-check 0 VND
24/24**, cổng `[CAPACITY]` khớp trần đang chạy 24/24.

⚠️ **Lỗi hạ tầng đã bắt** (đúng loại bẫy `run_jit.sh` 2026-08-03): knob `LIQ_PCT` được **khai báo +
gắn hậu tố tên file** `_liqpct0p04` nhưng **KHÔNG áp** vào `LIQ_FULL`/`LIQ_LAG` (vẫn hardcode 0,20)
⇒ chân sensitivity sẽ **mang tên khác mà trùng byte** với chân 20% (**no-op im lặng**). Đã wire +
thêm `assert` thứ 2. **Regression**: chạy lại `cap50b_real` ở mặc định 0,20 cho log **byte-identical**
với bản gốc (trừ dòng đồng hồ cache) ⇒ sửa là **no-op tuyệt đối ở mặc định**, 16 chân gốc không đổi.

| NAV | CAGR @20% | **CAGR @4%** | Δpp | Calmar @4% | %bỏ dở TỔNG @4% (@20%) |
|---:|---:|---:|---:|---:|---:|
| 1B | 25,90% | 29,22% | +3,32 | 1,63 | 27,0% (17,5%) |
| 5B | 29,50% | 29,08% | −0,42 | 1,61 | 40,8% (28,6%) |
| **10B** | 28,57% | **29,70%** ← đỉnh | +1,13 | **1,69** | 50,1% (33,0%) |
| 20B | 28,14% | 28,04% | −0,10 | 1,50 | 57,4% (40,7%) |
| 30B | 29,26% | 26,87% | −2,39 | 1,37 | 61,7% (44,2%) |
| 50B | 28,86% | 24,50% | **−4,36** | **1,11** | 66,6% (50,8%) |
| 75B | 28,05% | 23,55% | −4,50 | 1,13 | 70,7% (54,6%) |
| 100B | 27,17% | **21,92%** | **−5,25** | **1,02** | 72,1% (58,2%) |

**3 kết luận:**
1. **Kết luận định tính SỐNG SÓT 7/8 mốc** — chân lý tưởng vẫn thấp hơn chân thật ở cả 2 trần ⇒ cơ
   chế "trần thanh khoản = bộ lọc chọn mã có lợi" **không phải hiện vật của tham số 20%**. **Ngoại
   lệ 100B: ĐỔI DẤU (lệch +0,91)** — mốc đầu tiên ràng buộc capacity thật thắng hẳn lợi ích bộ lọc.
2. **Ở trần neo theo fill thật, đường cong có hình dạng KINH ĐIỂN mà trần 20% che mất**: đỉnh
   **10B (29,70%)** rồi giảm **ĐƠN ĐIỆU** tới 100B (21,92%). Ở trần 20% đường này gần như **phẳng**
   ⇒ **chính tham số chưa neo đã xoá mất tín hiệu capacity.**
3. ⇒ **TRẦN CAPACITY THỰC DỤNG = ~10–20B**: mất **>1pp so với đỉnh ngay ở 20B** (−1,66pp), rồi
   −2,83 @30B · −5,20 @50B · −6,15 @75B · −7,78 @100B; Calmar 1,69 → 1,02; MaxDD −17,6% → −22,1%.
   Sụt giảm 10B→50B **bền hơn hẳn: 11/13 năm** (so với 8/13 ở trần 20%). ⚠️ **Dòng "~1pp ở ≈50B"
   của mục trên đọc là CẬN DƯỚI LẠC QUAN** — nó đến từ chân LÝ TƯỞNG (chỉ còn slippage-thoát), không
   phải chi phí nhà đầu tư thật gánh.

**Giới hạn:** `LIQ_PCT=0.04` là **một** giá trị thay thế hợp lý, **không phải giá trị đúng đã đo** —
sự thật nằm giữa 4% và 20%, nên **vị trí đỉnh 10B sẽ trôi lên** nếu fill thật hội tụ về 8–10%. Chỉ
tích luỹ fill THẬT mới đóng được (mốc cứng **2026-12-15 / 2027-03-31**). CHƯA chạy: quét
`LIQ_PCT ∈ {0.04…0.20}` ở NAV cố định để biết **độ dốc** chỗ sụp thay vì 2 đầu mút.
**Không con số nào ở đây đủ tư cách làm căn cứ DUY NHẤT cho quyết định bơm vốn thật.**

**quant-skeptic: ✅ CONFIRMED (high)** — tự chạy lại `sens.py`, tái lập S1/S2/S3/S5 đúng từng số;
tự diff `cap50b_real.log.orig` xác nhận fix là no-op ở mặc định; xác nhận `LIQ_PCT=0.04` **không
phải tham số được dò tìm** mà neo vào số fill thật đã pin (`lag-adv-filter-tracking.md:150,173,228`);
IS/OOS đều xấu đi @50B/4% (IS 27,09→20,72; OOS 30,48→28,10) ⇒ không phải hiện vật riêng IS.
(Log: `mike/logs/verify_20260804_114135.log`.) Verify này chạy khi mới có 3/8 mốc; 5 mốc bổ sung
sau đó dùng **cùng hạ tầng, cùng cổng chống no-op, cùng self-check** và chỉ **củng cố** kết luận
(định vị được đỉnh mà lần verify đó nêu là còn "bracket, chưa định vị").

**Báo cáo:** `mike/agents/Taylor/research/capacity_curve_nav_20260804.md` **§10** ·
**Hiện vật bổ sung:** `cap{1,5,10,20,30,50,75,100}b_real_liqpct0p04.log` (8 log) + `sens.py` +
`sens_liqpct_raw.csv` + `cap50b_real.log.orig` (đối chứng regression).

---

## KẾT QUẢ THAM CHIẾU phiên 2026-08-18 — Dividend Yield Floor (sàn giá từ cổ tức tiền mặt)

**Job** `Taylor_20260818_024006` (tiếp `_021828`) · **PREREG** khoá trước ở `mike@beabb4f8`
(§9 GO/NO-GO không sửa sau khi nhìn số) · **Outcome** `mike@f81cbb96` ·
**Báo cáo** `mike/agents/Taylor/research/dividend_yield_floor_20260818/FINDINGS.md`

**Câu hỏi (của user):** mã trả cổ tức tiền mặt ổn định nhiều năm **không giảm mạnh** khi tỉ suất
cổ tức chạm/vượt lãi suất huy động ⇒ có "sàn giá tự nhiên" không? PREREG khoá trước rằng đây là
claim về **ĐUÔI TRÁI**, không phải về lợi suất trung bình, và đặt 2 chân đồng-primary.

### VERDICT: **CONFIRMED chân H2 (drawdown) · KHÔNG ĐẠT chân H1 (lợi suất)**

**Test B — episode chạm sàn** (`prox ∈ [0,97;1,03]` tiếp cận TỪ TRÊN; chứng = NON-PAYER cùng ngày,
cùng ICB industry, `rvol_60` ∈ [0,8;1,25]×, ≤3 mã gần nhất), horizon primary **60 phiên**:

| | n | mean | CI 95% | t (two-way cluster) |
|---|---:|---:|---|---:|
| **ΔMDD_60 (sự kiện − chứng)** | **412** ep / 188 mã / 127 tháng | **+3,46 pp** | [+2,15;+4,79] | **+5,14** |
| IS (≤2019) | 136 | +4,53 | [+2,49;+6,79] | +4,11 |
| OOS (≥2020) | 276 | +2,93 | [+1,38;+4,56] | +3,48 |
| ΔBHAR_60 (cùng cặp) | 412 | +2,56 | [−0,55;+5,51] | +1,61 ❌ |

P(MDD_60 < −10%) = **42,7%** (sự kiện) vs **57,0%** (chứng) · P(< −20%) = 18,2% vs 26,5%.

**Bảng 4 ngưỡng CỐ ĐỊNH (trọng tài §7.1 — miễn nhiễm hindsight của `deposit_rate_vn.py`):**
5% +2,65 (t=3,98) · 6% +2,52 (t=4,20) · 7% +3,69 (t=6,01) · 8% +3,82 (t=6,33). **4/4 dương,
mọi nhánh IS lẫn OOS đều dương và có ý nghĩa.**
Bỏ CRISIS+EX-BULL: +2,97 (t=4,92, giữ 86%) · STABLE-5: +3,46 (t=5,36) · dương ở CẢ 5 state DT5G.
LOO-year: năm gánh nhiều nhất **2022 = 20,9%** (< ngưỡng 60% §7.3), 0 lần đổi dấu.

**Test A (crossing ngưỡng, chân H1) KHÔNG ĐẠT:** BHAR_60 = +0,64 (t=0,67), **median −0,97**,
lật **âm** khi bỏ CRISIS+EX-BULL (−0,14), và **2022 gánh 68,4% > 60%** ⇒ §7.3 tự động hạ WEAK.
Ở 4 ngưỡng cố định BHAR_60 tăng **đơn điệu** 5%→8% (−0,36 → +4,65) = chữ ký **deep-value**, không
phải chữ ký "sàn". **Không tuyên bố gì từ chân này.**

### ⚠️ HẠN CHẾ QUYẾT ĐỊNH — placebo ghép cặp KHÔNG bằng 0
Placebo (§8, ngày giả `t−250` phiên, **re-match đầy đủ** — deviation D4): ΔMDD = **+1,29 pp**
(t=1,77). Phần **ròng sự kiện−placebo = +2,08 pp, t=1,63, CI[−0,34;+4,82] CHỨA 0**.
⇒ **Độ lớn quy được cho cơ chế là ~+2 pp, KHÔNG phải +3,5 pp**, và ở tiêu chuẩn chặt nhất nó
**chưa đạt** t≥2,0. §9 không đặt placebo-net vào GO/NO-GO nên không lật verdict — nhưng
quant-skeptic có lý do chính đáng để lập luận WEAK. **Câu hỏi mở, chưa đóng.**
Falsification xa-sàn (`prox>1,3`, n=1.391): +0,70 (t=1,84) — hiệu ứng **gần như biến mất** khi
không ở sàn ⇒ ủng hộ tính đặc thù của vị trí "ở sàn".

**Hạn chế khác:** ngân hàng **n=3** ⇒ §7.4 KHÔNG chạy được, mọi kết luận chỉ về **phi ngân hàng** ·
`ticker.DY` trùng khớp **tuyệt đối** (ρ=1,0000, max|Δ|=2,8e-14) ⇒ **chung nguồn upstream**, xác nhận
công thức/đơn vị chứ **KHÔNG** phải nguồn kiểm chứng độc lập · hiệu ứng nằm ở **giữa** phân phối
(gap p50 4,3pp) hơn là ở **đuôi** (gap p10 3,6pp) — ngược với cơ chế "dòng tiền đỡ giá" ·
chạm sàn **vẫn** sụt trung bình −10,8%.

**Selfcheck 20/20 PASS**, byte-identical dưới `env -u TZ` và `TZ=UTC` (§16). Bao gồm: tái tạo 3 số
headline bằng đường độc lập từ CSV, t-stat two-way cluster tự dựng lại theo định nghĩa CGM, kiểm
đơn vị `value_per_share`, biên PIT trên 200 episode, tính toàn vẹn benchmark EW.

**⛔ KHÔNG WIRE.** Tri thức **định cỡ rủi ro / due-diligence** (cùng loại Sprint 2 corp-action),
**không phải tín hiệu vào lệnh** — chân lợi suất H1 không đạt. Đường đi đúng nếu muốn dùng: `prox`
như **trường thông tin** trong bảng due-diligence, KHÔNG phải gate.
**Deviations D1–D5:** `DEVIATIONS.md`. D2 đáng nhớ nhất — `ticker.Low/High` là giá **hồi tố** còn
`Price` là **thô**; đọc §4.2 đúng chữ (`Price ∉ [Low,High]`) vứt **96%** mẫu (1.469→65 crossing) vì
lệch hệ quy chiếu, không phải vì dữ liệu hỏng.

---

## A1+A2 — Rate-bucket parking & ma trận FORWARD (2026-08-22, job Taylor_20260822_131318)

**⛔ KHÔNG WIRE. Không đề xuất thay đổi production nào.** Tri thức **định cỡ kỳ vọng**, không phải
tín hiệu. Mọi thay đổi rổ/cap/ETF_PARK phải qua quant-skeptic CONFIRMED (§18).

### A1 — `parking_rate_bucket_20260822.md`
Replay rổ `tav2_bq.custom30v_8l` PIT (1.470 dòng / **49 rebal** 2014-08-05→2026-08-05), giá
`ticker.Close` (adj), 2.961 phiên, **thực thi T+1** (`effective_from == rebal_date` ⇒ áp trọng số
mới ngay ngày rebal là nhìn trước). Bucket lãi suất từ `deposit_rate_vn.py`: LOW<5% · MID 5-6,5% ·
HIGH>6,5%. Ngân hàng = `ICB_Code=8355` (18 mã).

**Đối chuẩn đúng của parking = TIỀN NHÀN RỖI 0%/năm** (`ETF_PARK={3:0.8}` thay cash trong sổ BAL),
KHÔNG phải VNINDEX. CAGR rổ, block-bootstrap L=20, CI[5;95]:

| scope | CAGR rổ | CI | đọc |
|---|---:|---|---|
| NEUTRAL/MID | +21,16% | [+3,72; +41,17] | vượt tiền mặt |
| NEUTRAL/LOW | +51,62% | [+9,01; +96,93] | vượt tiền mặt (N=1 chu kỳ) |
| **NEUTRAL/HIGH** | **−0,70%** | **[−22,30; +22,67]** | **KHÔNG vượt tiền mặt** |
| NEUTRAL/* | +18,72% | [+4,82; +34,09] | vượt — nhưng edge đến từ MID/LOW |

⇒ **+7,4pp KHÔNG còn đứng trong bucket hiện tại (6,8% = HIGH).** *(A1 KHÔNG tái tạo +7,4pp — đó là
delta CAGR toàn hệ có/không parking ở pin R3; A1 đo sức sinh lời của chính rổ. Kết luận nói về
CƠ CHẾ, không phủ định số học của 7,4.)*

**Sector-cap ngân hàng:** cap40 −0,32pp / cap50 +0,27pp toàn kỳ; NEUTRAL/* **+1,28 / +1,05pp**;
riêng ALL/HIGH −3,02 / −1,02pp. **Không phải chi phí cấu trúc mà là đánh đổi PHƯƠNG SAI** — toàn bộ
chi phí cap40 đến từ ĐÚNG 1 episode (2022-10→2023-05, −7,28pp) và được bù bởi episode kế (+7,25pp).

**NGƯỢC giả thuyết ban đầu:** nhánh ngân hàng của rổ **không** yếu trong HIGH (bank_ex **+8,45pp**);
cái sập là **NON-BANK** (−3,83pp; CAGR tuyệt đối −7,83%). Không mâu thuẫn finding #5 (+1,0pp) — số
đó đo *cổ phiếu ngân hàng nói chung*, A1 đo *ngân hàng ĐÃ QUA lọc 8L + rẻ theo yieldcombo*.

**Selfcheck 4/4 = 0 VND**: NAV dựng 2 đường độc lập (cumprod daily return vs sổ cái VND từng mã)
cho base/cap40/cap50 + **rổ NGẪU NHIÊN** (30 mã, seed 20260822); max lệch 5,1e-4 VND trên NAV 1 tỷ.
*(Lần chạy đầu lệch 172.406.159 VND — `port_ret` dùng trọng số CÙNG phiên còn sổ cái dùng phiên
trước; đã đưa cả hai về T+1.)* LOO theo năm: 2/2 · 7/7 · 4/4 · 9/9 dương. *(Lần chạy đầu LOO drop
cả năm KHÔNG có phiên trong bucket = no-op ⇒ n_pos giả 9/9 mọi bucket; đã sửa.)*

**Hạn chế lớn nhất:** trọng số ngân hàng của rổ tăng đơn điệu 16,9%→45%→62,6%→65,3%→73,4%→68,4%
→**80,7%** ⇒ cấu hình 74-78% hôm nay chỉ được thử ~3 năm cuối; nửa đầu mẫu cap40 KHÔNG binding
(chi phí 0,00-0,21pp). **Đọc cột episode, đừng đọc dòng ALL/*.** N hiệu dụng = **3 chu kỳ HIGH,
1 LOW, 4 MID** — bootstrap không tạo thêm chu kỳ. Phí/slippage **chưa trừ** (rổ gross).

⚠️ **Caveat nguồn:** `deposit_rate_vn.py` = **CANONICAL-PROXY**, caveat (b): 26 mốc neo hồi tố
CÙNG 1 lần 2026-06-19 ⇒ nhãn bucket quá khứ mang **hindsight bias**, không phải PIT thật.

### A2 — `forward_horizon_matrix_20260822.md` · `forward_matrix.csv`
Forward 60/120/250 phiên kể từ phiên **BƯỚC VÀO** ô (131 lần vào ô / 3.107 phiên), thêm hàng
PARKING (rổ A1) + CAPIT (18 `EVENT_CAPIT` từ **chính file pin R3**).

**BASE RATE vô điều kiện (phải đọc TRƯỚC ma trận):** COMB fwd-250 median **+27,3%, p_pos 92%**
(fwd-120 +12,5% · fwd-60 +5,1%); VNI +8,5% · PARK +13,7%. ⇒ `p_pos = 100%` ở gần mọi ô **là hệ số
nền, KHÔNG phải tín hiệu của ô**.

**Ô hiện tại NEUTRAL+RẺ:** COMB fwd-250 = +33,9% (n=17 chồng lấn) → **+26,9% sau de-overlap
(n độc lập = 6)** ≈ base rate +27,3% ⇒ **không có lợi thế forward đo được**.

**Radar có value gì không** (de-overlap, fwd-250): với **HỆ** RẺ 26,9 / TRUNGTINH 33,9 / ĐẮT 23,3
(n=6/5/4) — không đơn điệu, RẺ dưới base rate ⇒ **nhiễu**. Với **VNI** 16,1/9,7/**3,3** và **PARK**
19,8/20,1/**6,3** — tách được, đơn điệu, ĐẮT tụt hẳn. ⇒ V2.4 **hấp thụ** thông tin radar; đây là
lập luận **ỦNG HỘ giữ Value Radar DISPLAY-ONLY**. Trùng hướng §C.5 `market_regime_probability_20260729`.

**Khác:** CRISIS h=60 là ô DUY NHẤT âm (−1,8%, p_pos 45%) rồi lật ở h=250 (+26,3%, p_beat 95%) ⇒
đừng đánh giá một lần vào CRISIS bằng cửa sổ 3 tháng · PARK là chuỗi DUY NHẤT bị vùng ĐẮT đánh gục
(NEUTRAL|ĐẮT −2,9%, BULL|ĐẮT −1,5%) trong khi COMB cùng ô +26,9/+32,8% · **CAPIT thật = 16 lần,
không phải 18** — 2 dòng `size=0,000` (2022-04-19, 2022-09-28) là gate cấp size **bằng 0**, và cả
hai rơi đúng vào 2022 = 2/3 cửa sổ forward âm ⇒ **gate đã đúng khi từ chối**. Mọi ô CAPIT n≤4 ⇒
**chỉ liệt kê, không p-value**.

**Đuôi trái COMB fwd-250 trong NEUTRAL dương ở mọi zone (+9,0/+17,2/+3,2)** — dấu hiệu **mẫu quá
thuận** (12 năm bull ròng), KHÔNG phải bằng chứng hệ không thể lỗ. Kỳ vọng downside vẫn là
bootstrap 5th-pct DD ~−29%. Chồng lấn nặng (NEUTRAL|RẺ h=250: 14/16 cặp kế tiếp <250 phiên);
confound zone≈kỷ nguyên giữ nguyên.

## B1+B2+B3 phiên 2026-08-22 — exit-theo-regime / breadth-thay-radar / CAPIT-band-guard (job `Taylor_20260822_141143`)

**PAPER-ONLY. Cả 3 hướng đều NO-GO/ARCHIVE — không đề xuất wire gì.** Nguồn: pin R3 2026-08-03
(`..._repin0803_price_univpit.csv`) TX ledger + `tav2_bq.ticker` + `tav2_mike.universe_pit` (PIT).
Báo cáo: `mike/agents/Taylor/research/{bal_exit_dt_candidate,breadth_vs_radar_matrix,capit_radar_band_guard}_20260822.md`.

**Self-check tái dựng NAV từ TX ledger** (điều kiện cần cho cả 3): BAL CAGR 27,57% vs pin 27,57%,
NAV cuối khớp **0 VND** (519.486.726.936); LAG CAGR 28,92% vs 28,89%, NAV cuối lệch 0,28%.

⚠️ **BẪY MANG ĐI — hiệu chỉnh cơ sở giá, BẮT BUỘC cho mọi lần tái dựng ledger từ file pin:**
`tav2_bq.ticker.Close` điều chỉnh NGƯỢC về cơ sở HÔM NAY, engine chạy point-in-time ⇒ `adj_price`
trong TX lệch theo mã/theo kỳ (LHG 2016 tỷ lệ engine/BQ = **1,148**, ITD 1,194). MTM thẳng bằng
`Close` cho sai số giữa đường **10,09% NAV**, DD lệch 2,3pp. Chữa: lấy `adj_price` của TX làm MỐC,
nội suy `f = adj_price/Close`, MTM bằng `Close × f` ⇒ DD lệch còn 0,27pp.

**B1 — BAL exit theo DT downgrade/candidate streak: NO-GO cả 2 variant.** Variant A (committed
downgrade, 156 vị thế/**19 episode**): DD IS −22,49%→−18,39% nhưng **OOS đứng yên** (−18,88%→−18,93%),
Calmar OOS **giảm** 1,81→1,76. Variant B (streak xấp xỉ ≥10 phiên): CAGR FULL −2,71pp, DD OOS
−18,88%→−25,10%. Test sự kiện (`r_avoided` = lợi suất từ exit sớm tới exit gốc; có edge ⇒ phải ÂM):
A **+2,28%** CI[−1,06;+6,06] p=0,195 (dấu NGƯỢC; LOO bỏ 2021 còn +0,2%); B **+10,23%** CI[+4,72;+16,26]
**p<0,001 — ANTI-PREDICTIVE**, ngày trigger dồn cục 04/2024 + 04/2025 = vùng đáy. *Lead ghi lại,
KHÔNG wire*: streak "BASE < COMMITTED" là **tín hiệu ĐÁY** (+10,2% forward, 33 episode).

**B2 — breadth (`%>MA200`, universe_pit PIT) thay Value Radar làm trục 2: trục tốt hơn để MÔ TẢ,
không để wire.** Confound kỷ nguyên **breadth thắng dứt khoát**: 0% số năm bị một nhãn chiếm ≥90%
phiên (share nhãn trội TB 57%) vs radar **54%** (share TB 84%). n_effective: **262 episode vs 131 =
gấp 2,0×** (median 6 vs 5 năm/ô). **Nhưng vẫn 0/27 ô PASS BH FDR 10%** (radar: 0/24 — hoà). Marginal
nhìn như phát hiện (COMB excess LOW +27,1 / MID +10,8 / HIGH +5,4pp, đơn điệu, IS≈OOS, LOO 13/13
không đảo dấu) **bị 2 kiểm tra phá**: (a) **trễ nhãn 1 phiên** ⇒ đơn điệu biến mất (LOW +24,9 > HIGH
+17,4 > MID +8,4) và VNI trong ô LOW nhảy −19,2%→**+1,9%** (`corr(pct252_t, r_vni_t)=+0,109` vì
`breadth_t` dùng `Close` phiên t); (b) **khử beta** (0,43/0,59/0,55) ⇒ alpha LOW +16,3 / MID +20,2 /
HIGH +28,1 — **thứ tự ĐẢO NGƯỢC**. ⇒ Đề xuất quy trình chi phí 0: **dùng breadth-tercile PIT làm
trục 2 mặc định cho mọi phân tích conditional thay radar zone**; radar giữ DISPLAY-ONLY (§6b).

**B3 — CAPIT × radar band guard (radar<20 ⇒ size ×0,5): ARCHIVE, giả thuyết bị bác NGƯỢC CHIỀU.**
Chỉ **4/16** lần fire ở radar<20 (2016-01-18 r19,5 · 2023-10-30 r3,2 · 2024-08-05 r18,1 · 2025-04-03
r9,1). **VNI fwd-250 sau 4 lần đó: median +30,6%, cả 4 trong [+20,7;+36,4], không lần nào âm** (nhóm
radar≥20: median +11,9%, dải [−8,0;+62,1]). EXCESS@250 −18,8pp (p_perm 0,156) là **ảo giác mẫu số**:
COMB@250 hai nhóm bằng nhau (+36,7 vs +36,9%), chênh nằm ở VNI. NAV giả định: BAL ΔCAGR −0,01pp
ΔDD **−0,14pp**, LAG ΔCAGR −0,29pp ΔDD −0,11pp ⇒ **mất CAGR VÀ DD xấu đi**, không phải đánh đổi.
⚠️ **Bẫy chung mang đi**: Phụ lục C nói `P(bear | radar 0-20)=20,9%` **không điều kiện**; áp nó lên
**tập con có điều kiện** (sự kiện CAPIT = đã có drawdown 52 tuần) là sai — giao 2 điều kiện = "rẻ
VÀ đã rơi đủ sâu" = mô tả của ĐÁY. Không mâu thuẫn, chỉ là hai điều kiện khác nhau.

---

## 2026-08-23 — POST-SHOCK BASE FORMATION (event study, KHÔNG phải NAV backtest) — **INCONCLUSIVE, nghiêng REFUTE**

Job `Taylor_20260823_025658` (ý tưởng user/John, dispatch Mike). **PREREG commit `1a3bf8b0` viết
TRƯỚC kết quả** — `agents/Taylor/research/postshock_base_formation_prereg_20260823.md`.
Báo cáo: `agents/Taylor/research/postshock_base_formation_20260823.md` (commit `912c54a8`).

**Tái lập** (không có `AUDIT_END` vì đây là event study trên dữ liệu lịch sử, không phải NAV sim;
đông cứng bằng CSV + panel pull):
```bash
cd mike/agents/Taylor/research/postshock_20260823
$DNA_PYEXE pull_data.py                                  # panel.parquet (gitignored, 24MB, tái tạo được)
$DNA_PYEXE postshock_base_formation_20260823.py          # seed 20260823, threads=1
$DNA_PYEXE sensitivity_exploratory.py                    # EXPLORATORY §7, ngoài prereg
```
Nguồn PIT: `tav2_mike.universe_pit` (universe) · `tav2_bq.ticker` (Close ADJUSTED, Volume) ·
`tav2_bq.fa_ratings_8l` (rating as-of). Dữ liệu tới **2026-08-21**.
CSV đông cứng: `postshock_events_20260823.csv` (1.614 sự kiện × 60 cột) ·
`postshock_{stats,tailrisk,desc,walkforward,sensitivity}_20260823.csv`.

**Định nghĩa** (chốt trước): shock = giảm ≥25% từ đỉnh rolling-60 phiên trong ≤20 phiên · đáy xác
nhận PIT (5 phiên không phá đáy) · nền K=20 phiên cần ĐỦ 3: vol < 0,5× vol nhánh rơi ∧ turnover
< 0,5× ∧ higher-low. Entry T+1. Độc lập = cooldown 250 phiên/mã.

| Kết quả (RATING_OK, entry (b) chờ nền, median) | H=60 | H=120 | H=250 |
|---|---:|---:|---:|
| excess vs VNINDEX | **−5,94%** | **−8,80%** | **−20,12%** |
| CI 95% (cluster block bootstrap L=20, 10k) | [−13,1;−2,8] | [−15,2;−2,0] | [−32,2;−11,6] |
| paired (b)−(a) | −3,63% | +0,43% (p=0,301) | −2,06% |

**0/12 test qua BH FDR 10%** (p nhỏ nhất trong họ = 0,255, thuộc nhóm n=3). CI của excess **nằm
TRỌN dưới 0** ⇒ bằng chứng có ý nghĩa theo hướng NGƯỢC. Cổng rủi ro đuôi **KHÔNG ĐẠT**:
`P(maxDD250 ≤ −30%)` 51,2% (a) → 48,8% (b), Δ=−2,4pp, p=0,366.
N: 1.614 shock độc lập / 56 tạo nền (**3,47%**) / RATING_OK **45** (33 cụm tháng) · RATING_BAD **3**
(không kết luận được) · RATING_NA 8. IS/OOS: excess âm cả hai giai đoạn.

**Self-check**: recompute từ BQ TRỰC TIẾP 30/30 con số khớp (max diff 5,6e-17) · assert look-ahead
PASS (`entry_b = t_b+21` phiên trên cả 56 ca) · "0 VND" KHÔNG áp dụng (không mô phỏng NAV, đã khai
trước ở prereg §5.3.5).

⚠️ **BẪY MANG ĐI — quan trọng hơn cả kết quả**: **0/10 case chủ chốt của playbook
`calculated_fear_state_backstop.md` lọt vào mẫu.** Bộ lọc **tốc độ ≤20 phiên** loại PNJ 2015
(speed 47) · HPG 11/2022 (DD −50,2% nhưng 93/93 phiên đủ biên độ đều speed ≥21) · TV1 2026
(speed 57); VEA 2019 DD −24,5% chưa chạm ngưỡng; OGC 10/2014 bị COOLDOWN từ sự kiện 04/2014;
TIS `in_universe`=0/213. ⇒ **Khủng hoảng doanh nghiệp thật ở VN sập CHẬM (40-60 phiên).** Ai
dựng lại nghiên cứu loại này: đừng mặc định "shock = sập nhanh".
⚠️ **`tav2_bq.ticker` có 0 dòng FLC toàn lịch sử** — mã huỷ niêm yết bị xoá SẠCH khỏi bảng nguồn,
không phải chỉ cụt chuỗi ⇒ mọi thống kê rủi ro đuôi trên bảng này là **CẬN DƯỚI**.

**Sensitivity EXPLORATORY** (ngoài prereg, sau self-check): 6 cấu hình speed{20,40,60} ×
ngưỡng nén{0,5;0,7}, tới n=296 sự kiện RATING_OK → **18/18 điểm ước lượng excess đều ÂM**
(−4,2%…−20,1%), paired âm 17/18, và ở cả 3 cấu hình ratio=0,7 chờ nền còn **TĂNG** tail risk.
⇒ kết luận âm KHÔNG phải artifact ngưỡng.

**Số nền tảng đáng nhớ (n=1.536 sự kiện độc lập, 2008-2026)**: mua cổ phiếu vừa sập ≥25% **không**
có bộ lọc định tính → median thua VNINDEX **6,7 / 8,3 / 15,4pp** ở 60/120/250 phiên; **54,5%**
sập tiếp ≥30% trong một năm. Gross, chưa trừ phí/slippage/thuế.

**KHÔNG wire.** Khuyến nghị: đóng sổ nhánh "base formation như tín hiệu định lượng"; giữ playbook
§3 tranche T2 như **kỷ luật chia tranche hạ giá vốn**, không phải tín hiệu tăng xác suất thắng
(sửa file KB ⇒ ghi `.proposed` theo §13, cần Mike/user duyệt).

## KẾT QUẢ THAM CHIẾU phiên 2026-08-23 — Phase 1 margin theo KHOẢNG CÁCH ĐỊNH GIÁ (NO-GO)

Job `Taylor_20260823_120317` · RESEARCH-ONLY, production **không bị sửa**.
Prereg `e27e5ec1` (commit TRƯỚC khi chạy) · kết quả `bd834070` · verify `95af3268`.
Artifact: `mike/agents/Taylor/research/margin_valuation_spread_phase1_20260823/`.

Harness: `engine_p1.py` (= `exp_margin_kelly/p5_engine/engine_lever.py` + 2 hunk khai trước),
lệnh pin R3 nguyên văn + `BQ_LOCAL_CACHE=data/bq_cache_asof20260729_postrestate`,
`BQ_CACHE_THREADS=1`, `$DNA_PYEXE`. 27 leg (9 biến thể × 3 lãi vay) + 5 leg LOO + 2 leg validation.

**Điều kiện tin cậy (cả 2 PASS trước khi đọc số):** control `f=1,0` tái lập TUYỆT ĐỐI pin R3
(CAGR 28,8627% / MaxDD −17,7851% / Calmar 1,6229 / NAV cuối 1.178,0099B / IS 27,0925% / OOS 30,4786%);
`engine_p1.py` INERT vs `E125_f13` (2026-08-03) = **0 VND / 3.107 phiên**. `self-check 0 VND` mọi leg.

**Số chính @ lãi vay THẬT 12,5%/năm (gói 1840), dCAGR so BASE `f=1,0`:**
V0 (production `dd52<=-20%`, f=1,3) **+0,586pp** · V1 +0,540 · V2 +0,137 (N=1) · V3 +0,663 ·
V4 +0,642 · V5 +0,137 (N=1) · V6 +0,135 (N=1, f=1,5) · V7 +0,578 · V8 +0,586 (≡ V0, **0 VND**).
dMaxDD xấu nhất −0,040pp. **V7 − V0 = −0,0086pp CAGR, −0,0179pp IS** ⇒ cổng G1 **FAIL** ở cả 3 mức lãi vay.

**Margin call (maintenance 40% / liquidation 30%, số THẬT gói 1840):** 0 call / 0 liquidation trên
27 leg; equity_ratio mỏng nhất **87,24%** (2014-05-13, V3) — cách ngưỡng gọi ký quỹ 47,24pp.

**PBO/CSCV** (N_trials = 8): 0,071 / 0,124 / 0,080 tại S = 8/12/16.

> ⚠️ **THƯỚC ĐO NHIỄU — con số quan trọng nhất của mục này, phải trích kèm mọi so sánh trong họ
> backtest full-run V2.4:** biên độ nhiễu path của harness đo được = **0,3854pp CAGR**
> (V3 vi phạm đơn điệu theo lãi vay: +0,2779pp@10% → +0,6633pp@12,5%, không thể về kinh tế; kiểm
> chứng độc lập: đóng góp biên của ĐÚNG 1 sự kiện E6 đổi dấu +0,3751 → −0,0211pp). Đã loại trừ lỗi
> cấu hình (`leveraudit.csv` xác nhận cùng 5 sự kiện, `loan_vnd` lệch < 0,05%).
> **Mọi chênh lệch < ~0,4pp CAGR giữa hai cấu hình trong họ này nằm DƯỚI ngưỡng phân giải của công cụ.**

**Verdict: NO-GO** — 3/6 cổng prereg FAIL (G1, G3, G6); G2 chỉ qua tầm thường vì chính control cũng qua.
quant-skeptic **CONFIRMED (high)**, `mike/logs/verify_20260823_132019_3012254.log`.
Đóng hướng, không wire, không shadow-monitor cho cơ chế sizing. `capit_margin_lever` giữ nguyên.

## BACKTEST 2008-2026 V2.4 FULL WINDOW (2026-08-25, quant-skeptic CONFIRMED)

Job `Taylor_20260825_055651` (backtest gốc) + `Taylor_20260825_074227` (đính chính 2 lỗi sau
quant-skeptic). Artifact: `agents/Taylor/research/backtest_2008_v24_20260825.md`, engine
`agents/Taylor/research/backtest_2008_v24_20260825/engine_2008.py`, log
`agents/Taylor/research/backtest_2008_v24_20260825/logs/{scenarioA_baseline,scenarioB_production}.log`.
RESEARCH-ONLY — **KHÔNG đổi production, KHÔNG tuning tham số** (mở rộng cửa sổ backtest lùi về
2008, dùng `universe_pit` + state đọc lại qua `get_macro_state()` trực tiếp — KHÔNG phải
`tav2_bq.vnindex_5state_dt5g_live`, xem cảnh báo bên dưới).

**Kịch bản B (production V2.4: allocator + `capit_margin_lever` f=1.3 + PIT filter, NAV 50B =
25B BAL + 25B LAG), FULL WINDOW 2008-2026:**
- CAGR 28,71% · Sharpe 1,90 · MaxDD −17,6% · Calmar 1,63.
- Self-check 0 VND (BAL và LAG, cả 2 scenario). quant-skeptic verdict **CONFIRMED (medium
  confidence)** — `mike/bus/inbox/quant-skeptic.jsonl` topic `VERIFY: backtest-2008-v24-full`,
  2026-08-25T07:29:46Z.

**OOS 2014-2026 (kịch bản B) — đối chiếu pin R3:**
- CAGR 28,71% / Sharpe 1,90 / MaxDD −17,6% / Calmar 1,63 — khớp pin R3 (28,86% / 1,90 / −17,8% /
  1,62, xem `## KẾT QUẢ THAM CHIẾU phiên 2026-06-19`) trong dung sai đã khai (≤1pp CAGR/≤0,1
  Sharpe). Delta −0,15pp CAGR do DT5G tính bằng `get_macro_state()` trực tiếp (job này) khác
  nguồn với bảng LIVE `vnindex_5state_dt5g_live` (pin R3) — quant-skeptic đã recompute độc lập
  qua BQ và xác nhận khớp trong dung sai. **Không đổi kết luận production.**

**IS 2008-2013 (chỉ tham khảo — KHÔNG PHẢI production claim):**
- CAGR 0,35% · Sharpe 0,10 · MaxDD −7,9% · Calmar 0,04 (kịch bản B); Scenario A (không lever)
  0,42% / 0,12 / −7,8% tương tự — delta B−A gần như 0 vì lever không có cơ hội hoạt động (xem dưới).
- **3 lưu ý bắt buộc khi đọc con số IS này:**
  1. 8L rating composite 2008-2012 gần như chỉ có nhánh PE hoạt động — PCF/PS coverage ~0% giai
     đoạn này (xem `agents/Taylor/research/backtest_pre2014_feasibility_20260825.md` mục d),
     KHÔNG phải composite 3-lens đầy đủ như production hiện tại.
  2. DT5G ở IS này được tính lại qua `get_macro_state()` gọi trực tiếp (bypass wrapper
     `get_gated_state()`), đọc bảng `tav2_bq.taylor_exp_dt5g_recompute_2008_2026_20260825` —
     **CHƯA từng được A/B validate ngoài cửa sổ 2014+** (module docstring `macro_state_live.py`
     dòng 23-29). Số IS này là "chạy được", không phải "đã kiểm chứng đúng ngoài 2014".
  3. IS gần như đứng yên (invested_bal/lag=0,000 hầu hết 6 năm, kể cả 2009 VNI+57,9% hệ thống vẫn
     +0,00%) là **ĐẶC TÍNH THIẾT KẾ** của DT5G/SIGNAL_V11 (state chưa từng đạt 4/5 BULL/EXBULL
     trong 2008-2013 theo query BQ trực tiếp, và SIGNAL_V11 chỉ gate tier momentum mạnh nhất vào
     state∈{4,5}) — **KHÔNG PHẢI anomaly/bug**. Self-check 0 VND xác nhận sổ sách trung thực.

**`capit_margin_lever` trong Loại-1 (2008-2012) — câu hỏi vẫn CHƯA được test [ĐÍNH CHÍNH]:**
Bản gốc (job `_055651`) đếm nhầm — quant-skeptic phát hiện & Taylor đếm lại trực tiếp từ log
(`[lever-gate-blocked B/L]`/`[capit-lever-force B/L]`, scenario B):
- **10 washout event** có dd52≤−20% trong 2008-2012 (không phải 5) — 2008-01-07, 2008-10-13,
  2008-12-10, 2009-02-05, 2009-12-10, 2010-08-09, 2010-10-20, 2011-08-02, 2011-11-14, 2011-12-23.
- **2 event** tới được tầng lever-gate (không phải 1): 2010-08-09 (`dd_gate_ok=True
  pit_gate_ok=False` — PIT chặn) và 2012-08-23 (`dd_gate_ok=False pit_gate_ok=False` — chặn cả 2
  tầng; dd52=−19,5%, dưới ngưỡng ≤−20% của nhóm washout ở trên nhưng vẫn được CAPIT tier hoá
  thành event lever-gate riêng ở book LAG).
- Không lần nào lever thực sự kích hoạt (FORCE) trong 2008-2012 — 5 lần FORCE thật đều ở Loại-2
  (2018/2020×2/2022). Tổng chi phí vay margin cả 18,6 năm B = 4.054.406.010 VND, 100% từ Loại-2.
- **Kết luận KHÔNG đổi dù sửa số đếm**: N=2 vẫn quá nhỏ để coi là đã test câu hỏi "margin-lever
  có an toàn trong khủng hoảng cấu trúc đa năm (Loại-1) hay không" — nhất quán với finding
  `macro-margin-review` cùng ngày.

**Ghi chú lỗi thứ 2 quant-skeptic phát hiện (đã vá riêng, không ảnh hưởng số trên):** ancillary
PIT-filter sub-analysis (`agents/Taylor/research/pit_filter_full_2007_2026_test.py`) có look-ahead
publication-lag (CPI tag month-start, merge_asof backward không shift) — đã vá bằng hàm
`merge_cpi_pit()` (+1 tháng shift), re-run xác nhận **KHÔNG đổi kết luận** (vẫn 8/8 cluster Loại-1
BLOCKED, 5/5 cluster Loại-2 PASS) — chi tiết
`agents/Taylor/research/capit_margin_pit_filter_full_2007_2026_20260825.md`. Đây là sub-analysis
CHƯA wire vào production, không tự nó đổi số backtest B ở trên.

**Không đề xuất thay đổi production. Không tuning tham số (không cần DSR/PBO).**

## 2026-08-25 — SÀN THANH KHOẢN LAG: ĐỘNG vs TĨNH (job `Taylor_20260825_094721`) — **NO-GO, giữ 2 tỷ cứng**

Research paper-only, **KHÔNG wire**. Engine = bản sao NC `mike/agents/Taylor/exp_lag_advdyn_20260825/pt_v23_advdyn.py`
(khác production đúng 3 khối, no-op khi `mode=static, LAG_ADV_MIN_VND=0`). Production files sạch.
Báo cáo: `mike/agents/Taylor/research/lag_dynamic_threshold_20260825.md` · prereg:
`…/lag_dynamic_threshold_prereg_20260825.md`.

**Chân control tái lập pin R3 TỪNG CHỮ SỐ**: `28,86% / 1,90 / −17,8% / 1,62 / 1.178,01B`;
self-check BAL+LAG = **0 VND trên cả 11 chân**. Đồng thời tái lập từng chữ số job
`Taylor_20260804_080547` (static 1,0B = 32,41 IS 27,58 OOS 37,02; static 2,0B = 32,44 IS 27,52
OOS 37,12) — **lần tái lập độc lập thứ 3** của harness ADV-gate.

Lệnh pin: `BQ_LOCAL_CACHE=data/bq_cache_asof20260729_postrestate BQ_CACHE_THREADS=1 NAV_TOTAL_B=50
ETF_LIQ=custompitg BASKET_WT=namecap BASKET_SELECT=yieldcombo PARK_STATES="3:0.7"
AUDIT_END=2026-06-19 LAG_ADV_BASIS=price $DNA_PYEXE … v23a none postbull 0 edge` + `EXP_TAG` mọi chân.

| Chân | CAGR | Sharpe | MaxDD | Calmar | NAV | IS | OOS |
|---|---|---|---|---|---|---|---|
| control ADV=0 | 28,86% | 1,90 | −17,8% | 1,62 | 1.178,01B | 27,09% | 30,48% |
| static 1,0B | 32,41% | 1,92 | −18,3% | 1,77 | 1.652,88B | 27,58% | 37,02% |
| static 1,5B | 32,40% | 1,93 | −18,3% | 1,77 | 1.650,54B | 27,66% | 36,90% |
| **static 2,0B (baseline)** | **32,44%** | 1,93 | −18,2% | 1,78 | 1.656,39B | 27,52% | 37,12% |
| static 3,0B | 32,10% | 1,90 | −18,2% | 1,76 | 1.604,90B | 27,00% | 36,97% |
| static 4,0B | 32,38% | 1,92 | −18,3% | 1,77 | 1.648,14B | 27,26% | 37,27% |
| A inflate 7%/năm | 32,47% | 1,93 | −18,3% | 1,77 | 1.661,24B | 27,54% | 37,16% |
| B pctile k=20 | 32,48% | 1,93 | −18,3% | 1,78 | 1.663,25B | 27,32% | 37,41% |
| B pctile k=25 | 32,43% | 1,92 | −18,3% | 1,77 | 1.654,74B | 27,35% | 37,27% |
| B pctile k=30 | 32,40% | 1,92 | −18,3% | 1,77 | 1.650,36B | 27,60% | 36,96% |
| B pctile k=43 (calib) | 32,40% | 1,93 | −18,3% | 1,77 | 1.651,51B | 27,50% | 37,08% |

⚠️ **KHÔNG được trích bất kỳ ngưỡng nào ở đây như điểm tối ưu.** PBO của chính họ tham số này =
**0,916** (08-04). Bootstrap khối OOS (21 phiên, 10.000 lần), BH FDR **m=9**: **0/9 chân qua**,
p nhỏ nhất **0,421** (trượt cả α=0,05 thô). Mọi Δ lật dấu dưới LOO trừ static 3,0B — và 3,0B
**xấu hơn** 2B mọi năm (−0,23…−0,50pp).

**Ba số dùng được (không phải từ backtest):**
1. **Xói mòn danh nghĩa CÓ THẬT nhưng nhỏ và đã dừng** — sàn 2B chặn 70,6% ứng viên LAG (2014) →
   65,0% (2026), Spearman ρ=−0,764 **p=0,002**; nhưng riêng OOS 2020-2026 ρ=**0,000** p=**1,000**.
   Biến thiên theo chu kỳ (42,5% năm 2021 ↔ 70,6% năm 2014) lớn **~5×** toàn bộ độ trôi thế kỷ.
2. **Sàn percentile KHÔNG khử được trôi** — k=43 tự co giãn cũng trôi 69,1→67,8, và chênh lệch
   (k43 − 2B) **tăng** theo thời gian (ρ=+0,718 p=0,006).
3. **Sàn 2B không phải ràng buộc capacity ở bất kỳ thang NAV nào — nó sai CẢ HAI CHIỀU.**
   `required_ADV = slot/(X%×5)`, slot LIVE = 10%×w_LAG 0,65×NAV, X=3,86% (fill LIVE, xuất xứ sổ
   CAPIT không phải sổ LAG): NAV thật ~0,98B → **0,33 tỷ** (2B chặt hơn **6,1×**); **điểm giao
   NAV ≈ 5,9B**; NAV 50B → **16,84 tỷ** (2B lỏng hơn **8,4×**); NAV 200B → 67,36 tỷ.

**Đính chính công thức lan truyền từ dispatch:** slot LAG trong ENGINE = `LAG_NAV = TOTAL_NAV/2`
(`pt_v23_audit_2014.py:57`) × tier weight (`LAG_HI 0,10` / `LAG_LO 0,08`, `:1362`) = **2,5B tại
NAV 50B**, KHÔNG phải `8% × w_LAG × NAV` = 2,6B (công thức đó đúng cho tầng LIVE, không cho engine).

**BAL (đối chiếu, không backtest):** không đo được xói mòn có ý nghĩa (ρ=−0,242 p=0,426 ở sàn 1B
trong `signal_v11_sql.py:143`; ρ=−0,407 p=0,168 ở 2B). **Cả hai book dùng `max_fill_days=5` y hệt**
(`LIQ_FULL :990` / `LIQ_LAG :1333`) ⇒ hold 45 vs 25 phiên **không** đổi ràng buộc fill.

## 2026-08-25 — EARLY-RECOVERY MARGIN LEVER trên main book V2.4: **NO-GO** — job `Taylor_20260825_125936`

**Câu hỏi (Mike/user):** sau khủng hoảng, khi DT5G xác nhận thoát CRISIS/BEAR + episode được Bobby
xếp Loại-2 + định giá còn rẻ — nhân position sizing main book V2.4 R3 lên ×f (1,1/1,2/1,3) trong
cửa sổ đó tốt hơn hay tệ hơn base? *(khác V2.5-leverage và margin-valuation-spread: cả hai test
margin KHÔNG điều kiện hoá theo chu kỳ.)*

**VERDICT: NO-GO. KHÔNG wire. ⚠️ KHÔNG trích bất kỳ số CAGR nào dưới đây như đề xuất** — toàn bộ là
**overlay tầng NAV**, không phải chạy lại engine.

### Control leg — PASS tuyệt đối
Recompute độc lập từ CSV pin R3 08-03 (`..._advprice_exp_repin0803_price_univpit.csv`, 3.107 dòng
`DAILY`): **28,8627% / 1,8999 / −17,7851% / 1,6229 / 1.178,0099B / IS 27,09% / OOS 30,48%** — khớp
số pin 28,86 / 1,90 / −17,8 / 1,62 trên cả 7 chỉ tiêu.

### Kết quả (bộ A = đúng chữ dispatch: Bobby Loại-2 + radar ≤67; 279 phiên active = 9,0% mẫu)
| f | CAGR | Δ | Sharpe | MaxDD | Calmar | Vay tối đa |
|---|---|---|---|---|---|---|
| 1,0 base | 28,86% | — | 1,90 | −17,8% | **1,62** | 0 |
| 1,1 | 29,17% | +0,31 | 1,90 | −18,1% | 1,61 | 0% |
| 1,2 | 29,48% | +0,62 | 1,89 | −19,0% | 1,55 | 6,0% NAV |
| 1,3 | 29,75% | +0,89 | 1,88 | −19,9% | **1,50** | 14,8% NAV |

**CAGR tăng nhưng rủi ro điều chỉnh GIẢM ở mọi mức f.**

### Ba lý do NO-GO (mỗi cái tự nó đủ)
1. **LOO trượt** — 77% hiệu ứng (bộ A) / **93,9%** (biến bỏ cổng định giá) đến từ **MỘT episode
   (COVID 2020)**. Bỏ COVID ⇒ Δ còn **+0,20pp**. **N thật = 2 episode vĩ mô độc lập** (COVID,
   SCB 2022-23); 2018 là Loại-2 thứ ba nhưng bị cổng định giá loại (radar 90,7/81,6 = ĐẮT).
   N<5 ⇒ **DSR/PBO không áp dụng**.
2. **0 phiên active trong IS 2014-2019** (mọi cửa sổ đều ≥2020) ⇒ **walk-forward IS/OOS không thực
   hiện được VỀ MẶT CẤU TRÚC** — không phải chưa làm. DT5G chỉ có data từ 2014 và episode IS duy
   nhất (2018) bị cổng định giá loại.
3. **Chân đối chứng vô điều kiện ĐÁNH BẠI cửa sổ**: lever f=1,3 áp cho MỌI phiên không-CRISIS/BEAR
   ⇒ CAGR 37,83% (+8,97pp), Sharpe 1,91, **Calmar 1,66 > base 1,62**. Sau khi bỏ COVID, cửa sổ
   early-recovery còn **kém hơn** chân vô điều kiện trên mỗi phiên active (**0,130 vs 0,378
   pp/100 phiên**) ⇒ **việc điều kiện hoá theo early-recovery không tạo edge nào**.

### Phát hiện quan trọng hơn cả câu trả lời — **đây KHÔNG phải câu hỏi về margin**
**V2.4 R3 chưa bao giờ dùng đòn bẩy: gross TB 0,604, MAX toàn mẫu 0,942.** Gross theo state:
CRISIS 0,344 · BEAR 0,195 · **NEUTRAL 0,722** · **BULL 0,607** · **EX-BULL 0,622**.
Ở f=1,3 vay tối đa chỉ **14,8% NAV** (148tr/NAV 1 tỷ), chỉ **118/279 phiên** có vay > 0, và
**đổi lãi vay 8%→15%/năm làm CAGR đổi đúng 0,05pp**. f-scaling ở đây chủ yếu là **triển khai tiền
nhàn rỗi**, không phải vay.

### ⚠️ ĐÍNH CHÍNH TIỀN ĐỀ — hệ hiện tại KHÔNG cho 130% ở EX-BULL
`pt_v23_audit_2014.py:74`: `SB_GATE = {1:0.0, 2:0.2, 3:0.7, 4:1.0, 5:1.0}` — comment nguyên văn
**`# single-book DT5G exposure (no EXBULL leverage)`**; `MGE` (`:458`) mặc định `0` = OFF.
**"EX-BULL 130%" là ngữ nghĩa thang trạng thái DT5G trong tài liệu, KHÔNG phải hành vi của book.**
⇒ "bỏ lever EX-BULL" là **no-op**. So sánh Bước 4 (giả định vs giả định): lever chỉ ở EX-BULL
(60 phiên) cho +0,36pp với **MaxDD giữ nguyên −17,8% và Calmar TỐT LÊN 1,64**; đổi nó lấy cửa sổ
early-recovery (279-543 phiên phơi nhiễm, MaxDD xấu 2,1pp) là **trao đổi tệ**. Hai thứ **không cộng
dồn** (32,11 vs 32,12 — EX-BULL nằm gọn trong cửa sổ).

### Cổng định giá LÀM HẠI (bằng chứng định lượng cho lệnh cấm wire Value Radar)
Bỏ cổng định giá: CAGR 29,75 → **32,12**, Calmar 1,50 → 1,62. Cổng loại đúng 2018 (tốt) nhưng cắt
đúng sóng hồi phục 2021 (rất tệ — nó đóng cửa sổ COVID-2 ngày 2020-12-07). Khớp cảnh báo Phụ lục C
(`market_regime_probability_20260729.md`): Value Radar 0/17 lăng kính qua BH/Bonferroni, đầu "RẺ"
không đơn điệu, registry ghi **DISPLAY-ONLY, cấm wire vào quyết định**.

### Tiền đề bị chính dữ liệu bác
"Chu kỳ NEUTRAL→BULL kéo dài" **SAI**: đời sống cửa sổ trung vị **~4 tháng**; **3/4 cửa sổ chết vì
DT5G whipsaw ngược về BEAR/CRISIS**; **trần 18 tháng CHƯA BAO GIỜ cắn**. Cửa sổ COVID-2 mở
2020-07-17 rồi ăn drawdown −17,2% đúng 10 phiên sau (sóng COVID-2 Đà Nẵng) — chính cú đó đẩy MaxDD
levered từ −17,8% xuống −19,9%.

### Điểm phương pháp giữ lại được
Cổng Bobby (phân loại 2026, blind forward-return nhưng không blind với việc episode nào được đặt
tên) **thay được bằng luật cơ học PIT**: `dd đáy spell ≤ −20%` + cùng cổng định giá chọn ra **đúng
cùng tập** {2020-05-27, 2022-08-17, 2023-04-12}. ⇒ lo ngại hindsight-selection **được khử bằng đo,
không bằng lập luận**.

### Giới hạn
Overlay tầng NAV (`r_lev = f·r_base − borrow·i/252 − TC·|Δf|·g`, trễ 1 phiên thực thi, độ nhạy lag
0/1/2/3/5 ≈ 0) — **thiếu** capacity 50B, margin-eligibility DNSE, margin-call path, ramp 3 phiên ⇒
mọi CAGR là **cận trên lạc quan**. Bootstrap khối §3.6 **KHÔNG hợp lệ ở tầng episode** (coi 49 khối
là độc lập trong khi N thật = 2) — giữ trong báo cáo kèm cảnh báo, **không được trích**. Anchor DD
base vẫn **~−29%** (bootstrap 5th-pct), không phải −17,8%. Muốn biến bất kỳ dòng nào thành đề xuất
wire ⇒ **bắt buộc chạy lại engine thật** (`MGE`/`FORCE_REAL_LEVER` đã có đường code) + self-check
0 VND + quant-skeptic.

### Câu hỏi ĐANG MỞ (không phải đề xuất — cần user quyết định có mở không)
Không phải margin: **vì sao V2.4 chạy ở gross 0,604, và vì sao BULL/EX-BULL gross còn THẤP HƠN
NEUTRAL** (0,607/0,622 vs 0,722) — không phải vì trần rủi ro mà vì **không đủ tín hiệu lấp book**.
V2.5-leverage NO-GO **không trả lời câu này** (nó test `MGE` với borrow-room CAPIT-only, cơ chế khác
hẳn).

**Files:** `mike/agents/Taylor/research/early_recovery_margin_lever_20260825.md` + thư mục cùng tên
(`step0_control.py` … `step5_control_uncond.py`, `exits.csv`, `base_daily.csv`). CSV pin R3
**KHÔNG bị đụng** (job này chỉ ĐỌC).

## 2026-08-30 — CUSTOM30V ACCRUAL-QUALITY GATE (cash-flow-quality axis): **NO-GO trên ngưỡng pre-registered** — job `Taylor_20260830_014429`

**Nguồn gốc:** đề xuất từ nghiên cứu sơ bộ 2026-08-29 (bus finding
`custom30v-cashflow-quality-selector-20260830`, `research/custom30v_cashflow_quality_selector_20260830.md`)
— double-sort 47 quý cho thấy trong nhóm EY rẻ nhất, tercile accrual TỐT NHẤT hơn tercile XẤU NHẤT
+2,05pp/2M (t=2,59, p=0,013). User duyệt 2026-08-30 08:44 ICT chạy full backtest cycle trước khi wire.

**Pre-registration (TRƯỚC khi chạy full backtest):** ngưỡng gate = loại **tercile xấu nhất (33%)**
theo `accrual_ratio=(TTM_NP-TTM_CFO)/|TTM_NP|` (TTM_X=X_P0+X_P1+X_P2+X_P3, **raw VND** — xem đính
chính CF_OA_P0-P4 trong `bigquery_schema.md` cùng job), áp trong `CFO_POOL` (top-60 liquid+gated)
TRƯỚC khi rank yieldcombo, chỉ non-financial routes (route NOT IN {BANK,INSURANCE,SECURITIES,
REALESTATE}), PIT as-of Release_Date (fallback +45d, cùng quy ước QFLOOR/DY). `TTM_NP<=0` hoặc
thiếu dữ liệu → neutral pass-through (không loại). 20%/50% chỉ là điểm robustness, KHÔNG phải ứng
viên thay thế.

**Harness:** fork `custom_basket.py`→`custom_basket_ag.py` (mode mới `yieldcombo_agate`,
`custom_basket.py` KHÔNG bị đụng) + `pt_v23_audit_2014.py`→`engine_ag.py` (chỉ đổi import), tại
`mike/agents/Taylor/research/custom30v_accrual_gate_20260830/`. Lệnh pin R3 nguyên văn (snapshot
`bq_cache_asof20260729_postrestate`, `NAV_TOTAL_B=50 ETF_LIQ=custompitg BASKET_WT=namecap
PARK_STATES="3:0.7" AUDIT_END=2026-06-19 LAG_ADV_BASIS=price`), chỉ thêm `BASKET_SELECT` +
`BASKET_AGATE_PCT`. **Chân control (`BASKET_SELECT=yieldcombo`) tái lập pin R3 TỪNG CHỮ SỐ**
(28,86%/1,90/−17,8%/1,62/1.178,01B, IS 27,09/OOS 30,48) ⇒ harness hợp lệ.

| Leg | CAGR | Sharpe | MaxDD | Calmar | Final NAV | IS 14-19 | OOS 20+ | self-check |
|---|---|---|---|---|---|---|---|---|
| ctrl (0%, = R3) | 28,86% | 1,90 | −17,8% | 1,62 | 1.178,01B | 27,09% | 30,48% | 0 VND (BAL+LAG) |
| agate20 (robustness) | 29,10% | 1,92 | −17,7% | 1,64 | 1.205,10B | 27,54% | 30,51% | 0 VND |
| **agate33 (PRE-REGISTERED)** | **28,76%** | 1,91 | −17,7% | 1,63 | 1.166,72B | **27,01%** | **30,35%** | 0 VND |
| agate50 (robustness) | 29,30% | 1,95 | −17,4% | 1,68 | 1.229,09B | 26,07% | 32,31% | 0 VND |

**VERDICT trên ngưỡng pre-registered (agate33): NO-GO.** IS **−0,08pp** VÀ OOS **−0,13pp** (cả hai
XẤU ĐI, fail luật WIRE cần cả hai cải thiện) — Sharpe/Calmar/DD nhích tốt hơn chút (nhiễu, không đủ
bù CAGR). **DSR agate33 vs ctrl P=0,52** (gần như coin-flip, xa dưới ngưỡng 0,95 → RED FLAG per
`coding_guidelines.md`). **PBO trên họ 4 điểm {0/20/33/50%} = 0,607 (≥0,5)** — họ biến thể dễ
overfit nếu chọn theo kết quả nhìn thấy; 20%/50% lệch dương KHÔNG được đề xuất thay thế vì đó đúng
là hành vi data-snooping mà pre-registration được dựng ra để chặn.

**N thật:** ~47-48 lần rebalance quý (2014→2026), khớp thang N=47 của test IC sơ bộ — không có
row-count inflation.

**Vì sao double-sort dương nhưng full-portfolio âm/wash:** double-sort đo đúng CẠNH trong-nhóm
(top-EY tercile only, 2M horizon, không cost); gate thật chạy trên TOÀN BỘ pipeline custom30V
(pool-60→rank(1/PE+1/PCF)→top-30, không phải "top-EY-tercile trước") VÀ chỉ là 1 phần NAV (parking
NEUTRAL, book BAL/LAG khác không đụng), qua TC 0,1%/chiều thật (`simulate_holistic_nav.py`) — pha
loãng đúng như cơ chế `eyrisk` NO-GO trước đó (mọi discount/gate trên EY score làm tệ đi khi đưa vào
production dù proxy/IC-level dương). **2022 (crisis) cải thiện +4-5pp mọi ngưỡng** (né đúng tên
accrual xấu trong năm giảm) nhưng **2021 (bull) xấu đi ở agate33** (−7pp) — quality vs momentum
đánh đổi, không phải bug.

**Không wire.** Files: `mike/agents/Taylor/research/custom30v_accrual_gate_20260830/`
(`custom_basket_ag.py`, `engine_ag.py`, `dsr_pbo_agate.py`, `eng_{ctrl,agate20,agate33,agate50}.log`).
CSV pin R3 KHÔNG bị đụng (4 CSV output đều non-canonical `_exp_sel*`/`_exp_ctrl` tag).

**Update 2026-08-30 (quant-skeptic pass):** verify tìm ra bug thật trong `accrual_asof`
(`dropna()` xoá các dòng TTM_NP<=0 TRƯỚC khi dựng lịch sử per-ticker → tên đang lỗ tại rebal date
âm thầm rơi về ratio CŨ HƠN thay vì `None`/pass-through như tài liệu — ~11,2% số report ticker-quý
bị ảnh hưởng theo đo BQ trực tiếp). Đã sửa (mirror đúng pattern `dy_at`: kiểm định nghĩa TẠI thời
điểm lookup, không lọc trước khi dựng lịch sử) + chạy lại cả 3 chân agate20/33/50. **Kết quả sau
sửa BYTE-IDENTICAL với trước sửa** (Final NAV khớp tới VND, DSR/PBO khớp 4 chữ số thập phân) — bug
có thật nhưng KHÔNG đổi kết quả thực tế (CFO_POOL đã lọc rating≤3 + top-60 thanh khoản, quần thể
đó hiếm khi có TTM_NP≤0). **quant-skeptic verdict cuối: CONFIRMED, high confidence** — NO-GO đứng
vững. Đề xuất thêm vào danh sách BỊ LOẠI vĩnh viễn ở `context_taylor_mini.md`.

## 2026-08-30 — CUSTOM30V ACCRUAL-QUALITY GATE, biến thể SECTOR-NEUTRAL: **NO-GO** — job `Taylor_20260830_035832`

**Nguồn gốc:** job `_031841` chuẩn hoá accrual theo sector-group (`FLOOR(ICB_Code/1000)`) thấy
double-sort proxy mạnh hơn pooled (+2,69pp/2M t=3,17 vs +2,20pp t=2,35, LOO 12/12 năm không đổi
dấu) nhưng tự flag 1 gap panel (IC(EY) 0,0316 vs 0,0697 gốc) — user duyệt 2 bước: (1) đối soát gap
trước, (2) full backtest cycle nếu gap không phải lỗi nghiêm trọng.

**Bước 1 — đối soát panel: XÁC NHẬN LỖI CODE trong panel gốc** (không phải vintage drift). BQ WHERE
`EXTRACT(DAYOFYEAR FROM time) BETWEEN 1 AND 7 AND MOD(EXTRACT(MONTH FROM time),3)=1` — DAYOFYEAR
reset mỗi năm nên [1,7] chỉ khớp tuần đầu tháng 1, giao với MOD(month,3)=1 sụp lại thành CHỈ tháng 1
mỗi năm. "47 quý" của tài liệu gốc thực chất là 47 ngày giao dịch trong tuần đầu tháng 1 qua 12 năm
(N bị thổi phồng ~4x, mẫu chỉ có tháng 1 — thiên lệch Tết/đầu năm). Panel sector-neutral (`_031841`,
`pull_sector_panel.sql`) xác nhận ĐÚNG (48 (year,quarter) cell đầy đủ 4 quý, dedup rn=1). Kết luận
double-sort GATE vẫn đứng (chạy lại đúng trên panel chuẩn), chỉ biên độ IC/double-sort của tài liệu
gốc không đáng tin. Full-backtest engine không bị ảnh hưởng (tính PIT trực tiếp từ `ticker_financial`
mỗi rebal, độc lập với 2 panel CSV explore). Chi tiết:
`mike/agents/Taylor/research/custom30v_accrual_panel_reconciliation_20260830.md`.

**Bước 2 — full backtest, mechanism = GATE (không phải tiebreak), sector-neutral standardization**:
extend `custom_basket_ag.py` (biến `BASKET_AGATE_SECNEUTRAL`, OFF mặc định = byte-identical), rank/
drop worst-tercile trong TỪNG sector-group thay vì pool-wide. Pre-registered 33% (khớp pooled để so
sánh trực tiếp), 20%/50% chỉ robustness. ctrl dùng lại byte-identical từ job pooled (path code không
chạm khi SECNEUTRAL=0).

| Leg | FULL CAGR | IS 14-19 | OOS 20+ | Sharpe | MaxDD | Calmar | Final NAV | self-check |
|---|---|---|---|---|---|---|---|---|
| ctrl (0%, = pooled ctrl = R3) | 28,86% | 27,09% | 30,48% | 1,90 | −17,8% | 1,62 | 1.178,01B | 0 VND |
| agate20sec (robustness) | 29,57% | 27,96% | 31,04% | 1,93 | −17,7% | 1,67 | 1.261,49B | 0 VND |
| **agate33sec (PRE-REGISTERED)** | **28,85%** | **27,16%** | **30,39%** | 1,91 | −17,2% | 1,67 | 1.176,89B | 0 VND |
| agate50sec (robustness) | 28,97% | 26,59% | 31,15% | 1,91 | −17,6% | 1,64 | 1.189,81B | 0 VND |

**VERDICT trên ngưỡng pre-registered (agate33sec): NO-GO.** Δvs ctrl: FULL −0,01pp, **IS +0,07pp
(cải thiện) NHƯNG OOS −0,09pp (xấu đi)** — trái dấu, fail luật WIRE (cần CẢ HAI cải thiện). **DSR
agate33sec vs ctrl P=0,509** (coin-flip, RED FLAG <0,95). **PBO family {0/20/33/50%} = 0,622**
(≥0,5, dễ overfit nếu chọn theo kết quả nhìn thấy).

**So với bản pooled** (IS −0,08pp, OOS −0,13pp, cả hai xấu đi, DSR P=0,52, PBO=0,607): sector-neutral
làm biên độ suy giảm NHỎ HƠN nhiều (gần như wash thay vì xấu rõ ràng cả hai phía) nhưng KHÔNG đổi
được kết luận — vẫn trái dấu IS/OOS, vẫn fail DSR/PBO ở mức tương đương. Cùng cơ chế pha loãng đã
chẩn đoán ở bản pooled: double-sort đo cạnh trong-nhóm (top-EY-tercile, không TC), gate thật chạy
trên toàn pipeline (CFO_POOL→rank(1/PE+1/PCF)→top-30) qua TC 0,1%/chiều thật.

**Không wire.** 3 phép thử độc lập (gate/pooled, tiebreak/pooled, gate/sector-neutral) trên cùng trục
accrual-quality đều NO-GO cùng lý do cấu trúc — không đề xuất thêm biến thể ngưỡng/độ chi tiết sector
nào nữa trên trục này. quant-skeptic KHÔNG được gọi (dispatch chỉ bắt buộc trước khi đề xuất wire;
đây là NO-GO). Files: `mike/agents/Taylor/research/custom30v_accrual_gate_20260830/`
(`custom_basket_ag.py` extended, `dsr_pbo_agate_sec.py` mới, `eng_agate{20,33,50}sec.log`). CSV pin
R3 không bị đụng. Writeup đầy đủ:
`mike/agents/Taylor/research/custom30v_accrual_gate_sector_neutral_full_backtest_20260830.md`.

## 2026-09-05 — CCS Phase 0 (trade ledger BAL/LAG + PIT feature panel) — job `Taylor_20260905_135003`

**Không phải một kết quả backtest** — đây là bước TRÍCH XUẤT của nghiên cứu Conditional Conviction
Sizing (đề cương `mike/reports/research_proposal_conviction_sizing_20260905.md`, user duyệt 2026-09-05).
Không đổi engine, không tune, không kết luận hypothesis nào. Ghi vào đây vì nó **tái xác nhận pin R3**.

**PIN R3 TÁI LẬP BYTE-IDENTICAL sau 33 ngày.** Chạy lại `pt_v23_audit_2014.py` (bản sao có 2 khối dump
gated `CCS_DUMP_DIR`, code production không đổi ký tự nào — verify bằng `diff`) với **đúng lệnh pin
nguyên văn** + snapshot đóng cứng `data/bq_cache_asof20260729_postrestate` + `$DNA_PYEXE` + threads=1
⇒ CSV md5 **`7d053e6201c9d107685ff4d1dd9d2d2a`**, trùng tuyệt đối artifact pin 2026-08-03; `diff` toàn
file (chuẩn hoá hậu tố `EXP_TAG`) = **0 dòng**. Headline: Final NAV 1.178,01B / CAGR 28,86% /
Sharpe 1,90 / MaxDD −17,8% / Calmar 1,62 / self-check 0 VND cả 2 sổ.

⚠️ **Ghi lại vì suýt bị đọc nhầm:** `data/earnings_surprise_data.pkl` + `data/earnings_events_classified.csv`
đã refresh 2026-09-04, và bản chạy hôm nay sinh **5.319** tín hiệu LAG thay vì **5.317** như log lần pin.
Ledger vẫn không đổi một byte ⇒ 2 sự kiện thêm vào **không bao giờ thành lệnh** (trần vị thế/thanh
khoản/đã nắm giữ). Drift có thật ở panel ứng viên nhưng **trơ với sổ giao dịch**. Đừng suy ra "engine
không tất định" từ dòng `LAG signals in window`.

**Deliverable:** `mike/agents/Taylor/research/ccs_phase0_Taylor_20260905_135003/trade_ledger_bal_lag_exp.csv`
— 2.056 entry (505 BAL + 1.551 LAG, 2014-01-24→2026-05-29), 45 cột: feature PIT tại `signal_date`
(dd52, 1/PE tercile cắt ngang universe_pit, 8L rating + `rating_asof`, %ADV, sector, DT5G state,
số phiên từ upgrade, breadth-tercile **t−1**, rank tín hiệu trong book, LAG surprise) + outcome
(ret, contribution VND, 2 định nghĩa R-multiple). Rổ parking custom30V tách sang file riêng.
Báo cáo: `mike/agents/Taylor/research/ccs_phase0_trade_ledger_20260905.md`.

**Self-check 0 VND — đọc cho đúng kiến trúc.** META `combination_note` của engine: *books are
independent 25B reference ledgers; the allocator scales their RETURN STREAMS into combined NAV*
⇒ đóng góp VND **chỉ cộng được ở cấp SỔ**. `25B + Σ contribution − NAV sổ cuối` = **−0,000061 VND (BAL)**
/ **0,000000 VND (LAG)**; sai số lớn nhất trong mọi identity là 1,95 mili-VND trên 590,76 tỷ (2e-15
tương đối, cùng bậc self-check của chính engine). Combined NAV cuối 1.178.009.871.755,57 VND khớp pin.

**Ba bug/bẫy đã bắt được, đều mang đi được:**
1. **`holding_id` mồ côi**: engine phát ra đúng 1 dòng exit `VCR_20200427_?` (fallback
   `entry.get("seq_id","?")` ở `shn.py:1301`) trong khi buy mang `VCR_20200427_1409` ⇒ ledger lệch
   **−770.867.164 VND**. Artifact đánh nhãn, KHÔNG ảnh hưởng NAV/số pin. Ai dựng lại ledger từ TX
   phải xử lý, có `assert` chặn.
2. **Gán ngược kết quả `merge_asof` bằng `.to_numpy()`** vào frame chưa sort ⇒ **528/706 dòng sai
   8L rating**, im lặng, coverage vẫn đẹp. Luôn giữ index gốc rồi gán theo index.
3. **Ngày tín hiệu ≠ phiên liền trước phiên fill đầu tiên**: `shn` xếp lệnh vào `pending_entries`,
   trần vị thế/thanh khoản đẩy fill lùi tới 3 phiên (đo được: {0:1944, 1:3, 2:2, 3:1}). Khớp đúng
   ngày hụt 6/1.498 dòng LAG (BAL 0/452). Sửa bằng backward as-of dung sai 5 phiên (= `max_fill_days`)
   ⇒ **100% khớp**. Chẩn đoán đầu tiên đổ cho drift vintage là SAI — đo khoảng lệch trước khi quy nhân.

**Audit PIT 9/9 PASS** (`pit_audit_exp.json`): 0 tham chiếu cột `profit_*`; `signal_date` <
`entry_fill_date` 2.056/2.056; dd52 tái lập từ chỉ Close ≤ signal_date (max\|Δ\| 9,7e-17);
**breadth thật sự trễ t−1 — corr(pct252_t−1, r_VNI_t) = +0,0300 vs cùng phiên +0,1105**; DT5G chỉ
đọc `vnindex_5state_dt5g_live` (bảng base TRAP không xuất hiện); `universe_pit_q.rating_asof` ≤ phiên
trên **toàn bảng** 0/1.070.731.

**N episode độc lập** (`n_episode_by_bucket_exp.csv`, 70 bucket, episode = cụm entry cách nhau ≤10
phiên): **28/70 THIN (<30 episode) ⇒ chỉ mô tả**. Ba ràng buộc thiết kế cho Phase 1: (a) **H5 mỏng
đúng ở phía muốn upsize** — "≤10 phiên sau upgrade DT5G" chỉ **21 episode**, đây là trần cấu trúc
(DT5G cố ý chỉ có 49 transition), không mở rộng mẫu được; (b) **H2 vỡ cả 3 ô recovery=True**
(BAL 15 / LAG 11 / BOTH 20 episode) vì nó là H5 × tercile — cần định nghĩa "recovery" thứ hai không
dựa DT5G-upgrade; (c) **H3 chỉ chạy được ở mức gộp 2 sổ hoặc LAG** — riêng BAL cả 3 tercile 24–27
episode. H1/H4/H6 đủ N ở mọi ô.

**Cảnh báo dữ liệu cho Phase 1:** `ABANDONED_REFUND` chiếm **853/1.551 = 55% dòng LAG** (BAL 191/505).
Đó là lệnh bị bỏ dở giữa chừng khi fill nhiều phiên rồi hoàn vị thế — round-trip thật nhưng bản chất
là ràng buộc thanh khoản, không phải một "kèo" của chiến lược. Phải chốt cách xử lý **trước khi nhìn số**.

## 2026-09-06 — 8L PHASE 1: R3 BACKTEST T1 ACCRUALS FLOOR (custom30V/BAL, 2 nhánh abs/demean): **NO-GO cả 2** — job `Taylor_20260906_022452`

**Nguồn gốc:** 8L Phase 0 (`Taylor_20260905_171403`, 4 trục chất lượng lợi nhuận, T1 accruals
`accr_q=(NP_P0-CF_OA_P0)/totalAsset_P0` sống duy nhất, AUC 0,4729 p_BH=1,4e-7) → Phase 0b
(`Taylor_20260906_015330`, qua sector-confound/liquidity/cluster-robust) → user duyệt chạy R3.
Report đầy đủ: `mike/agents/Taylor/research/ccs_phase0_earnings_quality/report_r3_20260906.md`.

**Harness:** fork `custom_basket.py`→`custom_basket_t1.py` (env `BASKET_T1FLOOR=""/abs/demean`,
injection point giống hệt `BASKET_QFLOOR` — gate trong `CFO_POOL` của book BAL/custom30V NEUTRAL
parking, KHÔNG chạm LAG) + `pt_v23_audit_2014.py`→`engine_t1.py` (chỉ đổi import), tại
`mike/agents/Taylor/research/ccs_phase0_earnings_quality/r3_t1floor_20260906/`. Ngưỡng ĐÓNG BĂNG
từ Phase 0b (không re-estimate): `abs_cutoff=0,045034` / `demean_cutoff=0,039267` (IS P80, sector
mean theo `ICB_Code` đầy đủ 66 ngành). Lệnh pin R3 nguyên văn (`bq_cache_asof20260729_postrestate`,
`NAV_TOTAL_B=50 ETF_LIQ=custompitg BASKET_WT=namecap PARK_STATES="3:0.7" AUDIT_END=2026-06-19
LAG_ADV_BASIS=price`), chỉ thêm `BASKET_T1FLOOR`. **Chân control tái lập pin R3 BYTE-IDENTICAL**
(28,86%/1,90/−17,8%/1,62/1.178,01B, IS 27,09/OOS 30,48) ⇒ harness hợp lệ.

| Leg | CAGR (Δ) | IS 14-19 (Δ) | OOS 20+ (Δ) | Sharpe | MaxDD | Calmar | Final NAV | self-check |
|---|---|---|---|---|---|---|---|---|
| ctrl (=R3) | 28,86% | 27,09% | 30,48% | 1,90 | −17,8% | 1,62 | 1.178,01B | 0 VND |
| t1abs | 28,91% (+0,05pp) | 26,68% (**−0,41pp**) | 30,96% (+0,48pp) | 1,95 | −16,1% | 1,80 | 1.183,74B | 0 VND |
| t1demean | 29,04% (+0,18pp) | 26,94% (**−0,15pp**) | 30,96% (+0,48pp) | 1,95 | −16,6% | 1,75 | 1.197,96B | 0 VND |

**VERDICT: NO-GO cả 2 nhánh, fail cả 3 tiêu chí GO đã khoá trước khi chạy:**
1. **Trái dấu IS/OOS** — delta CAGR ÂM ở IS (−0,41/−0,15pp) trong khi DƯƠNG ở OOS (+0,48pp cả hai).
2. **DSR RED FLAG mọi cách tính** — kể cả không hiệu chỉnh N-trial: P≈0,57 (gần coin-flip) vs
   ctrl; hiệu chỉnh N_trials thật của cả chuỗi (Phase0 4 trục + Phase0b 3 biến thể + R3 tự nó 2
   nhánh = N=9, sàn N=7): DSR sụp xuống **P=0,0004** (N=9) / **P=0,0061** (N=7).
3. **Per-year LOO**: full-period delta thực chất là hiệu số 2 hiệu ứng đơn-năm bù trừ lớn — 2021
   (bull, floor loại tên tăng nóng accrual cao → **chi phí −0,52/−0,58pp riêng năm đó**) vs 2022
   (bear, floor tránh tên earnings-quality xấu → **lợi +0,49/+0,51pp riêng năm đó**), 11 năm còn
   lại không năm nào đóng góp >0,3pp. Đóng góp đơn-năm lớn nhất **>>50%** full-period delta
   (+0,15/+0,24pp) — chữ ký reshuffle-luck (bài học Wave1/H8a 2026-07-05).

PBO family 3-điểm = 0,076 (không báo overfit, nhưng caveat: 3 chuỗi tương quan rất cao nên PBO ít
quyền năng phân biệt ở đây — không dùng để bác DSR). Kiểm tra executable: floor giảm **<2% số mã /
<4% số ngày-nắm-giữ** trên BAL (236→232/233 mã, 2.619→2.520/2.532 ngày), sổ LAG không đổi ⇒
**KHÔNG phải hiện vật cô đặc danh mục** — delta đến từ 2021/2022 như LOO chỉ ra, không phải số mã
ít đi.

**Đối chiếu tiền lệ trực tiếp:** 2 thử nghiệm accrual-gate 2026-08-30 (pooled + sector-neutral,
CÙNG book, CÙNG injection point `CFO_POOL`, công thức/ngưỡng khác — TTM tercile-33% thay vì
quintile-IS-frozen) cũng NO-GO nhưng vì lý do KHÁC (pha loãng qua pipeline, IS/OOS trái dấu ở
sector-neutral). Lần này NO-GO vì cơ chế khác (LOO 2-năm bù trừ + DSR sụp) — nhưng **3 phép thử
độc lập trên cùng trục ý tưởng (accrual-quality gate trong `CFO_POOL` custom30V) nay đều NO-GO**,
mỗi lần fail theo cách khác nhau. **Không đề xuất thêm biến thể ngưỡng/công thức accrual nào nữa
trên injection point này.**

**Không wire** `rating_8l.py`/`custom_basket.py` production. Files:
`mike/agents/Taylor/research/ccs_phase0_earnings_quality/r3_t1floor_20260906/` (`custom_basket_t1.py`,
`engine_t1.py`, `derive_t1floor_params.py`, `t1floor_params.json`, `analyze_r3.py`, `run_leg.sh`,
`eng_{ctrl,t1abs,t1demean}.log`). CSV pin R3 KHÔNG bị đụng (3 CSV output tag `_exp_*`, §8).

---

## 2026-09-06 — CCS Phase 2-NARROW: trim 50% tercile ĐÁY của rank tín hiệu (job `Taylor_20260906_153255`) — **NO-GO**

Overlay sizing THUẦN trên pin R3 (`NAV_TOTAL_B=50`, `universe_pit`, snapshot
`bq_cache_asof20260729_postrestate`, `AUDIT_END=2026-06-19`, threads=1, `$DNA_PYEXE`): nhân 0,5 vào
`target_value` của các lệnh mà `sig_rank_tercile == BOTTOM` (tính PIT trong harness, không join ngược
ledger). Bộ chọn tín hiệu / DT5G / allocator `w_LAG` / CAPIT **không đổi tham số nào**. Tiền-đăng ký
với **N_trials = 8** (7 hypothesis Phase 1 + trial hậu nghiệm này); 6 tiêu chí khoá trước khi chạy.

**Chân control tái lập pin R3 md5 `7d053e6201c9d107685ff4d1dd9d2d2a` TRÙNG TUYỆT ĐỐI** artifact pin
2026-08-03 (không cần chuẩn hoá) ⇒ lớp patch `_wmult` là no-op chứng minh được.

**Kết quả A/B:** CAGR 28,863% → **29,773% (+0,910pp)** · MaxDD −17,785% → −16,629% · Calmar 1,623 →
1,790 · Sharpe 1,832 → 1,906 · Final NAV 1.178,010B → 1.286,017B. Self-check cấp sổ 1e-4 VND.

**BƯỚC 0 (cổng bắt buộc, đo trên harness) — QUA:** vốn cắt ra **KHÔNG** nằm im ở tiền mặt —
`redeploy_ratio` gộp **0,913** (BAL 0,840 / LAG 0,968; IS 0,728/0,983, OOS 0,873/0,961), ngưỡng dừng
<0,30 cách xa gấp 3. Kênh hấp thụ: kích cỡ vị thế (6.553 vs 6.411 fill mua; 24.162B vs 23.637B vốn
mua ra) **và parking custom30V** (+0,29pp tỷ trọng TB) — số vị thế riêng biệt gần như không đổi
(2.582→2.566). ⇒ **Giả thuyết Phase 1 §6.2 "vốn cắt ra kẹt vì trần trọng số/tên nên +1,69pp bốc
hơi" BỊ BÁC bằng số đo.** Ước lượng khả thi bậc nhất của Phase 1 (+0,85pp) so với harness thật
(+0,910pp) ⇒ estimator `moved = min((k−1)·C_treat, C_funding)` được kiểm định ngược, dùng lại được.

**BƯỚC 1 — bảng điểm P3:** C1 ΔCAGR +0,910pp > sàn 0,385pp ✅ · C2 Calmar không xấu ✅ · C3 IS
+0,265pp / OOS +1,527pp cùng dấu ✅ (nhưng IS **dưới** sàn nhiễu) · C4 LOO 13/13 năm giữ dấu, năm
lớn nhất (2018) chỉ 22% ✅ · **C5a DSR = 0,0012 tại N_trials=8 (N=7: 0,0051 · N=9: 0,0003) ❌** ·
C5b PBO 0,010 ✅. **Thiếu 1 tiêu chí = NO-GO.**

DSR trượt KHÔNG do quy ước khắt khe: bỏ hết hiệu chỉnh N, `DSR vs SR0=Sharpe pin` chỉ **P=0,602**.
Bootstrap khối vòng L=21 trên chuỗi Δ log-return: CI95 **[−0,350; +1,749]pp**, P(Δ>0)=0,900; bootstrap
THEO CẶP L=21 CI [−0,468; +2,232] P=0,900, L=63 CI [−0,189; +2,140] P=0,945 — **không cửa sổ nào loại
trừ 0 ở 95%**. PBO=0,010 không phải bằng chứng độc lập (họ chỉ 2 cấu hình ⇒ PBO thấp là hệ quả tất
yếu của C3/C4) — cấm trích rời khỏi DSR.

**Cấu trúc thật của "tercile ĐÁY" (phát hiện phải nhớ):** BOTTOM **không phải** một trục conviction
mới — nó gần trùng với hai tier engine đã phân biệt sẵn. BAL: **78,3%** dòng BOTTOM là tier `_W`
(`TIER_PRIORITY`=0 ⇒ rơi đáy tất định); LAG: **99,4%** là `LAG_LO` (và `ta` là hằng số 400,0 trên
toàn panel LAG ⇒ tercile ở đó HOÀN TOÀN do tier quyết định). Trên lệnh thực bị trim: BAL 74/88 là
`_W`, LAG **214/218** là `LAG_LO`. ⇒ "trim 50% BOTTOM" ≈ **hạ tier weight `_W` và `LAG_LO`
(0,08→0,04)** = re-tune tham số trên chính mẫu đã sinh 7 trial trước.

**Không wire gì.** Trục CCS coi như ĐÓNG — không đề xuất biến thể trim khác (30%/70%, theo sổ, theo
regime): mỗi biến thể chỉ nâng N_trials và nâng ngưỡng DSR. Nếu mở lại về sau, câu hỏi đúng là
"tier `_W`/`LAG_LO` có bị định cỡ quá tay không", tiền-đăng ký riêng, **trên dữ liệu ngoài mẫu
2014-2026** (mẫu này đã bị 8 trial dùng hết).

Report: `mike/agents/Taylor/research/ccs_phase2_narrow_trim_bottom_20260906.md`. Files:
`mike/agents/Taylor/research/ccs_phase2_Taylor_20260906_153255/` (`shn_trim.py`+`patch_shn.py`,
`ccs_p2_engine.py`+`patch_engine.py`, `run_leg.sh`, `step0_where_did_the_cash_go.py`,
`analyze_step1.py`, `boot_delta.py`, `tercile_trim50_exp.csv`, `trimlog_trim50_exp.csv`,
`daily/tx/metric_{ctrl,trim50}_exp.csv`, `step0/step1/boot_delta_*.json`). CSV audit dưới
`EXP_TAG=ccsp2ctrl`/`ccsp2trim50` — không chạm đường dẫn pin nào (§8).

⚠️ Bẫy công cụ: `dsr_pbo_annex.circular_block_boot()` trả về **tuple `(CAGR, DD)`**, không phải một
mảng. `ravel()` cái tuple → trộn drawdown vào mẫu CAGR, cho CI [−0,087; +0,016]pp mâu thuẫn thẳng
với điểm ước lượng +0,714pp in ngay dòng trên. Luôn in điểm ước lượng cạnh CI và kiểm CI có ôm lấy
nó không.

## BAL 2025/2026 diagnosis + H-EY tilt (job Taylor_20260909_100425, 2026-09-09) — PAPER-ONLY, NO-GO
- Control tái lập pin R3 BYTE-IDENTICAL: CAGR 28,8627% / Calmar 1,6229 / Final NAV 1.178,0099B,
  md5 `7d053e6201c9d107685ff4d1dd9d2d2a`; self-check 0 VND cả 2 sổ × 4 chân.
- **Tiền đề dispatch sai**: BAL 2025 = **+56,64%** (không âm). Cửa sổ âm = 2026 YTD −2,36%.
- Nguyên nhân 2026 = **regime**, không phải chọn mã: cửa sổ BULL 12 phiên + hold cứng 45 phiên ⇒
  mua đỉnh/bán đáy + gate `state∈{4,5}` khoá BAL ngoài nhịp +10,73% tháng 4. **N thật = 10 cửa sổ.**
- IC test 12 indicator quốc tế, 150 tháng, universe_pit: **không indicator kỹ thuật nào sống OOS sau BH**.
  Chỉ `ey` (IC OOS +0,0747, t 4,81, p_BH<1e-4) và `pe_z` sống. `prox52` đẹp IS, chết OOS (p_BH 0,638).
- H-EY (`BAL_CFO_BLEND` λ=0,25/0,50/1,00, N_trials=3): **NO-GO** — C4 (2021 = +12,93pp / delta full
  +0,78pp), C5a DSR vs control 0,570, C5b PBO 0,6845, C6 dose-response răng cưa. Bootstrap CI95
  [−0,242; +1,666] ôm 0. **Không wire; `BAL_CFO_BLEND` giữ mặc định 0.**
- Bẫy dữ liệu mới: `PC1W/PC2W/PC3W/PC1M/PC2M`, `Open_1D`, `O*` là **forward-looking** (khác `PC_6M`
  quá khứ) ⇒ mở rộng danh sách cấm-filter-live ngoài `profit_*`.
- Báo cáo: `mike/agents/Taylor/research/bal_2025_diagnosis_20260909/report_part{1,2,3}_*.md`

## KẾT QUẢ THAM CHIẾU phiên 2026-09-09 (b) — BAL vòng 2: cơ chế EXIT/TÁI NHẬP adaptive theo market state (job `Taylor_20260909_112201`, PAPER-ONLY)
- **VERDICT NO-GO cả 4 chân.** Tiền đăng ký `mike/agents/Taylor/research/bal_adaptive_exit_20260909/PREREG.md`
  viết TRƯỚC mọi chân treatment; N_trials = 4; **0 tham số tự do** (mọi hằng số lấy từ quy ước
  production: bảng tier-gate {4,5}/{3,4,5}, stop −20%, hằng số 10 phiên của DT exit-gate).
- Control tái lập pin R3 **BYTE-IDENTICAL**: CAGR 28,8627% / NAV 1.178,0099B / Calmar 1,6229 /
  MaxDD −17,785%, CSV md5 `7d053e6201c9d107685ff4d1dd9d2d2a`. Self-check **0 VND** cả 2 sổ, cả 5 chân.
- ΔCAGR: **A (state-exit tại commit) −1,176pp · B (trailing −20% thay hold 45 phiên) −1,037pp ·
  C (candidate clock k≥10) −1,608pp · D (A+B) −1,672pp.** C1 trượt ở mọi chân ⇒ 6 tiêu chí còn lại
  moot. DSR vs SR_ctrl (chân tốt nhất) **0,430**; PBO **0,611**; bootstrap CI95 ôm 0 ở cả 4 chân.
- **Cơ chế chạy ĐÚNG mà vẫn lỗ** (điểm quan trọng nhất): chân A thay 234 exit `TIME` bằng 131
  `MODE_FLIP`; năm 2026 nó thoát 23-27/02 thay vì bị ép bán 10-21/04 đúng đáy — đúng thủ phạm Phần 1
  chỉ ra. Lợi ròng cả năm 2026 chỉ **+0,21pp**, vì trong NEUTRAL "thoát" = đổi rổ momentum sang
  **custom30V** (`PARK_STATES 3:0.7`), **không phải giảm rủi ro**: A tiết kiệm +2,19pp tháng 3 và
  +2,09pp tháng 4 nhưng trả lại **−4,95pp trong tháng 2**.
- Chi phí cấu trúc: DT gate commit **trễ giá 10 phiên** ⇒ thoát-tại-commit biến hold 45 phiên thành
  market-timing trên tín hiệu trễ. 2021 (4/10 cửa sổ) mất **−12,40pp** (A) / −15,44pp (C); 2024 −4,12
  (A) / −10,53 (C). Chân B đổi hình dạng rủi ro theo hướng xấu: mua BAL toàn kỳ 1.480 → 831 lệnh,
  MaxDD −17,8% → **−21,0%**, Calmar 1,62 → **1,32**.
- Candidate clock (`dt_candidate_clock_exp.csv`) tự kiểm chứng: `committed` khớp cổng production
  **0/3.136 mismatch**; PIT test cắt đuôi 4 mốc **0 diff**. Nguồn = bản `vnindex_5state_tam_quan_v34b_clean`
  **trong chính snapshot pin** ⇒ không lệch vintage. Clock chỉ khác commit ở **3 đợt / 45 phiên** toàn kỳ.
- **Trục "sửa cơ chế thoát/tái nhập của BAL" ĐÓNG** (cộng với H-EY NO-GO vòng 1). Không đề xuất
  biến thể tiếp. Hướng duy nhất còn cơ sở nhân quả = nới cổng vào BAL trong NEUTRAL = **đổi thiết kế**,
  cần tiền đăng ký riêng + user duyệt phạm vi.
- Báo cáo: `mike/agents/Taylor/research/bal_adaptive_exit_20260909/report.md`

## KẾT QUẢ THAM CHIẾU phiên 2026-09-09 (c) — BAL vòng 3: nới cổng vào NEUTRAL (trục A) + median lệnh âm (trục B) (job `Taylor_20260909_121342`, PAPER-ONLY)
- **VERDICT NO-GO cả 7 chân.** Tiền đăng ký `mike/agents/Taylor/research/bal_neutral_gate_20260909/PREREG.md`
  viết TRƯỚC mọi chân treatment; N_trials = 7; **0 hằng số tự chế** (mọi giá trị lấy từ production:
  tập state `{3,4,5}` của RE_BACKLOG_BUY, `pe_z < −0,5` của COMPOUNDER_BUY, `WEAK_SIZE=0,05` của
  regime_size, quy ước breadth-tercile PIT 2026-08-22, stop −20%).
- Control tái lập pin R3 **BYTE-IDENTICAL**: CAGR 28,8627% / NAV 1.178,0099B / Calmar 1,6229 /
  MaxDD −17,785%, CSV md5 `7d053e6201c9d107685ff4d1dd9d2d2a`. Self-check **0 VND** cả 2 sổ, cả 8 chân.
- **Trục A** ΔCAGR / MaxDD: **a1 mở `state5 IN (3,4,5)` −3,88pp / −33,59% · a2 (+`pe_z<−0,5`) −2,72pp /
  −27,64% · a3 (+nửa size 5%) −1,56pp / −25,81% · a4 (+breadth tercile HIGH) +0,31pp / −18,79%**
  (ctrl −17,785%). Không chân nào qua C1 (>+0,385pp). Siết càng chặt càng tiến **về phía control**,
  không tới tối ưu mới.
- **Cơ chế**: mở cổng đưa số lệnh BAL 452 → 976 (709 vào ở state 3); CẢ 4 chân A đổi ngày đáy
  drawdown từ 2018-07-05 sang **2020-07-27**, tháng tệ nhất của a1 vs ctrl là **2020-03 −13,22pp**
  ⇒ BAL đi vào cú sập COVID với sổ cổ phiếu gần đầy thay vì rổ parking. Gate `state5 IN (4,5)` đang
  làm việc **chốt rủi ro thật**.
- **Đối chứng exposure (bắt buộc, PREREG §6) — giả thuyết "chỉ hoán đổi rổ" BỊ BÁC**: trên 1.895
  phiên NEUTRAL, `w_equity = w_stock + w_park` đi **73,00% (ctrl) → 88,12% (a1)**, Δ = **+15,1pp**
  (ngưỡng chốt trước 2pp), vì `PARK_STATES="3:0.7"` chỉ nhận 70% book. Và **dù được cấp thêm vốn**,
  lợi suất sổ BAL trong NEUTRAL vẫn GIẢM 32,56% → 29,4-32,8% ⇒ **rổ momentum thua rổ custom30V trong
  NEUTRAL**; không có phần delta nào để quy cho selection.
- **Trục B0 (mô tả, sổ 268 lệnh BAL 2015-2026)** — median lệnh âm là **ĐẶC TÍNH**, không phải khiếm
  khuyết: `mean > median` **11/11 năm**, skew > 0 **10/11 năm**, median âm **4/11 năm** (2015, 2018,
  2025, 2026). **2025 KHÔNG bất thường**: phân vị 30% về median/hit/top3-share, 40% về mean, 70% về
  skew. Phản trực giác: 2025 **phụ thuộc đuôi ÍT HƠN** mức thường (top-3 share 42,5% vs trung vị các
  năm 78,3%). Toàn kỳ top 3 lệnh (1,1%) = 14,5% tổng lãi gộp; top 10 (3,7%) = 32,4%.
- **Trục B1** (ΔCAGR / Δmedian / Δhit / Δ đuôi-phải): **b1 stop −10% +0,32pp / −3,79pp / −8,25pp /
  +7,70pp** (tỉ lệ dính stop 12,3% → **35,9%**; cắt lỗ sớm hơn làm median TỆ ĐI vì cắt trúng lệnh sẽ
  hồi; toàn bộ delta từ **một năm 2021**, C4a = 1,49) · **b2 chốt lời 50% ở +20% −0,41pp / +2,06pp /
  +2,47pp / −5,13pp** (chân DUY NHẤT nâng được median — và trả giá đúng bằng đuôi phải + CAGR, Calmar
  1,623 → 1,471) · **b3 `pe_z<−0,5` mọi lệnh −0,80pp / −0,71pp** (cắt 23% số lệnh, nâng mean không
  nâng median).
- DSR vs SR_ctrl mọi chân **0,128-0,562** (ngưỡng 0,95); PBO (CSCV S=16, 8 config) **0,519**;
  bootstrap CI95 ôm 0 ở cả 7 chân. b1 là chân DUY NHẤT qua C3 (IS +0,26 / OOS +0,37) nhưng dưới sàn nhiễu.
- **Đóng cả 2 trục. Không wire gì** — `NGATE`/`BRULE` là env nghiên cứu mặc định `off`; production
  `signal_v11_sql.py` / `pt_v23_audit_2014.py` / `simulate_holistic_nav.py` / `filter.json` /
  `macro_state_live.py` KHÔNG bị sửa. Đây là **vòng NO-GO thứ 3 liên tiếp** trên BAL (chọn mã → cơ chế
  thoát → cổng vào + luật lệnh) ⇒ V2.4 ở điểm ổn định cục bộ; nguồn lợi nhuận trong NEUTRAL là
  **custom30V parking**, không phải momentum.
- Báo cáo: `mike/agents/Taylor/research/bal_neutral_gate_20260909/report.md`

## KẾT QUẢ THAM CHIẾU phiên 2026-09-09 (d) — custom30V vòng 4: thành phần/chọn mã của rổ parking (job `Taylor_20260909_153631`, PAPER-ONLY)
- **VERDICT NO-GO cả 4 chân.** Tiền đăng ký `mike/agents/Taylor/research/custom30v_selector_20260909/PREREG.md`
  (md5 `454f40c0a6846c260e34439f98a58d71`) viết TRƯỚC mọi chân treatment; N_trials = 4; 0 hằng số tự
  chế (mọi giá trị lấy từ production / `banking_valuation_framework.md`). Mô tả nền: `PHASE0.md`.
- Control tái lập pin R3 **BYTE-IDENTICAL**: CSV md5 `7d053e6201c9d107685ff4d1dd9d2d2a`, CAGR 28,8627% /
  NAV 1.178,0099B / Calmar 1,6229 / MaxDD −17,785%. Self-check **0 VND** cả 5 chân.
- **L2 (trục dòng tiền)** thay `1/PCF` → `cfy3 = (CF_OA_3Y/3)/vốn hoá` (phủ 100,0%, Spearman với
  1/PCF chỉ **0,319**): ΔCAGR **+0,09pp**, Calmar 1,608 < ctrl, IS +0,80 / **OOS −0,60**, C4a 1,82 /
  C4b 4,19 → trượt sạch. Cộng `eyonly` (−0,05pp, 07-14): **chân thứ hai của yieldcombo không mang
  thông tin** — bỏ, giữ, hay thay bằng thước đo tương quan 0,32 đều ra cùng chỗ; rổ gần như hoàn toàn
  do `rank(1/PE)` quyết định. **NO-GO thứ 4 trên trục cashflow-quality ⇒ đóng trục.**
- **L3 (lens ngân hàng)** ghim SỐ LƯỢNG ngân hàng (`d_bank_name_share = 0,00pp` — cơ chế chạy đúng
  thiết kế), chỉ đổi TÊN theo Gordon `(ROE5Y−0,05)/0,08`: ΔCAGR **+0,31pp** (dưới sàn nhiễu 0,385),
  **Calmar TỆ ĐI** 1,591 < 1,623, MaxDD −18,34%. Chọn *ngân hàng nào* không có gì thu hoạch.
  **⇒ đóng nốt trục (2)+(3) của roadmap selector.**
- **L1 (độ rộng pool 60 → 90 → 120)** đơn điệu mọi chiều: **+1,07pp / +2,62pp**, MaxDD −16,33 / **−14,95**,
  Calmar 1,833 / **2,105**, IS +0,20/+1,44 và OOS +1,90/**+3,75** (OOS > IS, ngược chữ ký overfit).
  C4a 0,42/0,24 · C4b 0,45/0,37 · PBO toàn họ **0,0216**. **Nhưng trượt C5a DSR 0,656/0,778 (ngưỡng
  0,95) và C6 bootstrap CI95 [−1,20;+2,75] / [−0,116;+3,98] ôm 0** (L1b P(Δ>0)=0,969, sát mép — sát
  mép vẫn là trượt). Đọc đúng: **chưa chứng minh được** (12,5 năm không đủ mẫu), khác hẳn L2/L3 **đã bác bỏ**.
- **Đối chứng bắt buộc §6 — phát hiện thật của L1**: (a) KHÔNG đổi mức rủi ro — trên 1.895 phiên
  NEUTRAL `w_equity` 72,995 → 72,843/72,806, Δ **−0,2pp** (ngưỡng ±2pp) ⇒ delta đến từ chọn mã;
  (b) **NHƯNG là một cú CƯỢC NGÀNH** — `d_fin_name_share` **−6,32/−12,43pp**, `d_bank_name_share`
  −3,61/−8,06pp, vượt ngưỡng khai trước 5pp gấp 2,5 lần ⇒ theo luật đã chốt phải báo cáo như cược
  ngành, không phải "selector tốt hơn". Cơ chế: ngân hàng là nhóm thanh khoản nhất VN nên pool
  **top-60 thanh khoản** cấu-trúc-hoá việc quá tải ngân hàng (Phần 0 đo: **49,1% trọng số toàn kỳ,
  67,5% OOS, đỉnh 93,3%, đang tăng**); nới pool **pha loãng** chứ không "chọn giỏi hơn".
- **Đối chiếu `fincap` (07-14) — cùng mục tiêu, 2 cơ chế trái dấu ~3pp**: cắt trọng số cùng tập tên
  0,30/0,45/0,50/0,55 = **−0,64/−0,84/−0,74/−0,32pp**; đổi tập tên được cạnh tranh (L1b) = **+2,62pp**.
- **Cái giá của L1b**: ADV rổ trung vị **1.743,7B → 510,3B/ngày (−71%)**. Cap 20%-ADV được engine
  cưỡng chế thật (`simulate_holistic_nav.py:440-446`) nên số L1b đã tính ràng buộc chặt hơn 3,4 lần,
  nhưng **trần dung lượng V2.4 dịch xuống tương ứng** (không ràng buộc ở NAV 1-5B; là ràng buộc chính
  từ ~100-150B). Turnover 32,3% → 35,5%/38,7%/quý (dưới trần 1,5×, không phải trừ thêm chi phí).
- **Không wire gì**; env nghiên cứu (`eycfq`, `BASKET_BANKSWAP`, `BASKET_POOL_N`) mặc định **OFF**;
  `filter.json` / `simulate_holistic_nav.py` / `pt_v23_audit_2014.py` / `trading_rules.json` KHÔNG bị sửa.
  Mức park 80% (config F1) không đụng tới.
- **Câu hỏi để lại cho user/Mike (quyết định, không phải backtest)**: rổ đỗ tiền đang có ~49% trọng số
  ở ngân hàng — có chủ ý không? Nếu KHÔNG, nới pool là đòn bẩy rẻ nhất đã biết (đổi lại −71% thanh
  khoản); nếu CÓ, khai báo tường minh thành rule ngành kiểm soát được. Nếu đi tiếp L1: **không** quét
  thêm điểm pool (tuning, sẽ chết ở DSR) mà tiền đăng ký câu hỏi khác — placebo đếm-khớp tách hiệu ứng
  pha-loãng-ngành khỏi thêm-tên-rẻ (`BASKET_PLACEBO_FIN` đã có sẵn trong bản copy nghiên cứu).
- Báo cáo: `mike/agents/Taylor/research/custom30v_selector_20260909/report.md`

## VÒNG 5 custom30V — PHÂN RÃ PLACEBO nguồn gốc +2,62pp của L1b (2026-09-10, job Taylor_20260909_165335)

PAPER-ONLY, **không wire gì**, không có verdict GO/NO-GO (vòng này đo phân rã, không tìm chân).
Tiền đăng ký `mike/agents/Taylor/research/custom30v_placebo_20260910/PREREG.md`
(md5 `6c11b1bc908cc74d18bda86b44b3e243`, viết trước khi chạy chân nào).
Báo cáo: cùng thư mục, `report.md` (md5 `5f1013c0ea2a6b03d2fb1b5ab088c6e2`).
Control tái lập **pin R3 byte-identical** (`7d053e6201c9d107685ff4d1dd9d2d2a`); `self-check 0 VND` 8/8 chân.

Thiết kế 2×2: `pool ∈ {60,120}` × `số tên tài chính ép vào top-30 ∈ {đếm của ctrl, đếm của L1b}`,
cưỡng chế bằng `BASKET_PLACEBO_FIN` + `BASKET_PLACEBO_MODE=top` (mới, bảo toàn thứ hạng; bản
`random` gốc 07-14 giữ làm chân phụ). Khớp số đếm **48/48 kỳ** cả hai chiều.

| | TỔNG (L1b) | ΔP1 pha loãng ngành | ΔP2 thêm tên rẻ | tương tác |
|---|---|---|---|---|
| cấp NAV | +2,621pp | +0,622 (23,7%) | +1,303 (49,7%) | +0,695 (26,5%) |
| cấp RỔ gross | +6,325pp | **−3,064** (−48,4%) | **+5,731** (+90,6%) | +3,658 (57,8%) |

- **Kết luận: (Y) THÊM TÊN RẺ chiếm ưu thế; (X) pha loãng ngành ÂM ở cấp rổ.** Bootstrap chung cấp
  rổ: ΔP2 là thành phần DUY NHẤT có CI95 loại trừ 0 `[+0,05; +8,30]`; `P(ΔP2>ΔP1)=0,996`.
  Theo luật NAV chốt trước thì nhãn là *hỗn hợp* (ΔP2 = 49,7% < ngưỡng 60%) — ghi đúng luật, không sửa.
- **Tỷ lệ phân rã KHÔNG đo chính xác được**: `%ΔP1` CI95 **[−52%; +91%]**, `%ΔP2` **[−46%; +135%]**,
  `P(ΔP2>ΔP1)` cấp NAV chỉ 0,718. Đừng trích "23,7%/49,7%" như số đã xác lập.
- **Thứ hạng `yieldcombo` trong nhóm tài chính CÓ thông tin**: `mode=random` (bốc ngẫu nhiên tên tài
  chính, cùng số đếm) xoá sạch cả hai hiệu ứng — ΔP1r +0,047 / ΔP2r +0,009, tương tác 97,8%.
  Prior khai trước ("random ≈ top", dựa trên L3) **SAI**. Không mâu thuẫn L3: L3 hỏi "có lens KHÁC
  tốt hơn 1/PE không" (không), vòng này hỏi "thứ tự 1/PE có ngẫu nhiên không" (không).
- **Ghim SỐ ĐẾM không ghim được TIỀN**: P2d `%trọng số tài chính` 59,87% (ctrl 52,81 — vượt 7,1pp);
  P1d 34,18% (L1b 39,48 — thấp 5,3pp). Giới hạn thật của phân rã, phần "tương tác" hưởng sai số này.
- **Thanh khoản — ngân hàng LÀ thanh khoản**: ADV rổ trung vị ctrl 1.743,7B/ngày → **P1d 1.329,5B
  (−23,8%)** dù pool KHÔNG đổi → P2d 971,8B (−44,3%) → L1b 510,3B (−70,7%). Giả thuyết dispatch
  ("P1 giữ pool 60 nên giữ được thanh khoản") **bị phủ định**.
- **Giá để de-bank** (trả lời chính sách user 2026-09-09 "giảm ngân hàng là mục tiêu tự thân"):
  ép số đếm ở pool 60 cắt trọng số BANK **49,14% → 33,11% (−16,0pp)** với ΔCAGR NAV **+0,62pp
  (CI [−0,68;+1,73], không phân biệt được với 0)** và **−23,8% ADV**. Khác hẳn `fincap` (cắt trọng
  số trên CÙNG tập tên: −0,32…−0,84pp, 07-14).
- Thống kê đúng như khai trước: **mọi chân trượt DSR** (max 0,778) và **mọi CI95 cấp NAV ôm 0**;
  PBO CSCV 0,0275; LOYO P1d 0,87 / P2d 0,63 (>0,5). *Chưa chứng minh được*, không phải *đã bác bỏ*.
- **Đề xuất (CHỈ đề xuất, chưa backtest, cần tiền đăng ký MỚI)**: nếu user muốn giảm ngân hàng vì
  lý do cấu trúc → **trần theo SỐ TÊN** (giới hạn `k` tên BANK+INS+SEC trong top-30, giữ pool 60,
  giữ `yieldcombo` chọn tên tài chính điểm cao nhất), KHÔNG phải trần trọng số, KHÔNG quét `k`.

⚠️ **Bẫy harness bắt được vòng này**: `wc_env.sh` export `BQ_LOCAL_CACHE=data/bq_cache` (cache SỐNG,
cron ghi 23:45 ICT) ⇒ script nghiên cứu dùng `os.environ.setdefault("BQ_LOCAL_CACHE", "<snapshot>")`
**không ghi đè được** và âm thầm đọc cache sống → cùng một chân ctrl cho 3 level khác nhau ở 3 lần
chạy. **Phải GÁN CỨNG `os.environ["BQ_LOCAL_CACHE"]` và in ra cache đang dùng.** Chân NAV không bị
ảnh hưởng (`run_leg.sh` truyền tường minh qua `env`; ctrl trùng pin byte-identical).

## 2026-09-10 — AMH #3 (change-point trên chuỗi IC) + AMH #4 (fitness matrix trục-2 breadth PIT)

Job `Taylor_20260910_131908` · PAPER-ONLY, không wire · báo cáo đầy đủ:
`mike/agents/Taylor/research/amh_changepoint_fitness_20260910/CONCLUSION.md`

**Môi trường**: `$DNA_PYEXE`; panel `data/edge_panel.csv` (29.687 obs / 438 mã / `ticker_prune`
liq≥1e9, formation = phiên đầu mỗi tháng, 2014-01→2026-06); IC pin `data/edge_health_ic.csv`;
breadth `tav2_mike.universe_pit` (CANONICAL); DT5G `tav2_bq.vnindex_5state_dt5g_live` (CANONICAL).
**Control leg PASS**: dựng lại IC fwd-3M từ panel khớp artifact pin **max|Δ| = 9,97e-17**
(bắt buộc sao chép cả bước winsorize `fwd_3m` 0,5%/99,5% của `load_panel()`).

**AMH #3 — NO-GO.** CUSUM: 20 alarm, false-alarm 35%, chỉ 5% trùng điểm gãy hindsight, median lag
6,0 th **vs nhãn 12M hiện tại 4,0 th** ⇒ chậm hơn. BOCPD: 7 alarm, 0% trùng. Không dose-response
(h=4/5/6 → 56,5%/35,0%/46,7%). Với null **block-permutation** (block=3 = độ trùm fwd-3M) chỉ còn
**3 điểm gãy có ý nghĩa trên cả 10 signal × 12,5 năm** (null i.i.d. ngây thơ cho 17 — ảo ảnh).
→ **KHÔNG** thêm dòng `P(regime-shift)` vào `edge_health_block.md`.

**Sản phẩm phụ — lỗi thống kê thật trong production.** Chuỗi IC fwd-3M chồng lấn ⇒ MA(2)
by-construction: `ac1` 0,33–0,71, `n_eff` 26–75 chứ không phải 150. Cổng `|t|≥2` của
`edge_health_monitor.py::edge_row()` (dòng 265-271) chia `sqrt(150)` ⇒ **phóng đại ~1,5–2,4×**.
3/10 signal mất tư cách robust khi dùng `n_eff`: ROIC5Y 3,24→1,46 · ROE_Min5Y 4,03→1,67 ·
**mom_200 3,68→1,67 ⇒ nhãn `FLIPPED` lẽ ra không được phát.** Đề xuất sửa 1 dòng — **CHƯA sửa**,
cần `quant-skeptic` CONFIRMED + user duyệt (chạm đầu vào allocator edge-gate).

**AMH #4 — momentum chết ở MỌI ô sau 2020.** Lưới 5×3 chỉ có **30/130 ô (23%) đạt hạng kết luận**
(n≥18); BEAR/EXBULL không ô nào đọc được. Toàn mẫu: `mom_200` chỉ có 3 ô hạng kết luận, **cả 3 là
NEUTRAL và đều dương** (+0,087/+0,118/+0,104) ⇒ giả thuyết "chết ở NEUTRAL breadth-thấp" **BÁC BỎ**.
Nhưng tách IS/OOS: **8/8 phạm vi dương ở IS 2014-19** (ALL +0,135 t=3,91; NEUTRAL +0,164 t=5,09)
→ **8/8 phạm vi ≈0 ở OOS 2020+, 0/8 có ý nghĩa** (ALL −0,009; NEUTRAL +0,005). LOO theo năm 2020+:
[−0,027; +0,015], không năm nào cứu. `D_RSI` y hệt. **Vết gãy là THỜI GIAN (~2020), không phải
regime — không trục điều kiện nào cứu được BAL.**

**Value/quality**: PE **mạnh lên khắp nơi** (IS −0,014 ns → OOS **−0,081\***, LOO [−0,091;−0,070],
có ý nghĩa OOS ở cả 3 tercile breadth) · ROE_Min5Y **giữ nguyên** (+0,052\*→+0,063) ·
ROIC5Y suy nhẹ (ô CRISIS +0,087\*) · PB_z **đảo dấu thật** (+0,056→−0,064\*) · FSCORE suy
(+0,081\*→+0,018, khớp nhãn FADING). ⇒ signal DỰA TRÊN GIÁ sụp ~2020; định giá cơ bản mạnh lên;
sàn chất lượng giữ.

**Bug trong `fitness_matrix.py` (bản cũ) — đề xuất ARCHIVE, đừng sửa path rồi chạy lại**:
(1) **look-ahead** — gán state theo MODAL state cả tháng, lệch state-PIT-tại-hình-thành ở
**24/150 tháng (16%)**; (2) đọc `data/dt5g_vnindex.csv` (lệch **52/3121 phiên** vs bảng live
canonical, đứng từ 2026-07-09) thay vì `vnindex_5state_dt5g_live`; (3) t-stat thô trên chuỗi
chồng lấn. Bản thay thế: `fitness2.py` (state PIT, bảng canonical, t Newey-West lag 2).

**Caveat**: panel là `ticker_prune`, `mom_200` thô ≠ `SIGNAL_V11` ⇒ kết luận cấp **SIGNAL**, chưa
phải cấp NAV; chưa chạy full-engine. Không recommend wire config nào ⇒ DSR/PBO không áp dụng
(`quant-research` mục 13). `git status` sạch trên mọi `.py` production.

## 2026-09-10 — BAL EDGE-GATE (AMH #1): **NO-GO** — job `Taylor_20260910_131906`

**Câu hỏi (Mike, AMH review 09-10 gap G1):** dựng edge-gate cho book BAL đối xứng với gate `w_LAG`
đang LIVE.

**KẾT LUẬN: NO-GO, không wire gì.** ⚠️ **KHÔNG trích 29,16% như số mới của R3** — pin R3 giữ nguyên
**28,86%**. Ba tầng đều bác:

1. **Gate đối xứng LAG BẤT KHẢ THI về cấu trúc.** Mọi buy tier trong `TIER_BAL` yêu cầu
   `state5 IN (4,5)` (`signal_v11_sql.py`) ⇒ BAL là book BULL-only, 0 phiên BULL trong
   2014/15/16/19/22/23, cohort tới theo **10 episode**, khoảng trống tới 25 tháng. Đọc NHÂN QUẢ tại
   lúc mở mỗi cụm: 3/6 cụm `n12_av=0` (staleness 819 và 688 ngày); 3 cụm còn lại xếp hạng NGƯỢC
   (gate đọc 2,69 → cụm thực +12,49pp; đọc 12,49 → cụm thực −6,22pp).
2. **Chỉ báo nhanh fwd-1M không mua lại được 3 tháng.** 19 cảnh báo ghép được: **median lead 1,0
   tháng** trong khi sàn CƠ HỌC do chênh trễ công bố đã là **2 tháng miễn phí** ⇒ theo tháng tín hiệu
   nó FLIP **muộn hơn 1 tháng**. Giá: 8/27 cảnh báo 1M không bao giờ được 3M xác nhận (30%) + bỏ sót
   3 cảnh báo 3M thật.
3. **Backtest bác bằng chính placebo của nó.**

### Bảng 8 chân (snapshot `bq_cache_asof20260729_postrestate`, threads=1, `$DNA_PYEXE`, lệnh pin R3 nguyên văn, `EXP_TAG` mọi chân, self-check **0 VND** cả 8)

| Chân | CAGR | Sharpe | MaxDD | Calmar | Final NAV | ΔCAGR |
|---|---|---|---|---|---|---|
| **control = pin R3** | **28,86%** | 1,90 | −17,79% | 1,62 | 1.178,01B | — |
| inert (bản sao engine, không mask) | 28,86% | 1,90 | −17,79% | 1,62 | 1.178,01B | +0,00pp |
| **g6 slot 12→6 (CHỐT TRƯỚC)** | 29,16% | 1,92 | −17,79% | 1,64 | 1.212,11B | +0,30pp |
| g10 12→10 | 29,18% | 1,93 | −17,79% | 1,64 | 1.214,24B | +0,31pp |
| g8 12→8 | 29,02% | 1,90 | −17,79% | 1,63 | 1.196,23B | +0,16pp |
| g4 12→4 | 29,22% | 1,96 | −17,79% | 1,64 | 1.219,87B | +0,36pp |
| g0 12→0 | 25,89% | 1,80 | −17,79% | 1,46 | 881,14B | −2,97pp |
| **PLACEBO (mask lịch)** | **29,26%** | 1,93 | −17,79% | 1,65 | 1.224,16B | **+0,40pp** |

**Chân control tái lập TUYỆT ĐỐI pin R3 + CSV md5 `7d053e6201c9d107685ff4d1dd9d2d2a`** = đúng md5 đã
pin 08-03. **Chân inert cho CSV BYTE-IDENTICAL với control** ⇒ bản sao engine nghiên cứu chứng minh
được là trơ; mọi Δ là do gate.

### 4 căn cứ NO-GO (độc lập nhau)
1. **MaxDD GIỐNG HỆT TỪNG CHỮ SỐ ở cả 8 chân**: `−0,17785101`, đáy 2018-07-05. Đáy nằm trong cửa sổ
   gate có **0 ngày active** ⇒ gate không thể chạm vào chính cái drawdown nó sinh ra để bảo hiểm.
2. **Placebo THẮNG gate thật** (+0,40 vs +0,30pp) và thắng mọi bậc thang liều. Mask lịch không mang
   một bit thông tin edge nào ⇒ +0,30pp chỉ là "ít slot BAL hơn trong 2020-2024".
3. **Leave-one-episode-out chỉ 1/4 dương.** Cả 3 episode có cảnh báo FLIPPED thật đều MẤT tiền khi
   cắt slot (ep6 −0,09 / ep8 −0,01 / ep14 −0,10pp); chỉ ep20 (12 phiên 01/2026) +0,12pp. Sign test
   p=0,625. 4 episode cộng lại **−0,08pp**; toàn bộ +0,23pp tổng đến từ **+0,31pp RESIDUAL ngoài
   chúng** (2025 đóng góp +0,032 log dù có 0 ngày gate) = nhiễu đường đi.
4. **Thang liều KHÔNG đơn điệu**: 10→+0,31 · 8→+0,16 · 6→+0,30 · 4→+0,36 · 0→−2,97.

**N khai trước = 4 episode độc lập** (213/482 phiên BULL). **IS 2014-2019 có 0 episode gate-active ⇒
walk-forward KHÔNG phân xử được**, đã khai trong prereg và thay bằng LOO. N=4 thì sign test tốt nhất
p=0,125 — không p-value nào ở đây qua được ngưỡng thường. `N_trials=6`. **DSR/PBO KHÔNG áp dụng**
(không đề xuất wire cấu hình nào).

### Kết quả GIÁ TRỊ NHẤT lại là cái bác bỏ tiền đề
`g0` cho thấy **verdict `mom_200` FLIPPED KHÔNG dịch được thành lỗ của book BAL** (chặn hẳn BAL khi
FLIPPED = −2,97pp CAGR, Calmar 1,62→1,46). Cơ chế: `edge_health_monitor` đo IC cross-sectional trên
**toàn universe thanh khoản hàng tháng**, còn BAL đã lọc sẵn theo **state (chỉ BULL/EXBULL) + tier +
EXBULL-suppression** — hai quần thể khác nhau. ⇒ **G1 phải phát biểu lại: BAL KHÔNG thiếu vòng phản
hồi; nó đã có một vòng theo TRẠNG THÁI, và lớp edge-conditional thứ hai đã đo và bị bác.**

### Phát hiện phụ (chưa sửa, đề xuất job riêng)
`data/lag_edge_health.csv` key `mean12` theo **entry** trong khi return chỉ biết sau 25 phiên. **LIVE
vô hại** (file chỉ chứa event đã hoàn thành, asof trễ ~5 tuần). **BACKTEST thì có**: `pt_v23_audit_2014.py`
reindex chuỗi entry-keyed này trên toàn 2014-2026 ⇒ ngày `d` đọc giá trị cần dữ liệu `d+25` phiên.
Nằm trong phần validate của edge-conditional allocator. Không phải lý do đổi gate live.
⚠️ **ĐÃ ĐO XONG 2026-09-10 — xem mục "ĐO LẠI CỔNG EDGE-CONDITIONAL" cuối file.** Con số "+0,60pp"
viết ở dòng này lúc đầu là **KHÔNG CÓ NGUỒN PIN** trong registry; giá trị đo lại trên pin R3 hiện
hành là **+0,29pp**. Lỗi khoá-theo-entry KHÔNG giải thích chênh lệch đó (nó chỉ đáng +0,02pp).

**Files:** `mike/agents/Taylor/research/bal_edge_gate_20260910/` (PREREG.md ·
CONCLUSION_bal_edge_gate_20260910.md · 8 log · analyze_out.txt · gate_mask.csv · bal_edge_health.csv) ·
CSV `data/v23_golive_audit_2014_now_..._exp_bg_{ctrl,inert,g0,g4,g6,g8,g10,plac}_univpit.csv`.
Canonical `..._wtnamecap.csv` **KHÔNG bị đụng**. `git status` sạch trên mọi file production.


---

## 2026-09-10 — ĐO LẠI CỔNG EDGE-CONDITIONAL `w_LAG` + đóng lỗi khoá-entry của `lag_edge_health.csv` — job `Taylor_20260910_142406` (user duyệt 21:23 ICT) — KHÔNG WIRE, KHÔNG ĐỔI GATE LIVE

**Việc:** trả lời đúng 1 câu — trong phần chênh đã công bố của allocator edge-conditional, bao nhiêu
còn sống khi `mean12` khoá theo ngày **RA** (lúc return biết được) thay vì ngày **VÀO**?

**Môi trường** (verbatim từ job `Taylor_20260910_131906`): `BQ_LOCAL_CACHE=data/bq_cache_asof20260729_postrestate`,
`BQ_CACHE_THREADS=1`, `NAV_TOTAL_B=50`, `ETF_LIQ=custompitg`, `BASKET_WT=namecap`,
`BASKET_SELECT=yieldcombo`, `PARK_STATES=3:0.7`, `AUDIT_END=2026-06-19`, `$DNA_PYEXE`,
`v23a none postbull 0 edge`, `EXP_TAG` mọi leg.

| leg | CAGR | Sharpe | MaxDD | Calmar | Final NAV | self-check | md5 |
|---|---|---|---|---|---|---|---|
| `ekctrl` — pin R3, engine production | 28,86% | 1,90 | −17,79% | 1,62 | 1.178,01B | 0 VND | `7d053e6201c9d107685ff4d1dd9d2d2a` ✅ = md5 pin |
| `ekinert` — copy research, switch OFF | 28,86% | 1,90 | −17,79% | 1,62 | 1.178,01B | 0 VND | byte-identical ctrl ✅ |
| `ekexit` — cổng đọc trục ngày RA | **28,88%** | 1,90 | **−17,70%** | **1,63** | 1.180,40B | 0 VND | `c24f39071a400cff5d956a2fc5288af9` |
| `eknoedge` — allocator, cổng TẮT | 28,58% | 1,87 | −18,56% | 1,54 | 1.145,66B | 0 VND | (chân mẫu số) |

**(1) LỖI KHOÁ-ENTRY: có thật, nhưng VÔ HƯỚNG ⇒ ~107% phần chênh còn sống.**
Δ điều trị = **+0,021pp CAGR** (28,86 → 28,88), premium so với cổng-tắt đi từ **+0,288pp → +0,309pp**.
|Δ| nằm **~19 lần bên trong** dải nhiễu ±0,40pp mà một placebo KHÔNG mang thông tin đã làm dịch chuyển
chính harness này (job `Taylor_20260910_131906` §5) ⇒ **PHẢI trích là "không phân biệt được với 0"**,
KHÔNG được trích như ước lượng điểm.
Phân rã theo 15 đợt bất đồng (N=15 run liên tục, KHÔNG phải 300 phiên): gross Σ|run| = 7,234 log-%
nhưng net chỉ +0,808, dấu chia **7+/8−, sign-test p=0,93**. ⇒ Đọc `mean12` sớm 5 tuần là **tung đồng
xu** về việc cổng bật hay tắt gần ngưỡng 4%, KHÔNG phải nhìn trộm tin tốt. Từng cửa sổ riêng lệch tới
±1,2% NAV; triệt tiêu trên 12 năm. **LIVE CHƯA BAO GIỜ BỊ ẢNH HƯỞNG** (file chỉ chứa event đã hoàn tất,
allocator ffill giá trị cũ-nhưng-thật). **Không đề xuất đổi gate live. Không wire gì.**

**(2) ĐÍNH CHÍNH SỐ — cổng đáng +0,29pp trên pin R3 hiện hành, KHÔNG phải +0,60pp.**
Đo trực tiếp so với CHÍNH allocator đó với cổng TẮT: **28,86% vs 28,58% = +0,288pp** (entry-keyed,
tức đúng cấu hình đang công bố), Calmar 1,62 vs 1,54, MaxDD −17,79% vs −18,56%.
⚠️ **Con số "+0,60pp" KHÔNG CÓ RUN NGUỒN NÀO ĐƯỢC PIN** — grep toàn `data/results_registry.md`,
`mike/kb/KNOWLEDGE.md`, `mike/kb/events_buffer.md`: chuỗi đó chỉ xuất hiện trong chính các entry
ngày 2026-09-10 nhắc lại nó, không có mục `## 2026-06-13`, không CSV, không md5. Code chỉ ghi
"validated walk-forward 2026-06-13" (`pt_v23_audit_2014.py:172`) mà **không nêu con số nào**.
Cấu hình 06-13 nằm **TRƯỚC** repin `universe_pit` 08-03 và trước snapshot `asof20260729_postrestate`,
nhiều khả năng khác cả `NAV_TOTAL_B`/`ETF_LIQ`/`BASKET_*`.
⇒ **Quy tắc trích dẫn từ nay: dùng +0,29pp của pin R3.** Muốn trích +0,60pp thì BẮT BUỘC kèm môi
trường và nói rõ là số không tái lập được. Giữ nguyên câu chữ cũ ở mục 09-10 phía trên để audit.
**Lỗi khoá-entry KHÔNG giải thích chênh lệch này** — nó đẩy premium đi NGƯỢC chiều (+0,02pp).

**Kỷ luật phạm vi:** đúng 1 leg điều trị; `eknoedge` là MẪU SỐ (không có nó thì "bao nhiêu pp còn
sống" không có đơn vị), không phải biến thể. `EDGE_THR=4.0` không hề dịch. `N_trials=1`, khai trong
PREREG viết TRƯỚC mọi leg. DSR/PBO không chạy (không đề xuất config nào để wire). `data/lag_edge_health.csv`
**KHÔNG bị đụng** (md5 `f30a5beadde2bc5e117eca47021aabef`). `git status` sạch mọi `.py` production —
Mike verify độc lập cùng lượt.

**Ba việc cố ý KHÔNG làm (ghi lại thay vì chạy):** (a) exit-keyed tilt nhiều hơn (51,3% vs 47,3%
phiên) và MaxDD/Calmar nhỉnh hơn — **KHÔNG phải bằng chứng**, 7+/8− p=0,93; (b) cho
`edge_health_monitor.py` xuất thêm cột exit-keyed để backtest causal by construction — là thay đổi
production **không có lợi ích đo được** (chính job này là phép đo, và nó không tìm thấy gì);
(c) truy nguồn +0,60pp — việc khảo cổ registry, không phải việc quant.

**Files:** `mike/agents/Taylor/research/lag_edge_exitkey_20260910/` (PREREG.md ·
CONCLUSION_lag_edge_exitkey_20260910.md · build_exitkey_series.py · lag_edge_health_exitkey.csv ·
pt_v23_exitkey.py · analyze_legs.py → analyze_out.txt · 4 log leg) ·
CSV `data/v23_golive_audit_2014_now_..._exp_{ekctrl,ekinert,ekexit,eknoedge}_univpit.csv`.

---

## 2026-09-25 — ORB intraday: validate ĐÚNG config ĐANG DEPLOY (lần đầu) + cơ chế cảnh báo sớm

Job `Taylor_20260925_103217`. **PAPER-ONLY, không chạm tiền thật, không đổi tham số đang chạy.**
Artifact: `mike/agents/Taylor/research/orb_deployed_config_validation_20260925/`.

**Đối tượng** = tổ hợp trong `orb_pt.py`, KHÔNG phải config trong `vn30f_orb_strategy.py` /
`vn30f_orb_final.py`: exit 14:30 · KHÔNG stop · TẤT CẢ ngày (không lọc |OR|) · size cố định ·
slip 1 tick · fee 0,6bps round-trip · VN30F1M.

**Neo provenance (bắt buộc đọc trước khi trích số):** `orb_core.py` tái tính 75 phiên trong cửa sổ
live rồi đối soát từng cột với `data/orb_pt_log.csv` — **75/75 ngày khớp, lệch lớn nhất mọi cột
2,98e-16**. Engine validate này ĐÚNG là config đang chạy. `viec_a_validate.py` tự abort nếu lệch > 1e-9.

**Tape**: ghép `data/vn30f1m_1min.csv` (2023-09-11→2026-06-09) + `research/orb_reeval_20260925/vn30f1m_live_snapshot_20260925.csv`
(2026-01-23→2026-09-25). 21.272 bar trùng nhau, **1 bar lệch** (high/low 0,3đ) ⇒ cùng tape.
**745 phiên** có signal, 2023-09-11→2026-09-25.

| | n | mean/phiên | Sharpe | cum | MaxDD | t |
|---|---|---|---|---|---|---|
| FULL | 745 | +9,31bps | **+1,59** | +93,69% | −8,07% | +2,73 |
| BACKTEST pre-live | 670 | +9,34bps | +1,59 | +81,60% | −8,07% | +2,60 |
| LIVE paper | 75 | +9,03bps | +1,54 | +6,66% | −6,15% | +0,84 |
| IS (<2025-01-01) | 324 | +6,18bps | +1,17 | +20,77% | | +1,32 |
| **OOS (≥2025-01-01)** | 421 | +11,72bps | **+1,87** | +60,39% | −7,20% | +2,42 |

**Per-year: 4/4 năm DƯƠNG** (2023 từ 09-11 +1,44 · 2024 +1,07 · 2025 +1,60 · 2026 đến 09-25 +2,33);
theo quý **12/13 quý dương** (chỉ 2023Q3 âm). **OOS TỐT HƠN IS** — không có dấu hiệu overfit theo thời gian.

⚠️ **GIẢI QUYẾT gate criterion #2**: khoản lỗ 2024 mà tiêu chí đó nói đến thuộc **config GỐC**
(exit 14:00/stop 0,7%/|OR|≥0,2%: 2024 = −4,50%, Sharpe −1,84), KHÔNG thuộc config đang chạy
(2024 = +12,86%, Sharpe +1,07). Đây là **2 chiến lược khác nhau**, không phải 1 chiến lược bị
"hoà tan". Với config ĐANG CHẠY thì không tồn tại năm lỗ nào cần giải thích.

**PSR/DSR** (per-obs SR 0,1001, n=745, skew +0,013, kurt 5,73): PSR(0) = **0,9967**.
V[SR] đo từ 60 tổ hợp lân cận = 0,000623. **DSR: N=1 → 0,9967 · N=12 → 0,9439 · N=20 → 0,9234 ·
N=60 → 0,8702.** Pre-live riêng (n=670): PSR 0,9953, DSR(N=20) 0,9144.
**Số đề nghị dùng khi trích dẫn: DSR(N=20) = 0,9234** (giả định bảo thủ: cả họ ~20 config đã sweep
trước đều tính là phép thử). Trục duy nhất chưa hề được sweep là **bộ lọc |OR|** (cả 2 script cũ
hardcode `min_or=0.002`). KHÔNG mâu thuẫn với "DSR 0,10–0,22" của job `_052050`: số đó tính trên
CHỈ 74 phiên live — cùng Sharpe, n gấp 10 thì PSR nhảy 0,784 → 0,9967.

**Robustness**: 60 tổ hợp lân cận (5 exit × 4 min_OR × 3 stop) — **60/60 Sharpe full > 0 và
60/60 Sharpe OOS > 0**; config đang chạy ở **phân vị 58–77%** (median họ +1,27, max +2,09) ⇒ vùng ổn
định, không phải điểm may mắn cô lập. Trễ thực thi 1/2/3/5 phút → Sharpe 1,61/1,59/1,50/1,48 (không
phụ thuộc fill tức thì). **Break-even slip = 8 tick/chiều** (đang giả định 1). Bootstrap block-10
pre-live: mean p5 +3,43bps, Sharpe p5 +0,59, P(mean≤0) = 0,0038. Ngày đáo hạn (n=35) +3,41bps yếu hơn
nhưng không âm.
⚠️ Các dòng `exit=14:45` trong grid bị nhiễm bar ATC (2025-12-25 gap ATC vs 14:30 = −3,56%, nghi
roll/artifact vendor) — config đang chạy exit 14:30 nên KHÔNG bị ảnh hưởng. **KHÔNG dùng grid này để
đề xuất đổi tham số** (ngoài phạm vi job).

**Việc B — live 75 phiên vs kỳ vọng dựng từ CHỈ pre-live**: mean +9,03 vs +9,34bps, Sharpe +1,54 vs
+1,59, cum +6,66% ở **phân vị 50** (p5 −0,59% / p50 +6,43% / p95 +17,11%). Spearman(thứ tự phiên,
net) ρ=−0,079 p=0,497 ⇒ không có xu hướng xấu đi. 3 cửa sổ 25 phiên: +23,48 → +10,52 → −6,91bps,
nhưng theo tháng 09/2026 (+16,61bps) lại tốt hơn 07/2026 (+15,04) ⇒ không đơn điệu.
📌 **ĐÍNH CHÍNH**: `orb_reeval_20260925/FINDINGS.md:15` viết "Aug 2026 was a losing month (−2,94%)"
trong khối *tape_level*. −2,94% là **tổng đơn giản net của chính ORB** (compound −3,01%), **KHÔNG
phải tape**. Tape VN30F 08/2026 **TĂNG** +5,68% (1875,0 → 1981,5). corr(ORB, tape daily) = −0,009.

**Việc C — cơ chế cảnh báo sớm** (`DESIGN_early_warning.md` · `orb_drift_monitor.py`): 4 tầng,
**CHỈ GIÁM SÁT**, ALERT chỉ ghi bus `question`. Ràng buộc vật lý: SNR 0,1003/phiên ⇒ cần ~614 phiên
để phân biệt μ₀ với 0. CUSUM h chọn bằng **mô phỏng ARL trên residual thật** (kurt 5,76):
A_warn (μ→0) k=μ₀/2 h=18 ARL0 809/ARL1 215; B_alert (đảo dấu) k=0 h=22 ARL0 3.580/ARL1 184.
Dry-run 56 lần trên 75 phiên bình thường: **0 ALERT**, 10,7% WARN. **Vòng 1 KHÔNG đạt** (8/56 ALERT
giả do dùng χ² hai phía cho sd trong khi kurt 5,76) → đã thay bằng envelope bootstrap một phía.
Selfcheck mutation **22/22 PASS** dưới cả `python3` 3.10 và `$DNA_PYEXE` 3.12, và dưới
`env -u TZ`/`TZ=America/New_York`/`TZ=UTC`. **Chưa cài cron** — chờ Mike.

**Điểm yếu còn lại KHÔNG phải hiệu suất**: (a) lý do CHỌN tổ hợp này không được ghi lại ở bất kỳ
đâu — nó tối đa hoá cum return chứ không phải Sharpe (bản |OR|≥0,05–0,2% có Sharpe 1,66–1,83 cao
hơn); (b) toàn bộ 745 phiên nằm trong regime DT5G NEUTRAL hoặc gần như vậy, chưa hề test qua
BEAR/CRISIS; (c) hạ tầng phái sinh vẫn là hard blocker độc lập (Mike lo).

**Files**: `orb_core.py` · `viec_a_validate.py`+`viec_a_result.json` · `viec_a_robust.py`+`viec_a_robust_result.json` ·
`neighbourhood_grid.csv` · `deployed_trades_full.csv` · `viec_b_live.py`+`viec_b_result.json` ·
`calibrate_cusum{,2}.py`+`cusum_arl{,_extended}.json` · `make_baseline.py`+`orb_drift_baseline.json` ·
`normstat.py` · `orb_drift_monitor.py` · `orb_drift_monitor_selfcheck.py` · `drift_monitor_replay.csv` ·
`DESIGN_early_warning.md`.

⚠️ **GIỚI HẠN DỮ LIỆU — hàng rào cứng của vendor, không phải lựa chọn thu thập.** Đã thử trực tiếp
(`vnstock.api.quote.Quote('VN30F1M','VCI')`, 2026-09-25): mọi request 1m **trước 2023-09-11** trả
`RetryError/ValueError`; request `2023-08-01..2023-09-30` trả về bar đầu tiên đúng **2023-09-11 09:00**.
VN30F1M giao dịch từ **2017-08-10** ⇒ **~6 trong ~9 năm đời hợp đồng KHÔNG thể test ở độ phân giải
1 phút** với nguồn này. Đoạn không test được chứa đúng các giai đoạn căng nhất: sụt 2018, sụp COVID
2020, và bear 2022 (VNINDEX −33%). Vì vậy câu "validate trên toàn bộ lịch sử có dữ liệu" nghĩa là
**3,04 năm của một công cụ 9,1 năm**, và nó CỘNG DỒN với điểm yếu (b) ở trên (chưa test qua
BEAR/CRISIS) chứ không độc lập.

⚠️ **Rủi ro vận hành phát hiện cùng lượt (không thuộc phạm vi job, chưa sửa):** `orb_pt.py` gọi API
**đã bị ngừng hỗ trợ** `Vnstock().stock(...).quote.history(...)`. Hiện chỉ in cảnh báo migration,
chưa vỡ; sẽ vỡ khi vendor bỏ hẳn. Đường thay thế đã xác nhận chạy: `from vnstock.api.quote import
Quote; Quote(symbol=..., source='VCI').history(...)`. Cần Mike quyết định có sửa hay không —
paper program sẽ im lặng đứt khi API bị bỏ (tầng T0 của monitor bắt được qua check "độ tuổi sổ paper").

---

## ORB intraday VN30F — tape MỞ RỘNG về 2022-02-17 bằng FiinProX (phiên 2026-09-25, job `Taylor_20260925_111203`)

**PAPER-ONLY, không chạm tiền thật.** Mục này ĐÍNH CHÍNH phần "GIỚI HẠN DỮ LIỆU" của mục
`Taylor_20260925_103217` ngay trên: hàng rào 2023-09-11 là hàng rào **của vnstock**, không phải
của mọi vendor. FiinProX (qua FiinX MCP, `client.Fetch_Trading_Data(..., by="1m")`) **có** bar
1 phút VN30F1M từ **2022-02-17** — đo trực tiếp: 2022-02-16 rỗng, 2022-02-17 trả 257 bar; 2018 và
COVID-2020 rỗng cả với `VN30F1M` lẫn mã hợp đồng tháng (`VN30F1801`). Phủ **4,6/9,1 năm** đời hợp
đồng (trước: 3,04/9,1). **Vẫn không test được sụt 2018 và sập COVID 2020.**

**Lấy thêm 389 phiên** (2022-02-17→2023-09-08). Tape ghép **1.142 phiên / 1.129 trade**
2022-02-17→2026-09-25.

**Đối soát 2 vendor trên 76 phiên trùng** (điều kiện cần trước khi dùng): `c_first`, `entry`,
`max_high_post` khớp **76/76 tuyệt đối**; dấu vị thế khớp **75/75**; ở mức KẾT QUẢ chiến lược
mean +9,93bps (FiinX) vs +9,35bps (vnstock), Sharpe 1,54 vs 1,45 ⇒ nhiễu vendor **~0,6bps/phiên**.
Quirk duy nhất đã truy ra nguyên nhân: FiinX **thu gọn bar 14:30 về một giá** (`o=h=l=c`, cùng
volume) ⇒ mọi số dưới đây dùng **exit 14:29 cho CẢ HAI đoạn**. Độ lớn của chính quy ước đó, đo
trên đoạn vnstock (có đủ cả 2 cột): Sharpe 1,57 (14:29) vs 1,58 (14:30).

**Config ĐANG DEPLOY** (`orb_pt.py`: OR→09:30, sign(or_ret), exit cuối phiên, không stop, không
lọc |OR|, slip 1 tick/chiều + fee 0,6bps):

| Đoạn | n | WR | mean | Sharpe | cum | MaxDD | t |
|---|---|---|---|---|---|---|---|
| **MỚI** FiinX 2022-02→2023-09 | 384 | 48,4% | **+0,40bps** | **+0,05** | −2,14% | **−30,47%** | +0,06 |
| CŨ vnstock 2023-09→2026-09 | 745 | 52,6% | +9,13bps | +1,57 | +91,29% | −7,79% | +2,71 |
| **GỘP** | 1.129 | 51,2% | +6,16bps | **+0,89** | +87,19% | **−31,78%** | +1,88 |

Theo năm: 2022 +21,9% · **2023 −14,2% (Sharpe −0,95)** · 2024 +11,1% · 2025 +28,5% · 2026 +25,4%.
Tách 2023: 01→09 (FiinX) −12,99bps/phiên, Sharpe −2,10, cum −19,7%; 09→12 (vnstock) +9,35bps.
**Drawdown −30,47% kéo dài 206 phiên (2022-10-27→2023-09-06) — kết thúc đúng 3 phiên TRƯỚC khi
cửa sổ dữ liệu cũ bắt đầu.**

**PSR/DSR trên mẫu ghép**: PSR(SR\*=0) **0,9679** (trước 0,9967) · **DSR(N=20) 0,4914** (trước
**0,9234**). Dưới ngưỡng fleet 0,95 rất xa.

⚠️ **Đọc số cho đúng.** Khác biệt giữa hai đoạn **KHÔNG có ý nghĩa thống kê**: Welch t=−1,11
p=0,266; Mann-Whitney p=0,152. Để phát hiện delta 8,7bps với sd 110bps cần **~2.500 quan sát mỗi
nhóm** (đang có 384 vs 745). Vì vậy **KHÔNG kết luận "regime đã đổi"**; kết luận đúng là ước lượng
mean hợp nhất thấp hơn nhiều so với 9,13bps và khoảng tin cậy rộng hơn nhiều. Con số "4/4 năm
dương, Sharpe 1,59, MaxDD −7,8%" vẫn đúng cho cửa sổ 745 phiên — nhưng cửa sổ đó là **biên giới dữ
liệu của một vendor**, không phải lựa chọn nào cả.

**Giới hạn của chính mục này**: chỉ lưu được **per-day record**, không lưu bar 1m thô — kênh duy
nhất là MCP sandbox (không có SDK FiinQuant cài local; sandbox chặn `os`/file-IO nên dữ liệu chỉ
về qua stdout, 389×257 bar không khả thi). Hệ quả: **không re-test được biến thể đổi exit time hay
stop ở độ phân giải trong ngày** trên đoạn mới; cột `minlow29/maxhigh29` chỉ đủ cho stop kiểu
"chạm là thoát" đúng như `orb_core.sim`.

**Files**: `mike/agents/Taylor/research/orb_fiinx_vn30f1m_20260925/` — `README.md` ·
`fiinx_daily_gap.csv` (389 dòng) · `fiinx_daily_overlap.csv` · `fiinx_daily_2023Q4.csv` ·
`xcheck.py` · `xcheck2.py` · `extend.py` · `analyse.py` ·
`orb_trades_extended_20220217_20260925.csv` (1.129 trade). Commit `mike 220c70bd`.

**Đã xử lý trong cùng job** (2 điểm treo của mục trên): rủi ro API vnstock deprecated → ĐÃ SỬA
(`orb_pt.py` dùng `Quote`, output byte-identical, commit WC `abe09928`); monitor cảnh báo sớm →
ĐÃ CÀI CRON 15:50 ICT T2-T6, escalate TẮT (commit `mike 0e52bcff`), script chuyển canonical sang
`mike/bin/orb_drift_monitor.py` + `mike/data/orb_drift_baseline.json`.

## 2026-09-27 — ⭐ RE-PIN R3 — SỬA CHUỖI RETURN custom30V (BỎ TĂNG TRƯỞNG SỐ CP) — job `Taylor_20260927_022253` ⚠️ **CHỜ USER SIGN-OFF, CHƯA MERGE MASTER**

**SỐ MỚI: CAGR 24,38% / Sharpe 1,69 / MaxDD −18,8% / Calmar 1,30 / Final NAV 757,61B / IS 19,26% / OOS 29,24%.**
Thay cho **28,86% / 1,90 / −17,8% / 1,62 / 1.178,01B / IS 27,09% / OOS 30,48%** (pin 2026-08-03, section
"2026-08-03 — ⭐ RE-PIN R3 THEO ĐÚNG MẶC ĐỊNH PRODUCTION `LAG_ADV_BASIS=price`" — giữ làm **lịch sử,
SUPERSEDED**, KHÔNG xoá).

⚠️ **ĐÂY LÀ SỬA LỖI ĐO, KHÔNG PHẢI ĐỔI MÔ HÌNH.** Không có tham số nào được tune, không có luật
vào/ra nào đổi, chân WEIGHT và MEMBERSHIP byte-identical. Toàn bộ −4,48pp là **return GIẢ bị gỡ ra**.

### Lỗi
`custom_basket.py` (dòng ~220 `build()` và ~1125 `build_pit()`, code trước bản sửa) chain return trên
`mcap = adjusted Close × OShares`. `OShares` là đại lượng point-in-time theo **QUÝ**, ffill từ
`ticker_financial` ⇒ mỗi bước nhảy số CP (bonus issue, cổ tức CP, phát hành riêng lẻ) đi vào TỬ SỐ mà
MẪU SỐ không thấy ⇒ **một ngày return giả**. Giả, và cụ thể là **ĐẾM HAI LẦN**: `Close` đã được điều
chỉnh hồi tố cho đúng sự kiện đó, nên hiệu ứng phía giá đã bị net ra và hiệu ứng phía số CP KHÔNG được
cộng thêm lên. Người nắm giữ thật nhận +k% CP **VÀ** ăn −k% mark giá ngày chốt ⇒ net ~0 — đúng bằng
những gì chuỗi adjusted-Close diễn tả.
Finding gốc: `custom30v-index-return-cong-tang-truong-so-CP` (bus 2026-09-26T17:29:47Z),
**quant-skeptic CONFIRMED high** 17:37:19Z, `killer_objection` NULL.

### Bản sửa
Chân RETURN chuyển sang chuỗi `Close` THUẦN (không số CP). Cột export `mcap` **KHÔNG bị sửa** — vẫn là
`Close × OShares`, vẫn là cột level/audit và vẫn là nguồn của mask `valid` (tên không có dòng OShares
vẫn bị loại y như trước). Chân WEIGHT (`mcapw` = `COALESCE(Price,Close) × OShares`) và SELECTION
byte-for-byte không đụng. Knob rollback một từ: `BASKET_RETURN_OSHARES=legacy`.

**ĐƯỜNG TIỀN LIVE KHÔNG ĐỔI MỘT BYTE** (kiểm kê BƯỚC 0, finding `custom30v-park-live-inventory`
2026-09-27T02:26:54Z): `custom30_history.py:30` gọi `cb.build_pit()` nhưng chỉ dùng `memdf`
(membership) + `bx["mcapw"]` (chân weight) để sinh `data/custom30v_8l_publish.csv` →
`tav2_bq.custom30v_8l` → `compute_park_trim.py`. Biến `lvl` (chuỗi level/return) được GÁN ở dòng 30
nhưng **không dùng ở bất kỳ dòng nào sau đó**. `compute_park_trim` / `compute_jit_unpark` /
`park_holdings` / `send_plan_report` KHÔNG import `custom_basket`.

### Ba chân, cùng snapshot đóng cứng — chuỗi bằng chứng
Lệnh pin R3 NGUYÊN VĂN (`research/c30v_retleg_repin_20260927/run_leg.sh` + `run_wt.sh`), snapshot
`data/bq_cache_asof20260729_postrestate`, `BQ_CACHE_THREADS=1`, `$DNA_PYEXE`, `AUDIT_END=2026-06-19`.

| Leg | custom_basket | `BASKET_RETURN_OSHARES` | CAGR | Sharpe | MaxDD | Calmar | Final NAV | IS 14-19 | OOS 20+ | self-check | CSV md5 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `c30vctl` control | CANONICAL (tiền-sửa) | (bỏ qua) | 28,86% | 1,90 | −17,8% | 1,62 | 1.178,01B | 27,09% | 30,48% | 0 VND BAL+LAG | `7de1daf4874bb062d87e16897a1db277` |
| `c30vleg` inertness | đã sửa | `legacy` | 28,86% | 1,90 | −17,8% | 1,62 | 1.178,01B | 27,09% | 30,48% | 0 VND BAL+LAG | `7de1daf4874bb062d87e16897a1db277` |
| **`c30vnew` PIN MỚI** | đã sửa | (mặc định `flat`) | **24,38%** | **1,69** | **−18,8%** | **1,30** | **757,61B** | **19,26%** | **29,24%** | 0 VND BAL+LAG | `3f836927c0df82915c4cfb973d8f4af3` |
| Δ (mới − control) | | | **−4,48pp** | −0,21 | −1,0pp | −0,32 | −420,40B | **−7,83pp** | **−1,24pp** | | 29.746 dòng khác |

**Neo control về artifact pin 08-03.** `diff c30vctl.csv` vs artifact pin
`..._exp_repin0803_price_univpit.csv` (md5 `7d053e6201c9d107685ff4d1dd9d2d2a`) = **ĐÚNG 2 dòng**, và
đó là **1 dòng META `custom_basket_recipe`** — dòng provenance mà bản sửa CỐ Ý viết lại (§29: dòng META
phải nói đúng thứ code vừa làm). **Mọi dòng ledger, mọi con số: byte-identical.** Vì thế md5 của
`c30vctl` (`7de1daf4`) khác md5 pin (`7d053e62`) đúng bởi 1 dòng văn bản, không bởi một phép tính nào.

**`c30vleg` == `c30vctl` BYTE-IDENTICAL (diff 0 dòng)** ⇒ code mới **hoàn toàn trơ** dưới knob rollback,
xuyên qua CẢ engine, không chỉ ở tầng rổ. Knob `BASKET_RETURN_OSHARES=legacy` là đường lùi THẬT.

⚠️ **Bẫy kỹ thuật phải biết nếu tái lập:** `pt_v23_audit_2014.py:42` làm
`sys.path.insert(0, WORKDIR)` với WORKDIR **hardcode** `/home/trido/thanhdt/WorkingClaude`. Chạy
`$DNA_PYEXE <worktree>/pt_v23_audit_2014.py` vì thế vẫn import `custom_basket` **CANONICAL** — một
no-op IM LẶNG. Hai leg dùng module đã sửa phải đi qua wrapper `run_wt_leg.py` (nạp module vào
`sys.modules` trước khi engine chạy); wrapper in ra `custom_basket = <path> retchain_legacy=<bool>` mỗi
lần chạy để không bao giờ phải suy đoán. Leg `c30vleg` chính là chứng minh wrapper không tự thêm delta.

### Đọc số: vì sao IS rớt gấp 6 lần OOS
IS 2014-2019 −7,83pp vs OOS 2020+ −1,24pp. Không nghịch lý: giai đoạn 2014-2019 ngân hàng VN phát hành
CP thưởng/cổ tức CP dày hơn nhiều, nên mật độ "bước OShares" — tức mật độ return giả — cao hơn hẳn.
Per-year: 2014 49,14→45,66 · 2015 27,48→18,59 · 2016 14,22→10,79 · 2017 33,73→24,26 ·
2018 27,19→12,36 · 2019 13,81→6,85 · 2020 27,67→24,64 · 2021 108,08→**115,75** · 2022 −7,96→−8,82 ·
2023 22,56→19,93 · 2024 25,15→25,31 · 2025 48,10→40,70 · 2026 −1,22→−0,75.
(2021 và 2024 TĂNG nhẹ — chuỗi return đổi làm đổi cả thời điểm/kích cỡ lệnh park, nên tác động không
đơn điệu theo năm; chỉ tổng thể mới đơn hướng.)

### Selfcheck
- **`basket_return_leg_oshares_selfcheck.py` (MỚI) — PASS 5/5**, 3 TZ (`TZ` unset / `UTC` /
  `America/New_York`) cùng kết quả:
  R1 `max|ret_engine − ret_flat| = 3,322e-16` trên 414 phiên (số CP đã ra khỏi chân return hoàn toàn);
  R1b cùng phép so trên `legacy` lệch `5,168e-02` ⇒ R1 không phải hằng đúng.
  R2 md5 bảng weight publish `a953d4bb06f7e429bd55837aebcdaefc` **giống hệt** mới / legacy / tiền-sửa
  (240 dòng ticker×rebal) ⇒ đường tiền live bất biến.
  R3 28/414 phiên lệch, `max|Δret| = 5,1677pp/phiên`, **28/28 phiên lệch trùng ĐÚNG ngày có bước
  OShares** (khu trú, không trải đều); tổng kỳ legacy ×1,57227 vs mới ×1,32456.
  R4 membership 0 tên đổi / 8 mốc rebal; `mcap/mcapw == Close/Price` `max|Δ| = 1,110e-16` (n=22.817);
  `mcap == Close×OShares` `max|Δ| = 0`.
  R5 `legacy` == tiền-sửa `max|Δlevel| = 0` trên 415 phiên.
- **`basket_price_basis_selfcheck.py` (CẬP NHẬT) — PASS toàn bộ.** T4 (`mcap/mcapw == Close/Price`)
  được sửa **KỲ VỌNG, không sửa số**: bất biến đó vẫn đúng nhưng từ nay **không còn là bằng chứng về
  chân return** (chân return đã rời `mcap`) — đúng lỗi §28 "đừng suy trạng thái của A từ kênh B đã
  thôi điều khiển A". Thêm **T4c** kiểm TRỰC TIẾP trên chuỗi return: `max|Δret|` flat vs legacy =
  9,5347pp/phiên trên 753 phiên (0 = knob chết hoặc số CP đã quay lại chân return).
  T1 (control leg) vẫn trùng `ebeacad^` BIT-FOR-BIT sau khi control revert **CẢ HAI** biến
  (`BASKET_PRICE_BASIS=legacy` + `BASKET_RETURN_OSHARES=legacy`) — thiếu biến thứ hai thì T1 fail vì
  control thiếu chân, KHÔNG phải vì code sai.
  ⚠️ Bản T4c đầu tiên **FAIL giả**: nó set env rồi gọi `run()`, mà `run()` luôn GHI ĐÈ env bằng
  `mod._SC_RETCHAIN` ngay trước `build_pit()` ⇒ `d_ret = 0`. Đã sửa thành lật `post._SC_RETCHAIN`.
  Ghi lại vì đây đúng là lớp lỗi §28 (so kênh HÀNH ĐỘNG thay vì giá trị thật sự có hiệu lực) và nó
  xảy ra ngay trong chính selfcheck viết để chống lớp lỗi đó.

### KIỂM KÊ SỐ PIN ĐI QUA `custom_basket.build/build_pit`
**Nguyên tắc phân loại** (không ước lượng gì — §8): (a) **MỨC TUYỆT ĐỐI** (CAGR/Sharpe/DD/NAV của một
config có parking) → **STALE**, phải chạy lại mới dùng được; (b) **DELTA A/B CONTEMPORANEOUS** (hai
leg cùng chạy, cùng mang lỗi) → **phần lớn GIỮ ĐƯỢC** vì lỗi có ở cả hai chân, nhưng **không được coi
là đã verify** cho tới khi chạy lại — bug làm đổi thời điểm/kích cỡ lệnh park nên delta có thể xê dịch.

| Số | Cũ | Mới | Trạng thái / nguồn |
|---|---|---|---|
| **R3 pin chính thức** | 28,86 / 1,90 / −17,8 / 1,62 / 1.178,01B | **24,38 / 1,69 / −18,8 / 1,30 / 757,61B** | ✅ **ĐÃ CHẠY LẠI** (section này) |
| R3 IS / OOS | 27,09% / 30,48% | **19,26% / 29,24%** | ✅ đã chạy lại; recompute độc lập `extract_peryear.py` trùng khớp cả 2 chân |
| **+7,4pp parking NEUTRAL** (`kb/KNOWLEDGE.md:26`, `context_pack.md:160`) | +7,4pp Full | **+2,01pp** (đã đo 2026-09-27 (bis) §5) | ✅ **ĐÃ CHẠY LẠI** — trước đó: ⚠️ STALE — là delta CAGR toàn hệ có/không parking ở một pin CŨ HƠN nữa; chưa chạy lại ở pin nào từ 07-2026. **Đã bị nghi vấn độc lập từ trước**: A1 (2026-08-22) kết luận "+7,4pp KHÔNG còn đứng trong bucket hiện tại (6,8% = HIGH)". **KHÔNG ước lượng lại.** |
| **Bootstrap 5th-pct** (`kb/KNOWLEDGE.md:22`, `context_pack.md:159`) | CAGR 18,6% / DD −28,6% | **15,6% / −30,4%** (2026-09-27 (bis) §3) | ✅ **ĐÃ CHẠY LẠI** — trước đó: ⚠️ STALE, và đã stale TRƯỚC bug này: nguồn `bootstrap_nav.py` chạy 2026-06-29 trên pin CAGR act 27,8% (registry:735); chính registry:2787 đã ghi bản chạy lại 07-11 cho **20,1% / −26,1%**. KB vẫn giữ số 06-29. Cần chạy lại `bootstrap_nav.py` trên NAV mới — **KHÔNG ước lượng.** |
| **DSR / PBO annex** | DSR 1,0000 · PBO 0,209 · ann-SR 1,829 | **DSR 1,0000 · PBO 0,3993 · ann-SR 1,622** (2026-09-27 (bis) §4) | ✅ **ĐÃ CHẠY LẠI** (PBO tăng do HỌ TRIAL nở 80→477, không do bug). Trước đó: ⚠️ STALE. `dsr_pbo_annex.py` cần họ ~80-200 CSV config; chạy lại là một job riêng. Lưu ý DSR/PBO đo **độ lệch do lựa chọn config**, không đo mức CAGR ⇒ ít nhạy với bug này hơn mức tuyệt đối, nhưng vẫn phải chạy lại trước khi trích dẫn. **KHÔNG ước lượng.** |
| R1 / R2 (bull-park @20B/@50B) | 29,01 / 28,01 | — | ⚠️ **STALE** (nghiên cứu, không deploy). Chạy lại nếu bull-park được xét lại. |
| ~38 section registry khác có `custompitg`/`custom30V` | — | — | Theo nguyên tắc (a)/(b) ở trên: **mọi MỨC TUYỆT ĐỐI = STALE**; các **VERDICT NO-GO** dựa trên delta A/B contemporaneous (FSCORE enhancer, accrual gate ×2, beta-cap, Q-sleeve, delta-momentum tilt, T1 accruals floor, CCS Phase 2, sàn thanh khoản LAG…) **không đảo dấu** — tất cả đều NO-GO với biên rộng và lỗi có ở cả hai chân. Không section nào cần đảo kết luận; tất cả cần đổi MỨC NỀN nếu trích số tuyệt đối. |

**Hệ quả phải nói thẳng:** V2.4 R3 **không còn là hệ ~29% CAGR** — nó là hệ **~24,4%** trên cùng dữ
liệu, cùng luật. Quy đổi thực tế (CLAUDE.md §Backtest: CAGR thật ≈ backtest − 1,5%) ⇒ kỳ vọng
**~22,9%**. Không có vị thế live nào phải đổi vì điều này (đường tiền không đụng, xem BƯỚC 0), nhưng
mọi kỳ vọng lợi nhuận trao đổi với user/nhà đầu tư dựa trên 28,86% là **đã nói quá ~4,5pp/năm**.

**Artifact:** `mike/agents/Taylor/research/c30v_retleg_repin_20260927/` (run scripts + 3 log) ·
CSV `data/v23_golive_audit_2014_now_matpostbull_shrink0_edge_etfliqcustompitg_wtnamecap_advprice_exp_{c30vctl,c30vleg,c30vnew}_univpit.csv`
· worktree `/home/trido/thanhdt/wt-c30v-retfix`, branch `fix/custom30v-return-leg-oshares`.

## 2026-09-27 (bis) — HẬU KIỂM SAU MERGE `a808a613` (re-pin R3 custom30V) — job `Taylor_20260927_043541`

Merge `a808a613` đã vào **main** (user sign-off 11:33 ICT). Section này là phần HẬU KIỂM mà commit
gốc `1b89881b` để lại ở trạng thái STALE: bootstrap, DSR/PBO, và đóng góp parking NEUTRAL. Mọi số
dưới đây **đo trên main canonical**, không trên worktree.

### 1. Selfcheck trên main — PASS, trùng bản trước merge
`basket_return_leg_oshares_selfcheck.py` với `BASKET_RETLEG_PREREF=d04251f0` (commit main ngay
TRƯỚC merge; đã kiểm `git show d04251f0:./custom_basket.py` KHÔNG chứa `BASKET_RETURN_OSHARES` ⇒
đúng là bản tiền-sửa): **PASS 5/5 × 3 TZ** (`TZ` unset / `UTC` / `America/New_York`), 3 log khớp
BIT-FOR-BIT ở khối kết quả (md5 các dòng `[ok]` = `7aba6181591c`). Số y nguyên bản pre-merge:
R1 `3.322e-16`/414 phiên · R1b legacy lệch `5.168e-02` · R2 md5 weight `a953d4bb…` giống cả 3 biến
thể · R3 28/414 phiên lệch, 28/28 trùng ngày bước OShares · R4 0 tên đổi/8 rebal · R5 `Δlevel = 0`.
`basket_price_basis_selfcheck.py`: **PASS toàn bộ × 3 TZ**, gồm T4c (`max|Δret|` flat vs legacy
9.5347pp/phiên trên 753 phiên).
Log: `mike/agents/Taylor/research/c30v_hau_kiem_20260927/sc_{retleg,pricebasis}_main_TZ_*.log`.

### 2. Tái lập pin R3 trên main — **BYTE-IDENTICAL**
Lệnh: `research/c30v_hau_kiem_20260927/run_main.sh c30vmain` (env pin nguyên văn từ
`c30v_retleg_repin_20260927/run_leg.sh`, chỉ đổi cây sang CANONICAL — sau merge thì `WORKDIR`
hardcode của `pt_v23_audit_2014.py:42` trỏ đúng vào bản ĐÃ SỬA nên **không cần wrapper**; EXP_TAG
đổi sang `c30vmain` theo §8, và `EXP_TAG` không xuất hiện trong nội dung CSV nên md5 so được trực tiếp).

**Final NAV 757,61B · CAGR 24,38% · Sharpe 1,69 · MaxDD −18,8% · Calmar 1,30 · self-check
BAL+LAG = 0 VND · md5 `3f836927c0df82915c4cfb973d8f4af3` · `diff` vs `c30vnew` = 0 dòng.**
⇒ pin mới tái lập được trên main, không phụ thuộc worktree/wrapper.

### 3. Bootstrap (`bootstrap_nav.py`, circular block L=21, B=4000, seed=12345) — **XẤU ĐI THẬT**

A/B contemporaneous, **cùng lệnh, cùng snapshot**, chỉ khác chân return:

| | CAGR act | CAGR 5th | CAGR 95th | Sharpe 5th | MaxDD act | **MaxDD 5th** | P(DD<−30%) | P(DD<−40%) | P(SR<1,0) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `c30vctl` (chân return CŨ) | 29,2% | 19,4% | 39,7% | 1,28 | −17,8% | **−28,1%** | 2,8% | 0,2% | 0,9% |
| **`c30vmain` (PIN MỚI)** | **24,7%** | **15,6%** | **34,7%** | **1,07** | **−18,8%** | **−30,4%** | **5,3%** | **0,4%** | **3,3%** |
| Δ | −4,5pp | **−3,8pp** | −5,0pp | −0,21 | −1,0pp | **−2,3pp** | +2,5pp | +0,2pp | +2,4pp |

(`CAGR act` của `bootstrap_nav.py` = quy ước 252 phiên/năm nên lệch nhẹ so với CAGR theo LỊCH của
engine — 24,7% vs 24,38%; so sánh trong bảng là cùng quy ước nên hợp lệ.)

**Số KB phải thay:** `kb/KNOWLEDGE.md:22` + `canonical.md:41` ghi **CAGR 18,6% / DD −28,6%** — số đó
từ bản chạy 2026-06-29 trên một pin khác hẳn, **SUPERSEDED**. Số hiện hành: **CAGR 5th 15,6% / MaxDD
5th −30,4%**. **Anchor DD phải nâng từ ~−29% lên ~−30,5%.** Cross-check stationary bootstrap (Politis–
Romano, mean L=21) trong annex: 15,5% / −30,1% ⇒ không phải giả tạo của một kiểu block.
Log: `bootstrap_c30vmain.log`, `bootstrap_c30vctl.log`.

### 4. DSR / PBO (`dsr_pbo_annex.py`) — DSR VẪN QUA CỔNG; **PBO TĂNG, nhưng KHÔNG do bug này**

| | 2026-07-11 (pin log cũ) | 2026-09-27 trên pin MỚI | Đọc |
|---|---|---|---|
| Họ trial (N CSV qua bộ lọc ≥2500 phiên) | **80** / 80 candidate | **477** / 577 candidate | ⚠️ họ **KHÔNG đóng băng** |
| ann-SR R3 (quy ước annex) | 1,829 | **1,622** | theo pin mới |
| DSR @ N_csv / 120 / 200 | 1,0000 / 1,0000 / 1,0000 | **1,0000 / 1,0000 / 1,0000** | ✅ **≥0,95, KHÔNG red flag** |
| **PBO (CSCV)** | **0,2088** | **0,3993** | ⚠️ tăng +19pp, **vẫn <0,5** |

**Phân tách nguyên nhân PBO — đo, không đoán.** Chạy annex HAI lần trên **cùng** họ 477 CSV, chỉ đổi
ledger R3: PBO = **0,3993 ở CẢ HAI** (log `dsr_pbo_asis_oldR3.log` vs `dsr_pbo_newR3.log`). PBO của
CSCV tính trên MA TRẬN HỌ, không dùng R3 làm đầu vào ⇒ **bug chuỗi return KHÔNG làm PBO tăng**.
Toàn bộ +19pp đến từ việc họ config nở **80 → 477** kể từ 07-2026: `family_paths()` là một `glob`
động `data/v23_golive_audit_2014_now_*.csv`, nên **mỗi backtest R&D mới tự động nhập họ** và PBO
trôi lên theo thời gian. Đây là một **phát hiện riêng, không phải hệ quả của re-pin**:

> ⚠️ **`dsr_pbo_annex.py` KHÔNG tái lập được số đã pin** vì (a) họ trial là glob động, (b) `R3_CSV`
> từng là một hằng hardcode trỏ `..._wtnamecap.csv` — file đó CŨNG đã bị ghi lại 2026-07-14 (nên
> ann-SR của "cùng" pin cũ đã trôi 1,829 → 1,771 mà không ai đổi dòng nào). Bản này thêm env
> `DSR_R3_CSV` để gọi tên ledger tường minh. **Muốn PBO so sánh được theo thời gian thì phải PIN DANH
> SÁCH FILE** (một `family_manifest`), không dùng glob — CHƯA LÀM, đề xuất để user/Mike quyết.

Kết luận cổng §18: **DSR 1,0000 ≥ 0,95 và PBO 0,3993 < 0,5 ⇒ KHÔNG có red flag**, không phải vì
"đọc nhẹ đi" mà vì hai chỉ số đo độ lệch do LỰA CHỌN CONFIG, và bug này ở trong *mọi* config của họ.
Nhưng PBO 0,40 ở ngưỡng đáng theo dõi: còn 0,10 là tới mốc "ưu tiên config robust-trung vị".

### 5. Đóng góp parking NEUTRAL — **+7,4pp → +2,01pp**, và parking giờ LÀM XẤU mọi chỉ tiêu rủi ro

**Lệnh gốc của "+7,4pp" KHÔNG tồn tại trong registry** (grep `7,4pp`/`7.4pp` chỉ ra 3 chỗ TRÍCH DẪN
lại — :4838, :5801, :7109 — không chỗ nào có lệnh hay CSV). Vì vậy đây **KHÔNG phải tái lập phương
pháp cũ**; đây là một phép đo MỚI, phương pháp khai báo tường minh: cùng lệnh pin, đổi ĐÚNG MỘT biến
`PARK_STATES=3:0.7 → 3:0.0` (parking 0% tiền nhàn rỗi; đối chuẩn = tiền 0%/năm, đúng quy ước A1 08-22).

| Leg | PARK_STATES | CAGR | Sharpe | MaxDD | Calmar | Final NAV | self-check |
|---|---|---:|---:|---:|---:|---:|---|
| `c30vnopark2` KHÔNG park | `3:0.0` | 22,37% | **1,95** | **−16,1%** | **1,39** | 618,35B | 0 VND |
| `c30vmain` pin MỚI | `3:0.7` | **24,38%** | 1,69 | −18,8% | 1,30 | 757,61B | 0 VND |
| `c30vctl` pin CŨ (chân return lỗi) | `3:0.7` | 28,86% | 1,90 | −17,8% | 1,62 | 1.178,01B | 0 VND |

- **Đóng góp parking ở pin MỚI = +2,01pp CAGR** (24,38 − 22,37).
- Đóng góp parking ở pin CŨ (thế giới có bug) = +6,49pp (28,86 − 22,37) — **gần khớp "+7,4pp" của KB**
  và giải thích số đó đến từ đâu: **~2/3 của nó là return giả từ tăng trưởng số CP.**
- **Chiều rủi ro ĐẢO DẤU và phải nói thẳng:** parking làm Sharpe **1,95 → 1,69**, MaxDD **−16,1% →
  −18,8%**, Calmar **1,39 → 1,30**. Ở pin mới, parking **mua thêm ~2pp CAGR bằng cách làm xấu mọi
  chỉ tiêu rủi ro-điều chỉnh**. Câu KB "NEUTRAL parking = phần tin cậy nhất" **KHÔNG còn đứng** trên
  cơ sở risk-adjusted — đó là một **quyết định của user**, không phải việc Taylor tự đảo.

**Kiểm chứng phép đo (để delta không lẫn biến khác):** chạy thêm `c30vnoparkleg` = park 0% **+**
`BASKET_RETURN_OSHARES=legacy`. Mọi dòng NGOÀI khối `CUSTOM_BASKET` (tức toàn bộ sổ cái, NAV, TX,
METRIC) **diff = 0 dòng**; chỉ 2.906 dòng level rổ export khác (rổ vẫn được TÍNH và ghi ra, chỉ không
được DÙNG khi park=0). ⇒ ở park=0 chân return của rổ không ảnh hưởng kết quả, nên `c30vnopark2` là
đối chuẩn ĐÚNG cho cả hai pin.

⚠️ **NO-OP IM LẶNG BẮT ĐƯỢC TRONG CHÍNH JOB NÀY (§29).** Lần chạy no-park đầu (`c30vnopark`) ra số
**y hệt** `c30vmain` (757,61B / 24,38%, md5 nội dung giống): `run_leg.sh`/`run_main.sh` đặt
`PARK_STATES="3:0.7"` trong khối pin **SAU** `env "$@"`, nên override của caller bị ghi đè — `env` lấy
assignment cuối. Chỉ phát hiện được vì log in ra `parking policy (cash_etf_states) {3: 0.7}`. Đã tách
`run_main2.sh` cho `"$@"` đứng CUỐI (và ghi lý do vào chính file đó). **Bài học chung: script pin nào
hardcode biến trong khối `env` thì mọi `--override` của caller là no-op im lặng — luôn đọc dòng log
echo lại giá trị thật, đừng tin là mình đã set được.**

### 6. Bảng SUPERSEDED — số cũ → số mới (cập nhật bảng kiểm kê ở section 2026-09-27 phía trên)

| Số | Cũ (SUPERSEDED) | **Mới 2026-09-27** | Trạng thái |
|---|---|---|---|
| R3 pin | 28,86 / 1,90 / −17,8 / 1,62 / 1.178,01B | **24,38 / 1,69 / −18,8 / 1,30 / 757,61B** | ✅ tái lập trên main, md5 `3f836927` |
| Bootstrap 5th-pct | CAGR 18,6% · DD −28,6% (anchor ~−29%) | **CAGR 15,6% · DD −30,4% (anchor ~−30,5%)** | ✅ đã chạy lại |
| DSR | 1,0000 (N=80/120/200) | **1,0000** (N=477/120/200) | ✅ vẫn qua cổng |
| PBO | 0,2088 (họ 80) | **0,3993** (họ 477) | ✅ <0,5; tăng do HỌ NỞ, không do bug |
| ann-SR annex | 1,829 | **1,622** | ✅ |
| +7,4pp parking NEUTRAL | +7,4pp Full | **+2,01pp CAGR; Sharpe −0,26 / DD +2,7pp / Calmar −0,09** | ✅ đo mới (lệnh gốc không tồn tại) |
| Park-fraction sweep 70/80/85% (`KNOWLEDGE.md:32-33`) | 28,86 / 29,85 / 30,51 | — | ⚠️ **STALE** — cả 3 đo ở chân return lỗi; chạy lại là 3 backtest, CHƯA LÀM |
| R1/R2 bull-park @20B/@50B | 29,01 / 28,01 | — | ⚠️ **STALE** (nghiên cứu, không deploy) |

**Artifact:** `mike/agents/Taylor/research/c30v_hau_kiem_20260927/` (run scripts + 12 log) · CSV
`data/..._exp_{c30vmain,c30vnopark2,c30vnoparkleg}_univpit.csv` · thay đổi code duy nhất của hậu kiểm:
`dsr_pbo_annex.py` thêm env `DSR_R3_CSV` (không đổi phép tính nào).

### 7. ⚠️ QUÉT LẠI PARK-FRACTION 70/80/85% — **XẾP HẠNG CALMAR ĐẢO NGƯỢC HOÀN TOÀN** (knob LIVE)

`trading_rules.json` v2.3 đặt `neutral_parking.default_park_of_idle_pct = **0.8**` (user chốt
2026-08-04). Căn cứ của quyết định đó, theo `kb/KNOWLEDGE.md:32-33`: **80% thắng Calmar cả dải**
(1,63 vs 70%=1,62 vs 85%=1,62) — một biên **0,01 Calmar**, đo trên chân return LỖI. Chạy lại cả dải
trên main, cùng lệnh pin, đổi đúng 1 biến `PARK_STATES`, self-check 0 VND mọi chân:

| park% | CAGR | Sharpe | MaxDD | **Calmar** | Final NAV | Calmar CŨ (chân lỗi) |
|---:|---:|---:|---:|---:|---:|---:|
| 0% | 22,37% | **1,95** | **−16,1%** | **1,39** | 618,35B | — |
| 70% | 24,38% | 1,69 | −18,8% | 1,30 | 757,61B | 1,62 |
| **80% ← LIVE** | **24,66%** | 1,64 | −19,8% | **1,24** | 779,35B | **1,63 (đỉnh cũ)** |
| 85% | 24,57% | 1,60 | −20,5% | 1,20 | 772,28B | 1,62 |

**Calmar giờ ĐƠN ĐIỆU GIẢM theo park% (1,39 → 1,30 → 1,24 → 1,20).** Sharpe cũng đơn điệu giảm, MaxDD
đơn điệu xấu đi. CAGR vẫn đạt đỉnh ở 80% (24,66%) nhưng chỉ hơn 70% **+0,28pp** trong khi DD xấu thêm
**1,0pp** ⇒ **cái "đỉnh Calmar ở 80%" mà quyết định 08-04 dựa vào KHÔNG CÒN TỒN TẠI**; ở chuỗi return
đúng, mọi mức parking đều làm xấu Calmar so với không park.

⛔ **KHÔNG TỰ ĐỔI GÌ.** `trading_rules.json` giữ 0.8. Đây là **câu hỏi cho user**: knob này ảnh hưởng
tiền thật, và Taylor không đảo một quyết định user đã chốt chỉ vì số nền đổi. Ba lựa chọn, không kèm
khuyến nghị ép:
(a) **giữ 80%** — chấp nhận parking là công cụ tăng CAGR tuyệt đối, không phải tăng risk-adjusted;
(b) **hạ về 70%** — mất 0,28pp CAGR, lấy lại 1,0pp DD + 0,05 Calmar + 0,05 Sharpe;
(c) **xét lại parking từ gốc** (kể cả về 0%) — 0% cho Sharpe 1,95 / DD −16,1% / Calmar 1,39 tốt nhất
cả dải, đổi bằng −2,01pp CAGR. Lưu ý (c) là thay đổi ARCHITECTURE (custom30V parking là một trong 4
thành phần định nghĩa V2.4), nên cần quant-skeptic + sign-off, không phải một lần đổi config.

⚠️ Caveat phải nói kèm: cả 4 chân trên **cùng một vintage dữ liệu** (`bq_cache_asof20260729_postrestate`)
và cùng một tham số fill chưa neo (trần 20% ADV/phiên) — xem `kb/projects/lag-adv-filter-tracking.md`.
Biên 0,05-0,19 Calmar giữa các mức KHÔNG có khoảng tin cậy; đây là 4 điểm, không phải một thống kê.

---

## 2026-09-27 — chân WEIGHT custom30V: `OShares` bước tại EX-DATE (không phải ngày công bố quý) — job `Taylor_20260927_043542` (vòng 1) + `Taylor_20260927_052432` (vòng 2, sau quant-skeptic) ⚠️ **CHỜ USER SIGN-OFF, CHƯA MERGE**

**Kết quả: CAGR 24,38% → 24,42% (+0,04pp) / Sharpe 1,69 (không đổi) / MaxDD −18,8% (không đổi) /
Calmar 1,30 (không đổi) / Final NAV 757,61B → 761,11B / IS 19,26→19,31 / OOS 29,24→29,29.
`self-check 0 VND` BAL+LAG cả hai chân.** Đây là bản sửa ĐÚNG-SAI, **+0,04pp là NHIỄU** — giá trị
nằm ở chỗ bỏ **73 bước look-ahead** và **663 bước lệch ngày** khỏi chân weight, không ở lợi nhuận.

**Lỗi**: `custom_basket` join `OShares` bằng `t.time >= f.time`, mà `ticker_financial.time` **chính
là `Release_Date`** ⇒ mọi bước nhảy số cổ phiếu rơi vào ngày CÔNG BỐ QUÝ. Đo trên 203 mã đã từng
vào rổ, 2014-2026: **1.489 bước, 757 khớp được `corporate_action`, chỉ 9 rơi đúng ngày**; 675 TRỄ
(median 47 ngày), **73 SỚM = look-ahead** (dòng quý đã mang số của sự kiện đi ex sau đó — bẫy
RESTATE của `kb/data_registry/fundamentals/ticker_financial_oshares.md`). Nguồn thứ 2 FiinProX đồng
ý ngày với `corporate_action` **85,9%** (|lệch| median 0 ngày).

**Bản sửa** dời NGÀY, không đổi MỨC. Nguồn sự thật = `tav2_bq.corporate_action` qua semantics
`corp_action_lib` (`event_status != "not_executed"`), ISS→`exright_date` (nhóm phát sinh quyền),
AIS→`effective_date`; chỉ gắn khi **cỡ khớp** (ratio ≤2%+0,2pp hoặc AIS level ≤0,1%); **fallback =
ngày quý = hành vi hiện tại** (49% bước không khớp sự kiện nào); hai cổng PIT (biên dưới = dòng quý
trước, biên trên = dòng quý sau & +45 ngày, + đơn điệu). Knob `BASKET_OSHARES_STEP=exdate|quarter`.

| Leg | `BASKET_OSHARES_STEP` | CAGR | Sharpe | MaxDD | Calmar | Final NAV | IS 14-19 | OOS 20+ | self-check | CSV md5 |
|---|---|---|---|---|---|---|---|---|---|---|
| `wexd_ctl_quarter` control | `quarter` | 24,38% | 1,69 | −18,8% | 1,30 | 757,61B | 19,26% | 29,24% | 0 VND | `3f836927c0df82915c4cfb973d8f4af3` |
| **`wexd2_new_exdate`** | `exdate` | **24,42%** | **1,69** | **−18,8%** | **1,30** | **761,11B** | **19,31%** | **29,29%** | 0 VND | `2f9c3702524391f5538d262edb17515d` |

**Neo control**: md5 chân control **trùng khít** md5 bản pin R3 hiện hành (§ "2026-09-27 — ⭐ RE-PIN
R3 — SỬA CHUỖI RETURN custom30V") ⇒ A/B một biến, Δ đọc được.

**Đường tiền LIVE** (`custom30_history.py` → `custom30v_8l_publish.csv` → `tav2_bq.custom30v_8l` →
`compute_park_trim.py`): thành viên rổ **không đổi một dòng nào** (selection không dùng số cổ
phiếu); **17/49 rebal đổi weight, 32 rebal byte-identical**; nặng nhất `2021-11-05` sum|Δw| 2,748pp
(MSB −0,870pp), `2020-02-05` 2,432pp (SHB +1,216pp). **Rebal đang hiệu lực `2026-08-05`: 0/30 tên
đổi weight** (là do lịch — cửa sổ lệch gần nhất của thành viên hiện tại là ACB `[2026-06-15,
2026-07-22)`, không chứa 08-05) ⇒ merge **không** sinh lệnh park/trim mới.
Con số vòng 2 này chạy với `BASKET_CA_SNAPSHOT` **đã ghim** (vòng 1 đọc LIVE BQ ⇒ không tái lập
được sau này); CSV publish md5 `518651bf3c6b86fe814acc68daab14d6` (exdate) /
`8eb19acfd3c18392da23eaca6a5404dd` (quarter), **chạy lại lần 2 ra md5 giống hệt**. Chênh 16→17
rebal là do đổi nguồn corp-action + cổng PIT 3 (rebal thêm: `2025-08-05`, TCB −0,0244pp).

**Vòng 2 (sau quant-skeptic CONFIRMED high, job `quant-skeptic_20260927_051309`)** — commit
`d77f1123`, 3 việc, KHÔNG đổi một con số metric nào ở 2 chữ số thập phân:
* **Header nói ngược code** (skeptic đúng): header hứa tách ISS theo `PRICE_ADJUSTING_ISS` nhưng
  `_match_step_date` tính `price_adjusting` rồi không dùng ⇒ 18 bước ESOP/riêng lẻ gắn vào
  `exright_date`. **Sửa HEADER, giữ CODE** — đo được: `Close/Price` PHẲNG qua ex-date ở 18/18 ca
  (max |Δ| 0,034% = làm tròn) nên nhãn `is_price_adjusting` đúng, nhưng áp filter như header sẽ
  làm chân weight **xấu hơn**: 17/18 ca không có dòng AIS khớp mức ⇒ rơi về ngày quý, mà ngày quý
  SỚM HƠN ex-date ở 15/18 ca (median 28 ngày) = tái lập đúng look-ahead RESTATE. `price_adjusting`
  nay được dùng thật: nhãn `match` mang hậu tố `_NONADJ`.
* **Cổng PIT 3 MỚI** (`_clamp_share_date_to_public`): 34/764 bước khớp rơi vào ngày TRƯỚC
  `public_date` của chính sự kiện (1-15 ngày, median 3; **0 ca price-adjusting** — ex-right luôn
  công bố trước khi đi ex). `share_date = max(share_date, public_date)`, fail-safe + idempotent
  (snapshot đã ghim được dump TRƯỚC cổng này nên reader phải clamp lại khi đọc).
* **Cổng PIT 1 — KHÔNG nới** biên dưới về cuối quý trước (ticket gợi ý). Đo trước khi quyết: nới
  cho 11 bước cơ hội khớp, 7/11 bị cổng đơn điệu chặn ⇒ chỉ **4/764** bước hưởng lợi, đổi lại tiêu
  rủi ro PIT theo hướng DUY NHẤT có thể TẠO look-ahead (dời bước SỚM hơn trên ratio-match có thể
  sai). Sửa CHỮ trong header thay vì nới luật.

**Selfcheck** `basket_oshares_step_exdate_selfcheck.py`: **46/46 PASS** (vòng 1: 37/37), giống nhau từng dòng dưới
4 biến thể TZ (ICT/UTC/New_York/`env -u TZ`). Gồm đột biến (2 chế độ phải thực sự khác nhau), bất
biến "ngày lệch == đúng hợp các cửa sổ dời, ngoài đó byte-identical", và T6 ghim một **lỗi tiềm ẩn
CŨ** phát hiện nhân đây: `ffill().bfill()` có `.bfill()` **không group theo mã** ⇒ mã không có dòng
`OShares` nào sẽ bị lấp bằng số của MÃ KHÁC (đo thật: 203/203 mã trong rổ đều có dòng ⇒ hiện KHÔNG
cắn; chân `exdate` dùng `groupby(...).bfill()` nên không có đường rò).
**T4 mở rộng vòng 2 từ 4 mã lên TOÀN BỘ union 203 mã** làm cổng merge: 674.366 dòng ngày, tập ngày
LỆCH khớp TUYỆT ĐỐI hợp các cửa sổ dời (**22.621 = 22.621, chỉ-got 0 / chỉ-want 0**), 651.745 ngày
còn lại byte-identical. Khối PASS/FAIL md5 `f829c69d687b…` giống hệt ở cả 4 biến thể TZ.

**Tái lập**: `BASKET_CA_SNAPSHOT=data/snapshots/corp_action_share_20260927.parquet` (14.912 dòng /
1.434 mã, `max_ingested=2026-09-26 15:43:40 UTC`, digest `7409599216578255470`) — bảng
`corporate_action` bị UPSERT IN-PLACE nên vintage phải ghim. Dumper `corp_action_share_snapshot.py`.
Lệnh: `mike/agents/Taylor/research/oshares_weight_exdate_20260927/run_leg.sh <tag>
BASKET_OSHARES_STEP=exdate|quarter`. Báo cáo đầy đủ + mọi CSV lớp lệch:
`mike/agents/Taylor/research/oshares_weight_exdate_20260927/` (`README.md`, `AB_R3.md`).

**Nếu merge**: (1) re-pin R3 sang 24,42% hoặc ghi rõ pin chưa gồm bản sửa — không để 2 số không
nhãn; (2) `bootstrap_nav.py` + `dsr_pbo_annex.py` vẫn STALE **từ JOB C** (nợ cũ), chạy lại MỘT lần
trên bản cuối sau merge; (3) chạy lại `custom30_history.py` để `tav2_bq.custom30v_8l` đồng bộ.

---

## 2026-09-27 (ter) — QUÉT LƯỚI PARK-FRACTION custom30V 12 MỨC — **PLATEAU 0-30%, MỌI MỨC ≥40% BỊ LOẠI**, bis §7 "đơn điệu giảm" là do lưới quá thưa — job `Taylor_20260927_064747` ⚠️ **PAPER-ONLY, `trading_rules.json` KHÔNG ĐỔI, CHỜ USER**

User (13:38 ICT 27/09) yêu cầu **một con số cụ thể** thay cho `neutral_parking.default_park_of_idle_pct
= 0.8` (chốt 08-04 dựa trên biên **0,01 Calmar** ở chân return LỖI, nay mất căn cứ). PREREG viết
trước khi chạy: `mike/agents/Taylor/research/park_fraction_grid_20260927/PREREG.md` (+ 2 amendment).
Cây đo **main @`f2cfb124`** (đã merge cả chân return `a808a613` và chân weight ex-date ticket 1).

### KẾT LUẬN — **plateau 0–30 %** (mọi mức ≥40% bị ràng buộc rủi ro loại)

> ⚠️ **SỬA CHỮ 2026-09-27 vòng 2 (job `Taylor_20260927_074727`) — mọi CON SỐ dưới đây giữ nguyên,
> chỉ suy luận "đỉnh nội ở 30%" bị rút lại.** quant-skeptic (`quant-skeptic_20260927_072455`)
> REFUTED tuyên bố đó: argmax Calmar trên MỘT đường lịch sử là biến ồn (paired bootstrap:
> `P(argmax=30%) = 0,147` vs `P(argmax=0%) = 0,371`, `P(Calmar_30 > Calmar_0) = 0,479`), và
> E[Calmar] **không có đỉnh nội** — nó gần phẳng trên 0–30% rồi giảm đơn điệu. Con số chọn theo
> PREREG v2 là **0 %**; 30 % là con số nếu đổi hàm mục tiêu sang minimax-regret CAGR. Chi tiết +
> bảng paired bootstrap / leave-out / độ nhạy ngưỡng: mục **2026-09-27 (ter-bis)** phía dưới và
> `mike/agents/Taylor/research/park_fraction_grid_20260927/REPORT_v2.md`.

Hàm mục tiêu khai báo TRƯỚC: tối đa **Calmar**, với ràng buộc **bootstrap 5th-pct MaxDD không xấu
hơn park=0 quá 2,0pp**; tie-break Sharpe, rồi mức park thấp hơn.

| park % | CAGR | Sharpe | MaxDD | **Calmar** | Final NAV | IS 14-19 | OOS 20+ | boot CAGR 5th | **boot MaxDD 5th** | cổng DD (trần −26,0%) |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|:--|
| 0 | 22,37% | **1,95** | −16,1% | 1,390 | 618,35B | 20,30% | 24,23% | 15,2% | **−24,0%** | ✅ |
| 10 | 22,75% | 1,94 | −15,7% | 1,450 | 642,68B | 20,11% | 25,16% | 15,3% | −24,3% | ✅ |
| 20 | 22,76% | 1,90 | −15,2% | 1,500 | 643,55B | 20,11% | 25,19% | 15,1% | −24,9% | ✅ |
| **30** (đề xuất vòng 1, ĐÃ RÚT LẠI — xem sửa chữ trên) | **23,43%** | 1,88 | **−14,4%** | **1,630** | 688,77B | 20,07% | 26,56% | 15,6% | **−25,1%** | ✅ (1,1pp) |
| 40 | 23,03% | 1,80 | −15,1% | 1,530 | 661,56B | 19,86% | 25,97% | 14,9% | −26,4% | ❌ |
| 50 | 24,15% | 1,81 | −16,6% | 1,450 | 740,30B | 19,73% | 28,32% | 15,8% | −27,4% | ❌ |
| 60 | 24,32% | 1,75 | −17,7% | 1,370 | 753,06B | 19,54% | 28,84% | 15,6% | −28,9% | ❌ |
| 70 | 24,42% | 1,69 | −18,8% | 1,300 | 761,11B | 19,31% | 29,29% | 15,5% | −30,3% | ❌ |
| 75 | 24,66% | 1,68 | −19,3% | 1,280 | 778,96B | 19,24% | 29,83% | 15,5% | −31,1% | ❌ |
| **80 ← LIVE** | **24,95%** | 1,66 | −19,8% | **1,260** | 802,27B | 19,04% | 30,62% | 15,6% | **−32,0%** | ❌ (8,0pp) |
| 90 | 24,81% | 1,58 | −20,8% | 1,190 | 790,76B | 18,79% | 30,59% | 15,0% | −34,7% | ❌ |
| 100 | 24,93% | 1,52 | −20,8% | 1,200 | 800,67B | 18,04% | 31,63% | 15,0% | −36,1% | ❌ |

`self-check BAL+LAG = 0 VND` **12/12** (+2 control), `EXIT=0` 14/14, dòng log `parking policy
(cash_etf_states) {3: x}` **assert bằng code** khớp `x` ở 12/12 (`summary.py` — chống no-op im lặng
đã cắn job `_043541`, không đọc bằng mắt).

### bis §7 SAI HƯỚNG vì lưới 4 điểm bỏ lọt cả vùng nghiệm
bis §7 (0/70/80/85%) thấy Calmar đơn điệu giảm ⇒ kết luận "tối ưu risk-adjusted = KHÔNG park".
Lưới 12 điểm cho thấy **có đỉnh nội ở 30%**, và ở dải 0→30% parking tốt hơn **CẢ HAI chiều cùng lúc**
(CAGR 22,37→23,43% *và* MaxDD −16,1→**−14,4%**). Câu trả lời đúng không phải "bỏ parking" mà
**"parking đang đặt to gấp ~2,7× mức tối ưu"**. Mọi con số bis §7 vẫn ĐÚNG (tái lập byte-identical,
xem cổng neo) — chỉ **suy luận về hình dạng** từ 4 điểm là sai.

### Cổng NEO — có md5, gồm 1 lần FAIL đã phân tách bằng control
- `x=0` → 22,37%/1,95/−16,1%/1,39 khớp KHÍT bis §7.
- `x=0,7` → CSV md5 **`2f9c3702524391f5538d262edb17515d`** = **byte-identical** leg
  `wexd2_new_exdate` (ticket 1).
- `x=0,8` **FAIL cổng ban đầu**: 24,95% vs bis §7 24,66% = **+0,29pp** (trần prereg 0,05pp).
  Phân tách bằng control `BASKET_OSHARES_STEP=quarter`: `parkgrid_070q` md5
  **`3f836927c0df82915c4cfb973d8f4af3`** = `c30vmain`; `parkgrid_080q` md5
  **`a90e87c093873028ac2cd19f71c1780e`** = `c30vpark80` — **cả hai byte-identical** ⇒ +0,29pp là
  **biên THẬT của ticket 1 tại x=0,8**. ⚠️ **Biên ticket 1 KHÔNG hằng số theo x**: +0,04pp @70%,
  **+0,29pp @80%** — vì nó chỉ đi qua chân weight của rổ, mà tỷ trọng rổ tăng theo x. Ai trích
  "+0,04pp là nhiễu" phải kèm điều kiện "ở x=0,7".

### 5th-pct MaxDD là đại lượng quyết định; 5th-pct CAGR gần như PHẲNG
Bootstrap (circular block L=21, B=4000, seed 12345, quy ước LỊCH sau FAIL-F): 5th-pct MaxDD chạy
**−24,0% → −36,1%** (dải 12pp, đơn điệu) trong khi 5th-pct CAGR chỉ **14,9–15,8%** (dải 0,9pp trên
CẢ lưới). Đọc thẳng: **tăng park gần như không mua thêm gì ở chân CAGR khi đã tính bất định lấy mẫu,
chỉ mua thêm đuôi DD.** "80% so với 30%" = +1,52pp CAGR ↔ **+5,4pp MaxDD thực + 6,9pp đuôi DD 5th-pct,
−0,37 Calmar, −0,22 Sharpe** = **0,28pp CAGR / 1pp MaxDD**.

### Ưu thế 30% trên ĐƯỜNG LỊCH SỬ bền theo leave-one-year-out, nhưng N hiệu dụng ≈ 2 — và KHÔNG bền trong kỳ vọng
⚠️ Mục này nói về argmax của Calmar **lịch sử**. Vòng 2 cho thấy nó KHÔNG chuyển thành đỉnh trong
E[Calmar]; đọc mục này kèm sửa chữ ở đầu.
- Phân giải: 30% cách mức kề gần nhất **0,100 Calmar** (tới 40%) — hơn **3×** ngưỡng 0,03 khai báo
  trước, và lớn hơn **10×** biên 0,01 mà quyết định 08-04 từng dựa vào.
- **LOYO**: bộ {20,30,40}% → 30% thắng **12/13**, đổi **1/13** (bỏ 2020 → 20%) ⇒ **≤1 ⇒ robust**
  (prereg: >1 = reshuffle-luck). Bộ {0,30,80}% → 30% thắng 12/13; **80% không thắng lần nào**. Cả 13
  lần, mức thắng luôn nằm **0–30%**.
- ⚠️ **Cơ chế: danh tính MaxDD ĐỔI ĐỢT tại 30→40%** (`dd_episodes.txt`). park ≤30% → đợt ràng buộc là
  **2019→24/03/2020** (Covid) và parking **cải thiện** nó (−16,1 → −14,4%, vì suốt 2019 tiền nhàn rỗi
  ăn 0%/năm còn rổ ăn return ⇒ NAV đỉnh cao hơn, %DD nhỏ hơn). park ≥40% → chuyển sang
  **05/04→05/07/2018** và parking **làm xấu** đơn điệu (−13,9 → −19,8%). ⇒ 30% = `argmin
  max(DD_2018, DD_2020)`, vị trí do **hai sự kiện đơn lẻ** định ra ⇒ **kết luận là dải 20–30%, không
  phải điểm 30,0%**.
- **Walk-forward cảnh báo ngược chiều:** IS giảm đơn điệu theo park (20,30% @0 → 18,04% @100), OOS
  tăng đơn điệu (24,23% → 31,63%) ⇒ toàn bộ lợi ích CAGR của park NHIỀU nằm ở OOS 2020+ (bỏ 2021 kéo
  CAGR mọi mức về ~17,5-17,8%). Mức 30% có IS **20,07%** ≈ park=0 (20,30%) nên KHÔNG dựa vào chế độ
  hậu-2020 để đứng.

### Haircut thuế cổ tức FAIL-D — áp số học, không đảo thứ hạng
`k = 5,095%`, `drag = 1 − Π(1 − k·DY_kỳ·park_share_kỳ)^(1/yrs)`, `DY_kỳ` nguyên văn 49 kỳ từ
`part2/dy_by_rebal.csv`, **`park_share_kỳ` đo THẬT trên CSV từng leg** (không giả định tuyến tính
theo x). Drag đơn điệu **0,000 → 0,083pp/năm** (30% chỉ 0,023pp) ⇒ chỉ làm mức park cao xấu thêm.
**Neo:** tại x=0,7 bản dựng lại độc lập cho park_share **0,2450** / drag **0,0552pp** — khớp
`part2/nav_drag.txt` (0,2453 / 0,0552pp). Ghi nhớ: knob 30% ⇒ rổ chỉ **10,5% NAV** trung bình
(knob 80% ⇒ 28,1%) — knob là phần **TIỀN NHÀN RỖI**, không phải phần NAV.

### ⛔ KHÔNG TỰ ĐỔI GÌ — hai phương án cho user
`trading_rules.json` vẫn `0.8`, không đụng một byte. Áp vào LIVE cần **user duyệt + quant-skeptic**.
- **(a) đề xuất vòng 1, ĐÃ RÚT LẠI sau REFUTED — 30%**: Calmar 1,630 (+0,37 vs LIVE), Sharpe 1,88 (+0,22), MaxDD −14,4% (tốt hơn
  5,4pp), đuôi DD −25,1% (tốt hơn 6,9pp); CAGR 23,43% (mất 1,52pp). Quy đổi thực tế ⇒ **≈21,9%/năm**.
- **(b) mức thấp nhất còn giữ CAGR ≥24,0% = 50%** (40% chỉ 23,03%) — nhưng 50% có đuôi DD −27,4%,
  **vi phạm** ràng buộc 2,0pp ⇒ (b) chỉ tồn tại nếu user chủ động nới ràng buộc rủi ro.
- Giữ 80% vẫn là lựa chọn hợp lệ của user, nhưng phải gọi đúng tên: mua +1,52pp CAGR bằng +5,4pp
  MaxDD / +6,9pp đuôi DD, và **không thắng Calmar lần nào trong 13 lần LOYO**.

**Caveat chung:** 12 leg cùng vintage `bq_cache_asof20260729_postrestate`, cùng snapshot corp-action
ghim `data/snapshots/corp_action_share_20260927.parquet`, cùng tham số fill chưa neo (trần 20%
ADV/phiên — `kb/projects/lag-adv-filter-tracking.md`); một đường đi lịch sử duy nhất, bootstrap là
**biên DƯỚI** của bất định thật.

**Artifact:** `mike/agents/Taylor/research/park_fraction_grid_20260927/` — `PREREG.md` (+2 amendment)
· `REPORT.md` · `run_leg.sh` · `summary.py` · `park_haircut.py` · `loyo.py` · 14 `parkgrid_*.log` ·
12 `bootstrap_parkgrid_*.log` · `haircut_all.log` · `isoos.txt` · `grid_summary.{csv,txt}` ·
`park_grid_curves.png` · `dd_episodes.txt` · `loyo_020_030_040.log` · `loyo_000_030_080.log`. CSV:
`data/v23_golive_audit_2014_now_matpostbull_shrink0_edge_etfliqcustompitg_park3-*_wtnamecap_advprice_exp_parkgrid_*_univpit.csv`
(14 file, tên non-canonical theo §8). **Không thay đổi một dòng code production nào trong job này.**

## 2026-09-27 (ter-bis) — PARK-FRACTION VÒNG 2 sau quant-skeptic REFUTED — **MỘT CON SỐ: 0 %** (plateau 0-30% phẳng; luật quyết, không phải dữ liệu) — job `Taylor_20260927_074727` ⚠️ **PAPER-ONLY, `trading_rules.json` KHÔNG ĐỔI, CHỜ USER**

Engine **KHÔNG chạy lại**: tái dùng đúng 12 CSV leg của (ter). PREREG v2 viết **và commit trước khi
đọc số nào** (`mike` commit `fb6f0aa7`, `PREREG_v2.md`). Tiêu chí chọn khai báo trước = tối đa
**E[Calmar] dưới paired block bootstrap** (KHÔNG phải Calmar 1 đường lịch sử — lỗi vòng 1), ràng
buộc DD giữ nguyên, tie-break = **mức THẤP hơn** nếu `|ΔE[Calmar]| < 0,03` (v1 nói Sharpe; v2 đổi
có chủ ý và nêu rõ trước).

### KẾT LUẬN — **0 %**, và nói thẳng: do LUẬT quyết, KHÔNG do dữ liệu phân biệt được
- Tập qua cổng DD 2,0pp = {0, 10, 20, 30}. `E[Calmar]` = **1,5073 / 1,4983 / 1,4601 / 1,4761** ⇒
  argmax = 0%, nhóm tie 0,03 = {0, 10} ⇒ tie-break "thấp hơn" ⇒ **0 %**.
- Các khoảng cách này là **nhiễu**: dải 5th–95th của chính Calmar rộng **~1,9** (0,72→2,57). **30%
  bị loại khỏi nhóm tie bởi 0,0012 Calmar.** `P(Calmar_30 > Calmar_0) = 0,479` = đồng xu.
- median[Calmar] cho cùng thứ hạng (gap 0% vs 10% = 0,0008) ⇒ không phải artefact đuôi phép chia.
- **`P(argmax Calmar = x)` phân tán khắp lưới** (0,371 @0% · 0,147 @30% · 0,114 @50%) ⇒ argmax
  Calmar là biến ồn; **dùng nó làm tiêu chí chọn (vòng 1) là sai phương pháp**, đây là bài học giữ lại.
- **E[Calmar] KHÔNG có đỉnh nội**: gần phẳng ≤30%, rồi giảm đơn điệu (1,367 @40% → 1,078 @100%).
  "Đỉnh nội thật ở 30%" của (ter) chính thức **RÚT LẠI** (số của (ter) vẫn đúng, suy luận thì không).

### Paired = một chuỗi block index cho CẢ 12 leg (L=21, B=4000, seed 12345)
12 leg `assert` trùng khít **3107 ngày lịch** 2014-01-02→2026-06-19 (N_ret=3106, 12,460y calendar,
quy ước lịch của `bootstrap_nav.py` sau FAIL-F). Vòng 1 chạy **12 bootstrap ĐỘC LẬP** nên về nguyên
tắc không trả lời được "30 có hơn 0 không" — nhiễu không được chia sẻ. Đó là lỗ hổng vòng 2 vá.

| x | E[Calmar] | Cal 5th–95th | P(argmax) | P(>x=0) | E[MaxDD] | DD 5th | E[CAGR] | CAGR 5th | cổng 2,0pp |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|:--|
| **0 ← CHỌN** | **1,5073** | 0,72–2,57 | 0,371 | — | −16,1% | **−24,0%** | 22,44% | 15,15% | ✅ |
| 10 | 1,4983 | 0,72–2,54 | 0,126 | 0,508 | −16,5% | −24,3% | 22,82% | 15,29% | ✅ (tie) |
| 20 | 1,4601 | 0,69–2,49 | 0,030 | 0,410 | −16,9% | −24,9% | 22,83% | 15,13% | ✅ |
| 30 | 1,4761 | 0,71–2,50 | 0,147 | 0,479 | −17,1% | −25,1% | 23,51% | **15,55%** | ✅ |
| 40 | 1,3670 | 0,65–2,32 | 0,015 | 0,318 | −18,2% | −26,4% | 23,11% | 14,92% | ❌ |
| 50 | 1,3819 | 0,66–2,33 | 0,114 | 0,372 | −18,9% | −27,4% | 24,24% | 15,76% | ❌ |
| 60 | 1,3112 | 0,61–2,25 | 0,036 | 0,305 | −20,1% | −28,9% | 24,43% | 15,62% | ❌ |
| 70 | 1,2497 | 0,58–2,15 | 0,019 | 0,264 | −21,2% | −30,3% | 24,53% | 15,46% | ❌ |
| 75 | 1,2350 | 0,57–2,15 | 0,027 | 0,259 | −21,6% | −31,1% | 24,77% | 15,52% | ❌ |
| **80 ← LIVE** | **1,2164** | 0,56–2,12 | 0,051 | **0,257** | −22,2% | **−32,0%** | 25,07% | 15,62% | ❌ |
| 90 | 1,1174 | 0,49–1,97 | 0,025 | 0,183 | −24,1% | −34,7% | 24,94% | 15,03% | ❌ |
| 100 | 1,0784 | 0,48–1,90 | 0,038 | 0,173 | −25,1% | −36,1% | 25,06% | 15,02% | ❌ |

### Hai tiêu chí khai báo trước chỉ NGƯỢC về 30% — báo nguyên văn, không che
- **Minimax regret CAGR trên 0–30%: chọn 30%.** CAGR 5th-pct 15,15/15,29/15,13/**15,55**%; regret
  per-path (so mức tốt nhất trên CÙNG đường) mean **1,20 / 0,82 / 0,80 / 0,13**pp, 95th
  **2,91 / 2,02 / 1,59 / 0,90**pp.
- **Leave-out theo episode: 4/5 ca chọn 30%.** argmax Calmar: FULL 30% · bỏ 2018 30% · bỏ 2018-2020
  30% · bỏ 2022 30% · **bỏ {2019,2020} → 10%** (ca duy nhất đảo, và đảo về 10% chứ không về 0%).
  ⇒ ưu thế lịch sử của 30% **tựa vào đợt Covid 2019→24/03/2020**, khớp cơ chế `dd_episodes.txt`
  của (ter). **Mọi ca: mức thắng luôn trong 0–30%; 80% không thắng ca nào.**
- **Không mâu thuẫn dữ liệu — cùng một sự thật:** parking đổi **+1,07pp CAGR ↔ −1,03pp MaxDD**
  (trung bình 4000 đường, `P(CAGR_30>CAGR_0)=0,826` nhưng `P(MaxDD_30 tốt hơn)=0,312`). Tỷ lệ
  ~**1:1** ⇒ chọn đầu nào là **SỞ THÍCH RỦI RO**, không phải phát hiện định lượng. PREREG v2 khai
  báo sở thích (thận trọng ⇒ x thấp) TRƯỚC khi thấy số ⇒ 0 %.

### Độ nhạy ngưỡng DD — kết luận "≥40% bị loại" BỀN với ngưỡng
| trần | ngưỡng DD5th | mức qua cổng |
|---|---|---|
| 1,5pp | ≥ −25,50% | 0 / 10 / 20 / 30 |
| **2,0pp (prereg)** | ≥ −26,00% | **0 / 10 / 20 / 30** |
| 3,0pp | ≥ −27,00% | 0 / 10 / 20 / 30 / **40** |

40% chỉ vào tập khi nới tới 3,0pp, và khi vào thì `E[Calmar]` 1,367 **thấp hơn cả 4 mức kia** ⇒
**không mức nào ≥40% đổi được kết luận ở bất kỳ ngưỡng trong 1,5–3,0pp.**

### ⛔ KHÔNG ĐỔI GÌ — user chọn LUẬT, không chọn SỐ sau khi xem số
`trading_rules.json` vẫn `neutral_parking.default_park_of_idle_pct = 0.8`, không đụng một byte.
- **Theo PREREG v2: 0 %.** Nếu user ưu tiên minimax-regret CAGR thay vì E[Calmar]: **30 %**.
- **Không phụ thuộc luật nào — phần dữ liệu THỰC SỰ nói: hạ 80 % ⇒ ≤ 30 %.** 80% fail cổng DD ở
  CẢ 3 ngưỡng, E[Calmar] thấp nhất vùng khả thi (1,216), `P(>x=0)=0,257`, không thắng ca nào.
  Chênh 0% vs 30% = 1pp CAGR đổi 1pp DD; chênh 80% vs 0–30% = **~8pp đuôi DD**.

**Caveat:** bootstrap = bất định **lấy mẫu** (biên DƯỚI của bất định thật, không mô hình vỡ chế độ);
12 leg cùng vintage `bq_cache_asof20260729_postrestate`, cùng snapshot
`data/snapshots/corp_action_share_20260927.parquet`, cùng tham số fill chưa neo (trần 20% ADV/phiên).

**Artifact:** `mike/agents/Taylor/research/park_fraction_grid_20260927/` — `PREREG_v2.md` (commit
`fb6f0aa7`, **trước** mọi kết quả) · `REPORT_v2.md` · `paired_v2.py` · `paired_v2.log` ·
`paired_v2_results.json` · `diag_v2.py` · `diag_v2.log`. **Không thay đổi một dòng code production nào.**

## 2026-09-27 (quater) — ⭐ **PIN CHÍNH THỨC R3 SAU MERGE ĐỢT AUDIT 27/09** + chạy lại bootstrap/DSR/PBO theo manifest ghim — job `Taylor_20260927_064745` → `Taylor_20260927_071001`

**Bối cảnh.** User duyệt 8 mục lúc 13:38 ICT 2026-09-27. Main `WorkingClaude` @`f2cfb124` đã merge 4
branch (`fix/nav-flow-term-annualize` = FAIL-F, `fix/custom30v-weight-oshares-exdate` = ticket 1,
`fix/lag-edge-health-causal-label` = FAIL-C, `fix/dsr-family-manifest`); `mike` @`8525d2d8` merge
`fix/nav-flow-term` (FAIL-H) + `fix/reconcile-egg-manifest`. Mục này là **hậu kiểm trên main
canonical**, mỗi số chạy MỘT lần trên đúng bản đã merge.

### 1. PIN R3 — số chính thức từ 2026-09-27 (chiều)

| Metric | **PIN MỚI (chính thức)** | Pin cũ 2026-09-27 (bis) |
|---|---|---|
| CAGR | **24,42%** | 24,38% |
| Sharpe(252) | **1,69** | 1,69 |
| MaxDD | **−18,8%** | −18,8% |
| Calmar | **1,30** | 1,30 |
| Final NAV | **761,11B** | 757,61B |

- Ledger: `data/v23_golive_audit_2014_now_matpostbull_shrink0_edge_etfliqcustompitg_wtnamecap_advprice_exp_pinR3_20260927pm_univpit.csv`
  · **md5 `2f9c3702524391f5538d262edb17515d`** (16.808 dòng) — **trùng khít** bản chạy trong worktree
  ticket 1 ⇒ merge không làm đổi số.
- `self-check 0 VND` cả BAL và LAG (cash-flow identity + final-NAV identity); borrow-audit tổng 0 VND.
- Lệnh pin (chép nguyên văn khi tái lập): `$DNA_PYEXE=/home/trido/thanhdt/wc_venv/bin/python` ·
  `BQ_LOCAL_CACHE=data/bq_cache_asof20260729_postrestate` · `BQ_CACHE_THREADS=1` ·
  `BASKET_CA_SNAPSHOT=data/snapshots/corp_action_share_20260927.parquet` ·
  `BASKET_OSHARES_STEP` **để mặc định = `exdate`** (production sau ticket 1) ·
  `NAV_TOTAL_B=50 ETF_LIQ=custompitg BASKET_WT=namecap BASKET_SELECT=yieldcombo PARK_STATES=3:0.7
  AUDIT_END=2026-06-19` · `pt_v23_audit_2014.py v23a none postbull 0 edge`.
  Runner đã ghim: `mike/agents/Taylor/research/postmerge_haukiem_20260927/run_pin.sh`.
- Log: `research/postmerge_haukiem_20260927/pinR3_20260927pm.log`.

> **SUPERSEDE**: 24,38% (bis, 2026-09-27 sáng) và mọi số trước đó. Chênh +0,04pp đến từ ticket 1
> (OShares bước tại ex-date ở chân WEIGHT), không phải đổi mô hình.

### 2. Đóng góp của parking NEUTRAL (custom30V) — đo lại ĐỒNG VINTAGE trên chính bản pin

| Leg | Final NAV | CAGR | Sharpe | MaxDD | Calmar |
|---|---|---|---|---|---|
| `PARK_STATES=3:0.7` ~~(production)~~ ⚠️ nhãn SAI — xem §0 mục (quinquies) | 761,11B | **24,42%** | 1,69 | −18,8% | 1,30 |
| `PARK_STATES=3:0.0` (park=0) | 618,35B | 22,37% | **1,95** | **−16,1%** | **1,39** |
| Δ do parking | +142,76B | **+2,05pp** | −0,26 | +2,7pp xấu hơn | −0,09 |

> ⚠️ **ĐÍNH CHÍNH 2026-09-27 (quinquies)**: nhãn "(production)" cho `3:0.7` **SAI** — production
> THẬT từ 2026-08-04 là **0,8** (cả 2 rail), và từ 2026-09-27 15:48 ICT là **0,30** (user chốt,
> `ae81bd47`). Số 24,42% GIỮ NGUYÊN làm lịch sử nhưng **không còn là anchor production**; anchor mới
> = **23,43% @park 0,30** (mục (quinquies) §1). Cùng lớp lỗi registry-vs-production của
> `LAG_ADV_BASIS` 2026-08-03.

**Parking mua CAGR bằng cách bán chất lượng rủi ro.** Con số **+7,4pp** trong KB cũ đã chết từ bản
sửa chuỗi return `1b89881b`; **+2,01pp** (bis) nay thành **+2,05pp** trên bản pin mới.
Log: `park0_20260927pm.log`.

### 3. Bootstrap (`bootstrap_nav.py`, đã sang cơ sở LỊCH sau FAIL-F)

3.106 phiên = **12,460 năm lịch** (249,3 obs/năm), block 21 phiên, B=4.000, seed 12345.

| | ACTUAL | median | **5th-pct** | 95th |
|---|---|---|---|---|
| CAGR | 24,4% | 24,4% | **15,5%** | 34,3% |
| Sharpe | 1,62 | 1,61 | 1,07 | 2,19 |
| MaxDD | −18,8% | −20,4% | **−30,3%** | −14,5% |

P(CAGR<0)=0,0% · P(CAGR<10%)=0,4% · P(Sharpe<1,0)=3,4% · P(MaxDD<−30%)=5,5% · P(MaxDD<−40%)=0,4%.
Stationary bootstrap (mean L=21) làm đối chứng: CAGR 5th 15,3% / DD 5th −30,0%.
**Neo sizing cho Spyros: DD −30,3%** (không phải −18,8%).

> **SUPERSEDE**: "5th-pct CAGR 18,6% / DD −28,6%" (KB cũ) → chết từ `1b89881b`;
> 15,6% (bis, cơ sở PHIÊN) → 15,4% (sau FAIL-F) → **15,5% (pin mới)**. DD: −30,4% → **−30,3%**.

### 4. DSR / PBO Robustness Annex — **số pin đổi sang PBO(68)**, PBO(today) tách thành chỉ báo khác

Chạy `dsr_pbo_annex.py` (bản đã merge, `DSR_FAMILY_MANIFEST` ghim danh sách file) hai lần trên
**cùng ledger pin mới**, chỉ đổi HỌ TRIAL:

| Họ trial | N | ann-SR trung bình họ | **DSR** | **PBO (CSCV, S=16)** |
|---|---|---|---|---|
| **Họ gốc phục dựng** `man_2026_07_recon.json` (md5 `2cea9626…`) | **68** | 1,688 | **1,0000** | **0,2085** ← **SỐ PIN** |
| Họ "hôm nay" `man_today.json` (md5 `c774418c…`) | 486 | 1,764 | 1,0000 | 0,5013 |

- R3: per-day Sharpe 0,10237 → **ann-SR 1,616**; skew −0,3619; kurtosis 7,0941 (excess 4,0941).
  DSR ở cả N_reg=120 và N_reg=200 đều 1,0000.
- **Số pin của V2.4 là PBO(68) = 0,2085** (khớp số 0,2088 pin từ 2026-07 ⇒ họ phục dựng đúng).
  ⚠️ **Caveat mtime**: registry 2026-07 KHÔNG lưu tên file họ trial; 68 file này là phục dựng tốt
  nhất theo `mtime < 2026-07-05T08:00 ICT` và `>=2500 obs`, **không phải danh sách gốc được ghi lại**.
- **PBO(today) = 0,5013 KHÔNG phải PBO của V2.4.** Nó là **chỉ báo sức ép multiple-testing tích luỹ**
  của thư mục `data/` tại thời điểm chạy: mỗi backtest R&D mới tự động nhập họ, nên con số này trôi
  theo thời gian và nói về TỐC ĐỘ THỬ của đội, không nói về độ bền của config đang deploy.
  (Tham chiếu: 80 file → 0,2088 · 477 → 0,3993 · 486 → 0,5013.)
- Log: `annex_recon68.log`, `annex_today486.log`.

> **SUPERSEDE**: dòng "PBO 0,3993 (họ 477)" ở mục 2026-09-27 (bis) §4 — con số đó là PBO(today) của
> sáng 27/09, **không phải** số pin của V2.4. Số pin đúng = **PBO(68) 0,2085**.

### 5. Bảng SUPERSEDED — mọi số cũ còn lưu hành

| Đại lượng | Số cũ (nguồn) | **Số đúng từ 2026-09-27 (quater)** |
|---|---|---|
| R3 CAGR | 28,86% (pin 08-03) → 24,38% (bis) | **24,42%** |
| R3 Final NAV | 1.178,01B → 757,61B | **761,11B** |
| Bootstrap 5th-pct CAGR | 18,6% → 15,6% → 15,4% | **15,5%** |
| Bootstrap 5th-pct MaxDD | −28,6% → −30,4% | **−30,3%** |
| Parking NEUTRAL đóng góp | +7,4pp → +2,01pp | **+2,05pp** (và LÀM XẤU Sharpe/DD/Calmar) |
| PBO pin | 0,2088 (họ 80) → 0,3993 (họ 477) | **0,2085 (họ 68 ghim)**; 0,5013 = PBO(today), chỉ báo khác |
| DSR | 1,0000 | **1,0000** (không đổi) |
| ann-SR R3 (annex) | 1,829 → 1,622 | **1,616** |

### 6. Hồi quy selfcheck trên main sau merge — 8 selfcheck × 3 TZ × 2 interpreter (48 ô)

Runner: `research/postmerge_haukiem_20260927/run_sc.sh` (+`run_sc_unset.sh`, `run_triage.sh`).
`python3` = 3.10 (pandas 2.3) · `$DNA_PYEXE` = 3.12 (pandas 3).

| Selfcheck | Kết quả | Chẩn đoán |
|---|---|---|
| `dsr_family_manifest` | ✅ 0/6 ô FAIL | — (thêm 13/13 assertion × 4 TZ × 2 py cho bản BẮT BUỘC, mục 7) |
| `nav_flow_term` | ✅ 0/6 | — |
| `annualization_basis` | ✅ 0/6 | — |
| `reconcile_equity_egg` | ✅ 0/6 | — |
| `basket_oshares_step_exdate` | ⚠️ FAIL 3/3 ô py3.10, **PASS 3/3 ô `$DNA_PYEXE`** | **ENV, không phải regression**: `pd.merge_asof` pandas 2.3 từ chối khoá `M8[ns]` vs `M8[us]` (`basket_oshares_step_exdate_selfcheck.py:260`). Interpreter pin của registry là `$DNA_PYEXE` ⇒ đường chạy chuẩn tắc PASS. Nợ: selfcheck chưa portable 3.10. |
| `basket_price_basis` | ⚠️ FAIL 6/6 với mặc định · **PASS toàn bộ khi `BASKET_OSHARES_STEP=quarter`** | **Control leg cũ, không phải regression**: T1 ép so bit-for-bit với module TIỀN-SỬA, mà module đó không có bước OShares tại ex-date. Sau ticket 1, mặc định = `exdate` ⇒ T1[recent]/T1[old] lệch. Sửa 1 dòng: chân control phải pin `BASKET_OSHARES_STEP=quarter`. |
| `basket_return_leg_oshares` | ⚠️ FAIL 6/6 với mặc định · **PASS khi `BASKET_RETLEG_PREREF=2c098c1a` + `BASKET_OSHARES_STEP=quarter`** · FAIL khi cùng PREREF nhưng để `exdate` | Cùng một gốc, **đã phân lập bằng 1 biến**: `RC=0` (quarter) vs `RC=1` (exdate) trên CÙNG PREREF ⇒ biến phân biệt đúng là bước OShares, không phải chân return. |
| `asof_label` | ❌ **FAIL THẬT** (dnapy 3/3 ô); py3.10 rc=2 = ENV (không dựng được lịch phiên) | Xem mục 7 — FAIL-C còn vô hiệu. |

### 7. 🚨 FAIL-C ĐÃ MERGE NHƯNG CÒN VÔ HIỆU — số pin 24,42% VẪN mang look-ahead 25 phiên

- Code trên main đã vá (`5672e1e0`): `edge_health_monitor.py:167-183` sinh cột `known_date`,
  `pt_v23_audit_2014.py:2064` chọn `label_col = "known_date" if "known_date" in _eh.columns else "entry"`.
- **Artifact chưa sinh lại**: `data/lag_edge_health.csv` header vẫn `entry,ret,mean12,win12,n12`
  ⇒ engine rơi về `entry`. Bằng chứng ngay trong log pin: `[edge-alloc] source=lag_edge_health.csv
  label_col=entry rows=583`.
- `bin/asof_label_selfcheck.py` trên chuỗi thật: **5.488/5.488 dòng vi phạm, sớm tối đa 25 phiên**
  (unit test tổng hợp U1-U7 PASS ⇒ selfcheck có sức phân giải, không phải báo động giả).
- ⇒ **24,42% là số đo TRÊN NHÃN LOOK-AHEAD.** A/B đo trước ticket 1: control 24,38% vs causal
  24,44% (~+0,06pp).
- **Việc còn lại cần NGƯỜI duyệt** (Taylor KHÔNG tự ghi đè file dữ liệu production): chạy lại
  `edge_health_monitor.py` → sinh `data/lag_edge_health.csv` có `known_date` → **re-pin R3 lần nữa**
  → chạy lại bootstrap/annex. Gắn `bin/asof_label_selfcheck.py` vào `run_selfchecks.sh` để lần sau
  bắt được ngay.

### 8. Hai việc CHẠM PRODUCTION bị chặn — cần Mike/user chạy tay

- **custom30V publish → BQ**: cổng diff đã **PASS** — rebal đang hiệu lực **2026-08-05: 0/30 tên đổi
  weight, max|Δw| = 0,0**, `liq_rank`/`rating_8l` y nguyên; 17/49 rebal LỊCH SỬ đổi (đúng kỳ vọng
  ticket 1) ⇒ **merge không sinh lệnh mua/bán nào**. File chờ:
  `data/custom30v_8l_publish_CAND_20260927pm.csv` (md5 `1d2f8cad366cc538a1844def6fd06a2d`; bản đang
  live md5 `32659b23856448b4f566fb3d3fd834a1`). Hai lệnh còn thiếu (đều bị permission classifier chặn
  trong phiên headless): `cp` đè `data/custom30v_8l_publish.csv` và
  `bq load --replace ... tav2_bq.custom30v_8l`.
- **`fix/dsr-manifest-mandatory`** (WC `9bb40de8`, mục 7 của đợt duyệt): `dsr_pbo_annex.py`
  fail-closed `rc=2` khi thiếu `DSR_FAMILY_MANIFEST` — không còn đường glob động. Selfcheck
  **13/13 assertion × 4 TZ × 2 interpreter**, 2/2 mutation bị giết. **CHƯA MERGE** (Mike merge).

### 9. `reconcile_equity.py` chạy thật sau merge egg (`6a89e51b`)

Ngày 2026-09-27, cả 2 tài khoản: **SpaceX residual +0,0281% NAV · ZaloPay +0,0107% NAV** — nằm
trong dải kỳ vọng 0,02-0,03%, và so với **9,58% / 11,96%** trước bản sửa. Log:
`reconcile_SpaceX_2026-09-27.log`, `reconcile_ZaloPay_2026-09-27.log`.


## 2026-09-27 (quinquies) — ⭐ **RE-PIN R3 THEO ĐÚNG PRODUCTION `park = 0,30`** + ĐÍNH CHÍNH nhãn "(production)" của pin `3:0.7` — job `Taylor_20260927_085509`

> Tiêu đề dispatch ghi "(quater)"; mục đó đã tồn tại (pin 24,42%) nên mục này lấy số **(quinquies)**.
> **KHÔNG xoá số cũ** — 24,42% @park 0,7 và 24,95% @park 0,8 giữ nguyên làm lịch sử, chỉ mất nhãn
> "production".

### 0. 🚨 ĐÍNH CHÍNH — số pin CHƯA BAO GIỜ khớp knob live suốt 54 ngày (cùng lớp lỗi `LAG_ADV_BASIS` 08-03)

| Rail | Giá trị 2026-08-04 → 2026-09-27 | Bằng chứng |
|---|---|---|
| Đường MUA `golive_recommend_v23.py:99 ETF_PARK{3}` | **0,8** (từ 0,7) | `git log -L 99,99` → `48d6d4b5` (2026-08-04), diff `-{3: 0.7}` `+{3: 0.8}` |
| Cổng chính sách `trading_rules.json neutral_parking.default_park_of_idle_pct` | **0,8** | backup `data/trading_rules.json.bak_20260927_park30` = 0.8; `_meta.changelog` "v2.3 (2026-08-04): 0.70 → 0.80"; file vào git 2026-09-09 (`760268a4`) đã là 0.8 |
| Pin R3 trong registry | chạy `PARK_STATES=3:0.7`, **nhãn "(production)"** ở mục (quater) §2 | dòng lệnh pin `PARK_STATES=3:0.7` |

⇒ Từ **2026-08-04 đến 2026-09-27**, số pin (`park 0,7`) đo một cấu hình **KHÔNG phải cấu hình live**
(`park 0,8`). Chênh ở chính lưới đo cùng vintage: **24,42% @0,7 vs 24,95% @0,8** (Calmar 1,30 vs 1,26,
bootstrap DD 5th −30,3% vs −32,0%). Nhãn "(production)" ở mục (quater) §2 và mọi chỗ trích dẫn
**SAI**; sửa bằng mục này, **không xoá số**.

### 1. PIN MỚI R3 @ `PARK_STATES=3:0.3` — trùng KHÍT leg lưới `parkgrid_030`

| Metric | **PIN MỚI (production, park 0,30)** | Pin cũ @0,7 (lịch sử) | @0,8 = knob live 08-04→09-27 (lịch sử) |
|---|---|---|---|
| CAGR | **23,43%** | 24,42% | 24,95% |
| Sharpe(252) | **1,88** | 1,69 | 1,66 |
| MaxDD | **−14,4%** | −18,8% | −19,8% |
| Calmar | **1,63** | 1,30 | 1,26 |
| Final NAV | **688,77B** | 761,11B | 802,27B |
| IS 2014-19 / OOS 2020+ | **20,07% / 26,56%** | 19,31% / 29,29% | 19,04% / 30,62% |

- Ledger: `data/v23_golive_audit_2014_now_matpostbull_shrink0_edge_etfliqcustompitg_park3-30_wtnamecap_advprice_exp_pinR3_20260927_park030_univpit.csv`
  · **md5 `ff0d3a37d2ba682ca9b1244b2e36125d`** (16.632 dòng) — **byte-identical** với leg lưới
  `parkgrid_030` (cùng md5) ⇒ **lệch 0,00pp**, dưới trần DỪNG 0,05pp của dispatch.
- `self-check 0 VND` cả BAL và LAG (cash-flow identity + final-NAV identity); borrow-audit 0 VND.
- Recompute độc lập `extract_peryear.py`: FULL 23,43% · IS 20,07% · OOS 26,56% (khớp print engine).
- Lệnh pin (chép nguyên văn): runner `mike/agents/Taylor/research/repin_park030_20260927/run_pin.sh`
  — copy nguyên env của pin (quater), **đổi đúng 1 biến** `PARK_STATES=3:0.7` → `3:0.3`:
  `$DNA_PYEXE=/home/trido/thanhdt/wc_venv/bin/python` · `BQ_LOCAL_CACHE=data/bq_cache_asof20260729_postrestate`
  · `BQ_CACHE_THREADS=1` · `BASKET_CA_SNAPSHOT=data/snapshots/corp_action_share_20260927.parquet`
  · `BASKET_OSHARES_STEP` mặc định (`exdate`) · `NAV_TOTAL_B=50 ETF_LIQ=custompitg BASKET_WT=namecap
  BASKET_SELECT=yieldcombo AUDIT_END=2026-06-19` · `pt_v23_audit_2014.py v23a none postbull 0 edge`
  · main @ **`ae81bd47`**. Log: `research/repin_park030_20260927/pinR3_20260927_park030.log`.

### 2. Đóng góp của parking ở 0,30 — **chiều rủi ro KHÔNG còn đảo dấu**

| Leg | Final NAV | CAGR | Sharpe | MaxDD | Calmar |
|---|---|---|---|---|---|
| `PARK_STATES=3:0.3` (**production mới**) | 688,77B | **23,43%** | 1,88 | **−14,4%** | **1,63** |
| `PARK_STATES=3:0.0` (park=0) | 618,35B | 22,37% | **1,95** | −16,1% | 1,39 |
| Δ do parking @0,30 | +70,42B | **+1,06pp** | −0,07 | **+1,7pp TỐT hơn** | **+0,24 TỐT hơn** |

Khác hẳn @0,7 (+2,05pp CAGR nhưng LÀM XẤU Sharpe/DD/Calmar): ở 0,30 parking mua ~1pp CAGR mà DD và
Calmar **tốt hơn** park=0. ⚠️ Vẫn nhắc lại kết luận vòng 2 (mục (ter-bis)): **0,30 và 0,0 KHÔNG phân
biệt được bằng dữ liệu** (paired block bootstrap P(Calmar_30>Calmar_0)=0,479); 0,30 là **lựa chọn
sở thích rủi ro của user**, không phải mức thắng có ý nghĩa thống kê.

### 3. Bootstrap (`bootstrap_nav.py`, cơ sở LỊCH) trên ledger pin MỚI
3.106 phiên = 12,460 năm lịch (249,3 obs/năm), block 21 phiên, B=4.000, seed 12345.

| | ACTUAL | median | **5th-pct** | 95th |
|---|---|---|---|---|
| CAGR | 23,4% | 23,4% | **15,6%** | 32,1% |
| Sharpe | 1,82 | 1,82 | 1,27 | 2,36 |
| MaxDD | −14,4% | −16,5% | **−25,1%** | −11,6% |

P(CAGR<0)=0,0% · P(CAGR<10%)=0,2% · P(Sharpe<1,0)=1,0% · P(MaxDD<−30%)=**1,0%** · P(MaxDD<−40%)=0,0%.
Stationary bootstrap (mean L=21) đối chứng: CAGR 5th 15,4% / DD 5th −24,8%.
**Neo sizing cho Spyros đổi: DD −25,1%** (từ −30,3% @0,7; @0,8 là −32,0%). Log:
`research/repin_park030_20260927/bootstrap_pin_park030.log`.

### 4. DSR / PBO Annex trên ledger pin MỚI (cùng manifest ghim 68 file)

`DSR_R3_CSV=<ledger mới>` · `DSR_FAMILY_MANIFEST=mike/research/dsr_family_manifest_20260927/man_2026_07_recon.json`.

- R3: per-day Sharpe **0,11498 → ann-SR 1,815** (từ 1,616 @0,7); skew −0,0973; kurtosis 8,0933
  (excess 5,0933). **DSR = 1,0000** ở N_csv=68, N_reg=120 và N_reg=200.
- **PBO(68) = 0,2085 — KHÔNG ĐỔI** (đúng by-construction: CSCV chạy trên HỌ TRIAL 68 file, ledger R3
  không thuộc họ nên đổi park không dịch PBO). Số pin của V2.4 vẫn là **PBO(68)=0,2085**.
- Bootstrap trong annex khớp §3: circular 15,6%/−25,1%, stationary 15,4%/−24,8%.
- Log: `research/repin_park030_20260927/annex_recon68_park030.log`.

### 5. Bảng SUPERSEDED — anchor production đổi theo park 0,30

| Đại lượng | Số cũ (nhãn cũ) | **Số production từ 2026-09-27 (quinquies)** |
|---|---|---|
| R3 CAGR | 28,86% (08-03) → 24,38% → **24,42% @park 0,7** (lịch sử) · 24,95% @park 0,8 (knob live 08-04→09-27, chưa từng được pin) | **23,43% @park 0,30** |
| R3 Sharpe / MaxDD / Calmar | 1,69 / −18,8% / 1,30 | **1,88 / −14,4% / 1,63** |
| R3 Final NAV | 761,11B | **688,77B** |
| Bootstrap 5th-pct CAGR | 18,6% → 15,6% → 15,4% → 15,5% | **15,6%** |
| Bootstrap 5th-pct MaxDD (**neo sizing**) | −28,6% → −30,4% → −30,3% | **−25,1%** |
| Parking NEUTRAL đóng góp | +7,4pp → +2,01pp → +2,05pp (@0,7, làm XẤU risk) | **+1,06pp (@0,30, DD/Calmar TỐT hơn park=0)** |
| ann-SR R3 (annex) | 1,829 → 1,622 → 1,616 | **1,815** |
| PBO pin / DSR | 0,2085 (họ 68) / 1,0000 | **0,2085 / 1,0000 (KHÔNG đổi)** |

### 6. 🚨 RAIL THỨ BA CHƯA ĐỔI — `park = 0,30` HIỆN CHỈ ÁP ĐƯỢC CHO ĐƯỜNG MUA

`ae81bd47` đổi 2 chỗ, nhưng **đường BÁN/L1 không đọc `trading_rules.json`**:

| Rail | Chỗ thật | Giá trị sau `ae81bd47` |
|---|---|---|
| R1 MUA | `deploy_golive_dt5g_v4/golive_recommend_v23.py:99 ETF_PARK={3: 0.30}` | **0,30** ✅ |
| R2 **BÁN / L1 trim** | `mike/bin/compute_park_trim.py:170 PARK_TARGET_F1 = 0.80` (**hardcode**) | **0,80** ❌ |
| R3 chính sách | `data/trading_rules.json neutral_parking.default_park_of_idle_pct` | **0,30** ✅ |

- `grep -rn "default_park_of_idle_pct" --include=*.py --include=*.sh` trên toàn repo: **0 code path
  nào ĐỌC field này** — nó chỉ xuất hiện trong comment. `trading_rules.json` là **văn bản chính sách**,
  không phải nguồn cấu hình runtime của L1.
- `park_trim_daily.sh:62` gọi `compute_park_trim.py` **không truyền `--target`** ⇒ chạy 0,80.
- `mike/agents/DollarBill/tools/compute_park_add.py` (đường MUA P2) `import PARK_TARGET_F1` ⇒ cũng 0,80.
- Hệ quả đo được hôm nay (§7): ở target 0,80 L1 trả `BLOCKED_ALL_NAMES`/`NO_TRIM` ⇒ **sổ PARK ~80%
  pool sẽ KHÔNG bao giờ được đưa về 30%**; chỉ đường MUA ngừng nạp thêm. Đây đúng là dạng lỗi im lặng
  của 2026-08-04, chỉ đảo chiều (lần đó: mua 70% / trim 80%; lần này: mua 30% / trim 80%).
- **Taylor KHÔNG tự sửa** (dispatch cấm đụng rail; và đây là đường tiền thật) → cần user/Mike duyệt
  đổi `PARK_TARGET_F1 = 0.30`, hoặc (tốt hơn) để nó **đọc** `trading_rules.json` để rail không nhân bản.

### 7. Đường tiền LIVE hôm nay (2026-09-27, read-only — KHÔNG ghi file plan, KHÔNG đặt lệnh)

`park_holdings.py` (FIFO theo lô, đối soát broker **✅ KHỚP 28 mã** cả 2 TK, `unverified = []`):

| | SpaceX (0002023347) | ZaloPay (0001743768) |
|---|---|---|
| PARK MV thật (19 / 17 mã) | **387,08 tr** | **157,02 tr** |
| pool L1 = (totalCash−debt) + egg + park_mv | 479,06 tr | 261,40 tr |
| PARK % pool hiện tại | **80,8%** | **60,1%** |
| target @0,30 | 143,72 tr | 78,42 tr |
| δ vượt trần | **−243,36 tr** | **−78,60 tr** |
| Đề xuất bán phiên 1 (`decision=TRIM`) | **218,93 tr / 19 mã** | **53,08 tr / 15 mã** |
| Carry-over sang phiên sau | 24,43 tr | 25,52 tr |
| PARK % pool sau phiên 1 | 35,1% | 39,8% |
| target @0,80 (rail đang chạy) | 383,25 tr → `BLOCKED_ALL_NAMES`, **0 lệnh** | 209,12 tr → `NO_TRIM` |

- Trim phiên 1 @0,30 (giá tham chiếu = close 2026-09-25, `--target 0.30`, artifact
  `research/repin_park030_20260927/l1_{SpaceX,ZaloPay}_0.30.json`):
  **SpaceX** ACB 500 · BID 700 · CTG 700 · EVF 100 · HDB 400 · HPG 600 · LPB 200 · MBB 900 · MSB 400
  · SHB 400 · TCB 600 · TPB 300 · VCB 400 · VHM 300 · VIB 300 · VIX 200 · VND 300 · VPB 800 · VRE 100.
  **ZaloPay** BID/CTG/HDB/HPG/MSB/SHB/TCB/TPB/VCB/VHM/VIX/VRE 100 · LPB 200 · MBB 200 · VPB 200.
- Cổng: `BLOCKED_FRAME`/`BLOCKED_RECONCILE` **không vướng** (`blocked=[]` SpaceX; ZaloPay chỉ ACB+VIB
  bị loại vì "trần/khả năng bán < 1 lô"). `reconcile_ok=True` cả 2. **T+2 không chặn**: không có lệnh
  MUA sổ PARK nào trong 3 phiên gần nhất (FILL PARK gần nhất là 2 lệnh BÁN 09-24/09-25). Trần TỔNG
  ngày (`etf_day_cap`) **không binding** (`day_cap_scale=1,0`); ràng buộc thật là **%ADV per-name +
  lô 100cp** → shortfall carry-over ⇒ cần **~2 phiên** mỗi TK để về 30%.
- Phiên nào: `park_trim_daily.sh` chạy **19:30 ICT T2-T6**, `PLAN_DATE = next_trading_day(today)`
  ⇒ lần chạy thật đầu tiên **T2 28/09 19:30 → plan T3 29/09**. **Nhưng** với R2 còn 0,80 (§6) nó sẽ
  trả `BLOCKED_ALL_NAMES`/`NO_TRIM` ⇒ **0 lệnh trim được sinh** cho tới khi rail bán được duyệt đổi.

### 8. Hồi quy selfcheck park + ĐỀ XUẤT cổng cơ học cho §6

| Selfcheck (`$DNA_PYEXE`, `MIKE_BOT_TEST_MODE=1`) | Kết quả |
|---|---|
| `compute_park_trim_selfcheck.py` | ✅ **100 PASS / 0 FAIL** |
| `compute_jit_unpark_selfcheck.py` | ✅ **80 PASS / 0 FAIL × 4 TZ**, digest đồng nhất `71150c8a` |
| `send_plan_report_park_jit_selfcheck.py` | ✅ **21 PASS / 0 FAIL** (gồm T9 `env -u TZ` + America/New_York) |
| `merge_park_orders_selfcheck.py` | ✅ PASS toàn bộ |

⇒ Không có regression từ `ae81bd47`. **Nhưng không selfcheck nào so 3 rail với nhau** — đó chính là
lý do §6 lọt hai lần. Đề xuất (ĐÃ VIẾT + ĐÃ CHẠY, **chưa** wire vào `run_selfchecks.sh`):
`mike/agents/Taylor/research/repin_park030_20260927/park_rail_consistency_selfcheck.py` → đích đề xuất
**`mike/bin/park_rail_consistency_selfcheck.py`**.
- Đọc GIÁ TRỊ của cả 3 rail (R1/R2 parse bằng **`ast`**, không regex — bài học `tz_anchor_gate.py` §16),
  so bằng số, `exit 1` khi lệch, **`exit 2` fail-CLOSED** khi không đọc được rail (không đoán).
- Chạy trên cây live **NGAY BÂY GIỜ: `rc=1`, in ra đúng `R1=0.3 R2=0.8 R3=0.3`** ⇒ cổng có sức phân giải
  thật, không phải báo động giả lý thuyết.
- `--selftest`: **6/6 mutation đúng kỳ vọng** — M0 ba rail đồng bộ ⇒ rc=0 (không fail bừa) · M1 ca thật
  27/09 (R2 lệch) ⇒ 1 · M2 ca thật 08-04 (R1 lệch) ⇒ 1 · M3 (R3 lệch) ⇒ 1 · M4 hằng số viết xuống dòng
  + comment ⇒ 1 (regex sẽ trượt) · M5 rail bị xoá ⇒ 2.

### 9. Caveat còn hiệu lực, không đổi bởi mục này

~~**FAIL-C vẫn vô hiệu**: log pin mới in `[edge-alloc] source=lag_edge_health.csv label_col=entry
rows=583` ⇒ **23,43% cũng là số đo TRÊN NHÃN LOOK-AHEAD 25 phiên**, y như 24,42%. Việc sinh lại
`data/lag_edge_health.csv` có `known_date` vẫn chờ người duyệt (mục (quater) §7).~~
→ **ĐÃ ĐÓNG 2026-09-27, xem mục (sexies)**: CSV sinh lại có `known_date`,
`asof_label_selfcheck.py` PASS 0 vi phạm, A/B một biến cho Δ = **−0,06pp CAGR / −0,2pp MaxDD**.
**23,43% SUPERSEDED làm anchor; anchor hiện hành = 23,37%** (mục (sexies)).

## 2026-09-27 (sexies) — ⭐ **RE-PIN R3 SẠCH NHÃN as-of + park 0,30** — FAIL-C ĐÓNG, look-ahead 25 phiên đã GỠ khỏi số pin — job `Taylor_20260927_094043`

> **Đây là số SẠCH đầu tiên của V2.4 trên CẢ HAI chiều cùng lúc**: (a) nhãn chuỗi edge-health
> causal (`known_date`, không còn đọc trước 25 phiên), (b) đúng knob park live 0,30. Mọi pin
> trước — kể cả 23,43% của mục (quinquies) — đo trên nhãn LOOK-AHEAD.

### 1. A/B MỘT BIẾN = NHÃN (không phải một biến nào khác)

**Cách dựng A/B và VÌ SAO nó đúng một biến.** Chân CONTROL trỏ `EDGE_HEALTH_CSV` vào file backup
`data/lag_edge_health.csv.bak_20260927_prefailc` (header cũ `entry,ret,mean12,win12,n12`, KHÔNG có
`known_date`) ⇒ engine `pt_v23_audit_2014.py:2064` rơi về `_eh_key="entry"`. Chân NEW để mặc định
⇒ đọc `data/lag_edge_health.csv` mới, `_eh_key="known_date"`.

Chọn cách này thay vì thêm biến `LAG_EDGE_LABEL` vì nó **không cần sửa một dòng code nào** —
`EDGE_HEALTH_CSV` đã tồn tại sẵn và tự khai trong comment là "non-canonical A/B input" — và vì
**đã verify độc lập rằng 5 cột số học của 2 file BYTE-IDENTICAL**:
`cut -d, -f1,3,4,5,6 lag_edge_health.csv` cho md5 **`d6ac4be1294cc26650af9b61ea20dd1e`** = md5 của
chính file backup. File mới md5 `dc4ce3a9bd35152c5a344a4fe90d0554`, n=5.488 (khớp báo cáo Mike).
⇒ khác biệt duy nhất CÓ THỂ xảy ra giữa 2 chân là NHÃN index. Engine byte-identical với commit pin
`ae81bd47` (`git diff ae81bd47..HEAD -- pt_v23_audit_2014.py` rỗng).

**CỔNG BẮT BUỘC — chân control tái lập pin hiện hành TUYỆT ĐỐI:**
ledger control md5 **`ff0d3a37d2ba682ca9b1244b2e36125d`** = **BYTE-IDENTICAL** với ledger pin
(quinquies) (`cmp` sạch, 16.633 dòng). ⇒ cổng qua, Δ đọc được.

Bằng chứng cổng FAIL-C đã hiệu lực, lấy từ log (trước đây log pin in `label_col=entry`):
```
ctl: [edge-alloc] source=lag_edge_health.csv.bak_20260927_prefailc label_col=entry      rows=583
new: [edge-alloc] source=lag_edge_health.csv                        label_col=known_date rows=583
```

### 2. Δ TÁC ĐỘNG THẬT — nhỏ, và làm số XẤU đi nhẹ (đúng chiều kỳ vọng khi gỡ look-ahead)

| Metric | CONTROL (`entry`, = pin quinquies) | **NEW (`known_date`) = PIN MỚI** | Δ |
|---|---|---|---|
| CAGR | 23,43% | **23,37%** | **−0,06pp** |
| Sharpe(252) | 1,88 | **1,88** | 0,00 |
| MaxDD | −14,4% | **−14,6%** | −0,2pp (xấu hơn) |
| Calmar | 1,63 | **1,60** | −0,03 |
| Final NAV | 688,77B | **684,52B** | −4,25B |
| IS (2014-19) | 20,07% | **20,00%** | −0,07pp |
| OOS (2020+) | 26,56% | **26,50%** | −0,06pp |
| band rebalances | 39 | 39 | 0 |

- `self-check 0 VND` **cả 2 chân**: BAL + LAG cash-flow identity = 0 VND, final-NAV identity = 0 VND;
  borrow-audit 0 VND (max gross BAL 1.000 / LAG 1.000 / combined 1.000).
- Recompute độc lập `extract_peryear.py` trên ledger NEW: FULL 23,37% · IS 20,00% · OOS 26,50%
  (khớp print engine).
- **Δ đồng đều IS và OOS** (−0,07 / −0,06pp) ⇒ không phải hiệu ứng tập trung một giai đoạn; edge
  KHÔNG rớt OOS.
- Ledger NEW md5 **`4707bcbeb7e801d49a4a851ffd91d5e7`**, 16.633 dòng:
  `data/v23_golive_audit_2014_now_matpostbull_shrink0_edge_etfliqcustompitg_park3-30_wtnamecap_advprice_exp_failc_new_univpit.csv`
  ✅ **HẬU KIỂM 2026-09-27 20:3x ICT — CANONICAL TÁI LẬP BYTE-IDENTICAL sau khi vá REGRESSION.**
  Bối cảnh: `27b4d92d` đã CLOBBER bản vá FAIL-C ở `pt_v23_audit_2014.py` (lấy cả file từ branch cắt
  trước bản vá) ⇒ nhãn look-ahead quay lại ĐÚNG file sinh anchor. Mike vá + merge `2b2f6a28`; job
  `Taylor_20260927_131635` chạy lại **nguyên văn lệnh pin** (`$DNA_PYEXE`, `BQ_LOCAL_CACHE=
  data/bq_cache_asof20260729_postrestate`, `BASKET_CA_SNAPSHOT`, `NAV_TOTAL_B=50 ETF_LIQ=custompitg
  BASKET_WT=namecap BASKET_SELECT=yieldcombo PARK_STATES=3:0.3 AUDIT_END=2026-06-19`) ra ledger
  **md5 `4707bcbeb7e801d49a4a851ffd91d5e7`, `cmp` SẠCH, 16.633 dòng** — Mike tự `md5sum` + `cmp` lại.
  Mọi chỉ tiêu KHỚP pin: 23,37% / 1,88 / −14,6% / 1,60 / 684,52B; `extract_peryear.py` độc lập cho
  FULL 23,37 / IS 20,00 / OOS 26,50; self-check 0 VND (BAL+LAG, final-NAV, borrow-audit); 39 band
  rebalance. Log engine in `label_col=known_date rows=583` ⇒ nhãn causal đã sống thật.
  ⚠️ **Lỗi ĐẶT TÊN phát hiện trong cùng lần chạy, ĐÃ VÁ**: tag `_etfcreatpit` (Mike thêm 19:4x theo
  §8) được cộng vào `_qs_tag` ở KHỐI PARSE CONFIG nên xuất hiện cho MỌI cấu hình, kể cả khi
  `ETF_LIQ != creation` — tức trục đó INERT. Hệ quả: chạy lại lệnh pin canonical sẽ ghi ra
  `..._advprice_etfcreatpit_univpit.csv` thay vì `..._advprice_univpit.csv` ⇒ **file pin canonical
  không được refresh** và checker ghim theo TÊN sẽ báo thiếu file. Ledger vẫn byte-identical nên
  đây thuần là tên. Vá: chỉ tag khi `ETF_LIQ == "creation"` (nhánh duy nhất đọc biến đó); kiểm bằng
  cách **exec chính khối code đó trên 9 tổ hợp** — `custompitg`/`off` × `pit`/`legacy` ⇒ KHÔNG tag,
  `creation` ⇒ tag đúng nhánh, giá trị sai ⇒ vẫn `SystemExit` ở cả 3 mức `ETF_LIQ`.

  ✅ **TÊN CANONICAL hoá 2026-09-27 17:3x ICT (user chọn phương án A)** — theo §8 coding_guidelines
  ("không ghi output thí nghiệm vào tên canonical", và ngược lại: **tên pin không được mang hậu tố
  `_exp_`**). Tên canonical của ledger anchor R3 từ nay là:
  `data/v23_golive_audit_2014_now_matpostbull_shrink0_edge_etfliqcustompitg_park3-30_wtnamecap_advprice_univpit.csv`
  — **BYTE-IDENTICAL** với bản `_exp_failc_new_` (cùng md5 `4707bcbe…`); bản `_exp_` GIỮ LẠI làm
  artifact A/B, không xoá. Trục cấu hình còn trong tên: `park3-30` (knob live), `advprice`
  (`LAG_ADV_BASIS=price`), `univpit` (`universe_pit`). Nhãn as-of causal `known_date` KHÔNG có hậu
  tố vì nó đã là **hành vi mặc định của engine** sau FAIL-C (§8: chỉ trục nào còn bật/tắt được mới
  cần tag).

  **Baseline tripwire `edge_wlag_gate_selfcheck.py` check G đã RETARGET sang tên canonical này.**
  Trước đó nó ghim `..._wtnamecap.csv` (mtime 2026-07-14 11:52, md5 `4d736d91…`) — sinh bởi engine
  TRƯỚC FAIL-C, nên nó ghim **chính nhãn look-ahead**: đo thật, baseline đó khớp `entry` **40/40**
  nhưng `known_date` chỉ **28/40**; ledger anchor hiện hành thì ngược lại — `known_date` **38/38**,
  `entry` **36/38**. ⇒ check G FAIL sau khi vá tồn dư FAIL-C là **bằng chứng ỦNG HỘ** bản vá.
  Sau retarget: **13/13 PASS**. Chống anti-pattern "sửa test cho vừa bản vá" — đã bắn mutation:
  đổi `key` về `"entry"` trong engine ⇒ check G **FAIL** (lệch đầu tiên 2017-09-01, 2017-11-30)
  ⇒ tripwire mới thực sự ghim nhãn causal, không vacuous. Bản `..._wtnamecap.csv` Jul-14 GIỮ trên
  đĩa (lịch sử), **không còn là baseline của bất kỳ cổng nào**.

**Số phiên cổng `w_lag_target` đổi giá trị giữa 2 chân — ĐO LẠI trên nhãn mới, không trích số cũ:**
**226 / 3.107 ngày allocator = 7,27%**, hướng gần đối xứng nhưng NGHIÊNG LÊN:
**133 ngày 0,50→0,65** và **93 ngày 0,65→0,50**. Khoảng lệch 2015-08-10 → 2025-12-12.
%thời gian ở 0,65: ctl 35,82% → new 37,11%; ở 0,50: ctl 56,42% → new 55,13%.
⚠️ Con số ~317/3.654 = 8,7% của lần đo trước KHÔNG so trực tiếp được — mẫu số khác (3.654 vs
3.107 ngày allocator thật). Dùng 226/3.107 làm số hiện hành.

### 3. Bootstrap (`bootstrap_nav.py`, cơ sở LỊCH) trên ledger pin MỚI
3.106 phiên = 12,460 năm lịch (249,3 obs/năm), block 21 phiên, B=4.000, seed 12345.

| | ACTUAL | median | **5th-pct** | 95th |
|---|---|---|---|---|
| CAGR | 23,4% | 23,4% | **15,5%** | 31,9% |
| Sharpe | 1,81 | 1,81 | 1,26 | 2,35 |
| MaxDD | −14,6% | −16,4% | **−25,2%** | −11,7% |

P(CAGR<0)=0,0% · P(CAGR<10%)=0,2% · P(Sharpe<1,0)=1,0% · P(MaxDD<−30%)=**1,1%** · P(MaxDD<−40%)=0,0%.
Stationary bootstrap (mean L=21) đối chứng: CAGR 5th **15,3%** / DD 5th **−24,9%**.
**Neo sizing cho Spyros: DD −25,2%** (từ −25,1% @nhãn cũ — thực tế KHÔNG đổi neo, lệch 0,1pp).
Log: `research/failc_ab_20260927/bootstrap_failc_new.log`.

### 4. DSR / PBO Annex trên ledger pin MỚI (cùng manifest ghim 68 file)

`DSR_R3_CSV=<ledger NEW>` · `DSR_FAMILY_MANIFEST=mike/research/dsr_family_manifest_20260927/man_2026_07_recon.json`.

- R3: per-day Sharpe **0,11465 → ann-SR 1,810** (từ 1,815 @nhãn cũ); skew −0,1121; kurtosis 8,0443
  (excess 5,0443). **DSR = 1,0000** ở N_csv=68, N_reg=120 và N_reg=200 ⇒ **KHÔNG red flag** (≥0,95).
- Trial Sharpe dispersion (N_csv=68): mean ann-SR 1,688 · sd 0,145.
- **PBO(68) = 0,2085 — KHÔNG ĐỔI** (by-construction: CSCV chạy trên HỌ TRIAL 68 file; ledger R3
  không thuộc họ nên đổi nhãn/park không dịch PBO). Số pin của V2.4 vẫn là **PBO(68)=0,2085**.
- Log: `research/failc_ab_20260927/annex_failc_new.log`.

### 5. Lệnh pin (chép nguyên văn)

Runner `mike/agents/Taylor/research/failc_ab_20260927/run_leg.sh` — copy nguyên env của pin
(quinquies), **không đổi biến nào**; chân NEW không set `EDGE_HEALTH_CSV`:
```
$DNA_PYEXE=/home/trido/thanhdt/wc_venv/bin/python · BQ_LOCAL_CACHE=data/bq_cache_asof20260729_postrestate
BQ_CACHE_THREADS=1 · BASKET_CA_SNAPSHOT=data/snapshots/corp_action_share_20260927.parquet
BASKET_OSHARES_STEP mặc định (exdate) · NAV_TOTAL_B=50 ETF_LIQ=custompitg BASKET_WT=namecap
BASKET_SELECT=yieldcombo PARK_STATES="3:0.3" AUDIT_END=2026-06-19
pt_v23_audit_2014.py v23a none postbull 0 edge
```
Chân CONTROL: thêm đúng `EDGE_HEALTH_CSV=$WC/data/lag_edge_health.csv.bak_20260927_prefailc`.
Log: `research/failc_ab_20260927/failc_{ctl,new}.log`.

### 6. Bảng SUPERSEDED — anchor production đổi theo nhãn as-of

| Đại lượng | Số cũ (nhãn LOOK-AHEAD `entry`) | **Số production từ 2026-09-27 (sexies)** |
|---|---|---|
| R3 CAGR | 23,43% @park 0,30 (quinquies) | **23,37%** |
| R3 Sharpe | 1,88 | **1,88** |
| R3 MaxDD | −14,4% | **−14,6%** |
| R3 Calmar | 1,63 | **1,60** |
| R3 Final NAV | 688,77B | **684,52B** |
| R3 IS / OOS | 20,07% / 26,56% | **20,00% / 26,50%** |
| ledger md5 | `ff0d3a37…` | **`4707bcbe…`** |
| bootstrap 5th CAGR / DD | 15,6% / −25,1% | **15,5% / −25,2%** |
| ann-SR (annex) | 1,815 | **1,810** |
| DSR / PBO(68) | 1,0000 / 0,2085 | **1,0000 / 0,2085** (không đổi) |

**23,43% SUPERSEDED làm anchor** — giữ làm lịch sử. Lý do supersede: đo trên nhãn look-ahead 25
phiên (`label_col=entry`), KHÔNG phải sai mô hình hay sai knob.

### 7. FAIL-C ĐÓNG

CSV production đã sinh lại có `known_date` (Mike thực hiện, user cho phép 16:37 ICT 27/09);
`bin/asof_label_selfcheck.py` **PASS vi_pham=0, som_toi_da=0** trên chuỗi thật (bản cũ FAIL
5.488/5.488, sớm 25 phiên); Δ pin = **−0,06pp CAGR / −0,2pp MaxDD / −0,03 Calmar / −4,25B NAV**.
⇒ khối 🚨 "FAIL-C còn vô hiệu" trong `kb/KNOWLEDGE.md` + `kb/canonical.md` GỠ (xem `.proposed`).

### 8. Tồn dư PHÁT HIỆN TRONG JOB NÀY (không đổi Δ, cần xử lý riêng)

- **`deploy_golive_dt5g_v4/golive_recommend_v23.py:293-294` (đường LIVE) VẪN index trên `entry`** —
  `parse_dates=["entry"]` / `set_index("entry")`. Đã verify EMPIRIC là **benign hôm nay**: live
  luôn lấy dòng CUỐI nên cả 2 nhãn cho **cùng** `mean12 = −0,605%` as-of 2026-09-27 ⇒ cùng
  `w_LAG = 0,50`; và `parse_dates=["entry"]` đọc file mới KHÔNG lỗi (cột thừa bị bỏ qua, 5.488
  dòng). Nhưng nhãn `entry` làm `asof` báo cáo TRẺ hơn thực tế 25 phiên. Nên đổi sang `known_date`
  cho nhất quán — **không gấp, không ảnh hưởng số**.
- **`edge_health_monitor.py:188` tính `neg_streak` bằng `resample` trên nhãn `entry`**, không phải
  `known_date` ⇒ một tháng bị khai "âm" khoảng 25 phiên TRƯỚC khi đọc được. Đo thật: trên `entry`
  streak = **2** (2026-07, 2026-08); trên `known_date` chỉ **1** (2026-09). ⇒ ngưỡng hành động
  `neg_streak ≥ 3` sẽ chạm sớm hơn ~1,2 tháng so với đúng. Cùng lớp lỗi FAIL-C, ở call-site khác.

## 2026-09-27 — SINH LẠI 16 `*_screen.py` sau khi sửa chiều sort "8L top-25" (job `Taylor_20260927_131720`)

**Nền:** merge `ec9750f2` sửa `sort_values(["rating","tv"], ascending=False).head(25)` →
`ascending=[True, False]`. `fa_ratings_8l.rating` là thang 1–5 kiểu xếp hạng tín nhiệm (1 = tốt
nhất), nên bản cũ lấy đúng **25 mã XẤU NHẤT** rồi gọi là "8L top-25". Mọi số "orthogonality vs 8L
top-25" đã pin trong registry TRƯỚC mục này đều là **SỐ THEO BUG** — 18 dòng đã được sửa tại chỗ
và đánh dấu `[SỬA 2026-09-27 · cũ … = SỐ THEO BUG chiều sort]`.

**Chạy lại:** `$DNA_PYEXE <file>_screen.py` cho đúng 16 file, từ `WorkingClaude/`. 16/16 rc=0.
50 artifact bị ghi đè đã backup sang `<path>.bak_20260927_prescreenfix` (registry cũ:
`data/results_registry.md.bak_20260927_prescreenfix`). Runner + log + control-leg:
`mike/agents/Taylor/research/screen_regen_20260927/`.

**Control leg (bắt buộc để quy kết đúng nguyên nhân):** 16 screen được copy sang sandbox
`research/screen_regen_20260927/ctrl/` với ĐÚNG 1 phép thay `[True, False]` → `False` (tái lập
bug), `data/` symlink về cache THẬT, chạy trên CÙNG cache ngày 2026-09-27. Kết quả:

- **34/34 file `*_monthly.csv` GIỐNG HỆT giữa nhánh BUG và nhánh FIX.** Chiều sort chỉ ảnh hưởng
  **số đo orthogonality**, KHÔNG ảnh hưởng chọn rổ / NAV / CAGR / Sharpe / DD của bất kỳ screen nào.
  ⇒ mọi kết luận hiệu suất (GO/NO-GO, CAGR, DD) của 16 screen **KHÔNG đổi**.
- 18/34 CSV khác so với bản `.bak` chỉ vì backup là artifact tháng 6–7 còn cache nay đã chạy tới
  2026-09-25 — **vintage dữ liệu, không phải sort fix**. 16/34 (các screen đã chạy lại 17:52 cùng
  ngày) giống hệt bản `.bak`, đúng như dự đoán của control leg.

**Delta thuần do sort fix (cùng cache, BUG → FIX):**

| screen | khoá | BUG | FIX | Δ |
|---|---|---|---|---|
| tech | basket_vn/ortho_8l | 0.0 | **83.3** | +83.3 |
| steel_buildmat | spec/ortho_8l | 0.0 | **73.2** | +73.2 |
| pharma | ortho_8l | 0.0 | **69.0** | +69.0 |
| fnb | fmcg/ortho_8l | 0.0 | **68.8** | +68.8 |
| bank_compounder | overlap_8l_top25 | 4.9 | **64.1** | +59.2 |
| aviation | infra/ortho_8l | 0.0 | **53.4** | +53.4 |
| logistics_port | port/ortho_8l | 0.0 | **37.1** | +37.1 |
| fertchem_rubber | fert/ortho_8l | 7.5 | **33.1** | +25.6 |
| fertchem_rubber | chem/ortho_8l | 0.0 | **25.6** | +25.6 |
| compounder | overlap_8l_top25 | 4.0 | **25.8** | +21.8 |
| retail_compounder | overlap_8l_top25 | 0.0 | **21.1** | +21.1 |
| fertchem_rubber | rubber/ortho_8l | 0.0 | **6.7** | +6.7 |
| logistics_port | ship/ortho_8l | 1.6 | **2.3** | +0.7 |
| energy | util/ortho_8l · renew/ortho_8l | 0.0 · 1.6 | **0.0** · **0.0** | 0.0 · −1.6 |
| tech | basket_lit/ortho_8l | 0.0 | **0.0** | 0.0 |
| textile | ortho_8l | 2.0 | **1.0** | −1.0 |
| fnb | seafood/ortho_8l | 2.4 | **0.0** | −2.4 |
| securities | ortho_8l | 6.9 | **4.5** | −2.4 |
| steel_buildmat | cement/ortho_8l | 4.8 | **0.0** | −4.8 |
| re_compounder | orthogonality/vs_8l_top25 | 8.7 | **0.5** | −8.2 |
| livestock | ortho_8l | 11.7 | **0.0** | −11.7 |
| construction | ortho_8l | 16.7 | **0.0** | −16.7 |
| energy | oilsvc/ortho_8l | 29.1 | **5.0** | −24.1 |
| steel_buildmat | steel/ortho_8l | 20.0 | **0.0** | −20.0 |

Mọi số `vs custom30V` **không đổi** (kiểm: re_compounder `vs_custom30v` 19.1 ở cả hai nhánh) —
đúng như kỳ vọng, chỉ nhánh 8L bị chạm.

**Hệ quả nghiên cứu (đây mới là phần quan trọng, không phải con số):**
- **7 screen từng được ghi là "trực giao với 8L" thật ra TRÙNG 21–83%**: tech G_VN 83.3, steel SPEC
  73.2, pharma 69.0, fnb FMCG 68.8, bank_compounder 64.1, aviation INFRA 53.4, logistics PORT 37.1
  (+ compounder 25.8, retail 21.1, fertchem CHEM 25.6 / FERT 33.1). Luận điểm "sleeve này bổ sung
  alpha MỚI, không lặp 8L" **KHÔNG còn được suy ra** cho các sleeve đó.
- Chiều ngược cũng có thật: 6 screen **trực giao HƠN** so với số cũ (construction 16.7→0.0, steel
  STEEL 20.0→0.0, energy OILSVC 29.1→5.0, livestock 11.7→0.0, re_compounder 8.7→0.5, cement
  4.8→0.0). Đây là các sleeve chu kỳ/chất lượng thấp: rổ cũ (25 mã rating 4–5) chính là nhóm chúng
  trùng; rổ đúng (rating 1–2) thì không.
- Vì CSV/NAV không đổi, **không có kết luận GO/NO-GO nào bị lật** — cái bị lật là lý do "đáng giữ
  vì trực giao".

**Rổ "8L top-25" cũ vs mới (146 kỳ rebal 2014-01-27 → 2026-09-25, script
`research/screen_regen_20260927/top25_inout.py`, tái lập độc lập đúng biểu thức của screen):**
- rating trung bình rổ: **4.504 (bug) → 1.252 (đúng)**; overlap trung bình **0.01/25**;
  **145/146 kỳ hai rổ RỜI NHAU HOÀN TOÀN**.
- Vào nhiều nhất: VNM 146 kỳ, MBB 120, FPT 118, VCB 110, BMP 107, HDB 99, ACB 97, VCS 96, GAS 95,
  SAB 93, DHG 91 (178 mã khác nhau).
- Ra nhiều nhất: HAG 116, SBT 110, EIB 96, STB 93, HSG 92, CII 91, MSN 90, NKG 86, VIC 83, NVL 78
  (192 mã khác nhau).
- Rổ CŨ chứa 8 mã trong danh sách **BANNED vĩnh viễn** (GEG, HSG, HVN, KSF, NKG, NVL, PC1, VVS) —
  tự nó là dấu hiệu rổ sai chiều.
- Kỳ cuối 2026-09-25 (n=192 mã ADV≥1 tỷ): CŨ `APS CEO CII DCL EIB EVS GEX HAG HTN IDJ KDH MSN NLG
  NVL PDR PVD PVS SBT SHS SSB STB TCO VC3 VIC VPI` → MỚI `ACB ACV BVH CTG FPT GAS GMD GVR HAH IDC
  MBB MBS MCH NNC PNJ PVT SSI TCB TLG TOS VCB VHM VIX VNM VRE`.

**Cảnh báo dùng lại:** mọi phân tích/dispatch trích số "trực giao 8L" từ registry với ngày TRƯỚC
2026-09-27 mà không có dấu `[SỬA 2026-09-27]` là đang đọc số theo bug.

---

## 2026-09-28 (septies) — ⭐ **R3 CHUYỂN SANG PIN DẢI 2 SỐ: `pin0%` (SÀN) … `pin1M` (TRẦN)** — user chốt 2026-09-28 08:02 ICT

> **ĐỔI QUY ƯỚC ĐO, KHÔNG ĐỔI MÔ HÌNH.** Park giữ **0,30**, knob live không đụng, `trading_rules.json`
> và cả 3 rail KHÔNG đổi. Thay đổi duy nhất: bỏ chỗ dựa vào MỘT giả định lãi tiền nhàn rỗi.
> Chỉ đạo user: *"Đồng ý giữ lại parking tỉ lệ 0.3. Tiền mặt thì neo theo lãi suất huy động 1 tháng"*
> (23:58 ICT 27/09) và *"Nên áp dụng bản pin 2 con số cho dễ hình dung. Cần note rõ pin0%, và pin1M
> để có ngưỡng sàn và trần"* (08:02 ICT 28/09).

### 1. Hai số pin — CẢ HAI đều chính thức, không cái nào SUPERSEDE cái nào

| Đại lượng | **`pin0%` = NGƯỠNG SÀN** (tiền nhàn rỗi 0%/năm) | **`pin1M` = NGƯỠNG TRẦN** (huy động 1M Big-4, mọi đồng) |
|---|---|---|
| CAGR | **23,37%** | **25,71%** |
| Sharpe(252) | 1,88 | 2,06 |
| MaxDD | −14,6% | −14,0% |
| Calmar | 1,60 | 1,83 |
| Final NAV | 684,52B | 864,86B |
| IS 2014-2019 | 20,00% | 22,47% |
| OOS 2020+ | 26,50% | 28,71% |
| Bootstrap DD 5th | −25,2% | −23,6% |
| Bootstrap CAGR 5th | 15,5% | 17,8% |
| P(DD<−30%) | 1,1% | 0,5% |
| DSR | 1,0000 | 1,0000 (N=4/120/200) |
| ledger md5 | `4707bcbeb7e801d49a4a851ffd91d5e7` | `bcd0469f42c2f76937a6ebb10aae9b40` |
| self-check | 0 VND | 0 VND |

Cửa sổ 2014-01-02 → 2026-06-19 (12,46y), NAV 50B, `PARK_STATES=3:0.3`. OOS > IS ở mọi chiều ở cả
hai chân. Quy đổi thực tế (− 1,5pp phí/slippage/thuế): **~21,9% … ~24,2%**.

### 2. ⚠️ NEO SIZING DD = **−25,2%** (đầu SÀN), KHÔNG dùng −23,6%
Sizing phải đứng ở cận xấu. Đầu trần cho DD mỏng hơn 1,6pp chỉ vì giả định tiền nhàn rỗi sinh lời
đều — không được dùng nó để nới rủi ro. **Neo sizing thực tế KHÔNG ĐỔI so với trước 28/09.**

### 3. Cách đọc dải — bắt buộc trích kèm quy ước
- `pin0%` = không đồng tiền nhàn rỗi nào sinh lời. Sàn thật, nhưng phi thực tế theo chiều bi quan.
- `pin1M` = MỌI đồng nhàn rỗi hưởng đủ lãi kỳ hạn 1 tháng, kể cả tiền ra vào trong tháng. Trần
  thật, phi thực tế theo chiều lạc quan — vì gửi kỳ hạn mà rút trước hạn thì hưởng 0%.
- Chênh **+2,34pp** giữa hai đầu: **2,05pp (87,8%) là SỐ HỌC TRỰC TIẾP** (tiền nhàn rỗi trung bình
  46,4% NAV, trước trả 0% nay trả ~3,5%/năm), chỉ **0,285pp là đường giao dịch** — nằm DƯỚI sàn
  nhiễu đường đi 0,46pp đo ở W2b ⇒ không phân biệt được với nhiễu.
- 🚫 **KHÔNG đọc +2,34pp là "chiến lược tốt lên"**. Đây là đổi thước đo, áp đều cho mọi phương tiện.
- 🚫 Dải này KHÔNG mở lại câu hỏi xếp hạng phương tiện park (W2b: engine không đủ sức phân giải).

### 4. Điểm THẬN TRỌNG trong dải — chân `dep1m_21s` (job `Taylor_20260928_010454`)
Mô hình ngữ nghĩa *rút trước hạn = 0%*: chỉ trả lãi cho phần tiền ĐÃ nằm im ≥21 phiên tính đến
ngày đó, không truy lĩnh 21 phiên đầu.

| Chân | CAGR | Sharpe | MaxDD | Calmar | Final NAV | Tiền đủ tuổi / tiền nhàn rỗi |
|---|---|---|---|---|---|---|
| `21s` **FIFO — CHÂN PIN** (luật định trước) | **25,24%** | 2,03 | −14,4% | 1,75 | 825,92B | 51,3% |
| `21s` LIFO (độ nhạy) | 24,95% | 2,00 | −14,4% | 1,73 | 802,45B | 57,0% |

Cả hai NẰM TRONG dải 23,37…25,71 ✅. IS(2014-19) 21,39% / OOS(2020+) 28,92% — OOS > IS ở cả 4 chân,
đúng như kỳ vọng cho một hiệu ứng SỐ HỌC (không phải edge tín hiệu).

⚠️ **ĐÍNH CHÍNH NHÃN — đây là ĐIỂM THẬN TRỌNG, KHÔNG phải "điểm thực tế"** (quant-skeptic
2026-09-28 02:18Z, killer objection). Lập luận cũ *"không truy lĩnh vì truy lĩnh = nhìn trước"*
**SAI**: trả 21 phiên lãi vào phiên 22 cho một kỳ hạn mà lô tiền ĐÃ đi hết là NHÂN QUẢ — đó đúng
là cách sổ tiết kiệm 1 tháng quay vòng trả. Engine hiện trả 0 cho kỳ đầu rồi trả THEO NGÀY từ đó
⇒ với lô sống n≥21 phiên nó trả `n−21` ngày thay vì `21·floor(n/21)` ngày ⇒ **trả THIẾU 1–21 ngày
mỗi lô đáo hạn**. Hệ quả: số trung thực với luật user chốt nằm **strictly trong (25,24%; 25,71%)**;
25,24% là cận dưới thận trọng của chính nó, KHÔNG phải điểm ước lượng tốt nhất.

⚠️ **Phần ĐƯỜNG ĐI của chân pin = 0,758pp = 1,6× sàn nhiễu 0,46pp** (phân tách `overlay_21s.py`,
cùng công thức đã CONFIRMED ở `w2b_overlay.py`): tổng +1,873 = số học +1,116 + đường đi +0,758.
⇒ **điểm giữa KÉM CHẮC hơn hai đầu dải** (pin1M có đường đi 0,295pp, DƯỚI sàn) — đọc là "gần đầu
trần", KHÔNG đọc như một con số chính xác.

⚠️ **Engine KHÔNG xếp hạng được FIFO vs LIFO.** Chiều SỐ HỌC đơn điệu ĐÚNG (LIFO +1,191pp >
FIFO +1,116pp, khớp tiền đủ tuổi 57,0% > 51,3%) nhưng thứ tự CAGR ĐẢO HẲN (FIFO 25,24% >
LIFO 24,95%) — toàn bộ đảo chiều nằm ở phần đường đi, chênh 0,289pp DƯỚI sàn nhiễu. FIFO được pin
vì là **luật định trước** + thận trọng ở chiều carry, KHÔNG phải vì nó đo cao hơn.

Ngữ nghĩa engine (khớp chỉ đạo user 08:02 ICT 28/09): lô sinh ra ở tuổi 0, lần đầu được trả ở
phiên 22; tiền tiêu trước phiên 22 tự động hưởng 0%; lãi đã trả KHÔNG nhập gốc (tự già lại từ 0);
`cash<0` xoá sổ tuổi. **Mutation M6 giết một khe hở THẬT**: đối soát sổ tuổi 1 lần/phiên cho phép
dòng ra phiên t triệt tiêu dòng vào phiên t+1 ⇒ tiền ĐÃ TIÊU vẫn sinh lãi (>240 triệu VND) — nay
đối soát **2 lần/phiên**.

Cổng: self-check 0 VND (tiền + NAV identity, cả 2 book, cả 2 chân); `idle_cash_age_selfcheck.py`
50 assertion PASS / **11/11 mutation bị giết**, skeptic tự chạy lại dưới TZ mặc định + UTC; 4/4 md5
khớp; chân control `ctrl2` md5 `4707bcbe…` **byte-identical** với pin R3 (sexies).
**quant-skeptic CONFIRMED (medium) 2026-09-28 02:18Z**, 8/8 check pass — "medium" vì verdict có
ĐIỀU KIỆN: phải đổi nhãn trước khi ghi canonical (đã làm ở mục này).

**Còn mở, skeptic đề xuất, CHƯA chạy (cần user duyệt):** (a) chân "TRẢ KHI ĐÁO HẠN" — credit 21
phiên lãi tại mỗi mốc 21 phiên của lô, 0 cho kỳ dở — đây mới là số trung thực với luật user,
kỳ vọng rơi giữa 25,24% và 25,71%; (b) độ nhạy `IDLE_CARRY_MIN_AGE ∈ {20, 22, 23}` (tháng thật có
22-23 phiên) để chứng minh pin đứng trên một cao nguyên, không phải một điểm.

**Neo sizing DD GIỮ NGUYÊN −25,2%** (đầu SÀN của dải). Chân này KHÔNG đụng neo.

### 4b. Chân TRẢ KHI ĐÁO HẠN — điểm TRUNG THỰC của luật user (job `Taylor_20260928_050623`)
Chạy theo đúng đề xuất quant-skeptic: mỗi lô, tại MỖI mốc 21 phiên tuổi của chính nó, được credit
đúng 21 phiên lãi PIT; kỳ DỞ DANG ⇒ 0% (cưỡng chế bằng cấu trúc). Knob `IDLE_CARRY_PAY_MODE=
daily|maturity`, **mặc định `daily`** nên mọi chân đã pin tái lập nguyên trạng.

| Chân | CAGR | Sharpe₂₅₂ | MaxDD | Calmar | Final NAV | IS / OOS | Lãi trả |
|---|---|---|---|---|---|---|---|
| `mat` FIFO (điểm trung thực) | **25,34%** | 2,03 | −14,1% | 1,79 | 833,72B | 21,79 / 28,64 | 36,018B |
| `mat` LIFO (độ nhạy) | 25,42% | — | −14,1% | 1,81 | 840,65B | 21,90 / 28,71 | 38,086B |

✅ **25,34% nằm STRICTLY trong (25,24%; 25,71%)** đúng như skeptic suy luận. Tổng lãi đơn điệu
đúng kỳ vọng: **28,072B** (daily) < **36,018B** (maturity) < **51,576B** (không gate).

⚠️ **Sharpe: bảng trên dùng `sharpe_252` (quy ước của anchor) = 2,03.** Báo cáo gốc in 2,02 =
`sharpe_spy`. Trích số phải nói rõ quy ước — hai quy ước cho hai số khác nhau trên CÙNG một chân.

**PHÁT HIỆN PHỤ, quan trọng hơn con số:** đổi sang quy ước ĐÚNG làm phần **SỐ HỌC TĂNG**
(+1,116 → **+1,520pp**) nhưng phần **ĐƯỜNG ĐI GIẢM** (+0,758 → **+0,448pp**, **RƠI XUỐNG DƯỚI**
sàn nhiễu 0,46pp), hai chiều gần triệt tiêu nhau ⇒ CAGR chỉ +0,10pp. Hệ quả: **cảnh báo "đường đi
1,6× sàn nhiễu" ở §4 KHÔNG còn áp dụng cho chân maturity** — chân trung thực lại CHẮC hơn chân
thận trọng. Tổng: +1,968 = +1,520 (số học) + 0,448 (đường đi), 77,2% là số học.

**DISPOSITION — GIỮ 25,24% làm số chính, KHÔNG re-pin:** chênh +0,10pp = **1/5 sàn nhiễu**, trong
khi 25,24% là cận dưới ĐÃ qua verify và sizing phải đứng ở cận xấu. 25,34% ghi ở đây làm điểm
trung thực để tham chiếu, KHÔNG thay anchor. Dải `pin0%`…`pin1M` KHÔNG đổi; neo sizing DD vẫn −25,2%.

Cài đặt (để tái lập): lô 4 trường `[tuổi, tiền, accrued, term_days]`; `accrued` = **TỔNG rate/252**
(rate-SUM, KHÔNG phải số ngày, KHÔNG phải bình quân) ⇒ chính xác dưới lãi suất PIT biến thiên,
không có xấp xỉ nào phải khai. `term_days` đếm theo số phiên ĐÃ ACCRUE, không theo tuổi lô (lô sinh
ở reconcile 6z lệch 1 phiên). Thứ tự trong phiên: **reconcile → mature → accrue** (mature TRƯỚC
accrue ⇒ trả ở phiên tuổi==21, đúng phiên daily trả lần đầu; mutation M12 giết thứ tự ngược).

⚠️ **Vẫn còn thận trọng ở biên** (skeptic nêu, đều dưới sàn nhiễu và đều đẩy về phía AN TOÀN): lô
bị tiêu đúng phiên kỷ niệm thì trả 0; rate thả nổi theo rate-SUM thay vì khoá tại lúc mở kỳ.

**quant-skeptic CONFIRMED (high) 2026-09-28 06:11Z, 8/8 check, killer_objection = không có đòn nào
vô hiệu hoá claim.** Skeptic tự tái lập độc lập TOÀN BỘ: CAGR/DD/NAV/IS/OOS/lãi/2.026 phiên trả +
cả 4 chân min_age + overlay + selfcheck. Kiểm biên riêng của skeptic: **mọi khoản trả ≤ tiền phiên
trước × tổng rate 21 phiên PIT, 0/2.026 vi phạm**.

### 4c. Độ nhạy `IDLE_CARRY_MIN_AGE` — chân pin đứng trên CAO NGUYÊN, không phải một điểm
FIFO, chế độ trả THEO NGÀY (đúng chế độ của chân pin 25,24%) ⇒ A/B chỉ đổi 1 biến.

| `min_age` | 20 | **21 (PIN)** | 22 | 23 |
|---|---|---|---|---|
| CAGR | 25,35% | **25,24%** | 25,22% | 25,21% |
| Δ vs 21 | +0,11pp | — | −0,02pp | −0,03pp |
| Tổng lãi | 29,019B | 28,072B | 27,072B | 26,122B |

**Biên độ toàn dải 20→23 = 0,14pp = 30% sàn nhiễu 0,46pp**; chênh lớn nhất (+0,11pp ở min_age=20)
cũng dưới MDE một-chân 0,4pp ⇒ **không phân biệt được**. Đơn điệu, KHÔNG có vách; Sharpe bất động
2,02 cả 4 chân, MaxDD trôi ≤0,1pp ⇒ không chân nào đổi tính chất rủi ro. Độ dốc ~0,03pp/phiên ở
phía ngưỡng cao; bước 20→21 dốc hơn vì ở ngưỡng thấp một phiên giải phóng nhiều tiền hơn.

🚫 **KHÔNG chứng minh 21 là TỐI ƯU** — chỉ chứng minh **việc CHỌN trong 20-23 không quan trọng**
(mệnh đề mạnh hơn "tối ưu" cho mục đích pin). 🚫 **KHÔNG mở rộng ra ngoài 20-23**: ngưỡng rất thấp
tiến về `pin1M` 25,71%, rất cao tiến về `pin0%` 23,37% — cao nguyên chỉ được đo trong khoảng CÓ
NGHĨA VẬT LÝ (số phiên thực của một tháng).

⚠️ **6 chân mới (4 min_age + 2 maturity) LÀM TĂNG N của DSR/PBO.** Chân nào được đưa vào registry
như một **ỨNG VIÊN** (không phải một CẬN) thì **phải tính lại DSR/PBO với N mới** — hiện cả 6 chỉ
đứng ở vai trò độ nhạy/tham chiếu nên chưa tính lại.

⚠️ **BẪY MỚI — md5 ledger phụ thuộc CẢ dòng văn xuôi `META,cash_identity`.** Lần chạy control đầu
lệch md5 CHỈ vì 1/16.821 dòng văn xuôi mô tả vừa được viết lại; 3.107 DAILY + 9.015 TX + 37 METRIC
+ 13 ANNUAL giống hệt (md5 sau khi bỏ dòng đó: `67b1cfab` cả hai). ⇒ **sửa comment mô tả một chân
ĐÃ PIN cũng phá md5 pin** — muốn tái lập đúng thì phải giữ nguyên byte cả phần văn xuôi.

Cổng đã qua (cả 4b + 4c): self-check 0 VND (tiền + NAV identity) mọi chân, cả 2 book · control
`rp_ctrl3` md5 `4707bcbe…` **byte-identical anchor R3** · control đường daily `rp_21sfifo_re2` md5
`d73f983d…` **byte-identical chân pin** (chứng minh không làm hỏng chân đã pin) ·
`idle_cash_age_selfcheck.py` **104 assertion PASS / 18-18 mutation bị giết** (từ 50/11, thêm 7
mutation cho maturity) qua 4 TZ + `env -u TZ` · §8 hậu tố `_mat` / `_20sfifo` / `_22sfifo` /
`_23sfifo` vào tên file, **0 CSV đã pin bị ghi đè**.

### 5. Nguồn lãi suất + giới hạn phải mang theo `pin1M`
- Chuỗi: `mike/agents/Taylor/research/idle_cash_proxy_20260927/fiinprox_deposit_1m_big4_monthly_2019_2026.csv`
  — huy động 1 tháng, khách cá nhân, BQ Big 4, 92 tháng 2019-02→2026-09, chụp ngày 15. Mean áp
  thực tế 3,501%/năm (min 1,600 / max 4,975).
- **53/150 tháng cửa sổ là SỐ DỰNG LẠI**, không phải số công bố: trước 2019-02 route FiinPro trả
  HTTP 500. Cầu = NHNN 12M-thấp − 2,525pp (median trên 90 tháng overlap, corr +0,619).
  Liên ngân hàng 1M **KHÔNG bắc cầu được** (corr −0,141, sd 2,47) — đã loại có bằng chứng.
- Băng bất định của cầu (p25 −3,400 / p75 −2,300) chỉ làm CAGR xê dịch **0,181pp** — dưới sàn nhiễu
  ⇒ số pin không nhạy với lựa chọn offset.
- Chân đối chứng KHÔNG cần bắc cầu (2019-03→2026-06, 0 tháng dựng lại): carry vẫn +2,00pp, 99,1%
  là số học ⇒ đoạn dựng lại không bịa ra hiệu ứng.
- ⚠️ **Upstream FiinPro-X đã HẾT HẠN 28/09/2026** — không kéo lại được. Đoạn NHNN 12M-thấp
  2011-01→2025-10 (xương sống của cầu) **chưa có nguồn thứ hai xác minh**.
- ⚠️ Đây là lãi tiền gửi **thị trường**, KHÔNG phải carry Trứng vàng DNSE thật (8,543%/năm).

### 6. Cổng đã qua
Chân control `IDLE_CARRY_TIER=off` tái lập ledger anchor **byte-identical** (`4707bcbe…`, cmp sạch)
⇒ mọi Δ là của riêng quy ước carry. self-check 0 VND cả hai chân. PBO 0,1258 (họ N=14); PBO 0,5000
trên họ N=4 là **giá trị thoái hoá** (4 chân gần cộng tuyến, corr 0,988–0,99998), không phải bằng
chứng overfit. **quant-skeptic CONFIRMED (high) 2026-09-27 18:18Z**, 8/8 check pass, tự tái lập
toàn bộ số + chạy lại selfcheck 102 assertion / 15 mutation.

Tái lập: `mike/agents/Taylor/research/repin_dep1m_20260928/run_leg.sh` + REPORT.md §8.
Code: branch `research/repin-dep1m-2709`, commit `d3c37631`; artifact mike `4cd4c3ea`.

## 2026-09-29 — `close_repair.py::_band_lifted_suspect` tolerance = 1 tick, capped tại `TOL` (0,3%) — job `Taylor_20260929_050059` (Việc C) + `Taylor_20260929_071902` (round 2, cap)

no_ledger: data-repair guard LATENT (0 ảnh hưởng tỉ suất đã công bố, xem blast-radius dưới), không
phải một backtest CAGR/Sharpe/Calmar/MaxDD cần ledger CSV pin theo §8 — số ở đây là đếm ca
(681/400/281/227/454) tái lập trực tiếp bằng script `price_xcheck_cum_band_breach.py`, không đi
qua `bin/pin_ledger.py`.

Không phải số backtest cần pin theo §8 (data-repair guard LATENT, không phải tỉ suất công bố) —
ghi ở đây theo đề xuất quant-skeptic để giữ dấu vết breakdown/blast-radius có thể tái lập, không
phải một R3-style anchor.

**681 ca `ffill_cum_band` PRE-FIX** (`price_xcheck_cum_band_breach.py`, cửa sổ event
2025-01-01..2026-09-15 / bar 2024-11-15..2026-09-20, 2038 events × 346.160 bar, 1587 cặp
(ticker,ex) ứng viên) = **400 chained** (Price lặp nguyên phiên trước — ffill thật, không liên
quan tolerance) + **281 band-mismatch** (Price đổi nhưng ngoài band đã lift — ứng viên rounding).
Trong 281 đó: cao nguyên sạch tại ≤1 tick (**227/281 = 80,8%**, ca kế tiếp đã nhảy lên 1,20 tick).

**Bước 1 (commit `46eb2540`) — tolerance đổi từ `1e-9` tương đối sang 1 tick tuyệt đối
(`trading_bot.vn_market.tick_size`)**: 227 ca flip refused→computable, 0 ca lật ngược, **681→454**.
0/227 chạm ticker×window của cả 2 sổ paper đang sống (AlphaLens FPT/ACB/MBB/HDB
2026-07-01..2026-09-30; DC-book ACB/MBB/TCB/HAH/PVT/DHG/SSI/FPT/CTR 2026-07-06..2026-10-06) ⇒
LATENT, không đổi tỉ suất đã công bố.

**Bước 2 (round 2, cùng ngày) — cap `tol_vnd = min(tick_size(bar["price"]), TOL * bar["price"])`**:
quant-skeptic's killer_objection chỉ ra 1 tick tuyệt đối trên mã giá thấp (<~3.334đ) chiếm >0,3%
giá — lỏng hơn chuẩn `TOL=0,3%` mà chính module này áp ở nơi khác. Đo lại TRÊN CÙNG cửa sổ dữ liệu
(BQ pull mới, 2026-09-29): cap KHÔNG lấy lại ca nào trong 227 vừa flip, và KHÔNG đụng 903 ca đã
computable trước đó — **454 ca `ffill_cum_band` sau cap, giống hệt sau Bước 1** (cap chỉ bind dưới
~16.667đ tier 50đ / ~3.334đ tier 10đ, không có ứng viên thật nào trong cửa sổ vừa nằm dưới ngưỡng
đó vừa có gap vượt cap). Biên fail-open lý thuyết nay bị chặn cứng ở 0,3% giá bất kể mức giá/sàn.

Fixture thật pin trong `close_repair_selfcheck.py`: AIG 2026-07-30 (gap 2,79đ, tick=100 → chấp
nhận cả trước/sau cap) · DFC 2026-06-17 (gap 3.660đ = 73,2 tick, vendor stale thật → vẫn bị chối
cả trước/sau cap). Biên số học (synthetic, không phải bar thật) pin thêm 2 ca ở mức giá ~3.009đ:
gap=9,0đ (0,299%) admitted, gap=9,5đ (0,316%, trong 1 tick nhưng ngoài 0,3%) refused — đúng ca
killer_objection nêu.

**Selfcheck**: `close_repair_selfcheck.py` 992/992 assertion PASS, **16/16 mutation killed** (thêm
`band_cap_removed` cho riêng cap). `paper_entry_adjust.py --selfcheck` 30/30. `paper_report_render_selfcheck.py`
(`mike/bin/`) 46/46. Cả 3 tự chạy lại thật trong phiên `Taylor_20260929_071902`.

**quant-skeptic**: CONFIRMED (high) cho Bước 1, `bin/verify_finding.sh` topic
`paper-report-fpt-double-adjust-fix-20260929-viecC-band-tolerance-tick`. Bước 2 (cap) là phản hồi
trực tiếp cho killer_objection của lần verify đó — điều tra độc lập cho Bước 2 riêng lẻ chưa chạy
(để Mike/user quyết có cần thêm 1 vòng verify hay đủ vì additive-only, đo lại 0-cost trên chính bộ
dữ liệu đã CONFIRMED).

Tái lập: `source wc_env.sh && python3 price_xcheck_cum_band_breach.py` (script tự phân biệt
681 pre-fix / 454 post-fix qua `assert n_ffill_cum_band in (681, 454)`, không cần flag riêng).

## 2026-10-01 — `data/h3_baseline_R3.csv` TRỎ LẠI ledger sexies đã PIN (housekeeping, không phải backtest mới) — job `Taylor_20260930_171426`, user duyệt Phương án A trên bus question `r3-baseline-mismatch-20260930-vs-sexies`

ledger_md5: 4707bcbeb7e801d49a4a851ffd91d5e7

**Bối cảnh**: job `Taylor_20260930_161830` (mục "2026-09-30 waterfall regen") đã regen
`data/h3_baseline_R3.csv` bằng `dc_waterfall_deepdive_regen.py` nhưng KHÔNG set
`BASKET_WT=namecap` ⇒ ra `weight_scheme=capwt` (sai cấu hình so với production `park=0,30`
namecap), số full-harness lệch khỏi ledger đã pin (CAGR 23,15%/Sharpe 1,89/MaxDD −14,9%/Calmar
1,56 so với ledger sexies 23,37%/1,88/−14,6%/1,60). User (qua Mike) duyệt **Phương án A**: dùng
ledger sexies đã PIN SẴN làm `h3_baseline_R3` chính thức, không regen lại.

**Việc đã làm** (registry housekeeping thuần, không đụng production/paper/trading):
1. Kiểm kê MỌI script đọc `data/h3_baseline_R3.csv` (grep cả `WorkingClaude/` root + mọi worktree
   `mike/agents/Taylor/wt-*`): 5 script canonical ở root — `dc_waterfall_deepdive.py`,
   `dc_rebal_timing_backtest.py`, `dc_trigger_gap_backtest.py`, `dc_overlap_cap_backtest.py`,
   `dc_liquidity_floor_backtest.py` (+ `dc_waterfall_deepdive_regen.py` trong
   `research/dcwf_regen_20260930/`, không đọc trực tiếp path này). Cột chúng cần:
   `record_type` (lọc `DAILY`/`TX`), `combined_nav`, `bal_etf_ref`, `lag_etf_ref`,
   `bal_cash_ref`, `lag_cash_ref`, `state`. Header ledger sexies **giống byte-for-byte** header
   file cũ (29 cột, cùng thứ tự) — không lệch schema, không cần sửa script nào.
2. File cũ (Jul-05, stale, pre-fix, md5 `4480d61b9a9732325382756d01cb88d3`) → đổi tên
   `data/h3_baseline_R3_SUPERSEDED_20260705_prefix.csv`, KHÔNG xoá.
3. `data/h3_baseline_R3.csv` = bản sao giải nén của
   `data/pinned_ledgers/2026-09-28__R3-anchor-pin0pct-sexies__4707bcbe.csv.gz` (đã PIN
   2026-09-28, xem mục "2026-09-27 (sexies)"). Xác nhận md5 sau khi sao = `4707bcbe…` khớp
   `PINS.jsonl`. Không chạy lại backtest, không dùng `pin_ledger.py add` (md5 đã tồn tại,
   `rc=2` là hành vi đúng — bỏ qua có chủ đích).
4. **Bản regen 09-30 (capwt, NON-CANONICAL)** giữ nguyên trong lịch sử job
   `Taylor_20260930_161830`/bus finding `dc-waterfall-regen-park-grid-corrected-baseline` làm
   artifact tham khảo — **KHÔNG dùng làm baseline cho bất kỳ backtest nào**, sai cấu hình
   (`weight_scheme=capwt` thay vì `namecap`, thiếu `BASKET_WT=namecap`).
5. **Phát hiện khi verify** (khác giả định ban đầu của dispatch): cả `dc_waterfall_deepdive_regen.py`
   và `fixed_tilt_dsr_pbo.py` KHÔNG đọc `data/h3_baseline_R3.csv` — chúng hardcode
   `AUDIT = "data/v23_golive_audit_2014_now_..._exp_dcwf_r3_20260930_univpit.csv"`, tức chính file
   audit `capwt` sai cấu hình của job `Taylor_20260930_161830` (final NAV 669,06B, lệch với sexies
   684,52B). Đã tạo 2 bản verify **CHỈ đổi 1 dòng AUDIT** trỏ về `data/h3_baseline_R3.csv` (namecap,
   đúng) — `dc_waterfall_deepdive_verify_namecap.py` + `fixed_tilt_dsr_pbo_verify_namecap.py`
   (cùng thư mục `research/dcwf_regen_20260930/`, tên non-canonical, không đè bản gốc). SLEEVE
   (custom30V/DC-book vehicle returns) build thẳng từ BQ, không phụ thuộc AUDIT R3 nên không đổi.
   Self-check A trên bản verify khớp lại đúng số sexies (CAGR 23,3745% vs file 23,3688%, Sharpe
   1,8781, MaxDD −14,6427%, Calmar 1,5963/1,5959).
   **Kết quả trên baseline ĐÚNG (namecap) — KHÔNG ĐỔI kết luận**: waterfall DC flat/hồi âm
   (FULL 23,33% vs baseline 23,37%, DSR N=10 trials = 0,043 <<0,95 — trước đó trên baseline sai là
   0,037, cùng kết luận NO-GO); fixed-tilt 30:70 vẫn REFUTED (DSR 0,4402 <<0,95, PBO 0,796 ≥0,5 —
   trước đó 0,42/0,69, cùng kết luận NO-GO, PBO thay đổi biên độ vì N=5<8 kém ổn định nhưng không
   đổi hướng). Không có config nào lật từ REFUTED sang CONFIRMED khi sửa baseline.
6. Đóng bus question `Taylor/r3-baseline-mismatch-20260930-vs-sexies` (decided_by: user).

**Kết luận**: `data/h3_baseline_R3.csv` từ nay = ledger sexies pin chính thức (namecap,
park=0,30), dùng trực tiếp cho 5 script overlay canonical ở trên. Không có thay đổi số nào tới
kết luận Việc 1/Việc 2 của job `Taylor_20260930_161830`.

## 2026-10-08 — ⭐ **R3 ĐO Ở KNOB LIVE park=0: `pin0%` 22,12% (SÀN) … `pin1M` 25,42% (TRẦN)** · neo DD sizing **GIỮ −25,2%** (park 0 đo −23,9%) — job `Taylor_20261008_155435` ⚠️ PAPER + REGISTRY, `trading_rules.json` KHÔNG ĐỔI

ledger_md5: a6ba34d83a4d374a73293d897c0b43d9

> **ĐỔI KNOB ĐO, KHÔNG ĐỔI MÔ HÌNH.** Mục septies (2026-09-28) đo ở `PARK_STATES=3:0.3`. Live park
> = **0** từ 2026-10-01 10:26 ICT (user chốt). Mục này đo lại ĐÚNG knob live, đổi đúng **1 biến**
> `PARK_STATES=3:0.0`, mọi thứ khác y lệnh septies (code worktree `wt-repin-dep1m-2809` @ `f66dab18`,
> branch `research/repin-dep1m-2709`, knob carry CHƯA ở main).
> Quy ước tiền nhàn rỗi (user, 08/10/2026 22:53 ICT): lãi huy động **1 tháng Big-4 cá nhân PIT**
> (`idle_rate_proxy.py` tier `dep1m`), trả **theo ngày** (`IDLE_CARRY_PAY_MODE=daily`, không gate
> tuổi) — đúng cơ chế Trứng vàng DNSE (rút trong ngày, không phạt rút trước hạn). KHÔNG dùng 8,543%
> egg spot. Báo cáo đầy đủ: `mike/agents/Taylor/research/repin_park0_dep1m_20261008/REPORT.md`.

**Chân CONTROL (cổng §8c, chạy trước):** `PARK_STATES=3:0.3 IDLE_CARRY_TIER=off` → md5
`4707bcbeb7e801d49a4a851ffd91d5e7` **byte-identical** anchor sexies; `…=dep1m` → `bcd0469f42c2f76937a6ebb10aae9b40`
**byte-identical** pin1M septies; cùng lệnh chạy trên **code MAIN canonical** → `4707bcbe`, và park0/off trên main → `537e349b` = `p0_off` (lệch
worktree↔main = INERT cho cấu hình này: chỉ khác forensic-flags mà mọi cờ ngày 2026-06-20 > AUDIT_END).

| Đại lượng | `pin0%` @park0 — **SÀN** | **`pin1M` @park0 — TRẦN** (quy ước user chọn cho egg) | *(tham chiếu)* pin0% @0,3 | *(tham chiếu)* pin1M @0,3 |
|---|---|---|---|---|
| CAGR | **22,12%** | **25,42%** | 23,37% | 25,71% |
| Sharpe(252) | 1,93 | 2,17 | 1,88 | 2,06 |
| MaxDD | −16,2% | −13,9% ¹ | −14,6% | −14,0% |
| Calmar | 1,36 | 1,84 | 1,60 | 1,83 |
| Final NAV | 603,06B | 840,62B | 684,52B | 864,86B |
| IS 2014-19 / OOS 2020+ | 20,06% / 23,98% | 23,21% / 27,43% | 20,00% / 26,50% | 22,47% / 28,71% |
| **Bootstrap DD 5th** | −23,9% *(số đo)* | −21,5% | **−25,2%** ⬅ **NEO SIZING GIỮ NGUYÊN** ² | −23,6% |
| Bootstrap CAGR 5th | 14,9% | 18,0% | 15,5% | 17,8% |
| P(DD < −30%) | 0,7% | 0,1% | 1,1% | 0,5% |
| self-check | 0 VND (BAL+LAG, tiền + NAV identity) | 0 VND | 0 VND | 0 VND |
| ledger md5 | `537e349b5589408c994f8aceafeb9a39` | `a6ba34d83a4d374a73293d897c0b43d9` | `4707bcbe…` | `bcd0469f…` |

Cửa sổ 2014-01-02 → 2026-06-19 (12,46 năm), NAV 50B, `AUDIT_END=2026-06-19`, `$DNA_PYEXE`, threads=1,
bootstrap circular L=21 B=4000 seed=12345 annualize theo lịch.

¹ **~1,6pp của MaxDD −13,9% là ĐƯỜNG ĐI, không phải carry** (overlay số học thuần = −15,5%). Δ
pin0%→pin1M @park0 = +3,30pp = **2,51pp số học** (57,6% NAV nhàn rỗi × ~3,5%/năm) + **0,79pp đường
đi** (vượt sàn W2b 0,46pp đo trên chân có park; không có cơ chế ⇒ biến thiên chưa giải thích, KHÔNG
phải edge).

² **Neo DD giữ −25,2%** = đầu sàn ở mức park XẤU HƠN trong {0; 0,3}. Luật park của user có điều kiện lãi suất
(có thể quay lại 0,3) ⇒ neo phải phủ cả hai; paired test sàn P(MaxDD₀ tốt hơn) chỉ 0,68 (5th ΔMaxDD −1,9pp),
MaxDD thực tế park 0 sâu hơn (−16,2 vs −14,6). −23,9% là số đo park 0, KHÔNG phải neo (quant-skeptic 2026-10-08).

**A/B park 0 vs 0,3 dưới CÙNG dep1m (paired block bootstrap, 1 chuỗi index chung):**
P(CAGR₀>CAGR₃₀) **0,40** (ΔCAGR −0,29pp, 90% [−2,17; +1,66]) · P(MaxDD₀ tốt hơn) **0,79** ·
P(Calmar₀>Calmar₃₀) **0,72** (E[Calmar] 1,854 vs 1,695). Chỉ số học: P(Calmar) 0,565. Carry 0%:
P(CAGR) 0,13, P(Calmar) 0,49. ΔCAGR −0,286pp = −1,248 (park, carry 0%) + 0,459 (carry số học trên
tiền không park) + 0,503 (đường đi). ⇒ **Park 0 KHÔNG bị dữ liệu phản bác, cũng KHÔNG được chứng
minh tốt hơn — vẫn là khẩu vị rủi ro; carry 1M làm nó RẺ (−0,29pp thay vì −1,25pp).**

**Caveat bắt buộc:** 53/150 tháng proxy DỰNG LẠI (FiinPro không có ≤2018-12) · chưa có sàn nhiễu đo
cho chân park 0 · DSR/PBO không chạy (không có chọn lựa trên dữ liệu này — knob do user chốt trước)
· quant-skeptic 2026-10-08 **CONFIRMED-with-changes** (5 sửa đổi đã áp) · proxy ≠ carry egg thật · CAGR thật ≈ backtest − 1,5pp.

✅ **USER DUYỆT 2026-10-08 23:30 ICT** (`decided_by: user`): pin dải park 0, neo DD giữ −25,2%, KHÔNG chạy 2 chân phụ quant-skeptic gợi ý (sàn nhiễu park 0; chân 2019-03+ không bridge) — 25,42% chỉ trích làm ĐẦU TRẦN của dải. Hai ledger đã vào kho bất biến (`PINS.jsonl`, `--decided-by user`). Mục septies (park 0,3) GIỮ làm số đối chứng, không SUPERSEDE.

**Pin (Mike đã chạy):**
```bash
cd /home/trido/thanhdt/WorkingClaude
D=data/v23_golive_audit_2014_now_matpostbull_shrink0_edge_etfliqcustompitg_park3-0_wtnamecap_advprice_etfcreatpit_exp
CMD_BASE="mike/agents/Taylor/research/repin_park0_dep1m_20261008/run_leg.sh <TAG> BASKET_WT=namecap BASKET_SELECT=yieldcombo PARK_STATES=3:0.0"
python3 mike/bin/pin_ledger.py add ${D}_p0_off_univpit.csv --label R3-park0-pin0pct-SAN \
  --command "${CMD_BASE/<TAG>/p0_off} IDLE_CARRY_TIER=off" --audit-end 2026-06-19 \
  --control-md5 4707bcbeb7e801d49a4a851ffd91d5e7 --control-byte-identical --decided-by user
python3 mike/bin/pin_ledger.py add ${D}_p0_1m_univpit_idledep1m.csv --label R3-park0-pin1M-SO-CHINH \
  --command "${CMD_BASE/<TAG>/p0_1m} IDLE_CARRY_TIER=dep1m" --audit-end 2026-06-19 \
  --control-md5 bcd0469f42c2f76937a6ebb10aae9b40 --control-byte-identical --decided-by user
```

## 2026-10-09 — NHÁNH 4: CHẠY LẠI NHÓM B (Q-sleeve / sector-cap+fincap / L1 pool) TRÊN ENGINE ĐÃ SỬA double-count — job `Taylor_20261008_172556` ⚠️ PAPER-ONLY, `trading_rules.json` KHÔNG ĐỔI

no_ledger: nghiên cứu đóng sổ verdict cũ, dispatch cấm pin vào kho; 28 ledger + md5 ở `mike/agents/Taylor/research/rerun_groupB_fixed_20261009/dsr_family_manifest_n4.json` (md5 f765b125f7737022d5b5c19b95dfc787) + `results.json`.
- PREREG `PREREG.md` md5 `4d73b7e825b841225eacb188e7ec86da` (commit `b0fe4df4`), N_trials=12, knob park **0,7** (= knob các nhánh gốc).
- Control tái lập pin **BYTE-IDENTICAL**: park 0,3 pin0% `4707bcbe…`, pin1M `bcd0469f…`. Control 0,7 (mới): `f524c1a0…` (pin0%) / `c0084fae…` (pin1M) — CAGR 24,47 / 26,11, MaxDD −18,7 / −18,5. Self-check 0 VND 28/28.
- Nguồn số (mọi CAGR/Sharpe/MaxDD/Calmar dưới đây): `results.json` md5 7231e75aa2b0275850a3de7e8a6beb4b, sinh bởi `analyze.py`.
- **Verdict mới (pin0% / pin1M, Δ vs neo cũ):** Q8 +0,20/−0,63 · Q12 +0,18/−0,36 ⇒ **HẾT Ý NGHĨA** (cũ −2,9 NO-GO) · QF8 −0,46/−0,57 ĐỨNG ·
  secA/secB/secB×1,5 ±0,1 HẾT Ý NGHĨA · fincap 0,30 −0,43/−1,59 **ĐỨNG** · fincap 0,45/0,55 HẾT Ý NGHĨA ·
  L1a +0,87/+1,89, **L1b +2,86/+2,66** (CI95 pin0% [+0,24;+4,29], DSR 0,86/0,67, LOO bỏ-từng-năm dương 13/13; tính RIÊNG từng năm L1b thua 4/13: 2015, 2019, 2021, 2026; 2018 đóng +11,1pp) ⇒ vẫn **chưa chứng minh**.
- PBO (13 cấu hình, CSCV S=16): 0,039 (pin0%) / 0,044 (pin1M). corr(dịch Δ, Δbank tỷ trọng) = −0,52 ⇒ bug phạt chân de-bank có hướng (chiều; biên độ lẫn vintage).
- **Claim canonical 07-12 "custom30V thắng nhờ BREADTH" KHÔNG còn đứng như đã viết**: toàn kỳ ngang nhau; breadth chỉ thắng IS 2014-19 (−2,1…−3,9pp), đảo OOS (+1,4…+4,4pp). MaxDD Q-sleeve nay chỉ xấu hơn 0,4-0,9pp (cũ 3,9-6,5pp).
- So leg park=0 (tham khảo, khác ≥2 trục): ở pin1M không chân nào @0,7 vượt Calmar 1,84 của park 0; giữ park=0. Nếu trigger lãi hạ: đo c30 vs l1b@0,3, tiền đăng ký mới.
- **Duyệt:** user 2026-10-09 10:05 ICT (`decided_by: user`) — ghi registry + sửa claim breadth. quant-skeptic **CONFIRMED high** (`mike/logs/verify_20261008_181403_1374378.log`); caveat: H1 lẫn cache vintage (chỉ đọc chiều), NO-GO QF8/fc30 là ước lượng điểm CI chứa 0.
- Báo cáo: `mike/agents/Taylor/research/rerun_groupB_fixed_20261009/REPORT.md`.

## 2026-10-09 — BAL MAX_POS 12→16/20 khi LAG idle: NO-GO (job Taylor_20261008_163222)
no_ledger: kết quả NO-GO, không pin số mới; 4 ledger treatment là thí nghiệm (tên `_exp_bmx_*`), không thay mẫu số.
- Control tái lập byte-identical: 537e349b (pin0% 22,12%) và a6ba34d8 (pin1M 25,42%), code research bb700ab6 (knob mặc định + log trơ).
- ΔCAGR FULL vs control cùng carry: m16_off −1,19pp · m20_off −1,55pp · m16_1m −1,14pp · m20_1m −2,09pp; âm ở cả IS và OOS, LOO-năm âm ở mọi năm bỏ, DSR excess ≤0,013.
- Cơ chế: BAL/LAG sổ cái độc lập → nới trần chỉ tiêu cash dư BAL (trung vị 0,7% NAV BAL lúc bị chặn), không chạm cash LAG (LAG navT 426,8135B ở mọi chân); ứng viên ngoài top-12 yếu hơn (excess 45d trung vị OOS −2,6%, hit 44%) + hiệu ứng đường đi (vị thế vụn <5% 14%→29%, STOP 29→51, BAL 2021 +122%→+65/84%).
- Báo cáo: mike/agents/Taylor/research/bal_maxpos_lag_idle_20261009/REPORT.md · PREREG 7f7ff730.


## 2026-11-10 — Cổng edge-health THEO THÁNG cho BAL (tháng âm ⇒ khoá mua mới) vs BLIND: **CÓ HẠI về CAGR, KHÔNG cải thiện rủi ro điều chỉnh** — job `Taylor_20261110_053025` ⚠️ PAPER-ONLY, không wire

ledger_md5: d8c6817594b616389766fb0ddc7f7ea5

- Treatment G1_L0 (luật user, trễ 0): pin0% md5 `d8c68175…` = 19,50% / 1,78 / −13,9% / 1,40; pin1M md5 `8ae049ac035d425cf5f0861927ca3488` = 22,66% / 2,05 / −13,3% / 1,71 (cả hai nạp `pin_ledger.py add`, nhãn `BAL-monthly-gate-G1L0-*-HAI`, `--decided-by agent`). KHÔNG phải anchor R3 mới; dải R3 park0 22,12%…25,42% và neo DD −25,2% GIỮ NGUYÊN.
- Chân CONTROL byte-identical: `537e349b` (pin0%) / `a6ba34d8` (pin1M), code research `wt-balgate-1110` @ `33f005209` (knob `BAL_BUY_BLOCK_FILE` trơ khi không đặt). Self-check 0 VND 30/30 chân.
- Nguồn số: `mike/agents/Taylor/research/bal_edge_monthly_gate_20261110/results.json` (md5 8e32f1e43ac87507e08d407e0e28bbda, `analyze.py`) + `placebo.json` (md5 04b713c3dca70246575c30bc845bc97e). PREREG `PREREG.md` viết trước chân treatment.
- N = 26 đợt khoá / 51 lần chuyển / 62/150 tháng khoá; N_trials = 9. ΔCAGR G1_L0 −2,62pp (pin0%) / −2,76pp (pin1M), P(Δ>0)=0,01 cả hai, CI90 pin0% [−4,76; −0,65]pp; IS −1,73 / OOS −3,46; LOO-năm không lật dấu. ΔSharpe −0,15/−0,12 (P>0 0,06/0,11); ΔCalmar +0,04/−0,13 (P 0,26/0,30) ⇒ không phân biệt được; ΔMaxDD +2,35/+0,59pp nhưng 8 placebo engine (cùng tỷ lệ khoá + số đợt) trung vị +2,76pp ⇒ là giảm exposure, không phải thông tin.
- 18/18 chân (9 biến thể × 2 quy ước) ΔCAGR < 0, liều–tác dụng theo %tháng khoá; tốt nhất G5 (khoá cần 2 tháng âm) −0,47/−0,98pp, Calmar P≈0,55. DSR 0,021/0,008; PBO 0,107/0,169. Tín hiệu: P(tháng sau âm|âm) 39,5% vs 38,1% (Fisher p=1,0). LAG cùng luật (chỉ đo): −3,08/−3,37pp.
- Báo cáo: `mike/agents/Taylor/research/bal_edge_monthly_gate_20261110/REPORT.md`. Chờ quant-skeptic + quyết định user (nếu bật = khẩu vị rủi ro có giá ~−2,6pp/năm, không phải edge).

## 2026-11-12 — Luồng A PIN LADDER (mergesort → LIQ_ZERO_BLOCK=lag → cache LAG adj v2 → data LAG 12/11): dải mới **pin0% 23,39% (SÀN) … pin1M 26,77% (TRẦN)** · boot DD 5th **−27,6% / −25,0%** — job `Taylor_20261112_162004` ⚠️ PAPER + REGISTRY, CHƯA quant-skeptic, neo sizing **−25,2% KHÔNG ĐỔI**, `trading_rules.json` KHÔNG ĐỔI

ledger_md5: 84f796bdedde8fefa02b37012e65bdde

- Đầu ladder L3 (= L4 trùng byte): pin0% md5 `84f796bd…` = CAGR 23,39% / Sharpe 1,81 / MaxDD −17,1% / Calmar 1,37, IS 16,77% / OOS 29,77%; pin1M md5 `35c8968f81cf68d3721c4c549e4eaafd` = 26,77% / 2,04 / −14,8% / 1,81, IS 20,15% / OOS 33,16%. Bootstrap circular L=21 B=4000 seed 12345: CAGR 5th 15,1% / 18,2%; **DD 5th −27,6% / −25,0%**; P(DD<−30%) 2,5% / 0,8%.
- Bước (pin0% / pin1M), mỗi bước đúng 1 trục (`pin_ledger.py compare` rc=0 cả 7 cặp): L0 pin 10-08 `537e349b`/`a6ba34d8` 22,12/25,42 → L1 +mergesort `2f7739b5`/`fe398133` 22,31/25,87 → L2 +LIQ_ZERO_BLOCK=lag `5ae929c6`/`52b39597` 23,44/27,11 (IS 20,08→16,85, OOS 24,33→29,80 ở sàn; DD5 −23,6→−27,7) → L3 +cache LAG adj v2 23,39/26,77 → L4 data LAG 12/11 = L3 trùng byte (0 lần đảo ngưỡng EDGE_THR 4,0 trước 06-19).
- Sàn nhiễu tie-break (10 seed trên L4): sd CAGR 0,17pp (sàn) / 0,26pp (trần), trung bình 23,39% / 26,30%. Chỉ bước LIQ vượt nhiễu (4,7–6,7 sd CAGR); mergesort và adj v2 trong nhiễu. Trần nên đọc ~26,3% (trung bình seed), 26,77% gần đỉnh phân phối.
- Control: code SAU A2 + `LIQ_ZERO_BLOCK=off` + data vintage 10-29 ⇒ `4707bcbe` (sexies) và `537e349b`/`a6ba34d8` byte-identical. Determinism AUDIT_END 06-19 vs 07-29: mergesort 0/3.107 phiên lệch; quicksort 1.986. Self-check 0 VND mọi chân (34 chân), threads=1, RAM ≤3,34G.
- DSR (manifest `man_2026_07_recon.json`, N=68/120/200) = 1,0000; PBO họ 0,2085. N trials job = 5 cấu hình × 2 đầu dải (trục định trước, không chọn trên kết quả) ⇒ không phải claim edge. LIQ là fidelity-to-live, không phải edge.
- **Neo DD:** số đo sàn mới −27,6% sâu hơn neo −25,2% 2,4pp — CHỈ BÁO, user quyết riêng. BQ cache current CHƯA ĐO (snapshot 2,0GB, đĩa 98%).
- Kho: 6 ledger `ladderA-L{1,2,3}-*` trong `data/pinned_ledgers/PINS.jsonl` (`decided_by: agent`, control = bước trước). Nhánh code: `feat/live-gap-exec-A-20261112` @ `efdb282bd` (KHÔNG merge).
- Nguồn số: `mike/agents/Taylor/research/live_gap_exec_A/REPORT.md` (+ `logs/leg_metrics.log`, `logs/bootstrap.log`, `logs/tb_stats.log`, `logs/compare.log`, `logs/dsr.log`).

## 2026-11-13 — Luồng A3: L3 (cache LAG adj v2) + `LAG_ADV_SRC=pit` + `LIQ_ZERO_BLOCK=lag` trên cơ sở production: dải **pin0% 22,91% (SÀN) … pin1M 26,61% (TRẦN)** · boot DD 5th **−27,89% / −24,96%** — job `Taylor_20261113_021435` ⚠️ PAPER + REGISTRY, CHƯA quant-skeptic, neo sizing **−25,2% KHÔNG ĐỔI**, `trading_rules.json` KHÔNG ĐỔI

ledger_md5: 80f509ec3dbbd55233412913407e6f53

- pin0% md5 `80f509ec…` = CAGR 22,91% / Sharpe 1,78 / MaxDD −17,1% / Calmar 1,34, IS 16,47% / OOS 29,12%, năm 2015 5,0%; pin1M md5 `e2de0ac45c7c265827fc53ac0a750675` = 26,61% / 2,04 / −14,8% / 1,80, IS 19,80% / OOS 33,20%, 2015 8,0%. Bootstrap circular L=21 B=4000 seed 12345 (2 chữ số): CAGR 5th 14,72% / 18,13%; **DD 5th −27,89% / −24,96%**; P(DD<−30%) 2,73% / 0,80%.
- So control L3 (bq, cùng script, trùng byte `84f796bd`/`35c8968f`): Δ CAGR −0,48pp (pin0%, ≈2,8 sd tie-break 0,17) / −0,16pp (pin1M, ≈0,6 sd 0,26); Δ DD5 −0,32 / +0,04pp. Cơ chế của −0,48pp sàn CHƯA phân rã.
- `LAG_ADV_MINP` ∈ {10,20,40,60}: ledger TRÙNG BYTE ở cả 4 giá trị × 2 đầu dải × 2 data LAG (vint 10-29, adj v2) — knob có vào engine (số key ADV 2.180.690 → 2.164.290) nhưng 0/7.094 lệnh mua LAG có < 267 dòng lịch sử trước ngày fill ⇒ trơ theo cấu trúc. MINP khớp live = **60** (BQ `Volume_3M_P50` NULL cho tới dòng thứ 60 của mã: 643 mã niêm yết sau 2014-06, k đầu tiên non-NULL p0 = 60).
- Cơ chế 2015 (đính chính câu A2): fill ảo KHÔNG TRẦN của CẢ HAI loại ngày `off` cho mua trọn size — `Volume_3M_P50` ≤ 0 VÀ ngày `Volume_3M_P50` NULL; cửa sổ 2015H2–16H1 loại NULL 10 holding / 45,9 tỷ mua / lãi 5,56 tỷ vs ≤0 18 / 89,8 / 2,74 tỷ (pin0%).
- Mặc định mới chuẩn bị trên nhánh `feat/live-gap-exec-A3-20261113` @ `6bbb4a443` (KHÔNG merge): không đặt ⇒ `LIQ_ZERO_BLOCK=lag` + `LAG_ADV_SRC=pit`. Chân không-env = `80f509ec` (trùng L3P). Lùi `LIQ_ZERO_BLOCK=off LAG_ADV_SRC=bq` ⇒ `2f7739b5` (= pin ladderA-L1, tên file canonical cũ); `=lag =bq` ⇒ `5ae929c6`/`84f796bd`. Self-check 0 VND 21/21 chân.
- Kho: `ladderA3-L3P-advsrcpit-pin0pct/pin1M` (`decided_by: agent`, control = ladderA-L3 byte-identical). ⚠️ Trường `command` lúc add thiếu env cố định ⇒ `pin_ledger.py compare` báo 8 trục giả; đã `annotate` khai env đầy đủ (1 trục thật: LAG_ADV_SRC).
- Nguồn số: `mike/agents/Taylor/research/live_gap_exec_A3/REPORT.md` (+ `logs/metrics_L3.log`, `logs/boot2_L3.log`, `logs/boot2_A2.log`, `logs/minp_probe.log`, `logs/minp_inert_*.log`).

## 2026-11-13 — Luồng A4: phân rã Δ −0,48pp bq→pit + chạy lại pin trên mã merged (`7f25febc1`): dải **pin0% 22,91% (SÀN) … pin1M 26,61% (TRẦN)** · DD5 **−27,89% … −24,96%**

ledger_md5: 80f509ec3dbbd55233412913407e6f53

- Chạy lại trên mã merged: pin0% `80f509ec…` và pin1M `e2de0ac45c7c265827fc53ac0a750675` TRÙNG BYTE với ladderA3-L3P; self-check 0 VND (BAL+LAG). Boot (L=21,B=4000,seed 12345): CAGR5 14,72% / 18,13%, DD5 −27,89% / −24,96%.
- Δ −0,48pp (bq→pit) là hiệu ứng thật: 10 seed, Δ ghép cặp −0,482pp sd 0,014, 10/10 âm; sd từng cấu hình 0,170/0,179. Cơ chế: BQ `Volume_3M_P50` gồm ngày t (khớp pit(t+1) 98,65%) ⇒ bq cộng khối lượng ngày fill; Σ mua LAG −6,0%, pnl LAG −41B; fill-NULL-only 23,19% (−0,20) rồi pit −0,28.
- Nguồn số: `mike/agents/Taylor/research/live_gap_exec_A4/REPORT.md` (+ `logs/`, `noise.py`, `decomp*.py`). `no_ledger` cho 20 ledger seed/fill (thí nghiệm `_exp_A4_*`, không pin). Chưa qua quant-skeptic.

## 2026-11-13 — Luồng A5: pin chính xác trên mã ĐÃ COMMIT (trùng byte `80f509ec` / `e2de0ac4`) + bằng chứng neo sizing: neo −25,2% (`4707bcbe`) CHỨA FILL ẢO; thang 1-trục bỏ fill ảo −3,96pp ⇒ DD5 sàn engine trung thực **−29,09% (park 0,3) / −27,89% (park 0)** — job `Taylor_20261113_071030` ⚠️ PAPER + REGISTRY, CHƯA quant-skeptic, neo sizing **−25,2% KHÔNG ĐỔI** (user quyết), `trading_rules.json` KHÔNG ĐỔI

no_ledger: V1 trùng byte pin sẵn có (80f509ec, e2de0ac4); 6 chân thang park 0,3 là thí nghiệm, ledger + md5 ở mike/agents/Taylor/research/live_gap_exec_A5/ledgers + logs/legs_summary.log, không pin.

- Việc 1: pin0% trên main `7f25febc1` (worktree sạch) ⇒ `80f509ec…` 22,91% / Sharpe 1,78 / MaxDD −17,1% / IS 16,47 / OOS 29,12 / DD5 −27,89%; pin1M trên `e9a9aed1a` (= `770393ce2` + 1 dòng mặc định pit A4, nay đã commit; nhánh `research/live-gap-A5-r-20261113`; main KHÔNG có `IDLE_CARRY_TIER`) ⇒ `e2de0ac4…` 26,61% / 2,04 / −14,8% / 19,80 / 33,20 / DD5 −24,96%. Self-check 0 VND cả hai. Data: cache asof0729 manifest `7f29e9ab`, CA snapshot `e3bf03ef`, LAG adj v2 (`sb/m_adj/LAG_MD5`).
- Neo −25,2% = `4707bcbe` (park 0,3, `LIQ_ZERO_BLOCK` chưa có = off = fill ảo ở ngày ADV ≤0/NULL, ADV bq, quicksort, LAG vint 10-29); tái lập trùng byte (`C30_off_q`). Thang pin0% (DD5 2 chữ số, boot L=21 B=4000 seed 12345), park 0,3: neo −25,20 → mergesort `c95b4158` −25,12 → **lag `6db7c630` −29,08 (−3,96)** → adj v2 `151bd903` −29,07 → pit `dc8910f8` −29,09; park 0: `537e349b` −23,90 → −23,56 → **−27,73 (−4,17)** → −27,57 → −27,89. pin1M park 0,3 mới `5f55a5b3` −27,30 (neo `bcd0469f` −23,56).
- ADV live (gate `cap_lag_orders`, dòng t-1) = pit ở 29/32 cặp (mã,ngày) lệnh LAG thật (48 lệnh, 17 mã, 12 ngày; max |log| 0,002); bq-ngày-fill lệch tới 0,097 log. 0/48 lệnh vượt trần, 0 dòng cap LAG trong 904 log run_bot ⇒ ở NAV live trần không ràng buộc.
- DD sleeve BAL+LAG live 76 phiên: −23,25% (SpaceX) / −23,24% (ZaloPay) — p10–13 phân phối engine `lag`, p5–7 engine fill ảo; N=1, không phân biệt được.
- Nguồn số: `mike/agents/Taylor/research/live_gap_exec_A5/REPORT.md` (+ `logs/boot2_A5.log`, `logs/boot2_pinned.log`, `logs/metrics_A5.log`, `logs/adv_live_vs_pit.log`, `logs/sleeve_dd*.log`).


## 2026-12-03 — Phase 1.5 Pillar 2 V2 + 5-Axis PIT ITF + `insider_transaction`: **NO-GO wire production** (`54/54` integrity/PIT/3-TZ/isolation PASS · `4/4` cổng OOS định lượng FAIL) ⚠️ PAPER-ONLY, KHÔNG WIRE, `trading_rules.json` / `rating_8l*.py` / `custom_basket.py` / `fa_ratings_8l` KHÔNG ĐỔI

no_ledger: nghiên cứu cross-sectional IC/quartile + shadow export (`pillar2_v2_itf_20261202`), chưa chạy backtest NAV V2.4 ledger; kết quả NO-GO wire production.

- **Tóm tắt Gate 1 & PREREG V2:** `p7_selfcheck_v2.py --mode full` đạt **`54 passed, 0 skipped, 4 failed`** (`100%` unit, PIT, 3-TZ determinism, pure-Python spot-check `max_err = 0.00e+00`, Part A1–A5, Exp 1 IC/quartile/persistence, Round 1 `25/25` & prod `6/6` SHA-256 isolation, BQ `fa_ratings_8l` `54,888` dòng, `repo_hygiene_gate.py rc=0` PASS; `4` FAIL đúng là 4 cổng OOS đã khóa trước). **C5 khóa `N=1`:** `V2_C3_neg_d_std_252` (thắng IS; đính chính rút gợi ý `V2_C4` OOS ở `ADDENDUM_V2_20261203.md`). **Part A1–A3/A5:** `UNCLASSIFIED max = 70.0` (`AIG 100->70`), `DVP 2018+ lam_cs = 108/108 (100%)`, `dil_unknown` IU `3,056 -> 35` (`-98.85%`, `0` âm giả), `RE_LIQ_GATE_FAIL_COV` chỉ là sàn `E <= 0 & total_debt > 0` (`0` trigger `2017-05..2024-04`, bỏ sót 2022–2023). **Exp 1 (`V2_C3`):** OOS 4f Resid `IC36 = +0.1958` (`non_bank +0.2135`), `24M Q4-Q1` `+18.08%` / med `+14.88%`, `36M Q4-Q1` `+34.61%` / med `+34.96%`, `Crash30 AUC = 0.6659 / 0.6802` *(lưu ý: `T=47` ~2 cửa sổ 36M không chồng lấn khiến CI `bl=24` hẹp giả)*. **`BANK(b)` shadow-only:** OOS IG `IC36 = +0.2558`, `AUC = 0.569`, `24/25` NH stale Q2 (FiinPro-X trial hết hạn `2026-09-28`). **4 cổng FAIL:** `COMPOUNDER`-only `PBO(S=16) = 0.9096` (`DSR = 0.9726`), `all_routes PBO(S=16) = 0.4047` (vs `non_bank 0.2887` PASS), **Exp 2 Matrix `2/4`** (`S1` & `S3` chỉ đạt vai trò crash-filter `Cr30 -18.44 pp` / `Cr20 -8.57 pp`; `S2 +1.81%` & `S4 -0.96%` FAIL), **`INSIDER_BULL_REV` S2 `-1.81%` FAIL** (trong khi `INSIDER_BEAR_WATCH` `1.345x` Crash20 lift `7/7` năm OOS PASS ở vai trò cờ cảnh báo). **Nguồn số:** `mike/agents/Taylor/research/pillar2_v2_itf_20261202/out/validation_v2_summary.json` (md5 `a9acc745702b8a8e8cc74fd4f65246ec`), `out/shadow_v2_summary.json` (md5 `f227bc3dd8d00d6ea3ab74fd6cbf5c0b`), `PREREG_V2.md` (sha256 `6c9a7b920cfe04f8b27dfc2bb67420596570ec112df2894a74409341ed2969d0`, md5 `5c9c64e6b696641f3b346769d9776aba`), `REPORT_V2.md` (md5 `a3641d9c791f7e98471e92cb5b08bf91`), `QUANT_SKEPTIC_V2.md` (md5 `4a12697c8632e9ba99787bc8957b5a90`), `ADDENDUM_V2_20261203.md`.


## 2026-12-03 — Pillar 2 V2_C3 rating-QUALITY eval (khung 8L = đánh giá DN 1–3 năm): **QUALITY_PASS → QUALIFIED_SHADOW_READONLY** ⚠️ không wire, không NAV

no_ledger: đánh giá chất lượng rating cross-sectional theo cohort năm (không phải backtest NAV); Go/No-go theo PREREG_RATING_V22, user chốt 2026-12-03 tách khỏi tầng chiến lược.

- Nguồn số: `mike/agents/Taylor/research/pillar2_rating_eval_20261203/out/rating_eval_summary.json` (md5 `c8249fdc0a2fd834f07af1482833f55c`, `r2_eval_rating_quality.py`), prereg `PREREG_RATING_V22.md` sha256 `217dd742c15b4ae2b26aa1506b75ec4111a940d484c0f27682cc7626412f0f28`, `REPORT_RATING_V22.md` (md5 `67e2385bbde1a53a8256475b906bb9fc`), `QUANT_SKEPTIC_RATING_V22.md` (md5 `a7e0d21f6472edc55f123aa9df92f029`); selfcheck `r4_selfcheck_rating.py` 15/15 PASS.
- COMPOUNDER (in_universe & rating≤3), cohort tháng 5: Q4−Q1 trung vị — vốn chủ+cổ tức 3Y +45,6 điểm %, tỷ lệ có năm lỗ 3Y −32,6 điểm %, ROE trung vị 3Y +14,3 điểm %, ROE 1Y +15,2 điểm %; đúng chiều mọi cohort IS 2015–19 / OOS_HIST 2020+. IC phần dư sau 8L core_score+ey+mc+tv+roe: +0,16…+0,24 (đối chứng mạnh hơn: P1 0,124, P3 0,153). Ổn định ρ 0,719 vs 8L 0,659.
- Caveat (quant-skeptic CONFIRMED_WITH_CAVEATS + review agent eb63a3da): kiểm định A không phân biệt được với ROE3Y/roe_trim_min5y; giá trị riêng nằm ở đuôi Q1 (năm lỗ, tăng trưởng LN, giá & Crash30 36M — ROE hiện tại IC ≈0 ở 3 chiều sau); dữ liệu lịch sử đã thấy ⇒ chỉ là kiểm tra độ bền. OOS thật: `mike/agents/Taylor/research/pillar2_rating_eval_20261203/out/live_cohorts/cohort_ledger.jsonl` (2026-12 + baselines), chấm so sánh 2027-12/2028-12/2029-12.
- Thay thế khung Go/No-go NAV của `pillar2_nav_v24_prereg_20261203/PREREG_NAV_V24.md` (nay DEFERRED — tầng chiến lược).
