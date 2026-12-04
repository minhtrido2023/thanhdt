# F8 phần (2) — Đề xuất đưa `bank_aq_quarterly_2026Q3.csv` vào Pillar2 (CHƯA CODE)

> Job Taylor_20261204_053137 (vòng 2 sau arch-reviewer NEEDS_CHANGES `ARCH_REVIEW_F8_R1.json.txt`).
> Thay bản đề xuất trên bus `bank-aq-f8-consumer-prep` (05:04Z). **Chưa sửa `pillar2_live`**: module đang
> được sửa ở nhánh `feat/pillar2-live-1a2` (HEAD 6d0f66113 + r2 chưa commit). Số dòng `bin/pillar2_live/*`
> dưới đây đọc từ **cây làm việc r2 chưa commit** của worktree `wt-pillar2-live-1a2` ngày 04/12, có thể trôi.

## 0. Đính chính bản đề xuất cũ

| Bản cũ nói | Thực tế (đo 04/12) |
|---|---|
| "áp cho `run_shadow_v22.py:514`" | `run_shadow_v22.py` **không có trên master** (chỉ có ở nhánh `feat/pillar2-live-1a2`, `bin/pillar2_live/`). Dòng 514 là `adv_cust_ta`. Chỗ `tail(1)` của bank là **`run_shadow_v22.py:644`** (`bk_last = bk.groupby("ticker").tail(1)`), đọc file ở `:632`. |
| "`--bank-aq-source` (`run_shadow_v22.py:876`)" | Ở **`:1146`** (`choices=["fiinprox"]`); `:876` là docstring `decide_p2_cache`. |
| "27 NH, 18 NH có Q3, 9 NH Đợt 2 vẫn Q2, PCB không có trong file" | File hiện tại (sha `8c5fc833…`): **28 mã**, 1.416 dòng; **24 mã có 2026Q3** (NIM NaN cả 24, cờ `nim_withheld_formula_mismatch`); 4 mã dừng 2026Q2: BAB, PGB, SGB, VBB; **PCB có mặt** — đúng 1 dòng 2026Q3, cờ `no_fiinpro_history`. Lịch sử ≤2026Q2 == fiinprox (1.392 dòng, `DataFrame.equals` = True). |
| "parity lịch sử: mọi asof < 2026-11-14 điểm + cờ GIỐNG HỆT" | Chỉ đúng nếu fallback NIM **giới hạn theo cờ** (mục 1). Fallback "theo cột, quý gần nhất có NIM" kiểu cũ sẽ lấp 7 dòng lịch sử NIM trống (BAB 2016Q4, KLB 2014Q4/2015Q4, TPB 2016Q4, VBB 2017Q4, VIB 2014Q4, VPB 2014Q4 — `flags` rỗng) ⇒ **đổi lịch sử**. |
| Consumer cờ stale: chỉ `p4:600`, `p6:512` | `p6:512` là `tail(1)`, không phải cờ stale. Kiểm kê đủ ở mục 5. |

Đo bằng: `pandas` so `data/bank_aq_quarterly_2026Q3.csv` vs `data/fiinprox_bank_ratios_quarterly_20260914.csv`
(lệnh trong bus finding); kiểm kê consumer bằng `grep -rn --include=*.py -E "BANK_AQ_STALE|bank_aq_stale"` trên
`pillar2_v2_itf_20261202/`, `pillar2_v21_shadow_20261203/`, `pillar2_potential_20261202/`, `pillar2_rating_eval_20261203/`,
`wt-pillar2-live-1a2/bin/`, `mike/bin/` (mike/bin: 0 hit).

## 1. NIM — fallback HẸP, theo cặp, có trần

Quy tắc (áp trên khung `bk` đã sort `ticker, year, quarter`, TRƯỚC khi merge vào panel):
1. **Chỉ** dòng có cờ `nim_withheld_formula_mismatch` được fallback. Khớp cờ bằng **tách theo `|`**
   (`"nim_withheld_formula_mismatch" in str(flags).split("|")`), KHÔNG so bằng cả chuỗi: dòng PCB mang cờ kép
   `no_fiinpro_history|nim_withheld_formula_mismatch`. Dòng NIM trống không cờ (7 dòng lịch sử
   2014-2017) giữ NaN như hiện nay ⇒ parity lịch sử theo cấu trúc.
