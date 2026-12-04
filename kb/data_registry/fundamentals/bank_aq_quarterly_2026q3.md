---
kind: derived-file
status: PARTIAL — NPL/CASA/LLR 2026Q3 đủ 24/24 mã IU; nim_pct 2026Q3 = NaN (build script để trống); consumer DUY NHẤT trên main = `bin/lag_dd_pack.py::read_bank_ratios` (F8, merge 04/12, chỉ hiển thị NPL/LLR/CASA); Pillar2 (p2/p4/p6) CHƯA chuyển, xem 'Việc phía consumer'
source: mike/data/bank_aq_quarterly_2026Q3.csv
group: fundamentals
writer: mike/agents/Taylor/research/bank_aq_ocr_2026q3/build_bank_aq_2026q3.py (chạy TAY; job Taylor_20261204_023402, Taylor_20261204_030517; vòng sửa sau quant-skeptic REFUTED: Taylor_20261204_032644). Self-check: check_after.py cùng thư mục
upstream: BCTC hợp nhất Q3/2026 gốc (static2.vietstock.vn + VPBank IR + cafef cho VIB) · vnstock VCI balance_sheet/income_statement · mike/data/fiinprox_bank_ratios_quarterly_20260914.csv (2010Q1..2026Q2)
created: 2026-12-04
owner: Taylor
updated: 2026-12-04
---

# `bank_aq_quarterly_2026Q3` — File kế nhiệm NPL/NIM/CASA/LLR ngân hàng (24 mã IU, tới `2026Q3`)

File kế nhiệm cho `mike/data/fiinprox_bank_ratios_quarterly_20260914.csv`: 1.392 dòng `2010Q1..2026Q2` giữ nguyên + 24 dòng `2026Q3` (Đợt 1: 18 mã, Đợt 2: 6 mã) = **1.416 dòng dữ liệu** (1.417 dòng kể cả header), schema 8 cột giữ nguyên: `ticker, year, quarter, npl_ratio_3_5_pct, nim_pct, casa_ratio_pct, llr_coverage_pct, flags`.

**sha256 file giao:** `8c5fc833240ec8fcba5f741bf2917fb49a99c8fed284c3f2f965459a84ea8544`. quant-skeptic CONFIRMED (confidence medium, `mike/logs/verify_20261204_052632_3006773.log`).

> **Bố cục thư mục writer (04/12):** dữ liệu trung gian (`.csv`, `.json` gồm `vnstock_vci_cache.json`, `ocr_150dpi/`, `ocr_300dpi/`) nằm trong `out/` — **git-ignored**, chỉ còn trên đĩa. PDF gốc vẫn ở `pdfs/`, `pdfs_q2/`.

## Phạm vi & Kết quả Đợt 1 (18 mã, 2026-12-04)

- **18/18 mã full OCR + VCI, 3 bất biến = 0 VND:** `VCB, BID, CTG, TCB, MBB, ACB, VPB, VIB, HDB, STB, SHB, TPB, MSB, OCB, LPB, EIB, NAB, SSB`.
  - A1: `g1..g5 [+ ký quỹ/chờ xử lý] == table_total`; A2: `table_total == VCI gross_loans`; C: `CASA_total == VCI deposits_from_customers`.
  - B (provision OCR == VCI): 6 mã OCR trực tiếp (`BID, CTG, SHB, OCB, EIB, VIB`); 12 mã còn lại dùng thẳng `VCI provision`.
- **VIB**: PDF hợp nhất Q3 soát xét lấy từ cafef (`cafef.vn/du-lieu/Ajax/PageNew/FileBCTC.ashx?Symbol=VIB&Type=1&Year=2026`), sha256 `21ab3ac7…04ce4e4`; chất lượng nợ p65 (TM 44.1, cột "Cho vay khách hàng"), tiền gửi p45, dự phòng TM 10/40. Đối chiếu thêm: VIB tự công bố nợ xấu 2,29% trên mẫu số RỘNG (573.832.560) — tính lại khớp; cột trong file KHÔNG dùng mẫu số này.

## Đợt 2 — 6 mã (2026-12-04): `ABB, BVB, KLB, NVB, PCB, VAB` ⇒ 24/24 mã IU

