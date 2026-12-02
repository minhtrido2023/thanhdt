#!/usr/bin/env python3
"""rating_8l_core.py — Single source of truth for 8L routing, scorecards, and PIT forensic windows.

Shared by rating_8l.py (live snapshot), rating_8l_history.py (historical PIT panel),
unified_screener.py, cyclical_structural.py, custom_basket.py, and lag_forensic_filter.py
so router lists, scoring formulas, and forensic cleared_date semantics cannot drift across files.
"""
from datetime import datetime
import numpy as np
import pandas as pd

# ── Canonical Sector Routing Maps (single source of truth) ──────────────────────────────────
COMMODITY_MAP = {
    "DRI": "rubber", "PHR": "rubber", "DPR": "rubber", "GVR": "rubber", "TRC": "rubber", "HRC": "rubber",
    "HPG": "iron_ore", "HSG": "iron_ore", "NKG": "iron_ore", "SMC": "iron_ore", "POM": "iron_ore",
    "DCM": "urea", "DPM": "urea",
    "DDV": "dap", "LAS": "dap", "DGC": "dap",
    "CSV": "caustic_soda",  # CSV = chlor-alkali (NaOH+chlorine+PVC), NOT dap fertilizer — own caustic-soda cycle
}
SUGAR_SET = {"SLS", "SBT", "LSS", "KTS", "QNS"}
CEMENT_SET = {"CLH", "HT1", "HOM", "BCC", "HVX", "SCJ", "BTS", "QNC", "CCM"}

# Diversified holdings classified ICB 7535 but NOT pure power producers -> COMPOUNDER
HOLDING_OVERRIDE = {"REE"}
# ICB-mislabeled real-estate (pivoted businesses still tagged by old ICB) -> REALESTATE
REALESTATE_OVERRIDE = {"HHS"}

INSURANCE_ICB = lambda c: pd.notna(c) and 8530 <= c <= 8579   # 853x nonlife + 857x life insurance
SECURITIES_ICB = lambda c: pd.notna(c) and 8770 <= c <= 8779  # 877x brokers / investment services


def route_of(tk, icb, bank_set=None):
    """Canonical 8L sector router used by both live snapshot and PIT history."""
    if tk in HOLDING_OVERRIDE:
        return "COMPOUNDER"
    if tk in REALESTATE_OVERRIDE:
        return "REALESTATE"
    if (bank_set and tk in bank_set) or icb == 8355:
        return "BANK"
    if INSURANCE_ICB(icb):
        return "INSURANCE"
    if SECURITIES_ICB(icb):
        return "SECURITIES"
    if icb == 7535:
        return "POWER"
    if tk in COMMODITY_MAP or tk in SUGAR_SET or tk in CEMENT_SET:
        return "CYCLICAL"
    if icb == 8633:
        return "REALESTATE"
    return "COMPOUNDER"


# ── Canonical Scorecards & Diagnostics ──────────────────────────────────────────────────────
def real_lev(r):
    """Interest-bearing debt/equity (STLTDebt_Eq); fallback to total-liab Debt_Eq_P0 if null."""
    v = r.get("STLTDebt_Eq_P0", np.nan)
    return v if pd.notna(v) else r.get("Debt_Eq_P0", np.nan)


def moat_tag(r, roe5y):
    """Quant moat proxy from 8-period GPM level/stability + 5Y ROE."""
    gpms = [r.get(f"GPM_P{i}", np.nan) for i in range(8)]
    gpms = [g for g in gpms if pd.notna(g)]
    if not gpms:
        return "WEAK"
    gmean = float(np.mean(gpms))
    cv = (float(np.std(gpms)) / gmean) if gmean > 0 else 9.0
    hi_level = gmean >= 0.25
    stable = (len(gpms) >= 4 and cv <= 0.20)
    hi_roe = pd.notna(roe5y) and roe5y >= 0.15
    if gmean < 0.15 or (pd.notna(roe5y) and roe5y < 0.10):
        return "WEAK"
    if hi_level and stable and hi_roe:
        return "STRONG"
    if (hi_level and (stable or hi_roe)) or (stable and hi_roe):
        return "MODERATE+"
    return "MODERATE"