2. Lấy **cặp** `nim_pct` + `d_nim_4q` từ **cùng một quý** = quý gần nhất TRƯỚC đó của cùng mã có `nim_pct`
   hữu hạn; ghi `nim_quarter` (vd `2026Q2`). Không ghép `nim_pct` quý A với `d_nim_4q` quý B.
3. **Trần ≤ 2 quý** (q_idx dòng − q_idx nguồn NIM ≤ 2). Quá trần, hoặc không có quý nguồn nào (PCB) ⇒ NaN **đồng loạt** cho cả cặp + cờ
   `BANK_NIM_STALE`. (Hệ quả về sau: 2027Q3 có `d_nim_4q` NaN vì lag-4 là quý bị giữ lại — trần xử lý.)
4. PIT: quý nguồn NIM < quý dòng ⇒ `known` của nguồn ≤ `bank_known` của dòng ⇒ không nhìn trước.
5. NPL/LLR/CASA của 2026Q3 lấy thẳng (không fallback).

Hệ quả cross-section tại asof ≥ 2026-11-14: 27 mã có NIM đều ở vintage 2026Q2 (công thức FiinPro) ⇒
`a2` (20%) đồng nhất; NPL/LLR/CASA ở 2026Q3 cho 24 mã. Không đổi trọng số 5×20%.

## 2. Mã chưa đủ lịch sử — luật CHUNG (theo quyết định điều phối viên; không hardcode mã nào)

**Điều kiện** (tính PIT tại asof, trên các dòng đã biết của từng mã):
- `n_same_basis` = số quý **liên tiếp** (theo `q_idx`) kết thúc tại quý mới nhất đã biết, cùng cơ sở công thức.
  Mã có lịch sử FiinPro: dòng FiinPro + dòng OCR kế tiếp tính chung (NIM xử lý riêng ở mục 1). Mã mang cờ
  `no_fiinpro_history` (tách theo `|`): chỉ có dòng OCR, nên chỉ đếm dòng OCR.
- `BANK_AQ_NO_HISTORY` = (quý mới nhất đã biết ≥ `BANK_OCR_FROM` = 2026Q3) **và** (`n_same_basis` < 5).
- Cờ `no_fiinpro_history` cho biết vì sao mã thiếu lịch sử; nó **không** tự giữ cờ vĩnh viễn: đủ 5 quý thì
  thoát, kể cả khi dòng cũ (hoặc build sau) vẫn ghi `no_fiinpro_history`.

**Mốc `≥ 2026Q3` là phần Taylor thêm, cần Mike xác nhận.** Nếu áp "<5 quý" cho mọi asof thì lịch sử đổi:
221 dòng (mã, quý) trong 28 mã, năm 2010-2020, có dưới 5 quý liên tiếp (đo trên
`data/bank_aq_quarterly_2026Q3.csv`, gồm cả đoạn đứt quãng). Với mốc này, mọi asof < 2026-11-14 không đổi theo
cấu trúc. Tại quý mới nhất của từng mã hiện chỉ có 1 mã dính: PCB (1 quý).

**Tác động:** `bank_quality_score` và `score_b` (tức `potential_score_bank_b`, `potential_score`,
`potential_score_{5 cấu hình}` của dòng bank đó) = NaN. `inv_pb`, `BANK_VALUE_Q4_FLAG`, `c5_risk` giữ nguyên
(không dùng số AQ).

**NaN bằng cách nào: loại khỏi `ref_m` VÀ gán NaN sau khi chấm.** Trong nhánh BANK của `score_all_routes`
(`score_v2c3.py` ~:625): truyền `ref_m & ~no_hist` vào `_score_bank_slice`, rồi đặt NaN cho dòng `no_hist`.
Chỉ loại khỏi `ref_m` là chưa đủ, vì `cross_section_norm` vẫn chấm dòng ngoài tham chiếu. Chỉ NaN hậu kiểm thì
mã bị coi là không so được vẫn neo percentile của các NH khác. Hệ quả: điểm NH khác bằng đúng điểm khi mã đó
không nằm trong tham chiếu (khác so với code hiện tại nếu mã đó đang `in_universe`; PCB có `in_universe` hay
không: chưa đo).

**Consumer của cờ mới** (cờ chưa tồn tại; số dòng theo cây r2 `74bc42dcf`):

