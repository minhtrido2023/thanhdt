#!/usr/bin/env python3
"""dri_buy_gate_watch.py — Cảnh báo Telegram CHỈ-ĐỌC theo chiến lược MUA DRI (P3).

Thay thế cổng G0–G7 cũ (báo lặp mỗi ngày ở ≤13.100): chỉ giám sát ĐIỀU KIỆN MUA cho
phase tích luỹ mới (vị thế 0 cp sau 03/11) theo framework `PLAYBOOK_DRI_P3.md`:
  - Kịch bản A (Chu kỳ + Cạn cung): TSR20 ≥ max(MA100, 240¢) + Dry-5d (hoặc Spread 60d Q1)
    + giá LO ≤ 13.000 + DT5G ≠ 5 + sạch FOMO/Bad-day.
  - Kịch bản B (Chiết khấu sâu r4): giá ≤ 10.500 (tâm r4; biên ≥15% ≤ 8.800; sàn ≤ 7.900)
    + TSR20 ngừng rơi 20d (> -5% & > min60) + Dry-5d/Spread 60d + DT5G ≠ 5.

Chống spam: IM LẶNG hoàn toàn khi QUIET; chỉ gửi Telegram khi chuyển trạng thái
QUIET -> NEAR/SIGNAL, nâng cấp NEAR -> SIGNAL, đổi kịch bản A/B, chạm vùng r4 sâu hơn,
giá cải thiện ≥ 3% ở ngày sau, hoặc nhắc lại tối đa 1 lần / 5 ngày lịch (SIGNAL) / 7 ngày
lịch (NEAR). KHÔNG phát tín hiệu bán; KHÔNG đặt/huỷ/sửa lệnh; DNSE chỉ qua ReadOnlyDNSE.

Dùng:
  dri_buy_gate_watch.py run [--force] [--dry] [--price N] [--tsr20 N]
  dri_buy_gate_watch.py status [--price N] [--tsr20 N]
"""
import argparse
import datetime as dt
import fcntl
import json
import os
import subprocess
import sys
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
WC = "/home/trido/thanhdt/WorkingClaude"
MIKE = os.path.join(WC, "mike")
if WC not in sys.path:
    sys.path.insert(0, WC)
if HERE not in sys.path:
    sys.path.insert(0, HERE)

_ICT = ZoneInfo("Asia/Ho_Chi_Minh")
TICKER = "DRI"
PHASE = "BUY"

BQ_TICKER_DIR = os.path.join(WC, "data", "bq_cache", "ticker")
DT5G_CSV = os.path.join(WC, "data", "vnindex_5state_dt5g_live.csv")
STATE = os.path.join(WC, "data", "dri_buy_gate_watch_state.json")
TSR_CACHE = os.path.join(WC, "data", "dri_buy_gate_tsr20_cache.json")
LOCK_FILE = os.path.join(WC, "data", "dri_buy_gate_watch.lock")
NOTIFY_TG = os.path.join(MIKE, "bin", "notify_telegram.sh")

SCAN_START, SCAN_END = dt.time(9, 15), dt.time(14, 45)
REQUIRED_PARQUET_COLS = [
    "time", "ticker", "Open", "High", "Low", "Close", "Price",
    "Volume", "Volume_3M_P50", "VAP3M", "PB", "EVEB",
]

# Ngưỡng tín hiệu MUA (PLAYBOOK_DRI_P3.md & p2_backtest.py)
TSR_G3_MIN = 240.0            # USc/kg — cổng G3 (giữ đệm ≥6c trên ngưỡng 234c)
TSR_NEAR_ABS = 236.0          # gần cổng G3
TSR_NEAR_MA100_MULT = 0.985   # trong vòng 1.5% dưới MA100
LO_CAP_A = 13_000.0           # trần LO thăm dò Kịch bản A
LO_NEAR_A = 13_300.0          # vùng tiệm cận trần Kịch bản A
R4_BASE_HI = 10_500.0         # vùng cơ sở r4 tái canh
R4_NEAR_HI = 10_900.0         # tiệm cận r4
R4_BASE_LO = 9_100.0
R4_MOS15 = 8_800.0            # biên an toàn ≥15% @ mid 2.075
R4_FLOOR = 7_900.0            # sàn cứng mọi kịch bản tái canh r4

DD120_MAX = -0.15
DRY_VOL_MULT = 0.75
DRY_VOL_MIN_DAYS = 3
STAB_LOW10_MULT = 1.01
STAB_NEAR_TOL = 0.02          # 2.0% (~2 bước giá UPCoM) dưới ngưỡng ổn định
SP60_NEAR_TOL = 0.02          # trong vòng 2pp của P20 Spread 60d
TSR_RET20_STAB = -0.05
TSR_RET20_NEAR = -0.07
BAD_DAY_PCT = -0.05
BAD_DAY_VOLX = 2.0
FOMO_DAY_PCT = 0.05
FOMO_MA50_DIST = 0.10
FRESH_MAX_AGE_DAYS = 5

# Chống spam & sức khoẻ
SIGNAL_REMIND_CAL_DAYS = 5    # ~3 phiên giao dịch
NEAR_REMIND_CAL_DAYS = 7      # ~5 phiên giao dịch
PRICE_DROP_REFIRE_PCT = 0.03  # rẻ hơn ≥3% ở ngày mới ⇒ báo lại
CONSEC_ERR_ALERT = 3
EXPIRY = dt.date(2027, 4, 28)

_ZONE_DEPTH = {
    "B_NEAR_10900": 1,
    "B_R4_10500": 2,
    "B_R4_9100": 3,
    "B_MOS15_8800": 4,
    "B_FLOOR_7900": 5,
}
_TIER_RANK = {"QUIET": 0, "NEAR": 1, "SIGNAL": 2}


# ------------------------------------------------------------------ I/O tiện ích
def _to_dt_ns(s):
    return pd.to_datetime(s).dt.normalize().astype("datetime64[ns]")


def _atomic_json(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = f"{path}.tmp.{os.getpid()}"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=1)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, path)


def _read_json(path, default):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return default


def _fmt_vn_int(val):
    if val is None or not np.isfinite(val):
        return "?"
    return f"{round(float(val)):,}".replace(",", ".")


def _fmt_vn_float(val, nd=1):
    if val is None or not np.isfinite(val):
        return "?"
    return f"{float(val):.{nd}f}".replace(".", ",")


def _prev_weekday(today):
    d = today - dt.timedelta(days=1)
    while d.weekday() >= 5:
        d -= dt.timedelta(days=1)
    return d


def _is_market_holiday(d):
    try:
        from trading_bot.vn_market import is_holiday
        return bool(is_holiday(d))
    except Exception:  # noqa: BLE001
        return (d.month, d.day) in {(1, 1), (4, 30), (5, 1), (9, 2)}


