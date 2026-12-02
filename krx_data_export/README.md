# Market data export — 2026-11-30 18:03 +0700

Nguồn: PostgreSQL `market` (TimescaleDB, PostgreSQL 14) — xuất bằng `COPY (SELECT * FROM ...) TO STDOUT WITH (FORMAT csv, HEADER true)`, nén zstd -19; ngày 2026-12-02 đã chuyển sang Parquet (nén zstd) và xóa bản `.csv.zst`.
Mỗi file `<table>.parquet` là MỘT bảng; đọc bằng DuckDB (`SELECT * FROM 'ticks.parquet'`), pandas/pyarrow (`pd.read_parquet`), polars…
Số bản ghi + kích thước từng file: `manifest.tsv`. Kiểm tra toàn vẹn: `sha256sum -c SHA256SUMS`.
Schema các cột: `schema.sql` (kiểu Parquet theo đúng schema này; timestamptz lưu UTC, jsonb lưu dạng chuỗi VARCHAR). Timestamp trong dữ liệu theo timezone server: **Etc/UTC**.
Snapshot: các bảng live (đang nhận dữ liệu liên tục) được xuất lại lần cuối 2026-11-30 18:03 +0700; lệch số với DB chỉ là các dòng ghi SAU thời điểm đó.

| File | Nội dung | Rows |
|---|---|---|
| index_ohlc.parquet | Dữ liệu index (OHLC) | 2767278 |
| krx_mdds_v2_derivative_stock_ohlc.parquet | Dữ liệu OHLC phái sinh (trước KRX → nay) | 1967663 |
| krx_mdds_v2_stock_ohlc.parquet | Dữ liệu OHLC cơ sở (trước KRX → nay) | 195682134 |
| krx_mdds_v2_ticks.parquet | Dữ liệu khớp (từ KRX → nay) | 279121373 |
| krx_mdds_v2_top_prices_2026-11.parquet | Dữ liệu bid/ask (từ KRX) — tháng 2026-11 | 57283073 |
| ticks.parquet | Dữ liệu khớp (trước KRX) | 368294955 |
| top_prices.parquet | Dữ liệu bid/ask (trước KRX) | 3297 |

Ghi chú dữ liệu:
- Cột `bid`/`ask` của `top_prices` và `bid`/`offer` của `krx_mdds_v2_top_prices_*` là JSONB gốc, lưu dạng chuỗi JSON (VARCHAR) trong Parquet.
- `top_prices`: 3297 bản ghi (manifest bản CSV cũ ghi 3299 vì đếm theo dòng văn bản — 2 bản ghi có ký tự xuống dòng trong trường quote). Các bảng khác số bản ghi khớp 100% với bản CSV.
- `index_ohlc.time` là timestamp không timezone (giữ như DB gốc).
- `krx_mdds_v2_top_prices` tách theo tháng; hiện chỉ có tháng 2026-11 (bổ sung 2026-12-02). Các tháng 2025-05 → 2026-10 và file `_1970` chưa có trong thư mục này.
- Các bảng tĩnh (trước KRX) khớp 100% với DB tại thời điểm xuất; các bảng live là snapshot.
