#!/usr/bin/env python3
"""rating_8l_phase0_selfcheck.py — Phase 0 regression selfchecks (no BQ network required).

Tests:
  T1  apply_forensic_history_overrides: [flag_date, cleared_date) caps, boundary & restore rows, overlaps
  T2  Fail-closed validation on missing/corrupt forensic CSV & R8L_HIST_FORENSIC_FLAGS gate
  T3  COMPOUNDER redflag returns 5 in both rating_8l and rating_8l_history (tier='E')
  T4  5F moat governance: WIDE-only notch, NARROW/NONE revoked, unaudited -> moat_audit_cand / pre-cutoff PIT
  T5  Sector route parity (HDG/REE/HHS/CSV) & rate_power proxy fallback when absent from power_lens
  T6  cleared_date PIT honesty across custom_basket, lag_forensic_filter, capit_select_v2, active_forensic_map

Usage:
  /home/trido/thanhdt/wc_venv/bin/python rating_8l_phase0_selfcheck.py
  TZ=America/New_York /home/trido/thanhdt/wc_venv/bin/python rating_8l_phase0_selfcheck.py
"""
import contextlib
import io
import os
import re
import sys
import tempfile
from pathlib import Path

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import rating_8l_core as C  # noqa: E402
import rating_8l as L  # noqa: E402
import rating_8l_history as H  # noqa: E402
import custom_basket as CB  # noqa: E402
import lag_forensic_filter as LFF  # noqa: E402
import capit_select_v2 as CAP  # noqa: E402

_ASSERTIONS = 0


def ok(cond, msg):
    global _ASSERTIONS
    _ASSERTIONS += 1
    if not cond:
        raise AssertionError(msg)


def _write_csv(path, header, rows):
    lines = [header] + rows
    Path(path).write_text("\n".join(lines) + "\n", encoding="utf-8")


def _strong_compounder_row(ticker, core=8, release_date="2026-07-01", q_time="2026-07-01",
                           rd_untrusted=False, neg_np=False, high_lev=False):
    # Target core_score=8 -> bin_core(8)=2; with core=10 -> bin_core(10)=1
    if core >= 10:
        roic3, roicm, roe_tr, de, fs = 0.20, 0.15, 0.22, 0.20, 8
    else:
        roic3, roicm, roe_tr, de, fs = 0.16, 0.11, 0.19, 0.50, 6  # 2+2+2+1+1(cfo_np>=0.7)+1 = 9? Wait verify:
        # 2(roic>=0.15)+2(roicm>=0.10)+2(roe>=0.18)+1(de<=1.0)+1(cfo_np>=0.7)+0(fs<6) = 8!
        fs = 5
    if high_lev:
        de = 4.0
    np_q = -50.0 if neg_np else 100.0
    cfo_q = 80.0
    r = {
        "ticker": ticker, "route": "COMPOUNDER",
        "ROIC3Y": roic3, "ROIC_Min3Y": roicm,
        "ROE_Trailing": roe_tr, "ROE3Y": roe_tr, "ROE5Y": 0.20,
        "STLTDebt_Eq_P0": de, "Debt_Eq_P0": de, "FSCORE": fs,
        "CF_OA_5Y": 500.0,
        "Release_Date": release_date, "q_time": q_time, "rd_untrusted": rd_untrusted,
    }
    for i in range(8):
        r[f"GPM_P{i}"] = 0.35
        r[f"Revenue_P{i}"] = 1000.0
        r[f"NP_P{i}"] = np_q
    for i in range(4):
        r[f"CF_OA_P{i}"] = cfo_q
    return r


