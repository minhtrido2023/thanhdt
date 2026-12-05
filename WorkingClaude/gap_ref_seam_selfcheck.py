# -*- coding: utf-8 -*-
"""Selfcheck: executor._load_gap_ref_data() không để seam năm của bq_cache/ticker phồng
rvol_20d (chase_cap_vol_scale + extreme_regime LIVE). Pha 0-KHẨN, job Winston_20261205_100408.

Gọi THẬT Executor._load_gap_ref_data trên cache tạm (BQ_LOCAL_CACHE), stub `self` tối thiểu —
không broker, không bus (MIKE_BOT_TEST_MODE=1, §5b).

Ca:
  E1 có ranh giới năm, hệ số liên tục ⇒ rvol GIỐNG HỆT thuật toán cũ (không đổi hành vi).
  E2 cửa sổ không vắt năm ⇒ giống hệt cũ.
  E3 SEAM giả lập đầu 2027: 2026.parquet đóng băng hệ số cũ, ex-date 2027-01-12 ⇒ thuật toán
     cũ rvol phồng ≥3×; sau vá sai lệch so với chuỗi đúng (BQ) ≤15%.
  E4 ex-date THẬT rơi đúng phiên đầu năm, cache đúng ⇒ lợi suất ranh giới bị bỏ (cái giá đã
     biết), rvol vẫn ≤15% so với đúng.
  E5 file năm thiếu cột Price ⇒ đọc như cũ, rvol giống hệt cũ.
  E6 Price NaN ở ranh giới ⇒ giống hệt cũ.
  E7 mã giá thấp (Close ~2.000đ, làm tròn 10đ) ⇒ nhiễu hệ số dưới ngưỡng, giống hệt cũ.
  — vòng 2 (arch-review r1): chặn ngưỡng executor CẢ HAI phía —
  E8 seam 2% (cache kẹt hệ số, Close ~30.000) ⇒ PHẢI bị bỏ (== chuỗi bỏ đúng ranh giới).
  E9 hệ số lệch 0,3% ở Close ~30.000 (dưới ngưỡng 0,53%) ⇒ PHẢI giữ (== thuật toán cũ).
  E5 thêm: rơi về đọc không có Price ⇒ PHẢI in WARNING (lớp phòng thủ tắt không im lặng).
Mutation (phải bị BẮT): N1 bỏ lớp phòng thủ; N2 ngưỡng 25%; N2b/X1 ngưỡng 5%; X2 ngưỡng 15%;
N3 bỏ MỌI lợi suất vắt năm; X5 ngưỡng 0,1% không cộng nhiễu tick (phía dưới).
Ghi nhận, KHÔNG tính vào exit (gần tương đương, reviewer r1 đã nêu): X3 max thay min, X4 bỏ guard >0.

Run: MIKE_BOT_TEST_MODE=1 python3 gap_ref_seam_selfcheck.py [--mutants]
"""
import contextlib
import io
import os
import shutil
import sys
import tempfile
import types

os.environ.setdefault("MIKE_BOT_TEST_MODE", "1")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from trading_bot import executor as ex  # noqa: E402

PLAN_DATE = "2027-02-01"
# Mutant ngưỡng: (YEAR_SEAM_TOL_REL, YEAR_SEAM_TOL_TICK)
TOL_MUTANTS = {"N2": (0.25, 10.0), "N2b": (0.05, 10.0), "X1": (0.05, 10.0),
               "X2": (0.15, 10.0), "X5": (0.001, 0.0)}


def _sessions(a, b):
    return [d for d in pd.bdate_range(a, b) if not (d.month == 1 and d.day == 1)]


def _series(seed, start="2026-11-20", end="2027-01-29", px0=30000.0, vol=0.015):
    rng = np.random.default_rng(seed)
    d = _sessions(start, end)
    p = px0 * np.cumprod(1 + rng.normal(0, vol, len(d)))
    return pd.DataFrame({"time": d, "Price": np.round(p, -1)})