- Danh sách = mã BANK có `in_universe=True` trong `universe_pit` @2026-12-03 chưa thuộc Đợt 1. `BAB, VBB` (`EXIT_LIQ`) và `PGB, SGB` (`PENDING_LIQ`) **ngoài IU, không OCR** (theo `mike/logs/verify_20261204_052632_3006773.log`).
- 18 dòng Đợt 1 không đổi byte: bỏ 6 dòng mới thì ra đúng sha Đợt 1 `1db25f9cff69edb679ea654878026e078c17ee4bc2aae3ee0d92d2e2f6b5634f` (phép thử của quant-skeptic, cùng log).
- `PCB` không có lịch sử FiinPro ⇒ flag `no_fiinpro_history|nim_withheld_formula_mismatch`; **không có back-verify tử số so FiinPro** cho mã này (chỉ có bất biến tổng + chứng thực từng ô; `g1` đọc ảnh p32).
- Số Q3 là bản quý, có thể đổi khi soát xét/kiểm toán.

## Định nghĩa cột (trùng cho lịch sử và `2026Q3`, trừ ghi chú ở `nim_pct`)

| Cột | Định nghĩa | Mẫu số |
|---|---|---|
| `npl_ratio_3_5_pct` | (nợ nhóm 3+4+5) / (dư nợ cho vay KH − dự phòng) × 100 | **RÒNG** (`gross_loans − provision`), KHÔNG phải tỷ lệ nợ xấu ngân hàng công bố |
| `llr_coverage_pct` | dự phòng rủi ro cho vay KH / (nhóm 3+4+5) × 100 | nợ xấu tuyệt đối |
| `casa_ratio_pct` | tiền gửi không kỳ hạn (narrow: không ký quỹ, không vốn chuyên dùng; `ACB` loại cả dòng tiết kiệm không kỳ hạn tách riêng) / tổng tiền gửi KH × 100. `VIB` giữ nguyên dòng cộng (gồm 455 tr tiết kiệm KKH, ~0,0001pp) | tổng tiền gửi KH |
| `nim_pct` (`2026Q3`) | **NaN** ở cả 24 dòng, flag `nim_withheld_formula_mismatch` — do `build_bank_aq_2026q3.py` ghi (hằng `NIM_WITHHELD_FLAG`), không sửa tay. Proxy VCI (`NII_9T × 4/3 / avg(EA 4 mốc)`) chỉ nằm ở bản tham chiếu `out/bank_aq_quarterly_2026Q3_with_vci_nim.csv` | — |

## Back-verify `2026Q2` theo từng cột — Đợt 1 (so FiinProX; đơn vị pp)

Lệnh: `python3 backverify_cols.py` trong thư mục writer → `out/backverify_q2_cols.csv`.

| Cột / phép thử | n mã | MAE | trung vị | max | số mã ≤0,01 |
|---|---:|---:|---:|---:|---:|
| `npl` mẫu số RÒNG (đang dùng) | 9 | 0,0122 | 0,0002 | 0,108 (`SHB`) | 8 |
| `npl` mẫu số GỘP (đã bỏ) | 9 | 0,0689 | 0,0202 | 0,337 (`STB`) | 0 |
| `llr` | 9 | 0,6212 | 0,0003 | 5,589 (`SHB`) | 8 |
| `npl×llr/100` == `prov/(gross−prov)` (VCI, không cần OCR) | 18 | 0,0002 | 0,0001 | 0,0007 | 18 |
| `casa` narrow (đang dùng) | 13 | 0,0006 | 0,0000 | 0,008 (`BID`) | 13 |
| `casa` strict | 13 | 0,107 | 0,0000 | 1,385 (`ACB`) | 12 |
| `nim` | 18 | **0,118** | 0,055 | **0,804** (`SHB`) | 3 |

- Bảng trên dùng `data/bank_npl_coverage_primary_20260828.csv` (OCR Q2 cũ, 9 mã). Dòng `SHB` của file đó lấy bản Q2 **chưa soát xét** (có thêm lỗi OCR 1.000 tr ở nhóm 4 và dự phòng 11.280.513 ≠ VCI 11.058.236) ⇒ lệch `SHB` ở bảng này KHÔNG phải lỗi định nghĩa; xem mục SHB bên dưới. File đó không sửa trong job này.
- ⚠️ Phép thử tích `npl×llr == prov/(gross−prov)` là **tautology** (NPL triệt tiêu) — không kiểm được tử số. Tử số được kiểm THẬT ở mục kế tiếp.
- `STB, OCB, EIB, NAB, SSB` chưa có số CASA OCR Q2 để back-verify CASA.
- ⚠️ **Bẫy NIM — chuỗi CHƯA liền**: `d_nim`/`d_nim_4q` tại `2026Q3` chứa sai số công thức (|lệch Q2| > 0,1pp ở `SHB` +0,80, `LPB` −0,26, `VCB` +0,22, `CTG` +0,19, `MBB` +0,12, `VPB` +0,10). `SHB` 2,145→2,965 không được đọc là cải thiện thật.