def core_score(r):
    """6-axis validated scorecard (max 12). Returns (score, cfo_np, ttm_np)."""
    ttm_cfo = sum(r.get(f"CF_OA_P{i}", np.nan) for i in range(4))
    ttm_np = sum(r.get(f"NP_P{i}", np.nan) for i in range(4))
    cfo_np = (ttm_cfo / ttm_np) if (pd.notna(ttm_np) and ttm_np != 0) else np.nan
    roic = r.get("ROIC3Y", np.nan)
    roicm = r.get("ROIC_Min3Y", np.nan)
    roe_tr = r.get("ROE_Trailing", np.nan)
    de = real_lev(r)
    fs = r.get("FSCORE", np.nan)
    s = (2 if roic >= 0.15 else 1 if roic >= 0.10 else 0) if pd.notna(roic) else 0
    s += (2 if roicm >= 0.10 else 1 if roicm >= 0.05 else 0) if pd.notna(roicm) else 0
    s += (2 if roe_tr >= 0.18 else 1 if roe_tr >= 0.12 else 0) if pd.notna(roe_tr) else 0
    s += (2 if de <= 0.3 else 1 if de <= 1.0 else 0) if pd.notna(de) else 0
    s += (2 if (pd.notna(cfo_np) and cfo_np >= 1.0 and ttm_cfo > 0)
          else 1 if (pd.notna(cfo_np) and cfo_np >= 0.7) else 0)
    s += (2 if fs >= 8 else 1 if fs >= 6 else 0) if pd.notna(fs) else 0
    return s, (round(cfo_np, 2) if pd.notna(cfo_np) else np.nan), ttm_np


def stability(r):
    """0.4..1.0 — penalizes volatile GPM and cyclical-peak earnings (ROE_Trailing >> ROE3Y)."""
    s = 1.0
    if r.get("route") not in ("BANK", "INSURANCE", "SECURITIES"):
        gpms = [r.get(f"GPM_P{i}", np.nan) for i in range(8)]
        gpms = [g for g in gpms if pd.notna(g)]
        if len(gpms) >= 4:
            m = float(np.mean(gpms))
            if m > 0:
                cv = float(np.std(gpms)) / m
                s = min(s, 1.0 if cv <= 0.20 else 0.8 if cv <= 0.40 else 0.55)
    rt, r3 = r.get("ROE_Trailing", np.nan), r.get("ROE3Y", np.nan)
    if pd.notna(rt) and pd.notna(r3) and r3 > 0:
        ratio = rt / r3
        s = min(s, 1.0 if ratio <= 1.3 else 0.75 if ratio <= 1.8 else 0.5)
    return round(s, 2)


def redflag(r, ttm_np):
    """Structural red-flags: full-year TTM loss or extreme interest-bearing leverage >3x equity."""
    rs = []
    if pd.notna(ttm_np) and ttm_np < 0:
        rs.append("NP_TTM<0")
    lev = real_lev(r)
    if pd.notna(lev) and lev > 3:
        rs.append("debt/eq>3")
    return ",".join(rs)


def bin_core(s):
    """Validated bin cutoffs for max-12 core_score."""
    return 1 if s >= 10 else 2 if s >= 7 else 3 if s >= 4 else 4 if s >= 2 else 5


def eq_flag_detail(r):
    """Earnings-quality red flag for operating routes (COMPOUNDER/CYCLICAL). Returns (cap, note)."""
    lev = real_lev(r)
    if not (pd.notna(lev) and lev >= 0.25):
        return 0, ""

    def _npgp(n):
        np_ = [r.get(f"NP_P{i}", np.nan) for i in range(n)]
        rev = [r.get(f"Revenue_P{i}", np.nan) for i in range(n)]
        gpm = [r.get(f"GPM_P{i}", np.nan) for i in range(n)]
        if any(pd.isna(x) for x in np_ + rev + gpm):
            return None
        tot_np = sum(np_)
        tot_gp = sum(g * v for g, v in zip(gpm, rev))
        if tot_np <= 0:
            return None
        return np.inf if tot_gp <= 0 else tot_np / tot_gp

    cf5 = r.get("CF_OA_5Y", np.nan)
    nocash = pd.notna(cf5) and cf5 <= 0
    r8 = _npgp(8)
    if r8 is not None and r8 >= 0.65 and nocash:
        return 5, "eq:2yNP/GP≥.65+CFO5Y≤0+levered(structural non-core)"
    r4 = _npgp(4)
    if r4 is not None and r4 >= 0.90:
        return (5, "eq:TTM-NP≈GP+CFO5Y≤0+levered") if nocash else (4, "eq:TTM-NP≈GP+levered(non-core)")
    return 0, ""


def eq_flag(r):
    """Integer-returning wrapper of eq_flag_detail()."""
    return eq_flag_detail(r)[0]


