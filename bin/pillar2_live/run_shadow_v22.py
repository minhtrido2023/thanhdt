#!/home/trido/thanhdt/wc_venv/bin/python
# -*- coding: utf-8 -*-
"""run_shadow_v22.py — Pillar 2 Shadow V2.2 LIVE (READ-ONLY, mô tả thuần, 0 token chiến lược).

FINAL_PLAN council prod_strat_8l_v22 §3 Bước 1A.2. Port logic INFERENCE của chuỗi nghiên cứu đã khoá:
  export_shadow_v21.main()  (pillar2_v21_shadow_20261203/)  — dựng cross-section hiện tại + chấm điểm
  r3_export_descriptive_shadow.main() (pillar2_rating_eval_20261203/) — quartile route-IG, insider_sell_warning, risk flags
Khoá N=1 = V2_C3_neg_d_std_252 + 5-axis ITF + insider_sell_warning. KHÔNG có recommended_strategy / S1..S4 / CRASH_FILTER_*.

Chế độ:
  --daily                 ghi ATOMIC <out-dir>/pillar2_v22_shadow_latest.csv + .meta.json (giữ pipeline.lock chung).
                          Mỗi ngày luôn tính ĐỦ frame; khối P2 (P2_COLS = CHỈ điểm/fundamental) lấy từ cache
                          <state-dir>/p2_cache.parquet trừ khi: không cache / meta hỏng / sha cache lệch / asof lùi /
                          tuổi >= P2_REFRESH_DAYS / fingerprint đổi (tập BCTC known<=asof, code_sha256, sha input P2) /
                          --p2-refresh force. Cờ SỰ KIỆN + giá (DAILY_EVENT_COLS: CAPITAL_RAISE_PENDING, forensic,
                          dil_unknown, RE_LIQ_GATE_FAIL, Close/pe/pb/tv, bank_aq_stale) + ITF/insider luôn tươi.
                          Ghi prod mặc định với --asof lùi ⇒ TỪ CHỐI (trừ --allow-backfill).
  --lock-cohort YYYY-MM   tính ĐỦ P2+ITF tại asof (tháng của asof phải = YYYY-MM), ghi snapshot immutable
                          cohort_<id>.parquet + cohort_<id>_baselines.parquet + ledger append-only vào --cohort-dir
                          (bắt buộc truyền; từ chối thư mục khoá hash; từ chối khi RAW_STALE).
Guard (r2, arch-review R1):
  - raw: raw_manifest.json bắt buộc, sha256 từng file phải khớp (lệch/thiếu ⇒ ❌ RAW_INVALID, không ghi). Độ tươi
    (pulled_at / insider snapshot / CA ingest, theo PHIÊN) quá ngưỡng ⇒ che insider_sell_warning / CRP + cờ
    RAW_STALE_* + rc 3.
  - L2: max(time) THỰC từng nguồn + độ phủ mã (n_ticker >= 50% median 20 ngày, thiếu ⇒ lùi ngày); đếm PHIÊN trên lịch
    độc lập (thứ 2-6 trừ trading_bot.vn_market.is_holiday ∪ ngày có giao dịch); nguồn TRỄ NHẤT quyết định;
    > ITF_L2_MAX_STALE_SESSIONS ⇒ L2_STALE + ẩn badge. itf_l2_max_date / itf_l2_stale_days = DEPRECATED (semantic v21).
  - asof = min(ticker_1m, ticker) (giữ v21, fail-closed); ticker_1m chậm >= 2 phiên ⇒ meta asof_lag_* + rc 4.
  - n_in_universe ngoài N_IN_UNIVERSE_RANGE ⇒ dừng.
Consumer Pha 1B: CHỈ qua read_latest() (TTL phía consumer, không exception, projection bỏ ITF_ARCHETYPE thô).
Nguồn AQ ngân hàng: fallback CỨNG fiinprox_bank_ratios_quarterly_20260914.csv (bank_aq_quarterly_2026Q3.csv chỉ được
  bật khi Mike báo quant-skeptic CONFIRMED — chưa wire). Stale AQ theo quý kỳ vọng tại asof (score_v2c3).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import tempfile
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import duckdb
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import features_p2 as p2  # noqa: E402
import itf_compute as p1_itf  # noqa: E402
import raw_manifest as rm  # noqa: E402
import score_v2c3 as p4  # noqa: E402
from features_p2 import crl, eff_date_of, release_date_untrusted  # noqa: E402

if "/home/trido/thanhdt/WorkingClaude" not in sys.path:
    sys.path.append("/home/trido/thanhdt/WorkingClaude")
from trading_bot.vn_market import is_holiday  # noqa: E402  (lịch nghỉ lễ VN — nguồn lịch phiên ĐỘC LẬP với bq_cache)

_ICT = ZoneInfo("Asia/Ho_Chi_Minh")
WC_REAL = "/home/trido/thanhdt/WorkingClaude"
WC = WC_REAL  # gốc dữ liệu; set_root() đổi khi chạy trên fixture
MIKE = os.path.join(WC, "mike")

VERSION = "pillar2_live_v22.0"
LOCKED_C5 = "V2_C3_neg_d_std_252"
P2_TTL_DAYS = 35
ITF_TTL_DAYS = 5
ITF_L2_MAX_STALE_SESSIONS = 5
P2_REFRESH_DAYS = 7
# Guard độ tươi raw (raw_manifest.json do pull_raw ghi): đếm PHIÊN theo lịch độc lập (thứ 2-6 trừ is_holiday)
RAW_PULL_MAX_LAG_SESSIONS = 1       # lần pull cuối phải sau asof hoặc trễ ≤ 1 phiên
RAW_INSIDER_MAX_LAG_SESSIONS = 3    # insider_transaction_snapshots chụp HẰNG NGÀY (fixture: 11-23→12-02 liên tục)
RAW_CA_MAX_LAG_SESSIONS = 10        # corporate_action nạp KHÔNG đều (fixture: 11-14→11-21 hở 5 phiên) ⇒ trần rộng
ASOF_LAG_WARN_SESSIONS = 2          # ticker_1m chậm hơn ticker ≥ 2 phiên ⇒ cảnh báo (asof vẫn = min, fail-closed)
N_IN_UNIVERSE_RANGE = (200, 600)    # universe_pit 2026 đo: 328–423 mã/ngày; ngoài dải ⇒ dừng (vd file năm mới rỗng)
L2_COVERAGE_MIN_RATIO = 0.5         # n_ticker tại ngày L2 < 50% median 20 ngày trước ⇒ ngày đó coi như CHƯA nạp đủ
L2_COVERAGE_LOOKBACK = 20
EXIT_RAW_STALE = 3
EXIT_ASOF_LAG = 4
BANK_AQ_DEFAULT = "mike/data/fiinprox_bank_ratios_quarterly_20260914.csv"
LOCKED_DIRS = ("pillar2_potential_20261202", "pillar2_v2_itf_20261202", "pillar2_v21_shadow_20261203")
BANNED_TOKENS = ("CRASH_FILTER", "S1_", "S2_", "S3_", "S4_", "WATCH_INSIDER_SELL", "recommended_strategy")
LATEST_NAME = "pillar2_v22_shadow_latest.csv"

# Cờ SỰ KIỆN / giá ngày — luôn lấy từ frame tính trong ngày, KHÔNG BAO GIỜ từ cache P2 (arch-review R1 mục 1:
# cache weekly từng đóng băng CAPITAL_RAISE_PENDING ⇒ lệch 9 mã sau 2 phiên).
DAILY_EVENT_COLS = [
    "CAPITAL_RAISE_PENDING", "capital_raise_pending_detail", "forensic_excl_pit", "dil_unknown_flag", "dil_unknown_cnt_3y",
    "RE_LIQ_GATE_FAIL", "re_liq_gate_fail_cov", "Close", "pe", "pb", "tv",
    "BANK_AQ_STALE_2026Q2", "bank_aq_stale",
]
# Cột thuộc khối P2 (CHỈ điểm/fundamental — refresh weekly + khi fingerprint đổi). Còn lại là khối daily.
P2_COLS_ALL = [
    "route", "rating", "core_score", "moat", "in_r8l", "forensic_excl_pit",
    "potential_score", "potential_score_bank_b", "potential_score_bank_a", "potential_score_non_bank",
    "engine_label", "c1_durability", "c2_cf_quality", "c3_cap_alloc", "c4_growth", "c5_risk",
    "risk_fp_val", "d_std_252", "idio_vol60", "rr_quarter", "rr_risk_rating", "ticker_Risk_Rating",
    "roe_trim_min5y", "ROIC3Y", "ROIC_Min5Y", "rev_cagr_3y", "fcf_3y_ta", "lam_cs", "dilution_3y", "Dilution_3Y",
    "dil_ca_3y", "dil_osh_3y", "dil_unknown_cnt_3y", "dil_unknown_flag",
    "CAPITAL_RAISE_PENDING", "capital_raise_pending_detail",
    "re_subtype", "RE_LIQ_GATE_FAIL", "re_liq_gate_fail_cov", "STLTDebt_Eq_P0", "cfo3y", "re_stdebt_cov",
    "unearn_rev_ta", "adv_cust_ta", "landbank_ta",
    "power_lifecycle", "power_tag", "power_lens_verdict", "HYDRO_ONI_FLAG", "oni_anom", "oni_season",
    "CYCLICAL_EXPOSED",
    "bank_quality_score", "inv_pb", "BANK_PB_MISSING", "BANK_VALUE_Q4_FLAG",
    "BANK_AQ_STALE_2026Q2", "bank_aq_stale", "BANK_AQ_MISSING", "bank_quarter",
    "npl_ratio_3_5_pct", "nim_pct", "casa_ratio_pct", "llr_coverage_pct",
    "pe", "pb", "Close", "tv", "known", "quarter", "note", "redflag",
    "p2_rank_pct_route_ig", "p2_quartile_route_ig", "p2_half_route_ig", "p2_quartile_nonbank_ig", "route_diag_warn",
]
P2_COLS = [c for c in P2_COLS_ALL if c not in DAILY_EVENT_COLS]

# Thứ tự cột = export_shadow_v21.keep_cols (bỏ recommended_strategy) + cột r3 — để so parity byte/cột.
V21_KEEP = [
    "ticker", "asof", "time", "route", "rating", "core_score", "moat", "in_universe", "in_r8l", "forensic_excl_pit",
    "potential_score", "potential_score_bank_b", "potential_score_bank_a", "potential_score_non_bank",
    "engine_label", "c1_durability", "c2_cf_quality", "c3_cap_alloc", "c4_growth", "c5_risk",
    "risk_fp_val", "d_std_252", "idio_vol60", "rr_quarter", "rr_risk_rating", "ticker_Risk_Rating",
    "roe_trim_min5y", "ROIC3Y", "ROIC_Min5Y", "rev_cagr_3y", "fcf_3y_ta", "lam_cs", "dilution_3y", "Dilution_3Y",
    "dil_ca_3y", "dil_osh_3y", "dil_unknown_cnt_3y", "dil_unknown_flag",
    "CAPITAL_RAISE_PENDING", "capital_raise_pending_detail",
    "re_subtype", "RE_LIQ_GATE_FAIL", "re_liq_gate_fail_cov", "STLTDebt_Eq_P0", "cfo3y", "re_stdebt_cov",
    "unearn_rev_ta", "adv_cust_ta", "landbank_ta",
    "power_lifecycle", "power_tag", "power_lens_verdict", "HYDRO_ONI_FLAG", "oni_anom", "oni_season",
    "CYCLICAL_EXPOSED",
    "bank_quality_score", "inv_pb", "BANK_PB_MISSING", "BANK_VALUE_Q4_FLAG",
    "BANK_AQ_STALE_2026Q2", "bank_aq_stale", "BANK_AQ_MISSING", "bank_quarter",
    "npl_ratio_3_5_pct", "nim_pct", "casa_ratio_pct", "llr_coverage_pct",
    "ITF_FLOW_TYPE", "ITF_HERD_MANIP", "ITF_PERSIST_vs_MR", "ITF_MACRO_SYNC", "ITF_LIQ_FRICTION",
    "ITF_FLOW_TYPE_L1", "ITF_HERD_MANIP_L1", "itf_flow_type_l2prop",
    "itf_l2_avail", "itf_prop_avail", "itf_l2_max_date", "itf_l2_stale_days",
    "ITF_ARCHETYPE", "ITF_CleanRisk_L1", "ITF_Behavioral_L1L2",
    "dd_60d", "ret_6m_ex1m",
    "ins_buy_osh_90d", "ins_sell_osh_90d", "ins_net_osh_90d", "ins_nbuy_90d", "ins_nsell_90d",
    "ins_activity_flag", "INSIDER_REVERSAL_FLAG", "insider_bear_watch_flag",
    "pe", "pb", "Close", "tv", "known", "quarter", "note", "redflag",
]
R3_ADDED = ["p2_rank_pct_route_ig", "p2_quartile_route_ig", "p2_half_route_ig", "p2_quartile_nonbank_ig",
            "route_diag_warn", "insider_sell_warning", "risk_flags_summary"]
LIVE_ADDED = ["p2_asof", "p2_in_universe", "itf_ff_max_date", "itf_pf_max_date", "itf_l2_guard_date", "itf_l2_guard_src",
              "itf_l2_stale_sessions", "itf_l2_stale", "itf_badge_status", "itf_archetype_display", "bank_aq_source"]
# Cột semantic CŨ (nguồn MỚI NHẤT, theo ngày lịch) — giữ cho parity cột v21, KHÔNG dùng cho quyết định; consumer
# không nhận (read_latest bỏ). Guard thật = itf_l2_guard_date / itf_l2_stale_sessions (nguồn TRỄ NHẤT, theo phiên).
DEPRECATED_COLS = {"itf_l2_max_date": "nguồn L2 mới nhất (lịch) — dùng itf_l2_guard_date",
                   "itf_l2_stale_days": "ngày lịch tới nguồn mới nhất — dùng itf_l2_stale_sessions",
                   "BANK_AQ_STALE_2026Q2": "tên cũ; giá trị = bank_aq_stale (luật quý kỳ vọng)"}


def set_root(root: str) -> None:
    """Đổi gốc dữ liệu (fixture). Hàm port đọc WC lúc GỌI, nên đổi biến module là đủ."""
    global WC, MIKE
    WC = str(Path(root).resolve())
    MIKE = os.path.join(WC, "mike")
    p2.WC = WC
    p1_itf.VNINDEX_CSV = os.path.join(WC, "data", "VNINDEX.csv")


def sha256_file(p) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _truthy(s: pd.Series) -> pd.Series:
    return s.astype(str).str.lower().isin(["true", "1"])


# ---- PORT VERBATIM từ p6_export_shadow_v2.py (compute_current_risk_and_px, compute_pending_raises) ----
def compute_current_risk_and_px(asof: pd.Timestamp) -> tuple[pd.DataFrame, pd.DataFrame]:
    """[src p6_export_shadow_v2.py:46-94] Load daily BQ ticker/*.parquet <= asof, compute causal d_std_252 & idio_vol60,
    and return (px_for_itf, latest_risk_df).
    """
    c = duckdb.connect()
    asof_str = asof.strftime("%Y-%m-%d")
    px = c.execute(
        f"""SELECT ticker, CAST(time AS DATE) AS time, Close, Price, Volume,
                   Trading_Value, Trading_Value_1M_P50, VNINDEX
            FROM read_parquet('{WC}/data/bq_cache/ticker/*.parquet')
            WHERE Close > 0 AND CAST(time AS DATE) <= DATE '{asof_str}'"""
    ).df()
    px["time"] = p2.to_ns(px["time"])
    px["Trading_Value"] = pd.to_numeric(px["Trading_Value"], errors="coerce").fillna(
        pd.to_numeric(px["Price"], errors="coerce").fillna(0.0) * pd.to_numeric(px["Volume"], errors="coerce").fillna(0.0)
    )

    vni = (
        px[px["VNINDEX"].notna() & (px["VNINDEX"] > 0)]
        .groupby("time", sort=False)["VNINDEX"]
        .median()
        .reset_index()
        .rename(columns={"VNINDEX": "vni_close"})
        .sort_values("time", kind="mergesort")
        .reset_index(drop=True)
    )
    vni["vni_ret"] = vni["vni_close"].pct_change()
    vni_ret_map = dict(zip(vni["time"].values, vni["vni_ret"].values))
    vni_cl_map = dict(zip(vni["time"].values, vni["vni_close"].values))

    px = px.sort_values(["ticker", "time"], kind="mergesort").drop_duplicates(["ticker", "time"], keep="last").reset_index(drop=True)
    px["VNINDEX"] = px["time"].map(vni_cl_map)
    px["vni_ret"] = px["time"].map(vni_ret_map)

    rows = []
    for tk, g in px.groupby("ticker", sort=False):
        if len(g) < 2:
            rows.append({"ticker": tk, "d_std_252": np.nan, "idio_vol60": np.nan})
            continue
        cl = g["Close"].to_numpy(dtype=float)
        vr = g["vni_ret"].to_numpy(dtype=float)
        ret = np.full(len(cl), np.nan, dtype=float)
        ret[1:] = cl[1:] / cl[:-1] - 1.0
        d252 = float(pd.Series(ret[-252:]).std(ddof=1)) if np.isfinite(ret[-252:]).sum() >= 120 else np.nan
        iv60 = float(p2.rolling_ols_resid_std(ret[-60:], vr[-60:], window=60, min_periods=40)[-1]) if len(ret) >= 40 else np.nan
        rows.append({"ticker": tk, "d_std_252": d252, "idio_vol60": iv60})

    px_for_itf = px[["ticker", "time", "Close", "Price", "Volume", "Trading_Value", "Trading_Value_1M_P50", "VNINDEX"]].copy()
    return px_for_itf, pd.DataFrame(rows)


def compute_pending_raises(cur: pd.DataFrame, ca_df: pd.DataFrame, asof: pd.Timestamp) -> pd.DataFrame:
    """[src p6_export_shadow_v2.py:97-133] Compute CAPITAL_RAISE_PENDING & capital_raise_pending_detail using capital_raise_lib."""
    asof_str = asof.strftime("%Y-%m-%d")
    iss_all = ca_df[ca_df["event_code"] == "ISS"].copy()
    for sc_col in ("exright_date", "public_date", "issue_method_code", "issue_status_code", "event_status", "ticker"):
        if sc_col in iss_all.columns:
            iss_all[sc_col] = iss_all[sc_col].where(iss_all[sc_col].notna(), None)
    iss_by_tk_rows: dict[str, list[dict]] = {}
    for r in iss_all.to_dict(orient="records"):
        for dcol in ("exright_date", "public_date"):
            v = r.get(dcol)
            if v is not None and not isinstance(v, str):
                r[dcol] = None if pd.isna(v) else str(v)[:10]
            elif isinstance(v, str):
                r[dcol] = v[:10] if v else None
        iss_by_tk_rows.setdefault(str(r["ticker"]), []).append(r)

    pend_flag = np.zeros(len(cur), dtype=bool)
    pend_detail = np.full(len(cur), None, dtype=object)
    tks = cur["ticker"].to_numpy()
    npit = pd.to_numeric(cur["N_pit"], errors="coerce").to_numpy(dtype=float)

    for i, tk in enumerate(tks):
        evs = iss_by_tk_rows.get(str(tk), [])
        if not evs:
            continue
        live_evs, _stale = crl.live_events(evs, asof_str)
        live_warn = [e for e in live_evs if crl.severity(e) == "WARN"]
        if live_warn:
            pend_flag[i] = True
            sh = float(npit[i]) if np.isfinite(npit[i]) and npit[i] > 0 else None
            pend_detail[i] = "; ".join(crl.describe(e, sh) for e in live_warn)

    out = cur.copy()
    out["CAPITAL_RAISE_PENDING"] = pend_flag
    out["capital_raise_pending_detail"] = pend_detail
    return out
# ---- hết khối port p6 ----


def observed_trading_days(start: pd.Timestamp | None = None) -> np.ndarray:
    """Ngày giao dịch QUAN SÁT được trong bq_cache/ticker (Close > 0) từ `start` — lịch cho cửa sổ ĐÃ QUA.
    Không dựa trading_bot.vn_market.is_holiday cho quá khứ: bảng lễ đó thiếu Tết 2026/2027 (arch-review R2 lỗi D)."""
    where = "Close > 0" + (f" AND CAST(time AS DATE) >= DATE '{pd.Timestamp(start).strftime('%Y-%m-%d')}'" if start is not None else "")
    c = duckdb.connect()
    rows = c.execute(f"SELECT DISTINCT CAST(time AS DATE) FROM read_parquet('{WC}/data/bq_cache/ticker/*.parquet') WHERE {where}").fetchall()
    return np.array(sorted(pd.Timestamp(r[0]) for r in rows), dtype="datetime64[ns]")


def resolve_asof_info(req: str | None) -> dict:
    """asof = min(max_t(ticker_1m), max_t(ticker)) (y hệt export_shadow_v21), kẹp bởi --asof nếu có.
    Trả thêm ticker_max / ticker_1m_max / asof_lag_sessions (phiên ticker_1m chậm hơn ticker, lịch QUAN SÁT)."""
    t1m = pd.read_parquet(os.path.join(WC, "data", "bq_cache", "ticker_1m.parquet"), columns=["time", "Close"])
    t1m["time"] = p2.to_ns(t1m["time"])
    max_t_1m = pd.Timestamp(t1m.loc[t1m["Close"].notna() & (t1m["Close"] > 0), "time"].max())
    c = duckdb.connect()
    v = c.execute(
        f"SELECT MAX(CAST(time AS DATE)) AS max_t FROM read_parquet('{WC}/data/bq_cache/ticker/*.parquet') WHERE Close > 0"
    ).fetchone()[0]
    max_tk = pd.Timestamp(v).tz_localize(None)
    auto = min(max_t_1m, max_tk)
    asof = min(pd.Timestamp(req).tz_localize(None), auto) if req else auto
    lo = min(max_t_1m, max_tk)
    obs = observed_trading_days(lo - pd.Timedelta(days=60))
    lag = sessions_between(session_calendar(lo, max(max_t_1m, max_tk), observed=obs), max_t_1m, max_tk)
    return {"asof": asof, "auto_asof": auto, "ticker_max": max_tk.strftime("%Y-%m-%d"),
            "ticker_1m_max": max_t_1m.strftime("%Y-%m-%d"), "asof_lag_sessions": int(max(lag, 0)), "_observed": obs}


def wrapper_check(meta_path: str) -> dict:
    """Quyết định cho run_daily.sh (KHÔNG ghi gì). state:
    NEW  = asof tự giải > itf_asof trong meta ⇒ chạy pull_raw + --daily;
    LAG  = không có ngày mới VÀ (ticker_1m chậm ticker ≥ ASOF_LAG_WARN_SESSIONS phiên HOẶC itf_asof chậm ticker_max ≥ ngưỡng)
           ⇒ wrapper in ❌ ASOF_LAG + rc 4 (arch-review R2 lỗi A: nhánh này từng exit 0 im lặng);
    SAME = không có ngày mới, không trễ ⇒ exit 0."""
    info = resolve_asof_info(None)
    asof_s = info["asof"].strftime("%Y-%m-%d")
    last = ""
    if os.path.exists(meta_path):
        m = json.loads(Path(meta_path).read_text())
        last = str(m.get("itf_asof") or "") if isinstance(m, dict) else ""
    last_d = _parse_day(last)
    tk_max = pd.Timestamp(info["ticker_max"])
    itf_lag = 0
    if last_d is not None and last_d < tk_max:
        itf_lag = sessions_between(session_calendar(last_d, tk_max, observed=info["_observed"]), last_d, tk_max)
    if last_d is None or info["asof"] > last_d:
        state = "NEW"
    elif info["asof_lag_sessions"] >= ASOF_LAG_WARN_SESSIONS or itf_lag >= ASOF_LAG_WARN_SESSIONS:
        state = "LAG"
    else:
        state = "SAME"
    return {"state": state, "asof": asof_s, "last_itf_asof": last or "-", "asof_lag_sessions": info["asof_lag_sessions"],
            "itf_lag_sessions": int(itf_lag), "ticker_max": info["ticker_max"], "ticker_1m_max": info["ticker_1m_max"]}


def resolve_asof(req: str | None) -> pd.Timestamp:
    return resolve_asof_info(req)["asof"]


def session_calendar(start: pd.Timestamp, end: pd.Timestamp, observed=None) -> np.ndarray:
    """Lịch phiên trong [start, end].
    - observed (ngày có giao dịch thật trong bq_cache/ticker) có ⇒ phần ≤ max(observed) = CHÍNH các ngày quan sát
      (lễ chưa khai báo như Tết không bị đếm là phiên); phần > max(observed) = thứ 2-6 trừ vn_market.is_holiday.
    - observed=None ⇒ toàn bộ = thứ 2-6 trừ is_holiday (lịch độc lập; dùng cho tương lai / selfcheck)."""
    start, end = pd.Timestamp(start).normalize(), pd.Timestamp(end).normalize()
    obs = None
    if observed is not None and len(observed):
        obs = pd.DatetimeIndex(pd.to_datetime(np.asarray(observed))).normalize()
    obs_max = obs.max() if obs is not None else None
    days = pd.bdate_range(start, end)
    cal = {d for d in days if not is_holiday(d.date()) and (obs_max is None or d > obs_max)}
    if obs is not None:
        cal |= {d for d in obs if start <= d <= end}
    return np.array(sorted(cal), dtype="datetime64[ns]")


CALENDAR_CLOSURE_MIN_RUN = 3  # ≥3 phiên (lịch độc lập) liền nhau không có dữ liệu ⇒ coi là nghỉ chưa khai báo (Tết), không phải lỗ dữ liệu


def calendar_gaps(observed, asof: pd.Timestamp, lookback_days: int = 45) -> dict:
    """Ngày thứ 2-6 trong (asof-lookback, asof] KHÔNG có dữ liệu trong bq_cache/ticker, gom thành chuỗi liền nhau (ngày lễ
    đã khai báo vẫn nằm trong chuỗi). Chuỗi dài ≥ CALENDAR_CLOSURE_MIN_RUN ngày ⇒ `closures` (nghỉ lễ — kể cả Tết chưa/khai
    báo một phần — chỉ ghi meta, không cảnh báo); chuỗi ngắn hơn ⇒ ngày KHÔNG phải lễ khai báo trong đó = `gaps` (lỗ dữ liệu)."""
    asof = pd.Timestamp(asof).normalize()
    lo = asof - pd.Timedelta(days=lookback_days)
    obs = set(pd.DatetimeIndex(pd.to_datetime(np.asarray(observed))).normalize())
    runs, cur = [], []
    for d in pd.bdate_range(lo + pd.Timedelta(days=1), asof):
        if d in obs:
            if cur:
                runs.append(cur)
            cur = []
        else:
            cur.append(d)
    if cur:
        runs.append(cur)
    fmt = lambda x: x.strftime("%Y-%m-%d")  # noqa: E731
    gaps = [fmt(d) for r in runs if len(r) < CALENDAR_CLOSURE_MIN_RUN for d in r if not is_holiday(d.date())]
    closures = [[fmt(r[0]), fmt(r[-1]), len(r)] for r in runs if len(r) >= CALENDAR_CLOSURE_MIN_RUN]
    return {"gaps": gaps, "closures": closures}


def l2_flow_daily_counts(raw_dir: Path, asof: pd.Timestamp) -> dict[str, pd.Series]:
    """Số mã/ngày (<= asof) của từng nguồn L2 — guard đọc max(time) THỰC + độ phủ, KHÔNG đọc itf_l2_avail."""
    out: dict[str, pd.Series] = {}
    for key, fname in (("ff", "foreign_flow_v2.parquet"), ("pf", "prop_flow_v2.parquet")):
        fpath = raw_dir / fname
        out[key] = pd.Series(dtype="int64")
        if fpath.exists():
            d = pd.read_parquet(fpath, columns=["ticker", "time"])
            d["time"] = p2.to_ns(d["time"])
            d = d[d["time"] <= asof]
            if len(d):
                out[key] = d.groupby("time")["ticker"].nunique().sort_index()
    return out


def sessions_between(trade_days: np.ndarray, d0: pd.Timestamp | None, d1: pd.Timestamp) -> int:
    """Số phiên giao dịch trong (d0, d1]. d0=None ⇒ vô hạn (coi như stale)."""
    if d0 is None:
        return 10**6
    return int(((trade_days > np.datetime64(d0)) & (trade_days <= np.datetime64(d1))).sum())


def l2_guard(counts: dict[str, pd.Series], cal: np.ndarray, asof: pd.Timestamp,
             max_stale: int | None = None) -> dict:
    """Guard L2 (hàm THUẦN — selfcheck gọi trực tiếp cho biên 5/6 phiên & hồi phục).
    Mỗi nguồn: ngày hiệu lực = ngày MỚI NHẤT có n_ticker >= L2_COVERAGE_MIN_RATIO × median L2_COVERAGE_LOOKBACK ngày
    trước nó (nạp thiếu ở max(time) ⇒ lùi về ngày đủ). Số phiên trễ = phiên (lịch độc lập) trong (ngày hiệu lực, asof].
    Nguồn TRỄ NHẤT quyết định; > max_stale phiên ⇒ stale."""
    max_stale = ITF_L2_MAX_STALE_SESSIONS if max_stale is None else max_stale
    by = {}
    for k, s in counts.items():
        ent = {"max_date": None, "eff_date": None, "n_at_max": None, "cov_ratio_at_max": None, "sessions": 10**6}
        if len(s):
            ent["max_date"] = s.index[-1].strftime("%Y-%m-%d")
            vals = s.to_numpy(dtype=float)
            eff = None
            for i in range(len(vals) - 1, -1, -1):
                prev = vals[max(0, i - L2_COVERAGE_LOOKBACK):i]
                med = float(np.median(prev)) if len(prev) >= 5 else np.nan
                ratio = vals[i] / med if np.isfinite(med) and med > 0 else np.nan
                if i == len(vals) - 1:
                    ent["n_at_max"], ent["cov_ratio_at_max"] = int(vals[i]), (round(float(ratio), 4) if np.isfinite(ratio) else None)
                if not np.isfinite(ratio) or ratio >= L2_COVERAGE_MIN_RATIO:
                    eff = s.index[i]
                    break
            if eff is not None:
                ent["eff_date"] = eff.strftime("%Y-%m-%d")
                ent["sessions"] = sessions_between(cal, eff, asof)
        by[k] = ent
    lag_src = max(by, key=lambda k: by[k]["sessions"]) if by else None
    sess = by[lag_src]["sessions"] if lag_src else 10**6
    return {"by_src": by, "guard_src": lag_src, "guard_date": by[lag_src]["eff_date"] if lag_src else None,
            "stale_sessions": int(min(sess, 10**6)), "stale": bool(sess > max_stale), "max_stale": max_stale}


def raw_guard(raw_dir: Path, asof: pd.Timestamp, observed=None) -> dict:
    """Toàn vẹn + độ tươi raw-dir theo raw_manifest.json. Lỗi toàn vẹn (thiếu manifest/file, sha lệch) ⇒ DỪNG
    (SystemExit, không ghi gì). Độ tươi kém ⇒ cờ insider_stale / ca_stale (che cờ tương ứng + rc EXIT_RAW_STALE)."""
    man, errs = rm.verify_raw_dir(raw_dir)
    if errs:
        raise SystemExit("❌ RAW_INVALID: " + "; ".join(errs))
    files = man["files"]
    pulled = pd.Timestamp(str(man.get("pulled_at_ict", ""))[:10]) if man.get("pulled_at_ict") else None
    ins_d = files["insider_v2"].get("max_snapshot_date")
    ca_d = files["ca_snapshot_v2"].get("max_ingested_at")
    ins_d = pd.Timestamp(ins_d) if ins_d else None
    ca_d = pd.Timestamp(ca_d) if ca_d else None
    start = min([x for x in (pulled, ins_d, ca_d) if x is not None] + [asof])
    if observed is None:
        observed = observed_trading_days(start - pd.Timedelta(days=10))
    cal = session_calendar(start, asof, observed=observed)
    lag = {"pull": sessions_between(cal, pulled, asof), "insider_snapshot": sessions_between(cal, ins_d, asof),
           "ca_ingest": sessions_between(cal, ca_d, asof)}
    pull_stale = lag["pull"] > RAW_PULL_MAX_LAG_SESSIONS
    out = {"pulled_at_ict": man.get("pulled_at_ict"), "max_insider_snapshot": ins_d and ins_d.strftime("%Y-%m-%d"),
           "max_ca_ingested": ca_d and ca_d.strftime("%Y-%m-%d"), "lag_sessions": {k: int(min(v, 10**6)) for k, v in lag.items()},
           "limits": {"pull": RAW_PULL_MAX_LAG_SESSIONS, "insider_snapshot": RAW_INSIDER_MAX_LAG_SESSIONS,
                      "ca_ingest": RAW_CA_MAX_LAG_SESSIONS},
           "insider_stale": bool(pull_stale or lag["insider_snapshot"] > RAW_INSIDER_MAX_LAG_SESSIONS),
           "ca_stale": bool(pull_stale or lag["ca_ingest"] > RAW_CA_MAX_LAG_SESSIONS),
           "manifest_sha256": {k: v.get("sha256") for k, v in files.items()}}
    out["raw_stale"] = out["insider_stale"] or out["ca_stale"]
    return out


def compute_full(asof: pd.Timestamp, raw_dir: Path, bank_aq_path: str) -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    """Port export_shadow_v21.main() bước 1-5 (bỏ nhãn chiến lược). Trả (scored, px_for_itf, extra) với
    extra = {l2_counts, fin_known_sha256}."""
    asof_str = asof.strftime("%Y-%m-%d")
    t1m = pd.read_parquet(os.path.join(WC, "data", "bq_cache", "ticker_1m.parquet"))
    t1m["time"] = p2.to_ns(t1m["time"])
    t1m = t1m[t1m["Close"].notna() & (t1m["Close"] > 0)].sort_values(["ticker", "time"], kind="mergesort")
    t1m = t1m[t1m["time"] <= asof]
    t1m_last = t1m.groupby("ticker", sort=False).tail(1).reset_index(drop=True)

    ca_df = pd.read_parquet(raw_dir / "ca_snapshot_v2.parquet")
    msplit_by_tk = p2.build_msplit_lookup(ca_df, os.path.join(WC, "data", "corp_actions.json"))

    c = duckdb.connect()
    fin = c.execute(
        f"""SELECT ticker, CAST(time AS DATE) AS time, quarter, CAST(Release_Date AS DATE) AS Release_Date,
                   Price AS price_fin, Close AS close_fin, BVPS, OShares, PB AS pb_fin, PE AS pe_fin,
                   totalAsset_P0 AS ta, StLiab_P0 AS stl, LtLiab_P0 AS ltl, ROE_Trailing,
                   ROE3Y, ROE5Y, ROE_Min3Y, ROE_Min5Y,
                   ROIC_Trailing, ROIC3Y, ROIC5Y, ROIC_Min3Y, ROIC_Min5Y,
                   NP_P0,NP_P1,NP_P2,NP_P3,NP_P4,NP_P5,NP_P6,NP_P7,
                   Revenue_P0,Revenue_P1,Revenue_P2,Revenue_P3,Revenue_P4,Revenue_P5,Revenue_P6,Revenue_P7,
                   EBITM_P0, EBITM_P4, AssetTurn_P0, AssetTurn_P4, DSO_P0, DSO_P4, AR_P0,
                   Cash_P0, StDebt_P0, LtDebt_P0, DY,
                   CF_OA_P0,CF_OA_P1,CF_OA_P2,CF_OA_P3, CF_Invest_P0,CF_Invest_P1,CF_Invest_P2,CF_Invest_P3,
                   CF_OA_3Y, CF_Invest_3Y,
                   FSCORE, IntCov_P0, Debt_Eq_P0, STLTDebt_Eq_P0, STLTDebt_Eq_P4, FinLev_P0,
                   Inventory_P0, UnearnRev_P0, UnearnRev_P4, AdvCust_P0, AdvCust_P4, RE_Inventory,
                   Dividend_1Y
            FROM read_parquet('{WC}/data/bq_cache/ticker_financial.parquet')
            WHERE BVPS IS NOT NULL AND OShares > 0"""
    ).df()
    fin["time"] = p2.to_ns(fin["time"])
    fin["Release_Date"] = p2.to_ns(fin["Release_Date"])
    fin = fin.sort_values(["ticker", "time"], kind="mergesort").drop_duplicates(["ticker", "time"], keep="last").reset_index(drop=True)
    fin_raw_oshares = fin[fin["time"] <= asof][["ticker", "time", "OShares"]].copy()

    rd_untrusted = release_date_untrusted(fin)
    eff_dt = p2.to_ns(eff_date_of(fin["Release_Date"], fin["time"], rd_untrusted))
    fin["known"] = eff_dt.where(eff_dt >= fin["time"], fin["time"])
    fin = fin[fin["known"] <= asof].sort_values(["ticker", "known", "time"], kind="mergesort").drop_duplicates(["ticker", "known"], keep="last").reset_index(drop=True)
    # [LIVE r2] fingerprint BCTC đã biết tại asof: tập (ticker, time, known) — bắt cả dòng Release_Date NULL
    # (known = time + offset) mà max(Release_Date) bỏ sót. Dùng để vô hiệu cache P2.
    fin_known_sha256 = hashlib.sha256(
        fin[["ticker", "time", "known"]].astype(str).to_csv(index=False).encode()).hexdigest()

    pk_hist = c.execute(
        f"""SELECT ticker, CAST(time AS DATE) AS ptime, Close AS close_rel, Price AS price_tk
            FROM read_parquet('{WC}/data/bq_cache/ticker/*.parquet')
            WHERE Close > 0 AND CAST(time AS DATE) <= DATE '{asof_str}'"""
    ).df()
    pk_hist["ptime"] = p2.to_ns(pk_hist["ptime"])
    pk_hist = pk_hist.sort_values(["ptime", "ticker"], kind="mergesort")
    fin = pd.merge_asof(
        fin.sort_values(["time", "ticker"], kind="mergesort"),
        pk_hist, left_on="time", right_on="ptime", by="ticker", direction="backward", tolerance=pd.Timedelta(days=7),
    )
    fin["price_rel"] = fin["price_tk"].fillna(fin["price_fin"])
    fin = fin[fin["close_rel"].notna() & (fin["price_rel"] > 0)].sort_values(["ticker", "known"], kind="mergesort").reset_index(drop=True)

    e2 = fin["ta"] - fin["stl"].fillna(0) - fin["ltl"].fillna(0)
    has_liab = (fin["stl"].fillna(0) + fin["ltl"].fillna(0)) > 0
    e_pb = np.where((fin["price_fin"] > 0) & (fin["OShares"] > 0) & (fin["pb_fin"] > 0), fin["price_fin"] * fin["OShares"] / fin["pb_fin"], np.nan)
    e1 = fin["BVPS"] * fin["OShares"]
    fin["E"] = np.where(has_liab & e2.notna(), e2, np.where(np.isfinite(e_pb), e_pb, e1))
    fin["N_b"] = np.where(has_liab & (fin["BVPS"] > 0) & (fin["E"] > 0), fin["E"] / fin["BVPS"], np.nan)
    fin = pd.concat([p2.pick_n(g) for _, g in fin.groupby("ticker", sort=False)], ignore_index=True)
    fin["MC_rel"] = fin["price_rel"] * fin["N"]

    def ssum(df_: pd.DataFrame, cols: list[str]) -> pd.Series:
        return df_[cols].sum(axis=1, min_count=len(cols))

    fin["np_ttm"] = ssum(fin, [f"NP_P{i}" for i in range(4)])
    fin["np_prev"] = ssum(fin, [f"NP_P{i}" for i in range(4, 8)])
    fin["rev_ttm"] = ssum(fin, [f"Revenue_P{i}" for i in range(4)])
    fin["rev_prev"] = ssum(fin, [f"Revenue_P{i}" for i in range(4, 8)])
    fin["cfo_ttm"] = ssum(fin, [f"CF_OA_P{i}" for i in range(4)])
    fin["cash"] = fin["Cash_P0"]
    fin["div_ttm"] = fin["DY"].fillna(0) * fin["MC_rel"]
    fin["cv_rev_8q"] = p2.compute_8q_cv(fin[[f"Revenue_P{i}" for i in range(8)]].to_numpy(dtype=float))
    fin["cv_np_8q"] = p2.compute_8q_cv(fin[[f"NP_P{i}" for i in range(8)]].to_numpy(dtype=float))

    div1y_n = np.where(fin["Dividend_1Y"].notna() & (fin["Dividend_1Y"] >= 0), fin["Dividend_1Y"].values * fin["N"].values, np.nan)
    div1y_os = np.where(fin["Dividend_1Y"].notna() & (fin["Dividend_1Y"] >= 0), fin["Dividend_1Y"].values * fin["OShares"].values, np.nan)
    smg = (
        (fin["N_how"].values == "E/BVPS")
        & np.isfinite(div1y_n) & np.isfinite(div1y_os)
        & (np.abs(np.log(fin["N"].values / fin["OShares"].values)) > 0.15)
        & (div1y_n > 0.5 * fin["MC_rel"].values) & (div1y_os <= 0.5 * fin["MC_rel"].values)
    )
    fin["div_cash"] = np.where(smg, fin["div_ttm"].values, np.where(np.isfinite(div1y_n), div1y_n, fin["div_ttm"].values))
    fin["roe_raw"] = fin["ROE_Trailing"]
    fin["roe"] = fin["ROE_Trailing"].clip(-0.5, 0.6)
    fin = fin.rename(columns={"Debt_Eq_P0": "debt_eq", "CF_OA_3Y": "cfo3y", "CF_Invest_3Y": "cfi3y"})
    fin = fin[fin["E"].notna() & (fin["MC_rel"] > 0)].copy()

    os_pit = pd.read_csv(os.path.join(MIKE, "data", "fiinprox_oshares_pit_20260926.csv"))
    os_pit["osh_date"] = p2.to_ns(os_pit["date"])
    os_pit["osh_pit"] = pd.to_numeric(os_pit["shares"], errors="coerce")
    os_pit = (
        os_pit[(os_pit["osh_pit"] > 0) & (os_pit["osh_date"] <= asof)][["ticker", "osh_date", "osh_pit"]]
        .sort_values(["osh_date", "ticker"], kind="mergesort")
        .drop_duplicates(["ticker", "osh_date"], keep="last")
    )

    fin = pd.merge_asof(
        fin.sort_values(["known", "ticker"], kind="mergesort"),
        os_pit, left_on="known", right_on="osh_date", by="ticker", direction="backward",
    ).sort_values(["ticker", "known"], kind="mergesort").reset_index(drop=True)

    fin = pd.concat([p2.roll_stats_p2(g, msplit_by_tk=msplit_by_tk) for _, g in fin.groupby("ticker", sort=False)], ignore_index=True)

    ta_pos = fin["ta"].where(fin["ta"] > 0)
    rev_pos = fin["rev_ttm"].where(fin["rev_ttm"] > 0)
    fin["ar_rev"] = fin["AR_P0"] / rev_pos
    fin["d_dso"] = fin["DSO_P0"] - fin["DSO_P4"]
    fin["bs_accruals"] = -(fin["np_ttm"] - fin["cfo_ttm"]) / ta_pos
    fin["fcf_3y_ta"] = (fin["cfo3y"] + fin["cfi3y"]) / ta_pos
    fin["d_roic"] = fin["ROIC3Y"] - fin["ROIC5Y"]
    fin["d_ebitm"] = fin["EBITM_P0"] - fin["EBITM_P4"]
    fin["d_asset_turn"] = fin["AssetTurn_P0"] - fin["AssetTurn_P4"]
    fin["landbank_ta"] = np.where(fin["RE_Inventory"].notna() & (fin["RE_Inventory"] > 0), fin["RE_Inventory"] / ta_pos, fin["Inventory_P0"] / ta_pos)
    fin["unearn_rev_ta"] = fin["UnearnRev_P0"] / ta_pos
    fin["unearn_rev_yoy"] = (fin["UnearnRev_P0"] - fin["UnearnRev_P4"]) / fin["UnearnRev_P4"].where(fin["UnearnRev_P4"] > 0)
    fin["adv_cust_ta"] = fin["AdvCust_P0"] / ta_pos
    fin["adv_cust_yoy"] = (fin["AdvCust_P0"] - fin["AdvCust_P4"]) / fin["AdvCust_P4"].where(fin["AdvCust_P4"] > 0)
    fin["re_stdebt_cov"] = np.where(
        fin["StDebt_P0"].notna(),
        fin["StDebt_P0"] / np.maximum(fin["cash"].fillna(0.0) + np.maximum(fin["cfo3y"].fillna(0.0), 0.0), 1e9),
        np.nan,
    )
    fin["d_stlt_deq"] = fin["STLTDebt_Eq_P0"] - fin["STLTDebt_Eq_P4"]
    tot_debt = fin["StDebt_P0"].fillna(0.0) + fin["LtDebt_P0"].fillna(0.0)
    fin["cfo_debt_cov"] = np.where(tot_debt > 0, fin["cfo_ttm"] / tot_debt, np.nan)
    fin["fcf_3y"] = fin["cfo3y"] + fin["cfi3y"]

    sue_denom = np.maximum(np.abs(fin["np_prev"]), ta_pos * 0.01)
    fin["SUE"] = np.where(
        fin["np_ttm"].notna() & fin["np_prev"].notna() & sue_denom.notna() & (sue_denom > 0),
        (fin["np_ttm"] - fin["np_prev"]) / sue_denom,
        np.nan,
    )
    fin_latest = fin.sort_values(["ticker", "known"], kind="mergesort").groupby("ticker", sort=False).tail(1).reset_index(drop=True)

    # 3. Current cross-section
    t1m_cols = ["ticker", "time", "Close", "Price", "Volume", "Trading_Value_1M_P50", "ICB_Code", "PE", "PB", "Risk_Rating"]
    cur = t1m_last[t1m_cols].rename(columns={"Trading_Value_1M_P50": "tv", "Risk_Rating": "ticker_Risk_Rating"}).merge(
        fin_latest, on="ticker", how="left", suffixes=("", "_f")
    )
    cur["icb4"] = p2.fmt_icb(cur["ICB_Code"])
    cur["pb"] = cur["PB"].where(cur["PB"].notna(), cur["pb_fin"])
    cur["pe"] = cur["PE"].where(cur["PE"].notna(), cur["pe_fin"])
    cur["ey"] = np.where(cur["pe"].notna() & (cur["pe"] > 0), 1.0 / cur["pe"], 0.0)
    cur["days_since_known"] = (asof - cur["known"]).dt.days
    cur["ym"] = cur["time"].dt.to_period("M").astype(str)
    cur["asof"] = asof_str

    os_pit_t = (
        os_pit.rename(columns={"osh_date": "osh_date_t", "osh_pit": "osh_pit_t"})
        .sort_values(["osh_date_t", "ticker"], kind="mergesort")
    )
    cur = pd.merge_asof(
        cur.sort_values(["time", "ticker"], kind="mergesort"),
        os_pit_t, left_on="time", right_on="osh_date_t", by="ticker", direction="backward",
    ).sort_values("ticker", kind="mergesort").reset_index(drop=True)

    _N_pit = cur["N"].to_numpy(dtype=float).copy()
    m_new = cur["osh_date_t"].notna() & (cur["osh_date_t"] > cur["known"]) & cur["osh_pit_t"].notna() & (cur["osh_pit_t"] > 0)
    m_t1a = m_new & cur["osh_pit"].notna() & (np.abs(np.log(cur["osh_pit"] / cur["N"])) <= 0.05) & (np.abs(np.log(cur["osh_pit_t"] / cur["N"])) > 0.01)
    m_t1b = (
        m_new & cur["osh_pit"].notna()
        & (np.abs(np.log(cur["osh_pit"] / cur["N"])) > 0.05)
        & (np.abs(np.log(cur["osh_pit_t"] / cur["osh_pit"])) > 0.01)
        & (np.abs(np.log(cur["osh_pit_t"] / cur["N"])) > 0.05)
        & ((cur["osh_pit_t"] > cur["osh_pit"]) == (cur["osh_pit_t"] > cur["N"]))
    )
    m_t1c = m_new & cur["osh_pit"].isna() & (np.abs(np.log(cur["osh_pit_t"] / cur["N"])) > 0.01)
    tier1 = (m_t1a | m_t1b | m_t1c).to_numpy(dtype=bool)
    _N_pit = np.where(tier1, cur["osh_pit_t"].to_numpy(dtype=float), _N_pit)

    tier2 = np.zeros(len(cur), dtype=bool)
    with open(os.path.join(WC, "data", "corp_actions.json"), encoding="utf-8") as _caf:
        _ca_raw = json.load(_caf)
    _acts = _ca_raw.get("actions", []) if isinstance(_ca_raw, dict) else _ca_raw
    _acts = [a for a in _acts if str(a.get("_status", "")).startswith("CONFIRMED") and float(a.get("qty_multiplier", 1.0)) > 1.0]
    _acts.sort(key=lambda a: (str(a["ticker"]), str(a["ex_date"])))
    for _a in _acts:
        tk = str(_a["ticker"])
        ex_dt = pd.Timestamp(_a["ex_date"]).tz_localize(None)
        mult = float(_a["qty_multiplier"])
        m_ca = (
            (cur["ticker"] == tk) & (cur["known"] < ex_dt) & (ex_dt <= cur["time"])
            & (cur["osh_date_t"].isna() | (cur["osh_date_t"] < ex_dt))
        ).to_numpy(dtype=bool)
        _N_pit = np.where(m_ca, _N_pit * mult, _N_pit)
        tier2 |= m_ca

    _dpf = np.log(cur["price_rel"] / cur["close_rel"]) - np.log(cur["Price"] / cur["Close"])
    tier3 = (
        (~tier1) & (~tier2)
        & (cur["osh_pit_t"].isna() | (cur["time"] > pd.Timestamp("2026-09-25"))).to_numpy(dtype=bool)
        & np.isfinite(_dpf.to_numpy(dtype=float)) & (_dpf.to_numpy(dtype=float) > 0.15)
    )
    _N_pit = np.where(tier3, _N_pit * np.exp(np.where(tier3, _dpf.to_numpy(dtype=float), 0.0)), _N_pit)
    cur["N_pit"] = _N_pit

    px_for_itf, rk_df = compute_current_risk_and_px(asof)
    cur = cur.merge(rk_df, on="ticker", how="left")

    r8l = pd.read_csv(os.path.join(WC, "data", "rating_8l.csv"))
    r8lh = pd.read_csv(os.path.join(WC, "data", "rating_8l_history.csv"))
    r8lh["rat_time"] = p2.to_ns(r8lh["eff_date"])
    r8lh = r8lh[r8lh["rat_time"] <= asof].sort_values(["ticker", "rat_time"], kind="mergesort").groupby("ticker", sort=False).tail(1)

    r8l_sub = r8l[["ticker", "route", "rating", "core_score", "moat", "note", "redflag"]].rename(
        columns={"route": "route_8l", "rating": "rating_8l"}
    )
    r8lh_sub = r8lh[["ticker", "route", "rating"]].rename(columns={"route": "route_hist", "rating": "rating_hist"})
    cur = cur.merge(r8l_sub, on="ticker", how="left").merge(r8lh_sub, on="ticker", how="left")
    cur["in_r8l"] = cur["route_8l"].notna()
    cur["route"] = cur["route_8l"].fillna(cur["route_hist"]).fillna("COMPOUNDER")
    cur["rating"] = cur["rating_8l"].fillna(cur["rating_hist"])

    uni = pd.read_parquet(os.path.join(WC, "data", "bq_cache", "universe_pit", f"{asof.year}.parquet"))
    uni["time"] = p2.to_ns(uni["time"])
    uni = uni[uni["time"] <= asof]
    u_max = uni["time"].max()
    u_set = set(uni.loc[(uni["time"] == u_max) & uni["in_universe"].fillna(False), "ticker"])
    cur["in_universe"] = cur["ticker"].isin(u_set)

    rr = c.execute(
        f"""SELECT DISTINCT quarter, ticker, Beta AS rr_beta, D_Beta AS rr_d_beta,
                   Dev AS rr_dev, D_Dev AS rr_d_dev, Risk_Rating AS rr_risk_rating
            FROM read_parquet('{WC}/data/bq_cache/risk_rating.parquet')"""
    ).df().drop_duplicates(["quarter", "ticker"])
    rr["rr_quarter_end"] = p2.quarter_end_ns(rr["quarter"])
    rr = rr[rr["rr_quarter_end"].notna() & (rr["rr_quarter_end"] <= asof)].sort_values(["ticker", "rr_quarter_end"], kind="mergesort")
    rr_last = rr.groupby("ticker", sort=False).tail(1).rename(columns={"quarter": "rr_quarter"})
    cur = cur.merge(rr_last, on="ticker", how="left")
    _rrm = cur["rr_quarter_end"].notna()
    assert (cur.loc[_rrm, "rr_quarter_end"] <= asof).all(), "PIT error: rr_quarter_end > asof!"

    bk = pd.read_csv(os.path.join(WC, bank_aq_path))
    bk = bk.sort_values(["ticker", "year", "quarter"], kind="mergesort").reset_index(drop=True)
    bk["q_idx"] = bk["year"] * 4 + bk["quarter"]
    bk_lag = bk[["ticker", "q_idx", "nim_pct", "npl_ratio_3_5_pct"]].copy()
    bk_lag["q_idx"] = bk_lag["q_idx"] + 4
    bk = bk.merge(bk_lag.rename(columns={"nim_pct": "nim_lag4", "npl_ratio_3_5_pct": "npl_lag4"}), on=["ticker", "q_idx"], how="left")
    bk["d_nim_4q"] = bk["nim_pct"] - bk["nim_lag4"]
    bk["d_npl_4q"] = bk["npl_ratio_3_5_pct"] - bk["npl_lag4"]
    bk["bank_quarter"] = bk["year"].astype(str) + "Q" + bk["quarter"].astype(str)
    q_end = pd.to_datetime(dict(year=bk["year"], month=bk["quarter"].map({1: 3, 2: 6, 3: 9, 4: 12}), day=1)) + pd.offsets.MonthEnd(0)
    bk["bank_known"] = p2.to_ns(q_end) + pd.to_timedelta(np.where(bk["quarter"] == 4, p2.KD_Y, p2.KD_Q), unit="D")
    bk = bk[bk["bank_known"] <= asof].sort_values(["ticker", "bank_known"], kind="mergesort")
    bk_last = bk.groupby("ticker", sort=False).tail(1)[["ticker", "bank_quarter", "bank_known", "npl_ratio_3_5_pct", "nim_pct", "casa_ratio_pct", "llr_coverage_pct", "d_nim_4q", "d_npl_4q"]]
    cur = cur.merge(bk_last, on="ticker", how="left")

    oni = pd.read_csv(os.path.join(WC, "data", "oni_index.csv"))
    oni["m_end"] = oni["season"].map(p2.SEASON_MONTH)
    oni = oni[oni["m_end"].notna()].copy()
    oni["yr_end"] = np.where(oni["season"] == "NDJ", oni["year"] + 1, oni["year"])
    oni["season_end"] = p2.to_ns(pd.to_datetime(dict(year=oni["yr_end"], month=oni["m_end"], day=1)) + pd.offsets.MonthEnd(0))
    oni["oni_avail"] = oni["season_end"] + pd.Timedelta(days=45)
    oni = oni[oni["oni_avail"] <= asof].sort_values("oni_avail", kind="mergesort")
    latest_oni = oni.iloc[-1]
    cur["oni_anom"] = float(latest_oni["anom"])
    cur["oni_season"] = f"{int(latest_oni['year'])}-{latest_oni['season']}"

    f_n_pit = fin[["ticker", "known", "N"]].dropna(subset=["known", "N"]).copy()
    dil_ca, dil_unk_cnt, _ca_den_sources = p2.compute_ca_dilution_3y(
        cur, ca_df, os_pit, f_n_pit, fin_raw=fin_raw_oshares, allow_live_asof_fallback=True,
    )
    cur["dil_ca_3y"] = dil_ca
    cur["dil_unknown_cnt_3y"] = dil_unk_cnt
    cur["dil_unknown_flag"] = (dil_unk_cnt > 0)

    ref_pan = pd.read_parquet(raw_dir / "panel_p2_v2.parquet", columns=["ticker", "ym", "time", "N_pit"])
    ref_pan = ref_pan[p2.to_ns(ref_pan["time"]) <= asof].copy()
    cur["dil_osh_3y"] = p2.compute_3y_osh_dilution(cur, msplit_by_tk, ref_pan=ref_pan)
    cur["dilution_3y"] = np.where(np.isfinite(cur["dil_osh_3y"]), np.maximum(cur["dil_ca_3y"], cur["dil_osh_3y"]), cur["dil_ca_3y"])
    cur["Dilution_3Y"] = cur["dilution_3y"]
    cur = compute_pending_raises(cur, ca_df, asof)

    ff = pd.read_csv(os.path.join(WC, "data", "forensic_flags.csv"))
    ff = ff[(ff["severity"] == "exclude") & (p2.to_ns(ff["date"]) <= asof)]
    cur["forensic_excl_pit"] = cur["ticker"].isin(set(ff["ticker"]))

    pl = pd.read_csv(os.path.join(WC, "data", "power_lens.csv"))
    cur = cur.merge(pl[["ticker", "verdict", "action"]].rename(columns={"verdict": "power_lens_verdict", "action": "power_lens_action"}), on="ticker", how="left")

    cur["is_kcn"] = cur["ticker"].isin(p4.KCN_SET) | (cur["unearn_rev_ta"].fillna(0.0) >= 0.10)
    cur["_snapshot_grp"] = "CURRENT"

    # 4. 5-axis PIT ITF & causal 90d insider features
    eval_grid = cur[["ticker", "time", "in_universe"]].copy()
    eval_grid["ym"] = "CURRENT"
    raw_itf = p1_itf.compute_raw_itf_at_eval_dates(
        px_df=px_for_itf,
        eval_grid=eval_grid,
        foreign_flow_path=str(raw_dir / "foreign_flow_v2.parquet"),
        prop_flow_path=str(raw_dir / "prop_flow_v2.parquet"),
        asof=asof,
    )
    itf_scored = p1_itf.score_itf_cross_sections(raw_itf, group_col="ym", ref_col="in_universe")
    itf_scored["ITF_ARCHETYPE"] = p1_itf.classify_itf_archetype(itf_scored, cutoffs=None)

    drop_dup_itf = [c_name for c_name in ("time", "ym", "in_universe") if c_name in itf_scored.columns]
    itf_join = itf_scored.drop(columns=drop_dup_itf, errors="ignore")
    new_itf_cols = ["ticker"] + [c_name for c_name in itf_join.columns if c_name != "ticker" and c_name not in cur.columns]
    cur = cur.merge(itf_join[new_itf_cols], on="ticker", how="left")

    cur = p2.compute_insider_features(cur, raw_dir / "insider_v2.parquet")

    # 5. Scorecards V2 (locked N=1 C5 = V2_C3_neg_d_std_252, BANK(b) shadow-only)
    scored = p4.score_all_routes(cur, group_col="_snapshot_grp")
    scored = scored.sort_values(["ticker"], kind="mergesort").reset_index(drop=True)
    scored["re_liq_gate_fail_cov"] = scored["RE_LIQ_GATE_FAIL"]

    l2_counts = l2_flow_daily_counts(raw_dir, asof)
    l2_max = max([s_.index[-1] for s_ in l2_counts.values() if len(s_)], default=None)
    # DEPRECATED (semantic v21: nguồn MỚI NHẤT, ngày lịch) — giữ cho parity cột; guard thật ở build_frame/l2_guard
    scored["itf_l2_max_date"] = l2_max.strftime("%Y-%m-%d") if l2_max is not None else ""
    scored["itf_l2_stale_days"] = int((asof - l2_max).days) if l2_max is not None else -1
    scored["bank_aq_stale"] = scored["BANK_AQ_STALE_2026Q2"].fillna(False)  # luật quý kỳ vọng (score_v2c3)
    scored["insider_bear_watch_flag"] = scored["INSIDER_REVERSAL_FLAG"].astype(str) == "INSIDER_BEAR_WATCH"

    uncls = scored[scored["engine_label"] == "UNCLASSIFIED"]
    mx_uncls = float(uncls["potential_score"].max()) if uncls["potential_score"].notna().any() else 0.0
    assert mx_uncls <= 70.0 + 1e-9, f"UNCLASSIFIED violated <=70.0: {mx_uncls}"
    return scored, px_for_itf, {"l2_counts": l2_counts, "fin_known_sha256": fin_known_sha256}


def descriptive_p2(d: pd.DataFrame) -> pd.DataFrame:
    """Port r3: quartile P2 trong route-IG (chỉ phụ thuộc khối P2 + in_universe)."""
    d = d.copy()
    iu = _truthy(d["in_universe"])
    ig = iu & (d["rating"] <= 3) & (d["route"] != "BANK") & d["potential_score"].notna()
    d["p2_rank_pct_route_ig"] = np.nan
    d.loc[ig, "p2_rank_pct_route_ig"] = (d[ig].groupby("route")["potential_score"]
                                          .rank(pct=True, method="average") * 100).round(2)
    q = np.select([d["p2_rank_pct_route_ig"] <= 25, d["p2_rank_pct_route_ig"] <= 50,
                   d["p2_rank_pct_route_ig"] <= 75], ["Q1", "Q2", "Q3"], "Q4")
    d["p2_quartile_route_ig"] = np.where(ig, q, "OUT_OF_IG")
    small = ig & d["route"].isin(["CYCLICAL", "POWER", "SECURITIES", "INSURANCE"])
    d.loc[small, "p2_quartile_route_ig"] = "NA_SMALL_ROUTE"
    d["p2_half_route_ig"] = np.where(ig, np.where(d["p2_rank_pct_route_ig"] > 50, "TOP_HALF", "BOT_HALF"), "")
    d.loc[d["route"] == "BANK", "p2_quartile_route_ig"] = "SHADOW_ONLY_BANK"
    d["p2_quartile_nonbank_ig"] = np.where(ig, q, "OUT_OF_IG")
    d["route_diag_warn"] = np.where(d["route"] == "POWER", "POWER_NO_SIGNAL_HIST", "")
    return d


def descriptive_daily(d: pd.DataFrame, l2_stale: bool, raw: dict | None = None) -> pd.DataFrame:
    """Port r3: insider_sell_warning + risk_flags_summary (dùng in_universe/ITF tươi). L2_STALE theo guard phiên.
    [LIVE r2] raw guard: insider_stale ⇒ che insider_sell_warning (+ RAW_STALE_INSIDER); ca_stale ⇒ che
    CAPITAL_RAISE_PENDING/detail (+ RAW_STALE_CA). raw=None hoặc tươi ⇒ y hệt r3 (parity)."""
    d = d.copy()
    raw = raw or {}
    iu = _truthy(d["in_universe"])
    d["insider_sell_warning"] = iu & (d["INSIDER_REVERSAL_FLAG"] == "INSIDER_BEAR_WATCH")
    if raw.get("insider_stale"):
        d["insider_sell_warning"] = False
    if raw.get("ca_stale"):
        d["CAPITAL_RAISE_PENDING"] = False
        d["capital_raise_pending_detail"] = None
    flags = {
        "INSIDER_SELL_WARNING": d["insider_sell_warning"],
        "EQUITY_INSOLVENCY_FLOOR_E_LE_0": _truthy(d["RE_LIQ_GATE_FAIL"]),
        "FORENSIC_EXCL": _truthy(d["forensic_excl_pit"]),
        "DIL_UNKNOWN": _truthy(d["dil_unknown_flag"]),
        "CAPITAL_RAISE_PENDING": _truthy(d["CAPITAL_RAISE_PENDING"]),
        "L2_STALE": pd.Series(l2_stale, index=d.index),
        "BANK_AQ_STALE": _truthy(d["bank_aq_stale"]),
        "RAW_STALE_INSIDER": pd.Series(bool(raw.get("insider_stale")), index=d.index),
        "RAW_STALE_CA": pd.Series(bool(raw.get("ca_stale")), index=d.index),
    }
    fl = pd.DataFrame(flags)
    d["risk_flags_summary"] = [";".join(k for k in flags if row[k]) for row in fl.to_dict(orient="records")]
    return d


def assert_no_strategy_tokens(d: pd.DataFrame) -> None:
    bad_cols = [c for c in d.columns if any(t in c for t in BANNED_TOKENS)]
    assert not bad_cols, f"cột chứa token chiến lược: {bad_cols}"
    pat = "|".join(BANNED_TOKENS)
    for c in d.columns:
        if d[c].dtype == object and c != "note":
            assert not d[c].astype(str).str.contains(pat).any(), f"giá trị chứa token chiến lược ở cột {c}"


def check_n_in_universe(n_iu: int, asof: pd.Timestamp) -> int:
    if not (N_IN_UNIVERSE_RANGE[0] <= n_iu <= N_IN_UNIVERSE_RANGE[1]):
        raise SystemExit(f"❌ n_in_universe={n_iu} ngoài dải {N_IN_UNIVERSE_RANGE} tại asof {asof.date()} "
                         f"(universe_pit/{asof.year}.parquet rỗng/thiếu?) — DỪNG, không ghi")
    return n_iu


def build_frame(asof: pd.Timestamp, raw_dir: Path, bank_aq_path: str, raw: dict | None = None) -> tuple[pd.DataFrame, dict]:
    """Tính ĐỦ P2 + ITF tại asof. Trả (frame cột V21_KEEP + R3_ADDED + LIVE_ADDED, info guard)."""
    scored, px_for_itf, extra = compute_full(asof, raw_dir, bank_aq_path)
    d = scored[[c for c in V21_KEEP if c in scored.columns]].copy()
    n_iu = check_n_in_universe(int(_truthy(d["in_universe"]).sum()), asof)
    d = descriptive_p2(d)
    trade_days = np.sort(px_for_itf.loc[px_for_itf["VNINDEX"].notna(), "time"].unique())
    cal = session_calendar(pd.Timestamp(trade_days.min()), asof, observed=trade_days)
    cg = calendar_gaps(trade_days, asof)
    gaps = cg["gaps"]
    g = l2_guard(extra["l2_counts"], cal, asof)
    l2_stale = g["stale"]
    d = descriptive_daily(d, l2_stale, raw)
    d["p2_asof"] = asof.strftime("%Y-%m-%d")
    d["p2_in_universe"] = d["in_universe"]
    d["itf_ff_max_date"] = g["by_src"].get("ff", {}).get("max_date") or ""
    d["itf_pf_max_date"] = g["by_src"].get("pf", {}).get("max_date") or ""
    d["itf_l2_guard_date"] = g["guard_date"] or ""
    d["itf_l2_guard_src"] = g["guard_src"] or ""
    d["itf_l2_stale_sessions"] = g["stale_sessions"]
    d["itf_l2_stale"] = l2_stale
    d["itf_badge_status"] = "HIDDEN_L2_STALE" if l2_stale else "OK"
    d["itf_archetype_display"] = "" if l2_stale else d["ITF_ARCHETYPE"].fillna("")
    d["bank_aq_source"] = os.path.basename(bank_aq_path)
    d = d.sort_values("ticker", kind="mergesort").reset_index(drop=True)
    info = {"l2_guard": g, "l2_stale": bool(l2_stale), "calendar_gaps": gaps, "calendar_closures": cg["closures"],
            "n_in_universe": n_iu,
            "fin_known_sha256": extra["fin_known_sha256"], "raw_guard": raw}
    # baselines PIT cho --lock-cohort: roe/ROE3Y/roe_trim_min5y/known tại asof, từ khối fin PIT đã dùng để chấm
    info["_baselines"] = scored[["ticker", "roe", "ROE3Y", "roe_trim_min5y", "known"]].copy()
    return d, info


def apply_p2_cache(d_new: pd.DataFrame, cache: pd.DataFrame, raw: dict | None = None) -> pd.DataFrame:
    """Giữ khối P2 (CHỈ điểm/fundamental) từ cache (p2_asof cũ); cờ sự kiện/giá/ITF/insider/in_universe tươi;
    tính lại insider/risk flags."""
    keep = ["ticker"] + [c for c in d_new.columns if c not in P2_COLS and c not in ("ticker", "p2_asof", "p2_in_universe")]
    p2c = cache[["ticker"] + P2_COLS + ["p2_asof", "p2_in_universe"]]
    out = d_new[keep].merge(p2c, on="ticker", how="left")
    l2_stale = bool(d_new["itf_l2_stale"].iloc[0]) if len(d_new) else True
    out = descriptive_daily(out, l2_stale, raw)
    cols = [c for c in V21_KEEP if c in out.columns] + R3_ADDED + LIVE_ADDED
    return out[cols].sort_values("ticker", kind="mergesort").reset_index(drop=True)


def latest_release_date(asof: pd.Timestamp) -> str:
    c = duckdb.connect()
    v = c.execute(
        f"""SELECT MAX(CAST(Release_Date AS DATE)) FROM read_parquet('{WC}/data/bq_cache/ticker_financial.parquet')
            WHERE CAST(Release_Date AS DATE) <= DATE '{asof.strftime("%Y-%m-%d")}'"""
    ).fetchone()[0]
    return str(pd.Timestamp(v).date()) if v is not None else ""


def atomic_write_bytes(path: Path, data: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=str(path.parent), prefix=f".{path.name}.", suffix=".tmp")
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(data)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)


def frame_csv_bytes(d: pd.DataFrame) -> bytes:
    return d.to_csv(index=False).encode("utf-8")


def code_manifest() -> dict:
    files = [HERE / f for f in ("run_shadow_v22.py", "features_p2.py", "itf_compute.py", "score_v2c3.py", "raw_manifest.py")]
    libs = [Path(WC_REAL) / "rating_8l_history.py", Path(WC_REAL) / "oshares_live.py",
            Path(WC_REAL) / "mike" / "bin" / "capital_raise_lib.py", Path(WC_REAL) / "trading_bot" / "vn_market.py"]
    return {str(p.name): sha256_file(p) for p in files + libs}


# Input nuôi khối P2 (đổi ⇒ fingerprint đổi ⇒ refresh cache). ca_snapshot (dil_ca_3y) CỐ Ý không vào: nạp hằng
# ngày ⇒ cache vô nghĩa; dilution P2 đi theo nhịp weekly. ticker_financial vào qua fin_known_sha256 (tập known<=asof).
P2_INPUT_FILES = ("data/rating_8l.csv", "data/rating_8l_history.csv", "data/forensic_flags.csv", "data/corp_actions.json",
                  "data/power_lens.csv", "data/oni_index.csv", "data/bq_cache/risk_rating.parquet",
                  "mike/data/fiinprox_oshares_pit_20260926.csv")


def p2_fingerprint(info: dict, bank_aq_path: str) -> dict:
    code = hashlib.sha256(json.dumps(code_manifest(), sort_keys=True).encode()).hexdigest()
    inputs = {rel: sha256_file(os.path.join(WC, rel)) for rel in P2_INPUT_FILES + (bank_aq_path,)}
    return {"fin_known_sha256": info["fin_known_sha256"], "code_sha256": code, "inputs_sha256": inputs}


def decide_p2_cache(cache_f: Path, cache_meta_f: Path, asof: pd.Timestamp, fp: dict, mode: str):
    """→ (refresh_reason | None, cache_df | None, skipped_reason | None). Thứ tự: force → không cache → meta/sha hỏng
    → asof lùi → tuổi ≥ P2_REFRESH_DAYS → fingerprint đổi. mode=skip chỉ bỏ qua tuổi/fingerprint (không bỏ qua
    no_cache / cache hỏng / asof lùi)."""
    if mode == "force":
        return "force", None, None
    if not cache_f.exists() or not cache_meta_f.exists():
        return "no_cache", None, None
    try:
        cm = json.loads(cache_meta_f.read_text())
        p2a = _parse_day(cm.get("p2_asof"))
        if p2a is None:
            return "cache_meta_invalid", None, None
    except Exception:  # noqa: BLE001 — meta hỏng ⇒ tính lại, không đoán
        return "cache_meta_invalid", None, None
    if sha256_file(cache_f) != cm.get("sha256"):
        return "cache_sha_mismatch", None, None
    age = (asof - p2a).days
    if age < 0:
        return "asof_before_cache", None, None
    reason = None
    if age >= P2_REFRESH_DAYS:
        reason = f"weekly_age_{age}d"
    else:
        old = cm.get("fingerprint") or {}
        changed = [k for k in ("fin_known_sha256", "code_sha256") if old.get(k) != fp[k]]
        oi = old.get("inputs_sha256") or {}
        changed += [f"input:{k}" for k, v in fp["inputs_sha256"].items() if oi.get(k) != v]
        if changed:
            reason = "fingerprint_changed:" + ",".join(changed)
    if reason and mode == "skip":
        return None, _read_cache(cache_f), reason
    if reason:
        return reason, None, None
    return None, _read_cache(cache_f), None


def _read_cache(cache_f: Path) -> pd.DataFrame:
    c = pd.read_parquet(cache_f)
    miss = [k for k in ["ticker"] + P2_COLS + ["p2_asof", "p2_in_universe"] if k not in c.columns]
    if miss:
        raise SystemExit(f"❌ p2_cache thiếu cột {miss[:5]} — xoá cache hoặc chạy --p2-refresh force")
    return c


def input_manifest(raw_dir: Path, bank_aq_path: str) -> dict:
    files = [os.path.join(WC, "data", "bq_cache", "ticker_1m.parquet"),
             os.path.join(WC, "data", "bq_cache", "ticker_financial.parquet"),
             os.path.join(WC, "data", "bq_cache", "risk_rating.parquet"),
             os.path.join(WC, "data", "rating_8l.csv"), os.path.join(WC, "data", "rating_8l_history.csv"),
             os.path.join(WC, "data", "corp_actions.json"), os.path.join(WC, "data", "forensic_flags.csv"),
             os.path.join(WC, "data", "power_lens.csv"), os.path.join(WC, "data", "oni_index.csv"),
             os.path.join(MIKE, "data", "fiinprox_oshares_pit_20260926.csv"), os.path.join(WC, bank_aq_path)]
    files += [str(raw_dir / f) for f in ("ca_snapshot_v2.parquet", "foreign_flow_v2.parquet", "prop_flow_v2.parquet",
                                         "insider_v2.parquet", "panel_p2_v2.parquet")]
    return {f: {"size": os.path.getsize(f), "mtime_ns": os.stat(f).st_mtime_ns} for f in files if os.path.exists(f)}


def guard_out_path(p: Path) -> None:
    rp = str(Path(p).resolve())
    for ld in LOCKED_DIRS:
        if f"/{ld}" in rp:
            raise SystemExit(f"TỪ CHỐI ghi vào thư mục khoá hash: {rp}")


def _lock_path(args) -> Path:
    return Path(args.lock_file) if args.lock_file else Path(args.state_dir).parent / "pipeline.lock"


def run_daily(args, ainfo: dict, raw_dir: Path, bank_aq_path: str, raw: dict) -> int:
    asof = ainfo["asof"]
    out_dir = Path(args.out_dir)
    state_dir = Path(args.state_dir)
    guard_out_path(out_dir)
    guard_out_path(state_dir)
    cache_f = state_dir / "p2_cache.parquet"
    cache_meta_f = state_dir / "p2_cache.meta.json"
    rel = latest_release_date(asof)
    d_full, info = build_frame(asof, raw_dir, bank_aq_path, raw)
    fp = p2_fingerprint(info, bank_aq_path)
    reason, cache, skipped = decide_p2_cache(cache_f, cache_meta_f, asof, fp, args.p2_refresh)
    if reason:
        atomic_write_bytes(cache_f, _parquet_bytes(d_full))
        atomic_write_bytes(cache_meta_f, json.dumps({"p2_asof": asof.strftime("%Y-%m-%d"), "latest_release_date": rel,
                                                     "refresh_reason": reason, "fingerprint": fp,
                                                     "sha256": sha256_file(cache_f)}, indent=1).encode())
        d = d_full[[c for c in V21_KEEP if c in d_full.columns] + R3_ADDED + LIVE_ADDED]
    else:
        d = apply_p2_cache(d_full, cache, raw)
    assert_no_strategy_tokens(d)
    csv_b = frame_csv_bytes(d)
    p2_asof = str(d["p2_asof"].dropna().iloc[0]) if d["p2_asof"].notna().any() else ""
    g = info["l2_guard"]
    asof_lag_warn = ainfo["asof_lag_sessions"] >= ASOF_LAG_WARN_SESSIONS
    meta = {
        "version": VERSION, "locked_c5": LOCKED_C5, "mode": "daily",
        "p2_asof": p2_asof, "p2_ttl_days": P2_TTL_DAYS,
        "p2_refresh_reason": reason or (f"skip:{skipped}" if skipped else "cache_hit"),
        "p2_fingerprint": fp, "latest_release_date": rel,
        "itf_asof": asof.strftime("%Y-%m-%d"), "itf_ttl_days": ITF_TTL_DAYS,
        "itf_l2_guard": g, "itf_l2_guard_date": g["guard_date"], "itf_l2_stale_sessions": g["stale_sessions"],
        "itf_l2_max_stale_sessions": ITF_L2_MAX_STALE_SESSIONS, "itf_l2_stale": info["l2_stale"],
        "calendar_gaps": info["calendar_gaps"], "calendar_closures": info["calendar_closures"],
        "n_in_universe": info["n_in_universe"],
        "raw_guard": raw, "raw_stale": bool(raw["raw_stale"]),
        "ticker_max": ainfo["ticker_max"], "ticker_1m_max": ainfo["ticker_1m_max"],
        "asof_lag_sessions": ainfo["asof_lag_sessions"], "asof_lag_warn": asof_lag_warn,
        "deprecated_cols": DEPRECATED_COLS,
        "bank_aq_source": os.path.basename(bank_aq_path),
        "rows": int(len(d)), "csv_sha256": hashlib.sha256(csv_b).hexdigest(),
        "code_sha256": code_manifest(), "inputs": input_manifest(raw_dir, bank_aq_path),
        "generated_at_ict": datetime.now(_ICT).strftime("%Y-%m-%dT%H:%M:%S%z"),
    }
    atomic_write_bytes(out_dir / LATEST_NAME, csv_b)
    atomic_write_bytes(out_dir / (LATEST_NAME[:-4] + ".meta.json"),
                       json.dumps(meta, indent=1, ensure_ascii=False, default=str).encode())
    print(json.dumps({k: meta[k] for k in ("p2_asof", "p2_refresh_reason", "itf_asof", "itf_l2_guard_date",
                                          "itf_l2_stale_sessions", "itf_l2_stale", "raw_stale", "asof_lag_sessions",
                                          "rows", "csv_sha256")}, ensure_ascii=False))
    rc = 0
    if info["calendar_gaps"]:
        print(f"⚠️ CALENDAR_GAP: phiên theo lịch không có trong bq_cache/ticker: {info['calendar_gaps']}", file=sys.stderr)
    if asof_lag_warn:
        print(f"⚠️ ASOF_LAG: ticker_1m max {ainfo['ticker_1m_max']} chậm {ainfo['asof_lag_sessions']} phiên so với "
              f"ticker max {ainfo['ticker_max']} — asof giữ = {asof.date()} (fail-closed)", file=sys.stderr)
        rc = EXIT_ASOF_LAG
    if raw["raw_stale"]:
        print(f"❌ RAW_STALE: insider_stale={raw['insider_stale']} ca_stale={raw['ca_stale']} lag={raw['lag_sessions']} "
              f"— đã che cờ tương ứng", file=sys.stderr)
        rc = EXIT_RAW_STALE
    return rc


def _parquet_bytes(d: pd.DataFrame) -> bytes:
    import io
    buf = io.BytesIO()
    d.to_parquet(buf, index=False)
    return buf.getvalue()


def run_lock_cohort(args, asof: pd.Timestamp, raw_dir: Path, bank_aq_path: str, raw: dict) -> int:
    cid = args.lock_cohort
    if not args.cohort_dir:
        raise SystemExit("--lock-cohort cần --cohort-dir tường minh (dry-run: thư mục tạm)")
    cdir = Path(args.cohort_dir)
    guard_out_path(cdir)
    if asof.strftime("%Y-%m") != cid:
        raise SystemExit(f"asof {asof.date()} không thuộc tháng cohort {cid}")
    if raw["raw_stale"]:
        raise SystemExit(f"❌ RAW_STALE — không khoá cohort immutable trên raw cũ: {raw['lag_sessions']}")
    prereg = json.loads(Path(args.prereg_lock).read_text())["sha256"]
    d, info = build_frame(asof, raw_dir, bank_aq_path, raw)
    assert_no_strategy_tokens(d)
    cdir.mkdir(parents=True, exist_ok=True)
    coh = cdir / f"cohort_{cid}.parquet"
    base_f = cdir / f"cohort_{cid}_baselines.parquet"
    ledger = cdir / "cohort_ledger.jsonl"
    entries = [json.loads(x) for x in ledger.read_text().splitlines()] if ledger.exists() else []
    if any(e["cohort_id"] == cid for e in entries) or coh.exists():
        raise SystemExit(f"cohort {cid} đã khoá — immutable, không ghi đè")
    cols = ["ticker", "asof", "route", "rating", "core_score", "in_universe", "potential_score",
            "p2_rank_pct_route_ig", "p2_quartile_route_ig", "ITF_ARCHETYPE", "insider_sell_warning", "risk_flags_summary"]
    atomic_write_bytes(coh, _parquet_bytes(d[cols]))
    # baselines PIT: roe / ROE3Y / roe_trim_min5y / known tại asof (từ khối fin PIT đã dùng để chấm)
    b = d[["ticker", "core_score", "potential_score"]].merge(info["_baselines"], on="ticker", how="left")
    atomic_write_bytes(base_f, _parquet_bytes(b))
    n_iu = int(_truthy(d["in_universe"]).sum())
    ig = _truthy(d["in_universe"]) & (d["rating"] <= 3) & (d["route"] != "BANK") & d["potential_score"].notna()
    recs = [
        {"cohort_id": cid, "asof": asof.strftime("%Y-%m-%d"), "file": coh.name, "sha256": sha256_file(coh),
         "prereg_sha256": prereg, "n_rows": int(len(d)), "n_in_universe": n_iu, "n_ig_nonbank": int(ig.sum()),
         "score_due": [f"{asof.year + k}-{asof.month:02d}" for k in (1, 2, 3)],
         "rule": "chấm P1–P4 + giá theo PREREG_RATING_V22 §2–§3 tại mỗi mốc", "producer": VERSION},
        {"cohort_id": f"{cid}-baselines", "file": base_f.name, "sha256": sha256_file(base_f),
         "prereg_sha256": prereg, "cols": ["core_score", "roe", "ROE3Y", "roe_trim_min5y"],
         "rule": "chấm so sánh V2_C3 vs các mốc trên {P2, P4b, NP_CAGR_Floored, Crash30_36, fwd36_h50, P1, P3}",
         "producer": VERSION},
    ]
    with ledger.open("a") as f:
        for r in recs:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(json.dumps(recs, ensure_ascii=False))
    return 0


# ---------------------------------------------------------------------------------------------------------------
# API consumer Pha 1B. TTL là hằng số PHÍA CONSUMER (không đọc từ meta producer ghi).
# FINAL_PLAN 1A dòng "Đường đọc duy nhất": mọi consumer 1B CHỈ đọc qua read_latest() / itf_archetype_display().
READ_P2_TTL_DAYS = 35
READ_ITF_TTL_DAYS = 5
# Trục ITF phụ thuộc L2 (foreign/prop flow). Tập ĐO bằng thực nghiệm (selfcheck full: cắt L2 ⇒ cột đổi) ⊆ tập này:
# ITF_FLOW_TYPE/ITF_HERD_MANIP phân tầng theo itf_l2_avail, itf_flow_type_l2prop, ITF_Behavioral_L1L2 (dùng 2 trục kia).
# PERSIST/MACRO/LIQ chỉ dùng giá (L1) nhưng vẫn che theo danh sách arch-review R2 — che dư = fail-closed, consumer 1B không dùng.
L2_DEP_COLS = ("ITF_FLOW_TYPE", "ITF_HERD_MANIP", "itf_flow_type_l2prop", "ITF_Behavioral_L1L2")
L2_MASK_COLS = L2_DEP_COLS + ("ITF_PERSIST_vs_MR", "ITF_MACRO_SYNC", "ITF_LIQ_FRICTION")
ITF_VALUE_COLS = ("ITF_FLOW_TYPE", "ITF_HERD_MANIP", "ITF_PERSIST_vs_MR", "ITF_MACRO_SYNC", "ITF_LIQ_FRICTION",
                  "ITF_FLOW_TYPE_L1", "ITF_HERD_MANIP_L1", "itf_flow_type_l2prop", "ITF_CleanRisk_L1", "ITF_Behavioral_L1L2")
INSIDER_VALUE_COLS = ("ins_buy_osh_90d", "ins_sell_osh_90d", "ins_net_osh_90d", "ins_nbuy_90d", "ins_nsell_90d",
                      "ins_activity_flag", "INSIDER_REVERSAL_FLAG", "insider_bear_watch_flag")
# ALLOWLIST cột trả consumer (thứ tự cố định). Cột KHÔNG có ở đây (ITF_ARCHETYPE thô, itf_l2_avail, deprecated…) không bao giờ ra.
CONSUMER_COLS = (
    "ticker", "asof", "time", "route", "rating", "core_score", "in_universe", "potential_score", "engine_label",
    "p2_rank_pct_route_ig", "p2_quartile_route_ig", "p2_half_route_ig", "p2_quartile_nonbank_ig", "route_diag_warn",
    "Dilution_3Y", "dil_unknown_flag", "forensic_excl_pit", "RE_LIQ_GATE_FAIL", "bank_aq_stale",
    "CAPITAL_RAISE_PENDING", "capital_raise_pending_detail", "Close",
) + ITF_VALUE_COLS + ("itf_archetype_display", "itf_badge_status", "itf_l2_stale", "itf_l2_stale_sessions",
                      "itf_l2_guard_date") + INSIDER_VALUE_COLS + ("insider_sell_warning", "risk_flags_summary", "p2_asof")
_READ_REQUIRED = CONSUMER_COLS  # thiếu BẤT KỲ cột allowlist ⇒ None (lệch schema = fail-closed)


def _parse_day(v) -> pd.Timestamp | None:
    """'YYYY-MM-DD' hợp lệ ⇒ Timestamp (00:00, naive); rỗng/None/NaT/sai định dạng ⇒ None."""
    if v is None or not isinstance(v, str) or len(v) < 10:
        return None
    try:
        t = pd.Timestamp(v[:10])
    except (ValueError, TypeError):
        return None
    return None if pd.isna(t) else t.normalize()


def _strip_flags(s: pd.Series, drop: tuple[str, ...], add: str | None = None) -> pd.Series:
    def f(x):
        toks = [t for t in str(x).split(";") if t and t != "nan" and t not in drop] if pd.notna(x) else []
        if add and add not in toks:
            toks.append(add)
        return ";".join(toks)
    return s.map(f)


def read_latest(out_dir: str = os.path.join(WC_REAL, "data"), now: datetime | None = None) -> pd.DataFrame | None:
    """Helper cho consumer Pha 1B: trả ĐÚNG CONSUMER_COLS (allowlist) khi meta hợp lệ & còn TTL P2; ngược lại None (no-op).
    Che (NaN): L2 stale ⇒ L2_MASK_COLS + itf_archetype_display; quá TTL ITF ⇒ mọi ITF_*/ins_* + display + insider;
    raw insider stale ⇒ ins_*/INSIDER_REVERSAL_FLAG/insider_bear_watch_flag. KHÔNG BAO GIỜ ném exception."""
    try:
        return _read_latest_impl(out_dir, now)
    except Exception as e:  # noqa: BLE001 — hợp đồng: consumer chỉ nhận DataFrame hoặc None
        print(f"read_latest: {type(e).__name__}: {e} ⇒ None", file=sys.stderr)
        return None


def _read_latest_impl(out_dir: str, now: datetime | None) -> pd.DataFrame | None:
    import io
    now = now or datetime.now(_ICT)
    today = pd.Timestamp((now.astimezone(_ICT) if now.tzinfo else now).date())
    csv_p = Path(out_dir) / LATEST_NAME
    meta_p = Path(out_dir) / (LATEST_NAME[:-4] + ".meta.json")
    if not (csv_p.exists() and meta_p.exists()):
        return None
    meta = json.loads(meta_p.read_text())
    raw_b = csv_p.read_bytes()  # đọc MỘT lần: sha và parse trên cùng bytes (không kẽ hở giữa kiểm và đọc)
    if not isinstance(meta, dict) or hashlib.sha256(raw_b).hexdigest() != meta.get("csv_sha256"):
        return None
    p2a, itfa = _parse_day(meta.get("p2_asof")), _parse_day(meta.get("itf_asof"))
    if p2a is None or itfa is None or p2a > today or itfa > today or p2a > itfa:
        return None
    if (today - p2a).days > READ_P2_TTL_DAYS:
        return None
    d = pd.read_csv(io.BytesIO(raw_b), low_memory=False)
    if len(d) != meta.get("rows") or any(c not in d.columns for c in _READ_REQUIRED):
        return None
    itf_ttl = (today - itfa).days > READ_ITF_TTL_DAYS
    l2_stale = meta.get("itf_l2_stale") is not False or _truthy(d["itf_l2_stale"]).any()
    rg = meta.get("raw_guard") if isinstance(meta.get("raw_guard"), dict) else {}
    ins_stale = rg.get("insider_stale") is not False  # thiếu khoá ⇒ coi như stale (fail-closed)
    d = d[list(CONSUMER_COLS)].copy()
    mask: set[str] = set()
    if l2_stale:
        mask |= set(L2_MASK_COLS) | {"itf_archetype_display"}
        d["itf_badge_status"] = "HIDDEN_L2_STALE"
    if itf_ttl:
        mask |= set(ITF_VALUE_COLS) | set(INSIDER_VALUE_COLS) | {"itf_archetype_display"}
        d["itf_badge_status"] = "HIDDEN_ITF_TTL"
    if ins_stale:
        mask |= set(INSIDER_VALUE_COLS)
    for c in sorted(mask):
        d[c] = np.nan
    if itf_ttl or ins_stale:
        d["insider_sell_warning"] = False
        d["risk_flags_summary"] = _strip_flags(d["risk_flags_summary"], ("INSIDER_SELL_WARNING",),
                                               "ITF_TTL_STALE" if itf_ttl else "RAW_STALE_INSIDER")
    return d


def itf_archetype_display(ticker: str, latest: pd.DataFrame | None = None, **read_kw) -> str | None:
    """Nhãn ITF hiển thị cho 1 mã, hoặc None — CÙNG luật che của read_latest (dùng chính output của nó).
    latest=None ⇒ tự gọi read_latest(**read_kw). None khi: không có latest, không có mã, badge ≠ OK, hoặc nhãn trống."""
    d = read_latest(**read_kw) if latest is None else latest
    if d is None or "ticker" not in d.columns:
        return None
    r = d.loc[d["ticker"] == ticker]
    if r.empty or str(r["itf_badge_status"].iloc[0]) != "OK":
        return None
    v = r["itf_archetype_display"].iloc[0]
    return str(v) if pd.notna(v) and str(v) != "" else None


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--daily", action="store_true")
    ap.add_argument("--lock-cohort", default=None, metavar="YYYY-MM")
    ap.add_argument("--asof", default=None)
    ap.add_argument("--allow-backfill", action="store_true",
                    help="cho phép --asof < asof tự giải khi ghi vào thư mục prod mặc định (out/state)")
    ap.add_argument("--root", default=WC_REAL, help="gốc dữ liệu (fixture parity)")
    ap.add_argument("--raw-dir", default=os.path.join(WC_REAL, "data", "pillar2_live", "raw"))
    ap.add_argument("--out-dir", default=os.path.join(WC_REAL, "data"))
    ap.add_argument("--state-dir", default=os.path.join(WC_REAL, "data", "pillar2_live", "state"))
    ap.add_argument("--lock-file", default=None, help="mặc định <state-dir>/../pipeline.lock (chung với pull_raw)")
    ap.add_argument("--cohort-dir", default=None)
    ap.add_argument("--prereg-lock", default=os.path.join(
        WC_REAL, "mike", "agents", "Taylor", "research", "pillar2_rating_eval_20261203", "out", "prereg_rating_lock.json"))
    ap.add_argument("--p2-refresh", choices=["auto", "force", "skip"], default="auto")
    ap.add_argument("--bank-aq-source", choices=["fiinprox"], default="fiinprox",
                    help="bank_aq_quarterly_2026Q3.csv CHƯA mở: chờ Mike báo quant-skeptic CONFIRMED")
    ap.add_argument("--emit-frame", default=None, help="(parity) ghi frame đầy đủ tại asof ra file CSV, không cache")
    ap.add_argument("--check-new", action="store_true",
                    help="(run_daily.sh) in 1 dòng 'STATE asof last asof_lag itf_lag ticker_max ticker_1m_max', không ghi gì")
    ap.add_argument("--meta", default=None, help="meta latest cho --check-new (mặc định <out-dir>/pillar2_v22_shadow_latest.meta.json)")
    args = ap.parse_args(argv)
    set_root(args.root)
    if args.check_new:
        r = wrapper_check(args.meta or os.path.join(args.out_dir, LATEST_NAME[:-4] + ".meta.json"))
        print(" ".join(str(r[k]) for k in ("state", "asof", "last_itf_asof", "asof_lag_sessions", "itf_lag_sessions",
                                           "ticker_max", "ticker_1m_max")))
        return 0
    raw_dir = Path(args.raw_dir)
    bank_aq_path = BANK_AQ_DEFAULT
    ainfo = resolve_asof_info(args.asof)
    asof = ainfo["asof"]
    prod_dirs = {str(Path(ap.get_default("out_dir")).resolve()), str(Path(ap.get_default("state_dir")).resolve())}
    writes_prod = args.daily and (str(Path(args.out_dir).resolve()) in prod_dirs
                                  or str(Path(args.state_dir).resolve()) in prod_dirs)
    if writes_prod and asof != ainfo["auto_asof"] and not args.allow_backfill:
        raise SystemExit(f"TỪ CHỐI: --asof {asof.date()} ≠ asof tự giải {ainfo['auto_asof'].date()} khi ghi thư mục prod "
                         f"mặc định (ghi đè lùi latest/cache). Dùng --out-dir/--state-dir tạm hoặc --allow-backfill.")
    if args.emit_frame:
        raw = raw_guard(raw_dir, asof)
        guard_out_path(Path(args.emit_frame).parent)
        d, info = build_frame(asof, raw_dir, bank_aq_path, raw)
        assert_no_strategy_tokens(d)
        atomic_write_bytes(Path(args.emit_frame), frame_csv_bytes(d))
        print(json.dumps({"asof": asof.strftime("%Y-%m-%d"), "rows": len(d),
                          **{k: v for k, v in ainfo.items() if not k.startswith("_")},
                          **{k: v for k, v in info.items() if not k.startswith("_")}}, ensure_ascii=False, default=str))
        return 0
    if args.lock_cohort:
        with rm.pipeline_lock(_lock_path(args)):  # raw_guard TRONG khoá: pull_raw không thể thay raw giữa kiểm và tính
            return run_lock_cohort(args, asof, raw_dir, bank_aq_path, raw_guard(raw_dir, asof))
    if args.daily:
        with rm.pipeline_lock(_lock_path(args)):
            return run_daily(args, ainfo, raw_dir, bank_aq_path, raw_guard(raw_dir, asof))
    ap.error("chọn --daily, --lock-cohort YYYY-MM hoặc --emit-frame PATH")
    return 2


if __name__ == "__main__":
    sys.exit(main())
