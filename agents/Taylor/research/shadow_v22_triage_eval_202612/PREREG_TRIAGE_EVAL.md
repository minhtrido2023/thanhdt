# PREREG_TRIAGE_EVAL — Đánh giá nhãn triage Shadow V2.2 trên Funnel/Picker discretionary (+ log-only LAG)

> **TRẠNG THÁI: KHOÁ** (sha256 + giờ khoá ở `prereg_lock.json`). Soạn 2026-12-04 (job `Taylor_20261204_050016`), theo
> `mike/agents/Mike/council/prod_strat_8l_v22_20261203/FINAL_PLAN.md` §3 Bước 1B.1, 1B.2, 1B.3, 3.4 và §9.1 Q1.
> **Duyệt: điều phối viên council, user uỷ quyền 04/12/2026** (kèm 3 điều chỉnh: cột `route` + `logged_at`; tách 2 mốc;
> `skeptic_verdict` point-in-time) — job `Taylor_20261204_052612`.
> **Mọi sửa đổi sau khoá chỉ qua `ERRATA_*.md` append-only**, không sửa file này.
> Khoá PHẢI xảy ra TRƯỚC ngày đầu tiên `triage_eval_log.csv` có dòng (= ngày bật 1B.2).

---

## 0. Tóm tắt một đoạn (kết luận trước)

Nhãn Shadow V2.2 (`Q1_WATCH`, `RETAIL_LOTTERY_MANIP`, `OUT_OF_IG`) được bật **chỉ để hiển thị**; điểm/thứ
tự picker giữ nguyên PREREG 2026-11-01. PREREG này khoá trước: giả thuyết, đơn vị quan sát, metric, cách
chống look-ahead, cách xử lý dữ liệu stale, và luật quyết định ở checkpoint **2027-04-06**.
**Trung thực về sức mạnh thống kê:** đến 2027-04-06 mẫu nhỏ và **chưa có lợi suất 12M nào đáo hạn**
(dòng sớm nhất ~12/2026 ⇒ đáo hạn ~12/2027). Vì vậy checkpoint 2027-04-06 **không thể xác nhận** nhãn có
giá trị dự báo; nó **chỉ** quyết định *giữ / bỏ nhãn hiển thị*. Quyết định lập PREREG v3 cho
`discretionary_dd_pick.py` thuộc **mốc xác nhận chính thức 2028-01-31** (chỉ tính episode đã trưởng thành đủ 12M
forward tại mốc; chủ yếu cohort 12/2026–01/2027), trừ một ngoại lệ cực đoan hẹp nêu ở §7.1.

---

## 1. Bối cảnh & bằng chứng tiền nghiệm (đã nhìn — KHÔNG phải OOS)

Toàn bộ số dưới đây trích `FINAL_PLAN.md` §2.1, trên `scored_panel_v2.parquet` 2015–2023-11; **đã bị
nhìn ở Phase 1/1.5 ⇒ chỉ là prior, không được dùng làm bằng chứng xác nhận**:
- Proxy làn A/B/C, OOS: nhóm `Q1` trung vị `fwd36_h50` −17,1% / +4,4% / −4,8% vs `Q4` +33,8% / +31,7% / +39,0%;
  `Crash30` `Q1` 31,5–40,8% vs `Q4` 3,8–10,4%.
- Funnel live 2026-12-03: 5/41 mã phi NH là `Q1` trên route đã kiểm định; 3 mã `RETAIL_LOTTERY_MANIP`; 3 mã `OUT_OF_IG`.

Đo trong phiên này (`measured_by` ở §11):
- **Tỷ lệ nền REFUTED|INCONCLUSIVE của skeptic vòng 1 = 13/17 = 76,5%** (17 file `research/dd_*/skeptic/r1.json`,
  DD 2026-11-04 → 2026-12-03: 8 REFUTED, 5 INCONCLUSIVE, 4 CONFIRMED).
- Picker: 10 mã `picked=True` trong 2026-11-02 → 2026-12-03 (`data/discretionary_pick_log.csv`, 192 dòng).
- Funnel: 105 mã duy nhất 2026-10-06 → 2026-12-03; mã MỚI lần đầu xuất hiện: 83 (10/2026, gồm seed) và 22 (11/2026)
  (`data/discretionary_candidates_log.csv`, 2.326 dòng).