**Đợt 2** (`out/backverify_2025q4_numerator.csv`, `out/backverify_q2_pdf_numerator.csv`; Δ theo pp so FiinPro; `PCB` không có lịch sử):

| Mã | 2025Q4 Δnpl / Δllr | Q2 PDF Δnpl / Δllr |
|---|---|---|
| `ABB` | -0.0002 / -0.0003 | -0.0000 / +0.0000 |
| `BVB` | +0.0003 / -0.0001 | +0.0002 / +0.0003 |
| `KLB` | -0.0004 / -0.0001 | +0.0001 / -0.0002 |
| `NVB` | +0.0001 / -0.0000 | -0.0002 / -0.0001 |
| `VAB` | +0.0004 / -0.0003 | -0.0044 / +0.3476 |

## Back-verify THẬT tử số NPL (nhóm 3+4+5) — Đợt 1, 2026-12-04, job Taylor_20261204_032644 (Đợt 2: bảng cuối mục Đợt 2 phía trên)

Hai phép thử độc lập, tử số KHÔNG triệt tiêu (so `npl` và `llr` FiinPro với mẫu số/dự phòng VCI cùng kỳ). Ngưỡng đạt: |Δnpl| ≤ 0,01pp và |Δllr| ≤ 0,5pp. `check_after.py` assert cả hai.

| Phép thử | Lệnh → output | Đạt | Không đạt |
|---|---|---|---|
| Cột so sánh **31/12/2025** của chính bảng chất lượng nợ trong PDF Q3 vs FiinPro `2025Q4` (18 mã) | `python3 backverify_2025q4.py` → `out/backverify_2025q4_numerator.csv` | **17/18**, max \|Δnpl\| 0,0004pp, max \|Δllr\| 0,0005pp | `VCB` (Δllr −1,13pp): cột 31/12/2025 ghi "trình bày lại", FiinPro giữ số kiểm toán gốc; tử số Q2 của VCB đã khớp ở bảng trên |
| PDF hợp nhất **Q2/2026 gốc** (tải mới, `pdfs_q2/`, git-ignored) vs FiinPro `2026Q2` — 9 mã chưa từng có OCR Q2 + `SHB` 2 bản | `python3 backverify_q2_pdf.py` → `out/backverify_q2_pdf_numerator.csv` | **9/9** `VPB HDB TPB MSB OCB LPB EIB NAB SSB` (max \|Δnpl\| 0,0005pp, \|Δllr\| 0,0005pp) + `SHB` bản soát xét | `SHB` bản quý chưa soát xét (Δnpl −0,109pp, Δllr +3,96pp) |

Mỗi bảng Q2 được neo bằng tổng bảng == VCI gross Q2 (`sum_minus_vci` = 0); ô OCR hỏng được giải bằng tổng (`SSB` nhóm 3 = 470.543; `LPB` nhóm 1) hoặc đọc ảnh trang.

### SHB — đã tìm ra nguyên nhân, KHÔNG gắn cờ gãy chuỗi
- FiinPro `2026Q2` SHB = **BCTC bán niên hợp nhất ĐÃ SOÁT XÉT** (28/08, cafef): nhóm 3/4/5 = 2.205.958 / 4.115.492 / 8.053.892 ⇒ 14.375.342 tr, khớp FiinPro (Δnpl −0,0005pp, Δllr 0,0000pp).
- Bản quý Q2 chưa soát xét (30/07, p25, đọc ảnh): 2.070.284 / 4.249.266 / 7.352.528 ⇒ 13.672.078 tr (thấp hơn 4,9%). Sau soát xét, SHB chuyển thêm ~0,70T sang nợ xấu.
- `2025Q4` SHB (cột so sánh PDF Q3) khớp FiinPro tuyệt đối ⇒ cùng định nghĩa.
- Dòng `2026Q3` (BCTC quý chưa soát xét — Q3 chỉ có một bản) nằm đúng cơ sở FiinPro dùng cho các quý không soát xét. Δ`2026Q2→Q3` trong file (LLR 76,925→81,665) là trên cơ sở Q2 đã soát xét, cùng cách FiinPro ghép chuỗi. Số "82,51→81,67" của quant-skeptic dùng Q2 chưa soát xét. Rủi ro còn lại: số Q3 có thể đổi khi soát xét/kiểm toán (với SHB, Q2 tăng tử số 5%).

