# DGC — DD cập nhật r4b (mốc dữ liệu 30/09/2026, as-of 29/11/2026) — bản SAU phản biện, đã áp đính chính

Bản này = `REPORT.md` (r4, khoá 13:40, md5 `ebdcc77c…`, skeptic r1 DD_GENERAL **model_integrity CONFIRMED · disclosure_gap_tier HIGH**, `skeptic/r1.json`) + đính chính KTPL của skeptic (Phụ lục E) + pha sau khoá (`post_lock/POST_LOCK.md`). Các mục §5–§9 của `REPORT.md` giữ nguyên hiệu lực; số tâm ở §3–§4 của `REPORT.md` là r4 (cao hơn r4b ~0,9%), số r4b thay thế ở bảng dưới.

## 1. Tóm tắt (đ/cp)

| | Trước CK | Sau CK 5 tỷ (ADV250 69,3 tỷ, CK 0,79%) |
|---|---|---|
| **Tâm kỳ vọng trọng số r4b** | **40.446** | **40.127** |
| Tâm @ Ke 12,3% (cùng mô hình, chỉ đổi r): **42.039 đ/cp (+3,9% so với tâm base)** | (E15) | |
| P10 / P50 / P90 (n = 810) | 32.176 / 40.061 / 48.384 | **31.923 / 39.745 / 48.003** |
| Ke 13,4% | 40.558 | |
| Trục pháp lý (WARNING, ngoài base) | 37.495 | |

- r = 13,5% (lãi huy động 12T hiệu dụng 7,40% tại 29/11 = neo 03/11; Δ0). ±50/±100bp (β=1): 41.081 / 41.765 (giảm r) · 39.855 / 39.304 (tăng r).
- So r3b trong sổ (41.849 sau CK, 09/11): **−4,1% sau CK**. Cầu nối trước CK: r3b 42.154 → (r Δ0) → trừ dòng trích quỹ KTPL đúng cơ sở **−1.708** → 40.446. Không có dữ kiện bậc A/B mới nào đổi số kinh doanh.
- Sau khoá: giá DNSE **30.000** (27/11) < P10 sau CK 31.923 ⇒ **DƯỚI vùng** (thấp hơn P10 6,0%; 5,3% trọng số kết cục dưới giá; giá/tâm = 0,748).

## 2. Độ nhạy chính (r4b, trước CK; bậc C/ngoài base — không vào tâm)
- Mở lại khai trường có biên tới hết ~5 năm/mỏ (CTCK, bậc C): 42.953.
- Dự phòng môi trường lặp vĩnh viễn chắc chắn: 35.617.
- KTPL trên lãi tiền gửi (thời gian giữ tiền không công bố): giữ 1 năm 40.366 · 3 năm 40.233 · vĩnh viễn (cận trên) 39.814.
- KTPL theo tỷ lệ NQ ĐHĐCĐ của riêng công ty mẹ (5,72%): 40.546.
- Capex tuân thủ D3: −255 đ/cp mỗi 100 tỷ (giữ từ r4).

## Phụ lục E — Đính chính sau phản biện r1 (nội bộ)
| # | Skeptic r1 nêu | Xử lý r4b | Δ tâm trước CK |
|---|---|---|---|
| E-1 | KTPL nhân vào dòng tiền SAU tái đầu tư (`core×(1−k)`), trong khi quỹ trích trên LNST | **ÁP** (bậc A, phương pháp): khoản trừ = k × giá trị NOPAT không tái đầu tư (cùng chiết khấu, cùng g) — `calc/model_r4b.py` | −368 (skeptic ước −383) |
| E-2 | Tỷ lệ chính thức 6% × LN để phân phối = 5,72%, không phải 6,07% | **KHÔNG ÁP**, giữ 6,07%: 181,585 tỷ là số ĐÃ TRÍCH thật trên BCTC HỢP NHẤT (TM20 p37, phần mẹ — gồm quỹ trích tại các công ty con); 6% × LN để phân phối là tỷ lệ của riêng công ty mẹ. 5,72% báo làm độ nhạy (40.546) | 0 |
| E-3 | KTPL không trừ trên lãi tiền gửi (−385…−500, cận trên giữ tiền vĩnh viễn) | **ĐỘ NHẠY** (bậc C): độ lớn phụ thuộc thời gian giữ 9.761 tỷ tiền gửi — không công bố; cổ tức 80% năm 2025 và Nghi Sơn 2.400 tỷ đang tiêu tiền. Lãi sau thuế dùng 5,63%/năm (DT tài chính 9T 576,1 năm hoá / số dư TB) | 0 (dải −80…−632) |
| E-4 | Có thể trừ hai lần nhánh dự phòng vĩnh viễn với biên nền R2 | **KIỂM, không trừ hai lần**: nền R2 = giá vốn Q3/2026 × 4 **trừ 400 tỷ/năm dự phòng** (`base_r3b/model_r3.py` dòng `COGS_R2 = (2469.45 − 506.35) × 4 − 400.0`) ⇒ dự phòng bị loại khỏi biên rồi mới trừ riêng ở trục dự phòng | 0 |
| E-5 | r 13,5% ở trên đỉnh dải Ke 12,3–13,4% | Ghi nhận: r = tham số luật V1 (không phải hạng mục rủi ro); dải báo kèm (E15 42.039; 13,4% 40.558) | 0 |

Tâm dịch so với bản skeptic đã đọc: 40.814 → 40.446 = **−0,9%** (≤5%), nhãn không đổi (DƯỚI) ⇒ **xác nhận cơ học**, không phản biện lại; nhãn sổ `FIXED_UNVERIFIED` (đính chính sau CONFIRMED; CONFIRMED-cơ-học chờ user chốt).

Tái lập: `DD_R_ASOF=2026-11-29 $DNA_PYEXE calc/model_r4b.py` → `calc/model_r4b_out.json` (md5 tâm 40.445,61; outcomes n=810). Control: biến thể `ktpl_k=0` = 42.154 = r3b.

## Pha sau khoá (tóm tắt `post_lock/POST_LOCK.md`)
DNSE G1 27/11: 30.000, diện RES (hạn chế). ADV250 69,3 tỷ / ADV60 14,7 tỷ; CK 5 tỷ 0,79% (ADV60: 1,07%, Q/ADV 34% — ngoài vùng hiệu chỉnh). Cỡ sleeve 10–40 triệu: CK ≤0,1%. E16 (nội bộ): **KHÔNG CHẮC (proxy lệch DD, k=0.27–0.59)** ⚠ LỢI NHUẬN SỤT? (ROE TTM/5Y=0.38).
