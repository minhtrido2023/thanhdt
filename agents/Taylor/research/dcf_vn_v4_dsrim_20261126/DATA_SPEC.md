# DATA_SPEC — Nghiên cứu Định giá v4 (`DS-RIM + 4-Factor r_i + V_mkt`)

> **Khoá chính sách dữ liệu (Nhánh 4 `/grill-me` = `[3]`, 26/11/2026):**
> Pipeline định lượng Phase 1 **CHỈ được phép sử dụng dữ liệu chuẩn hoá sẵn trong kho local** (không phụ thuộc API bên thứ 3 chưa hợp đồng trong vòng chạy tháng). Các mục đọc sâu Thông tư 200 từ PDF (`CIP 242` chi tiết theo dự án, `HTM 123` kỳ hạn, thuyết minh `KTPL 353`, room ngoại live hàng ngày) được giữ ở tầng **DD từng mã** (`bin/dd_accounting_reconcile.py` & `assumptions.json`).

---

## 1. Danh mục Nguồn Dữ liệu Cục bộ & Hợp đồng PIT

Tất cả đường dẫn dưới đây đã được kiểm chứng tồn tại trực tiếp trên workspace:

| # | Dữ liệu | Đường dẫn xác thực | Cột trọng yếu đã kiểm | Quy tắc Point-In-Time (PIT) & Độ trễ |
|---|---|---|---|---|
| **1** | **BCTC quý/TTM (BQ cache)** | `/home/trido/thanhdt/WorkingClaude/data/bq_cache/ticker_financial.parquet` (68.804 dòng) | `ticker`, `quarter`, `Release_Date`, `NP_P0..P7`, `NP_R`, `BVPS`, `OShares`, `totalAsset_P0`, `StDebt_P0`, `LtDebt_P0`, `Cash_P0`, `LtInvest_P0`, `UnearnRev_P0..P7`, `AdvCust_P0..P7`, `RE_Inventory`, `ROE3Y/5Y/10Y`, `ROE_Min3Y/5Y/10Y`, `ROE_Trailing`, `ROIC_Trailing`, `ROIC_Min3Y/5Y`, `Dividend_1Y`, `Dividend_3Y`, `Dividend_Min3Y`, `DY`, `CF_OA_3Y/5Y`, `CF_Invest_3Y/5Y`, `FSCORE_P1` | Neo theo `Release_Date <= asof_date` (nếu thiếu/null `Release_Date`, áp fallback bảo thủ `KD_Q = 90` ngày cho quý, `KD_Y = 120` ngày cho Q4/năm). |
| **2** | **Panel giá tháng & ICB** | `/home/trido/thanhdt/WorkingClaude/data/bq_cache/ticker_1m.parquet` (18.637 dòng) | `ticker`, `time`, `ICB_Code`, `Close`, `Price`, `Trading_Value`, `Volume`, `MA50`, `MA200`, `PE`, `PB`, `EVEB`, `DY`, `OShares`, `BVPS`, `PC_6M`, `Trading_Session` | **QUAN TRỌNG:** `ICB_Code` lưu kiểu số thực (vd `533.0`) ⇒ chuẩn hoá thành chuỗi 4 chữ số zero-padded `f"{int(round(c)):04d}"` (`"0533"`); `None/NaN` bỏ qua không nội suy ngang. Chỉ dùng cột thuộc phiên `time <= asof_date`. |
| **3** | **Tỉ lệ ngân hàng quý** | `/home/trido/thanhdt/WorkingClaude/mike/data/fiinprox_bank_ratios_quarterly_20260914.csv` (1.392 dòng, 27 ngân hàng, 2010–2026) | `ticker`, `year`, `quarter`, `npl_ratio_3_5_pct`, `nim_pct`, `casa_ratio_pct`, `llr_coverage_pct`, `flags` | Bắt buộc áp trễ công bố tối thiểu **45 ngày** sau kết thúc quý Q1–Q3 và **90 ngày** sau kết thúc Q4 (bảo thủ **KD_Q=90 / KD_Y=120** ở kiểm định độ nhạy), chỉ hợp nhất với `quarter_end + lag <= asof_date`. |
| **4** | **Số cổ phiếu PIT** | `/home/trido/thanhdt/WorkingClaude/mike/data/fiinprox_oshares_pit_20260926.csv` (6.404 dòng, 647 mã) | `ticker`, `date`, `shares`, `delta`, `n_obs`, `blips`, `flags` | `date <= asof_date` (merge `asof` lùi). Dùng để phát hiện phát hành/chia tách mà `ticker_financial.parquet` cập nhật trễ và tính net share dilution. |
| **5** | **Cờ Forensic PIT** | `/home/trido/thanhdt/WorkingClaude/data/forensic_flags.csv` | `ticker`, `flag_type`, `severity`, `date`, `source`, `note`, `review_by` | Chỉ kích hoạt khi `date <= asof_date`. Không lọc hồi tố theo cờ sinh ra sau ngày ra quyết định. |
| **6** | **Sự kiện quyền** | `/home/trido/thanhdt/WorkingClaude/data/corp_actions.json` (và/hoặc `dcf_lvens2_pit2_20261126/calc/ca_extract.sql`) | `actions[]`: `ticker`, `event_type`, `qty_multiplier`, `ex_date`, `record_date`, `_status` | Chỉ dùng sự kiện có `ex_date <= asof_date` và ngày công bố/xác nhận hợp lệ theo PIT để tính Total Return (cộng cổ tức tiền mặt vào tổng lợi suất 3–5Y) và hệ số chia tách. |
| **7** | **Lãi suất huy động VN** | `/home/trido/thanhdt/WorkingClaude/deposit_rate_vn.py` & `/home/trido/thanhdt/WorkingClaude/data/deposit_rate_vn_events.csv` | `effective_date`, `deposit_rate`, `collected_date` | Neo lãi huy động 12T hiệu dụng theo `effective_date <= asof_date` (dùng làm trục nền $r_{\text{anchor}}(t)$ cho $r_{i,t}$). |
| **8** | **Dữ liệu chống survivorship (V3.1 frozen)** | `/home/trido/thanhdt/WorkingClaude/data/research_frozen/dcf_v31_inputs/out/` | `px_pre2013_d.csv` (`ticker,time,Close,Price,Volume`) + thư mục `delisted/` (`px_*.csv`, `fs_*.csv`) | Bắt buộc gộp nhóm mã huỷ niêm yết (`delisted/`) vào panel kiểm định IS & OOS để loại bỏ survivorship bias. |