---

## 2. Giả thuyết (khoá)

Ký hiệu nhóm, xác định tại **ngày vào episode** (§3) từ file shadow có hiệu lực tại ngày đó:
- **G_Q1** = `p2_q_route == "Q1"` VÀ `route ∈ {COMPOUNDER, REALESTATE}` (= nhãn hiển thị `Q1_WATCH`).
- **G_RLM** = `itf_arch == "RETAIL_LOTTERY_MANIP"` (đọc `itf_archetype_display`, tức chỉ khi L2 tươi).
- **G_OIG** = `out_of_ig == True` (`p2_quartile_route_ig == "OUT_OF_IG"`).
- **CLEAN** = không thuộc G_Q1/G_RLM/G_OIG, VÀ cả hai khối P2 & ITF đều **không stale**, VÀ `p2_q_route ∈ {Q2,Q3,Q4}`.
  (`NA_SMALL_ROUTE`, `POWER_NO_SIGNAL_HIST`, `SHADOW_ONLY_BANK` **không** vào CLEAN — chúng là "không đo được", không phải "sạch".)

| ID | Giả thuyết (một phía) | Metric chính | Vai trò |
|---|---|---|---|
| H1 | Nhóm G (từng nhóm) có lợi suất vượt VNINDEX 12M **thấp hơn** CLEAN | `fwd_excess_12m` (log) | **Chính — chấm tại 2028-01-31** |
| H2 | Nhóm G có tần suất Crash30 **cao hơn** CLEAN | `crash30_12m` (§4) | **Chính — chấm tại 2028-01-31** |
| H3 | DD do picker chọn trên mã nhóm G có tỷ lệ skeptic r1 ∈ {REFUTED, INCONCLUSIVE} **cao hơn** DD trên mã CLEAN | `bad_verdict_r1` | Phụ (power rất thấp, §6) |
| H4 (interim) | Như H1/H2 nhưng chân trời rút ngắn tới checkpoint | `fwd_excess_63td`, `mdd_63td <= −30%` | **Mô tả** — chỉ dùng cho luật "bỏ" ở 2027-04-06 |

Họ kiểm định xác nhận = **3 nhóm × {H1, H2} = 6 test**, hiệu chỉnh **Benjamini–Hochberg q = 0,10** trong họ 6 test.
H3/H4 **không** vào họ xác nhận; báo cáo mô tả kèm CI.

**N_trials = 3** (ba định nghĩa nhóm cố định ở trên; KHÔNG thử ngưỡng khác, route khác, chân trời khác, hay gộp
nhóm "bất kỳ cờ nào" làm test xác nhận). Gộp `ANY_FLAG` chỉ được báo cáo **mô tả**.

---

## 3. Đơn vị quan sát & N độc lập (khoá)

- `triage_eval_log.csv` ghi **mỗi ngày × mã × làn** (nhiều dòng tự tương quan) — đó là **log**, KHÔNG phải N.
- **Đơn vị phân tích = episode ứng viên**: lần đầu một mã xuất hiện trong funnel (bất kỳ làn) **sau ngày bật
  1B.2**, hoặc xuất hiện lại sau khi vắng mặt ≥ 20 phiên liên tiếp. Ngày vào episode = `asof` dòng đầu tiên.
  Nhãn nhóm của episode = nhãn tại ngày vào (không cập nhật về sau — tránh chọn nhãn theo kết quả).
- **Mã đã có trong funnel tại ngày bật** (prevalent, ví dụ 45 mã ngày 2026-12-03): tạo **cohort-0**, phân tích
  **tách riêng** (mô tả), không gộp vào test xác nhận — vì chúng vào funnel trước khi có nhãn và đã được nhìn.
- **Tương quan chéo theo thời gian:** mọi kiểm định dùng **hoán vị phân tầng theo tháng vào episode** (xáo nhãn
  nhóm giữa các episode CÙNG tháng; giữ nguyên cú sốc thị trường chung), 10.000 lần, seed `20261204`.
  KHÔNG dùng hoán vị xuyên tháng hay trong-năm (luật placebo 12/11).
- **N_eff** báo cáo = số episode; kèm số tháng-vào khác nhau (= số tầng). Một mã có ≥2 episode: giữ cả hai nhưng
  báo cáo thêm bản chỉ-episode-đầu (độ nhạy).