def test_t1_history_overrides_windows_and_restore():
    with tempfile.TemporaryDirectory(prefix="p0_t1_") as td:
        fcsv = os.path.join(td, "forensic_flags.csv")
        _write_csv(
            fcsv,
            "ticker,date,flag_type,severity,source,review_by,note,cleared_date",
            [
                "AAA,2026-06-20,rpt_bloated_ar,exclude,test,2027-06-20,open,",
                "BBB,2026-03-01,pump_no_moat,exclude,test,2026-09-01,cleared,2026-09-01",
                "CCC,2026-03-01,rpt_bloated_ar,exclude,test,2026-06-01,w1,2026-06-01",
                "CCC,2026-05-15,auditor_qualified,exclude,test,2026-10-01,w2,2026-10-01",
                "DDD,2026-06-20,related_party,watch,test,2027-06-20,watch_only,",
            ],
        )
        out_df = pd.DataFrame([
            {"ticker": "AAA", "eff_date": "2026-05-01", "q_time": "2026-03-31", "route": "COMPOUNDER", "rating": 2, "core_score": 8, "tier": "B"},
            {"ticker": "AAA", "eff_date": "2026-06-20", "q_time": "2026-06-20", "route": "COMPOUNDER", "rating": 2, "core_score": 8, "tier": "B"},
            {"ticker": "AAA", "eff_date": "2026-07-30", "q_time": "2026-06-30", "route": "COMPOUNDER", "rating": 1, "core_score": 10, "tier": "A"},
            {"ticker": "AAA", "eff_date": "2026-10-30", "q_time": "2026-09-30", "route": "COMPOUNDER", "rating": 2, "core_score": 9, "tier": "B"},
            {"ticker": "BBB", "eff_date": "2026-02-01", "q_time": "2025-12-31", "route": "CYCLICAL", "rating": 2, "core_score": 8, "tier": "B"},
            {"ticker": "BBB", "eff_date": "2026-04-30", "q_time": "2026-03-31", "route": "CYCLICAL", "rating": 2, "core_score": 8, "tier": "B"},
            {"ticker": "BBB", "eff_date": "2026-11-01", "q_time": "2026-09-30", "route": "CYCLICAL", "rating": 1, "core_score": 10, "tier": "A"},
            {"ticker": "CCC", "eff_date": "2026-02-15", "q_time": "2025-12-31", "route": "COMPOUNDER", "rating": 3, "core_score": 6, "tier": "C"},
            {"ticker": "CCC", "eff_date": "2026-07-15", "q_time": "2026-06-30", "route": "COMPOUNDER", "rating": 2, "core_score": 8, "tier": "B"},
            {"ticker": "DDD", "eff_date": "2026-07-15", "q_time": "2026-06-30", "route": "COMPOUNDER", "rating": 2, "core_score": 8, "tier": "B"},
        ])

        res, stat = C.apply_forensic_history_overrides(out_df, fcsv)

        def row_at(tk, eff):
            m = res[(res["ticker"] == tk) & (res["eff_date"] == eff)]
            return m.iloc[0] if len(m) else None

        ok(stat["tickers_capped"] == ["AAA", "BBB", "CCC"], f"T1 tickers_capped={stat['tickers_capped']}")
        ok(row_at("AAA", "2026-05-01")["rating"] == 2 and row_at("AAA", "2026-05-01")["tier"] == "B",
           "T1 AAA pre-flag untouched")
        for ed in ("2026-06-20", "2026-07-30", "2026-10-30"):
            rw = row_at("AAA", ed)
            ok(rw["rating"] == 5 and rw["tier"] == "E", f"T1 AAA@{ed} must be 5/E")
        ok(len(res[(res["ticker"] == "AAA") & (res["eff_date"] == "2026-06-20")]) == 1,
           "T1 AAA must not duplicate existing flag_date boundary row")

        ok(row_at("BBB", "2026-02-01")["rating"] == 2, "T1 BBB pre-flag untouched")
        ok(row_at("BBB", "2026-03-01")["rating"] == 5 and row_at("BBB", "2026-03-01")["tier"] == "E",
           "T1 BBB boundary added as 5/E")
        ok(row_at("BBB", "2026-04-30")["rating"] == 5 and row_at("BBB", "2026-04-30")["tier"] == "E",
           "T1 BBB in-window quarterly row capped to 5/E")
        bbb_rst = row_at("BBB", "2026-09-01")
        ok(bbb_rst is not None and bbb_rst["rating"] == 2 and bbb_rst["tier"] == "B" and bbb_rst["route"] == "CYCLICAL",
           f"T1 BBB restore row at cleared_date failed: {bbb_rst}")
        ok(row_at("BBB", "2026-11-01")["rating"] == 1 and row_at("BBB", "2026-11-01")["tier"] == "A",
           "T1 BBB post-clear release stays real 1/A")

        ok(row_at("CCC", "2026-06-01") is None, "T1 CCC must NOT restore while overlapping window active")
        ok(row_at("CCC", "2026-07-15")["rating"] == 5 and row_at("CCC", "2026-07-15")["tier"] == "E",
           "T1 CCC in overlapping window capped to 5/E")
        ccc_rst = row_at("CCC", "2026-10-01")
        ok(ccc_rst is not None and ccc_rst["rating"] == 2 and ccc_rst["tier"] == "B",
           f"T1 CCC restore at final cleared_date must use original pre-clear fundamental: {ccc_rst}")

        ok(row_at("DDD", "2026-07-15")["rating"] == 2 and row_at("DDD", "2026-07-15")["tier"] == "B",
           "T1 DDD watch-only severity must NOT cap")


