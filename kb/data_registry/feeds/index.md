---
kind: group-index
group: feeds
title: Feeds hàng hóa / FX / khác (Winston — Data Ops)
---

# Feeds hàng hóa / FX / khác (Winston — Data Ops)

| Nguồn (file) | Status |
|---|---|
| [`fiinprox_vnindex_investor_flow_daily.md`](fiinprox_vnindex_investor_flow_daily.md) — ròng 5 nhóm NĐT VNINDEX (ngoại khớp/thoả thuận, tự doanh, tổ chức, cá nhân) 2014→2026-09 | **DERIVED** ngoại ròng (khớp VNDirect median 1,9 tỷ); nhóm trong nước UNVERIFIED |
| [`fiinprox_foreign_flow_index_daily.md`](fiinprox_foreign_flow_index_daily.md) — khối ngoại mua/bán VNINDEX (2009-06→2015) + ròng HNX (2009-06→2018-08) | UNVERIFIED nguồn ngoài; nhất quán nội bộ 495/495 |
| [`ticker_foreign_flow.md`](ticker_foreign_flow.md) — tav2_bq.ticker_foreign_flow (khối ngoại theo mã) | **TRAP** — đứng 2026-11-20; writer = bq_admin |
| [`ticker_prop_flow.md`](ticker_prop_flow.md) — tav2_bq.ticker_prop_flow (tự doanh theo mã) | **TRAP** — đứng 2026-11-20; writer = bq_admin |
| [`bdi_daily.md`](bdi_daily.md) — data/bdi_daily_real.csv | CANONICAL |
| [`bq_commodity_prices.md`](bq_commodity_prices.md) — tav2_bq.commodity_prices (TE/WB/GDT, 296.520 dòng) + 2 view | **CANONICAL-WITH-TRAPS**; writer = bq_admin (TE), ngoài repo |
| [`commodity_wb_cmo.md`](commodity_wb_cmo.md) — data/<commodity>_monthly.csv (6 file WB CMO) | CANONICAL |
| [`foreign_flow_cafef.md`](foreign_flow_cafef.md) — Khối ngoại — cafef GDKhoiNgoai.ashx | CANDIDATE-PARTIAL |
| [`foreign_flow_fireant.md`](foreign_flow_fireant.md) — Khối ngoại — fireant restv2 | CANDIDATE-BLOCKED |
| [`foreign_flow_not_feasible.md`](foreign_flow_not_feasible.md) — Khối ngoại — TCBS / vietstock / HOSE | CANDIDATE-NOT-FEASIBLE |
| [`foreign_flow_vndirect.md`](foreign_flow_vndirect.md) — Khối ngoại (foreign flow) — VNDirect finfo | CANDIDATE-FEASIBLE |
| [`hog_price_vn.md`](hog_price_vn.md) — data/hog_price_vn.csv | CANONICAL |
| [`new_listings_queue.md`](new_listings_queue.md) — New-listings queue | CANONICAL |
| [`oni_enso_index.md`](oni_enso_index.md) — ONI (El Niño/La Niña proxy) | CANDIDATE-PARTIAL |
| [`rubber_alert_state.md`](rubber_alert_state.md) — data/rubber_alert_state.json | CANONICAL |
| [`rubber_weekly_series.md`](rubber_weekly_series.md) — data/rubber_weekly.csv | CANONICAL |
| [`vcb_fx_rate.md`](vcb_fx_rate.md) — data/vcb_fx_rate.csv | CANONICAL |

↩ [Về index tổng](../index.md)