def _write(cache, frames, drop_price_years=()):
    tdir = os.path.join(cache, "ticker")
    os.makedirs(tdir, exist_ok=True)
    allf = pd.concat(frames, ignore_index=True)
    for yr, g in allf.groupby(allf["time"].dt.year):
        g = g.copy()
        g["time"] = g["time"].dt.date
        if yr in drop_price_years:
            g = g.drop(columns=["Price"])
        g.to_parquet(os.path.join(tdir, f"{yr}.parquet"), index=False)


def _run_loader(cache, tickers, plan_date=PLAN_DATE):
    os.environ["BQ_LOCAL_CACHE"] = cache
    stub = types.SimpleNamespace(
        cfg={"chase_cap_vol_scale_enabled": True, "extreme_regime_enabled": True},
        plan=types.SimpleNamespace(plan_date=plan_date,
                                   orders=[types.SimpleNamespace(ticker=t, side="buy") for t in tickers]),
        label="selfcheck", _gap_ref={})
    ex.Executor._load_gap_ref_data(stub)
    return {k: v["rvol_20d"] for k, v in stub._gap_ref.items()}


def _rvol_old(close_df, plan_date=PLAN_DATE):
    """Thuật toán TRƯỚC vá (tham chiếu): tail(22) Close, pct_change, std 20."""
    s = close_df[close_df["time"] < pd.Timestamp(plan_date)].sort_values("time").tail(22)
    return float(s["Close"].pct_change().dropna().tail(20).std())