### EIB, STB — số thật theo BCTC gốc
- `EIB`: dư nợ KH 188,03T (Q2) → 151,87T (Q3, −19%). Bảng PDF Q3 p25 và VCI khớp nhau; tổng tài sản VCI 266→241T và tiền gửi 170,6→158,3T giảm cùng chiều. Nợ xấu tuyệt đối 5,79T → 3,97T (nhóm 5: 3,17 → 1,67T); dự phòng Q3 1.644.499 tr OCR == VCI ⇒ LLR 31,7 → 41,4 là số thật. Nguyên nhân thu hẹp CHƯA đọc được từ thuyết minh (không phải lỗi dữ liệu).
- `STB`: dự phòng Q3 = gross 700.346.512 − cho vay KH ròng 682.456.509 (BCĐKT p3 gốc) = 17.890.003 tr == VCI; Q2 là 27,18T. Nợ xấu tuyệt đối 47,9T → 51,4T ⇒ LLR 56,7 → 34,8 là số thật theo BCTC. Vì sao dự phòng giảm 9,3T (vd dùng dự phòng xử lý nợ) CHƯA đối chiếu với thuyết minh biến động dự phòng.

### Kiểm chứng từng ô chép tay (thay cho bất biến tổng, vì bất biến tổng không bắt được lỗi bù trừ)
`attest_cells()` trong build script: mỗi ô nhóm 1–5/ký quỹ/tiền gửi KKH phải được chứng thực bằng một trong: số khớp nguyên văn trong OCR của chính mã đó · đọc ảnh (`VISUAL_ATTESTED`, ghim cả trang lẫn GIÁ TRỊ) · tổng các dòng con (OCB tiền gửi KKH) · là ô DUY NHẤT chưa chứng thực trong bảng (suy ra từ A1+A2). Có ≥2 ô cho vay chưa chứng thực thì build fail. Đột biến 2026-12-04: số VPB cũ (15.176.803/39.868.949) → chặn; TCB ±100 tr bù trừ nhóm 1/3 → chặn; OCB tiền gửi KKH +0,1 tr → chặn. Cột `attest` trong `out/verification_2026q3.csv`.
- `VPB` đã sửa: nhóm 4 = 15.176.903, ký quỹ = 39.868.849 (ảnh p40). Ảnh hưởng tới số trong file < 0,0005pp ⇒ file giao không đổi byte.

## Số trên mẫu số GỘP (chỉ để tham chiếu, KHÔNG nằm trong file dữ liệu)

Cột `npl_gross_basis_pct` của `out/verification_2026q3.csv`. So với tỷ lệ công bố/`bank_lens_v3` dùng số này, không dùng cột trong file.

| Mã | GỘP | RÒNG (trong file) |
|---|---:|---:|
| `VCB` | 0.706 | 0.718 |
| `BID` | 1.854 | 1.879 |
| `CTG` | 1.204 | 1.228 |
| `TCB` | 1.272 | 1.290 |
| `MBB` | 1.667 | 1.691 |
| `ACB` | 1.188 | 1.201 |
| `VPB` | 3.118 | 3.171 |
| `VIB` | 3.201 | 3.245 |
| `HDB` | 3.423 | 3.478 |
| `STB` | 7.334 | 7.527 |
| `SHB` | 2.221 | 2.262 |
| `TPB` | 2.104 | 2.129 |
| `MSB` | 2.698 | 2.733 |
| `OCB` | 3.989 | 4.084 |
| `LPB` | 1.871 | 1.893 |
| `EIB` | 2.616 | 2.645 |
| `NAB` | 1.606 | 1.623 |
| `SSB` | 2.276 | 2.314 |
| `ABB` | 1.419 | 1.437 |
| `BVB` | 2.884 | 2.923 |
| `KLB` | 1.985 | 2.017 |
| `NVB` | 4.874 | 4.936 |
| `PCB` | 2.848 | 2.889 |
| `VAB` | 1.380 | 1.390 |