- DD cho H3: đơn vị = **một thư mục DD** `research/dd_<MÃ>_<YYYYMMDD>/` có `skeptic/r1.json`, DD được kích hoạt bởi
  picker (`picked_dd == True` trong cửa sổ 30 ngày trước ngày DD). DD do user/Mike yêu cầu ngoài picker → **loại khỏi
  H3** (nhãn hiển thị có thể đã ảnh hưởng quyết định chọn DD ⇒ thiên lệch chọn mẫu). Picker không đọc nhãn
  (điểm giữ nguyên 100%) ⇒ tập DD-từ-picker không bị nhãn tác động.

---

## 4. Định nghĩa metric (khoá)

Giá: `tav2_bq.ticker` `Close` (đã điều chỉnh) — **không** dùng `profit_*` (cột forward của BQ). VNINDEX cùng bảng.
- **Giá vào** = `Close` phiên **T+1** sau ngày vào episode (T = `asof` dòng đầu; nhãn và giá vào không cùng phiên).
- `fwd_excess_12m` = `ln(Close[T+1+252] / Close[T+1]) − ln(VNINDEX[T+1+252] / VNINDEX[T+1])` (252 phiên).
- `crash30_12m` = `1` nếu `min_{t ∈ (T+1, T+1+252]} Close[t] / Close[T+1] < 0,70`, ngược lại `0`.
  (Bản live đường-đi; khác `Crash30` lịch sử dùng `fwd36_h50` — ghi rõ, không so trực tiếp số tuyệt đối với §1.)
- Interim (H4): `fwd_excess_63td`, `mdd_63td` cùng công thức với 63 phiên.
- `bad_verdict_r1` = `1` nếu `r1.json.verdict ∈ {REFUTED, INCONCLUSIVE}`. Dùng **vòng 1** (mù giá, trước mọi sửa
  theo phản biện) — không dùng verdict vòng cuối (bị nhiễm bởi vòng sửa).
- Mã bị huỷ niêm yết/ngừng giao dịch trong cửa sổ: dùng giá giao dịch cuối, `crash30` tính đến lúc đó; đánh dấu
  `delist=1`. **Không loại** (tránh survivorship).
- Thống kê: chênh trung vị (G − CLEAN) cho H1, chênh tỷ lệ cho H2/H3; p-value từ hoán vị phân tầng; CI bootstrap
  phân tầng 95%. Báo cáo kèm `pin` metric theo cả hai nhóm 3 làn (A/B/C) **chỉ mô tả**.

---

## 5. Chống look-ahead (khoá)

1. Mỗi dòng log ghi **tại thời điểm chạy funnel** (19:35 ICT), từ `data/pillar2_v22_shadow_latest.csv` có
   `p2_asof ≤ asof` và `itf_asof ≤ asof`. Ghi kèm `shadow_asof` = `p2_asof` thật đọc được.
2. Log **append-only, first-write-wins** theo khoá `(asof, ticker, lane)`: chạy lại cùng ngày không ghi đè; không
   bao giờ sửa dòng cũ. Ghi atomic (`tmp` + `os.replace` toàn file, hoặc append dưới `flock`).
3. Cột kết quả (`fwd_*`, `crash30_*`, verdict-kết-cục) **KHÔNG nằm trong log**; tính lúc chấm, lưu file chấm riêng
   (`triage_eval_scored_<YYYYMMDD>.csv`). `fwd_12m_due` chỉ là ngày đáo hạn, biết trước.
4. **Không backfill**: các ứng viên/DD trước ngày bật (gồm 17 verdict r1 tháng 11 và funnel 10–12/2026) đã được
   tác giả nhìn ⇒ chỉ dùng **mô tả/pilot**, không vào H1–H3. Snapshot tĩnh `asof=2026-12-01` cũng không dùng để
   gắn nhãn hồi tố.
5. Không dùng `profit_*`, không dùng `ticker_prune` không có điều kiện `time`; universe = cột `in_universe` của
   shadow (nguồn `universe_pit`).

---

## 6. Cỡ mẫu tối thiểu & MDE (trung thực)

