# PRELOCK — Nghiên cứu Định giá v4 (`DS-RIM + 4-Factor Structural r_i + V_mkt`)

> **Trạng thái:** PRELOCK ĐÃ KHOÁ (CHỈ TÀI LIỆU — **CHƯA CHẠY BACKTEST**). Không được sửa tiêu chí nghiệm thu hoặc nới `N_trials` sau khi bắt đầu chạy dữ liệu IS/OOS. Đặc tả tổng thể: `kb/projects/dd-valuation-v4-architecture-20261126.md`. Nguồn dữ liệu bắt buộc: `DATA_SPEC.md`.

---

## 1. Giả thuyết Trung tâm & Thiết kế Khung Nghiên cứu

Nghiên cứu kiểm chứng 3 giả thuyết liên kết nhằm giải quyết nguyên nhân ~51% phương sai `Var(ln(P/V))` của baseline `D0` là hiệu ứng cố định bền vững theo mã mà không làm hỏng alpha của chiến lược giá trị:

1. **H1 (`DS-RIM` — Dirty-Surplus Residual Income + Two-Pocket Equity)**: điều chỉnh giá trị sổ sách và lợi nhuận giữ lại bằng rò rỉ dirty-surplus thực nghiệm ($\lambda_{i,t}$: KTPL, quỹ không thuộc cổ đông, pha loãng), điều chỉnh hàng tồn kho BĐS / doanh thu chưa thực hiện (`UnearnRev_P0`, `AdvCust_P0`, `RE_Inventory`), điều chỉnh chất lượng tài sản ngân hàng (`npl_ratio_3_5_pct`, `llr_coverage_pct`), và tách hai túi tiền (cổ tức tiền mặt trả ra $\alpha_d$ vs lợi nhuận giữ lại $\alpha_r$) sẽ hạ mạnh phần sai lệch kế toán giả tạo mà không kéo tâm theo thị giá.
2. **H2 (`4-Factor Structural r_{i,t}`)**: thay chiết khấu phẳng `12,25%/13,5%` bằng lãi huy động 12T hiệu dụng + phần bù cấu trúc 4 nhân tố đơn điệu (`r_i ∈ [10,0%; 15,5%]`), ước lượng Leave-One-Ticker-Out trên IS có embargo, sẽ gỡ bỏ chiết khấu quá tay với compounder ổn định trả tiền mặt đều và tăng phạt rủi ro với doanh nghiệp chu kỳ/đòn bẩy yếu.
3. **H3 (`V_mkt` phân cấp `ICB4 -> ICB3 -> ICB2`)**: sửa lỗi bucket của `c_models2.py` (gom 78,5% mã vào `COMPOUNDER` theo `fa_ratings_8l.route`) bằng mô hình định giá thị trường cross-sectional phân cấp theo `ICB_Code` thật, tách riêng được phần **"thị trường đang trả giá thế nào" (`V_mkt`)** khỏi **"giá trị cân bằng cấu trúc" (`V*`)** theo đẳng thức $P/V^* = (V_{\text{mkt}}/V^*) \times (P/V_{\text{mkt}})$.

---

## 2. Phân chia Mẫu, Ngân sách Thử nghiệm & Bảo vệ Look-Ahead

| Tham số | Giá trị khoá cứng |
|---|---|
| **Cửa sổ In-Sample (IS)** | `2014-01` .. `2020-12` (**bắt buộc `EMBARGO=1`**: bất kỳ quan sát as-of nào mà cửa sổ đích 36T–60T chưa kết thúc trước `2020-12-31` phải bị loại khỏi tập fit trọng số IS để triệt rò rỉ chồng lấn vào OOS). |
| **Cửa sổ Out-of-Sample (OOS)** | `2021-01` .. `2026-10` (một phần 36T cho 2021–2023 và ngắn hạn đến 2026-10 cho phân rã động thái; đánh giá **Economic Convergence Triad** 3–5Y trên mọi cửa sổ đủ dài trong IS-CV + OOS 36M/48M). |
| **Quần thể kiểm định** | Toàn bộ mã sàn + **mã huỷ niêm yết** trong `data/research_frozen/dcf_v31_inputs/out/delisted/` + lọc thanh khoản/forensic đúng PIT (`forensic_flags.csv`). |
| **Ngân sách thử nghiệm (`N_trials`)** | Tối đa **`12` cấu hình** (bao gồm ablations `D0`, `DS-RIM only`, `4F r_i only`, `DS-RIM + 4F r_i`, `V_mkt ICB`, các band $\alpha_d/\alpha_r$ và ngưỡng Ridge định sẵn). Cấm thêm biến tự do sau khi nhìn OOS. |
| **Bootstrap kiểm định OOS** | Year-block bootstrap theo năm lịch (**`B = 2000`** lượt, seed cố định) báo cáo trung vị + khoảng tin cậy 95% cho hiệu số so với baseline `S1-D0` và `E/P`. |

---