## Consumer (kiểm 2026-12-04)

`agents/Taylor/research/pillar2_v2_itf_20261202/p2_build_panel_v2.py` (Pillar2) VẪN đọc `fiinprox_bank_ratios_quarterly_20260914.csv`. **`mike/bin/lag_dd_pack.py::read_bank_ratios` ĐÃ đọc file này trên main** (F8: nhánh `feat/bank-aq-consumer-f8` commits `27a5cebaf`+`c402de461`+`a5c101594`, arch-reviewer vòng 3 CONFIRMED 04/12 — `snapshot_test` 11/11 không cần WC_ROOT × 3 TZ, `lag_dd_gate_selfcheck` 74/74 mutant × 3 TZ). Hành vi: kiểm sha256 = `BANK_FILE_SHA256` (lệch ⇒ fallback file FiinPro theo MÃ, kèm lý do); PIT = `q_end`+45 ngày (Q4: +90) hoặc quý có Release_Date ≤ asof; nhãn nguồn theo DÒNG (FiinPro tới 2026Q2, 'BCTC hợp nhất gốc (OCR)' từ 2026Q3); chỉ THÔNG TIN, không sinh cờ. ⚠️ Đổi file này ⇒ phải đổi `BANK_FILE_SHA256` cùng commit, nếu không lag_dd_pack tự fallback về FiinPro.

### Việc PHẢI làm phía consumer Pillar2 TRƯỚC khi chuyển nguồn (mục 1–3 CHƯA làm — đề xuất ở `agents/Taylor/research/bank_aq_ocr_2026q3/F8_PART2_PILLAR2_PROPOSAL.md`, cần duyệt; mục 4 XONG)
1. **NIM** — `pillar2_v2_itf_20261202/p4_scorecards_v2.py:408-411` (trục `a2` = `nim_pct` + `d_nim_4q`, trọng số 20%): với file này 24 mã IU có NIM `2026Q3` NaN ⇒ trục a2 rỗng, trọng số dồn sang 4 trục còn lại (dòng còn ghép `2026Q2` trước ngày `bank_known` của Q3 vẫn 5 trục). Chọn MỘT: (a) fallback NIM về quý hợp lệ gần nhất (kèm cờ stale), hoặc (b) loại trục NIM ĐỒNG ĐỀU cho mọi mã. `d_nim_4q` sẽ NaN tới `2027Q3` nếu không fallback.
2. **Cờ stale** — `p4_scorecards_v2.py:600` `BANK_AQ_STALE_2026Q2` đang tính theo NGÀY (`time > 2026-08-14`) ⇒ sẽ gắn stale nhầm cho mã đã có `2026Q3`. Phải tính theo `bank_quarter` của dòng ngân hàng đã ghép.
3. **Shadow export** — `p6_export_shadow_v2.py:512` lấy `tail(1)` theo `bank_known` ⇒ mất NIM thay vì fallback quý trước. Sửa cùng quyết định ở mục 1.
4. ✅ **XONG (F8, merge 04/12)** — **Nhãn nguồn** — `mike/bin/lag_dd_pack.py:306-308` (docstring + path) ghi "fiinprox … trial hết hạn 09-28" ⇒ sẽ dán nhãn sai cho số OCR BCTC gốc. Đổi nhãn theo nguồn thật (FiinPro tới `2026Q2`, BCTC gốc OCR từ `2026Q3`).
5. **Đợt 2** — XONG (24/24 mã IU có `2026Q3`). `BAB PGB SGB VBB` ngoài IU nên không có dòng `2026Q3`: nếu quay lại IU thì consumer thấy vintage cũ ⇒ vẫn phải xét `bank_quarter` theo dòng.
6. `SHB`: không cần chặn delta (xem mục SHB), nhưng consumer nên biết Q2 là bản soát xét, Q3 là bản quý.

Ràng buộc job này: KHÔNG chạm `data/bank_lens_v3.csv`, `rating_8l.py`, `lag_dd_pack.py`, code Shadow.

## `PCB` (`no_fiinpro_history`) — hành vi consumer và đề xuất

Đọc từ code trên main (`p2_build_panel_v2.py` đoạn "Quarterly bank ratios", `p4_scorecards_v2.py`); **chưa chạy panel với file mới** để đo ảnh hưởng.