def test_t2_failclosed_forensic_validation():
    with tempfile.TemporaryDirectory(prefix="p0_t2_") as td:
        missing = os.path.join(td, "does_not_exist.csv")
        for fn in (C.load_forensic_windows, lambda p: C.active_forensic_map(p, "2026-09-01")):
            try:
                fn(missing)
                raise AssertionError("T2 missing file must raise")
            except FileNotFoundError:
                ok(True, "")

        bad_col = os.path.join(td, "bad_col.csv")
        _write_csv(bad_col, "ticker,severity,note", ["AAA,exclude,x"])
        try:
            C.load_forensic_windows(bad_col)
            raise AssertionError("T2 missing date col must raise")
        except ValueError:
            ok(True, "")

        bad_cd = os.path.join(td, "bad_cleared.csv")
        _write_csv(bad_cd, "ticker,date,severity,cleared_date", ["AAA,2026-06-20,exclude,2026/09/01"])
        try:
            C.load_forensic_windows(bad_cd)
            raise AssertionError("T2 malformed cleared_date must raise")
        except ValueError:
            ok(True, "")

        rev_cd = os.path.join(td, "rev_cleared.csv")
        _write_csv(rev_cd, "ticker,date,severity,cleared_date", ["AAA,2026-06-20,exclude,2026-06-19"])
        try:
            C.load_forensic_windows(rev_cd)
            raise AssertionError("T2 cleared_date < date must raise")
        except ValueError:
            ok(True, "")

        no_dt = os.path.join(td, "no_date.csv")
        _write_csv(no_dt, "ticker,date,severity,cleared_date", ["AAA,,exclude,"])
        try:
            C.load_forensic_windows(no_dt)
            raise AssertionError("T2 blank date on exclude must raise")
        except ValueError:
            ok(True, "")

        # Verify R8L_HIST_FORENSIC_FLAGS block behavior in rating_8l_history.py (opt-out vs fail-closed)
        src = Path(os.path.join(HERE, "rating_8l_history.py")).read_text(encoding="utf-8")
        m = re.search(r'(    _fhist_env = os\.environ\.get\("R8L_HIST_FORENSIC_FLAGS"\).*?'
                      r'R8L_HIST_FORENSIC_FLAGS=""\'\n            \))',
                      src, re.S)
        ok(m is not None, "T2 R8L_HIST_FORENSIC_FLAGS fail-closed block present in rating_8l_history.py")
        import textwrap
        block_code = "def _run(out):\n" + textwrap.indent(textwrap.dedent(m.group(1)), "    ") + "\n    return out\n"
        base_out = pd.DataFrame([
            {"ticker": "AAA", "eff_date": "2026-07-01", "q_time": "2026-06-30", "route": "COMPOUNDER", "rating": 2, "core_score": 8, "tier": "B"}
        ])
        env0 = dict(os.environ)
        try:
            g = {
                "os": os,
                "WORKDIR": td,
                "apply_forensic_history_overrides": C.apply_forensic_history_overrides,
            }
            os.environ["R8L_HIST_FORENSIC_FLAGS"] = bad_cd
            ns = dict(g)
            exec(block_code, ns)
            try:
                with contextlib.redirect_stdout(io.StringIO()):
                    ns["_run"](base_out.copy())
                raise AssertionError("T2 malformed R8L_HIST_FORENSIC_FLAGS must raise SystemExit")
            except SystemExit as sx:
                ok("TU CHOI CHAY" in str(sx) and bad_cd in str(sx), f"T2 unexpected SystemExit: {sx}")

            os.environ["R8L_HIST_FORENSIC_FLAGS"] = ""
            ns2 = dict(g)
            exec(block_code, ns2)
            with contextlib.redirect_stdout(io.StringIO()):
                out_opt = ns2["_run"](base_out.copy())
            ok(int(out_opt["rating"].iloc[0]) == 2, "T2 explicit empty opt-out keeps rating untouched")
        finally:
            os.environ.clear()
            os.environ.update(env0)