# ------------------------------------------------------------------ nạp dữ liệu CHỈ-ĐỌC
def load_dri_history(today, live_ohlc_bars=None, bq_dir=BQ_TICKER_DIR):
    """Nạp lịch sử DRI từ bq_cache parquet (2017..năm nay) + bar 1D DNSE hoàn tất < today."""
    chunks = []
    for yr in range(2017, today.year + 1):
        p = os.path.join(bq_dir, f"{yr}.parquet")
        if not os.path.exists(p):
            continue
        sub = pd.read_parquet(p, columns=REQUIRED_PARQUET_COLS, filters=[("ticker", "==", TICKER)])
        if len(sub):
            chunks.append(sub)
    if not chunks:
        raise RuntimeError(f"Không tìm thấy dữ liệu {TICKER} trong {bq_dir}")

    df = pd.concat(chunks, ignore_index=True)
    df["date"] = pd.to_datetime(df["time"]).dt.date
    df = df[df["date"] < today].sort_values("date").drop_duplicates("date", keep="last").reset_index(drop=True)
    df["carried_val"] = False

    if live_ohlc_bars:
        max_pq = df["date"].max() if len(df) else dt.date(1900, 1, 1)
        extra = []
        last_row = df.iloc[-1] if len(df) else None
        prev_c = float(last_row["Close"]) if last_row is not None else np.nan
        last_vmed = float(last_row["Volume_3M_P50"]) if (last_row is not None and pd.notna(last_row["Volume_3M_P50"])) else np.nan
        last_vap = float(last_row["VAP3M"]) if (last_row is not None and pd.notna(last_row["VAP3M"])) else np.nan
        last_pb = float(last_row["PB"]) if (last_row is not None and pd.notna(last_row["PB"])) else np.nan
        last_ev = float(last_row["EVEB"]) if (last_row is not None and pd.notna(last_row["EVEB"])) else np.nan

        for bar in sorted(live_ohlc_bars, key=lambda x: x[0]):
            bd, bo, bh, bl, bc, bv = bar
            if bd >= today or bd <= max_pq or bc <= 0 or bv <= 0:
                continue
            scale = (bc / prev_c) if (np.isfinite(prev_c) and prev_c > 0) else 1.0
            extra.append({
                "time": pd.Timestamp(bd),
                "ticker": TICKER,
                "Open": float(bo),
                "High": float(bh),
                "Low": float(bl),
                "Close": float(bc),
                "Price": float(bc),
                "Volume": float(bv),
                "Volume_3M_P50": last_vmed,
                "VAP3M": last_vap,
                "PB": last_pb * scale if np.isfinite(last_pb) else np.nan,
                "EVEB": last_ev * scale if np.isfinite(last_ev) else np.nan,
                "date": bd,
                "carried_val": True,
            })
            prev_c = float(bc)
            if np.isfinite(last_pb):
                last_pb = last_pb * scale
            if np.isfinite(last_ev):
                last_ev = last_ev * scale
        if extra:
            df = pd.concat([df, pd.DataFrame(extra)], ignore_index=True)
            df = df.sort_values("date").drop_duplicates("date", keep="last").reset_index(drop=True)

    df["time"] = _to_dt_ns(df["date"])
    if len(df) < 130:
        raise RuntimeError(f"Lịch sử {TICKER} quá ngắn ({len(df)} < 130 phiên)")
    return df


def query_bq_tsr20():
    """Đọc chuỗi TSR20 daily từ BQ tav2_bq.commodity_prices (chỉ khi cache cũ)."""
    sql = (
        "SELECT CAST(observation_date AS STRING) AS d, CAST(value AS FLOAT64) AS v "
        "FROM tav2_bq.commodity_prices "
        "WHERE metric_key='rubber' AND source='trading_economics' AND cadence='daily' "
        "AND observation_date >= '2017-01-01' AND value IS NOT NULL "
        "ORDER BY observation_date ASC"
    )
    cmd = (
        f". {WC}/wc_env.sh >/dev/null 2>&1 && "
        f"bq query --use_legacy_sql=false --format=json --max_rows=5000 "
        f"--project_id=lithe-record-440915-m9 \"$Q\""
    )
    out = subprocess.run(
        ["bash", "-c", cmd],
        capture_output=True,
        text=True,
        timeout=35,
        env={**os.environ, "Q": sql},
    )
    if out.returncode != 0:
        raise RuntimeError(f"bq rc={out.returncode}: {(out.stderr or out.stdout).strip()[-250:]}")
    raw = json.loads(out.stdout)
    rows = [[str(r["d"]), float(r["v"])] for r in raw if r.get("d") and r.get("v") is not None]
    if len(rows) < 200:
        raise RuntimeError(f"BQ TSR20 trả về quá ít dòng ({len(rows)})")
    return rows


def load_tsr20_series(today, now, force_refresh=False, cache_path=TSR_CACHE):
    """Đọc TSR20 daily qua cache local + tự làm mới BQ tối đa 1 lần/60p khi thiếu phiên T-1."""
    cache = _read_json(cache_path, {})
    rows = cache.get("rows") or []
    max_obs = cache.get("max_obs_date") or ""
    fetched_at = cache.get("fetched_at") or ""
    prev_wd = _prev_weekday(today).isoformat()

    cache_recent = False
    if fetched_at:
        try:
            fa_dt = dt.datetime.fromisoformat(fetched_at)
            if fa_dt.tzinfo is None:
                fa_dt = fa_dt.replace(tzinfo=_ICT)
            cache_recent = (now - fa_dt).total_seconds() < 3600
        except ValueError:
            cache_recent = False

    need_bq = force_refresh or len(rows) < 200 or (max_obs < prev_wd and not cache_recent)
    if not need_bq:
        return rows, "cache"

    try:
        fresh = query_bq_tsr20()
        payload = {
            "fetched_date": today.isoformat(),
            "fetched_at": now.isoformat(timespec="seconds"),
            "max_obs_date": fresh[-1][0],
            "rows": fresh,
        }
        _atomic_json(cache_path, payload)
        return fresh, "bq"
    except Exception as e:  # noqa: BLE001
        if rows:
            return rows, f"cache_fallback:{type(e).__name__}:{e}"
        raise


def load_dt5g_latest(today, csv_path=DT5G_CSV):
    """Đọc trạng thái DT5G canonical từ data/vnindex_5state_dt5g_live.csv."""
    try:
        dtf = pd.read_csv(csv_path)
        dtf["d"] = pd.to_datetime(dtf["time"]).dt.date
        dtf = dtf[dtf["d"] <= today].sort_values("d")
        if not len(dtf):
            return None, None
        last = dtf.iloc[-1]
        return int(last["state"]), last["d"]
    except Exception:  # noqa: BLE001
        return None, None


