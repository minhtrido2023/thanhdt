# -*- coding: utf-8 -*-
"""p3_eval_and_bt.py — Phase 1 Economic Convergence Triad evaluation, OOS backtest,
sector-cap S1, fair E/P S3f, sensitivities, B=2000 year-block bootstrap, DSR (N=12, N=57),
ICB vs route V_mkt comparison, and Catalyst Paper Overlay.

Reads: ../out/vp_v4.parquet, ../out/px_t1.parquet, ../out/px_last.parquet, ../out/models_v4_fit.json
Writes:
  metrics_v4.csv, triad_summary.json, bt_v4_summary.csv,
  bt_v4_monthly_<strategy>.csv, bt_v4_holdings_<strategy>.csv,
  catalyst_overlay.json, sensitivity_v4.json
"""
import json
import math
import os
import sys
import numpy as np
import pandas as pd
from scipy.stats import kurtosis, norm, skew

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.environ.get("OUT_DIR") or os.path.join(HERE, "..", "out")

SEED = 20261126
B_BOOT = 2000
NAV0 = 50e9
FEE = 0.001
HAIR_DEFAULT = 0.50
SEC_CAP = 0.10

TRIALS = [
    "DSRIM_a100",
    "DSRIM_a080",
    "DSRIM_a065",
    "R4F_only_L1",
    "R4F_only_L10",
    "V4_a100_L1",
    "V4_a080_L1",
    "V4_a065_L1",
    "V4_a080_L10",
    "V4_BAND",
    "VMKT_MULT_ICB",
    "VMKT_HED_ICB",
]
BASELINES = ["D0", "MULT_ROUTE", "N0", "EP", "BP"]
ALL_MODELS = BASELINES + TRIALS
VSTAR_MODELS = ["D0"] + TRIALS[:10]

THR_C = math.log(1.25)
THR_E = math.log(0.67)


def spearman_fast(a, b):
    """Deterministic Spearman correlation via average-rank Pearson."""
    ra = pd.Series(a).rank().to_numpy(dtype=float)
    rb = pd.Series(b).rank().to_numpy(dtype=float)
    if np.std(ra) < 1e-12 or np.std(rb) < 1e-12:
        return np.nan
    return float(np.corrcoef(ra, rb)[0, 1])


def mi_of(ym, m0):
    p = pd.Period(ym, freq="M")
    return p.year * 12 + p.month - m0


def fwd_stat(M, fn, h=36):
    d = pd.DataFrame(M)[::-1]
    r = getattr(d.rolling(h, min_periods=1), fn)()[::-1].shift(-1)
    return r.to_numpy(dtype=float)


def ic_dates(LV, EXn, S, QM, YR, lo, hi, resid=None):
    out = []
    for t in range(lo, hi + 1):
        if not QM[t]:
            continue
        m = S[t] & np.isfinite(LV[t]) & np.isfinite(EXn[t])
        if resid is not None:
            for Rm in resid:
                m &= np.isfinite(Rm[t])
        if int(m.sum()) < 30:
            continue
        x = LV[t, m]
        if resid is not None:
            Xr = np.column_stack([np.ones(int(m.sum()))] + [pd.Series(Rm[t, m]).rank().to_numpy() for Rm in resid])
            xr = pd.Series(x).rank().to_numpy()
            x = xr - Xr @ np.linalg.lstsq(Xr, xr, rcond=None)[0]
        sp = spearman_fast(x, EXn[t, m])
        if np.isfinite(sp):
            out.append((t, int(YR[t]), sp, int(m.sum())))
    return out


def boot_year_ic(icl, seed=SEED):
    if len(icl) == 0:
        return (np.nan, np.nan, np.nan, 0)
    d = pd.DataFrame(icl, columns=["t", "y", "ic", "n"])
    ys = sorted(d["y"].unique())
    by = {y: d.loc[d["y"] == y, "ic"].to_numpy() for y in ys}
    rng = np.random.RandomState(seed)
    res = np.empty(B_BOOT, dtype=float)
    for b in range(B_BOOT):
        pick = rng.choice(ys, len(ys), replace=True)
        res[b] = np.concatenate([by[y] for y in pick]).mean()
    return (float(d["ic"].mean()), float(np.percentile(res, 2.5)), float(np.percentile(res, 97.5)), int(len(ys)))


def cheap_events(LV, S, lo, hi):
    T, N = LV.shape
    ev = []
    for j in range(N):
        a = LV[:, j]
        last = -99
        for t in range(lo, hi + 1):
            if not S[t, j] or not np.isfinite(a[t]) or not (a[t] >= THR_C) or (t - last < 36):
                continue
            prev = a[max(0, t - 6):t]
            if np.any(prev >= THR_C):
                continue
            ev.append((t, j))
            last = t
    return ev


def exp_events(LV, S, lo, hi):
    T, N = LV.shape
    ev = []
    for j in range(N):
        a = LV[:, j]
        last = -99
        run = 0
        for t in range(max(0, lo - 6), hi + 1):
            run = run + 1 if (np.isfinite(a[t]) and a[t] <= THR_E) else 0
            if t >= lo and S[t, j] and run >= 6 and (t - last >= 36):
                ev.append((t, j))
                last = t
    return ev


def cheap_outcome_and_price_led(LV, LP, LMC, ev, EX36):
    """Evaluate U_hit36, U_static36, U_touch_by_fall36, and price-led convergence share."""
    T, _ = LV.shape
    hit = stat = fall = 0
    mths = []
    exs = []
    ev_rows = []
    gap_num_p = 0.0
    gap_den_tot = 0.0
    v0_shares = []

    for t, j in ev:
        w = slice(t + 1, min(T, t + 37))
        lv = LV[w, j]
        lp = LP[w, j]
        lmc = LMC[w, j]
        p0 = LP[t, j]
        mc0 = LMC[t, j]
        lv0 = LV[t, j]

        touch_up = (lv <= 0) & (lp > p0)
        touch_any = lv <= 0
        if touch_up.any():
            hit += 1
            mths.append(int(np.argmax(touch_up)) + 1)
        elif touch_any.any():
            fall += 1

        max_lp = np.nanmax(np.append(lp, -np.inf))
        is_stat = int((max_lp - p0) >= lv0)
        stat += is_stat
        exs.append(EX36[t, j])

        is_hit = int(touch_up.any())
        ev_rows.append((t, j, is_hit, is_stat))

        if touch_any.any():
            k_rel = int(np.argmax(touch_any))
            dlog_p_close = float(lp[k_rel] - p0)
            dlog_mc = float(lmc[k_rel] - mc0)
            # Total equity value V* = exp(lv) * mc -> dlog_V = (lv[k] + lmc[k]) - (lv0 + mc0)
            dlog_v = float((lv[k_rel] + lmc[k_rel]) - (lv0 + mc0))
            if np.isfinite(dlog_p_close) and np.isfinite(dlog_v):
                gap_num_p += max(0.0, dlog_p_close)
                gap_den_tot += max(0.0, dlog_p_close) + max(0.0, -dlog_v)
                v0_shares.append(float(np.clip(dlog_p_close / max(lv0, 1e-6), 0.0, 1.0)))

    n = len(ev)
    pl_gap = (gap_num_p / gap_den_tot) if gap_den_tot > 0 else np.nan
    pl_v0 = float(np.mean(v0_shares)) if v0_shares else np.nan
    pl_touch = (hit / (hit + fall)) if (hit + fall) > 0 else np.nan
    out = {
        "U_n": n,
        "U_hit36": hit / n if n else np.nan,
        "U_static36": stat / n if n else np.nan,
        "U_touch_by_fall36": fall / n if n else np.nan,
        "U_mths_med": float(np.median(mths)) if mths else np.nan,
        "U_ex36_mean": float(np.nanmean(exs)) if (n and np.isfinite(exs).any()) else np.nan,
        "price_led_share_gap": float(pl_gap) if np.isfinite(pl_gap) else np.nan,
        "price_led_share_v0": pl_v0,
        "price_led_touch_ratio": float(pl_touch) if np.isfinite(pl_touch) else np.nan,
        "n_converged": int(hit + fall),
    }
    return out, ev_rows