| File:chỗ | Việc phải làm |
|---|---|
| `score_v2c3.py` ~:597-602, ~:625 | SINH cột `BANK_AQ_NO_HISTORY`; loại khỏi ref + NaN |
| `run_shadow_v22.py` khối nạp AQ ~:632-646 | tính `n_same_basis` TRƯỚC `tail(1)`, merge vào `cur` |
| `run_shadow_v22.py` danh sách cột ~:111, ~:132 (`V21_KEEP`) | thêm cột để xuất CSV |
| `run_shadow_v22.py::descriptive_daily` ~:755-765 | thêm vào dict `flags` ⇒ hiện trong `risk_flags_summary` |
| `read_latest()` (consumer Pha 1B) | nhận cờ qua `risk_flags_summary`; `potential_score` NaN phải được chấp nhận |
| `run_shadow_v22.py::run_lock_cohort` ~:1032-1040 | đọc `potential_score`; phần `ig` đã loại BANK, phần merge baseline phải chịu NaN |
| `selfcheck_parity.py` ~:105-110 | thêm cột vào danh sách cột mới được phép |

`p2_quartile_route_ig` đã là `SHADOW_ONLY_BANK` và `ig` loại BANK ⇒ xếp hạng non-bank không đổi. `mike/bin`
không có consumer nào của `run_shadow_v22`/`read_latest` (grep 04/12).

**Selfcheck đề xuất** (fixture, không phụ thuộc dữ liệu sống):
- **b — chưa đủ quý:** mã X có 1 dòng 2026Q3 (cờ kép) và mã Y có 4 quý liên tiếp tới 2026Q3 ⇒ X, Y có
  `bank_quality_score`/`potential_score` NaN và cờ bật. Mọi mã khác bằng **từng bit** so với lần chạy mà X, Y có
  `in_universe=False`. Không đổi số quý + đổi một cột không liên quan ⇒ cờ không đổi.
- **c — đủ quý:** thêm quý cho X tới đủ 5 liên tiếp (dòng đầu vẫn mang `no_fiinpro_history`) ⇒ cờ tắt, điểm hữu
  hạn. Thiếu một quý ở giữa (5 dòng không liên tiếp) ⇒ cờ vẫn bật.
- **lịch sử:** asof < 2026-11-14, nguồn fiinprox hoặc file mới ⇒ 0 ô khác, cột cờ toàn False.

**Điều kiện thoát:** `n_same_basis` ≥ 5 (đủ quý t..t−4 để có `d_npl_4q`). **Không** phụ thuộc NIM khớp công
thức FiinPro. PCB: sớm nhất khi nạp đủ 2026Q3..2027Q3, biết theo luật KD từ 2027-11-14. Lúc đó NIM của PCB vẫn có
thể trống ⇒ chấm trên 4 trục còn lại (`min_axes=2`), kèm `BANK_NIM_STALE`.

## 3. MỘT helper chung + test parity

Hiện có 3 bản sao logic "dòng bank đã biết tại thời điểm t":
- `pillar2_v2_itf_20261202/p2_build_panel_v2.py:1607-1627` (panel: `merge_asof` theo `bank_known`),
- `pillar2_v2_itf_20261202/p6_export_shadow_v2.py:500-512` (live cũ: `tail(1)`),
- `wt-pillar2-live-1a2/bin/pillar2_live/run_shadow_v22.py:631-644` (port live: `tail(1)` sau lọc `bank_known <= asof`).

Đề xuất `bin/pillar2_live/bank_aq.py` (hoặc `mike/bin/bank_aq_lib.py` nếu research dùng chung):
`prepare_bank_aq(path) -> DataFrame` (q_idx, d_nim_4q, d_npl_4q, bank_quarter, bank_known theo `p2.KD_Q/KD_Y`,
fallback NIM mục 1, cờ mục 2) và `bank_aq_asof(prep, asof) -> 1 dòng/mã`. p2 `merge_asof` và cả hai `tail(1)`
đều tiêu thụ `prepare_bank_aq`. **Test parity**: với lưới asof (mọi ngày giao dịch 2014→nay, hoặc mẫu ≥200 ngày
gồm 2026-08-14, 2026-11-13, 2026-11-14), `bank_aq_asof(prep, t)` == hàng `merge_asof` của panel tại t cho mọi mã
(so từng cột, NaN==NaN). Thêm: panel p2/p4 trước vs sau với nguồn = fiinprox ⇒ khác 0 ô (chân control);
nguồn = file mới, asof < 2026-11-14 ⇒ khác 0 ô; asof ≥ 2026-11-14 ⇒ chỉ khác ở mã ngân hàng, cột AQ.

## 4. Cờ stale theo quý (cùng luật KD)