def read_live_dnse(now):
    """Đọc giá khớp hiện tại & các bar 1D gần đây qua ReadOnlyDNSE."""
    from intraday_price_watch import LiveMarket
    m = LiveMarket()
    q = m.quote(TICKER)
    if q.get("error"):
        raise RuntimeError(q["error"])
    last_px = q.get("last")
    ref_px = q.get("ref")

    a = int((now - dt.timedelta(days=45)).timestamp())
    b = int((now + dt.timedelta(days=1)).timestamp())
    r = m.ro.ohlc(TICKER, resolution="1D", **{"from": a, "to": b})
    bars = []
    ts_list = r.get("t", []) or []
    for i, t in enumerate(ts_list):
        d = dt.datetime.fromtimestamp(t, _ICT).date()
        bars.append((
            d,
            float(r["o"][i]) * 1000.0,
            float(r["h"][i]) * 1000.0,
            float(r["l"][i]) * 1000.0,
            float(r["c"][i]) * 1000.0,
            float(r["v"][i]),
        ))
    return float(last_px) if last_px is not None else None, float(ref_px) if ref_px is not None else None, bars


# ------------------------------------------------------------------ lõi tính toán thuần (selfcheck)
def compute_features(dri_df, tsr_rows, live_price, dt5g_state, dt5g_date, today, tsr_override=None):
    """Tính toàn bộ feature nhân quả chuẩn P2/P3 cho DRI. Hoàn toàn thuần (không I/O)."""
    df = dri_df.sort_values("date").drop_duplicates("date", keep="last").reset_index(drop=True).copy()
    if "time" not in df.columns:
        df["time"] = _to_dt_ns(df["date"])
    else:
        df["time"] = _to_dt_ns(df["time"])

    close = df["Close"].astype(float)
    high = df["High"].astype(float)
    low = df["Low"].astype(float)
    price = df["Price"].astype(float)
    vol = df["Volume"].astype(float)
    prev_c = close.shift(1)

    ret1d = close / prev_c - 1.0
    ret3d = close / close.shift(3) - 1.0
    ret60d = close / close.shift(60) - 1.0

    ma20 = close.rolling(20).mean()
    ma50 = close.rolling(50).mean()
    ma200 = close.rolling(200).mean()
    hi120 = close.rolling(120).max()
    dd120 = close / hi120 - 1.0
    lo10 = close.rolling(10).min()
    dist_ma50 = close / ma50 - 1.0

    tr = np.maximum(high - low, np.maximum((high - prev_c).abs(), (low - prev_c).abs()))
    atr20 = tr.rolling(20).mean()
    atr20_pct = atr20 / close * 100.0
    hl_pct = (high - low) / close * 100.0
    hl5 = hl_pct.rolling(5).mean()
    hl20 = hl_pct.rolling(20).mean()

    adv20_vnd = (price * vol).rolling(20, min_periods=5).median()
    vol_med = df["Volume_3M_P50"].astype(float).fillna(vol.rolling(63, min_periods=20).median())
    dry5_sum_ok = vol.rolling(5).sum() <= DRY_VOL_MULT * 5.0 * vol_med
    dry5_cnt = (vol < DRY_VOL_MULT * vol_med).rolling(5).sum()

    pb = df["PB"].astype(float)
    ev = df["EVEB"].astype(float)
    pb_med_5y = pb.rolling(1250, min_periods=60).median()
    ev_med_5y = ev.rolling(1250, min_periods=60).median()
    val_ok_pit = bool(
        ((np.isfinite(ev.iloc[-1]) and ev.iloc[-1] > 0 and np.isfinite(ev_med_5y.iloc[-1]) and ev.iloc[-1] <= ev_med_5y.iloc[-1]))
        or ((np.isfinite(pb.iloc[-1]) and pb.iloc[-1] > 0 and np.isfinite(pb_med_5y.iloc[-1]) and pb.iloc[-1] <= pb_med_5y.iloc[-1]))
    )

    # TSR20 causal alignment (drop NaNs before merge_asof; append/override today if newer)
    tsr_df = pd.DataFrame(tsr_rows, columns=["date_s", "tsr20"]).dropna().copy()
    tsr_df["obs_date"] = pd.to_datetime(tsr_df["date_s"]).dt.date
    tsr_df["tsr20"] = tsr_df["tsr20"].astype(float)
    tsr_df = tsr_df.sort_values("obs_date").drop_duplicates("obs_date", keep="last").reset_index(drop=True)
    if tsr_override is not None:
        if len(tsr_df) and tsr_df["obs_date"].iloc[-1] == today:
            tsr_df.loc[tsr_df.index[-1], "tsr20"] = float(tsr_override)
        else:
            tsr_df = tsr_df[tsr_df["obs_date"] < today]
            tsr_df = pd.concat(
                [tsr_df, pd.DataFrame([{"date_s": today.isoformat(), "tsr20": float(tsr_override), "obs_date": today}])],
                ignore_index=True,
            )
    tsr_df["time"] = _to_dt_ns(tsr_df["obs_date"])

    tsr_date = tsr_df["obs_date"].iloc[-1] if len(tsr_df) else None
    tsr_raw_last = float(tsr_df["tsr20"].iloc[-1]) if len(tsr_df) else np.nan

    merged = pd.merge_asof(
        df[["time"]].sort_values("time"),
        tsr_df[["time", "tsr20"]].sort_values("time"),
        on="time",
        direction="backward",
    )
    tsr_aligned = merged["tsr20"].astype(float)
    last_bar_d = df["date"].iloc[-1]

    # Nếu có điểm TSR20 mới hơn phiên DRI gần nhất (ví dụ ngày lễ VN hoặc --tsr20 override)
    if tsr_date is not None and tsr_date > last_bar_d:
        tsr_series_eval = pd.concat([tsr_aligned, pd.Series([tsr_raw_last])], ignore_index=True)
    else:
        tsr_series_eval = tsr_aligned

    tsr_last = float(tsr_series_eval.iloc[-1])
    tsr_ma100 = float(tsr_series_eval.rolling(100, min_periods=50).mean().iloc[-1])
    tsr_min60 = float(tsr_series_eval.rolling(60, min_periods=30).min().iloc[-1])
    tsr_ret20 = float(tsr_series_eval.iloc[-1] / tsr_series_eval.iloc[-21] - 1.0) if len(tsr_series_eval) >= 21 else np.nan

    # Spread 60d + expanding P20 trên lịch DRI
    tsr_r1 = tsr_aligned.pct_change().to_numpy(dtype=float)
    tsr_r60 = (tsr_aligned / tsr_aligned.shift(60) - 1.0).to_numpy(dtype=float)
    r_stk = ret1d.to_numpy(dtype=float)
    r60_stk = ret60d.to_numpy(dtype=float)
    T = len(df)
    beta_arr = np.full(T, np.nan, dtype=float)
    for ii in range(251, T):
        xs = r_stk[ii - 250:ii]
        xd = tsr_r1[ii - 250:ii]
        msk = np.isfinite(xs) & np.isfinite(xd) & (np.abs(xs) <= 0.25)
        if msk.sum() >= 120:
            vx = np.var(xd[msk], ddof=1)
            if vx > 1e-12:
                beta_arr[ii] = np.clip(np.cov(xs[msk], xd[msk])[0, 1] / vx, 0.0, 3.0)
    sp_ser = pd.Series(r60_stk - beta_arr * tsr_r60)
    sp_p20_ser = sp_ser.expanding(min_periods=60).quantile(0.20)
    spread_60d = float(sp_ser.iloc[-1]) if np.isfinite(sp_ser.iloc[-1]) else None
    spread_60d_p20 = float(sp_p20_ser.iloc[-1]) if np.isfinite(sp_p20_ser.iloc[-1]) else None
    beta_250d = float(beta_arr[-1]) if np.isfinite(beta_arr[-1]) else None

    close_t1 = float(close.iloc[-1])
    p_ref = float(live_price) if live_price is not None else close_t1
    intraday_ret = (float(live_price) / close_t1 - 1.0) if (live_price is not None and close_t1 > 0) else 0.0

    # Ngưỡng ổn định giá: phân biệt phiên đã đóng T-1 vs dự phóng phiên đang chạy T
    low_10d_closed = float(lo10.iloc[-1])
    close_t3_closed = float(close.iloc[-4]) if len(close) >= 4 else close_t1
    low_10d_for_live = float(min(close.iloc[-9:].min(), p_ref)) if len(close) >= 9 else min(low_10d_closed, p_ref)
    close_t3_for_live = float(close.iloc[-3]) if len(close) >= 3 else close_t1

    hi120_closed = float(hi120.iloc[-1])
    hi120_live = float(max(close.iloc[-119:].max(), p_ref)) if len(close) >= 119 else max(hi120_closed, p_ref)
    dd120_closed = float(dd120.iloc[-1])
    dd120_live = float(p_ref / hi120_live - 1.0) if hi120_live > 0 else dd120_closed

    # Chặn FOMO & phiên tin xấu (-5% & vol >= 2x TB20 trong 2 phiên đóng gần nhất hoặc đang -5% trong phiên)
    r1_t1 = float(ret1d.iloc[-1]) if np.isfinite(ret1d.iloc[-1]) else 0.0
    dma50_t1 = float(dist_ma50.iloc[-1]) if np.isfinite(dist_ma50.iloc[-1]) else 0.0
    fomo_block = (intraday_ret >= FOMO_DAY_PCT) or (abs(r1_t1) >= FOMO_DAY_PCT and dma50_t1 >= FOMO_MA50_DIST)

    bad_day_wait = intraday_ret <= BAD_DAY_PCT
    bad_day_note = f"trong phiên {intraday_ret*100:+.1f}% ≤ -5%" if bad_day_wait else None
    for idx in (-2, -1):
        if len(df) + idx - 20 < 0:
            continue
        pos_i = len(df) + idx
        r_i = float(ret1d.iloc[pos_i])
        v_i = float(vol.iloc[pos_i])
        v_avg20 = float(vol.iloc[pos_i - 20:pos_i].mean())
        if np.isfinite(r_i) and v_avg20 > 0 and r_i <= BAD_DAY_PCT and (v_i / v_avg20) >= BAD_DAY_VOLX:
            bad_day_wait = True
            bad_day_note = f"phiên {df['date'].iloc[pos_i]:%d/%m} ({r_i*100:+.1f}%, {v_i/v_avg20:.1f}×TB20)"

    atr_val = float(atr20.iloc[-1])
    atr_pct_val = float(atr20_pct.iloc[-1])
    size_mult = float(np.clip(3.0 / atr_pct_val, 0.25, 1.00)) if atr_pct_val > 0 else 1.0
    adv20_val = float(adv20_vnd.iloc[-1])
    daily_cap_vnd = 0.10 * adv20_val

    return {
        "today": today.isoformat(),
        "last_bar_date": last_bar_d.isoformat(),
        "dri_fresh": (today - last_bar_d).days <= FRESH_MAX_AGE_DAYS,
        "carried_val": bool(df["carried_val"].iloc[-1]),
        "live_price": float(live_price) if live_price is not None else None,
        "close_t1": close_t1,
        "p_ref": p_ref,
        "intraday_ret": intraday_ret,
        "ret_1d_t1": r1_t1,
        "ret_3d_closed": float(ret3d.iloc[-1]),
        "ma20": float(ma20.iloc[-1]),
        "ma50": float(ma50.iloc[-1]),
        "ma200": float(ma200.iloc[-1]),
        "vap3m": float(df["VAP3M"].iloc[-1]) if pd.notna(df["VAP3M"].iloc[-1]) else None,
        "dd120_closed": dd120_closed,
        "dd120_live": dd120_live,
        "low_10d_closed": low_10d_closed,
        "close_t3_closed": close_t3_closed,
        "low_10d_for_live": low_10d_for_live,
        "close_t3_for_live": close_t3_for_live,
        "vol_5d_list": [int(round(x)) for x in vol.iloc[-5:].tolist()],
        "vol_3m_p50": float(vol_med.iloc[-1]),
        "dry5_vol_cnt": int(dry5_cnt.iloc[-1]),
        "vol_dry": bool(dry5_sum_ok.iloc[-1] or dry5_cnt.iloc[-1] >= DRY_VOL_MIN_DAYS),
        "hl_5d": float(hl5.iloc[-1]),
        "hl_20d": float(hl20.iloc[-1]),
        "range_ok": bool(hl5.iloc[-1] < hl20.iloc[-1]),
        "atr20": atr_val,
        "atr20_pct": atr_pct_val,
        "size_mult": size_mult,
        "adv20_vnd": adv20_val,
        "daily_cap_vnd": daily_cap_vnd,
        "pb": float(pb.iloc[-1]) if np.isfinite(pb.iloc[-1]) else None,
        "pb_med_5y": float(pb_med_5y.iloc[-1]) if np.isfinite(pb_med_5y.iloc[-1]) else None,
        "eveb": float(ev.iloc[-1]) if np.isfinite(ev.iloc[-1]) else None,
        "eveb_med_5y": float(ev_med_5y.iloc[-1]) if np.isfinite(ev_med_5y.iloc[-1]) else None,
        "val_ok_pit": val_ok_pit,
        "tsr_last": tsr_last if np.isfinite(tsr_last) else None,
        "tsr_date": tsr_date.isoformat() if tsr_date is not None else None,
        "tsr_fresh": (tsr_date is not None and (today - tsr_date).days <= FRESH_MAX_AGE_DAYS),
        "tsr_ma100": tsr_ma100 if np.isfinite(tsr_ma100) else None,
        "tsr_min60": tsr_min60 if np.isfinite(tsr_min60) else None,
        "tsr_ret20": tsr_ret20 if np.isfinite(tsr_ret20) else None,
        "spread_60d": spread_60d,
        "spread_60d_p20": spread_60d_p20,
        "beta_250d": beta_250d,
        "dt5g_state": dt5g_state,
        "dt5g_date": dt5g_date.isoformat() if dt5g_date is not None else None,
        "dt5g_fresh": (dt5g_state is not None and dt5g_date is not None and (today - dt5g_date).days <= FRESH_MAX_AGE_DAYS),
        "fomo_block": bool(fomo_block),
        "bad_day_wait": bool(bad_day_wait),
        "bad_day_note": bad_day_note,
    }