def exp_outcome(LP, ev, EX36, F36):
    T, _ = LP.shape
    ex = np.array([EX36[t, j] for t, j in ev], dtype=float)
    f = np.array([F36[t, j] for t, j in ev], dtype=float)
    n = len(ev)
    okx = np.isfinite(ex)
    return {
        "O_n": n,
        "O_right_rel": float((ex[okx] < 0).mean()) if okx.any() else np.nan,
        "O_right_abs": float((f[np.isfinite(f)] <= 0.10).mean()) if np.isfinite(f).any() else np.nan,
        "O_false": float((ex[okx] > 0.30).mean()) if okx.any() else np.nan,
        "O_ex36_mean": float(ex[okx].mean()) if okx.any() else np.nan,
    }


def boot_diff_panel(arr_m, arr_d0, mask, yr_grid, seed=SEED):
    """Year-block bootstrap difference (model - D0) over common valid panel mask."""
    ok = mask & np.isfinite(arr_m) & np.isfinite(arr_d0)
    if not ok.any():
        return {"diff": np.nan, "med": np.nan, "lo": np.nan, "hi": np.nan, "p_gt0": np.nan, "n": 0, "n_years": 0}
    ts, js = np.where(ok)
    yrs = yr_grid[ts]
    uy = sorted(set(yrs))
    diff_vec = arr_m[ok] - arr_d0[ok]
    pt = float(diff_vec.mean())
    if len(uy) < 2:
        return {"diff": pt, "med": pt, "lo": pt, "hi": pt, "p_gt0": float(pt > 0), "n": int(len(diff_vec)), "n_years": len(uy)}
    by = {y: diff_vec[yrs == y] for y in uy}
    rng = np.random.RandomState(seed)
    res = np.empty(B_BOOT, dtype=float)
    for b in range(B_BOOT):
        pk = rng.choice(uy, len(uy), replace=True)
        res[b] = np.concatenate([by[y] for y in pk]).mean()
    return {
        "diff": pt,
        "med": float(np.median(res)),
        "lo": float(np.percentile(res, 2.5)),
        "hi": float(np.percentile(res, 97.5)),
        "p_gt0": float((res > 0).mean()),
        "n": int(len(diff_vec)),
        "n_years": int(len(uy)),
    }


def boot_diff_events(ev_m, ev_d0, yr_arr, idx_val=2, seed=SEED):
    """Year-block bootstrap difference between two independent event lists (model - D0)."""
    if len(ev_m) == 0 or len(ev_d0) == 0:
        return {"diff": np.nan, "lo": np.nan, "hi": np.nan, "p_gt0": np.nan}
    ym_m = np.array([yr_arr[r[0]] for r in ev_m])
    vm_m = np.array([r[idx_val] for r in ev_m], dtype=float)
    ym_d = np.array([yr_arr[r[0]] for r in ev_d0])
    vm_d = np.array([r[idx_val] for r in ev_d0], dtype=float)
    uy = sorted(set(ym_m) | set(ym_d))
    pt = float(vm_m.mean() - vm_d.mean())
    if len(uy) < 2:
        return {"diff": pt, "lo": pt, "hi": pt, "p_gt0": float(pt > 0)}
    bm = {y: vm_m[ym_m == y] for y in uy}
    bd = {y: vm_d[ym_d == y] for y in uy}
    rng = np.random.RandomState(seed)
    res = np.empty(B_BOOT, dtype=float)
    for b in range(B_BOOT):
        pk = rng.choice(uy, len(uy), replace=True)
        xm = np.concatenate([bm[y] for y in pk if len(bm[y])])
        xd = np.concatenate([bd[y] for y in pk if len(bd[y])])
        res[b] = (xm.mean() if len(xm) else 0.0) - (xd.mean() if len(xd) else 0.0)
    return {
        "diff": pt,
        "lo": float(np.percentile(res, 2.5)),
        "hi": float(np.percentile(res, 97.5)),
        "p_gt0": float((res > 0).mean()),
        "n_years": int(len(uy)),
    }


def var_fe_share(LV, mask):
    """Between-ticker persistent variance share Var(ticker_mean(lv)) / Var(lv)."""
    ok = mask & np.isfinite(LV)
    if int(ok.sum()) < 10:
        return np.nan, np.nan
    ts, js = np.where(ok)
    df = pd.DataFrame({"j": js, "lv": LV[ok]})
    v_tot = float(np.var(df["lv"].to_numpy()))
    if v_tot <= 1e-12:
        return np.nan, v_tot
    tk_mean = df.groupby("j")["lv"].transform("mean").to_numpy()
    return float(np.var(tk_mean) / v_tot), v_tot


def build_bt_engine(vp):
    """Build deterministic T+1 price map and period_ret evaluator."""
    _t1 = pd.read_parquet(os.path.join(OUT, "px_t1.parquet"))
    _lg = pd.read_parquet(os.path.join(OUT, "px_last.parquet")).set_index("ticker")
    _t1["mi"] = pd.PeriodIndex(_t1["ym"], freq="M").year * 12 + pd.PeriodIndex(_t1["ym"], freq="M").month - 1
    PXM = {t: (g["mi"].to_numpy(), g["c1"].to_numpy()) for t, g in _t1.sort_values(["ticker", "mi"]).groupby("ticker")}
    LASTMI = {t: pd.Period(r.last_ym, freq="M").year * 12 + pd.Period(r.last_ym, freq="M").month - 1 for t, r in _lg.iterrows()}
    LASTCL = _lg["last_close"].to_dict()

    YMS = sorted(y for y in vp["ym"].unique() if "2014-06" <= y <= "2026-10")
    by = {ym: g.set_index("ticker") for ym, g in vp[vp["ym"].isin(YMS)].groupby("ym")}

    def _px_at(tk, m):
        a = PXM.get(tk)
        if a is None:
            return np.nan
        k = int(np.searchsorted(a[0], m, side="left"))
        return float(a[1][k]) if k < len(a[0]) else np.nan

    def period_ret(ym, tks, hair=HAIR_DEFAULT):
        p = pd.Period(ym, freq="M") + 1
        m1 = p.year * 12 + p.month - 1
        m2 = m1 + 1
        out = []
        for t in tks:
            a = _px_at(t, m1)
            a = a if (np.isfinite(a) and LASTMI.get(t, -1) >= m1) else float(by[ym]["Close"].get(t, np.nan))
            if LASTMI.get(t, -1) < m2:
                out.append(float(LASTCL[t]) * (1.0 - hair) / a - 1.0)
            else:
                out.append(_px_at(t, m2) / a - 1.0)
        return np.array(out, dtype=float)

    return YMS, by, period_ret


