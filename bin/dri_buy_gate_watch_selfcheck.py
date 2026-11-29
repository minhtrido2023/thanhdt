#!/usr/bin/env python3
"""Selfcheck logic & mocked E2E cho dri_buy_gate_watch.py v2 (không gọi DNSE/BQ/Telegram thật)."""
import datetime as dt
import json
import os
import sys
import tempfile
from unittest import mock

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dri_buy_gate_watch as g  # noqa: E402

D = dt.date
fails = []


def chk(name, cond, detail=""):
    if not cond:
        fails.append(f"{name}" + (f" ({detail})" if detail else ""))
    print(("ok  " if cond else "FAIL"), name, (f"-> {detail}" if (not cond and detail) else ""))


def make_synthetic_panel(
    n_days=340,
    end_date=None,
    close_tail=None,
    vol_tail=None,
    hl_tail_pct=None,
    tsr_base=245.0,
    tsr_tail=None,
    pb_val=1.20,
    ev_val=3.20,
):
    """Tạo bộ DRI + TSR20 tổng hợp sạch, nhân quả, không I/O."""
    end_date = end_date or D(2026, 11, 26)
    bdates = pd.bdate_range(end=end_date, periods=n_days)
    dates = [d.date() for d in bdates]
    closes = np.full(n_days, 14_800.0)
    closes[:200] = 13_500.0 + np.linspace(0, 1_500.0, 200)
    closes[200:260] = 16_900.0  # tạo dd120 từ đỉnh 16.900
    closes[260:] = 13_200.0

    # Đảo nhẹ trong 120d gần nhất để beta_250d + spread60 có phương sai dương
    rng = np.random.default_rng(42)
    closes[:260] *= (1.0 + rng.normal(0.0, 0.008, 260))
    closes[260:] *= (1.0 + rng.normal(0.0, 0.006, n_days - 260))
    if close_tail is not None:
        k = len(close_tail)
        closes[-k:] = close_tail

    vols = np.full(n_days, 980_000.0)
    if vol_tail is not None:
        vols[-len(vol_tail):] = vol_tail

    hl_pct = np.full(n_days, 3.3)
    if hl_tail_pct is not None:
        hl_pct[-len(hl_tail_pct):] = hl_tail_pct

    highs = closes * (1.0 + hl_pct / 200.0)
    lows = closes * (1.0 - hl_pct / 200.0)

    df = pd.DataFrame({
        "time": pd.to_datetime(dates).astype("datetime64[ns]"),
        "date": dates,
        "ticker": ["DRI"] * n_days,
        "Open": closes,
        "High": highs,
        "Low": lows,
        "Close": closes,
        "Price": closes,
        "Volume": vols,
        "Volume_3M_P50": np.full(n_days, 981_200.0),
        "VAP3M": np.full(n_days, 13_300.0),
        "PB": np.concatenate([np.linspace(1.1, 1.5, n_days - 5), np.full(5, pb_val)]),
        "EVEB": np.concatenate([np.linspace(3.0, 4.5, n_days - 5), np.full(5, ev_val)]),
        "carried_val": [False] * n_days,
    })

    tsr_vals = np.full(n_days, float(tsr_base)) + rng.normal(0.0, 1.5, n_days)
    if tsr_tail is not None:
        tsr_vals[-len(tsr_tail):] = tsr_tail
    tsr_rows = [[d.isoformat(), round(float(v), 2)] for d, v in zip(dates, tsr_vals)]
    return df, tsr_rows


# 1) Live-like 2026-11-26 baseline: QUIET (TSR20 < MA100 & giá đang rơi)
today = D(2026, 11, 27)
df1, tsr1 = make_synthetic_panel(
    close_tail=[13200, 12900, 12800, 12600, 12400, 12400, 12100],
    vol_tail=[424200, 550300, 484800, 404300, 590800],
    hl_tail_pct=[2.4] * 5,
    tsr_base=238.0,
    tsr_tail=[240.0, 238.1, 235.6, 231.9],
)
f1 = g.compute_features(df1, tsr1, 12_100.0, 3, D(2026, 11, 26), today)
r1 = g.evaluate_buy_signals(f1)
chk("1. Live-like 26/11 baseline => QUIET", r1["tier"] == "QUIET", str(r1))