Ước lượng khối lượng đến 2027-04-06 (**ước lượng**, ngoại suy từ tháng 11/2026): ~20 episode mới/tháng ⇒ ~80
episode; tỷ lệ mang cờ ~20–25% (theo 11/41 + 3 OIG ngày 03/12) ⇒ ~15–20 episode G gộp, **mỗi nhóm riêng chỉ
~5–10**. DD-từ-picker: ~10/tháng ⇒ ~40 DD, trong đó G ~8–10.

Mô phỏng (`mde_calc.py`, Fisher một phía α = 0,05, 4.000 lần):
- **H3 (verdict):** tỷ lệ nền 76,5% ⇒ trần hiệu ứng rất thấp. n_G = 10 / n_CLEAN = 40: power 0,07 / 0,12 / 0,22
  khi p_G = 0,90 / 0,95 / 1,00. n = 20/60: 0,25 / 0,52 / 0,92. ⇒ **H3 gần như không thể kết luận trong 2026–2027.**
- **H1 (lợi suất, liên tục):** MDE một phía, power 0,8: 0,88 SD (10 vs 40), 0,62 SD (20 vs 80), 0,44 SD (40 vs 160).
- **H2 (crash):** nền CLEAN 10%, p_G = 0,35: power 0,45 (10/40), 0,75 (20/80), 0,95 (40/160); p_G = 0,25: 0,24 / 0,41 / 0,68.

**Cỡ mẫu tối thiểu để CHẤM xác nhận (H1/H2) một nhóm:** ≥ 20 episode nhóm đó có `fwd_12m` đã đáo hạn VÀ
≥ 60 episode CLEAN đã đáo hạn, trải ≥ 4 tháng-vào khác nhau. Dưới ngưỡng ⇒ kết quả nhóm đó = `INSUFFICIENT_N`,
**không** được diễn giải là "không có hiệu ứng". Theo tốc độ ước lượng, G_RLM và G_OIG **có thể không bao giờ đạt
ngưỡng** trước 2028 — ghi nhận trước.

---

## 7. Luật quyết định

### 7.1 Checkpoint 2027-04-06 (Bước 3.4) — chỉ quyết **giữ hiển thị / bỏ**; KHÔNG nâng picker

Đầu vào: H4 interim (các episode đã có đủ 63 phiên tính đến checkpoint), H3 mô tả, chất lượng vận hành.

| Kết luận | Điều kiện (khoá) |
|---|---|
| **BỎ nhãn đó** | (a) Vận hành: tỷ lệ ngày nhãn đó bị ẩn do stale > 50% số ngày từ khi bật, **hoặc** lỗi shadow làm funnel/picker thay đổi (vi phạm no-op 1B.2) — bất kỳ lần nào; **hoặc** (b) Ngược chiều mạnh: n_G ≥ 10 episode có 63 phiên VÀ trung vị `fwd_excess_63td` của G **cao hơn** CLEAN với p hoán vị một phía (chiều ngược) < 0,05 VÀ tỷ lệ `mdd_63td ≤ −30%` của G ≤ CLEAN. |
| **GIỮ hiển thị** (mặc định) | Mọi trường hợp còn lại, kể cả `INSUFFICIENT_N`. Tiếp tục ghi log đến checkpoint xác nhận. |
| **Lập PREREG v3 sớm** (ngoại lệ hẹp) | CHỈ khi n_G ≥ 20 có 63 phiên VÀ cả hai: chênh trung vị `fwd_excess_63td` (G − CLEAN) ≤ −10 điểm % với p hoán vị < 0,01, VÀ tỷ lệ `mdd_63td ≤ −30%` G ≥ 2× CLEAN. Kể cả khi đạt: chỉ được **soạn** PREREG v3 (lần nữa đi qua `quant-skeptic` + user), không đổi picker. |

### 7.2 Mốc xác nhận chính thức 2028-01-31 (H1/H2; chỉ episode đã trưởng thành 12M forward tại mốc) — quyết PREREG v3