def run_bt(YMS, by, period_ret, weights_fn, name, cap=True, hair=HAIR_DEFAULT, save_csv=True, yms_slice=None):
    use_yms = YMS[:-1] if yms_slice is None else yms_slice
    nav = NAV0
    w_prev = pd.Series(dtype=float)
    rows = []
    hold = []
    for ym in use_yms:
        g = by[ym]
        w = weights_fn(ym, g, w_prev)
        if cap and len(w):
            lim = 0.2 * g["tv"].reindex(w.index).fillna(0.0) * 5.0 / nav
            w = np.minimum(w, lim)
        w = w[w > 1e-9]
        ix = w.index.union(w_prev.index)
        to = float((w.reindex(ix).fillna(0.0) - w_prev.reindex(ix).fillna(0.0)).abs().sum())
        r = period_ret(ym, list(w.index), hair=hair) if len(w) else np.array([], dtype=float)
        gross = float((w.to_numpy() * r).sum()) if len(w) else 0.0
        net = gross - FEE * to
        nav *= (1.0 + net)
        rows.append({"ym": ym, "ret": net, "gross": gross, "turnover": to, "n": int(len(w)), "invested": float(w.sum()), "nav": nav})
        for t, x, rr in zip(w.index, w.to_numpy(), r):
            hold.append((ym, t, float(x), float(rr)))
        w_prev = pd.Series(w.to_numpy() * (1.0 + r), index=w.index) / (1.0 + gross) if len(w) else pd.Series(dtype=float)
    m = pd.DataFrame(rows)
    if save_csv:
        m.to_csv(os.path.join(OUT, f"bt_v4_monthly_{name}.csv"), index=False)
        pd.DataFrame(hold, columns=["ym", "ticker", "w", "ret"]).to_csv(os.path.join(OUT, f"bt_v4_holdings_{name}.csv"), index=False)
    return m


def elig_mask(g, floor=1e9, gate=True):
    e = g["in_universe"].to_numpy(dtype=bool) & (g["tv"].fillna(0.0).to_numpy(dtype=float) >= floor) & (~g["forensic_excl_pit"].fillna(False).to_numpy(dtype=bool))
    if gate == "deadin":
        return e & ((g["rating"].to_numpy(dtype=float) <= 3) | (g["src"].to_numpy() == "VND"))
    if gate:
        return e & (g["rating"].to_numpy(dtype=float) <= 3)
    return e


def apply_seccap(w, g, cap_val=SEC_CAP):
    """Cap total weight per ICB4 sector at cap_val (excess stays in 0% cash)."""
    if len(w) == 0:
        return w
    sec = g["icb4"].reindex(w.index)
    sec = sec.where(sec.notna(), ["_NONE_" + t for t in w.index])
    sec_sum = w.groupby(sec).transform("sum")
    scale = np.where(sec_sum > cap_val, cap_val / sec_sum, 1.0)
    return w * scale


def make_s1(col, floor=1e9, gate=True, seccap=None):
    state = {"held": set()}

    def fn(ym, g, w_prev):
        e = pd.Series(elig_mask(g, floor, gate), index=g.index)
        lv = g[col]
        stay = [t for t in state["held"] if t in g.index and bool(e.get(t, False)) and np.isfinite(lv.get(t, np.nan)) and lv.get(t, np.nan) >= 0.0]
        new = list(g.index[e & (lv >= THR_C)])
        h = sorted(set(stay) | set(new))
        state["held"] = set(h)
        if not h:
            return pd.Series(dtype=float)
        w = pd.Series(1.0 / len(h), index=h, dtype=float)
        if seccap is not None:
            w = apply_seccap(w, g, seccap)
        return w

    return fn


def make_ew(floor=1e9, gate=False):
    def fn(ym, g, w_prev):
        e = elig_mask(g, floor, gate)
        h = list(g.index[e])
        return pd.Series(1.0 / len(h), index=h, dtype=float) if h else pd.Series(dtype=float)

    return fn


def make_s3f(n_by_ym, floor=1e9, gate=True):
    state = {"held": set()}

    def fn(ym, g, w_prev):
        n = int(n_by_ym.get(ym, 0))
        e = elig_mask(g, floor, gate) & g["ep"].notna().to_numpy(dtype=bool)
        if n == 0 or int(e.sum()) == 0:
            state["held"] = set()
            return pd.Series(dtype=float)
        rk = g.loc[e, "ep"].sort_values(ascending=False)
        top2 = set(rk.index[: 2 * n])
        keep = [t for t in rk.index if t in state["held"] and t in top2][:n]
        for t in rk.index:
            if len(keep) >= n:
                break
            if t not in keep:
                keep.append(t)
        state["held"] = set(keep)
        return pd.Series(1.0 / len(keep), index=keep, dtype=float)

    return fn


def bt_stats(m, a=None, b=None):
    x = m if a is None else m[(m["ym"] >= a) & (m["ym"] <= b)]
    if len(x) == 0:
        return {}
    yrs = len(x) / 12.0
    tot = float(np.prod(1.0 + x["ret"].to_numpy()))
    nav = np.cumprod(1.0 + x["ret"].to_numpy())
    dd = float((nav / np.maximum.accumulate(np.concatenate([[1.0], nav]))[1:] - 1.0).min())
    sd = float(x["ret"].std())
    sh = float(x["ret"].mean() / sd * math.sqrt(12)) if sd > 1e-12 else 0.0
    return {
        "cagr": tot ** (1.0 / yrs) - 1.0,
        "sharpe": sh,
        "maxdd": dd,
        "n": float(x["n"].mean()),
        "turnover": float(x["turnover"].mean()),
        "invested": float(x["invested"].mean()),
    }


def boot_cagr_diff(ra, rb, a=None, b=None, seed=SEED):
    """Year-block bootstrap of CAGR(ra) - CAGR(rb)."""
    s1 = ra.set_index("ym")["ret"]
    s2 = rb.set_index("ym")["ret"]
    ix = sorted(s1.index.intersection(s2.index))
    if a is not None:
        ix = [y for y in ix if a <= y <= b]
    if len(ix) == 0:
        return {}
    v1, v2 = s1.loc[ix].to_numpy(), s2.loc[ix].to_numpy()
    yrs = np.array([y[:4] for y in ix])
    uy = sorted(set(yrs))
    by1 = {y: v1[yrs == y] for y in uy}
    by2 = {y: v2[yrs == y] for y in uy}
    pt = float((np.prod(1.0 + v1) ** (12.0 / len(v1)) - 1.0) - (np.prod(1.0 + v2) ** (12.0 / len(v2)) - 1.0))
    rng = np.random.RandomState(seed)
    d = np.empty(B_BOOT, dtype=float)
    for i in range(B_BOOT):
        pk = rng.choice(uy, len(uy), replace=True)
        xa = np.concatenate([by1[y] for y in pk])
        xb = np.concatenate([by2[y] for y in pk])
        d[i] = (np.prod(1.0 + xa) ** (12.0 / len(xa)) - 1.0) - (np.prod(1.0 + xb) ** (12.0 / len(xb)) - 1.0)
    return {
        "diff_pp": round(100.0 * pt, 2),
        "med_pp": round(100.0 * float(np.median(d)), 2),
        "ci95_pp": [round(100.0 * float(np.percentile(d, 2.5)), 2), round(100.0 * float(np.percentile(d, 97.5)), 2)],
        "p_gt0": round(float((d > 0).mean()), 4),
        "n_months": int(len(ix)),
        "n_years": int(len(uy)),
    }


def dsr_calc(ret, sh_trials, N_tr):
    ret = np.asarray(ret, dtype=float)
    sd = float(np.std(ret, ddof=1))
    if sd <= 1e-12:
        return 0.0, 0.0
    sr = float(np.mean(ret) / sd)
    T = len(ret)
    v = float(np.nanvar(np.array(sh_trials, dtype=float) / math.sqrt(12.0)))
    if v <= 1e-16:
        return float(norm.cdf(sr * math.sqrt(T - 1))), 0.0
    emc = 0.5772156649
    sr0 = math.sqrt(v) * ((1.0 - emc) * norm.ppf(1.0 - 1.0 / N_tr) + emc * norm.ppf(1.0 - 1.0 / (N_tr * math.e)))
    g3 = float(skew(ret))
    g4 = float(kurtosis(ret, fisher=False))
    denom = math.sqrt(max(1.0 - g3 * sr + (g4 - 1.0) / 4.0 * sr * sr, 1e-12))
    return float(norm.cdf((sr - sr0) * math.sqrt(T - 1) / denom)), float(sr0 * math.sqrt(12.0))


