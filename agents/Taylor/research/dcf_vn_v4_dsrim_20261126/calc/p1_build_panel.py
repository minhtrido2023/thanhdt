# -*- coding: utf-8 -*-
"""p1_build_panel.py — Phase 1 PIT-safe monthly valuation panel for v4 (DS-RIM + 4F r_i + V_mkt).

Reuses V3.1's exact survivorship-free price assembly (BQ ticker/*.parquet +
frozen px_pre2013_d.csv + delisted/px_*.csv with gate() ruleset v1), universe_pit,
bank equity guard (has_liab = (stl + ltl) > 0), pick_n, and corporate-action-safe mc,
while adding strictly PIT-safe v4 features per DATA_SPEC.md and PRELOCK.md:
  - icb4, icb3, icb2 from ticker/*.parquet ICB_Code (4-digit zero-padded, no global null drop)
  - Daily hi52 = ln(Close / rolling(252, min_periods=120).max()) prior to month-end tail
  - Release_Date PIT clamp: known = max(time, Release_Date)
  - Additional BQ fundamentals (UnearnRev_P0, AdvCust_P0, RE_Inventory, LtInvest_P0,
    Dividend_1Y, Dividend_3Y, Dividend_Min3Y, ROE_Min3Y, ROE_Min5Y, ROIC_Min3Y,
    ROIC_Min5Y, CF_OA_5Y, CF_Invest_5Y)
  - fiinprox_oshares_pit_20260926.csv (osh_pit, backward date <= known)
  - Empirical dirty-surplus leakage lam_cs in [0, 0.35] and non-split dilution dil_pit in [0, 0.30]
  - fiinprox_bank_ratios_quarterly_20260914.csv with KD_Q (45d) / KD_Y (90d) -> bank_known <= time
  - deposit_rate_vn.effective_deposit_events_df() -> deposit_rate (fraction pct/100)
  - PIT-safe fa_ratings_8l (rating, route) and forensic_flags (forensic_excl_pit)
  - Forward returns fwd{12,24,36,48,60}_{raw,h0,h50,h100} and ended{12,24,36,48,60}

Outputs under OUT_DIR (default ../out):
  panel_v4.parquet, px_t1.parquet, px_last.parquet, panel_build.json
"""
import glob
import json
import os
import sys
import duckdb
import numpy as np
import pandas as pd

WC = "/home/trido/thanhdt/WorkingClaude"
MIKE = os.path.join(WC, "mike")
V31_IN = os.path.join(WC, "data", "research_frozen", "dcf_v31_inputs", "out")
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.environ.get("OUT_DIR") or os.path.join(HERE, "..", "out")
os.makedirs(OUT, exist_ok=True)

if WC not in sys.path:
    sys.path.insert(0, WC)
from deposit_rate_vn import effective_deposit_events_df  # noqa: E402

NS = "datetime64[ns]"
KD_Q = int(os.environ.get("KD_Q", 45))
KD_Y = int(os.environ.get("KD_Y", 90))


def to_ns(s):
    """Convert date-like Series to tz-naive datetime64[ns]."""
    dt = pd.to_datetime(s, errors="coerce")
    if getattr(dt.dtype, "tz", None) is not None:
        dt = dt.dt.tz_localize(None)
    return dt.astype(NS)


def fmt_icb(s):
    """Format positive finite numeric ICB_Code as 4-digit zero-padded string; else None."""
    v = pd.to_numeric(s, errors="coerce").to_numpy(dtype=float)
    out = np.full(len(v), None, dtype=object)
    ok = np.isfinite(v) & (v > 0)
    out[ok] = [f"{int(round(float(x))):04d}" for x in v[ok]]
    return pd.Series(out, index=s.index, dtype=object)


def gate(g, valcol):
    """V3.1 liquidity gate ruleset v1 for delisted / universe_pit check."""
    yrs = (pd.Timestamp("2026-07-01") - g.time).dt.days.values / 365.25
    thr_in = 1.0e9 / 1.07 ** yrs
    thr_out = 0.5e9 / 1.07 ** yrs
    v = g[valcol].values
    med60 = pd.Series(v).rolling(60, min_periods=60).median().values
    max20 = pd.Series(v).rolling(20, min_periods=20).max().values
    cl = g.Price.values
    gap = g.time.diff().dt.days.fillna(0).values
    inu = np.zeros(len(g), dtype=bool)
    cur = False
    for i in range(len(g)):
        if gap[i] > 20:
            cur = False
        if cur:
            if (max20[i] < thr_out[i]) or cl[i] < 1000 or (v[i] <= 0 and i >= 9 and (v[i - 9:i + 1] <= 0).all()):
                cur = False
        else:
            if i >= 60 and med60[i] >= thr_in[i] and cl[i] >= 1000:
                cur = True
        inu[i] = cur
    return inu


def load_dead(delisted_dir):
    """Load daily VNDirect delisted price histories."""
    rows = []
    for fp in sorted(glob.glob(os.path.join(delisted_dir, "px_*.csv"))):
        d = pd.read_csv(fp)
        if len(d) < 60 or "adClose" not in d.columns:
            continue
        d = d.sort_values("date")
        d = d[(d.close > 0) & (d.adClose > 0)]
        d["time"] = to_ns(d.date)
        d["Close"] = d.adClose * 1000.0
        d["Price"] = d.close * 1000.0
        d["Volume"] = d.nmVolume.fillna(0)
        d["val"] = d.nmValue.fillna(0)
        rows.append(d[["code", "time", "Close", "Price", "Volume", "val", "floor"]].rename(columns={"code": "ticker"}))
    return pd.concat(rows, ignore_index=True)


def pick_n(g):
    """V3.1 share count selection between OShares and E/BVPS via split-factor continuity."""
    a = g.OShares.values.astype(float)
    b = g.N_b.values
    pf = np.log(g.price_rel.values / g.close_rel.values)
    n = np.empty(len(g))
    how = np.empty(len(g), dtype=object)
    n[0] = a[0]
    how[0] = "OS"
    for i in range(1, len(g)):
        if os.environ.get("PICK_OS") == "1" or not np.isfinite(b[i]) or abs(np.log(a[i] / b[i])) < 0.05:
            n[i] = a[i]
            how[i] = "OS"
            continue
        pred = np.log(n[i - 1]) - (pf[i] - pf[i - 1])
        if abs(np.log(b[i]) - pred) < abs(np.log(a[i]) - pred):
            n[i] = b[i]
            how[i] = "E/BVPS"
        else:
            n[i] = a[i]
            how[i] = "OS*"
    g = g.copy()
    g["N"] = n
    g["N_how"] = how
    return g