| Kết luận | Điều kiện (khoá) |
|---|---|
| **Lập PREREG v3 cho `discretionary_dd_pick.py`** (thêm phạt nhãn vào score) | Nhóm đạt cỡ mẫu §6 VÀ H1 **hoặc** H2 của nhóm đó qua BH q = 0,10 trong họ 6 test, VÀ cùng chiều với prior §1, VÀ kết quả giữ chiều trong bản chỉ-episode-đầu. Sau đó: `quant-skeptic` CONFIRMED + user duyệt. |
| **Giữ hiển thị** | Không đạt BH nhưng chiều đúng prior, hoặc `INSUFFICIENT_N`. |
| **Bỏ nhãn đó** | Đạt cỡ mẫu VÀ chênh ngược chiều prior (G tốt hơn CLEAN) ở cả H1 và H2, hoặc CI 95% của chênh H1 loại trừ −5 điểm % (nhãn vô dụng về kinh tế). |

Không có luật "bỏ" nào dựa trên H3 (thiếu power — §6).

---

## 8. Xử lý `shadow_stale` (khoá)

- Hai TTL độc lập (đồng bộ `pillar2_live`): **P2** `p2_asof` tuổi > 35 ngày lịch ⇒ `p2_stale`; **ITF** L2 trễ
  > 5 phiên ⇒ `itf_l2_stale` (khi đó `itf_archetype_display = ""`). File shadow thiếu/không đọc được/sha lệch meta ⇒
  cả hai stale.
- `shadow_stale` trong log = mã hoá: `NONE` / `P2` / `ITF` / `BOTH` / `MISSING`.
- **Stale ≠ sạch.** Khối stale ⇒ trường nhãn tương ứng ghi `""` và episode **không được xếp vào CLEAN** cũng như
  nhóm G của khối đó (= `UNKNOWN` cho khối đó). Ví dụ: ITF stale ⇒ không biết có RLM hay không ⇒ episode loại khỏi
  phép so G_RLM vs CLEAN, nhưng vẫn dùng được cho G_Q1/G_OIG nếu P2 tươi.
- Tỷ lệ ngày stale từng khối báo cáo bắt buộc ở mọi checkpoint (dùng cho luật BỎ 7.1(a)).
- Ngày vào episode rơi vào thời gian stale ⇒ nhãn KHÔNG được bù về sau khi shadow tươi lại (nhãn tại ngày vào là cố định).

---

## 9. Đặc tả schema log (khoá)

Thư mục: `/home/trido/thanhdt/WorkingClaude/data/shadow_v22_logs/` (ngoài git). CSV UTF-8, header bắt buộc, dấu
phẩy, boolean `True`/`False`, rỗng = không có giá trị, ngày `YYYY-MM-DD`.

### 9.1 `triage_eval_log.csv` — writer: `discretionary_candidate_funnel.py` (Bước 1B.2), 1 dòng/(asof, ticker, lane)

| Cột | Kiểu | Nguồn / ý nghĩa |
|---|---|---|
| `asof` | date | ngày chạy funnel (ICT) |
| `ticker` | str | |
| `lane` | enum A/B/C | làn funnel; mã ở 2 làn ⇒ 2 dòng |
| `route` | str | route của dòng funnel (cùng giá trị cột `route` trong `discretionary_candidates_log.csv`); dùng xác định G_Q1 (§2) |
| `shadow_asof` | date | `p2_asof` của file shadow đọc được (rỗng nếu MISSING) |
| `shadow_stale` | enum | `NONE`/`P2`/`ITF`/`BOTH`/`MISSING` (§8) |
| `p2_q_route` | str | `p2_quartile_route_ig` (`Q1..Q4`/`OUT_OF_IG`/`NA_SMALL_ROUTE`/`SHADOW_ONLY_BANK`); rỗng nếu P2 stale |
| `p2_score` | float | `potential_score`; rỗng nếu P2 stale |
| `itf_arch` | str | **`itf_archetype_display`** của pillar2_live (KHÔNG đọc `ITF_ARCHETYPE` thô); rỗng nếu ITF stale |
| `out_of_ig` | bool | `p2_quartile_route_ig == "OUT_OF_IG"`; rỗng nếu P2 stale |
| `dilution_3y` | float | `Dilution_3Y` |
| `crp` | bool | `CAPITAL_RAISE_PENDING` |
| `insider_warn` | bool | `insider_sell_warning` |
| `picked_dd` | bool | `True` nếu `discretionary_pick_log.csv` có `(asof, ticker, picked=True)` cùng ngày |
| `skeptic_verdict` | enum/rỗng | verdict r1 của DD **gần nhất có ngày ≤ asof** cho mã, **chỉ khi `r1.json` đã tồn tại tại lúc ghi** (point-in-time: verdict ĐÃ BIẾT tại ngày ghi); không có ⇒ rỗng. Verdict mở **sau** lúc ghi không ghi/không sửa vào log — scorer join lúc chấm (§5.3) |
| `fwd_12m_due` | date | ngày phiên thứ 253 sau `asof` (T+1+252) theo lịch giao dịch VN; nếu chưa biết lịch tương lai ⇒ `asof + 365 ngày lịch` và scorer tính lại chính xác |
| `logged_at` | ts ISO +07:00 | thời điểm ghi dòng lần đầu (audit first-write-wins) |