---

## 2. Lưu ý Kỹ thuật về Trường dữ liệu (Tránh bẫy đã đo)

1. **`OwnEq_Cap_P0` trong `ticker_financial.parquet` KHÔNG phải Vốn điều lệ tính bằng VND**: theo `bigquery_dictionary.json`, `OwnEq_Cap_P0` là tỷ số (`Owner's equity to capital`, giá trị thực nghiệm `0.0518` trên FPT 2026Q3, `0.0` trên VCB/BMP). Do đó Phase 1 **tuyệt đối không** coi `OwnEq_Cap_P0` là vốn chủ hay vốn điều lệ tuyệt đối.
2. **Định nghĩa Vốn chủ sở hữu ($E_{i,t}$)**: dùng `BVPS * OShares` (đơn vị VND, kiểm chứng `FPT 2026Q3 = 23.354 * 1.8857e9 = 44.039 tỷ`), đối chiếu chéo `fiinprox_oshares_pit_20260926.csv` ở cửa sổ sát `asof_date` để tránh lệch hệ chia giữa `BVPS` và `OShares`.
3. **Ước lượng rò rỉ Dirty-Surplus thực nghiệm ($\lambda_{i,t}$)** từ dữ liệu cục bộ (không cần PDF Thông tư 200):
   - Với các năm liền kề không có nhảy vọt cổ phiếu phát hành mới bất thường ($|\Delta \text{Shares}_{\text{non-split}}| / \text{Shares} \le 2\%$):
     $$\lambda_{i,t} = \operatorname{median}_{3\text{–}5\text{Y}}\!\left[\operatorname{clip}\!\left(\frac{\text{NP\_TTM}_{i,y} - \text{CashDiv\_TTM}_{i,y} - (E_{i,y} - E_{i,y-1})}{\max(|\text{NP\_TTM}_{i,y}|, 1)},\; 0,\; 0.35\right)\right]$$
   - Tín hiệu pha loãng vốn ròng ($\delta^{\text{dil}}_{i,t}$): tỷ lệ tăng số cổ phiếu không phải từ cổ tức/chia tách trong 3–5 năm gần nhất (tách `fiinprox_oshares_pit` khỏi hệ số `ISS` thưởng/chia tách).
4. **Cấm rò thông tin (Zero Look-Ahead)**:
   - Mọi median/chuẩn hoá cross-sectional (cho $V_{\text{mkt}}$ hoặc 4 nhân tố $r_{i,t}$) tại tháng $t$ CHỈ được tính trên lát cắt hiện hữu tại tháng $t$ (`PITMED=1`).
   - Toàn bộ script chuẩn bị dữ liệu và kiểm định phải vượt **3-Timezone PIT Poison Test** (`env -u TZ`, `TZ=America/New_York`, `TZ=Asia/Ho_Chi_Minh`) cho ra checksum/hash kết quả giống hệt nhau.