def evaluate_buy_signals(feat):
    """Đánh giá pure signal phase MUA cho cả Kịch bản A và Kịch bản B (QUIET | NEAR | SIGNAL)."""
    blockers = []
    if not feat["dri_fresh"] or not feat["tsr_fresh"] or not feat["dt5g_fresh"]:
        if not feat["dri_fresh"]:
            blockers.append(f"dữ liệu DRI cũ ({feat['last_bar_date']})")
        if not feat["tsr_fresh"]:
            blockers.append(f"TSR20 thiếu/cũ ({feat['tsr_date']})")
        if not feat["dt5g_fresh"]:
            blockers.append(f"DT5G thiếu/cũ ({feat['dt5g_date']})")
        return {
            "tier": "QUIET", "scenario": None, "sub_zone": None,
            "blockers": blockers, "gates_a": {}, "gates_b": {},
            "tech_status": "UNKNOWN", "dry5_pass": False, "sp60_pass": False,
            "stab_target_live": None, "stab_live_ok": False, "stab_close_ok": False,
        }

    if feat["dt5g_state"] == 5:
        blockers.append("dt5g_state=5 (thị trường chế độ xấu — tạm dừng mở mới)")
        return {
            "tier": "QUIET", "scenario": None, "sub_zone": None,
            "blockers": blockers, "gates_a": {}, "gates_b": {},
            "tech_status": "BLOCKED", "dry5_pass": False, "sp60_pass": False,
            "stab_target_live": None, "stab_live_ok": False, "stab_close_ok": False,
        }

    p_ref = feat["p_ref"]
    dd_ok = (feat["dd120_closed"] <= DD120_MAX) or (feat["dd120_live"] <= DD120_MAX)
    stab_target_closed = max(feat["low_10d_closed"] * STAB_LOW10_MULT, feat["close_t3_closed"])
    stab_target_live = max(feat["low_10d_for_live"] * STAB_LOW10_MULT, feat["close_t3_for_live"])
    stab_close_ok = (feat["close_t1"] >= feat["low_10d_closed"] * STAB_LOW10_MULT) and (feat["ret_3d_closed"] >= 0.0)
    stab_live_ok = (feat["live_price"] is not None) and (feat["live_price"] >= stab_target_live)
    stab_near = stab_live_ok or (p_ref >= stab_target_live * (1.0 - STAB_NEAR_TOL))

    dry5_pass = dd_ok and feat["vol_dry"] and feat["range_ok"] and stab_close_ok
    sp60_pass = (
        feat["spread_60d"] is not None
        and feat["spread_60d_p20"] is not None
        and feat["tsr_ret20"] is not None
        and feat["spread_60d"] <= feat["spread_60d_p20"]
        and feat["tsr_ret20"] > TSR_RET20_STAB
    )
    sp60_near = (
        feat["spread_60d"] is not None
        and feat["spread_60d_p20"] is not None
        and feat["tsr_ret20"] is not None
        and feat["spread_60d"] <= feat["spread_60d_p20"] + SP60_NEAR_TOL
        and feat["tsr_ret20"] > TSR_RET20_STAB
    )

    if dry5_pass or sp60_pass:
        tech_status = "PASS"
    elif (dd_ok and feat["vol_dry"] and feat["range_ok"] and stab_near) or sp60_near:
        tech_status = "NEAR"
    else:
        tech_status = "FAIL"

    tsr = feat["tsr_last"]
    ma100 = feat["tsr_ma100"]
    min60 = feat["tsr_min60"]
    tr20 = feat["tsr_ret20"]

    # --- Kịch bản A: Chu kỳ cao su + Cạn cung ---
    if tsr is not None and ma100 is not None and tsr >= max(ma100, TSR_G3_MIN):
        comm_a = "PASS"
    elif (
        tsr is not None and ma100 is not None and min60 is not None
        and tsr >= max(ma100 * TSR_NEAR_MA100_MULT, TSR_NEAR_ABS)
        and tsr > min60
    ):
        comm_a = "NEAR"
    else:
        comm_a = "FAIL"

    price_a = "PASS" if p_ref <= LO_CAP_A else ("NEAR" if p_ref <= LO_NEAR_A else "FAIL")
    sub_zone_a = "A_LO13000" if p_ref <= LO_CAP_A else "A_NEAR13300"

    tier_a = "QUIET"
    if feat["fomo_block"]:
        blockers.append(f"FOMO_block (trong phiên {feat['intraday_ret']*100:+.1f}%)")
    else:
        if comm_a == "PASS" and tech_status == "PASS" and price_a == "PASS" and not feat["bad_day_wait"]:
            tier_a = "SIGNAL"
        elif price_a in ("PASS", "NEAR") and (
            (not feat["bad_day_wait"] and (
                (comm_a == "PASS" and tech_status == "NEAR")
                or (tech_status == "PASS" and comm_a == "NEAR")
                or (comm_a == "PASS" and tech_status == "PASS" and price_a == "NEAR")
            ))
            or (feat["bad_day_wait"] and comm_a == "PASS" and tech_status == "PASS" and price_a == "PASS")
        ):
            tier_a = "NEAR"

    # --- Kịch bản B: Chiết khấu sâu r4 ---
    price_b = "PASS" if p_ref <= R4_BASE_HI else ("NEAR" if p_ref <= R4_NEAR_HI else "FAIL")
    if p_ref <= R4_FLOOR:
        sub_zone_b = "B_FLOOR_7900"
    elif p_ref <= R4_MOS15:
        sub_zone_b = "B_MOS15_8800"
    elif p_ref <= R4_BASE_LO:
        sub_zone_b = "B_R4_9100"
    elif p_ref <= R4_BASE_HI:
        sub_zone_b = "B_R4_10500"
    else:
        sub_zone_b = "B_NEAR_10900"

    if tr20 is not None and tsr is not None and min60 is not None and tr20 > TSR_RET20_STAB and tsr > min60:
        comm_b = "PASS"
    elif tr20 is not None and tr20 > TSR_RET20_NEAR:
        comm_b = "NEAR"
    else:
        comm_b = "FAIL"

    tier_b = "QUIET"
    if not feat["fomo_block"] and not feat["bad_day_wait"]:
        if price_b == "PASS" and comm_b == "PASS" and tech_status == "PASS":
            tier_b = "SIGNAL"
        elif (
            (price_b == "PASS" and (comm_b == "PASS" or tech_status == "PASS"))
            or (price_b == "NEAR" and comm_b == "PASS" and tech_status in ("PASS", "NEAR"))
        ):
            tier_b = "NEAR"

    if feat["bad_day_wait"] and feat["bad_day_note"]:
        blockers.append(f"bad_day_wait ({feat['bad_day_note']})")

    # Tổng hợp kết quả cao nhất (SIGNAL > NEAR > QUIET)
    if tier_a == "SIGNAL" and tier_b == "SIGNAL":
        tier, scenario, sub_zone = "SIGNAL", "AB", sub_zone_b
    elif tier_a == "SIGNAL":
        tier, scenario, sub_zone = "SIGNAL", "A", sub_zone_a
    elif tier_b == "SIGNAL":
        tier, scenario, sub_zone = "SIGNAL", "B", sub_zone_b
    elif tier_a == "NEAR" and tier_b == "NEAR":
        tier, scenario, sub_zone = "NEAR", "AB", sub_zone_b
    elif tier_a == "NEAR":
        tier, scenario, sub_zone = "NEAR", "A", sub_zone_a
    elif tier_b == "NEAR":
        tier, scenario, sub_zone = "NEAR", "B", sub_zone_b
    else:
        tier, scenario, sub_zone = "QUIET", None, None

    return {
        "tier": tier,
        "scenario": scenario,
        "sub_zone": sub_zone,
        "tier_a": tier_a,
        "tier_b": tier_b,
        "tech_status": tech_status,
        "dry5_pass": dry5_pass,
        "sp60_pass": sp60_pass,
        "stab_close_ok": stab_close_ok,
        "stab_live_ok": stab_live_ok,
        "stab_near": stab_near,
        "stab_target_closed": stab_target_closed,
        "stab_target_live": stab_target_live,
        "gates_a": {"comm": comm_a, "tech": tech_status, "price": price_a},
        "gates_b": {"price": price_b, "comm": comm_b, "tech": tech_status},
        "blockers": blockers,
    }