def rate_securities_detail(r):
    """ICB 877x brokers/securities lens (ROE-based, capped at 2)."""
    roe = r.get("ROE_Trailing", np.nan)
    if pd.isna(roe):
        roe = r.get("ROE3Y", np.nan)
    r3 = r.get("ROE3Y", np.nan)
    if pd.isna(r3):
        r3 = roe
    ttm_np = sum(r.get(f"NP_P{i}", np.nan) for i in range(4))
    if (pd.notna(roe) and roe < 0) or (pd.notna(ttm_np) and ttm_np < 0):
        return 5, "sec: lossmaking"
    if pd.notna(roe) and roe >= 0.13 and pd.notna(r3) and r3 >= 0.11:
        return 2, "sec strong ROE"
    if pd.notna(roe) and roe >= 0.09 and pd.notna(r3) and r3 >= 0.07:
        return 3, "sec ok ROE"
    if pd.notna(roe) and roe >= 0.05:
        return 4, "sec weak ROE"
    return 5, "sec poor/trough"


def rate_insurance_detail(r):
    """ICB 853x/857x insurance lens (ROE level + 3Y smoothing)."""
    roe_tr = r.get("ROE_Trailing", np.nan)
    if pd.isna(roe_tr):
        roe_tr = r.get("ROE_Min3Y", np.nan)
    if pd.notna(roe_tr) and roe_tr < 0:
        return 5, "ins: currently lossmaking"
    r3 = r.get("ROE3Y", np.nan)
    if pd.isna(r3):
        r3 = roe_tr
    if pd.notna(roe_tr) and roe_tr >= 0.15 and pd.notna(r3) and r3 >= 0.12:
        return 1, "ins elite ROE"
    if pd.notna(roe_tr) and roe_tr >= 0.11 and pd.notna(r3) and r3 >= 0.09:
        return 2, "ins strong ROE"
    if pd.notna(roe_tr) and roe_tr >= 0.07:
        return 3, "ins ok ROE"
    if pd.notna(roe_tr):
        return 4, "ins weak ROE"
    return 4, "ins no-data"


def rate_realestate_detail(r, cfo_np, ttm_np):
    """ICB 8633 real-estate / industrial-park lens (capped at 2, floor 4 unless TTM loss)."""
    if pd.notna(ttm_np) and ttm_np < 0:
        return 5, "NP_TTM<0"
    roe_tr = r.get("ROE_Trailing", np.nan)
    roic = r.get("ROIC3Y", np.nan)
    de = real_lev(r)
    fs = r.get("FSCORE", np.nan)
    roicm = r.get("ROIC_Min3Y", np.nan)
    unearn, assets = r.get("UnearnRev_P0", np.nan), r.get("totalAsset_P0", np.nan)
    pipeline = (unearn / assets) if (pd.notna(unearn) and pd.notna(assets) and assets > 0) else np.nan
    s = (2 if (pd.notna(roe_tr) and roe_tr >= 0.18) else 1 if (pd.notna(roe_tr) and roe_tr >= 0.10) else 0)
    s += (2 if (pd.notna(roic) and roic >= 0.12) else 1 if (pd.notna(roic) and roic >= 0.07) else 0)
    s += (2 if (pd.notna(de) and de <= 0.5) else 1 if (pd.notna(de) and de <= 1.5) else 0)
    s += (1 if (pd.notna(cfo_np) and cfo_np >= 0.8) else 0)
    s += (1 if (pd.notna(fs) and fs >= 6) else 0)
    s += (1 if (pd.notna(roicm) and roicm >= 0) else 0)
    s += (1 if (pd.notna(pipeline) and pipeline >= 0.15) else 0)
    rating = 2 if s >= 6 else 3 if s >= 4 else 4
    return rating, f"RE asset-play (s{s})"


def rate_power_proxy_detail(r, ttm_np):
    """Debt-paydown lifecycle proxy from ticker_financial (D/E trajectory + TTM NP)."""
    de0 = r.get("STLTDebt_Eq_P0", np.nan)
    if pd.isna(de0):
        de0 = r.get("Debt_Eq_P0", np.nan)
    de4 = r.get("STLTDebt_Eq_P4", np.nan)
    if pd.isna(de4):
        de4 = r.get("Debt_Eq_P4", np.nan)
    if pd.notna(ttm_np) and ttm_np < 0:
        return (5 if (pd.notna(de0) and de0 > 1.0) else 4), "power-proxy DEBT_STRESS"
    if pd.isna(de0):
        return 3, "power-proxy nodata"
    if de0 <= 0.3 and (pd.isna(de4) or de0 <= de4):
        return 2, "power-proxy MATURE_YIELD"
    if pd.notna(de4) and de0 < de4 - 0.05:
        return 3, "power-proxy PRE_INFLECTION"
    if pd.notna(de4) and de0 > de4 + 0.10 and de0 > 1.0:
        return 4, "power-proxy DEBT_STRESS"
    return 3, "power-proxy other"