## 3. Đặc tả Mô hình Khoá trước (KHÔNG dùng giá mã $i$ khi tính $V^*_{i,t}$)

### 3.1. Mô hình Trụ cột 1: `DS-RIM` + Hai túi tiền ($V^*_{i,t}$)

Với mỗi mã $i$ tại tháng $t$ (dữ liệu đã trễ PIT theo `DATA_SPEC.md`):
1. **Book điều chỉnh ($B^{\text{adj}}_{i,t}$)**:
   - Cơ sở $B_{i,t} = \text{BVPS}_{i,t} \times \text{OShares}_{i,t}$ (kiểm chứng với `fiinprox_oshares_pit`).
   - Ngân hàng: điều chỉnh dự phòng thiếu hụt từ tỷ lệ `NPL nhóm 3–5` & `LLR` (`fiinprox_bank_ratios_quarterly`), nếu `LLR < 100%` hoặc `NPL > ngưỡng` sẽ khấu trừ phần bù tổn thất tín dụng dự kiến chưa trích vào $B^{\text{adj}}$.
   - BĐS / KCN: điều chỉnh phần `UnearnRev` & `AdvCust` theo cấu trúc ghi nhận dài hạn vs nợ vay thực.
2. **ROE duy trì hiệu dụng sau rò rỉ dirty-surplus**:
   $$\text{ROE}^{\text{eff}}_{i,t}(y) = \operatorname{ROE}_{\text{model}, i, t}(y) \times (1 - \lambda_{i,t}) - \gamma_{\text{dil}} \, \delta^{\text{dil}}_{i,t}$$
   trong đó $\lambda_{i,t} \in [0; 0,35]$ là rò rỉ dirty-surplus thực nghiệm lịch sử của mã $i$ (KTPL/quỹ khác) và $\delta^{\text{dil}}_{i,t}$ là tỷ lệ pha loãng ròng không-do-chia-tách; $\gamma_{\text{dil}} \ge 0$ fit đơn điệu trên IS.
3. **Giá trị `DS-RIM` phân tách Hai Túi Tiền**:
   $$V^*_{i,t} = B^{\text{adj}}_{i,t} + \sum_{y=1}^{10} \frac{\text{CF\_Div}_{i,t}(y) + \alpha_r \, \text{RI\_Retained}_{i,t}(y)}{(1 + r_{i,t})^y} + \frac{\text{TV}_{10}}{(1 + r_{i,t})^{10}}$$
   - Trong đó thành phần cổ tức tiền mặt kỳ vọng dựa trên `Dividend_Min3Y` / payout thực tế (trọng số $\alpha_d = 1,0$), còn phần lợi nhuận giữ lại tái đầu tư chịu hệ số giữ giá trị thực nghiệm $\alpha_r \in [0,50; 1,00]$ phản ánh hiệu suất vốn giữ lại thực ở TTCK VN (tính trên IS, KHÔNG fit theo từng mã).

### 3.2. Chi phí vốn Cấu trúc 4 Nhân tố ($r_{i,t}$)

$$r_{i,t} = \operatorname{clip}\!\left(r_{\text{anchor}}(t) + b_0 + \sum_{k=1}^{4} w_k \, z^{(k)}_{i,t},\; 0{,}100,\; 0{,}155\right)$$

- $r_{\text{anchor}}(t)$: neo lãi huy động 12T hiệu dụng tại ngày $t$ (`deposit_rate_vn.py`, mốc chuẩn 03/11/2026 = `7,40%`).
- **Đúng 4 nhân tố chuẩn hoá cross-sectional PIT tại tháng $t$ ($z^{(k)}_{i,t}$ cắt đuôi $\pm 2,5$)** với ràng buộc dấu đơn điệu (Monotone Ridge):
  1. $z^{(1)}$ **Ổn định cổ tức tiền mặt** (`Dividend_Min3Y / Book` & chuỗi chi trả liên tục): ràng buộc $w_1 \le 0$ (trả cổ tức tiền bền ⇒ $r$ thấp hơn).
  2. $z^{(2)}$ **Chu kỳ ROE & Rủi ro sụt giảm** (độ lệch chuẩn ROE 5Y + hiệu số `ROE_Trailing - ROE_Min5Y` + downside beta IS): ràng buộc $w_2 \ge 0$.
  3. $z^{(3)}$ **Đệm bảng cân đối / Moat tài chính**: phi tài chính dùng `(StDebt + LtDebt - Cash) / Equity`; ngân hàng dùng tổng hợp `-CASA_z - LLR_z + NPL_z` từ `fiinprox_bank_ratios_quarterly`. Ràng buộc $w_3 \ge 0$ (đòn bẩy/NPL cao hơn ⇒ $r$ cao hơn; tiền ròng/CASA cao ⇒ $r$ thấp hơn).
  4. $z^{(4)}$ **Quy mô cấu trúc & Tỉ lệ lưu hành thực** (proxy quy mô vốn hoá cơ bản $\ln B_{i,t}$ — **TUYỆT ĐỐI CẤM đưa `ADV`, `Trading_Value`, `Amihud` hay giá $P_{i,t}$ vào $r_{i,t}$** để không đếm hai lần với chiết khấu thanh khoản `V3`). Ràng buộc $w_4 \le 0$.