| Trường / trục | Hành vi với `PCB` |
|---|---|
| Trước `bank_known` = 2026-11-14 (`KD_Q=45`) | `merge_asof` không ghép được dòng nào ⇒ mọi cột AQ NaN, `BANK_AQ_MISSING=True` |
| `npl`, `llr`, `casa` | có số từ `2026Q3` |
| `d_npl_4q` | NaN cho tới dòng `2027Q3` (cần dòng đó được nạp; dùng được từ `bank_known` 2027-11-14) |
| `nim_pct` | NaN ở `2026Q3`; fallback NIM quý trước (đề xuất F8) cũng không có gì để lấy |
| `d_nim_4q` | NaN tới `2027Q3` **và vẫn NaN ở `2027Q3`** vì mốc trừ là NIM `2026Q3` đang trống (đúng cho mọi mã trong file). Với `PCB` sớm nhất là `2027Q4`, nếu có nguồn NIM cho cả `2026Q4` và `2027Q4` hoặc backfill |
| Trục a2 (NIM, 20%) | rỗng ⇒ `_weighted_coverage_combine` chia lại trọng số cho các trục còn lại (`min_axes=2`) — ít chỉ tiêu scorecard hơn |
| Trục a4 (chất lượng nợ) | trung bình của `npl`, `llr` (thiếu `d_npl_4q`) |
| Ảnh hưởng mã khác | khi `in_universe`, `npl/llr/casa` của `PCB` nằm trong tập tham chiếu percentile ⇒ có dịch hạng các mã khác |

**Đề xuất (chưa quyết, chờ arch-reviewer/user): GIỮ `PCB` trong cross-section**, kèm cờ độ phủ thấp ở đầu ra. Lý do: scorecard đã xử lý thiếu trục; loại riêng một mã cần thêm code và làm cross-section khác IU. Mặt yếu: `PCB` không có back-verify so FiinPro và điểm dựa trên ít chỉ tiêu hơn ⇒ không đọc thứ hạng của `PCB` ngang độ tin cậy các mã khác.

## `VAB` — dự phòng 1.178.291 → 731.584 tr: **XOÁ NỢ bằng dự phòng**, không phải hoàn nhập

Thuyết minh "Dự phòng rủi ro cho vay khách hàng" (trang in 22 = trang PDF 34), đọc ẢNH trang cả hai bản: `pdfs/VAB_Q3_2026.pdf` (sha256 `3b11b6d5…59ce`) và `pdfs_q2/VAB_Q2.pdf` (`7fa4a8ff…5958`). Triệu đồng; cột "Quý 3" = luỹ kế 9T − luỹ kế 6T.

| Khoản mục | Luỹ kế 6T | Luỹ kế 9T | Riêng Q3 |
|---|---:|---:|---:|
| Trích lập chung | 55.849 | 59.274 | 3.425 |
| Trích lập cụ thể | 59.899 | 107.780 | 47.881 |
| Sử dụng dự phòng để xử lý nợ khó đòi | 0 | 496.600 | **496.600** |
| Số dư cuối kỳ (chung + cụ thể) | 1.176.878 | 731.584 | −445.294 |

- `1.176.878 + 3.425 + 47.881 − 496.600 = 731.584` (khớp). Trong Q3 trích thêm ròng dương, không hoàn nhập. Dự phòng cụ thể cuối Q3 chỉ còn 11.639; chung 719.945.
- ⇒ LLR 100,18 → 54,85 do dùng dự phòng xử lý nợ; `npl` 1,238 → 1,390 (đã sau xử lý nợ).
- **Còn lệch 1.413 tr:** VCI `2026-Q2` ghi 1.178.291, BCTC quý Q2 (BCĐKT p3 và thuyết minh) ghi 1.176.878. Nguyên nhân chưa truy (chưa đọc bản bán niên soát xét). Không ảnh hưởng dòng `2026Q3`.

## Spot-check Đợt 2

Số lấy từ file giao + `out/verification_2026q3.csv`; trang theo hằng số trong build script. `nim` trống cả 6.