# ── PIT Forensic Exclusion Windows & History Overrides ──────────────────────────────────────
def parse_cleared_date(val):
    """Parse optional cleared_date (YYYY-MM-DD). Empty/NaN -> None; malformed -> ValueError."""
    if val is None or pd.isna(val):
        return None
    s = str(val).strip()
    if not s or s.lower() == "nan":
        return None
    try:
        dt = datetime.strptime(s, "%Y-%m-%d")
    except ValueError as ex:
        raise ValueError(f"cleared_date khong hop le ({s!r}) — can dinh dang YYYY-MM-DD") from ex
    return pd.Timestamp(dt)


def _parse_flag_date(val, ticker, required=True):
    if val is None or pd.isna(val) or not str(val).strip() or str(val).strip().lower() == "nan":
        if required:
            raise ValueError(f"thieu ngay `date` cho co forensic cua {ticker}")
        return None
    ts = pd.to_datetime(str(val).strip(), errors="coerce")
    if pd.isna(ts):
        raise ValueError(f"ngay `date` khong hop le ({val!r}) cho {ticker}")
    return pd.Timestamp(ts).normalize()


def load_forensic_windows(csv_path):
    """Load PIT forensic exclude windows from CSV.

    Returns {TICKER: [(flag_date, cleared_date|None, flag_type, note), ...]} sorted by flag_date.
    Missing `cleared_date` column is treated as None for backward compatibility; malformed
    `date` or `cleared_date` raises ValueError (fail-closed).
    """
    ff = pd.read_csv(csv_path)
    req_cols = {"ticker", "severity", "date"}
    missing = req_cols - set(ff.columns)
    if missing:
        raise ValueError(f"{csv_path} thieu cot bat buoc: {sorted(missing)}")
    has_cleared = "cleared_date" in ff.columns
    out = {}
    for _, r in ff.iterrows():
        sev = str(r["severity"]).strip().lower()
        if sev != "exclude":
            continue
        tk = str(r["ticker"]).strip().upper()
        if not tk or tk == "NAN":
            raise ValueError(f"{csv_path} co dong exclude thieu ticker")
        fd = _parse_flag_date(r["date"], tk, required=True)
        cd = parse_cleared_date(r["cleared_date"]) if has_cleared else None
        if cd is not None and cd < fd:
            raise ValueError(f"{csv_path}: cleared_date ({cd.date()}) < date ({fd.date()}) cho {tk}")
        ft = str(r.get("flag_type", "") or "").strip()
        nt = str(r.get("note", "") or "").strip()
        out.setdefault(tk, []).append((fd, cd, ft, nt))
    for tk in out:
        out[tk].sort(key=lambda x: (x[0], pd.Timestamp.max if x[1] is None else x[1]))
    return out


def is_forensic_excluded(windows, ticker, asof):
    """True iff `ticker` is in an active exclude window [flag_date, cleared_date) at `asof`."""
    wins = windows.get(str(ticker).strip().upper())
    if not wins:
        return False
    asof_ts = pd.Timestamp(asof).normalize()
    if pd.isna(asof_ts):
        return True  # fail-closed on invalid asof
    for w in wins:
        fd, cd = w[0], w[1]
        if fd <= asof_ts and (cd is None or asof_ts < cd):
            return True
    return False


def active_forensic_map(csv_path, asof):
    """Return {TICKER: (severity, flag_type, note)} for all rows active at `asof`.

    Active means `date <= asof` and `(cleared_date is None or asof < cleared_date)`.
    If a ticker has multiple active rows, severity `exclude` takes precedence over `watch`.
    """
    ff = pd.read_csv(csv_path)
    req_cols = {"ticker", "severity", "date"}
    missing = req_cols - set(ff.columns)
    if missing:
        raise ValueError(f"{csv_path} thieu cot bat buoc: {sorted(missing)}")
    has_cleared = "cleared_date" in ff.columns
    asof_ts = pd.Timestamp(asof).normalize()
    if pd.isna(asof_ts):
        raise ValueError(f"asof khong hop le: {asof!r}")
    out = {}
    for _, r in ff.iterrows():
        tk = str(r["ticker"]).strip().upper()
        if not tk or tk == "NAN":
            continue
        sev = str(r["severity"]).strip().lower()
        fd = _parse_flag_date(r["date"], tk, required=(sev == "exclude"))
        cd = parse_cleared_date(r["cleared_date"]) if has_cleared else None
        if fd is not None and cd is not None and cd < fd:
            raise ValueError(f"{csv_path}: cleared_date ({cd.date()}) < date ({fd.date()}) cho {tk}")
        if fd is not None and asof_ts < fd:
            continue
        if cd is not None and asof_ts >= cd:
            continue
        ft = str(r.get("flag_type", "") or "").strip()
        nt = str(r.get("note", "") or "")
        if tk not in out or (out[tk][0] != "exclude" and sev == "exclude"):
            out[tk] = (sev, ft, nt)
    return out