def test_t3_compounder_redflag_parity():
    r_loss = _strong_compounder_row("TLOSS", core=10, neg_np=True)
    r_lev = _strong_compounder_row("TLEV", core=8, high_lev=True)
    for tag, r in (("loss", r_loss), ("high_lev", r_lev)):
        live = L.rate_row(r)
        hist = H.rate_row(r)
        ok(live["rating"] == 5, f"T3 live {tag} expected 5, got {live}")
        ok("redflag:" in live["note"], f"T3 live {tag} note missing redflag: {live}")
        ok(hist == 5, f"T3 hist {tag} expected 5 (was 4 bug), got {hist}")
    # Verify tier='E' invariant on rating==5 in rating_8l_history source
    src = Path(os.path.join(HERE, "rating_8l_history.py")).read_text(encoding="utf-8")
    ok('df.loc[df["rating"]==5, "tier"] = "E"' in src, "T3 rating==5 forces tier='E' in rating_8l_history.py")


def test_t4_moat_governance():
    old_l_moat = dict(L.MOAT_TIER)
    old_h_moat = dict(H.MOAT_TIER)
    try:
        tiers = {"TWIDE": "WIDE", "TNARR": "NARROW", "TNONE": "NONE"}
        L.MOAT_TIER = dict(tiers)
        H.MOAT_TIER = dict(tiers)

        rw_wide = _strong_compounder_row("TWIDE", core=8, release_date="2026-07-01", q_time="2026-07-01")
        ok(L.rate_row(rw_wide)["rating"] == 1 and L.rate_row(rw_wide)["note"] == "moat↑1", "T4 live WIDE -> 1")
        ok(H.rate_row(rw_wide) == 1, "T4 hist recent WIDE -> 1")

        rw_narr = _strong_compounder_row("TNARR", core=8, release_date="2026-07-01", q_time="2026-07-01")
        res_n = L.rate_row(rw_narr)
        ok(res_n["rating"] == 2 and res_n["note"] == "moat↑1 REVOKED(5F:NARROW)", f"T4 live NARROW: {res_n}")
        ok(H.rate_row(rw_narr) == 2, "T4 hist recent NARROW -> 2")

        rw_none = _strong_compounder_row("TNONE", core=8, release_date="2026-07-01", q_time="2026-07-01")
        res_no = L.rate_row(rw_none)
        ok(res_no["rating"] == 2 and res_no["note"] == "moat↑1 REVOKED(5F:NONE)", f"T4 live NONE: {res_no}")
        ok(H.rate_row(rw_none) == 2, "T4 hist recent NONE -> 2")

        # Unaudited (absent from registry)
        rw_un = _strong_compounder_row("TUNAUD", core=8, release_date="2026-07-01", q_time="2026-07-01")
        res_un = L.rate_row(rw_un)
        ok(res_un["rating"] == 2 and res_un["note"] == "moat_audit_cand", f"T4 live unaudited: {res_un}")
        ok(H.rate_row(rw_un) == 2, "T4 hist recent unaudited -> 2 (no upgrade)")

        # Recent with NULL Release_Date must still resolve via bank_eff_date -> q_time >= cutoff
        rw_null_rd = _strong_compounder_row("TUNAUD", core=8, release_date=np.nan, q_time="2026-07-01", rd_untrusted=False)
        ok(H.rate_row(rw_null_rd) == 2, "T4 hist recent NULL Release_Date must use bank_eff_date -> 2")

        # Recent untrusted Release_Date copied from 2024 must fall back to q_time >= cutoff -> 2
        rw_untr = _strong_compounder_row("TUNAUD", core=8, release_date="2024-01-15", q_time="2026-07-01", rd_untrusted=True)
        ok(H.rate_row(rw_untr) == 2, "T4 hist untrusted Release_Date must fall back to q_time -> 2")

        # Historical pre-cutoff (< 2025-06-01): PIT quant proxy preserved -> 1
        rw_pre = _strong_compounder_row("TUNAUD", core=8, release_date="2024-05-01", q_time="2024-05-01")
        ok(H.rate_row(rw_pre) == 1, "T4 hist pre-cutoff unaudited keeps PIT quant proxy -> 1")

        # Quant-fortress core_score>=10 earns 1 independently of moat registry
        rw_fort = _strong_compounder_row("TUNAUD", core=10, release_date="2026-07-01", q_time="2026-07-01")
        ok(L.rate_row(rw_fort)["rating"] == 1 and H.rate_row(rw_fort) == 1,
           "T4 core_score>=10 fortress stays rating=1 regardless of moat audit")
    finally:
        L.MOAT_TIER = old_l_moat
        H.MOAT_TIER = old_h_moat