Nhánh `feat/pillar2-live-1a2` r2 đã có `score_v2c3.bank_aq_stale_by_quarter()` (`score_v2c3.py:526`, dùng ở `:602`):
stale = `bank_quarter` < quý mới nhất có `q_end + KD_Q/KD_Y <= time` — **cùng luật** `bank_known` của p2
(`p2_build_panel_v2.py:66-67, 1619`). Giữ, không viết lại. Cần bổ sung selfcheck:
- "không đổi quý + một phần không liên quan đổi ⇒ không bật/tắt cờ";
- "quý mới vừa nạp (asof vượt `q_end+45`) ⇒ cờ stale tắt cho mã đã có quý đó; mã chưa có (BAB/PGB/SGB/VBB) ⇒ bật";
- `BANK_NIM_STALE` bật đúng khi vượt trần 2 quý.
- PIT Release_Date: 24/24 mã Q3 có `Release_Date` ≤ 2026-11-02 ≤ `q_end+45` = 2026-11-14 (6 mã Đợt 2: ABB 10-22,
  BVB 10-28, KLB 10-26, NVB 10-29, PCB 11-02, VAB 10-27; nguồn `research/bank_aq_ocr_2026q3/out/verification_2026q3.csv`,
  cột lấy từ `ticker_financial.Release_Date`) ⇒ luật KD không bao giờ sớm hơn ngày công bố thật ở quý này.

## 5. Kiểm kê consumer `BANK_AQ_STALE_2026Q2` / `bank_aq_stale` (đủ, đo 04/12)

| File:dòng | Vai trò |
|---|---|
| `pillar2_v2_itf_20261202/p4_scorecards_v2.py:600` | SINH cờ (hardcode `t_dt > 2026-08-14`) |
| `pillar2_v2_itf_20261202/p5_validate_v2.py:783` | đọc (danh sách cờ) |
| `pillar2_v2_itf_20261202/p6_export_shadow_v2.py:610, 633, 664` | xuất cột / bảng / đếm `bank_aq_stale_2026q2` |
| `pillar2_v21_shadow_20261203/export_shadow_v21.py:507, 538, 556, 581` | `bank_aq_stale` = alias; xuất + đếm |
| `pillar2_v21_shadow_20261203/selfcheck_v21.py:138-142` | assert `bank_aq_stale=27` ⇒ **sẽ đổi** khi stale theo quý |
| `pillar2_rating_eval_20261203/r3_export_descriptive_shadow.py:54` | đọc `bank_aq_stale` |
| `pillar2_potential_20261202/p3_scorecards.py:530` | SINH cờ (hardcode như p4) |
| `pillar2_potential_20261202/p5_export_shadow.py:484, 514` | xuất + đếm |
| `pillar2_potential_20261202/p6_selfcheck.py:1117` | kiểm cờ có mặt |
| `wt-pillar2-live-1a2/bin/pillar2_live/score_v2c3.py:526, 602` | SINH cờ theo quý (r2) |
| `wt-pillar2-live-1a2/bin/pillar2_live/run_shadow_v22.py:16, 95, 111, 132, 151, 713, 762` | alias + xuất + `BANK_AQ_STALE` |
| `wt-pillar2-live-1a2/bin/pillar2_live/selfcheck_parity.py:109, 346` | test `bank_aq_stale_by_quarter` |

**Đề xuất: GIỮ tên cột `BANK_AQ_STALE_2026Q2`** (đánh dấu DEPRECATED trong docstring, như r2 đang làm) — đổi
tên kéo theo ≥9 file research đã khoá/đã pin. Research đã khoá (p3/p4 pillar2_potential, v2_itf) KHÔNG sửa;
chỉ `pillar2_live` đổi ngữ nghĩa, và `selfcheck_v21.py:140` (`=27`) cần ghi chú rằng con số thuộc bản hardcode.

## 6. Thứ tự

1. F8 (1)+(3) (`lag_dd_pack`) merge — độc lập với Pillar2.
2. `feat/pillar2-live-1a2` qua arch-reviewer + merge.
3. Nhánh mới: helper mục 3 + fallback mục 1 + luật `BANK_AQ_NO_HISTORY` mục 2 + choice `bank_aq` cho `--bank-aq-source` (`run_shadow_v22.py:1146`),
   mặc định vẫn `fiinprox` tới khi parity test + quant-skeptic CONFIRMED trên điểm NH asof ≥ 2026-11-14.