### 9.2 `lag_shadow_log.csv` — writer: `lag_dd_pack.py` (Bước 1B.3), log-only, fail-soft

| Cột | Kiểu | Ý nghĩa |
|---|---|---|
| `asof` | date | `asof` của gói LAG DD |
| `ticker` | str | |
| `release_date` | date | ngày công bố KQKD kích hoạt LAG (khoá sự kiện) |
| `lag_status` | str | `status` của gói `data/lag_dd/<MÃ>_<date>.json` |
| `flags_hash` | str | sao chép `flags_hash` gói (chứng minh log không đổi gate) |
| `shadow_asof` / `shadow_stale` / `p2_q_route` / `p2_score` / `itf_arch` / `out_of_ig` / `dilution_3y` / `crp` / `insider_warn` | | như §9.1 |
| `fwd_25td_due` | date | phiên thứ 26 sau `asof` (T+1+25) |
| `logged_at` | ts ICT | |

Khoá idempotent `(ticker, release_date)`, first-write-wins. Chấm hậu kiểm (mô tả, KHÔNG phải test xác nhận, KHÔNG
có luật quyết định ở PREREG này): `fwd_excess_25td` (giá vào T+1), MAE 25 phiên, theo `p2_q_route`/`itf_arch`.
**Không có trường nào của log này được hiển thị trong tin duyệt `lag_dd_pack.py`** (§9.1 Q1 user: 0 thay đổi tin duyệt).

### 9.3 Yêu cầu cài đặt (kiểm ở 1B.2/1B.3)
- Fail-soft: lỗi ghi log không được làm hỏng funnel/picker/LAG pack (bọc try, ghi lỗi ra stderr + bus `error`).
- Unit test: ghi atomic; chạy 2 lần cùng `asof` ⇒ số dòng không đổi; no-op khi shadow thiếu (funnel/picker y hệt).
- 0 token shadow (`p2_`, `ITF_`, `Q1_WATCH`, `shadow_v22`) trong `data/golive_v23_status.json` và input planner.

---

## 10. Việc KHÔNG làm / rào chắn

- Không đổi `W_V/W_E/W_R`, `R_SCORE`, `score`, thứ tự picker trước khi PREREG v3 (nếu có) được duyệt.
- Không dùng nhãn làm cổng mềm cho DD/mua; hiển thị luôn kèm banner tuổi dữ liệu.
- Không thêm nhóm/ngưỡng/chân trời sau khi thấy dữ liệu (mọi thay đổi ⇒ ERRATA + tăng N_trials, công bố).
- Không chấm H1/H2 trước 2028-01-31 dưới dạng xác nhận; mọi số interim gắn nhãn `INTERIM`.

## 11. Nguồn số đo trong file này
- 76,5% (13/17), 8/5/4: `for f in research/dd_*/skeptic/r1.json` đọc `verdict` (phiên 2026-12-04).
- 10 picks, 105 mã, 83/22 mã mới: pandas trên `data/discretionary_pick_log.csv`, `data/discretionary_candidates_log.csv` (2026-12-04).
- Power/MDE: `mde_calc.py` → `mde_calc.out` (cùng thư mục; `$DNA_PYEXE`, seed 20261204).
- Cột shadow (`itf_archetype_display`, `p2_quartile_route_ig`, TTL 35 ngày / 5 phiên): `wt-pillar2-live-1a2/bin/pillar2_live/run_shadow_v22.py` (`descriptive_p2`, `build_frame`, hằng `P2_TTL_DAYS`, `ITF_L2_MAX_STALE_SESSIONS`).