def test_t5_route_parity_and_power_proxy():
    cases = [
        ("HDG", 7535, "POWER"),
        ("NED", 7535, "POWER"),
        ("REE", 7535, "COMPOUNDER"),
        ("HHS", 3353, "REALESTATE"),
        ("CSV", 1357, "CYCLICAL"),
        ("VCB", 8355, "BANK"),
        ("BVH", 8531, "INSURANCE"),
        ("SSI", 8777, "SECURITIES"),
        ("VIC", 8633, "REALESTATE"),
        ("FPT", 9537, "COMPOUNDER"),
    ]
    for tk, icb, expected in cases:
        ok(C.route_of(tk, icb) == expected, f"T5 core.route_of({tk}, {icb})")
        ok(H.route_of(tk, icb) == expected, f"T5 hist.route_of({tk}, {icb})")
    ok(C.route_of("KBCX", 9999, bank_set={"KBCX"}) == "BANK", "T5 bank_set override")

    # rate_power proxy fallback parity when absent from POWERD
    old_powerd = dict(L.POWERD)
    try:
        L.POWERD = {}
        r_mat = {"ticker": "HDG", "STLTDebt_Eq_P0": 0.2, "STLTDebt_Eq_P4": 0.4,
                 "NP_P0": 10, "NP_P1": 10, "NP_P2": 10, "NP_P3": 10}
        p_live = L.rate_power(r_mat)
        p_hist = H.rate_power_proxy(r_mat, 40)
        ok(p_live == (2, "power-proxy MATURE_YIELD") and p_hist == 2, f"T5 mature parity: {p_live} vs {p_hist}")

        r_pre = {"ticker": "HDG", "STLTDebt_Eq_P0": 1.1, "STLTDebt_Eq_P4": 1.4,
                 "NP_P0": 10, "NP_P1": 10, "NP_P2": 10, "NP_P3": 10}
        ok(L.rate_power(r_pre) == (3, "power-proxy PRE_INFLECTION") and H.rate_power_proxy(r_pre, 40) == 3,
           "T5 pre-inflection parity")

        r_nodata = {"ticker": "HDG"}
        ok(L.rate_power(r_nodata) == (3, "power-nodata"), "T5 missing debt fallback power-nodata")
    finally:
        L.POWERD = old_powerd


