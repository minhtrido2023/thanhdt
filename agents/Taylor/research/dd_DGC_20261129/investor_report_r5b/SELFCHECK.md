# SELFCHECK — investor_report_r5b (29/11/2026)

Dựng lại: `DD_R_ASOF=2026-11-29 wc_venv/bin/python -B derive_numbers.py` → banner (make_title_banner.py, logo ../src/logo.png) → `wc_venv/bin/python -I -B build_report.py all` (PDF 12 trang; thân tr.1–10, phụ lục tr.11–12).
Số: ../rev_r5b/model_r5b_out.json + REPORT_r5b.md / rev_r5/REPORT_r5.md; derived.json chỉ tách thành phần từ cùng mô hình đã khoá (trung bình có điều kiện, cơ cấu giá trị, tỷ trọng terminal), assert tâm 44.166 và tổng thành phần = từng kết cục 810/810.

## Grep (G1 tên nội bộ, G2 nhãn fear-buy, L18) — output thật, rc=1 là rỗng
```
rc=1
rc=1
rc=1
```
## Dry-run email (KHÔNG gửi)
```
LINT-WARN DGC_DD_investor_report_20261129.md:0: SKEPTIC_NOT_CONFIRMED: sổ DGC@2026-10-30#6 skeptic_final=FIXED_UNVERIFIED
LINT: 0 vi phạm, 1 cảnh báo
to=dtienthanh@gmail.com images=12 size=5.7MB subject=[Due Diligence] DGC — CTCP Tập đoàn Hoá chất Đức Giang (cập nhật 29/11/2026): tiền ròng 8.370 tỷ và biên gộp lõi quý 3 đạt 24,6% (bỏ dự phòng) dù dùng quặng mua ngoài, giá 30.000 dưới vùng giá trị hợp lý, nhưng Nghi Sơn, mỏ và vụ án chưa có lời đáp
DRY-RUN: không gửi
rc=0
```
Cảnh báo SKEPTIC_NOT_CONFIRMED: sổ rev6 đang FIXED_UNVERIFIED.

## Giới hạn
- Giá 26/11 (30.100), P/B, P/E, vốn hoá, ngành, pháp lý, lãi suất tham chiếu: giữ theo bản dữ liệu cùng ngày 29/11 trong ../investor_report/, không tra lại.
- Phụ lục E nói "có người phản biện độc lập": phản biện đọc mô hình trước hai thay đổi cơ học cuối (tâm −2,0%).
- Bản đồ, ảnh sản phẩm, giá 12 tháng (price_raw.csv) chép từ ../investor_report/figs.