| Mã | Trang NPL / CASA | `npl` | `casa` | `llr` | `Release_Date` |
|---|---|---:|---:|---:|---|
| `ABB` | p16 / p19 | 1.437 | 8.467 | 86.775 | 2026-10-22 |
| `BVB` | p27 / p35 | 2.923 | 8.685 | 46.261 | 2026-10-28 |
| `KLB` | p26 / p30 | 2.017 | 5.967 | 80.897 | 2026-10-26 |
| `NVB` | p32 / p39 | 4.936 | 9.846 | 25.492 | 2026-10-29 |
| `PCB` | p32 / p42 | 2.889 | 9.736 | 50.068 | 2026-11-02 |
| `VAB` | p32 / p39 | 1.390 | 6.599 | 54.848 | 2026-10-27 |

quant-skeptic đã đối ảnh trang `PCB` p32, `VAB` p32, `BVB` p35. `NVB` 4,936% / LLR 25,492% tính lại khớp.

## Spot-check 5 NH lớn + VIB

| Mã | Trang NPL / CASA | `npl` | `nim` | `casa` | `llr` | `Release_Date` |
|---|---|---:|---:|---:|---:|---|
| `VCB` | p39 / p44 | 0.718 | 3.022 | 31.774 | 243.167 | 2026-11-02 |
| `BID` | p21 / p25 | 1.879 | 2.034 | 19.899 | 73.435 | 2026-11-02 |
| `CTG` | p40 / p43 | 1.228 | 2.940 | 22.673 | 160.398 | 2026-11-02 |
| `ACB` | p18 / p21 | 1.201 | 2.981 | 19.264 | 90.942 | 2026-10-28 |
| `MBB` | p31 / p43 | 1.691 | 4.046 | 32.836 | 84.668 | 2026-11-02 |
| `VIB` | p65 / p45 | 3.245 | 3.145 | 11.351 | 41.770 | 2026-10-29 |

## Kiểm định PIT & toàn vẹn — `check_after.py` PASS (24 mã, 2026-12-04)

Chạy trong **bản sao tạm** của thư mục writer (`cp -r` vào `mktemp -d`; script đọc file giao ở đường dẫn tuyệt đối, ghi `out/` của bản sao), `/home/trido/thanhdt/wc_venv/bin/python` 3.12.13, `check_after.py` → rc=0; chạy lại với `TZ=America/Los_Angeles` → rc=0, cùng dòng cuối. `*.py`, `out/*.csv` gốc và file giao không đổi sha sau khi chạy. Output:

```
numerator back-verify: 2025Q4 22 / 23 | 2026Q2 PDF 15 / 16
PIT release 2026-10-19 -> 2026-11-02 violations vs 2026-11-14: 0
(bảng 6 dòng Đợt 2)
ALL CHECKS PASS | rows 1416 | sha256 8c5fc833240ec8fcba5f741bf2917fb49a99c8fed284c3f2f965459a84ea8544
```

Hai mục không đạt đúng là hai ca đã giải thích: `VCB` (2025Q4 trình bày lại), `SHB_quarterly` (bản Q2 chưa soát xét). `check_after.py` không chạy lại build.

| File | Ghi bởi | sha256 |
|---|---|---|
| `mike/data/bank_aq_quarterly_2026Q3.csv` (FILE GIAO, NIM trống) | `build_bank_aq_2026q3.py` | `8c5fc833240ec8fcba5f741bf2917fb49a99c8fed284c3f2f965459a84ea8544` |
| `research/bank_aq_ocr_2026q3/out/bank_aq_quarterly_2026Q3_with_vci_nim.csv` (tham chiếu, có NIM proxy VCI) | `build_bank_aq_2026q3.py` | `f7318be3c42152e2e1ff10667d1e0918415d3a04f186b5407fecbe4415e9169f` |

sha cũ `3fc87f…` từng ghi ở mục này là của bản CÓ NIM, không phải file giao.

## 2026-12-04 — NIM Q3 để trống
`nim_pct` 24 dòng 2026Q3 = NaN, flag `nim_withheld_formula_mismatch`: số VCI YTD quy năm KHÔNG cùng công thức FiinPro (back-verify Q2 MAE 0,118pp, max 0,80pp SHB) ⇒ ghép vào sẽ gãy `d_nim_4q`. Mike sửa tay lúc đầu; nay `build_bank_aq_2026q3.py` tự ghi (ở Đợt 1, file giao tái tạo đúng byte). Giá trị proxy còn trong `out/bank_aq_quarterly_2026Q3_with_vci_nim.csv` và `out/verification_2026q3.csv`. Mở lại khi job dò công thức khớp ≤0,02pp.