def test_t6_cleared_date_pit_readers():
    with tempfile.TemporaryDirectory(prefix="p0_t6_") as td:
        fcsv = os.path.join(td, "forensic_flags.csv")
        _write_csv(
            fcsv,
            "ticker,date,flag_type,severity,source,review_by,note,cleared_date",
            [
                "AAA,2026-06-20,pump_no_moat,exclude,test,2026-09-01,cleared,2026-09-01",
                "BBB,2026-06-20,rpt_bloated_ar,exclude,test,2027-06-20,active,",
                "WWW,2026-06-20,related_party,watch,test,2027-06-20,watch_only,",
            ],
        )

        # 1) custom_basket windowed helper
        env0 = dict(os.environ)
        try:
            os.environ["BASKET_FORENSIC_FLAGS"] = fcsv
            with contextlib.redirect_stdout(io.StringIO()):
                wins = CB.load_forensic_exclude_windows()
            ok(not C.is_forensic_excluded(wins, "AAA", "2026-06-19"), "T6 CB pre-flag")
            ok(C.is_forensic_excluded(wins, "AAA", "2026-06-20"), "T6 CB on flag_date")
            ok(C.is_forensic_excluded(wins, "AAA", "2026-08-31"), "T6 CB day before cleared_date")
            ok(not C.is_forensic_excluded(wins, "AAA", "2026-09-01"), "T6 CB on cleared_date")
            ok(C.is_forensic_excluded(wins, "BBB", "2026-10-01"), "T6 CB open exclude stays active")
            ok(not C.is_forensic_excluded(wins, "WWW", "2026-08-31"), "T6 CB watch ignored")
        finally:
            os.environ.clear()
            os.environ.update(env0)

        # 2) lag_forensic_filter
        ex_aug = LFF._load_forensic_excludes(fcsv, asof="2026-08-31")
        ex_sep = LFF._load_forensic_excludes(fcsv, asof="2026-09-01")
        ex_non = LFF._load_forensic_excludes(fcsv, asof=None)
        ok(set(ex_aug) == {"AAA", "BBB"}, f"T6 lag Aug31={ex_aug}")
        ok(set(ex_sep) == {"BBB"}, f"T6 lag Sep01={ex_sep}")
        ok(set(ex_non) == {"BBB"}, f"T6 lag asof=None={ex_non}")

        cand = pd.DataFrame({"ticker": ["AAA", "BBB", "VNM"]})
        kept_aug, blk_aug, err_aug = LFF.lag_filter_forensic_banned(cand, asof="2026-08-31", csv_path=fcsv)
        kept_sep, blk_sep, err_sep = LFF.lag_filter_forensic_banned(cand, asof="2026-09-01", csv_path=fcsv)
        ok(err_aug is None and err_sep is None, f"T6 lag errors: {err_aug}, {err_sep}")
        ok(list(kept_aug["ticker"]) == ["VNM"], f"T6 lag kept Aug31={list(kept_aug['ticker'])}")
        ok(list(kept_sep["ticker"]) == ["AAA", "VNM"], f"T6 lag kept Sep01={list(kept_sep['ticker'])}")
        ok({b["ticker"] for b in blk_aug} == {"AAA", "BBB"} and {b["ticker"] for b in blk_sep} == {"BBB"},
           "T6 lag blocked sets")

        # 3) capit_select_v2
        old_cap_data = CAP.DATA
        try:
            CAP.DATA = Path(td)
            cap_aug, cerr1 = CAP._load_forensic_excludes(pd.Timestamp("2026-08-31"))
            cap_sep, cerr2 = CAP._load_forensic_excludes(pd.Timestamp("2026-09-01"))
            ok(cerr1 is None and cerr2 is None, f"T6 capit err: {cerr1}, {cerr2}")
            ok(set(cap_aug) == {"AAA", "BBB"}, f"T6 capit Aug31={set(cap_aug)}")
            ok(set(cap_sep) == {"BBB"}, f"T6 capit Sep01={set(cap_sep)}")
        finally:
            CAP.DATA = old_cap_data

        # 4) active_forensic_map
        am_aug = C.active_forensic_map(fcsv, "2026-08-31")
        am_sep = C.active_forensic_map(fcsv, "2026-09-01")
        ok(set(am_aug) == {"AAA", "BBB", "WWW"}, f"T6 active Aug31={set(am_aug)}")
        ok(set(am_sep) == {"BBB", "WWW"}, f"T6 active Sep01={set(am_sep)}")


TESTS = [
    test_t1_history_overrides_windows_and_restore,
    test_t2_failclosed_forensic_validation,
    test_t3_compounder_redflag_parity,
    test_t4_moat_governance,
    test_t5_route_parity_and_power_proxy,
    test_t6_cleared_date_pit_readers,
]


def main():
    print(f"TZ={os.environ.get('TZ', '(unset)')}  Phase 0 selfcheck ({len(TESTS)} groups)")
    fails = 0
    for fn in TESTS:
        try:
            fn()
            print(f"  PASS {fn.__name__}")
        except Exception as e:
            fails += 1
            print(f"  FAIL {fn.__name__}: {type(e).__name__}: {e}")
    print(f"\n{'PASS' if not fails else 'FAIL'} ({_ASSERTIONS} assertions, {fails} failures)")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