def _normalize_state(raw):
    if isinstance(raw, dict) and raw.get("version") == 2:
        raw.setdefault("active", None)
        raw.setdefault("last_heartbeat_hour", None)
        raw.setdefault("consec_errors", 0)
        raw.setdefault("history", [])
        return raw
    return {
        "version": 2,
        "migrated_from_v1": bool(isinstance(raw, dict) and raw.get("sent")),
        "active": None,
        "last_heartbeat_hour": None,
        "consec_errors": 0,
        "history": [],
    }


def decide_notify(eval_res, state, today, p_ref):
    """Quyết định có gửi Telegram không (anti-spam: chỉ đổi trạng thái, cải thiện ≥3%, hoặc cooldown)."""
    tier = eval_res["tier"]
    active = state.get("active")

    if tier == "QUIET":
        if active and active.get("last_active_date") != today.isoformat():
            state["active"] = None
        return False, "quiet"

    if active is None:
        return True, "fresh_trigger"

    if tier == "SIGNAL" and active.get("last_sent_tier") == "NEAR":
        return True, "escalated_near_to_signal"

    if eval_res["scenario"] != active.get("scenario"):
        return True, "scenario_changed"

    new_z = _ZONE_DEPTH.get(eval_res["sub_zone"], 0)
    old_z = _ZONE_DEPTH.get(active.get("sub_zone"), 0)
    if new_z > old_z and new_z > 0:
        return True, "deeper_r4_zone"

    last_sent_d = dt.date.fromisoformat(active["last_sent_date"])
    days_since = (today - last_sent_d).days
    last_px = active.get("last_sent_price")
    if days_since >= 1 and last_px and p_ref <= float(last_px) * (1.0 - PRICE_DROP_REFIRE_PCT):
        return True, "price_improved_3pct"

    cooldown = SIGNAL_REMIND_CAL_DAYS if tier == "SIGNAL" else NEAR_REMIND_CAL_DAYS
    if days_since >= cooldown:
        return True, f"cooldown_{cooldown}d"

    return False, "deduped_active"