def run(mutant=None):
    fails = []
    orig = ex._drop_year_seam_returns

    def check(name, cond, detail=""):
        print(f"  [{'PASS' if cond else 'FAIL'}] {name}" + (f"  — {detail}" if detail else ""))
        if not cond:
            fails.append(name)

    orig_rel, orig_tick = ex.YEAR_SEAM_TOL_REL, ex.YEAR_SEAM_TOL_TICK
    if mutant == "N1":
        ex._drop_year_seam_returns = lambda tk, rets: rets
    elif mutant in TOL_MUTANTS:
        ex.YEAR_SEAM_TOL_REL, ex.YEAR_SEAM_TOL_TICK = TOL_MUTANTS[mutant]
    elif mutant in ("X3", "X4"):
        def xf(tk, rets):                      # X3: max thay min; X4: bỏ guard >0
            if "Price" not in tk.columns or len(tk) < 2:
                return rets
            out = rets.copy()
            y, c, p = tk["time"].dt.year.values, tk["Close"].values, tk["Price"].values
            for i in range(1, len(tk)):
                if y[i] == y[i - 1]:
                    continue
                if mutant == "X3" and not (c[i] > 0 and c[i - 1] > 0 and p[i] > 0 and p[i - 1] > 0):
                    continue
                pick = max if mutant == "X3" else min
                tol = ex.YEAR_SEAM_TOL_REL + ex.YEAR_SEAM_TOL_TICK / pick(c[i - 1], c[i])
                with np.errstate(all="ignore"):
                    if abs((c[i] / p[i]) / (c[i - 1] / p[i - 1]) - 1.0) > tol:
                        out.iloc[i] = float("nan")
            return out
        ex._drop_year_seam_returns = xf
    elif mutant == "N3":
        def n3(tk, rets):                      # bỏ MỌI lợi suất vắt năm
            out = rets.copy()
            y = tk["time"].dt.year.values
            for i in range(1, len(tk)):
                if y[i] != y[i - 1]:
                    out.iloc[i] = float("nan")
            return out
        ex._drop_year_seam_returns = n3
    tmp = tempfile.mkdtemp(prefix="gapseam_")
    try:
        # ---- E1 / E6 / E7 cache: hệ số liên tục ----
        a = _series(1); a["ticker"] = "CONT"; a["Close"] = a["Price"] * 0.9
        b = _series(2); b["ticker"] = "PNAN"; b["Close"] = b["Price"]
        b.loc[b["time"] == pd.Timestamp("2026-12-31"), "Price"] = np.nan
        c = _series(3, px0=2000.0, vol=0.02); c["ticker"] = "LOWPX"
        c["Close"] = np.round(c["Price"] * 0.937, -1)            # làm tròn 10đ ⇒ hệ số nhiễu
        d1 = os.path.join(tmp, "e1"); _write(d1, [a, b, c])
        got = _run_loader(d1, ["CONT", "PNAN", "LOWPX"])
        for tk, df in (("CONT", a), ("PNAN", b), ("LOWPX", c)):
            tag = {"CONT": "E1 hệ số liên tục", "PNAN": "E6 Price NaN ranh giới",
                   "LOWPX": "E7 giá thấp nhiễu làm tròn"}[tk]
            old = _rvol_old(df)
            check(f"{tag} ⇒ rvol giống hệt cũ", tk in got and abs(got[tk] - old) < 1e-15,
                  f"new={got.get(tk)} old={old}")
        # ---- E2: cửa sổ không vắt năm ----
        got2 = _run_loader(d1, ["CONT"], plan_date="2026-12-31")
        old2 = _rvol_old(a, "2026-12-31")
        check("E2 cửa sổ trong 1 năm ⇒ giống hệt cũ", abs(got2["CONT"] - old2) < 1e-15,
              f"new={got2['CONT']} old={old2}")
        # ---- E3: SEAM đầu 2027 ----
        s = _series(4); s["ticker"] = "SEAM"
        exd = pd.Timestamp("2027-01-12")
        s.loc[s["time"] >= exd, "Price"] = np.round(s.loc[s["time"] >= exd, "Price"] * 0.8, -1)
        truth = s.copy()
        truth["Close"] = np.where(truth["time"] < exd, truth["Price"] * 0.8, truth["Price"])
        cache = truth.copy()                                   # 2026.parquet đóng băng TRƯỚC ex-date
        m26 = cache["time"].dt.year == 2026
        cache.loc[m26, "Close"] = cache.loc[m26, "Price"]      # hệ số cũ = 1
        d3 = os.path.join(tmp, "e3"); _write(d3, [cache])
        got3 = _run_loader(d3, ["SEAM"])["SEAM"]
        r_true = _rvol_old(truth)
        r_old = _rvol_old(cache)
        print(f"     E3 rvol: đúng(BQ)={r_true:.5f} trước_vá={r_old:.5f} sau_vá={got3:.5f}")
        check("E3 trước vá rvol phồng ≥3× (tái hiện lỗi)", r_old >= 3 * r_true)
        t22 = truth[truth["time"] < pd.Timestamp(PLAN_DATE)].sort_values("time").tail(22)
        rr = t22["Close"].pct_change()
        rr[t22["time"].dt.year.diff().fillna(0).values != 0] = np.nan   # bỏ đúng cặp ranh giới
        r_exact = float(rr.dropna().tail(20).std())
        check("E3 sau vá == rvol chuỗi ĐÚNG bỏ đúng 1 lợi suất ranh giới (chính xác)",
              abs(got3 - r_exact) < 1e-12, f"sau_vá={got3} kỳ_vọng={r_exact}")
        check("E3 sau vá rvol sát chuỗi đúng (≤15%)", abs(got3 / r_true - 1) <= 0.15,
              f"lệch {got3 / r_true - 1:+.1%}")
        # ---- E4: ex-date thật ĐÚNG phiên đầu năm, cache đúng ----
        e = _series(5); e["ticker"] = "EXD1"
        exd = pd.Timestamp("2027-01-04")
        e.loc[e["time"] >= exd, "Price"] = np.round(e.loc[e["time"] >= exd, "Price"] * 0.8, -1)
        e["Close"] = np.where(e["time"] < exd, e["Price"] * 0.8, e["Price"])
        d4 = os.path.join(tmp, "e4"); _write(d4, [e])
        got4 = _run_loader(d4, ["EXD1"])["EXD1"]
        r4 = _rvol_old(e)
        check("E4 ex-date phiên đầu năm (cache đúng) ⇒ rvol ≤15% so với đúng",
              abs(got4 / r4 - 1) <= 0.15, f"đúng={r4:.5f} sau_vá={got4:.5f} lệch {got4 / r4 - 1:+.1%}")
        # ---- E5: thiếu cột Price ở 1 file ----
        d5 = os.path.join(tmp, "e5"); _write(d5, [cache], drop_price_years=(2026,))
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            got5 = _run_loader(d5, ["SEAM"]).get("SEAM")
        check("E5 thiếu Price ⇒ đọc như cũ (fail-safe, không sập)",
              got5 is not None and abs(got5 - r_old) < 1e-15, f"new={got5} old={r_old}")
        check("E5 rơi về đọc không có Price ⇒ in WARNING lớp dò seam TẮT",
              "WARNING" in buf.getvalue() and "Price" in buf.getvalue(), buf.getvalue().strip()[:120])
        # ---- E8: seam 2% (phải bỏ) / E9: lệch hệ số 0,3% (phải giữ), Close ~30.000 ----
        for tag, k, must_drop in (("E8", 0.98, True), ("E9", 0.997, False)):
            z = _series(8 if tag == "E8" else 9); z["ticker"] = tag
            exd = pd.Timestamp("2027-01-12")
            z.loc[z["time"] >= exd, "Price"] = np.round(z.loc[z["time"] >= exd, "Price"] * k, -1)
            tz = z.copy()                                        # chuỗi đúng (BQ)
            tz["Close"] = np.where(tz["time"] < exd, tz["Price"] * k, tz["Price"])
            cz = tz.copy()
            mz = cz["time"].dt.year == 2026
            cz.loc[mz, "Close"] = cz.loc[mz, "Price"]          # 2026.parquet kẹt hệ số cũ = 1
            dz = os.path.join(tmp, tag.lower()); _write(dz, [cz])
            gz = _run_loader(dz, [tag])[tag]
            w = cz[cz["time"] < pd.Timestamp(PLAN_DATE)].sort_values("time").tail(22)
            rr = w["Close"].pct_change()
            rr[w["time"].dt.year.diff().fillna(0).values != 0] = np.nan
            r_drop = float(rr.dropna().tail(20).std())
            r_keep = _rvol_old(cz)
            seam = abs((w["Close"] / w["Price"]).pct_change()[w["time"].dt.year.diff().fillna(0).values != 0].iloc[0])
            if must_drop:
                check(f"{tag} seam {seam:.2%} (> ngưỡng) ⇒ lợi suất ranh giới BỊ BỎ",
                      abs(gz - r_drop) < 1e-12 and abs(r_keep - r_drop) > 1e-6,
                      f"got={gz:.6f} bỏ={r_drop:.6f} giữ={r_keep:.6f}")
            else:
                check(f"{tag} lệch hệ số {seam:.2%} (< ngưỡng) ⇒ GIỮ, == thuật toán cũ",
                      abs(gz - r_keep) < 1e-15 and abs(r_keep - r_drop) > 1e-6,
                      f"got={gz:.6f} giữ={r_keep:.6f} bỏ={r_drop:.6f}")
    finally:
        ex._drop_year_seam_returns = orig
        ex.YEAR_SEAM_TOL_REL, ex.YEAR_SEAM_TOL_TICK = orig_rel, orig_tick
        shutil.rmtree(tmp)
    return fails


if __name__ == "__main__":
    if "--mutants" in sys.argv:
        alive = []
        for mu in ("N1", "N2", "N2b", "X1", "X2", "N3", "X5", "X3", "X4"):
            print(f"== mutant {mu} ==")
            f = run(mu)
            info = mu in ("X3", "X4")
            print(f"  => mutant {mu} {'BỊ BẮT' if f else 'SỐNG SÓT'} ({len(f)} check FAIL: {f})"
                  + ("  [ghi nhận, gần tương đương — không tính exit]" if info else ""))
            if not f and not info:
                alive.append(mu)
        print("MUTANTS:", "ALL KILLED" if not alive else f"SỐNG SÓT {alive}")
        sys.exit(1 if alive else 0)
    print("== gap_ref seam selfcheck ==")
    f = run()
    print("ALL PASS" if not f else f"FAIL {len(f)}: {f}")
    sys.exit(1 if f else 0)