def run():
    vp = pd.read_parquet(os.path.join(OUT, "vp_v4.parquet")).sort_values(["ticker", "mi"], kind="mergesort").reset_index(drop=True)
    vp["lv_EP"] = vp["ep"].to_numpy(dtype=float)
    vp["lv_BP"] = np.where(vp["bp"].to_numpy(dtype=float) > 0, np.log(vp["bp"].where(vp["bp"] > 0).to_numpy(dtype=float)), np.nan)

    # -------- 0. D0 Sanity Check --------
    YMS, by, period_ret = build_bt_engine(vp)
    m_d0 = run_bt(YMS, by, period_ret, make_s1("lv_D0", 1e9, True), "S1_D0_f1", save_csv=True)
    d0_bt_all = bt_stats(m_d0)
    u2014 = vp[vp["in_universe"] & (vp["ym"] >= "2014-01") & vp["lv_D0"].notna()]
    d0_tk_mean = u2014.groupby("ticker")["lv_D0"].transform("mean").to_numpy()
    d0_fe_share = float(np.var(d0_tk_mean) / np.var(u2014["lv_D0"].to_numpy()))
    print(f"[D0 SANITY] S1_D0_f1 ALL CAGR = {d0_bt_all['cagr']*100:.2f}% | D0 between-ticker var share = {d0_fe_share*100:.2f}%")
    if not (0.11 <= d0_bt_all["cagr"] <= 0.18 and 0.45 <= d0_fe_share <= 0.58):
        raise RuntimeError(f"D0 sanity check FAILED: CAGR={d0_bt_all['cagr']:.4f}, var_fe={d0_fe_share:.4f}")

    # -------- Dense Panel Matrices for Triad Metrics 1-3 --------
    tks = sorted(vp["ticker"].unique())
    tid = {t: i for i, t in enumerate(tks)}
    m0 = int(vp["mi"].min())
    T = int(vp["mi"].max()) - m0 + 1
    N = len(tks)
    ri = (vp["mi"].to_numpy() - m0)
    ci = vp["ticker"].map(tid).to_numpy()

    def dense(vals, fill=np.nan, dtype=float):
        M = np.full((T, N), fill, dtype=dtype)
        M[ri, ci] = vals
        return M

    LP = dense(np.log(vp["Close"].to_numpy(dtype=float)))
    LMC = dense(np.log(vp["mc"].to_numpy(dtype=float)))
    IU = dense(vp["in_universe"].to_numpy(dtype=bool), False, bool)
    QM = np.array([((m0 + t - 1) % 12 + 1) in (3, 6, 9, 12) for t in range(T)])
    YR = np.array([(m0 + t - 1) // 12 for t in range(T)])
    YR_GRID = YR

    T_IS0 = mi_of("2014-01", m0)
    T_IS1 = mi_of("2020-12", m0)
    T_OOS0 = T_IS1 + 1  # 2021-01
    T_OOS_36 = mi_of("2023-10", m0)
    T_OOS_48 = mi_of("2022-10", m0)
    T_OOS_60 = mi_of("2021-10", m0)
    T_END = mi_of("2026-10", m0)

    ERA_BOUNDS = {
        "IS": {"full": (T_IS0, T_IS1), "h12": (T_IS0, T_IS1), "h24": (T_IS0, T_IS1), "h36": (T_IS0, T_IS1), "h48": (T_IS0, T_IS1), "h60": (T_IS0, T_IS1)},
        "OOS": {"full": (T_OOS0, T_END), "h12": (T_OOS0, mi_of("2025-10", m0)), "h24": (T_OOS0, mi_of("2024-10", m0)), "h36": (T_OOS0, T_OOS_36), "h48": (T_OOS0, T_OOS_48), "h60": (T_OOS0, T_OOS_60)},
    }

    F = {h: dense(vp[f"fwd{h}_h50"].to_numpy(dtype=float)) for h in (12, 24, 36, 48, 60)}
    EX = {}
    for h, f in F.items():
        vals = np.where(IU, np.exp(f), np.nan)
        has_obs = np.isfinite(vals).any(axis=1)
        bm = np.full(T, np.nan, dtype=float)
        if has_obs.any():
            bm[has_obs] = np.log(np.nanmean(vals[has_obs], axis=1))
        EX[h] = f - bm[:, None]

    LVS = {m: dense(vp[f"lv_{m}"].to_numpy(dtype=float)) for m in ALL_MODELS}
    EPd = dense(vp["ep"].to_numpy(dtype=float))
    BPd = dense(vp["lv_BP"].to_numpy(dtype=float))
    SZd = dense(np.log(vp["mc"].to_numpy(dtype=float)))
    RQd = dense(vp["roe_tc5"].to_numpy(dtype=float))
    NMd = dense(vp["npm_med5"].to_numpy(dtype=float))
    R4F_L1d = dense(vp["r4f_L1"].to_numpy(dtype=float))
    R4F_L10d = dense(vp["r4f_L10"].to_numpy(dtype=float))
    R4F_BANDd = dense(vp["r4f_band"].to_numpy(dtype=float))

    def r_matrix_for(mname):
        if mname in ("R4F_only_L1", "V4_a100_L1", "V4_a080_L1", "V4_a065_L1"):
            return R4F_L1d
        if mname in ("R4F_only_L10", "V4_a080_L10"):
            return R4F_L10d
        if mname == "V4_BAND":
            return R4F_BANDd
        return np.full((T, N), 0.1225, dtype=float)

    # Precompute D0 cheap events per era for paired bootstrap
    d0_cheap_ev = {}
    for era in ("IS", "OOS"):
        lo36, hi36 = ERA_BOUNDS[era]["h36"]
        ev_d0 = cheap_events(LVS["D0"], IU, lo36, hi36)
        _, ev_rows_d0 = cheap_outcome_and_price_led(LVS["D0"], LP, LMC, ev_d0, EX[36])
        d0_cheap_ev[era] = ev_rows_d0

    metrics_rows = []
    triad_summary = {"d0_sanity": {"S1_D0_f1_all_cagr": d0_bt_all["cagr"], "D0_var_fe_share_2014plus": d0_fe_share}, "models": {}}

    for mname in ALL_MODELS:
        LV = LVS[mname]
        is_rank_only = mname in ("EP", "BP")
        Rm = r_matrix_for(mname)
        triad_summary["models"][mname] = {}

        # Between-ticker persistent variance share across ALL (2014+)
        m_all = np.zeros_like(IU)
        m_all[T_IS0 : T_END + 1] = IU[T_IS0 : T_END + 1]
        fe_all, var_all = var_fe_share(LV, m_all)
        triad_summary["models"][mname]["ALL_2014plus"] = {"var_fe_share": fe_all, "var_lv": var_all}

        for era in ("IS", "OOS"):
            b = ERA_BOUNDS[era]
            lo_full, hi_full = b["full"]
            lo36, hi36 = b["h36"]
            lo48, hi48 = b["h48"]
            lo60, hi60 = b["h60"]

            m_full = np.zeros_like(IU)
            m_full[lo_full : hi_full + 1] = IU[lo_full : hi_full + 1]
            m36 = np.zeros_like(IU)
            m36[lo36 : hi36 + 1] = IU[lo36 : hi36 + 1]
            m48 = np.zeros_like(IU)
            m48[lo48 : hi48 + 1] = IU[lo48 : hi48 + 1]
            m60 = np.zeros_like(IU)
            m60[lo60 : hi60 + 1] = IU[lo60 : hi60 + 1]

            row = {"model": mname, "era": era}
            row["n_rows"] = int((m_full & np.isfinite(LV)).sum())
            row["coverage"] = float((m_full & np.isfinite(LV)).sum() / max(int(m_full.sum()), 1))

            # ICs across 12/24/36/48/60
            for h in (12, 24, 36, 48, 60):
                lo_h, hi_h = b[f"h{h}"]
                icl = ic_dates(LV, EX[h], IU, QM, YR, lo_h, hi_h)
                mu, lo_c, hi_c, ny = boot_year_ic(icl)
                row[f"ic{h}"] = mu
                row[f"ic{h}_lo"] = lo_c
                row[f"ic{h}_hi"] = hi_c
            icr = ic_dates(LV, EX[36], IU, QM, YR, lo36, hi36, resid=[EPd, BPd, SZd])
            row["ic36_resid"], row["ic36_resid_lo"], row["ic36_resid_hi"], _ = boot_year_ic(icr)
            icr2 = ic_dates(LV, EX[36], IU, QM, YR, lo36, hi36, resid=[EPd, BPd, SZd, RQd, NMd])
            row["ic36_resid2"], row["ic36_resid2_lo"], row["ic36_resid2_hi"], _ = boot_year_ic(icr2)

            if not is_rank_only:
                # 1. Total-Return Convergence
                tr36_mat = np.exp(F[36] - LV)
                tr48_mat = np.exp(F[48] - LV)
                tr60_mat = np.exp(F[60] - LV)
                d0_tr36_mat = np.exp(F[36] - LVS["D0"])
                d0_tr60_mat = np.exp(F[60] - LVS["D0"])

                in36 = ((tr36_mat >= 0.90) & (tr36_mat <= 1.10)).astype(float)
                in36[~(m36 & np.isfinite(tr36_mat))] = np.nan
                d0_in36 = ((d0_tr36_mat >= 0.90) & (d0_tr36_mat <= 1.10)).astype(float)
                d0_in36[~(m36 & np.isfinite(d0_tr36_mat))] = np.nan

                in60 = ((tr60_mat >= 0.90) & (tr60_mat <= 1.10)).astype(float)
                in60[~(m60 & np.isfinite(tr60_mat))] = np.nan
                d0_in60 = ((d0_tr60_mat >= 0.90) & (d0_tr60_mat <= 1.10)).astype(float)
                d0_in60[~(m60 & np.isfinite(d0_tr60_mat))] = np.nan

                in48 = ((tr48_mat >= 0.90) & (tr48_mat <= 1.10)).astype(float)
                in48[~(m48 & np.isfinite(tr48_mat))] = np.nan

                # Discounted TR band diagnostic: (P+Div) / (V* * (1+r)^(h/12))
                disc36_mat = tr36_mat / ((1.0 + Rm) ** 3.0)
                disc60_mat = tr60_mat / ((1.0 + Rm) ** 5.0)

                ok36 = m36 & np.isfinite(tr36_mat)
                ok48 = m48 & np.isfinite(tr48_mat)
                ok60 = m60 & np.isfinite(tr60_mat)
                row["tr_band_hit36"] = float(np.nanmean(in36[ok36])) if ok36.any() else np.nan
                row["tr_band_hit48"] = float(np.nanmean(in48[ok48])) if ok48.any() else np.nan
                row["tr_band_hit60"] = float(np.nanmean(in60[ok60])) if ok60.any() else np.nan
                row["tr_disc_band_hit36"] = float(((disc36_mat[ok36] >= 0.90) & (disc36_mat[ok36] <= 1.10)).mean()) if ok36.any() else np.nan
                row["tr_disc_band_hit60"] = float(((disc60_mat[ok60] >= 0.90) & (disc60_mat[ok60] <= 1.10)).mean()) if ok60.any() else np.nan
                row["tr_log_mae36"] = float(np.abs(F[36][ok36] - LV[ok36]).mean()) if ok36.any() else np.nan
                row["tr_log_mae60"] = float(np.abs(F[60][ok60] - LV[ok60]).mean()) if ok60.any() else np.nan

                b36 = boot_diff_panel(in36, d0_in36, m36, YR_GRID)
                b60 = boot_diff_panel(in60, d0_in60, m60, YR_GRID)
                row["tr36_diff_D0"] = b36["diff"]
                row["tr36_diff_D0_lo"] = b36["lo"]
                row["tr36_diff_D0_hi"] = b36["hi"]
                row["tr60_diff_D0"] = b60["diff"]
                row["tr60_diff_D0_lo"] = b60["lo"]
                row["tr60_diff_D0_hi"] = b60["hi"]

                ev_c = cheap_events(LV, IU, lo36, hi36)
                co, ev_rows = cheap_outcome_and_price_led(LV, LP, LMC, ev_c, EX[36])
                row.update(co)
                bu = boot_diff_events(ev_rows, d0_cheap_ev[era], YR, idx_val=2)
                bs = boot_diff_events(ev_rows, d0_cheap_ev[era], YR, idx_val=3)
                row["U_hit36_diff_D0"] = bu["diff"]
                row["U_hit36_diff_D0_lo"] = bu["lo"]
                row["U_hit36_diff_D0_hi"] = bu["hi"]
                row["U_static36_diff_D0"] = bs["diff"]
                row["U_static36_diff_D0_lo"] = bs["lo"]
                row["U_static36_diff_D0_hi"] = bs["hi"]

                ev_e = exp_events(LV, IU, lo36, hi36)
                row.update(exp_outcome(LP, ev_e, EX[36], F[36]))

                # 2. Price-led convergence & Anti-Drift Corr(dlog V*, dlog P) at 3M and 12M
                LV_tot = LV + LMC
                for lag, ltag in ((3, "3m"), (12, "12m")):
                    dv = LV_tot[lag:] - LV_tot[:-lag]
                    dp_cl = LP[lag:] - LP[:-lag]
                    dp_mc = LMC[lag:] - LMC[:-lag]
                    mk_lag = m_full[lag:] & IU[:-lag] & np.isfinite(dv) & np.isfinite(dp_cl) & np.isfinite(dp_mc)
                    row[f"corr_dlogV_dlogP_{ltag}"] = float(np.corrcoef(dv[mk_lag], dp_cl[mk_lag])[0, 1]) if int(mk_lag.sum()) > 30 else np.nan
                    row[f"corr_dlogV_dlogMC_{ltag}"] = float(np.corrcoef(dv[mk_lag], dp_mc[mk_lag])[0, 1]) if int(mk_lag.sum()) > 30 else np.nan

                # 3. Between-ticker persistent variance share
                fe_era, var_era = var_fe_share(LV, m_full)
                row["var_fe_share"] = fe_era
                row["var_lv"] = var_era
                row["var_fe_share_2014plus"] = fe_all
                row["share_exp"] = float((LV[m_full & np.isfinite(LV)] < 0).mean()) if row["n_rows"] else np.nan
                row["share_cheap"] = float((LV[m_full & np.isfinite(LV)] >= THR_C).mean()) if row["n_rows"] else np.nan
                row["iqr"] = float(np.subtract(*np.nanpercentile(LV[m_full & np.isfinite(LV)], [75, 25]))) if row["n_rows"] else np.nan

                triad_summary["models"][mname][era] = {
                    k: row[k]
                    for k in (
                        "tr_band_hit36", "tr_band_hit60", "tr36_diff_D0", "tr36_diff_D0_lo", "tr36_diff_D0_hi",
                        "tr60_diff_D0", "tr60_diff_D0_lo", "tr60_diff_D0_hi",
                        "U_hit36", "U_static36", "U_hit36_diff_D0", "U_hit36_diff_D0_lo", "U_hit36_diff_D0_hi",
                        "price_led_share_gap", "price_led_share_v0", "price_led_touch_ratio",
                        "corr_dlogV_dlogP_3m", "corr_dlogV_dlogP_12m", "corr_dlogV_dlogMC_3m", "corr_dlogV_dlogMC_12m",
                        "var_fe_share", "var_lv", "ic36", "ic36_resid", "ic36_resid2",
                    )
                }

            metrics_rows.append(row)

    met_df = pd.DataFrame(metrics_rows)
    met_df.to_csv(os.path.join(OUT, "metrics_v4.csv"), index=False)

    # -------- (V_mkt / V*) x (P / V_mkt) Decomposition & VMKT_MULT_ICB vs MULT_ROUTE --------
    decomp = {}
    for era in ("IS", "OOS"):
        lo_full, hi_full = ERA_BOUNDS[era]["full"]
        lo36, hi36 = ERA_BOUNDS[era]["h36"]
        m_full = np.zeros_like(IU)
        m_full[lo_full : hi_full + 1] = IU[lo_full : hi_full + 1]
        decomp[era] = {}
        for vstar_nm in ("D0", "DSRIM_a080", "V4_a080_L1", "V4_a100_L1", "V4_BAND"):
            decomp[era][vstar_nm] = {}
            for vmkt_nm in ("VMKT_MULT_ICB", "VMKT_HED_ICB"):
                mk = m_full & np.isfinite(LVS[vstar_nm]) & np.isfinite(LVS[vmkt_nm])
                p_over_vs = -LVS[vstar_nm]
                vmkt_over_vs = LVS[vmkt_nm] - LVS[vstar_nm]
                p_over_vmkt = -LVS[vmkt_nm]
                fe_vs, v_vs = var_fe_share(p_over_vs, mk)
                fe_reg, v_reg = var_fe_share(vmkt_over_vs, mk)
                fe_mis, v_mis = var_fe_share(p_over_vmkt, mk)
                ic_reg = boot_year_ic(ic_dates(vmkt_over_vs, EX[36], IU, QM, YR, lo36, hi36))[0]
                ic_mis = boot_year_ic(ic_dates(-p_over_vmkt, EX[36], IU, QM, YR, lo36, hi36))[0]
                decomp[era][vstar_nm][vmkt_nm] = {
                    "n": int(mk.sum()),
                    "var_ln_P_over_Vstar": v_vs,
                    "var_ln_Vmkt_over_Vstar": v_reg,
                    "var_ln_P_over_Vmkt": v_mis,
                    "cov_2x": float(v_vs - v_reg - v_mis),
                    "fe_share_P_over_Vstar": fe_vs,
                    "fe_share_Vmkt_over_Vstar": fe_reg,
                    "fe_share_P_over_Vmkt": fe_mis,
                    "ic36_Vmkt_over_Vstar": ic_reg,
                    "ic36_Vmkt_over_P": ic_mis,
                }
    triad_summary["vmkt_decomposition"] = decomp

    # VMKT_MULT_ICB vs MULT_ROUTE cross-sectional fit
    icb_vs_route = {}
    for era in ("IS", "OOS"):
        lo_full, hi_full = ERA_BOUNDS[era]["full"]
        m_full = np.zeros_like(IU)
        m_full[lo_full : hi_full + 1] = IU[lo_full : hi_full + 1]
        icb_vs_route[era] = {}
        for mnm in ("MULT_ROUTE", "VMKT_MULT_ICB", "VMKT_HED_ICB"):
            mk = m_full & np.isfinite(LVS[mnm]) & np.isfinite(BPd)
            lpb_actual = -BPd[mk]
            lpb_pred = LVS[mnm][mk] + lpb_actual
            err = LVS[mnm][mk]  # ln(V_mkt / P)
            ss_res = float(np.sum(err ** 2))
            ss_tot = float(np.sum((lpb_actual - lpb_actual.mean()) ** 2))
            fe_s, v_err = var_fe_share(LVS[mnm], mk)
            icb_vs_route[era][mnm] = {
                "n": int(mk.sum()),
                "cs_r2_lnPB": float(1.0 - ss_res / ss_tot) if ss_tot > 0 else np.nan,
                "rmse_lnP": float(np.sqrt(np.mean(err ** 2))),
                "mae_lnP": float(np.mean(np.abs(err))),
                "var_fe_share": fe_s,
                "ic12": float(met_df.loc[(met_df["model"] == mnm) & (met_df["era"] == era), "ic12"].iloc[0]),
                "ic36": float(met_df.loc[(met_df["model"] == mnm) & (met_df["era"] == era), "ic36"].iloc[0]),
            }
    triad_summary["vmkt_icb_vs_route"] = icb_vs_route

    # -------- 4. Portfolio OOS Backtests + Sector Cap + Fair E/P + DSR --------
    RUNS = {}

    def add_bt(name, fn, cap=True, hair=HAIR_DEFAULT, save_csv=True):
        RUNS[name] = run_bt(YMS, by, period_ret, fn, name, cap=cap, hair=hair, save_csv=save_csv)
        return RUNS[name]

    RUNS["S1_D0_f1"] = m_d0
    add_bt("S1_D0_f1_seccap10", make_s1("lv_D0", 1e9, True, seccap=SEC_CAP))
    add_bt("EW_f0", make_ew(0.0, False))
    add_bt("EW_f1", make_ew(1e9, False))
    add_bt("EW_f5", make_ew(5e9, False))
    add_bt("EW_f1_deadin", make_ew(1e9, "deadin"))

    for t in TRIALS:
        add_bt(f"S1_{t}_f1", make_s1(f"lv_{t}", 1e9, True))
        add_bt(f"S1_{t}_f1_seccap10", make_s1(f"lv_{t}", 1e9, True, seccap=SEC_CAP))

    # Fair E/P matched-N S3f controls
    add_bt("S3f_D0_f1", make_s3f(RUNS["S1_D0_f1"].set_index("ym")["n"].to_dict(), 1e9, True))
    for t in ("DSRIM_a100", "DSRIM_a080", "R4F_only_L1", "V4_a100_L1", "V4_a080_L1", "V4_a065_L1", "V4_a080_L10", "V4_BAND"):
        add_bt(f"S3f_{t}_f1", make_s3f(RUNS[f"S1_{t}_f1"].set_index("ym")["n"].to_dict(), 1e9, True))

    # Summary table bt_v4_summary.csv
    bt_rows = []
    for k, m in RUNS.items():
        for era, (a, b) in {"ALL": (None, None), "IS": ("2014-06", "2020-12"), "OOS": ("2021-01", "2026-09")}.items():
            bt_rows.append({"strategy": k, "era": era, **bt_stats(m, a, b)})
    bt_df = pd.DataFrame(bt_rows)
    bt_df.to_csv(os.path.join(OUT, "bt_v4_summary.csv"), index=False)

    # Bootstrap CIs & DSR across all 12 trials (N=12 and N=57)
    trial_s1_names = [f"S1_{t}_f1" for t in TRIALS]
    ew_m = RUNS["EW_f1"]
    d0_m = RUNS["S1_D0_f1"]
    s3_d0 = RUNS["S3f_D0_f1"]

    sh_all_abs = [bt_stats(RUNS[k])["sharpe"] for k in trial_s1_names]
    sh_oos_abs = [bt_stats(RUNS[k], "2021-01", "2026-09")["sharpe"] for k in trial_s1_names]
    sh_all_act = [((RUNS[k]["ret"] - ew_m["ret"]).mean() / (RUNS[k]["ret"] - ew_m["ret"]).std() * math.sqrt(12)) for k in trial_s1_names]
    m_oos_ew = ew_m[ew_m["ym"] >= "2021-01"]["ret"].to_numpy()
    sh_oos_act = []
    for k in trial_s1_names:
        act_o = RUNS[k][RUNS[k]["ym"] >= "2021-01"]["ret"].to_numpy() - m_oos_ew
        sh_oos_act.append(float(act_o.mean() / act_o.std() * math.sqrt(12)))

    bt_boot = {}
    dsr_out = {}
    for nm in ["S1_D0_f1", "S1_D0_f1_seccap10"] + trial_s1_names + [f"S1_{t}_f1_seccap10" for t in TRIALS]:
        m = RUNS[nm]
        base_t = nm.replace("S1_", "").replace("_f1_seccap10", "").replace("_f1", "")
        s3_match = RUNS.get(f"S3f_{base_t}_f1", s3_d0)
        bt_boot[nm] = {
            "ALL_vs_D0": boot_cagr_diff(m, d0_m),
            "OOS_vs_D0": boot_cagr_diff(m, d0_m, "2021-01", "2026-09"),
            "ALL_vs_S3f": boot_cagr_diff(m, s3_match),
            "OOS_vs_S3f": boot_cagr_diff(m, s3_match, "2021-01", "2026-09"),
            "ALL_vs_EW": boot_cagr_diff(m, ew_m),
            "OOS_vs_EW": boot_cagr_diff(m, ew_m, "2021-01", "2026-09"),
        }
        act_all = (m["ret"] - ew_m["ret"]).to_numpy()
        act_oos = m[m["ym"] >= "2021-01"]["ret"].to_numpy() - m_oos_ew
        ret_oos = m[m["ym"] >= "2021-01"]["ret"].to_numpy()
        dsr_out[nm] = {
            "ALL_dsr_abs_N12": dsr_calc(m["ret"].to_numpy(), sh_all_abs, 12)[0],
            "ALL_dsr_abs_N57": dsr_calc(m["ret"].to_numpy(), sh_all_abs, 57)[0],
            "ALL_dsr_act_EW_N12": dsr_calc(act_all, sh_all_act, 12)[0],
            "ALL_dsr_act_EW_N57": dsr_calc(act_all, sh_all_act, 57)[0],
            "OOS_dsr_abs_N12": dsr_calc(ret_oos, sh_oos_abs, 12)[0],
            "OOS_dsr_abs_N57": dsr_calc(ret_oos, sh_oos_abs, 57)[0],
            "OOS_dsr_act_EW_N12": dsr_calc(act_oos, sh_oos_act, 12)[0],
            "OOS_dsr_act_EW_N57": dsr_calc(act_oos, sh_oos_act, 57)[0],
        }
    triad_summary["bt_bootstrap"] = bt_boot
    triad_summary["dsr"] = dsr_out

    # -------- Sensitivity Matrix (H=0%/50%/99%, floor=0/1B/5B, deadin) --------
    sens = {"haircut": {}, "floor": {}, "deadin": {}}
    sens_models = ("D0", "DSRIM_a080", "R4F_only_L1", "V4_a100_L1", "V4_a080_L1", "V4_BAND")
    for h_val, h_tag in ((0.0, "h0"), (0.50, "h50"), (0.99, "h99")):
        sens["haircut"][h_tag] = {}
        ew_h = run_bt(YMS, by, period_ret, make_ew(1e9, False), f"_sens_ew_{h_tag}", hair=h_val, save_csv=False)
        sens["haircut"][h_tag]["EW_f1"] = {"ALL": bt_stats(ew_h), "OOS": bt_stats(ew_h, "2021-01", "2026-09")}
        for sm in sens_models:
            mh = run_bt(YMS, by, period_ret, make_s1(f"lv_{sm}", 1e9, True), f"_sens_{sm}_{h_tag}", hair=h_val, save_csv=False)
            sens["haircut"][h_tag][sm] = {"ALL": bt_stats(mh), "OOS": bt_stats(mh, "2021-01", "2026-09")}

    for fl_val, fl_tag in ((0.0, "f0"), (1e9, "f1"), (5e9, "f5")):
        sens["floor"][fl_tag] = {}
        ew_f = RUNS[f"EW_{fl_tag}"]
        sens["floor"][fl_tag]["EW"] = {"ALL": bt_stats(ew_f), "OOS": bt_stats(ew_f, "2021-01", "2026-09")}
        for sm in sens_models:
            mf = run_bt(YMS, by, period_ret, make_s1(f"lv_{sm}", fl_val, True), f"_sens_{sm}_{fl_tag}", save_csv=False)
            s3_f = run_bt(YMS, by, period_ret, make_s3f(mf.set_index("ym")["n"].to_dict(), fl_val, True), f"_sens_s3_{sm}_{fl_tag}", save_csv=False)
            sens["floor"][fl_tag][sm] = {"ALL": bt_stats(mf), "OOS": bt_stats(mf, "2021-01", "2026-09"), "S3f_OOS": bt_stats(s3_f, "2021-01", "2026-09")}

    sens["deadin"]["EW_f1_deadin"] = {"ALL": bt_stats(RUNS["EW_f1_deadin"]), "OOS": bt_stats(RUNS["EW_f1_deadin"], "2021-01", "2026-09")}
    for sm in sens_models:
        md = run_bt(YMS, by, period_ret, make_s1(f"lv_{sm}", 1e9, "deadin"), f"_sens_{sm}_deadin", save_csv=False)
        s3d = run_bt(YMS, by, period_ret, make_s3f(md.set_index("ym")["n"].to_dict(), 1e9, "deadin"), f"_sens_s3_{sm}_deadin", save_csv=False)
        sens["deadin"][sm] = {"ALL": bt_stats(md), "OOS": bt_stats(md, "2021-01", "2026-09"), "S3f_OOS": bt_stats(s3d, "2021-01", "2026-09")}

    with open(os.path.join(OUT, "sensitivity_v4.json"), "w", encoding="utf-8") as fh:
        json.dump(sens, fh, ensure_ascii=False, indent=1, default=float)

    # -------- Catalyst Paper Overlay on OOS (2021-01+) --------
    oos_u = vp[vp["in_universe"] & (vp["ym"] >= "2021-01") & (vp["ym"] <= "2026-09")].copy()
    oos_u["cat_hi52"] = oos_u["hi52"] >= -0.05
    oos_u["cat_cfo"] = (oos_u["cfo_ttm"] > 0) & (oos_u["cfo_ttm"] > oos_u["np_ttm"]) & (oos_u["revg"] > 0.10)
    oos_u["cat_on"] = oos_u["cat_hi52"].fillna(False) | oos_u["cat_cfo"].fillna(False)

    overlay_res = {"oos_buckets": {}, "oos_portfolios": {}}
    elig_oos = oos_u["in_universe"] & (oos_u["tv"].fillna(0.0) >= 1e9) & (oos_u["rating"] <= 3) & (~oos_u["forensic_excl_pit"])
    ew_oos12 = oos_u[oos_u["ym"] <= "2025-10"].groupby("ym")["fwd12_h50"].mean()
    ew_oos36 = oos_u[oos_u["ym"] <= "2023-10"].groupby("ym")["fwd36_h50"].mean()
    oos_u["ex12"] = oos_u["fwd12_h50"] - oos_u["ym"].map(ew_oos12)
    oos_u["ex36_oos"] = oos_u["fwd36_h50"] - oos_u["ym"].map(ew_oos36)

    for vcol in ("D0", "V4_a100_L1", "V4_a080_L1", "V4_BAND"):
        lv = oos_u[f"lv_{vcol}"]
        vmkt = oos_u["lv_VMKT_MULT_ICB"]
        buckets = {
            "PROBE_1pct_Cheap_CatOFF": elig_oos & (lv >= -math.log(0.85)) & (~oos_u["cat_on"]),
            "ACTIVE_3pct_Cheap_CatON": elig_oos & (lv >= -math.log(0.85)) & oos_u["cat_on"],
            "MID_085_100": elig_oos & (lv >= 0.0) & (lv < -math.log(0.85)),
            "SECTOR_BUBBLE_FLAG_PgtV_PltVmkt": elig_oos & (lv < 0.0) & (vmkt > 0.0),
            "TRUE_EXPENSIVE_PgtV_PgeVmkt": elig_oos & (lv < 0.0) & (vmkt <= 0.0),
        }
        bstats = {}
        for bname, bm in buckets.items():
            sub12 = oos_u[bm & (oos_u["ym"] <= "2025-10") & oos_u["fwd12_h50"].notna()]
            sub36 = oos_u[bm & (oos_u["ym"] <= "2023-10") & oos_u["fwd36_h50"].notna()]
            bstats[bname] = {
                "n_rows_all_oos": int(bm.sum()),
                "n_12m": int(len(sub12)),
                "mean_fwd12_simple": float(np.expm1(sub12["fwd12_h50"]).mean()) if len(sub12) else np.nan,
                "mean_ex12_log": float(sub12["ex12"].mean()) if len(sub12) else np.nan,
                "n_36m": int(len(sub36)),
                "mean_fwd36_simple": float(np.expm1(sub36["fwd36_h50"]).mean()) if len(sub36) else np.nan,
                "mean_ex36_log": float(sub36["ex36_oos"].mean()) if len(sub36) else np.nan,
            }
        overlay_res["oos_buckets"][vcol] = bstats

        # OOS Paper Overlay Portfolio Simulation (2021-01..2026-09):
        # 1% probe when cheap & Cat OFF, 3% active when cheap & Cat ON, hold while P <= V*, normalize if sum > 1.0
        oos_yms = [y for y in YMS if y >= "2021-01"]
        state_ov = {"held": set()}

        def fn_overlay(ym, g, w_prev):
            e = pd.Series(elig_mask(g, 1e9, True), index=g.index)
            lv_g = g[f"lv_{vcol}"]
            cat_g = (g["hi52"] >= -0.05).fillna(False) | ((g["cfo_ttm"] > 0) & (g["cfo_ttm"] > g["np_ttm"]) & (g["revg"] > 0.10)).fillna(False)
            stay = [t for t in state_ov["held"] if t in g.index and bool(e.get(t, False)) and np.isfinite(lv_g.get(t, np.nan)) and lv_g.get(t, np.nan) >= 0.0]
            new = list(g.index[e & (lv_g >= -math.log(0.85))])
            h = sorted(set(stay) | set(new))
            state_ov["held"] = set(h)
            if not h:
                return pd.Series(dtype=float)
            wt = pd.Series(np.where(cat_g.reindex(h).to_numpy(dtype=bool), 0.03, 0.01), index=h, dtype=float)
            if float(wt.sum()) > 1.0:
                wt = wt / float(wt.sum())
            return wt

        m_ov = run_bt(YMS, by, period_ret, fn_overlay, f"Overlay_{vcol}_OOS", cap=True, save_csv=False, yms_slice=oos_yms[:-1])
        m_flat = RUNS[f"S1_{vcol}_f1"]
        m_flat_oos = m_flat[m_flat["ym"] >= "2021-01"].copy()
        overlay_res["oos_portfolios"][vcol] = {
            "Overlay_1pct_3pct_OOS": bt_stats(m_ov),
            "Flat_S1_OOS": bt_stats(m_flat_oos),
            "Overlay_minus_Flat_OOS": boot_cagr_diff(m_ov, m_flat_oos, "2021-01", "2026-09"),
        }

    # -------- Named Ticker Cases (VCB, FPT, MBB, BMP, HPG, FLC, HAI) --------
    cases = {}
    for tk in ("VCB", "FPT", "MBB", "BMP", "HPG", "FLC", "HAI"):
        sub = vp[(vp["ticker"] == tk) & vp["in_universe"] & (vp["ym"] >= "2014-01")].sort_values("ym")
        if len(sub) == 0:
            continue
        r_last = sub.iloc[-1]
        c_info = {
            "src": str(r_last["src"]),
            "icb4": None if pd.isna(r_last["icb4"]) else str(r_last["icb4"]),
            "n_months": int(len(sub)),
            "first_ym": str(sub["ym"].iloc[0]),
            "latest_ym": str(r_last["ym"]),
            "last_ym_global": str(r_last["last_ym"]),
            "P_end_over_start": round(float(r_last["Close"] / sub["Close"].iloc[0]), 3),
            "medians": {},
            "latest": {
                "mc_bn": round(float(r_last["mc"] / 1e9), 1),
                "E_bn": round(float(r_last["E"] / 1e9), 1),
                "B_adj_bn": None if pd.isna(r_last["B_adj"]) else round(float(r_last["B_adj"] / 1e9), 1),
                "roe_tc5": None if pd.isna(r_last["roe_tc5"]) else round(float(r_last["roe_tc5"]), 4),
                "roe_eff": None if pd.isna(r_last["roe_eff"]) else round(float(r_last["roe_eff"]), 4),
                "r4f_L1": None if pd.isna(r_last["r4f_L1"]) else round(float(r_last["r4f_L1"]), 4),
                "r4f_band": None if pd.isna(r_last["r4f_band"]) else round(float(r_last["r4f_band"]), 4),
            },
        }
        for mnm in ("D0", "DSRIM_a080", "R4F_only_L1", "V4_a100_L1", "V4_a080_L1", "V4_BAND", "VMKT_MULT_ICB", "VMKT_HED_ICB"):
            arr = sub[f"lv_{mnm}"].dropna()
            c_info["medians"][mnm] = {
                "med_VP": round(float(np.exp(arr.median())), 3) if len(arr) else None,
                "share_cheap": round(float((arr >= THR_C).mean()), 3) if len(arr) else None,
                "share_warn": round(float((arr <= THR_E).mean()), 3) if len(arr) else None,
            }
            lv_last = r_last[f"lv_{mnm}"]
            c_info["latest"][f"VP_{mnm}"] = None if pd.isna(lv_last) else round(float(np.exp(lv_last)), 3)
        cases[tk] = c_info
    triad_summary["ticker_cases"] = cases

    with open(os.path.join(OUT, "catalyst_overlay.json"), "w", encoding="utf-8") as fh:
        json.dump(overlay_res, fh, ensure_ascii=False, indent=1, default=float)
    with open(os.path.join(OUT, "triad_summary.json"), "w", encoding="utf-8") as fh:
        json.dump(triad_summary, fh, ensure_ascii=False, indent=1, default=float)

    print("\n=== OOS TRIAD SUMMARY (D0 + 12 Trials) ===")
    oos_m = met_df[met_df["era"] == "OOS"].set_index("model")
    cols_show = ["coverage", "ic36", "ic36_resid", "tr_band_hit36", "tr_band_hit60", "U_hit36", "U_static36", "price_led_share_gap", "corr_dlogV_dlogP_3m", "corr_dlogV_dlogP_12m", "var_fe_share_2014plus"]
    print(oos_m[cols_show].round(3).to_string())
    print("\n=== PORTFOLIO BACKTEST SUMMARY (ALL / OOS) ===")
    piv = bt_df.pivot(index="strategy", columns="era", values="cagr")[["ALL", "IS", "OOS"]].round(4)
    st_all = bt_df[bt_df["era"] == "ALL"].set_index("strategy")[["sharpe", "maxdd", "n", "turnover", "invested"]].round(3)
    print(piv.join(st_all).to_string())


if __name__ == "__main__":
    run()