# 2) Scenario A SIGNAL: TSR20 >= max(MA100, 240) + Dry-5d complete + P <= 13.000
df2, tsr2 = make_synthetic_panel(
    close_tail=[12400, 12300, 12100, 12150, 12300, 12450, 12550],
    vol_tail=[420000, 450000, 490000, 510000, 520000],
    hl_tail_pct=[2.0] * 5,
    tsr_base=238.0,
    tsr_tail=[239.0, 240.5, 241.0, 242.0],
)
f2 = g.compute_features(df2, tsr2, 12_550.0, 3, D(2026, 11, 26), today)
r2 = g.evaluate_buy_signals(f2)
chk("2. Scenario A SIGNAL (Dry-5d + TSR20>=240 & MA100)", r2["tier"] == "SIGNAL" and r2["scenario"] == "A", str(r2))

# 3) Scenario A SIGNAL via Spread 60d Q1 (dù chưa đạt Dry-5d; giá > 10.900 để tách khỏi Kịch bản B)
df3, tsr3 = make_synthetic_panel(
    close_tail=[16200] * 10 + [12800, 12300, 11800, 11500, 11200],  # sụt sâu -31% từ 16.2k (với đỉnh 16.9k ổn định hơn ở dưới), vẫn > 10.900
    vol_tail=[1_500_000] * 5,  # vol KHÔNG cạn
    hl_tail_pct=[4.5] * 5,     # biên độ rộng
    tsr_base=238.0,
    tsr_tail=[238.0] * 15 + [245.0] * 10 + [248.0] * 5,  # tsr tăng, DRI sụt sâu => spread Q1
)
df3.loc[200:290, "Close"] = 16_000.0
f3 = g.compute_features(df3, tsr3, 11_200.0, 3, D(2026, 11, 26), today)
r3 = g.evaluate_buy_signals(f3)
chk("3. Scenario A SIGNAL via Spread 60d Q1", r3["sp60_pass"] and r3["tier"] == "SIGNAL" and r3["scenario"] == "A", str(r3))

# 4a) Scenario A NEAR: TSR20 PASS, vol cạn + biên hẹp, giá 12.200 gần stab_target_live 12.400
df4a, tsr4a = make_synthetic_panel(
    close_tail=[12800, 12600, 12400, 12400, 12100],
    vol_tail=[420000, 500000, 480000, 410000, 520000],
    hl_tail_pct=[2.2] * 5,
    tsr_base=238.0,
    tsr_tail=[239.0, 240.5, 241.0, 241.5],
)
f4a = g.compute_features(df4a, tsr4a, 12_200.0, 3, D(2026, 11, 26), today)
r4a = g.evaluate_buy_signals(f4a)
chk("4a. Scenario A NEAR (price 12.200 within 2% of 12.400 stab)", r4a["tier"] == "NEAR" and r4a["scenario"] == "A", str(r4a))

# 4b) Scenario A NEAR: Dry-5d PASS, TSR20 = 238c (gần 240 & MA100 238, > min60)
tsr4b = list(tsr2)
tsr4b = [[d, 232.0] for d, _ in tsr4b[:-20]] + [[d, 236.5] for d, _ in tsr4b[-20:-1]] + [[tsr4b[-1][0], 238.0]]
f4b = g.compute_features(df2, tsr4b, 12_550.0, 3, D(2026, 11, 26), today)
r4b = g.evaluate_buy_signals(f4b)
chk("4b. Scenario A NEAR (Dry-5d PASS + TSR20 238c near gate)", r4b["tier"] == "NEAR" and r4b["scenario"] == "A", str(r4b))

# 4c) Scenario A NEAR: TSR20 PASS + Dry-5d PASS nhưng giá 13.150 (trên trần LO 13.000, <= 13.300)
df4c, tsr4c = make_synthetic_panel(
    close_tail=[12900, 12800, 12650, 12700, 12900, 13050, 13100],
    vol_tail=[420000, 450000, 490000, 510000, 520000],
    hl_tail_pct=[2.0] * 5,
    tsr_base=238.0,
    tsr_tail=[239.0, 240.5, 241.0, 242.0],
)
f4c = g.compute_features(df4c, tsr4c, 13_150.0, 3, D(2026, 11, 26), today)
r4c = g.evaluate_buy_signals(f4c)
chk("4c. Scenario A NEAR (price 13.150 in 13.000..13.300)", r4c["tier"] == "NEAR" and r4c["scenario"] == "A", str(r4c))

