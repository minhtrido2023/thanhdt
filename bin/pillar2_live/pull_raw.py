#!/home/trido/thanhdt/wc_venv/bin/python
# -*- coding: utf-8 -*-
"""pull_raw.py — kéo dữ liệu thô BQ (CHỈ SELECT, 0 ghi BQ) cho pillar2_live vào raw-dir.

Port verbatim 6 hàm từ p0_pull_v2_data.py (SQL y hệt ⇒ cùng ngữ nghĩa dữ liệu với nghiên cứu đã khoá).
Ghi ATOMIC CẢ BỘ (theo nghĩa consumer): 4 parquet ghi vào staging `<raw-dir>/.staging_<pid>/`, kiểm đủ; rồi
XOÁ raw_manifest.json cũ → os.replace từng file → ghi raw_manifest.json mới (sha256 từng file, max ngày từng nguồn,
pulled_at). run_shadow_v22 kiểm sha từng file theo manifest trước khi tính ⇒ bị giết giữa chừng = thiếu manifest
hoặc sha lệch ⇒ run_shadow từ chối (rc≠0), không bao giờ tính trên nửa bộ. Cả tiến trình giữ flock chung
`<raw-dir>/../pipeline.lock` (cùng khoá với run_shadow --daily / --lock-cohort).
Lần đầu (`--bootstrap-ref-panel`): chép bản slim (ticker, ym, time, N_pit) của panel_p2_v2.parquet nghiên cứu
(đọc-only) làm mốc 36 tháng cho dil_osh_3y — phủ asof tới ym 2029-12 (panel dừng 2026-12).
Ghi raw_manifest.json: rows, max(time) từng nguồn, sha256.

⚠️ ticker_foreign_flow / ticker_prop_flow = TRAP trong data_registry (đứng 2026-11-20, nạp một lượt). Pull vẫn
chạy; guard stale ở run_shadow_v22 (max(time) THỰC, >5 phiên) mới là cái quyết định ẩn badge ITF.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import sys
from pathlib import Path

import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq
from google.cloud import bigquery

import raw_manifest as rm

BQ_PROJECT = "lithe-record-440915-m9"
WC_REAL = "/home/trido/thanhdt/WorkingClaude"
RESEARCH_PANEL = os.path.join(WC_REAL, "mike/agents/Taylor/research/pillar2_v2_itf_20261202/out/panel_p2_v2.parquet")
OUT_DIR = Path(".")  # đặt lại = staging dir trong main(); các hàm port ghi vào OUT_DIR

# ---- PORT VERBATIM từ p0_pull_v2_data.py sha256=bbc7516db681f2937ce35fd7dd4100c4c2d180f7653b716b12134ccba1c394a0


# [src p0_pull_v2_data.py:85-93]
def normalize_naive_datetime64_ns(series: pd.Series) -> pd.Series:
    """Normalize DATE / TIMESTAMP / string series to timezone-naive datetime64[ns]."""
    if isinstance(series.dtype, pd.DatetimeTZDtype):
        s = series.dt.tz_convert("UTC").dt.tz_localize(None)
    else:
        s = pd.to_datetime(series, errors="coerce")
        if isinstance(s.dtype, pd.DatetimeTZDtype):
            s = s.dt.tz_convert("UTC").dt.tz_localize(None)
    return s.astype("datetime64[ns]")


# [src p0_pull_v2_data.py:96-107]
def assert_no_tz_in_parquet(path: Path) -> dict:
    """Read back parquet metadata/schema and enforce ZERO datetimetz columns."""
    pf = pq.read_table(path)
    tz_cols = []
    schema_info = {}
    for field in pf.schema:
        t = field.type
        schema_info[field.name] = str(t)
        if pa.types.is_timestamp(t) and t.tz is not None:
            tz_cols.append((field.name, str(t)))
    assert not tz_cols, f"TZ-aware columns forbidden in parquet {path.name}: {tz_cols}"
    return {"num_rows": pf.num_rows, "schema": schema_info}


# [src p0_pull_v2_data.py:168-265]
def pull_corporate_action(client: bigquery.Client) -> dict:
    sql = """
    SELECT
      id,
      ticker,
      organ_code,
      event_code,
      public_date,
      exright_date,
      record_date,
      issue_date,
      payout_date,
      listing_date,
      effective_date,
      value_per_share,
      exercise_ratio,
      dividend_year,
      dividend_stage_vi,
      issue_method_code,
      issue_method_name_vi,
      issue_volumn,
      total_value,
      issue_status_code,
      issue_status_vi,
      shares_delta,
      shares_total_after,
      ref_price,
      event_status,
      ingested_at
    FROM tav2_bq.corporate_action
    WHERE event_code IN ('ISS', 'DIV', 'AIS')
    ORDER BY ticker, event_code, exright_date, public_date, id
    """
    df = client.query(sql).to_dataframe()
    n_raw = len(df)
    assert n_raw > 30000, f"Unexpectedly low corporate_action rows: {n_raw}"

    for c in ("id", "ticker", "organ_code", "event_code", "dividend_stage_vi",
              "issue_method_code", "issue_method_name_vi", "issue_status_code",
              "issue_status_vi", "event_status"):
        if c in df.columns:
            df[c] = df[c].astype("string").where(df[c].notna(), None)

    for c in ("public_date", "exright_date", "record_date", "issue_date",
              "payout_date", "listing_date", "effective_date", "ingested_at"):
        df[c] = normalize_naive_datetime64_ns(df[c])

    for c in ("value_per_share", "exercise_ratio", "dividend_year", "issue_volumn",
              "total_value", "shares_delta", "shares_total_after", "ref_price"):
        df[c] = pd.to_numeric(df[c], errors="coerce").astype("float64")

    # Deduplicate on id by ingested_at DESC
    df = df.sort_values(["id", "ingested_at"], kind="mergesort", na_position="first")
    df = df.drop_duplicates(subset=["id"], keep="last").reset_index(drop=True)
    n_after_id = len(df)

    # Exact-payload dedup for exright_date-bearing events (same logic as Round 1)
    exact_cols = [
        "ticker", "exright_date", "event_code", "issue_method_code",
        "issue_volumn", "exercise_ratio", "value_per_share", "issue_status_code",
    ]
    has_ex = df["exright_date"].notna()
    df_ex = df[has_ex].copy()
    df_noex = df[~has_ex].copy()
    n_exact_dup = int(df_ex.duplicated(subset=exact_cols, keep="last").sum())
    df_ex = df_ex.drop_duplicates(subset=exact_cols, keep="last")
    df = pd.concat([df_ex, df_noex], ignore_index=True)

    df = df.sort_values(
        ["ticker", "event_code", "exright_date", "effective_date", "public_date", "id"],
        kind="mergesort",
        na_position="last",
    ).reset_index(drop=True)

    assert int(df["id"].duplicated().sum()) == 0, "Duplicate id in ca_snapshot_v2!"

    out_path = OUT_DIR / "ca_snapshot_v2.parquet"
    df.to_parquet(out_path, index=False)
    pq_meta = assert_no_tz_in_parquet(out_path)

    return {
        "path": str(out_path),
        "n_raw": int(n_raw),
        "n_after_id_dedup": int(n_after_id),
        "n_exact_payload_dups_dropped": int(n_exact_dup),
        "n_rows": int(len(df)),
        "parquet_rows": int(pq_meta["num_rows"]),
        "by_event_code": {str(k): int(v) for k, v in df["event_code"].value_counts().items()},
        "n_tickers": int(df["ticker"].nunique()),
        "exright_date_range": [
            str(df["exright_date"].min().date()) if df["exright_date"].notna().any() else None,
            str(df["exright_date"].max().date()) if df["exright_date"].notna().any() else None,
        ],
        "effective_date_range": [
            str(df["effective_date"].min().date()) if df["effective_date"].notna().any() else None,
            str(df["effective_date"].max().date()) if df["effective_date"].notna().any() else None,
        ],
    }


# [src p0_pull_v2_data.py:268-324]
def pull_foreign_flow(client: bigquery.Client) -> dict:
    sql = """
    SELECT
      ticker,
      time,
      close_price,
      match_price,
      ceiling_price,
      floor_price,
      highest_price,
      lowest_price,
      average_price,
      total_volume,
      total_value,
      total_match_value,
      total_deal_value,
      foreign_buy_value_total,
      foreign_sell_value_total,
      total_buy_trade,
      total_sell_trade,
      average_buy_trade_volume,
      average_sell_trade_volume,
      total_buy_unmatched_volume,
      total_sell_unmatched_volume
    FROM tav2_bq.ticker_foreign_flow
    ORDER BY ticker, time
    """
    df = client.query(sql).to_dataframe()
    assert len(df) > 3_000_000, f"Unexpectedly low foreign_flow rows: {len(df)}"

    df["ticker"] = df["ticker"].astype("string")
    df["time"] = normalize_naive_datetime64_ns(df["time"])
    assert df["ticker"].isna().sum() == 0 and df["time"].isna().sum() == 0, "Null key in foreign_flow!"

    num_cols = [c for c in df.columns if c not in ("ticker", "time")]
    for c in num_cols:
        df[c] = pd.to_numeric(df[c], errors="coerce").astype("float64")

    df = df.sort_values(["ticker", "time"], kind="mergesort").reset_index(drop=True)
    n_dups = int(df.duplicated(subset=["ticker", "time"]).sum())
    assert n_dups == 0, f"Found {n_dups} duplicate (ticker, time) rows in ticker_foreign_flow!"

    out_path = OUT_DIR / "foreign_flow_v2.parquet"
    df.to_parquet(out_path, index=False)
    pq_meta = assert_no_tz_in_parquet(out_path)

    return {
        "path": str(out_path),
        "n_rows": int(len(df)),
        "parquet_rows": int(pq_meta["num_rows"]),
        "n_tickers": int(df["ticker"].nunique()),
        "dup_ticker_time": n_dups,
        "date_range": [
            str(df["time"].min().date()),
            str(df["time"].max().date()),
        ],
    }


# [src p0_pull_v2_data.py:327-370]
def pull_prop_flow(client: bigquery.Client) -> dict:
    sql = """
    SELECT
      ticker,
      time,
      total_buy_trade_value,
      total_sell_trade_value,
      total_trade_net_value,
      total_deal_buy_trade_value,
      total_deal_sell_trade_value,
      total_value
    FROM tav2_bq.ticker_prop_flow
    ORDER BY ticker, time
    """
    df = client.query(sql).to_dataframe()
    assert len(df) > 100_000, f"Unexpectedly low prop_flow rows: {len(df)}"

    df["ticker"] = df["ticker"].astype("string")
    df["time"] = normalize_naive_datetime64_ns(df["time"])
    assert df["ticker"].isna().sum() == 0 and df["time"].isna().sum() == 0, "Null key in prop_flow!"

    num_cols = [c for c in df.columns if c not in ("ticker", "time")]
    for c in num_cols:
        df[c] = pd.to_numeric(df[c], errors="coerce").astype("float64")

    df = df.sort_values(["ticker", "time"], kind="mergesort").reset_index(drop=True)
    n_dups = int(df.duplicated(subset=["ticker", "time"]).sum())
    assert n_dups == 0, f"Found {n_dups} duplicate (ticker, time) rows in ticker_prop_flow!"

    out_path = OUT_DIR / "prop_flow_v2.parquet"
    df.to_parquet(out_path, index=False)
    pq_meta = assert_no_tz_in_parquet(out_path)

    return {
        "path": str(out_path),
        "n_rows": int(len(df)),
        "parquet_rows": int(pq_meta["num_rows"]),
        "n_tickers": int(df["ticker"].nunique()),
        "dup_ticker_time": n_dups,
        "date_range": [
            str(df["time"].min().date()),
            str(df["time"].max().date()),
        ],
    }


# [src p0_pull_v2_data.py:373-480]
def pull_insider(client: bigquery.Client) -> dict:
    sql_hist = """
    SELECT
      id,
      ticker,
      trader_person_id,
      action_code,
      event_code,
      share_acquire,
      public_date,
      display_date1,
      start_date,
      end_date
    FROM tav2_bq.insider_transaction
    WHERE event_code IN ('DDIND', 'DDRP')
      AND action_code IN ('B', 'S')
      AND trade_status = 'Đã thực hiện xong'
      AND share_acquire IS NOT NULL
      AND ABS(share_acquire) > 0
    ORDER BY ticker, public_date, id
    """
    sql_snap = """
    SELECT
      id,
      ticker,
      trader_person_id,
      action_code,
      event_code,
      share_acquire,
      public_date,
      display_date1,
      start_date,
      end_date,
      snapshot_date
    FROM tav2_mike.insider_transaction_snapshots
    WHERE event_code IN ('DDIND', 'DDRP')
      AND action_code IN ('B', 'S')
      AND trade_status = 'Đã thực hiện xong'
      AND share_acquire IS NOT NULL
      AND ABS(share_acquire) > 0
      AND public_date >= DATE_SUB(snapshot_date, INTERVAL 95 DAY)
    ORDER BY snapshot_date, ticker, public_date, id
    """
    df_hist = client.query(sql_hist).to_dataframe()
    df_snap = client.query(sql_snap).to_dataframe()
    assert len(df_hist) > 20_000, f"Unexpectedly low insider_transaction rows: {len(df_hist)}"
    assert len(df_snap) > 20_000, f"Unexpectedly low insider_transaction_snapshots rows: {len(df_snap)}"

    df_hist["snapshot_date"] = pd.NaT
    df_hist["source"] = "hist"
    df_snap["source"] = "snapshot"

    df = pd.concat([df_hist, df_snap], ignore_index=True)

    for c in ("id", "ticker", "action_code", "event_code", "source"):
        df[c] = df[c].astype("string")

    df["trader_person_id"] = pd.to_numeric(df["trader_person_id"], errors="coerce").astype("Int64")
    df["share_acquire"] = pd.to_numeric(df["share_acquire"], errors="coerce").astype("float64")

    for c in ("public_date", "display_date1", "start_date", "end_date", "snapshot_date"):
        df[c] = normalize_naive_datetime64_ns(df[c])

    # Verify uniqueness within each source
    hist_dups = int(df[df["source"] == "hist"].duplicated(subset=["id"]).sum())
    snap_dups = int(df[df["source"] == "snapshot"].duplicated(subset=["id", "snapshot_date"]).sum())
    assert hist_dups == 0, f"Found {hist_dups} duplicate id in hist insider!"
    assert snap_dups == 0, f"Found {snap_dups} duplicate (id, snapshot_date) in snapshot insider!"

    df = df.sort_values(
        ["source", "snapshot_date", "ticker", "public_date", "id"],
        kind="mergesort",
        na_position="first",
    ).reset_index(drop=True)

    out_path = OUT_DIR / "insider_v2.parquet"
    df.to_parquet(out_path, index=False)
    pq_meta = assert_no_tz_in_parquet(out_path)

    h_mask = df["source"] == "hist"
    s_mask = df["source"] == "snapshot"
    return {
        "path": str(out_path),
        "n_rows": int(len(df)),
        "parquet_rows": int(pq_meta["num_rows"]),
        "hist": {
            "n_rows": int(h_mask.sum()),
            "n_tickers": int(df.loc[h_mask, "ticker"].nunique()),
            "dup_id": hist_dups,
            "public_date_range": [
                str(df.loc[h_mask, "public_date"].min().date()),
                str(df.loc[h_mask, "public_date"].max().date()),
            ],
        },
        "snapshot": {
            "n_rows": int(s_mask.sum()),
            "n_tickers": int(df.loc[s_mask, "ticker"].nunique()),
            "dup_id_snapshot": snap_dups,
            "snapshot_date_range": [
                str(df.loc[s_mask, "snapshot_date"].min().date()),
                str(df.loc[s_mask, "snapshot_date"].max().date()),
            ],
            "public_date_range": [
                str(df.loc[s_mask, "public_date"].min().date()),
                str(df.loc[s_mask, "public_date"].max().date()),
            ],
        },
    }
# ---- hết khối port p0 ----


def sha256_file(p) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def bootstrap_ref_panel(raw_dir: Path) -> dict:
    dst = raw_dir / "panel_p2_v2.parquet"
    if dst.exists():
        return {"path": str(dst), "skipped": "exists", "sha256": sha256_file(dst)}
    pan = pd.read_parquet(RESEARCH_PANEL, columns=["ticker", "ym", "time", "N_pit"])
    tmp = raw_dir / f".panel_p2_v2.{os.getpid()}.tmp"
    pan.to_parquet(tmp, index=False)
    os.replace(tmp, dst)
    return {"path": str(dst), "src": RESEARCH_PANEL, "src_sha256": sha256_file(RESEARCH_PANEL),
            "rows": int(len(pan)), "ym_max": str(pan["ym"].max()), "sha256": sha256_file(dst)}


def cleanup_stale_staging(raw_dir: Path) -> list[str]:
    """Xoá .staging_* / .*.tmp do lượt trước bị giết bỏ lại. CHỈ gọi khi ĐANG giữ pipeline.lock (không lượt nào khác dùng)."""
    gone = []
    for p in sorted(raw_dir.glob(".staging_*")) + sorted(raw_dir.glob(".*.tmp")):
        if p.is_dir():
            shutil.rmtree(p, ignore_errors=True)
        else:
            p.unlink(missing_ok=True)
        gone.append(p.name)
    return gone


def _sigterm_to_exit(signum, _frame):
    # timeout(1) của run_daily.sh gửi SIGTERM: đổi thành SystemExit để các khối finally (rmtree staging) chạy
    raise SystemExit(128 + signum)


def main(argv=None) -> int:
    global OUT_DIR
    import signal
    signal.signal(signal.SIGTERM, _sigterm_to_exit)
    ap = argparse.ArgumentParser(description="pull raw BQ (read-only) cho pillar2_live")
    ap.add_argument("--raw-dir", default=os.path.join(WC_REAL, "data", "pillar2_live", "raw"))
    ap.add_argument("--bootstrap-ref-panel", action="store_true")
    ap.add_argument("--lock-file", default=None, help="mặc định <raw-dir>/../pipeline.lock")
    args = ap.parse_args(argv)
    raw_dir = Path(args.raw_dir)
    raw_dir.mkdir(parents=True, exist_ok=True)
    lock = Path(args.lock_file) if args.lock_file else raw_dir.parent / "pipeline.lock"
    with rm.pipeline_lock(lock):
        gone = cleanup_stale_staging(raw_dir)
        if gone:
            print(f"pull_raw: dọn {len(gone)} mục tạm của lượt trước bị giết: {gone}", file=sys.stderr)
        stage = raw_dir / f".staging_{os.getpid()}"
        stage.mkdir()
        OUT_DIR = stage
        man = {}
        try:
            client = bigquery.Client(project=BQ_PROJECT)
            man["ca_snapshot_v2"] = pull_corporate_action(client)
            man["foreign_flow_v2"] = pull_foreign_flow(client)
            man["prop_flow_v2"] = pull_prop_flow(client)
            man["insider_v2"] = pull_insider(client)
            for k in man:
                man[k]["sha256"] = sha256_file(stage / f"{k}.parquet")
                man[k]["path"] = str(raw_dir / f"{k}.parquet")
            # vô hiệu manifest cũ TRƯỚC khi thay file: bị giết giữa các os.replace ⇒ không manifest ⇒ consumer từ chối
            (raw_dir / rm.MANIFEST_NAME).unlink(missing_ok=True)
            for k in man:
                os.replace(stage / f"{k}.parquet", raw_dir / f"{k}.parquet")
        finally:
            shutil.rmtree(stage, ignore_errors=True)
        if args.bootstrap_ref_panel:
            man["panel_p2_v2_slim"] = bootstrap_ref_panel(raw_dir)
        from datetime import datetime
        from zoneinfo import ZoneInfo
        pulled_at = datetime.now(ZoneInfo("Asia/Ho_Chi_Minh")).strftime("%Y-%m-%dT%H:%M:%S%z")
        full = rm.build_manifest(raw_dir, pulled_at, extra=man)
        missing = [k for k in rm.RAW_FILES if k not in full["files"]]
        if missing:
            raise SystemExit(f"raw-dir thiếu {missing} (lần đầu cần --bootstrap-ref-panel) — KHÔNG ghi manifest")
        for k in ("ca_snapshot_v2", "foreign_flow_v2", "prop_flow_v2", "insider_v2"):
            assert full["files"][k]["sha256"] == man[k]["sha256"], f"sha đổi sau os.replace: {k}"
        rm.write_manifest(raw_dir, full)
    print(json.dumps({"pulled_at_ict": pulled_at, **{k: {kk: v.get(kk) for kk in ("n_rows", "sha256") if kk in v}
                                                      | {kk: v[kk] for kk in v if kk.startswith("max_")}
                                                      for k, v in full["files"].items()}},
                     ensure_ascii=False, indent=1, default=str))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