def load_dead_fs(delisted_dir):
    """Load quarterly VNDirect delisted financial statements with KD_Q/KD_Y PIT lag."""
    out = []
    for fp in sorted(glob.glob(os.path.join(delisted_dir, "fs_*.csv"))):
        d = pd.read_csv(fp)
        if len(d) == 0 or "numericValue" not in d.columns:
            continue
        w = d.pivot_table(index=["code", "fiscalDate"], columns="itemCode", values="numericValue", aggfunc="last").reset_index()
        w.columns = [str(int(x)) if isinstance(x, float) else str(x) for x in w.columns]
        out.append(w)
    w = pd.concat(out, ignore_index=True).rename(columns={"code": "ticker"})
    w["fq"] = to_ns(w.fiscalDate)
    for k in ("14000", "14110", "23000", "21001", "12700", "13000", "11100", "13120", "13340", "23800", "23100"):
        if k not in w.columns:
            w[k] = np.nan
    w = w.sort_values(["ticker", "fq"], kind="mergesort").reset_index(drop=True)
    w["known"] = w.fq + pd.to_timedelta(np.where(w.fq.dt.month == 12, KD_Y, KD_Q), unit="D")
    w["E"] = w["14000"]
    w["N"] = w["14110"] / 10000.0
    g = w.groupby("ticker", sort=False)
    w["np_ttm"] = g["23000"].transform(lambda s: s.rolling(4, min_periods=4).sum())
    w["np_prev"] = g.np_ttm.shift(4)
    w["rev_ttm"] = g["21001"].transform(lambda s: s.rolling(4, min_periods=4).sum())
    w["rev_prev"] = g.rev_ttm.shift(4)
    e_lag = g.E.shift(4)
    w["roe"] = w.np_ttm / ((w.E + e_lag) / 2).where(lambda x: x > 0)
    w["debt"] = w["13120"].fillna(0) + w["13340"].fillna(0)
    w["cash"] = w["11100"]
    w["ebit_ttm"] = np.nan
    w["gpm"] = g["23100"].transform(lambda s: s.rolling(4, min_periods=4).sum()) / w.rev_ttm
    w["roa"] = w.np_ttm / w["12700"]
    w["debt_eq"] = w["13000"] / w.E.where(w.E > 0)
    for k in (
        "cfo_ttm", "capex_ttm", "div_ttm", "fscore", "intcov", "cashcycle", "roic5",
        "cfo3y", "cfi3y", "BVPS", "OShares", "UnearnRev_P0", "AdvCust_P0", "RE_Inventory",
        "LtInvest_P0", "Dividend_1Y", "Dividend_3Y", "Dividend_Min3Y",
        "ROE_Min3Y", "ROE_Min5Y", "ROIC_Min3Y", "ROIC_Min5Y", "CF_OA_5Y", "CF_Invest_5Y",
    ):
        w[k] = np.nan
    w["Release_Date"] = pd.NaT
    w["Release_Date"] = w["Release_Date"].astype(NS)
    w["quarter"] = w.fq.dt.year.astype(str) + "Q" + w.fq.dt.quarter.astype(str)
    w["src"] = "VND"
    w["E_src"] = "VND"
    w["N_how"] = "VND"
    return w[(w.E.notna()) & (w.N > 0)]


def jump_rate(d, ncol, howcol=None):
    """Share of observations with >15% adjusted MC jump across consecutive filings."""
    d = d.sort_values(["ticker", "known"], kind="mergesort").copy()
    g = d.groupby("ticker", sort=False)
    d["jmp"] = np.log(d[ncol] / g[ncol].shift(1)) + (d.pf - g.pf.shift(1))
    ok = d.jmp.notna()
    out = {"n": int(ok.sum()), "share_gt15": float((d.jmp[ok].abs() > np.log(1.15)).mean())}
    if howcol:
        out["by_how"] = {
            k: [int(len(x)), float((x.abs() > np.log(1.15)).mean())]
            for k, x in ((k, d.jmp[ok & (d[howcol] == k)]) for k in sorted(d[howcol][ok].unique()))
        }
    return out


def roll_stats(g):
    """Compute PIT backward rolling statistics + lam_cs and dil_pit per ticker."""
    g = g.copy()
    t = g.known.values
    roe = g.roe.values
    npm = g.npm.values
    po = g.payout_raw.values
    dv = g.div_cash.fillna(0).values > 0
    E = g.E.values
    N = g.N.values
    pf = np.log(g.price_rel.values / g.close_rel.values)
    np_ttm = g.np_ttm.values
    div_cash = g.div_cash.fillna(0).values
    n = len(g)

    cols_out = (
        "roe_tc5", "n_tc5", "roe_sd5", "roe_min5", "npm_med5", "payout", "div_cnt20",
        "E_1y", "E_3y", "np3y", "jump_k", "lam_cs", "dil_pit",
    )
    o = {k: np.full(n, np.nan) for k in cols_out}
    ds_yr = np.full(n, np.nan)
    leak_yr = np.full(n, np.nan)

    k = 0
    for i in range(n):
        m5 = (t <= t[i]) & (t > t[i] - np.timedelta64(1826, "D"))
        m3 = (t <= t[i]) & (t > t[i] - np.timedelta64(1096, "D"))

        r5 = roe[m5]
        r5 = r5[~np.isnan(r5)]
        if len(r5):
            o["roe_tc5"][i] = np.median(r5)
            o["n_tc5"][i] = len(r5)
            o["roe_min5"][i] = r5.min()
            o["roe_sd5"][i] = r5.std() if len(r5) >= 4 else np.nan

        x = npm[m5]
        x = x[~np.isnan(x)]
        o["npm_med5"][i] = np.median(x) if len(x) >= 4 else np.nan

        x = po[m3]
        x = x[~np.isnan(x)]
        o["payout"][i] = np.median(x) if len(x) else np.nan

        o["div_cnt20"][i] = dv[max(0, i - 19):i + 1].sum() if i >= 19 else np.nan

        j = np.searchsorted(t, t[i] - np.timedelta64(330, "D"), side="right") - 1
        if j >= 0:
            dt_days = int((t[i] - t[j]) / np.timedelta64(1, "D"))
            if 330 <= dt_days <= 460:
                o["E_1y"][i] = E[j]
                ds_val = np.log(N[i] / N[j]) + (pf[i] - pf[j])
                if np.isfinite(ds_val):
                    ds_yr[i] = ds_val
                    if abs(ds_val) <= 0.05 and np.isfinite(np_ttm[i]) and np.isfinite(E[i]) and np.isfinite(E[j]):
                        raw_lk = (np_ttm[i] - div_cash[i] - (E[i] - E[j])) / max(abs(np_ttm[i]), 1.0)
                        leak_yr[i] = float(np.clip(raw_lk, 0.0, 0.35))

        j3 = np.searchsorted(t, t[i] - np.timedelta64(1060, "D"), side="right") - 1
        o["E_3y"][i] = E[j3] if j3 >= 0 and (t[i] - t[j3]) < np.timedelta64(1250, "D") else np.nan

        lk5 = leak_yr[m5]
        lk5 = lk5[np.isfinite(lk5)]
        if len(lk5):
            o["lam_cs"][i] = float(np.median(lk5))

        ds5 = ds_yr[m5]
        ds5 = ds5[np.isfinite(ds5)]
        if len(ds5):
            o["dil_pit"][i] = float(np.clip(np.mean(np.maximum(ds5, 0.0)), 0.0, 0.30))

        flag = (
            np.isfinite(o["roe_tc5"][i]) and np.isfinite(roe[i])
            and roe[i] - o["roe_tc5"][i] >= 0.10
            and np.isfinite(g.revg.values[i]) and g.revg.values[i] >= 0.15
            and np.isfinite(npm[i]) and np.isfinite(o["npm_med5"][i]) and npm[i] > o["npm_med5"][i]
            and np.isfinite(o["E_1y"][i]) and E[i] >= o["E_1y"][i]
        )
        k = k + 1 if flag else 0
        o["jump_k"][i] = k

    for kk, v in o.items():
        g[kk] = v
    return g