def apply_forensic_history_overrides(out_df, csv_path):
    """Apply PIT forensic exclude caps across ALL rows in [flag_date, cleared_date).

    Unlike the legacy single-row append (which was silently overwritten on subsequent
    quarterly releases), this caps every row inside an active window to rating=5, tier='E',
    inserts a boundary row at flag_date if missing, and — when cleared_date is set — inserts
    a restore row at cleared_date carrying the latest pre-clear fundamental rating/tier
    unless another exclude window is active on cleared_date.
    """
    windows = load_forensic_windows(csv_path)
    out = out_df.copy()
    if not len(out) or not windows:
        return out, {"tickers_capped": [], "rows_capped": 0, "boundary_rows_added": 0, "restore_rows_added": 0}

    eff_ts = pd.to_datetime(out["eff_date"], errors="raise").dt.normalize()
    out["eff_date"] = eff_ts.dt.strftime("%Y-%m-%d")

    orig = out.copy()
    orig["_eff_ts"] = eff_ts
    orig["_q_sort"] = pd.to_datetime(orig["q_time"], errors="coerce").fillna(orig["_eff_ts"])

    tickers_capped = set()
    rows_capped = 0
    boundary_rows = []
    restore_rows = []
    added_keys = set()

    for tk, wins in windows.items():
        sub_orig = orig[orig["ticker"] == tk].sort_values(["_eff_ts", "_q_sort"])
        tk_mask = out["ticker"] == tk
        for fd, cd, _, _ in wins:
            in_win = tk_mask & (eff_ts >= fd) & ((eff_ts < cd) if cd is not None else True)
            if in_win.any():
                tickers_capped.add(tk)
                changed = (out.loc[in_win, "rating"] != 5) | (out.loc[in_win, "tier"] != "E")
                rows_capped += int(changed.sum())
                out.loc[in_win, "rating"] = 5
                out.loc[in_win, "tier"] = "E"

            fd_str = fd.strftime("%Y-%m-%d")
            has_fd_row = bool((tk_mask & (eff_ts == fd)).any())
            if not has_fd_row and (tk, fd_str) not in added_keys:
                sub_le = sub_orig[sub_orig["_eff_ts"] <= fd]
                if len(sub_le):
                    rte = str(sub_le.iloc[-1]["route"])
                elif len(sub_orig):
                    rte = str(sub_orig.iloc[-1]["route"])
                else:
                    rte = "COMPOUNDER"
                boundary_rows.append({
                    "ticker": tk, "eff_date": fd_str, "q_time": fd_str, "route": rte,
                    "rating": 5, "core_score": 0, "tier": "E",
                })
                added_keys.add((tk, fd_str))
                tickers_capped.add(tk)

            if cd is not None and not is_forensic_excluded(windows, tk, cd):
                cd_str = cd.strftime("%Y-%m-%d")
                has_cd_row = bool((tk_mask & (eff_ts == cd)).any())
                sub_lt = sub_orig[sub_orig["_eff_ts"] < cd]
                if not has_cd_row and len(sub_lt) and (tk, cd_str) not in added_keys:
                    prev = sub_lt.iloc[-1]
                    restore_rows.append({
                        "ticker": tk,
                        "eff_date": cd_str,
                        "q_time": cd_str,
                        "route": str(prev["route"]),
                        "rating": int(prev["rating"]),
                        "core_score": int(prev["core_score"]),
                        "tier": str(prev["tier"]),
                    })
                    added_keys.add((tk, cd_str))

    if boundary_rows or restore_rows:
        out = pd.concat([out, pd.DataFrame(boundary_rows + restore_rows)], ignore_index=True)

    return out, {
        "tickers_capped": sorted(tickers_capped),
        "rows_capped": rows_capped,
        "boundary_rows_added": len(boundary_rows),
        "restore_rows_added": len(restore_rows),
    }