# 4d) Không báo NEAR giả khi TSR20 đang ở đúng đáy 60 phiên
tsr4d = [[d, 242.0] for d, _ in tsr2[:-2]] + [[tsr2[-2][0], 239.0], [tsr2[-1][0], 237.0]]
f4d = g.compute_features(df2, tsr4d, 12_550.0, 3, D(2026, 11, 26), today)
r4d = g.evaluate_buy_signals(f4d)
chk("4d. TSR20 at min60 => QUIET (no falling-knife NEAR)", r4d["tier"] == "QUIET", str(r4d))

# 5) Scenario B Deep-Value r4
df5, tsr5 = make_synthetic_panel(
    close_tail=[10200, 9900, 9500, 9300, 9500, 9600, 9700],
    vol_tail=[420000, 450000, 460000, 470000, 490000],
    hl_tail_pct=[2.0] * 5,
    tsr_base=220.0,
    tsr_tail=[210.0] * 10 + [212.0, 213.0, 214.0, 215.0],  # dưới MA100 220 => A fail, nhưng B pass (> -5% & > min60)
)
f5a = g.compute_features(df5, tsr5, 9_700.0, 3, D(2026, 11, 26), today)
r5a = g.evaluate_buy_signals(f5a)
chk("5a. Scenario B SIGNAL r4 (<=10.500)", r5a["tier"] == "SIGNAL" and r5a["scenario"] == "B" and r5a["sub_zone"] == "B_R4_10500", str(r5a))

df5b, _ = make_synthetic_panel(
    close_tail=[9100, 8800, 8500, 8300, 8450, 8550, 8600],
    vol_tail=[420000, 450000, 460000, 470000, 490000],
    hl_tail_pct=[2.0] * 5,
    tsr_base=220.0,
    tsr_tail=[210.0] * 10 + [212.0, 213.0, 214.0, 215.0],
)
f5b = g.compute_features(df5b, tsr5, 8_600.0, 3, D(2026, 11, 26), today)
r5b = g.evaluate_buy_signals(f5b)
chk("5b. Scenario B SIGNAL MoS15 (<=8.800)", r5b["tier"] == "SIGNAL" and r5b["scenario"] == "B" and r5b["sub_zone"] == "B_MOS15_8800", str(r5b))

tsr5_crash = [[d, 230.0] for d, _ in tsr5[:-15]] + [[d, 200.0] for d, _ in tsr5[-15:]]
f5c = g.compute_features(df1, tsr5_crash, 9_500.0, 3, D(2026, 11, 26), today)
r5c = g.evaluate_buy_signals(f5c)
chk("5c. Scenario B crashing TSR20 + unstabilized => QUIET", r5c["tier"] == "QUIET", str(r5c))

tsr5_near = [[d, 225.0] for d, _ in tsr5[:-10]] + [[d, 211.0] for d, _ in tsr5[-10:]]
f5d = g.compute_features(df5, tsr5_near, 9_700.0, 3, D(2026, 11, 26), today)
r5d = g.evaluate_buy_signals(f5d)
chk("5d. Scenario B r4 Dry-5d + TSR20 -6.2% (NEAR)", r5d["tier"] == "NEAR" and r5d["scenario"] == "B", str(r5d))

# 6) Hard blocks & Fail-closed
f6a = g.compute_features(df2, tsr2, 12_550.0, 5, D(2026, 11, 26), today)
chk("6a. DT5G==5 => QUIET hard block", g.evaluate_buy_signals(f6a)["tier"] == "QUIET")

f6b = g.compute_features(df2, tsr2, 13_250.0, 3, D(2026, 11, 26), today)  # +5.58% intraday
chk("6b. FOMO intraday >= +5% => QUIET", g.evaluate_buy_signals(f6b)["tier"] == "QUIET")