def build():
    c = duckdb.connect()
    LOG = {}

    # ============ 1. DAILY PRICES + ICB + HI52 (V3.1 survivorship-free) ============
    px = c.execute(
        f"""SELECT ticker, CAST(time AS DATE) AS time, Close, Price, Volume,
                   Trading_Value_1M_P50 AS tv, ICB_Code
            FROM read_parquet('{WC}/data/bq_cache/ticker/*.parquet')
            WHERE Close > 0 AND ICB_Code IS NOT NULL"""
    ).df()
    px["time"] = to_ns(px.time)

    pre = pd.read_csv(os.path.join(V31_IN, "px_pre2013_d.csv"), parse_dates=["time"])
    pre["time"] = to_ns(pre.time)
    ov = pre.merge(px[["ticker", "time", "Close"]], on=["ticker", "time"], suffixes=("_bq", "_cache"))
    LOG["vintage_overlap_2013_01"] = {
        "n": int(len(ov)),
        "share_abs_dlog_gt_0.5pct": float((np.abs(np.log(ov.Close_bq / ov.Close_cache)) > 0.005).mean()) if len(ov) else None,
    }
    pre = pre[pre.time < px.time.min()].copy()
    pre["tv"] = np.nan
    pre["ICB_Code"] = np.nan

    px = pd.concat(
        [pre[["ticker", "time", "Close", "Price", "Volume", "tv", "ICB_Code"]], px],
        ignore_index=True,
    ).sort_values(["ticker", "time"], kind="mergesort").reset_index(drop=True)
    # Fill pre-2013 rows with each BQ ticker's earliest 2013 ICB_Code; 2013+ rows retain exact daily ICB_Code
    px["ICB_Code"] = px.groupby("ticker", sort=False)["ICB_Code"].bfill()
    px["src"] = "BQ"

    dead = load_dead(os.path.join(V31_IN, "delisted"))
    dead = dead[~dead.ticker.isin(set(px.ticker))].copy()
    dead = dead.sort_values(["ticker", "time"], kind="mergesort").reset_index(drop=True)
    dead["in_universe"] = np.concatenate([gate(g, "val") for _, g in dead.groupby("ticker", sort=False)])
    dead["tv"] = dead.groupby("ticker", sort=False).val.transform(lambda s: s.rolling(20, min_periods=10).median())
    dead["src"] = "VND"
    dead["ICB_Code"] = np.nan
    LOG["dead"] = {
        "tickers_with_px": int(dead.ticker.nunique()),
        "tickers_ever_in_universe": int(dead[dead.in_universe].ticker.nunique()),
        "in_universe_rows_daily_2014plus": int((dead.in_universe & (dead.time >= "2014-01-01")).sum()),
    }

    uni = c.execute(f"SELECT ticker, CAST(time AS DATE) AS time FROM read_parquet('{WC}/data/bq_cache/universe_pit/*.parquet') WHERE in_universe").df()
    uni["time"] = to_ns(uni.time)
    uni["in_universe"] = True

    rng = np.random.RandomState(20261124)
    samp = rng.choice(sorted(px[px.time >= "2014-01-01"].ticker.unique()), 200, replace=False)
    chk = px[px.ticker.isin(samp) & (px.time >= "2013-01-01")].copy()
    chk["val"] = chk.Price.fillna(chk.Close) * chk.Volume.fillna(0)
    chk = chk.sort_values(["ticker", "time"], kind="mergesort").reset_index(drop=True)
    chk["g"] = np.concatenate([gate(g, "val") for _, g in chk.groupby("ticker", sort=False)])
    chk = chk.merge(uni, on=["ticker", "time"], how="left")
    chk["in_universe"] = chk.in_universe.astype("boolean").fillna(False).astype(bool)
    chk = chk[chk.time >= "2014-01-01"]
    LOG["gate_check_vs_universe_pit"] = {
        "n": int(len(chk)),
        "agree": float((chk.g == chk.in_universe).mean()),
        "recall_of_pit": float(chk[chk.in_universe].g.mean()),
        "precision_vs_pit": float(chk[chk.g].in_universe.mean()),
    }
    print("gate check", LOG["gate_check_vs_universe_pit"], LOG["dead"], flush=True)

    last_trade = pd.concat([
        px[px.Volume.fillna(0) > 0].groupby("ticker").time.max(),
        dead[dead.Volume > 0].groupby("ticker").time.max(),
    ])
    allpx = pd.concat(
        [
            px[["ticker", "time", "Close", "Price", "Volume", "tv", "src", "ICB_Code"]],
            dead[["ticker", "time", "Close", "Price", "Volume", "tv", "src", "in_universe", "ICB_Code"]],
        ],
        ignore_index=True,
    )
    allpx = allpx[allpx.time <= allpx.ticker.map(last_trade)].sort_values(["ticker", "time"], kind="mergesort").reset_index(drop=True)

    # Daily hi52 BEFORE month-end tail
    _rmax252 = allpx.groupby("ticker", sort=False)["Close"].transform(lambda s: s.rolling(252, min_periods=120).max())
    allpx["hi52"] = np.log(allpx["Close"] / _rmax252)

    allpx["ym"] = allpx.time.dt.to_period("M")
    GLAST = allpx.ym.max()

    _t1 = allpx.groupby(["ticker", "ym"], sort=False).Close.first().rename("c1").reset_index()
    _t1["ym"] = _t1.ym.astype(str)
    _t1.to_parquet(os.path.join(OUT, "px_t1.parquet"), index=False)

    _lg = allpx.groupby("ticker", sort=False).agg(last_ym=("ym", "max"), last_close=("Close", "last")).reset_index()
    _lg["last_ym"] = _lg.last_ym.astype(str)
    _lg.to_parquet(os.path.join(OUT, "px_last.parquet"), index=False)

    # ============ 2. FINANCIALS WITH RELEASE_DATE PIT GUARD ============
    rel_raw_stats = c.execute(
        f"""SELECT COUNT(*) AS total_raw,
                   SUM(CASE WHEN Release_Date IS NOT NULL AND CAST(Release_Date AS DATE) > CAST(time AS DATE) THEN 1 ELSE 0 END) AS rel_gt_time_raw
            FROM read_parquet('{WC}/data/bq_cache/ticker_financial.parquet')"""
    ).df().iloc[0]

    fin = c.execute(
        f"""SELECT ticker, CAST(time AS DATE) AS time, quarter, CAST(Release_Date AS DATE) AS Release_Date,
                   Price AS price_fin, Close AS close_fin, BVPS, OShares, PB,
                   totalAsset_P0 AS ta, StLiab_P0 AS stl, LtLiab_P0 AS ltl, ROE_Trailing,
                   NP_P0,NP_P1,NP_P2,NP_P3,NP_P4,NP_P5,NP_P6,NP_P7,
                   Revenue_P0,Revenue_P1,Revenue_P2,Revenue_P3,Revenue_P4,Revenue_P5,Revenue_P6,Revenue_P7,
                   GPM_P0, NPM_P0, EBITM_P0, ROA_P0,
                   Cash_P0, StDebt_P0, LtDebt_P0, DY,
                   CF_OA_P0,CF_OA_P1,CF_OA_P2,CF_OA_P3, CF_Invest_P0,CF_Invest_P1,CF_Invest_P2,CF_Invest_P3,
                   CF_OA_3Y, CF_Invest_3Y, CF_OA_5Y, CF_Invest_5Y,
                   FSCORE, IntCov_P0, CashCycle_P0, ROIC5Y, Debt_Eq_P0, STLTDebt_Eq_P0, Inventory_P0, AR_P0,
                   UnearnRev_P0, AdvCust_P0, RE_Inventory, LtInvest_P0,
                   Dividend_1Y, Dividend_3Y, Dividend_Min3Y,
                   ROE_Min3Y, ROE_Min5Y, ROIC_Min3Y, ROIC_Min5Y
            FROM read_parquet('{WC}/data/bq_cache/ticker_financial.parquet')
            WHERE BVPS IS NOT NULL AND OShares > 0"""
    ).df()
    fin["time"] = to_ns(fin.time)
    fin["Release_Date"] = to_ns(fin.Release_Date)
    fin = fin.sort_values(["ticker", "time"], kind="mergesort").drop_duplicates(["ticker", "time"], keep="last").reset_index(drop=True)

    rel_gt_mask = fin["Release_Date"].notna() & (fin["Release_Date"] > fin["time"])
    fin["known"] = fin["time"].where(~rel_gt_mask, fin["Release_Date"])
    n_before_dedup_known = len(fin)
    fin = fin.sort_values(["ticker", "known", "time"], kind="mergesort").drop_duplicates(["ticker", "known"], keep="last").reset_index(drop=True)
    LOG["release_date_fix"] = {
        "total_bq_fin_raw": int(rel_raw_stats["total_raw"]),
        "rel_gt_time_raw": int(rel_raw_stats["rel_gt_time_raw"]),
        "rel_gt_time_filtered": int(rel_gt_mask.sum()),
        "dup_ticker_known_dropped": int(n_before_dedup_known - len(fin)),
    }

    pk = (
        allpx[allpx.src == "BQ"][["ticker", "time", "Close", "Price"]]
        .rename(columns={"Close": "close_rel", "Price": "price_tk", "time": "ptime"})
        .sort_values(["ptime", "ticker"], kind="mergesort")
    )
    fin = pd.merge_asof(
        fin.sort_values(["time", "ticker"], kind="mergesort"),
        pk,
        left_on="time",
        right_on="ptime",
        by="ticker",
        direction="backward",
        tolerance=pd.Timedelta(days=7),
    )
    fin["price_rel"] = fin.price_tk.fillna(fin.price_fin)
    fin = fin[fin.close_rel.notna() & (fin.price_rel > 0)].sort_values(["ticker", "known"], kind="mergesort").reset_index(drop=True)

    e2 = fin.ta - fin.stl.fillna(0) - fin.ltl.fillna(0)
    has_liab = (fin.stl.fillna(0) + fin.ltl.fillna(0)) > 0
    e_pb = np.where((fin.price_fin > 0) & (fin.OShares > 0) & (fin.PB > 0), fin.price_fin * fin.OShares / fin.PB, np.nan)
    e1 = fin.BVPS * fin.OShares
    fin["E"] = np.where(has_liab & e2.notna(), e2, np.where(np.isfinite(e_pb), e_pb, e1))
    fin["E_src"] = np.where(has_liab & e2.notna(), "TA-L", np.where(np.isfinite(e_pb), "MC/PB", "BVPSxOS"))
    fin["N_b"] = np.where(has_liab & (fin.BVPS > 0) & (fin.E > 0), fin.E / fin.BVPS, np.nan)

    fin = pd.concat([pick_n(g) for _, g in fin.groupby("ticker", sort=False)], ignore_index=True)
    fin["MC_rel"] = fin.price_rel * fin.N
    fin["src"] = "BQ"

    ok = (fin.BVPS > 0) & (fin.E > 0) & (fin.close_fin > 0) & (fin.price_fin > 0)
    d1 = np.log(fin.close_rel / fin.close_fin)[ok]
    bp_old = (fin.BVPS / fin.price_fin)[ok]
    bp_new = (fin.E / fin.MC_rel)[ok]
    d2 = np.log(bp_new / bp_old)
    LOG["fix1_vintage"] = {
        "n": int(ok.sum()),
        "share_abs_gt_2pct": float((d1.abs() > 0.02).mean()),
        "tickers_gt_2pct": int(fin[ok][d1.abs() > 0.02].ticker.nunique()),
        "p50_abs": float(d1.abs().median()),
        "p95_abs": float(d1.abs().quantile(0.95)),
    }
    LOG["fix2_basis"] = {
        "n": int(ok.sum()),
        "rows_N_from_E_over_BVPS": int((fin.N_how == "E/BVPS").sum()),
        "rows_OS_kept_despite_mismatch": int((fin.N_how == "OS*").sum()),
        "share_abs_dlogBP_gt_15pct": float((d2.abs() > 0.15).mean()),
        "rows_abs_dlogBP_gt_15pct": int((d2.abs() > 0.15).sum()),
        "E_src_counts": fin.E_src.value_counts().to_dict(),
    }
    h = fin[(fin.ticker == "HPG") & (fin.time >= "2018-10-01") & (fin.time <= "2019-11-01")]
    LOG["fix2_HPG"] = [
        {
            "time": str(r.time.date()), "q": r.quarter,
            "BVPS/Price_cu": round(r.BVPS / r.price_fin, 4), "E/MC_moi": round(r.E / r.MC_rel, 4),
            "N_how": r.N_how, "N_trieu": round(r.N / 1e6, 1), "OShares_trieu": round(r.OShares / 1e6, 1),
        }
        for r in h.itertuples()
    ]

    def ssum(df, cols):
        return df[cols].sum(axis=1, min_count=len(cols))

    fin["np_ttm"] = ssum(fin, [f"NP_P{i}" for i in range(4)])
    fin["np_prev"] = ssum(fin, [f"NP_P{i}" for i in range(4, 8)])
    fin["rev_ttm"] = ssum(fin, [f"Revenue_P{i}" for i in range(4)])
    fin["rev_prev"] = ssum(fin, [f"Revenue_P{i}" for i in range(4, 8)])
    fin["cfo_ttm"] = ssum(fin, [f"CF_OA_P{i}" for i in range(4)])
    fin["capex_ttm"] = -ssum(fin, [f"CF_Invest_P{i}" for i in range(4)])
    fin["debt"] = fin.StDebt_P0.fillna(0) + fin.LtDebt_P0.fillna(0)
    fin["cash"] = fin.Cash_P0
    fin["ebit_ttm"] = fin.EBITM_P0 * fin.rev_ttm
    fin["div_ttm"] = fin.DY.fillna(0) * fin.MC_rel

    # Cross-check Dividend_1Y * N (VND) vs div_ttm (DY * MC_rel) and guard unadjusted split mismatch
    div1y_n = np.where(fin.Dividend_1Y.notna() & (fin.Dividend_1Y >= 0), fin.Dividend_1Y.values * fin.N.values, np.nan)
    div1y_os = np.where(fin.Dividend_1Y.notna() & (fin.Dividend_1Y >= 0), fin.Dividend_1Y.values * fin.OShares.values, np.nan)
    split_mismatch_guard = (
        (fin.N_how.values == "E/BVPS")
        & np.isfinite(div1y_n)
        & np.isfinite(div1y_os)
        & (np.abs(np.log(fin.N.values / fin.OShares.values)) > 0.15)
        & (div1y_n > 0.5 * fin.MC_rel.values)
        & (div1y_os <= 0.5 * fin.MC_rel.values)
    )
    fin["div_cash"] = np.where(
        split_mismatch_guard,
        fin.div_ttm.values,
        np.where(np.isfinite(div1y_n), div1y_n, fin.div_ttm.values),
    )
    _xm = np.isfinite(div1y_n) & (div1y_n > 0) & (fin.div_ttm.values > 0)
    _xr = div1y_n[_xm] / fin.div_ttm.values[_xm]
    LOG["div_cash_xcheck"] = {
        "n_both_pos": int(_xm.sum()),
        "ratio_p05": float(np.quantile(_xr, 0.05)) if len(_xr) else None,
        "ratio_p50": float(np.median(_xr)) if len(_xr) else None,
        "ratio_p95": float(np.quantile(_xr, 0.95)) if len(_xr) else None,
        "n_outside_0.8_1.2": int(((_xr < 0.8) | (_xr > 1.2)).sum()) if len(_xr) else 0,
        "n_div1y_pos_dy_na": int(((fin.Dividend_1Y > 0) & fin.DY.isna()).sum()),
        "n_div1y_na_dy_pos": int((fin.Dividend_1Y.isna() & (fin.DY > 0)).sum()),
        "split_mismatch_guard_triggered": int(split_mismatch_guard.sum()),
    }

    fin["roe"] = fin.ROE_Trailing
    fin = fin.rename(columns={
        "GPM_P0": "gpm", "ROA_P0": "roa", "FSCORE": "fscore", "IntCov_P0": "intcov",
        "CashCycle_P0": "cashcycle", "ROIC5Y": "roic5", "Debt_Eq_P0": "debt_eq",
        "CF_OA_3Y": "cfo3y", "CF_Invest_3Y": "cfi3y",
    })

    # ---- VND delisted financials ----
    dfs = load_dead_fs(os.path.join(V31_IN, "delisted"))
    dfs = dfs[dfs.ticker.isin(set(dead.ticker))]
    dk = (
        dead[["ticker", "time", "Close", "Price"]]
        .rename(columns={"Close": "close_rel", "Price": "price_rel", "time": "ptime"})
        .sort_values(["ptime", "ticker"], kind="mergesort")
    )
    dfs = pd.merge_asof(
        dfs.sort_values(["known", "ticker"], kind="mergesort"),
        dk,
        left_on="known",
        right_on="ptime",
        by="ticker",
        direction="backward",
        tolerance=pd.Timedelta(days=30),
    )
    dfs = dfs[dfs.close_rel.notna()].copy()
    dk2 = dk.rename(columns={"close_rel": "close_fq", "price_rel": "price_fq", "ptime": "ptime_fq"}).sort_values(["ptime_fq", "ticker"], kind="mergesort")
    dfs = pd.merge_asof(
        dfs.sort_values(["fq", "ticker"], kind="mergesort"),
        dk2,
        left_on="fq",
        right_on="ptime_fq",
        by="ticker",
        direction="backward",
        tolerance=pd.Timedelta(days=10),
    )
    dfs = dfs.sort_values(["ticker", "known"], kind="mergesort").reset_index(drop=True)
    dfs["N_v2"] = dfs.N
    dfs["pf"] = np.log(dfs.price_rel / dfs.close_rel)
    dfs["pf_fq"] = np.log(dfs.price_fq / dfs.close_fq)
    _stp = dfs.pf_fq - dfs.pf
    _ok = dfs.pf_fq.notna() & (_stp > 0.15)
    if os.environ.get("MC_OLD") == "1":
        _ok = dfs.pf_fq.notna()
    dfs["N"] = np.where(_ok, dfs.N_v2 * np.exp(_stp), dfs.N_v2)
    LOG["vnd_n_fix31"] = {
        "rows": int(len(dfs)),
        "step_applied": int(_ok.sum()),
        "step_candidate_pf_fq_minus_pf_gt_15pct": int((dfs.pf_fq.notna() & (_stp > 0.15)).sum()),
    }
    bq_j = fin.assign(pf=np.log(fin.price_rel / fin.close_rel))
    LOG["jump_VND"] = {
        "v2_N_vongop_cuoi_quy": jump_rate(dfs, "N_v2"),
        "v3_hieu_chinh_su_kien": jump_rate(dfs, "N"),
        "rows_changed_gt5pct": int((np.abs(np.log(dfs.N / dfs.N_v2)) > 0.05).sum()),
        "rows": int(len(dfs)),
    }
    LOG["jump_BQ"] = jump_rate(bq_j, "N", "N_how")
    LOG["jump_BQ_OShares_only"] = jump_rate(bq_j, "OShares")

    dfs["N"] = dfs.N_v2 if os.environ.get("VND_N_OLD") == "1" else dfs.N
    dfs["MC_rel"] = dfs.price_rel * dfs.N
    dfs["time"] = dfs.known
    dfs["div_cash"] = 0.0

    KEEP = [
        "ticker", "known", "Release_Date", "price_rel", "quarter", "src", "E", "N", "MC_rel", "close_rel",
        "roe", "np_ttm", "np_prev", "rev_ttm", "rev_prev", "cfo_ttm", "capex_ttm", "debt", "cash",
        "ebit_ttm", "div_ttm", "div_cash", "gpm", "roa", "fscore", "intcov", "cashcycle", "roic5",
        "debt_eq", "cfo3y", "cfi3y", "E_src", "N_how", "BVPS", "OShares",
        "UnearnRev_P0", "AdvCust_P0", "RE_Inventory", "LtInvest_P0",
        "Dividend_1Y", "Dividend_3Y", "Dividend_Min3Y",
        "ROE_Min3Y", "ROE_Min5Y", "ROIC_Min3Y", "ROIC_Min5Y", "CF_OA_5Y", "CF_Invest_5Y",
    ]
    F = pd.concat([fin[KEEP], dfs[KEEP]], ignore_index=True).sort_values(["ticker", "known"], kind="mergesort").reset_index(drop=True)
    F = F[F.E.notna() & (F.MC_rel > 0)].copy()

    # Merge fiinprox_oshares_pit_20260926.csv backward (date <= known)
    os_pit = pd.read_csv(os.path.join(MIKE, "data", "fiinprox_oshares_pit_20260926.csv"))
    os_pit["osh_date"] = to_ns(os_pit["date"])
    os_pit["osh_pit"] = pd.to_numeric(os_pit["shares"], errors="coerce")
    os_pit = (
        os_pit[os_pit["osh_pit"] > 0][["ticker", "osh_date", "osh_pit"]]
        .sort_values(["osh_date", "ticker"], kind="mergesort")
        .drop_duplicates(["ticker", "osh_date"], keep="last")
    )
    F = pd.merge_asof(
        F.sort_values(["known", "ticker"], kind="mergesort"),
        os_pit,
        left_on="known",
        right_on="osh_date",
        by="ticker",
        direction="backward",
    ).sort_values(["ticker", "known"], kind="mergesort").reset_index(drop=True)
    assert (F.loc[F.osh_date.notna(), "osh_date"] <= F.loc[F.osh_date.notna(), "known"]).all(), "PIT violation: osh_date > known"

    F["roe"] = F.roe.clip(-0.5, 0.6)
    F["npm"] = (F.np_ttm / F.rev_ttm.where(F.rev_ttm > 0)).clip(-0.5, 0.6)
    F["payout_raw"] = np.where(F.np_ttm > 0, (F.div_cash / F.np_ttm).clip(0, 1), np.nan)
    F["revg"] = (F.rev_ttm / F.rev_prev.where(F.rev_prev > 0) - 1).clip(-0.6, 1.5)
    F["npg"] = np.where((F.np_prev > 0) & (F.np_ttm > 0), (F.np_ttm / F.np_prev - 1), np.nan)
    F["npg"] = pd.Series(F.npg).clip(-0.9, 3.0).values

    F = pd.concat([roll_stats(g) for _, g in F.groupby("ticker", sort=False)], ignore_index=True)
    print("fin rows", len(F), F.src.value_counts().to_dict(), "jump rows k>=2:", int((F.jump_k >= 2).sum()), flush=True)

    # ============ 3. MONTHLY PANEL & PIT-SAFE MERGES ============
    me = allpx.groupby(["ticker", "ym"], sort=False).tail(1).copy()
    fn = allpx.groupby(["ticker", "ym"], sort=False).head(1)[["ticker", "ym", "time", "Close"]].rename(columns={"time": "t1_time", "Close": "t1_close"})
    fn["ym"] = fn.ym - 1
    me = me.merge(fn, on=["ticker", "ym"], how="left")
    me = me[me.ym >= pd.Period("2008-01")].sort_values(["time", "ticker"], kind="mergesort").reset_index(drop=True)

    pan = pd.merge_asof(
        me,
        F.sort_values(["known", "ticker"], kind="mergesort"),
        left_on="time",
        right_on="known",
        by="ticker",
        direction="backward",
        suffixes=("", "_f"),
    )
    pan = pan[pan.known.notna() & ((pan.time - pan.known).dt.days <= 200)].copy()
    assert (pan.known <= pan.time).all(), "PIT violation: known > time"

    # Format ICB4 / ICB3 / ICB2 from daily ICB_Code merged at month-end
    pan["icb4"] = fmt_icb(pan["ICB_Code"])
    pan["icb3"] = pan["icb4"].str[:3]
    pan["icb2"] = pan["icb4"].str[:2]
    pan = pan.drop(columns=["ICB_Code"], errors="ignore")

    # Corporate-action-safe market cap (strictly backward-causal 3-tier PIT N_pit)
    pan["mc_old"] = pan.MC_rel * pan.Close / pan.close_rel
    os_pit_t = (
        os_pit.rename(columns={"osh_date": "osh_date_t", "osh_pit": "osh_pit_t"})
        .sort_values(["osh_date_t", "ticker"], kind="mergesort")
    )
    pan = pd.merge_asof(
        pan.sort_values(["time", "ticker"], kind="mergesort"),
        os_pit_t,
        left_on="time",
        right_on="osh_date_t",
        by="ticker",
        direction="backward",
    )
    assert (pan.loc[pan["osh_date_t"].notna(), "osh_date_t"] <= pan.loc[pan["osh_date_t"].notna(), "time"]).all(), "PIT violation: osh_date_t > time"

    _N_pit = pan["N"].to_numpy(dtype=float).copy()
    m_new = pan["osh_date_t"].notna() & (pan["osh_date_t"] > pan["known"]) & pan["osh_pit_t"].notna() & (pan["osh_pit_t"] > 0)
    m_t1a = m_new & pan["osh_pit"].notna() & (np.abs(np.log(pan["osh_pit"] / pan["N"])) <= 0.05) & (np.abs(np.log(pan["osh_pit_t"] / pan["N"])) > 0.01)
    m_t1b = (
        m_new
        & pan["osh_pit"].notna()
        & (np.abs(np.log(pan["osh_pit"] / pan["N"])) > 0.05)
        & (np.abs(np.log(pan["osh_pit_t"] / pan["osh_pit"])) > 0.01)
        & (np.abs(np.log(pan["osh_pit_t"] / pan["N"])) > 0.05)
        & ((pan["osh_pit_t"] > pan["osh_pit"]) == (pan["osh_pit_t"] > pan["N"]))
    )
    m_t1c = m_new & pan["osh_pit"].isna() & (np.abs(np.log(pan["osh_pit_t"] / pan["N"])) > 0.01)
    tier1 = (m_t1a | m_t1b | m_t1c).to_numpy(dtype=bool)
    _N_pit = np.where(tier1, pan["osh_pit_t"].to_numpy(dtype=float), _N_pit)

    tier2 = np.zeros(len(pan), dtype=bool)
    with open(os.path.join(WC, "data", "corp_actions.json"), encoding="utf-8") as _caf:
        _ca_raw = json.load(_caf)
    _acts = _ca_raw.get("actions", []) if isinstance(_ca_raw, dict) else _ca_raw
    _acts = [
        a for a in _acts
        if str(a.get("_status", "")).startswith("CONFIRMED") and float(a.get("qty_multiplier", 1.0)) > 1.0
    ]
    _acts.sort(key=lambda a: (str(a["ticker"]), str(a["ex_date"])))
    for _a in _acts:
        tk = str(_a["ticker"])
        ex_dt = pd.Timestamp(_a["ex_date"]).tz_localize(None)
        mult = float(_a["qty_multiplier"])
        m_ca = (
            (pan["ticker"] == tk)
            & (pan["known"] < ex_dt)
            & (ex_dt <= pan["time"])
            & (pan["osh_date_t"].isna() | (pan["osh_date_t"] < ex_dt))
        ).to_numpy(dtype=bool)
        _N_pit = np.where(m_ca, _N_pit * mult, _N_pit)
        tier2 |= m_ca

    _dpf = np.log(pan["price_rel"] / pan["close_rel"]) - np.log(pan["Price"] / pan["Close"])
    tier3 = (
        (~tier1)
        & (~tier2)
        & (pan["osh_pit_t"].isna() | (pan["time"] > pd.Timestamp("2026-09-25"))).to_numpy(dtype=bool)
        & np.isfinite(_dpf.to_numpy(dtype=float))
        & (_dpf.to_numpy(dtype=float) > 0.15)
    )
    _N_pit = np.where(tier3, _N_pit * np.exp(np.where(tier3, _dpf.to_numpy(dtype=float), 0.0)), _N_pit)

    pan["N_pit"] = _N_pit
    _mc_new = pan["Price"] * pan["N_pit"]
    pan["mc"] = np.where(np.isfinite(_mc_new) & (pan["Price"] > 0), _mc_new, pan["mc_old"])
    if os.environ.get("MC_OLD") == "1":
        pan["mc"] = pan.mc_old

    tier1_rows = int(tier1.sum())
    tier2_rows = int(tier2.sum())
    tier3_rows = int(tier3.sum())

    pan = pan.merge(uni[["ticker", "time"]].assign(iu_bq=True), on=["ticker", "time"], how="left")
    pan["in_universe"] = np.where(
        pan.src == "BQ",
        pan.iu_bq.astype("boolean").fillna(False).astype(bool),
        pan.in_universe.astype("boolean").fillna(False).astype(bool),
    )
    pan = pan.drop(columns=["iu_bq", "src_f"], errors="ignore")
    _mc_ok = pan["Price"].notna() & (pan["Price"] > 0) & np.isfinite(pan["N_pit"])
    LOG["mc_fix31"] = {
        "rows": int(len(pan)),
        "price_missing_fallback": int((~_mc_ok).sum()),
        "tier1_osh_pit_rows": tier1_rows,
        "tier2_corp_actions_rows": tier2_rows,
        "tier3_dpf_fallback_rows": tier3_rows,
        "p50_abs_dlog_mc_new_vs_old_in_univ": float(np.log(pan.mc / pan.mc_old).abs()[pan.in_universe].median()),
        "share_abs_dlog_gt_0.2pct_in_univ": float((np.log(pan.mc / pan.mc_old).abs() > 0.002)[pan.in_universe].mean()),
        "share_abs_dlog_gt_10pct_in_univ": float((np.log(pan.mc / pan.mc_old).abs() > 0.10)[pan.in_universe].mean()),
    }
    _v = pan[(pan.ticker == "VNM") & (pan.ym.between(pd.Period("2019-04"), pd.Period("2019-08")))]
    LOG["mc_fix31_VNM_2019"] = [
        {"ym": str(r.ym), "mc_old_tyVND": round(r.mc_old / 1e9), "mc_new_tyVND": round(r.mc / 1e9), "dlog": round(float(np.log(r.mc / r.mc_old)), 4)}
        for r in _v.itertuples()
    ]

    # PIT-safe fa_ratings_8l (both rating AND route merged backward on rat_time <= time)
    rat = c.execute(f"SELECT ticker, CAST(time AS DATE) AS time, route, rating FROM read_parquet('{WC}/data/bq_cache/fa_ratings_8l.parquet')").df()
    rat["rat_time"] = to_ns(rat.time)
    rat = rat[["ticker", "rat_time", "route", "rating"]].sort_values(["rat_time", "ticker"], kind="mergesort").drop_duplicates(["ticker", "rat_time"], keep="last")
    pan = pd.merge_asof(
        pan.sort_values(["time", "ticker"], kind="mergesort"),
        rat,
        left_on="time",
        right_on="rat_time",
        by="ticker",
        direction="backward",
    )
    pan["route"] = pan["route"].fillna("COMPOUNDER")
    assert (pan.loc[pan.rat_time.notna(), "rat_time"] <= pan.loc[pan.rat_time.notna(), "time"]).all(), "PIT violation: rat_time > time"

    # Risk rating & regime state
    rr = c.execute(f"SELECT DISTINCT quarter, ticker, Risk_Rating AS risk_rating, Beta AS beta FROM read_parquet('{WC}/data/bq_cache/risk_rating.parquet')").df().drop_duplicates(["quarter", "ticker"])
    pan = pan.merge(rr, on=["quarter", "ticker"], how="left")
    st = pd.read_parquet(f"{WC}/data/bq_cache/vnindex_5state_dt5g_live.parquet")[["time", "state"]]
    st["time"] = to_ns(st.time)
    st = st.sort_values("time", kind="mergesort").drop_duplicates("time", keep="last").rename(columns={"state": "dt5g"})
    pan = pd.merge_asof(pan.sort_values(["time", "ticker"], kind="mergesort"), st, on="time", direction="backward")

    # Quarterly bank ratios (fiinprox_bank_ratios_quarterly_20260914.csv) with KD_Q / KD_Y lag
    bk = pd.read_csv(os.path.join(MIKE, "data", "fiinprox_bank_ratios_quarterly_20260914.csv"))
    q_end = pd.to_datetime(dict(year=bk["year"], month=bk["quarter"].map({1: 3, 2: 6, 3: 9, 4: 12}), day=1)) + pd.offsets.MonthEnd(0)
    bk["bank_known"] = to_ns(q_end) + pd.to_timedelta(np.where(bk["quarter"] == 4, KD_Y, KD_Q), unit="D")
    bk_cols = ["ticker", "bank_known", "npl_ratio_3_5_pct", "nim_pct", "casa_ratio_pct", "llr_coverage_pct"]
    bk = bk[bk_cols].sort_values(["bank_known", "ticker"], kind="mergesort").drop_duplicates(["ticker", "bank_known"], keep="last")
    pan = pd.merge_asof(
        pan.sort_values(["time", "ticker"], kind="mergesort"),
        bk,
        left_on="time",
        right_on="bank_known",
        by="ticker",
        direction="backward",
    )
    _bkm = pan["bank_known"].notna()
    assert (pan.loc[_bkm, "bank_known"] <= pan.loc[_bkm, "time"]).all(), "PIT violation: bank_known > time"

    # Effective deposit rate (fraction pct/100)
    dep = effective_deposit_events_df()[["time", "deposit_rate"]].copy()
    dep["time"] = to_ns(dep["time"])
    dep["deposit_rate"] = pd.to_numeric(dep["deposit_rate"], errors="coerce") / 100.0
    dep = dep.dropna(subset=["time", "deposit_rate"]).sort_values("time", kind="mergesort").drop_duplicates("time", keep="last")
    pan = pd.merge_asof(pan.sort_values(["time", "ticker"], kind="mergesort"), dep, on="time", direction="backward")

    # PIT forensic exclusion flags (severity == 'exclude' and date <= time)
    ff = pd.read_csv(os.path.join(WC, "data", "forensic_flags.csv"))
    ff = ff[ff["severity"] == "exclude"].copy()
    ff["date"] = to_ns(ff["date"])
    ff_min = ff.groupby("ticker")["date"].min()
    _fdt = pan["ticker"].map(ff_min)
    pan["forensic_excl_pit"] = (_fdt.notna() & (_fdt <= pan["time"])).astype(bool)

    # ============ 4. FORWARD RETURNS (12/24/36/48/60M) WITH DELISTING HAIRCUTS ============
    pan = pan.sort_values(["ticker", "ym"], kind="mergesort").reset_index(drop=True)
    cl = allpx.groupby(["ticker", "ym"], sort=False).Close.last()
    lastym = allpx.groupby("ticker", sort=False).ym.max()
    lastcl = allpx.groupby("ticker", sort=False).Close.last()
    pan["last_ym"] = pan.ticker.map(lastym)
    pan["last_close"] = pan.ticker.map(lastcl)

    for N in (12, 24, 36, 48, 60):
        tgt = pan.ym + N
        f = np.log(cl.reindex(pd.MultiIndex.from_arrays([pan.ticker, tgt])).values / pan.Close.values)
        ended = np.isnan(f) & (tgt <= GLAST).values & (pan.last_ym < tgt).values
        pan[f"fwd{N}_raw"] = f
        pan[f"ended{N}"] = ended
        base = np.log(pan.last_close.values / pan.Close.values)
        for H, tag in ((0.0, "h0"), (0.5, "h50"), (0.99, "h100")):
            pan[f"fwd{N}_{tag}"] = np.where(ended, base + np.log(1.0 - H), f)

    pan["ym"] = pan.ym.astype(str)
    pan["last_ym"] = pan.last_ym.astype(str)

    # ============ 5. FINAL INVARIANTS & DIAGNOSTICS ============
    assert "N_next" not in pan.columns, "Look-ahead column N_next forbidden"
    assert (pan["known"] <= pan["time"]).all(), "PIT violation: pan.known > pan.time"
    assert (pan.loc[pan["Release_Date"].notna(), "Release_Date"] <= pan.loc[pan["Release_Date"].notna(), "known"]).all()
    assert (pan.loc[pan["osh_date"].notna(), "osh_date"] <= pan.loc[pan["osh_date"].notna(), "known"]).all()
    assert (pan.loc[pan["osh_date_t"].notna(), "osh_date_t"] <= pan.loc[pan["osh_date_t"].notna(), "time"]).all()
    assert (pan.loc[pan["bank_known"].notna(), "bank_known"] <= pan.loc[pan["bank_known"].notna(), "time"]).all()
    assert (pan.loc[pan["rat_time"].notna(), "rat_time"] <= pan.loc[pan["rat_time"].notna(), "time"]).all()
    assert len(pan.select_dtypes(include=["datetimetz"]).columns) == 0, "TZ-aware timestamps forbidden"
    _lam_nn = pan["lam_cs"].dropna()
    assert ((_lam_nn >= 0.0) & (_lam_nn <= 0.35)).all(), "lam_cs out of [0, 0.35]"
    _dil_nn = pan["dil_pit"].dropna()
    assert ((_dil_nn >= 0.0) & (_dil_nn <= 0.30)).all(), "dil_pit out of [0, 0.30]"
    _h52_nn = pan["hi52"].dropna()
    assert (_h52_nn <= 1e-12).all(), "hi52 > 0"

    pan.to_parquet(os.path.join(OUT, "panel_v4.parquet"), index=False)

    u = pan[pan.in_universe & (pan.ym >= "2014-01")]
    LOG["panel"] = {
        "rows": int(len(pan)),
        "tickers": int(pan.ticker.nunique()),
        "in_universe_rows_2014plus": int(len(u)),
        "by_src": u.src.value_counts().to_dict(),
        "tickers_in_universe_by_src": u.groupby("src").ticker.nunique().to_dict(),
        "ended36_rows_in_universe_asof<=2023-10": u[u.ym <= "2023-10"].groupby("src").ended36.sum().astype(int).to_dict(),
        "ended48_rows_in_universe_asof<=2022-10": u[u.ym <= "2022-10"].groupby("src").ended48.sum().astype(int).to_dict(),
        "ended60_rows_in_universe_asof<=2021-10": u[u.ym <= "2021-10"].groupby("src").ended60.sum().astype(int).to_dict(),
        "rows_in_universe_asof<=2023-10": u[u.ym <= "2023-10"].groupby("src").size().to_dict(),
    }
    LOG["icb_coverage"] = {
        "all_rows_icb4_nonnull_share": float(pan["icb4"].notna().mean()),
        "u2014_all_icb4_nonnull_share": float(u["icb4"].notna().mean()),
        "u2014_bq_icb4_nonnull_share": float(u.loc[u.src == "BQ", "icb4"].notna().mean()),
        "u2014_distinct_icb4": int(u["icb4"].nunique(dropna=True)),
        "u2014_distinct_icb3": int(u["icb3"].nunique(dropna=True)),
        "u2014_distinct_icb2": int(u["icb2"].nunique(dropna=True)),
    }
    _ubk = u[u.icb4 == "8355"]
    LOG["bank_ratios_coverage"] = {
        "u2014_bank_rows_icb8355": int(len(_ubk)),
        "u2014_bank_tickers_icb8355": int(_ubk.ticker.nunique()),
        "u2014_bank_with_any_ratio": int(_ubk["bank_known"].notna().sum()),
        "u2014_npl_nonnull_share_in_icb8355": float(_ubk["npl_ratio_3_5_pct"].notna().mean()) if len(_ubk) else 0.0,
        "u2014_nim_nonnull_share_in_icb8355": float(_ubk["nim_pct"].notna().mean()) if len(_ubk) else 0.0,
        "u2014_casa_nonnull_share_in_icb8355": float(_ubk["casa_ratio_pct"].notna().mean()) if len(_ubk) else 0.0,
        "u2014_llr_nonnull_share_in_icb8355": float(_ubk["llr_coverage_pct"].notna().mean()) if len(_ubk) else 0.0,
        "kd_q": KD_Q,
        "kd_y": KD_Y,
    }
    LOG["lam_cs_stats"] = {
        "u2014_nonnull_share": float(u["lam_cs"].notna().mean()),
        "p10": float(u["lam_cs"].quantile(0.10)),
        "p25": float(u["lam_cs"].quantile(0.25)),
        "p50": float(u["lam_cs"].median()),
        "p75": float(u["lam_cs"].quantile(0.75)),
        "p90": float(u["lam_cs"].quantile(0.90)),
        "mean": float(u["lam_cs"].mean()),
    }
    LOG["dil_pit_stats"] = {
        "u2014_nonnull_share": float(u["dil_pit"].notna().mean()),
        "p50": float(u["dil_pit"].median()),
        "p75": float(u["dil_pit"].quantile(0.75)),
        "p90": float(u["dil_pit"].quantile(0.90)),
        "p95": float(u["dil_pit"].quantile(0.95)),
        "mean": float(u["dil_pit"].mean()),
    }
    LOG["osh_pit_stats"] = {
        "u2014_nonnull_share": float(u["osh_pit"].notna().mean()),
        "u2014_bq_nonnull_share": float(u.loc[u.src == "BQ", "osh_pit"].notna().mean()),
    }
    LOG["deposit_rate_stats"] = {
        "u2014_nonnull_share": float(u["deposit_rate"].notna().mean()),
        "min": float(u["deposit_rate"].min()),
        "max": float(u["deposit_rate"].max()),
        "latest": float(u.sort_values("time")["deposit_rate"].iloc[-1]),
    }
    LOG["forensic_excl_pit_stats"] = {
        "u2014_flagged_rows": int(u["forensic_excl_pit"].sum()),
        "u2014_flagged_tickers": sorted(u.loc[u["forensic_excl_pit"], "ticker"].unique().tolist()),
    }
    LOG["dead_named_in_universe"] = sorted(set(u.ticker) & {"FLC", "ROS", "HVG", "KSA", "AMD", "HAI", "ART", "GTN", "TGG"})

    spot = {}
    for tk in ("VCB", "FPT", "MBB", "BMP", "HPG"):
        sub = u[u.ticker == tk].sort_values("ym")
        if len(sub):
            r = sub.iloc[-1]
            spot[tk] = {
                "ym": r.ym, "time": str(r.time.date()), "known": str(r.known.date()),
                "quarter": r.quarter, "icb4": r.icb4, "route": r.route,
                "E_bn": round(float(r.E / 1e9), 2), "mc_bn": round(float(r.mc / 1e9), 2),
                "N_m": round(float(r.N / 1e6), 2), "N_pit_m": round(float(r.N_pit / 1e6), 2), "osh_pit_m": None if pd.isna(r.osh_pit) else round(float(r.osh_pit / 1e6), 2),
                "lam_cs": None if pd.isna(r.lam_cs) else round(float(r.lam_cs), 4),
                "dil_pit": None if pd.isna(r.dil_pit) else round(float(r.dil_pit), 4),
                "hi52": None if pd.isna(r.hi52) else round(float(r.hi52), 4),
                "deposit_rate": round(float(r.deposit_rate), 4),
                "npl_pct": None if pd.isna(r.npl_ratio_3_5_pct) else round(float(r.npl_ratio_3_5_pct), 3),
                "nim_pct": None if pd.isna(r.nim_pct) else round(float(r.nim_pct), 3),
                "casa_pct": None if pd.isna(r.casa_ratio_pct) else round(float(r.casa_ratio_pct), 3),
                "llr_pct": None if pd.isna(r.llr_coverage_pct) else round(float(r.llr_coverage_pct), 3),
                "Dividend_1Y": None if pd.isna(r.Dividend_1Y) else float(r.Dividend_1Y),
                "Dividend_Min3Y": None if pd.isna(r.Dividend_Min3Y) else float(r.Dividend_Min3Y),
            }
    LOG["spot_checks"] = spot

    with open(os.path.join(OUT, "panel_build.json"), "w", encoding="utf-8") as fh:
        json.dump(LOG, fh, ensure_ascii=False, indent=1, default=str)
    print(json.dumps({k: LOG[k] for k in ("vintage_overlap_2013_01", "release_date_fix", "panel", "icb_coverage", "bank_ratios_coverage", "lam_cs_stats", "dil_pit_stats", "dead_named_in_universe")}, ensure_ascii=False, default=str))


if __name__ == "__main__":
    build()