- **Ước lượng chống overfit**: Leave-One-Ticker-Out trên IS có embargo, rút gọn trọng số $w$ thành bảng chấm điểm băng bậc rời rạc (`~[10,0% – 15,5%]`) dùng chung được cho cả Engine và sổ DD.

### 3.3. Mô hình Giá thị trường Hàm ý (`V_mkt, i, t` theo `ICB4 -> ICB3 -> ICB2`)

- **KHÔNG** trộn `V_mkt` vào `V*`. `V_mkt` là cột song song dùng để quan sát chế độ định giá hiện hành của thị trường.
- Thay nhóm `route` lỗi trong `c_models2.py` bằng phân cấp **ICB 4 chữ số** (`ICB_Code[:4]`, nếu $< 8$ mã trong lát cắt tháng co rút về **ICB 3 chữ số** `ICB_Code[:3]`, rồi **ICB 2 chữ số** `ICB_Code[:2]`, rồi toàn thị trường):
  - Kết hợp bội số trung vị co rút theo ngành (`ln(P/B)`, `ln(P/E_norm)`, `ln(EV/EBIT)`, `ln(P/S)` cửa sổ trượt 60T có embargo) với hồi quy hedonic `ICB3 + đặc trưng cơ bản` (không dùng biến trễ giá $P_{i,t-k}$ của chính mã $i$).

### 3.4. Thử nghiệm Lớp Catalyst Độc lập (Paper Overlay)

- Chạy trên OOS dưới dạng scorecard phụ (không chạm $V^*$):
  - Phễu vào lệnh mô phỏng 3 trạng thái: `P <= 0.85 * V*` & `Catalyst OFF` (`~1%` vốn thử nghiệm) vs `Catalyst ON` (`accS` dương / vượt đỉnh 52T / điểm bẻ CFO `~3%` chuẩn V8) vs `P > V* & P < V_mkt` (cảnh báo bong bóng định giá theo bội số ngành, **không mở mới**).

---

## 4. Tiêu chuẩn Nghiệm thu **Tam giác Hội tụ Kinh tế** & Luật Dừng (NO-GO)

Một biến thể `V*` chỉ được phép đề xuất lên Phase 2 (`quant-skeptic`) khi đạt **TẤT CẢ 4 tiêu chí** trên OOS (mặc định so với baseline `D0`):

| Tiêu chí | Định nghĩa đo lường | Ngưỡng ĐẠT (GO) | Luật Dừng / Bác bỏ (NO-GO) |
|---|---|---|---|
| **1. Hội tụ Tổng lợi suất 3–5Y** | Tỷ lệ `(P_{t+h} + CumDiv_{t..t+h}) / V*_t` nằm trong dải `[0,90; 1,10]` với $h \in [36, 60]$ tháng | Cải thiện có ý nghĩa thống kê so với `D0` (lower bound 95% bootstrap $> 0$) | Tổng lợi suất 3–5Y không vượt `D0` |
| **2. Hội tụ do Giá dẫn (Anti-Drift)** | Tỷ trọng đóng gap từ biến động $\Delta \ln P$ so với $V^*_0$ và hệ số tương quan $\operatorname{Corr}(\Delta \ln V^*, \Delta \ln P)$ | Tỷ trọng Price-led **`≥ 70%`** VÀ **`Corr(Δln V*, Δln P) < 0,25`** | `Corr(Δln V*, Δln P) >= 0,30` (bằng chứng mô hình chạy theo giá) |
| **3. Giảm Phương sai Cố định theo Mã** | Tỷ trọng phương sai giữa các mã $\operatorname{Var}_i(\text{FE}_i) / \operatorname{Var}(\ln(P/V^*))$ trên panel | Giảm từ mức nền **`51%` (`D0`) xuống `< 30%`** | Giữ mức **`> 35%`** sau `DS-RIM + 4F r_i` |
| **4. Bảo toàn Alpha Danh mục** | Lợi suất kép `OOS CAGR` chiến lược `S1` (chỉ mua khi `P/V*` rẻ, chống tập trung ngành, bao gồm chi phí giao dịch & delisted) | **`CAGR >= S1-D0 (~14,5%+/năm)`**, lower 95% CI không âm so `E/P` | **`OOS CAGR` kém `S1-D0` quá `1,0%/năm`** hoặc thua `E/P` có ý nghĩa thống kê |

> **Cam kết liêm chính:** Nếu bất kỳ điều kiện **NO-GO** nào xảy ra trong phạm vi `N_trials <= 12`, dự án PHẢI xuất báo cáo kết luận `NO-GO` nêu rõ nhân tố thất bại thay vì sửa đổi `PRELOCK.md` để "cứu" mô hình.