df_bad, tsr_bad = make_synthetic_panel(
    close_tail=[13000, 12000, 12150, 12300, 12450],
    vol_tail=[2_600_000, 450000, 460000, 470000, 480000],  # t-1 hay t-2 có -7.7% & 2.6x vol? Cần ở -2 hoặc -1!
    hl_tail_pct=[2.0] * 5,
    tsr_base=238.0,
    tsr_tail=[240.0, 241.0, 242.0, 243.0],
)
# Đặt phiên tin xấu đúng ở vị trí -2 (-5.7% & 2.6x vol), và hồi nhẹ ở -1
df_bad.loc[df_bad.index[-3], "Close"] = 13_000.0
df_bad.loc[df_bad.index[-2], "Close"] = 12_200.0  # -6.15%
df_bad.loc[df_bad.index[-2], "Volume"] = 2_600_000.0
df_bad.loc[df_bad.index[-1], "Close"] = 12_500.0
df_bad.loc[df_bad.index[-1], "Low"] = 12_200.0
df_bad.loc[df_bad.index[-1], "High"] = 12_550.0
f6c = g.compute_features(df_bad, tsr_bad, 12_500.0, 3, D(2026, 11, 26), today)
r6c = g.evaluate_buy_signals(f6c)
chk("6c. Bad-day (-6.15%, 2.6x vol) downgrades SIGNAL -> NEAR", r6c["tier"] == "NEAR" and f6c["bad_day_wait"], str(r6c))

f6d = g.compute_features(df2, tsr2, 12_550.0, 3, D(2026, 11, 15), today)
chk("6d. Stale DT5G (>5d) => QUIET fail-closed", g.evaluate_buy_signals(f6d)["tier"] == "QUIET")
tsr_stale = [[D(2026, 11, 10 + (i % 10)).isoformat(), 245.0] for i in range(len(tsr2))]
# Tạo chuỗi date cũ hẳn <= 2026-11-18
tsr_stale = [[(D(2026, 11, 18) - dt.timedelta(days=len(tsr2) - 1 - i)).isoformat(), 245.0] for i in range(len(tsr2))]
f6e = g.compute_features(df2, tsr_stale, 12_550.0, 3, D(2026, 11, 26), today)
chk("6e. Stale TSR20 (>5d) => QUIET fail-closed", g.evaluate_buy_signals(f6e)["tier"] == "QUIET")

# 7) Anti-spam state machine
st = g._normalize_state({"sent": {"2026-11-27|L1": "2026-11-27T09:15:01+07:00"}})
chk("7a. Migrate legacy v1 state", st["version"] == 2 and st["migrated_from_v1"] and st["active"] is None)

ev_near = {"tier": "NEAR", "scenario": "A", "sub_zone": "A_LO13000"}
ev_sig = {"tier": "SIGNAL", "scenario": "A", "sub_zone": "A_LO13000"}
ok1, rs1 = g.decide_notify(ev_near, st, D(2026, 11, 27), 12_200.0)
chk("7b. Day1 NEAR sends fresh", ok1 and rs1 == "fresh_trigger")
st["active"] = {
    "tier": "NEAR", "last_tier": "NEAR", "last_sent_tier": "NEAR",
    "scenario": "A", "sub_zone": "A_LO13000",
    "first_date": "2026-11-27", "last_sent_date": "2026-11-27",
    "last_active_date": "2026-11-27", "last_sent_price": 12_200.0,
}
ok2, rs2 = g.decide_notify(ev_near, st, D(2026, 11, 28), 12_150.0)
chk("7c. Day2 same NEAR suppressed (no daily spam)", (not ok2) and rs2 == "deduped_active")
ok3, rs3 = g.decide_notify(ev_sig, st, D(2026, 11, 28), 12_400.0)
chk("7d. Upgrade NEAR -> SIGNAL fires", ok3 and rs3 == "escalated_near_to_signal")
st["active"].update({"tier": "SIGNAL", "last_tier": "SIGNAL", "last_sent_tier": "SIGNAL", "last_sent_date": "2026-11-28", "last_sent_price": 12_400.0, "last_active_date": "2026-11-28"})
ok4, rs4 = g.decide_notify(ev_sig, st, D(2026, 11, 29), 12_300.0)
chk("7e. Next day same SIGNAL suppressed", (not ok4) and rs4 == "deduped_active")
ok5, rs5 = g.decide_notify(ev_sig, st, D(2026, 11, 29), 12_000.0)
chk("7f. Cheaper >=3% next day fires", ok5 and rs5 == "price_improved_3pct")
ok6, rs6 = g.decide_notify(ev_sig, st, D(2026, 12, 3), 12_400.0)
chk("7g. Cooldown 5d SIGNAL reminder fires", ok6 and rs6 == "cooldown_5d")
st_b = g._normalize_state({})
st_b["active"] = {"tier": "SIGNAL", "last_sent_tier": "SIGNAL", "scenario": "B", "sub_zone": "B_R4_10500", "last_sent_date": "2026-11-27", "last_active_date": "2026-11-27", "last_sent_price": 10_000.0}
ok7, rs7 = g.decide_notify({"tier": "SIGNAL", "scenario": "B", "sub_zone": "B_MOS15_8800"}, st_b, D(2026, 11, 27), 8_700.0)
chk("7h. Deeper r4 zone fires immediately", ok7 and rs7 == "deeper_r4_zone")
ok8, _ = g.decide_notify({"tier": "QUIET", "scenario": None, "sub_zone": None}, st, D(2026, 11, 29), 12_500.0)
chk("7i. QUIET on new date clears active", (not ok8) and st["active"] is None)