def build_message(feat, eval_res, reason, now):
    """Dựng tin nhắn Telegram tiếng Việt rõ ràng cho phase MUA (không HTML, không bán)."""
    tier = eval_res["tier"]
    scen = eval_res["scenario"] or "—"
    scen_label = {"A": "A (Chu kỳ TSR20 + Cạn cung)", "B": "B (Chiết khấu sâu r4)", "AB": "A+B"}.get(scen, scen)
    tag = "🟢 [DRI — TÍN HIỆU MUA" if tier == "SIGNAL" else "🟡 [DRI — RẤT GẦN TÍN HIỆU MUA"

    p_ref = feat["p_ref"]
    live_str = f"{_fmt_vn_int(feat['live_price'])} đ ({feat['intraday_ret']*100:+.1f}%)" if feat["live_price"] is not None else "n/a"
    stab_tgt = eval_res.get("stab_target_live") or feat["close_t1"]
    dist_stab = (p_ref / stab_tgt - 1.0) * 100.0 if stab_tgt else 0.0

    tsr_str = (
        f"{_fmt_vn_float(feat['tsr_last'])}c ({feat['tsr_date']}) | "
        f"MA100 {_fmt_vn_float(feat['tsr_ma100'])}c | G3 >=240,0c | 20d {feat['tsr_ret20']*100:+.1f}%"
        if feat["tsr_last"] is not None else "n/a"
    )
    sp_str = (
        f"{feat['spread_60d']*100:+.2f}% vs P20 {feat['spread_60d_p20']*100:+.2f}%"
        if (feat["spread_60d"] is not None and feat["spread_60d_p20"] is not None) else "n/a"
    )
    vap_str = _fmt_vn_int(feat["vap3m"]) if feat["vap3m"] else "n/a"
    cap_shares = int(feat["daily_cap_vnd"] // p_ref) if p_ref > 0 else 0
    stop_init = p_ref - 2.5 * feat["atr20"]

    reason_map = {
        "fresh_trigger": "kích hoạt mới",
        "escalated_near_to_signal": "nâng cấp từ RẤT GẦN -> TÍN HIỆU",
        "scenario_changed": "chuyển kịch bản",
        "deeper_r4_zone": "chạm vùng r4 sâu hơn",
        "price_improved_3pct": "giá rẻ thêm >=3%",
    }
    reason_vi = reason_map.get(reason, reason)

    lines = [
        f"{tag} | Kịch bản {scen_label}]",
        f"Thời điểm: {now:%d/%m/%Y %H:%M} ICT · Lý do: {reason_vi}",
        "",
        f"1. Giá & Cấu trúc DRI (phiên T-1: {feat['last_bar_date']}):",
        f"• Giá hiện tại: {live_str} · Đóng T-1: {_fmt_vn_int(feat['close_t1'])} đ · dd120: {feat['dd120_live']*100:+.1f}%",
        f"• Mốc ngừng rơi dự kiến hôm nay: >= {_fmt_vn_int(stab_tgt)} đ (hiện lệch {dist_stab:+.1f}% vs mốc)",
        f"• Cản trên: MA20 {_fmt_vn_int(feat['ma20'])} · VAP3M {vap_str} · MA50 {_fmt_vn_int(feat['ma50'])}",
        "",
        "2. Bộ lọc Chu kỳ & Hành vi P3:",
        f"• Hàng hoá TSR20: {tsr_str}",
        f"• Dry-5d: Vol <0,75×P50 ({feat['dry5_vol_cnt']}/5 phiên; P50 {_fmt_vn_int(feat['vol_3m_p50'])}) · "
        f"Biên hl_5d {_fmt_vn_float(feat['hl_5d'], 2)}% vs hl_20d {_fmt_vn_float(feat['hl_20d'], 2)}%",
        f"• Spread 60d: {sp_str} · DT5G state: {feat['dt5g_state']} ({feat['dt5g_date']})",
    ]

    if eval_res.get("stab_live_ok") and not eval_res.get("stab_close_ok") and tier == "NEAR":
        lines.append(
            f"• Lưu ý: Giá trong phiên đang vượt mốc ngừng rơi {_fmt_vn_int(stab_tgt)} đ — "
            "chờ ĐÓNG PHIÊN giữ vững (không nổ >=+5%) để xác nhận SIGNAL."
        )
    if feat["bad_day_wait"] and feat["bad_day_note"]:
        lines.append(f"• Lưu ý chờ: {feat['bad_day_note']} -> chờ thêm 2 phiên và kiểm tra tin.")

    lines += [
        "",
        "3. Định giá & Kế hoạch Giải ngân (LO ONLY):",
        f"• PIT 5Y: P/B {_fmt_vn_float(feat['pb'], 2)} (med {_fmt_vn_float(feat['pb_med_5y'], 2)}) · "
        f"EV/EB {_fmt_vn_float(feat['eveb'], 2)} (med {_fmt_vn_float(feat['eveb_med_5y'], 2)}) | r4 cơ sở: 9.100–10.500 (biên >=15% <=8.800)",
        f"• Sizing: ATR20 {_fmt_vn_int(feat['atr20'])} đ ({_fmt_vn_float(feat['atr20_pct'], 2)}%) -> hệ số {feat['size_mult']:.2f}× | "
        f"Trần 10% ADV20: {_fmt_vn_int(feat['daily_cap_vnd']/1e6)} tr/phiên (~{_fmt_vn_int(cap_shares)} cp)",
        f"• Chia 2 đợt LO · Tổng DRI <= 1–2 tỷ và <= 2–4% NAV · Dừng lỗ tham chiếu ban đầu (-2,5×ATR20): ~{_fmt_vn_int(stop_init)} đ",
        "",
        "4. Kiểm tra thủ công trước khi bạn duyệt:",
        "• G1/G2: SXKD T10 (>=1.000t, LNTT >=208,21 tỷ), Dakruco <=40 tỷ, TDND <=70 tỷ, không tin xấu Lào",
        "• G3 Bobby: <2/3 chỉ báo xấu & chưa TROUGH · G5: chưa có CBTT HOSE -> giảm nửa quy mô",
        "",
        "(Chế độ CHỈ-ĐỌC, phase MUA — KHÔNG tự đặt lệnh, KHÔNG cảnh báo bán.)",
    ]
    return "\n".join(lines)


def format_status_report(feat, eval_res, state):
    """In bảng trạng thái đầy đủ cho CLI `status` (không gửi Telegram)."""
    active = state.get("active")
    lines = [
        f"=== DRI BUY WATCH v2 ({feat['today']}) ===",
        f"Giá live: {_fmt_vn_int(feat['live_price'])} | Đóng T-1 ({feat['last_bar_date']}): {_fmt_vn_int(feat['close_t1'])} | "
        f"dd120: {feat['dd120_live']*100:+.2f}%",
        f"Dry-5d vol (<0.75×P50={_fmt_vn_int(0.75*feat['vol_3m_p50'])}): {feat['dry5_vol_cnt']}/5 ({feat['vol_5d_list']}) -> vol_dry={feat['vol_dry']}",
        f"Biên độ hl_5d={feat['hl_5d']:.2f}% vs hl_20d={feat['hl_20d']:.2f}% -> range_ok={feat['range_ok']}",
        f"Ngừng rơi: T-1 stab_close={eval_res.get('stab_close_ok')} (mốc >= {_fmt_vn_int(eval_res.get('stab_target_closed'))}) | "
        f"live stab={eval_res.get('stab_live_ok')} / near={eval_res.get('stab_near')} (mốc >= {_fmt_vn_int(eval_res.get('stab_target_live'))})",
        f"TSR20 ({feat['tsr_date']}): {feat['tsr_last']:.1f}c | MA100={feat['tsr_ma100']:.1f}c | min60={feat['tsr_min60']:.1f}c | "
        f"ret20={feat['tsr_ret20']*100:+.2f}%",
        f"Spread 60d: {feat['spread_60d']*100:+.2f}% vs P20={feat['spread_60d_p20']*100:+.2f}% | DT5G={feat['dt5g_state']} ({feat['dt5g_date']})",
        f"PIT 5Y: P/B={feat['pb']:.2f}<={feat['pb_med_5y']:.2f}, EV/EB={feat['eveb']:.2f}<={feat['eveb_med_5y']:.2f} (val_ok={feat['val_ok_pit']})",
        f"ATR20={feat['atr20']:.0f} ({feat['atr20_pct']:.2f}%) -> size_mult={feat['size_mult']:.2f} | ADV20={feat['adv20_vnd']/1e9:.2f}B (10%={feat['daily_cap_vnd']/1e6:.1f}M/phiên)",
        f"Kết quả: tier={eval_res['tier']} scenario={eval_res['scenario']} sub_zone={eval_res['sub_zone']} "
        f"gates_A={eval_res.get('gates_a')} gates_B={eval_res.get('gates_b')} blockers={eval_res.get('blockers')}",
        f"Active state: {active}",
    ]
    return "\n".join(lines)


def send_telegram(msg):
    r = subprocess.run(["bash", NOTIFY_TG, msg], capture_output=True, text=True, timeout=30)
    if r.returncode != 0:
        print(f"[dri_buy_watch] Telegram rc={r.returncode}: {r.stderr[-300:]}", file=sys.stderr)
    return r.returncode == 0


# ------------------------------------------------------------------ vòng chạy chính
def run(args):
    now = dt.datetime.now(_ICT)
    today = now.date()

    if args.cmd == "run":
        if today > EXPIRY:
            return 0
        if not args.force:
            if now.weekday() >= 5 or not (SCAN_START <= now.time() <= SCAN_END):
                return 0
            if _is_market_holiday(today):
                st_hol = _normalize_state(_read_json(STATE, {}))
                if st_hol.get("holiday_logged") != today.isoformat():
                    print(f"[{now:%Y-%m-%d %H:%M} ICT] HOLIDAY {today} — skip scan")
                    st_hol["holiday_logged"] = today.isoformat()
                    _atomic_json(STATE, st_hol)
                return 0

    lock_fd = None
    if args.cmd == "run":
        os.makedirs(os.path.dirname(LOCK_FILE), exist_ok=True)
        lock_fd = open(LOCK_FILE, "w", encoding="utf-8")
        try:
            fcntl.flock(lock_fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            lock_fd.close()
            return 0

    try:
        return _execute_cmd(args, now, today)
    finally:
        if lock_fd is not None:
            try:
                fcntl.flock(lock_fd, fcntl.LOCK_UN)
                lock_fd.close()
            except OSError:
                pass


def _execute_cmd(args, now, today):
    state = _normalize_state(_read_json(STATE, {}))
    live_price, live_ohlc = None, None
    err_stage = None

    try:
        if args.price is not None:
            live_price = float(args.price)
        else:
            live_price, _, live_ohlc = read_live_dnse(now)
    except Exception as e:  # noqa: BLE001
        err_stage = f"DNSE: {type(e).__name__}: {str(e)[:200]}"

    tsr_rows, tsr_src = [], ""
    if not err_stage:
        try:
            tsr_rows, tsr_src = load_tsr20_series(today, now, force_refresh=False)
        except Exception as e:  # noqa: BLE001
            err_stage = f"TSR20: {type(e).__name__}: {str(e)[:200]}"

    dri_df = None
    if not err_stage:
        try:
            dri_df = load_dri_history(today, live_ohlc_bars=live_ohlc)
        except Exception as e:  # noqa: BLE001
            err_stage = f"BQ_PARQUET: {type(e).__name__}: {str(e)[:200]}"

    if err_stage:
        consec = int(state.get("consec_errors", 0)) + 1
        state["consec_errors"] = consec
        prefix = "❌ " if consec >= CONSEC_ERR_ALERT else ""
        print(f"{prefix}[{now:%Y-%m-%d %H:%M} ICT] WARN ({consec}x) {err_stage}", file=sys.stderr)
        if args.cmd == "run" and not args.dry:
            _atomic_json(STATE, state)
        return 1

    dt5g_state, dt5g_date = load_dt5g_latest(today)
    feat = compute_features(
        dri_df, tsr_rows, live_price, dt5g_state, dt5g_date, today,
        tsr_override=args.tsr20,
    )
    eval_res = evaluate_buy_signals(feat)

    if args.cmd == "status":
        print(format_status_report(feat, eval_res, state))
        return 0

    state["consec_errors"] = 0
    prev_tier = (state.get("active") or {}).get("last_tier") or "QUIET"
    should_send, reason = decide_notify(eval_res, state, today, feat["p_ref"])
    tier = eval_res["tier"]

    msg = None
    sent_ok = False
    if should_send:
        msg = build_message(feat, eval_res, reason, now)
        print(msg)
        if not args.dry:
            sent_ok = send_telegram(msg)
            if not sent_ok:
                _atomic_json(STATE, state)
                return 1
            prev_active = state.get("active") or {}
            state["active"] = {
                "tier": tier,
                "last_tier": tier,
                "last_sent_tier": tier,
                "scenario": eval_res["scenario"],
                "sub_zone": eval_res["sub_zone"],
                "first_date": prev_active.get("first_date") or today.isoformat(),
                "last_sent_date": today.isoformat(),
                "last_active_date": today.isoformat(),
                "last_sent_price": round(float(feat["p_ref"]), 2),
                "last_reason": reason,
            }
            hist = list(state.get("history") or [])
            hist.append({
                "ts": now.isoformat(timespec="seconds"),
                "tier": tier,
                "scenario": eval_res["scenario"],
                "price": round(float(feat["p_ref"]), 2),
                "tsr20": feat["tsr_last"],
                "reason": reason,
            })
            state["history"] = hist[-30:]

    hour_key = f"{today.isoformat()} {now:%H}"
    tier_changed = (tier != prev_tier)
    need_hb = args.dry or args.force or should_send or tier_changed or (state.get("last_heartbeat_hour") != hour_key)
    if need_hb:
        tsr_disp = f"{feat['tsr_last']:.1f}" if feat["tsr_last"] is not None else "n/a"
        print(
            f"[{now:%Y-%m-%d %H:%M} ICT] DRI={feat['p_ref']:,.0f} TSR20={tsr_disp} "
            f"DT5G={feat['dt5g_state']} tech={eval_res['tech_status']} "
            f"-> {tier}({eval_res['scenario'] or '-'}) [{reason}; src={tsr_src}]"
        )

    if not args.dry:
        if tier != "QUIET" and not should_send and state.get("active"):
            state["active"]["last_active_date"] = today.isoformat()
            state["active"]["last_tier"] = tier
        state["last_heartbeat_hour"] = hour_key
        _atomic_json(STATE, state)
    return 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    rp = sub.add_parser("run")
    rp.add_argument("--force", action="store_true")
    rp.add_argument("--dry", action="store_true")
    rp.add_argument("--price", type=float)
    rp.add_argument("--tsr20", type=float)
    sp = sub.add_parser("status")
    sp.add_argument("--price", type=float)
    sp.add_argument("--tsr20", type=float)
    sys.exit(run(ap.parse_args()))