# 8) Message formatting & cron_health_check safety
now_ict = dt.datetime(2026, 11, 27, 10, 15, tzinfo=g._ICT)
msg_sig = g.build_message(f2, r2, "fresh_trigger", now_ict)
chk("8a. Message plain text (no HTML, no sell, mentions LO + KHÔNG đặt lệnh)",
    "<b>" not in msg_sig and "KHÔNG tự đặt lệnh" in msg_sig and "KHÔNG cảnh báo bán" in msg_sig and "LO ONLY" in msg_sig)
chk("8b. No cron_health_check error prefixes in message",
    not any(ln.lstrip().startswith(("❌", "FAIL ", "Error:")) for ln in msg_sig.splitlines()))

# 9) Mocked E2E run() (verify atomic state persistence & fail-retry semantics)
with tempfile.TemporaryDirectory() as tmpd:
    tmp_state = os.path.join(tmpd, "state.json")
    tmp_lock = os.path.join(tmpd, "watch.lock")
    sent_msgs = []

    def fake_send_ok(m):
        sent_msgs.append(m)
        return True

    def fake_send_fail(m):
        return False

    ns = g.argparse.Namespace(cmd="run", force=True, dry=False, price=12_550.0, tsr20=None)
    with mock.patch.object(g, "STATE", tmp_state), \
         mock.patch.object(g, "LOCK_FILE", tmp_lock), \
         mock.patch.object(g, "load_tsr20_series", return_value=(tsr2, "mock")), \
         mock.patch.object(g, "load_dri_history", return_value=df2), \
         mock.patch.object(g, "load_dt5g_latest", return_value=(3, D(2026, 11, 26))), \
         mock.patch.object(g, "_ICT", g._ICT), \
         mock.patch("datetime.datetime", wraps=dt.datetime) as mock_dt:
        mock_dt.now.return_value = dt.datetime(2026, 11, 27, 10, 0, tzinfo=g._ICT)

        with mock.patch.object(g, "send_telegram", side_effect=fake_send_fail):
            rc_fail = g.run(ns)
        chk("9a. Telegram failure returns rc=1 and does NOT record sent state",
            rc_fail == 1 and (not os.path.exists(tmp_state) or json.load(open(tmp_state)).get("active") is None))

        with mock.patch.object(g, "send_telegram", side_effect=fake_send_ok):
            rc_ok = g.run(ns)
            rc_dedup = g.run(ns)
        saved = json.load(open(tmp_state))
        chk("9b. E2E ok sends once then dedupes second run",
            rc_ok == 0 and rc_dedup == 0 and len(sent_msgs) == 1 and saved["active"]["last_sent_tier"] == "SIGNAL",
            f"len={len(sent_msgs)}, saved={saved}")

print("FAILS:", fails or "none")
sys.exit(1 if fails else 0)
