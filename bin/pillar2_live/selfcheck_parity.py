#!/home/trido/thanhdt/wc_venv/bin/python
# -*- coding: utf-8 -*-
"""selfcheck_parity.py — so khung pillar2_live với pipeline CŨ (export_shadow_v21 + r3) trên CÙNG fixture đóng băng.

Dùng:
  selfcheck_parity.py compare NEW.csv OLD_descriptive.csv     # parity cột-theo-cột
Tiêu chí (FINAL_PLAN §3 Bước 1A.2 (c)1): max |Δpotential_score| < 1e-12; khớp 100% p2_quartile_route_ig,
ITF_ARCHETYPE, insider_sell_warning; 0 token chiến lược. Báo thêm Δ cho MỌI cột chung (numeric: max|Δ|,
object: số dòng lệch) để không chỉ kiểm 4 cột tiêu điểm.
Exit 0 = PASS, 1 = FAIL.
"""
from __future__ import annotations

import json
import sys

import numpy as np
import pandas as pd

TOL = 1e-12
KEY_EXACT = ["p2_quartile_route_ig", "ITF_ARCHETYPE", "insider_sell_warning"]
BANNED = ("CRASH_FILTER", "S1_", "S2_", "S3_", "S4_", "WATCH_INSIDER_SELL", "recommended_strategy")


def _norm_obj(s: pd.Series) -> pd.Series:
    return s.astype(object).where(s.notna(), "<NA>").astype(str)


def compare(new_p: str, old_p: str) -> dict:
    a = pd.read_csv(new_p, low_memory=False)
    b = pd.read_csv(old_p, low_memory=False)
    res = {"new": new_p, "old": old_p, "rows_new": len(a), "rows_old": len(b)}
    res["tickers_only_new"] = sorted(set(a.ticker) - set(b.ticker))
    res["tickers_only_old"] = sorted(set(b.ticker) - set(a.ticker))
    m = a.merge(b, on="ticker", suffixes=("__n", "__o"))
    common = [c for c in b.columns if c in a.columns and c != "ticker"]
    res["cols_missing_in_new"] = [c for c in b.columns if c not in a.columns]
    per_col = {}
    for c in common:
        x, y = m[c + "__n"], m[c + "__o"]
        if pd.api.types.is_numeric_dtype(x) and pd.api.types.is_numeric_dtype(y):
            xv, yv = x.to_numpy(dtype=float), y.to_numpy(dtype=float)
            nan_mis = int((np.isnan(xv) != np.isnan(yv)).sum())
            both = ~np.isnan(xv) & ~np.isnan(yv)
            mx = float(np.max(np.abs(xv[both] - yv[both]))) if both.any() else 0.0
            per_col[c] = {"kind": "num", "max_abs_diff": mx, "nan_mismatch": nan_mis}
        else:
            per_col[c] = {"kind": "obj", "mismatch": int((_norm_obj(x) != _norm_obj(y)).sum())}
    res["per_col"] = per_col
    sc = per_col.get("potential_score", {})
    res["max_score_diff"] = sc.get("max_abs_diff")
    res["score_nan_mismatch"] = sc.get("nan_mismatch")
    res["key_mismatch"] = {k: per_col.get(k, {}).get("mismatch", per_col.get(k, {}).get("nan_mismatch")) for k in KEY_EXACT}
    tok = [c for c in a.columns if any(t in c for t in BANNED)]
    for c in a.columns:
        if a[c].dtype == object and c != "note" and a[c].astype(str).str.contains("|".join(BANNED)).any():
            tok.append(f"value:{c}")
    res["strategy_tokens"] = tok
    bad_cols = {c: v for c, v in per_col.items()
                if (v["kind"] == "num" and (v["max_abs_diff"] >= TOL or v["nan_mismatch"]))
                or (v["kind"] == "obj" and v["mismatch"])}
    res["cols_not_identical"] = bad_cols
    res["PASS"] = bool(
        len(a) == len(b) and not res["tickers_only_new"] and not res["tickers_only_old"]
        and res["max_score_diff"] is not None and res["max_score_diff"] < TOL and res["score_nan_mismatch"] == 0
        and all(v == 0 for v in res["key_mismatch"].values()) and not tok
    )
    res["PASS_ALL_COLS"] = res["PASS"] and not bad_cols and not res["cols_missing_in_new"]
    return res


def main(argv: list[str]) -> int:
    if len(argv) != 3 or argv[0] != "compare":
        print(__doc__)
        return 2
    r = compare(argv[1], argv[2])
    short = {k: v for k, v in r.items() if k != "per_col"}
    print(json.dumps(short, ensure_ascii=False, indent=1, default=str))
    return 0 if r["PASS"] else 1


if __name__ == "__main__" and (len(sys.argv) < 2 or sys.argv[1] not in ("full", "unit")):
    sys.exit(main(sys.argv[1:]))


# ======================================================================================
# FULL selfcheck (M2/M3 + r2): selfcheck_parity.py full [--fixture FX] [--work /tmp/dir] [--skip-old]
#                              selfcheck_parity.py unit   (in-process, không cần dữ liệu: read_latest/guard/lịch/khoá)
# ======================================================================================
import hashlib  # noqa: E402
import os  # noqa: E402
import shutil  # noqa: E402
import subprocess  # noqa: E402
import tempfile  # noqa: E402
from pathlib import Path  # noqa: E402

PY = "/home/trido/thanhdt/wc_venv/bin/python"
HERE = Path(__file__).resolve().parent
RUN = str(HERE / "run_shadow_v22.py")
WC_REAL = "/home/trido/thanhdt/WorkingClaude"
FX_DEFAULT = os.path.join(WC_REAL, "data", "pillar2_live", "fixtures", "fx_20261204")
RESEARCH = os.path.join(WC_REAL, "mike", "agents", "Taylor", "research")
LOCKED = ["pillar2_potential_20261202", "pillar2_v2_itf_20261202", "pillar2_v21_shadow_20261203"]
PROD = [os.path.join(WC_REAL, f) for f in ("rating_8l.py", "rating_8l_core.py", "rating_8l_history.py",
                                             "custom_basket.py", "filter.json", "data/trading_rules.json")]
FIXTURE_PULLED_AT = "2026-12-02T23:59:00+0700"  # raw fixture: insider snapshot & CA ingest max = 2026-12-02
EVENT_CMP_COLS = ["CAPITAL_RAISE_PENDING", "capital_raise_pending_detail", "forensic_excl_pit", "dil_unknown_flag",
                  "dil_unknown_cnt_3y", "RE_LIQ_GATE_FAIL", "re_liq_gate_fail_cov", "Close", "pe", "pb", "tv",
                  "BANK_AQ_STALE_2026Q2", "bank_aq_stale", "risk_flags_summary"]


def _sha(p) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for ch in iter(lambda: f.read(1 << 20), b""):
            h.update(ch)
    return h.hexdigest()


def _guard_hashes() -> dict:
    out = {}
    for d in LOCKED:
        for root, _dirs, files in os.walk(os.path.join(RESEARCH, d)):
            for fn in sorted(files):
                p = os.path.join(root, fn)
                out[p] = _sha(p)
    for p in PROD:
        out[p] = _sha(p)
    return out


def _run(args: list[str], env_extra: dict | None = None, unset_tz: bool = False) -> subprocess.CompletedProcess:
    env = dict(os.environ)
    if unset_tz:
        env.pop("TZ", None)
    if env_extra:
        env.update(env_extra)
    return subprocess.run([PY, RUN] + args, capture_output=True, text=True, env=env)


def _emit(fx: str, raw: str, asof: str, out: str, **kw) -> dict:
    r = _run(["--root", fx, "--raw-dir", raw, "--asof", asof, "--emit-frame", out], **kw)
    if r.returncode != 0:
        return {"rc": r.returncode, "stderr_tail": r.stderr[-1500:]}
    return {"rc": 0, "stdout": json.loads(r.stdout.strip().splitlines()[-1]), "sha256": _sha(out)}


def _write_flow_subset(src: str, dst: str, max_date: str | None, thin_last_to: int | None = None) -> None:
    d = pd.read_parquet(src)
    if max_date is not None:
        d = d[pd.to_datetime(d["time"]) <= pd.Timestamp(max_date)]
    if thin_last_to is not None:  # nạp THIẾU ngày cuối: chỉ giữ thin_last_to mã đầu
        tmax = pd.to_datetime(d["time"]).max()
        last = pd.to_datetime(d["time"]) == tmax
        keep_tk = sorted(d.loc[last, "ticker"].unique())[:thin_last_to]
        d = d[~last | d["ticker"].isin(keep_tk)]
    d.to_parquet(dst, index=False)


def _make_raw(dst: Path, fx_raw: str, pulled_at: str, overrides: dict | None = None) -> Path:
    """raw-dir tạm: symlink 5 parquet fixture (trừ overrides {key: path_file_đã_ghi}) + raw_manifest.json tổng hợp."""
    sys.path.insert(0, str(HERE))
    import raw_manifest as rm
    dst.mkdir(parents=True, exist_ok=True)
    overrides = overrides or {}
    for k in rm.RAW_FILES:
        p = dst / f"{k}.parquet"
        if k in overrides:
            continue
        if p.is_symlink() or p.exists():
            p.unlink()
        os.symlink(os.path.join(fx_raw, f"{k}.parquet"), p)
    rm.write_manifest(dst, rm.build_manifest(dst, pulled_at, extra={"note": "selfcheck-synth"}))
    return dst


def _make_root_rdnull(fx: str, dst: Path) -> dict:
    """Gốc dữ liệu tạm = fixture (symlink) + ticker_financial thêm 1 dòng Release_Date NULL, time 2026-11-30
    (known = time vì NULL_RD_EFF_OFFSET_DAYS=0) ⇒ max(Release_Date<=asof) KHÔNG đổi nhưng tập known<=12-01 đổi."""
    shutil.rmtree(dst, ignore_errors=True)
    (dst / "data" / "bq_cache").mkdir(parents=True)
    os.symlink(os.path.join(fx, "mike"), dst / "mike")
    for e in os.listdir(os.path.join(fx, "data")):
        if e != "bq_cache":
            os.symlink(os.path.join(fx, "data", e), dst / "data" / e)
    for e in os.listdir(os.path.join(fx, "data", "bq_cache")):
        if e != "ticker_financial.parquet":
            os.symlink(os.path.join(fx, "data", "bq_cache", e), dst / "data" / "bq_cache" / e)
    tf = pd.read_parquet(os.path.join(fx, "data", "bq_cache", "ticker_financial.parquet"))
    ok = tf[tf["BVPS"].notna() & (tf["OShares"] > 0)]
    tk = sorted(ok["ticker"].unique())[0]
    row = ok[ok["ticker"] == tk].sort_values("time").tail(1).copy()
    row["time"] = type(row["time"].iloc[0])("2026-11-30") if isinstance(row["time"].iloc[0], str) else pd.Timestamp("2026-11-30").date()
    row["Release_Date"] = None
    pd.concat([tf, row], ignore_index=True).to_parquet(dst / "data" / "bq_cache" / "ticker_financial.parquet", index=False)
    return {"ticker": tk, "added_time": "2026-11-30", "Release_Date": None}


def _daily(base: list[str], asof: str, *extra: str) -> dict:
    r = _run(base + ["--asof", asof, *extra])
    out = {"rc": r.returncode, "stderr_tail": r.stderr[-600:]}
    if r.stdout.strip():
        try:
            out["out"] = json.loads(r.stdout.strip().splitlines()[-1])
        except json.JSONDecodeError:
            out["stdout_tail"] = r.stdout[-400:]
    return out


def _meta(out_dir: Path) -> dict:
    p = out_dir / "pillar2_v22_shadow_latest.meta.json"
    return json.loads(p.read_text()) if p.exists() else {}


def _event_diff(a_csv: str, b_csv: str, cols: list[str]) -> dict:
    a = pd.read_csv(a_csv, low_memory=False)
    b = pd.read_csv(b_csv, low_memory=False)
    return _cmp_frames(a[["ticker"] + cols], b[["ticker"] + cols])


# ------------------------------------------------------------------------------------------- UNIT (in-process)
def unit_checks() -> dict:
    sys.path.insert(0, str(HERE))
    import raw_manifest as rm
    import run_shadow_v22 as rs
    res: dict = {}
    T = pd.Timestamp

    # (u1) lịch phiên độc lập: 2026-11-24 = nghỉ lễ (vn_market.is_holiday) ⇒ không là phiên; gap = phiên thiếu dữ liệu
    cal = rs.session_calendar(T("2026-11-16"), T("2026-12-04"))
    cal_s = [str(pd.Timestamp(x).date()) for x in cal]
    obs = [x for x in cal if str(pd.Timestamp(x).date()) != "2026-11-25"]
    res["u1_calendar"] = {"has_1124": "2026-11-24" in cal_s, "has_1123_1125": "2026-11-23" in cal_s and "2026-11-25" in cal_s,
                          "gaps_when_1125_missing": rs.calendar_gaps(obs, T("2026-12-01"))["gaps"],
                          "sessions_1120_to_1130": rs.sessions_between(cal, T("2026-11-20"), T("2026-11-30")),
                          "sessions_1120_to_1201": rs.sessions_between(cal, T("2026-11-20"), T("2026-12-01"))}
    u = res["u1_calendar"]
    u["PASS"] = (not u["has_1124"] and u["has_1123_1125"] and u["gaps_when_1125_missing"] == ["2026-11-25"]
                 and u["sessions_1120_to_1130"] == 5 and u["sessions_1120_to_1201"] == 6)

    # (u2) l2_guard: biên ĐÚNG 5 (hiện) / 6 (ẩn) phiên; nguồn trễ nhất quyết định; hồi phục; độ phủ thiếu ⇒ lùi ngày
    days = [d for d in pd.bdate_range("2026-09-01", "2026-11-20") if not rs.is_holiday(d.date())]
    full = pd.Series(70, index=pd.DatetimeIndex(days))
    cal2 = rs.session_calendar(T("2026-09-01"), T("2026-12-31"))
    g5 = rs.l2_guard({"ff": full, "pf": full}, cal2, T("2026-11-30"))
    g6 = rs.l2_guard({"ff": full, "pf": full}, cal2, T("2026-12-01"))
    lag = rs.l2_guard({"ff": full, "pf": full[full.index <= T("2026-11-10")]}, cal2, T("2026-11-25"))
    rec_s = pd.concat([full, pd.Series(70, index=pd.DatetimeIndex([T("2026-11-23"), T("2026-11-25"), T("2026-11-26")]))])
    rec = rs.l2_guard({"ff": rec_s, "pf": rec_s}, cal2, T("2026-12-01"))
    thin = full.copy()
    thin.iloc[-1] = 10  # ngày 11-20 chỉ 10/70 mã
    gthin = rs.l2_guard({"ff": full, "pf": thin}, cal2, T("2026-11-30"))
    empty = rs.l2_guard({"ff": full, "pf": pd.Series(dtype="int64")}, cal2, T("2026-11-30"))
    c35, c34 = full.copy(), full.copy()
    c35.iloc[-1], c34.iloc[-1] = 35, 34  # biên L2_COVERAGE_MIN_RATIO=0.5: 35/70 giữ 11-20, 34/70 lùi 11-19
    e35 = rs.l2_guard({"ff": full, "pf": c35}, cal2, T("2026-11-30"))["by_src"]["pf"]["eff_date"]
    e34 = rs.l2_guard({"ff": full, "pf": c34}, cal2, T("2026-11-30"))["by_src"]["pf"]["eff_date"]
    res["u2_l2_guard"] = {
        "s5": [g5["stale_sessions"], g5["stale"]], "s6": [g6["stale_sessions"], g6["stale"]],
        "lag_src": [lag["guard_src"], lag["stale"]], "recovered": [rec["stale_sessions"], rec["stale"]],
        "thin": [gthin["by_src"]["pf"]["eff_date"], gthin["stale_sessions"], gthin["stale"], gthin["by_src"]["pf"]["cov_ratio_at_max"]],
        "empty_src": [empty["guard_src"], empty["stale"]], "cov_edge_35_34": [e35, e34]}
    res["u2_l2_guard"]["PASS"] = (g5["stale_sessions"] == 5 and not g5["stale"] and g6["stale_sessions"] == 6 and g6["stale"]
                                  and lag["guard_src"] == "pf" and lag["stale"] and rec["stale_sessions"] == 3 and not rec["stale"]
                                  and gthin["by_src"]["pf"]["eff_date"] == "2026-11-19" and gthin["stale_sessions"] == 6
                                  and gthin["stale"] and empty["guard_src"] == "pf" and empty["stale"]
                                  and e35 == "2026-11-20" and e34 == "2026-11-19")

    # (u3) read_latest — MỌI nhánh, trên tmpdir
    def mk(dirp: Path, meta_over: dict | None = None, df_over=None, raw_bytes: bytes | None = None) -> str:
        dirp.mkdir(parents=True, exist_ok=True)
        d = pd.DataFrame({c: [1.5, 2.5] for c in rs.CONSUMER_COLS})
        d = d.assign(ticker=["AAA", "BBB"], potential_score=[80.0, 50.0], p2_quartile_route_ig=["Q4", "Q2"],
                     ITF_ARCHETYPE=["X_RAW", "Y_RAW"], itf_archetype_display=["X_RAW", "Y_RAW"],
                     itf_badge_status=["OK", "OK"], insider_sell_warning=[True, False],
                     risk_flags_summary=["INSIDER_SELL_WARNING;CAPITAL_RAISE_PENDING", ""],
                     INSIDER_REVERSAL_FLAG=["INSIDER_BEAR_WATCH", "NONE"],
                     itf_l2_stale=[False, False], itf_l2_stale_days=[3, 3], itf_l2_max_date=["2026-11-27"] * 2,
                     itf_l2_avail=[True, True], ITF_EXTRA_RAW=[9.0, 9.0])
        if df_over is not None:
            d = df_over(d)
        b = raw_bytes if raw_bytes is not None else d.to_csv(index=False).encode()
        (dirp / rs.LATEST_NAME).write_bytes(b)
        meta = {"p2_asof": "2026-11-27", "itf_asof": "2026-12-01", "rows": len(d), "itf_l2_stale": False,
                "raw_guard": {"insider_stale": False, "ca_stale": False}, "csv_sha256": hashlib.sha256(b).hexdigest(),
                "p2_ttl_days": 35, "itf_ttl_days": 5}
        meta.update(meta_over or {})
        (dirp / (rs.LATEST_NAME[:-4] + ".meta.json")).write_text(meta if isinstance(meta, str) else json.dumps(meta))
        return str(dirp)

    now = pd.Timestamp("2026-12-02 09:00").to_pydatetime().replace(tzinfo=rs._ICT)
    rl = {}
    with tempfile.TemporaryDirectory() as td:
        tdp = Path(td)
        ok = rs.read_latest(mk(tdp / "ok"), now)
        rl["ok_df"] = ok is not None
        rl["ok_allowlist_exact"] = ok is not None and list(ok.columns) == list(rs.CONSUMER_COLS)
        rl["ok_values_intact"] = ok is not None and all(ok[c].tolist() == [1.5, 2.5] for c in rs.ITF_VALUE_COLS + rs.INSIDER_VALUE_COLS
                                                       if c not in ("INSIDER_REVERSAL_FLAG",))
        rl["helper_ok"] = rs.itf_archetype_display("AAA", ok) == "X_RAW" and rs.itf_archetype_display("ZZZ", ok) is None
        _hb = pd.DataFrame({"ticker": ["AAA"], "itf_badge_status": ["HIDDEN_L2_STALE"], "itf_archetype_display": ["X_RAW"]})
        rl["helper_badge_guard"] = rs.itf_archetype_display("AAA", _hb) is None
        rl["helper_none_when_read_none"] = rs.itf_archetype_display("AAA", out_dir=str(tdp / "does_not_exist"), now=now) is None
        rl["ok_keeps_display_insider"] = ok is not None and ok["itf_archetype_display"].tolist() == ["X_RAW", "Y_RAW"] \
            and bool(ok["insider_sell_warning"].iloc[0]) and "INSIDER_SELL_WARNING" in ok["risk_flags_summary"].iloc[0]
        (tdp / "nometa").mkdir()
        (tdp / "nometa" / rs.LATEST_NAME).write_text("ticker\nAAA\n")
        rl["missing_meta_none"] = rs.read_latest(str(tdp / "nometa"), now) is None
        d_bad = mk(tdp / "badjson")
        (Path(d_bad) / (rs.LATEST_NAME[:-4] + ".meta.json")).write_text("{not json")
        rl["bad_json_none"] = rs.read_latest(d_bad, now) is None
        d_list = mk(tdp / "listmeta")
        (Path(d_list) / (rs.LATEST_NAME[:-4] + ".meta.json")).write_text("[1,2]")
        rl["meta_list_none"] = rs.read_latest(d_list, now) is None
        rl["no_sha_key_none"] = rs.read_latest(mk(tdp / "nosha", {"csv_sha256": None}), now) is None
        rl["sha_mismatch_none"] = rs.read_latest(mk(tdp / "shamis", {"csv_sha256": "0" * 64}), now) is None
        rl["p2_asof_empty_none"] = rs.read_latest(mk(tdp / "p2e", {"p2_asof": ""}), now) is None
        rl["p2_asof_missing_none"] = rs.read_latest(mk(tdp / "p2m", {"p2_asof": None}), now) is None
        rl["p2_asof_nat_none"] = rs.read_latest(mk(tdp / "p2n", {"p2_asof": "NaT"}), now) is None
        rl["p2_asof_garbage_none"] = rs.read_latest(mk(tdp / "p2g", {"p2_asof": "2026-13-45"}), now) is None
        rl["itf_asof_empty_none"] = rs.read_latest(mk(tdp / "ie", {"itf_asof": ""}), now) is None
        rl["p2_future_none"] = rs.read_latest(mk(tdp / "p2f", {"p2_asof": "2026-12-03", "itf_asof": "2026-12-03"}), now) is None
        rl["itf_future_none"] = rs.read_latest(mk(tdp / "if", {"itf_asof": "2026-12-05"}), now) is None
        rl["p2_after_itf_none"] = rs.read_latest(mk(tdp / "p2gt", {"p2_asof": "2026-12-01", "itf_asof": "2026-11-30"}), now) is None
        rl["p2_ttl_consumer_const"] = rs.read_latest(mk(tdp / "p2ttl", {"p2_asof": "2026-10-27", "p2_ttl_days": 9999}), now) is None
        rl["p2_ttl_edge_35_ok"] = rs.read_latest(mk(tdp / "p2ttl35", {"p2_asof": "2026-10-28"}), now) is not None
        it = rs.read_latest(mk(tdp / "itfttl", {"itf_asof": "2026-11-26", "p2_asof": "2026-11-26", "itf_ttl_days": 9999}), now)
        rl["itf_ttl_masks_all_itf_ins"] = it is not None and all(it[c].isna().all() for c in rs.ITF_VALUE_COLS + rs.INSIDER_VALUE_COLS)
        rl["itf_ttl_helper_none"] = rs.itf_archetype_display("AAA", it) is None
        rl["itf_ttl_masks"] = it is not None and it["itf_archetype_display"].isna().all() \
            and (it["itf_badge_status"] == "HIDDEN_ITF_TTL").all() and not it["insider_sell_warning"].any() \
            and not it["risk_flags_summary"].str.contains("INSIDER_SELL_WARNING").any() \
            and it["risk_flags_summary"].str.contains("ITF_TTL_STALE").all() \
            and it["risk_flags_summary"].iloc[0].startswith("CAPITAL_RAISE_PENDING")
        it5 = rs.read_latest(mk(tdp / "itf5", {"itf_asof": "2026-11-27"}), now)
        rl["itf_ttl_edge_5_ok"] = it5 is not None and bool(it5["insider_sell_warning"].iloc[0])
        l2 = rs.read_latest(mk(tdp / "l2", {"itf_l2_stale": True}), now)
        rl["l2_stale_hides_archetype"] = l2 is not None and l2["itf_archetype_display"].isna().all() \
            and (l2["itf_badge_status"] == "HIDDEN_L2_STALE").all() and "ITF_ARCHETYPE" not in l2.columns
        rl["l2_stale_masks_each_l2_col"] = l2 is not None and all(l2[c].isna().all() for c in rs.L2_MASK_COLS) \
            and set(rs.L2_DEP_COLS) <= set(rs.L2_MASK_COLS) and {"ITF_PERSIST_vs_MR", "ITF_MACRO_SYNC", "ITF_LIQ_FRICTION",
                                                                  "itf_flow_type_l2prop", "ITF_Behavioral_L1L2"} <= set(rs.L2_MASK_COLS)
        rl["l2_stale_keeps_l1_and_insider"] = l2 is not None and all(l2[c].tolist() == [1.5, 2.5] for c in
            ("ITF_FLOW_TYPE_L1", "ITF_HERD_MANIP_L1", "ITF_CleanRisk_L1", "ins_net_osh_90d")) \
            and bool(l2["insider_sell_warning"].iloc[0])
        rl["l2_stale_helper_none"] = rs.itf_archetype_display("AAA", l2) is None
        rl["no_raw_l2_cols_ever"] = l2 is not None and not {"ITF_ARCHETYPE", "itf_l2_avail", "ITF_EXTRA_RAW", "itf_l2_stale_days",
                                                            "itf_l2_max_date"} & set(l2.columns)
        l2c = rs.read_latest(mk(tdp / "l2col", df_over=lambda d: d.assign(itf_l2_stale=[True, True])), now)
        rl["l2_stale_col_hides"] = l2c is not None and l2c["itf_archetype_display"].isna().all() \
            and l2c["ITF_FLOW_TYPE"].isna().all()
        rl["l2_meta_missing_fail_closed"] = (lambda x: x is not None and x["itf_archetype_display"].isna().all())(
            rs.read_latest(mk(tdp / "l2miss", {"itf_l2_stale": None}), now))
        ins = rs.read_latest(mk(tdp / "rawins", {"raw_guard": {"insider_stale": True, "ca_stale": False}}), now)
        rl["raw_insider_masks_ins_cols_keeps_itf"] = ins is not None and all(ins[c].isna().all() for c in rs.INSIDER_VALUE_COLS) \
            and ins["ITF_FLOW_TYPE"].tolist() == [1.5, 2.5] and ins["itf_archetype_display"].tolist() == ["X_RAW", "Y_RAW"]
        rl["raw_insider_stale_masks"] = ins is not None and not ins["insider_sell_warning"].any() \
            and ins["risk_flags_summary"].str.contains("RAW_STALE_INSIDER").all() \
            and not ins["risk_flags_summary"].str.contains("INSIDER_SELL_WARNING").any()
        nrg = rs.read_latest(mk(tdp / "norg", {"raw_guard": None}), now)
        rl["raw_guard_missing_fail_closed"] = nrg is not None and not nrg["insider_sell_warning"].any()
        rl["rows_mismatch_none"] = rs.read_latest(mk(tdp / "rows", {"rows": 3}), now) is None
        rl["missing_required_col_none"] = rs.read_latest(
            mk(tdp / "req", df_over=lambda d: d.drop(columns=["itf_archetype_display"])), now) is None
        rl["missing_allowlist_col_none"] = rs.read_latest(
            mk(tdp / "req2", df_over=lambda d: d.drop(columns=["ITF_MACRO_SYNC"])), now) is None
        # đọc MỘT lần: read_csv phải nhận bytes (BytesIO), không phải đường dẫn
        _orig_rc, seen = rs.pd.read_csv, []
        rs.pd.read_csv = lambda src, *a, **k: (seen.append(type(src).__name__), _orig_rc(src, *a, **k))[1]
        try:
            rs.read_latest(mk(tdp / "bytes1"), now)
        finally:
            rs.pd.read_csv = _orig_rc
        rl["parse_from_same_bytes"] = seen == ["BytesIO"]
        rl["empty_csv_none"] = rs.read_latest(mk(tdp / "emptycsv", raw_bytes=b""), now) is None
        rl["missing_dir_none"] = rs.read_latest(str(tdp / "does_not_exist"), now) is None
        rl["default_now_no_exc"] = isinstance(rs.read_latest(mk(tdp / "nownone")), (pd.DataFrame, type(None)))
    res["u3_read_latest"] = {**rl, "PASS": all(v for v in rl.values())}

    # (u4) bank AQ stale theo quý kỳ vọng (score_v2c3) — known Q2=08-14 (chưa stale), Q3=11-14 (từ đây Q2 stale)
    import score_v2c3 as p4
    bq = pd.Series(["2026Q2"] * 4 + ["2026Q3", None])
    tt = pd.Series(pd.to_datetime(["2026-08-14", "2026-11-14", "2026-11-15", "2026-12-01", "2026-12-01", "2026-12-01"]))
    st = p4.bank_aq_stale_by_quarter(bq, tt).tolist()
    res["u4_bank_aq"] = {"stale": st, "PASS": st == [False, True, True, True, False, False]}

    # (u5) flock chung: tiến trình khác giữ khoá ⇒ pipeline_lock(wait 2s) từ chối; khoá prod mặc định trùng nhau
    with tempfile.TemporaryDirectory() as td:
        lk = Path(td) / "pipeline.lock"
        holder = subprocess.Popen([PY, "-c", "import sys,time;sys.path.insert(0,%r);import raw_manifest as rm;"
                                   "from pathlib import Path\nwith rm.pipeline_lock(Path(%r)):\n print('held',flush=True);time.sleep(8)"
                                   % (str(HERE), str(lk))], stdout=subprocess.PIPE, text=True)
        holder.stdout.readline()
        refused = False
        try:
            with rm.pipeline_lock(lk, wait_s=2):
                pass
        except SystemExit:
            refused = True
        holder.wait()
        with rm.pipeline_lock(lk, wait_s=2):
            reacquired = True
    pr_default = Path(os.path.join(WC_REAL, "data", "pillar2_live", "raw")).parent / "pipeline.lock"

    class _A:
        lock_file = None
        state_dir = os.path.join(WC_REAL, "data", "pillar2_live", "state")
    res["u5_lock"] = {"refused_while_held": refused, "reacquired_after": reacquired,
                      "same_default_path": str(rs._lock_path(_A())) == str(pr_default),
                      "PASS": refused and reacquired and str(rs._lock_path(_A())) == str(pr_default)}

    # (u6) raw manifest: thiếu manifest / sha lệch / thiếu file ⇒ lỗi
    with tempfile.TemporaryDirectory() as td:
        tdp = Path(td)
        for k in rm.RAW_FILES:
            pd.DataFrame({"time": pd.to_datetime(["2026-12-01"]), "snapshot_date": pd.to_datetime(["2026-12-01"]),
                          "public_date": pd.to_datetime(["2026-12-01"]), "ingested_at": pd.to_datetime(["2026-12-01"])}
                         ).to_parquet(tdp / f"{k}.parquet")
        e0 = rm.verify_raw_dir(tdp)[1]
        rm.write_manifest(tdp, rm.build_manifest(tdp, "2026-12-02T01:00:00+0700"))
        e1 = rm.verify_raw_dir(tdp)[1]
        pd.DataFrame({"time": pd.to_datetime(["2026-12-02"])}).to_parquet(tdp / "insider_v2.parquet")
        e2 = rm.verify_raw_dir(tdp)[1]
        (tdp / "prop_flow_v2.parquet").unlink()
        e3 = rm.verify_raw_dir(tdp)[1]
    res["u6_raw_manifest"] = {"no_manifest": e0, "ok": e1, "sha_changed": e2, "missing_file": e3,
                              "PASS": bool(e0) and not e1 and any("insider_v2" in x for x in e2)
                              and any("prop_flow_v2" in x for x in e3)}
    res["u7_raw_guard_edges"] = _raw_guard_edges(rs, rm)
    res["u8_tet_calendar"] = _tet_calendar(rs, rm)
    res["u9_p2_cache_age"] = _p2_cache_age(rs)
    res["u10_n_in_universe"] = _n_in_universe(rs)
    res["u11_pull_raw_staging"] = _pull_raw_staging()
    res["u12_wrapper"] = wrapper_checks()
    res["ALL_PASS"] = all(v.get("PASS") for v in res.values() if isinstance(v, dict))
    return res


def _synth_raw(dirp: Path, rm, pulled: str, ins_max: str, ca_max: str) -> Path:
    """raw-dir tổng hợp nhỏ: 5 parquet 1 dòng + manifest khai pulled_at / max snapshot insider / max ingest CA."""
    dirp.mkdir(parents=True, exist_ok=True)
    for k in rm.RAW_FILES:
        dd = {"time": [pd.Timestamp("2026-11-20")]}
        if k == "insider_v2":
            dd = {"snapshot_date": [pd.Timestamp(ins_max)], "public_date": [pd.Timestamp(ins_max)]}
        if k == "ca_snapshot_v2":
            dd = {"ingested_at": [pd.Timestamp(ca_max)], "public_date": [pd.Timestamp(ca_max)]}
        pd.DataFrame(dd).to_parquet(dirp / f"{k}.parquet")
    rm.write_manifest(dirp, rm.build_manifest(dirp, pulled))
    return dirp


def _raw_guard_edges(rs, rm) -> dict:
    """Biên RIÊNG từng nguồn (lịch quan sát = thứ 2-6 tháng 11-12/2026 trừ 11-24): asof 12-01.
    Phiên trước 12-01: 11-30(1) 11-27(2) 11-26(3) 11-25(4) 11-23(5) 11-20(6) … 11-16(10) 11-13(11)."""
    T = pd.Timestamp
    obs = [d for d in pd.bdate_range("2026-10-01", "2026-12-04") if str(d.date()) != "2026-11-24"]
    asof = T("2026-12-01")
    cases = {  # tên: (pulled, insider_max, ca_max, kỳ vọng insider_stale, ca_stale)
        "fresh": ("2026-12-02T01:20:00+0700", "2026-12-01", "2026-12-01", False, False),
        "ins_lag3": ("2026-12-02T01:20:00+0700", "2026-11-26", "2026-12-01", False, False),
        "ins_lag4": ("2026-12-02T01:20:00+0700", "2026-11-25", "2026-12-01", True, False),
        "ca_lag10": ("2026-12-02T01:20:00+0700", "2026-12-01", "2026-11-16", False, False),
        "ca_lag11": ("2026-12-02T01:20:00+0700", "2026-12-01", "2026-11-13", False, True),
        "pull_lag1": ("2026-11-30T01:20:00+0700", "2026-12-01", "2026-12-01", False, False),
        "pull_lag2": ("2026-11-27T01:20:00+0700", "2026-12-01", "2026-12-01", True, True),
    }
    out = {}
    with tempfile.TemporaryDirectory() as td:
        for name, (pu, im, cm, e_ins, e_ca) in cases.items():
            g = rs.raw_guard(_synth_raw(Path(td) / name, rm, pu, im, cm), asof, observed=obs)
            out[name] = {"lag": g["lag_sessions"], "insider_stale": g["insider_stale"], "ca_stale": g["ca_stale"],
                         "ok": g["insider_stale"] == e_ins and g["ca_stale"] == e_ca}
    # che RIÊNG: insider stale chỉ che insider_sell_warning (CRP giữ); ca stale chỉ che CRP (insider giữ)
    base = pd.DataFrame({"in_universe": [True, True], "INSIDER_REVERSAL_FLAG": ["INSIDER_BEAR_WATCH", "NONE"],
                         "RE_LIQ_GATE_FAIL": [False, False], "forensic_excl_pit": [False, False],
                         "dil_unknown_flag": [False, False], "CAPITAL_RAISE_PENDING": [True, False],
                         "capital_raise_pending_detail": ["PP 2026", None], "bank_aq_stale": [False, False]})
    di = rs.descriptive_daily(base, False, {"insider_stale": True, "ca_stale": False})
    dc = rs.descriptive_daily(base, False, {"insider_stale": False, "ca_stale": True})
    out["mask_insider_only"] = bool(not di["insider_sell_warning"].any() and di["CAPITAL_RAISE_PENDING"].iloc[0]
                                    and "RAW_STALE_INSIDER" in di["risk_flags_summary"].iloc[0]
                                    and "RAW_STALE_CA" not in di["risk_flags_summary"].iloc[0])
    out["mask_ca_only"] = bool(dc["insider_sell_warning"].iloc[0] and not dc["CAPITAL_RAISE_PENDING"].any()
                               and "RAW_STALE_CA" in dc["risk_flags_summary"].iloc[0]
                               and "RAW_STALE_INSIDER" not in dc["risk_flags_summary"].iloc[0])
    out["PASS"] = all(v["ok"] for k, v in out.items() if isinstance(v, dict)) and out["mask_insider_only"] and out["mask_ca_only"]
    return out


def _tet_calendar(rs, rm) -> dict:
    """Nghỉ Tết 5 phiên CHƯA khai báo trong vn_market (02/2027: 08→12): lịch quan sát không đếm, không gap giả."""
    T = pd.Timestamp
    tet = {str(d.date()) for d in pd.bdate_range("2027-02-08", "2027-02-12")}
    obs = [d for d in pd.bdate_range("2026-12-01", "2027-02-26") if str(d.date()) not in tet and not rs.is_holiday(d.date())]
    out = {"is_holiday_declares_all_tet": all(rs.is_holiday(T(x).date()) for x in tet)}
    cal = rs.session_calendar(T("2027-02-01"), T("2027-02-16"), observed=obs)
    out["sessions_0205_to_0216"] = rs.sessions_between(cal, T("2027-02-05"), T("2027-02-16"))
    out["sessions_indep_0205_to_0216"] = rs.sessions_between(rs.session_calendar(T("2027-02-01"), T("2027-02-16")),
                                                             T("2027-02-05"), T("2027-02-16"))
    cg = rs.calendar_gaps(obs, T("2027-02-16"))
    out["gaps"], out["closures"] = cg["gaps"], cg["closures"]
    obs_hole = [d for d in obs if str(d.date()) != "2027-02-03"]  # 1 phiên thiếu dữ liệu THẬT ⇒ vẫn cảnh báo
    out["gaps_with_real_hole"] = rs.calendar_gaps(obs_hole, T("2027-02-16"))["gaps"]
    with tempfile.TemporaryDirectory() as td:
        g = rs.raw_guard(_synth_raw(Path(td) / "tet", rm, "2027-02-17T01:20:00+0700", "2027-02-05", "2027-02-05"),
                         T("2027-02-16"), observed=obs)
    out["raw_guard_after_tet"] = {"lag": g["lag_sessions"], "insider_stale": g["insider_stale"], "ca_stale": g["ca_stale"]}
    days = [d for d in obs if d <= T("2027-02-05")]
    fl = pd.Series(70, index=pd.DatetimeIndex(days))
    gl = rs.l2_guard({"ff": fl, "pf": fl}, cal, T("2027-02-16"))
    out["l2_after_tet"] = [gl["stale_sessions"], gl["stale"]]
    out["PASS"] = (out["sessions_0205_to_0216"] == 2 and (out["sessions_indep_0205_to_0216"] > 2 or out["is_holiday_declares_all_tet"])
                   and out["gaps"] == []
                   and out["closures"] == [["2027-02-08", "2027-02-12", 5]] and out["gaps_with_real_hole"] == ["2027-02-03"]
                   and not g["insider_stale"] and not g["ca_stale"] and out["l2_after_tet"] == [2, False])
    return out


def _p2_cache_age(rs) -> dict:
    """decide_p2_cache: tuổi 6 ngày ⇒ cache_hit; 7 ⇒ weekly_age_7d (biên P2_REFRESH_DAYS)."""
    T = pd.Timestamp
    out = {}
    with tempfile.TemporaryDirectory() as td:
        cf, cmf = Path(td) / "p2_cache.parquet", Path(td) / "p2_cache.meta.json"
        c = pd.DataFrame({k: [1.0] for k in rs.P2_COLS + ["p2_asof", "p2_in_universe"]}).assign(ticker=["AAA"])
        c.to_parquet(cf)
        fp = {"fin_known_sha256": "x", "code_sha256": "y", "inputs_sha256": {"a": "1"}}
        cmf.write_text(json.dumps({"p2_asof": "2026-11-20", "sha256": rs.sha256_file(cf), "fingerprint": fp}))
        for age in (6, 7):
            r, cache, _sk = rs.decide_p2_cache(cf, cmf, T("2026-11-20") + pd.Timedelta(days=age), fp, "auto")
            out[f"age{age}"] = r or ("cache_hit" if cache is not None else None)
        r, _c, _s = rs.decide_p2_cache(cf, cmf, T("2026-11-23"), {**fp, "code_sha256": "z"}, "auto")
        out["fp_changed"] = r
    out["PASS"] = out["age6"] == "cache_hit" and out["age7"] == "weekly_age_7d" and out["fp_changed"] == "fingerprint_changed:code_sha256"
    return out


def _n_in_universe(rs) -> dict:
    T = pd.Timestamp("2026-12-01")
    got = {}
    for n in (199, 200, 600, 601):
        try:
            got[n] = rs.check_n_in_universe(n, T) == n
        except SystemExit:
            got[n] = "STOP"
    return {"got": got, "PASS": got == {199: "STOP", 200: True, 600: True, 601: "STOP"}}


def _pull_raw_staging() -> dict:
    """pull_raw: (a) dọn .staging_* cũ khi khởi động; (b) SIGTERM giữa lúc kéo ⇒ thoát 143 và KHÔNG bỏ lại .staging_<pid>."""
    import signal
    import time
    out = {}
    with tempfile.TemporaryDirectory() as td:
        raw = Path(td) / "raw"
        (raw / ".staging_99999").mkdir(parents=True)
        (raw / ".staging_99999" / "x.parquet").write_bytes(b"0" * 1024)
        (raw / ".raw_manifest.json.1.tmp").write_text("{}")
        code = ("import sys,time;sys.path.insert(0,%r);import pull_raw as pr\n"
                "pr.bigquery.Client=lambda **k: None\n"
                "def slow(c):\n print('pulling',flush=True);time.sleep(60)\n"
                "pr.pull_corporate_action=slow\n"
                "sys.exit(pr.main(['--raw-dir',%r,'--lock-file',%r]))") % (str(HERE), str(raw), str(Path(td) / "pipeline.lock"))
        pr_ = subprocess.Popen([PY, "-c", code], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        line = pr_.stdout.readline()
        stg_during = sorted(p.name for p in raw.glob(".staging_*"))
        pr_.send_signal(signal.SIGTERM)
        try:
            rc = pr_.wait(timeout=20)
        except subprocess.TimeoutExpired:
            pr_.kill()
            rc = "hung"
        time.sleep(0.2)
        out = {"started": line.strip(), "staging_during": stg_during, "rc": rc,
               "left_after": sorted(p.name for p in raw.iterdir())}
    out["PASS"] = (out["started"] == "pulling" and out["staging_during"] == [f".staging_{pr_.pid}"] and out["rc"] == 143
                   and out["left_after"] == [])
    return out


# ------------------------------------------------------------------------------------------- WRAPPER (run_daily.sh)
_STUB = """#!/usr/bin/env bash
# stub PY cho selfcheck wrapper: chặn pull_raw / --daily (ghi log + meta giả), còn lại (--check-new) chạy python THẬT
case " $* " in
  *pull_raw.py*) echo "PULL" >> "$STUB_LOG"; exit "${STUB_PULL_RC:-0}" ;;
  *" --daily "*) echo "DAILY" >> "$STUB_LOG"; printf '{"itf_asof": "%s"}' "$STUB_ASOF" > "$PILLAR2_META"; exit "${STUB_DAILY_RC:-0}" ;;
esac
exec __PY__ "$@"
"""


def wrapper_checks(tz: str | None = "__inherit__") -> dict:
    """Extract-and-test run_daily.sh trong tmpdir: gốc WC giả (bq_cache/ticker + ticker_1m tối thiểu), PY = stub."""
    out = {}
    with tempfile.TemporaryDirectory() as td:
        tdp = Path(td)
        wc = tdp / "wc"
        (wc / "data" / "bq_cache" / "ticker").mkdir(parents=True)
        stub = tdp / "py_stub.sh"
        stub.write_text(_STUB.replace("__PY__", PY))
        stub.chmod(0o755)
        envf = tdp / "env.sh"
        envf.write_text("# env rỗng cho selfcheck\n")
        meta = wc / "data" / "pillar2_v22_shadow_latest.meta.json"
        log = tdp / "calls.log"

        def set_data(t_days: list[str], t1m_max: str):
            tk = pd.DataFrame({"ticker": "AAA", "time": pd.to_datetime(t_days), "Close": 10.0})
            tk.to_parquet(wc / "data" / "bq_cache" / "ticker" / "2026.parquet", index=False)
            t1 = tk[tk["time"] <= pd.Timestamp(t1m_max)]
            t1.to_parquet(wc / "data" / "bq_cache" / "ticker_1m.parquet", index=False)

        def run(asof_after: str = "", env_more: dict | None = None, env_file: Path | None = None) -> dict:
            log.write_text("")
            env = dict(os.environ)
            if tz != "__inherit__":
                env.pop("TZ", None) if tz is None else env.update({"TZ": tz})
            env.update({"PILLAR2_WC": str(wc), "PILLAR2_PY": str(stub), "PILLAR2_META": str(meta),
                        "PILLAR2_ENV_FILE": str(env_file or envf), "STUB_LOG": str(log), "STUB_ASOF": asof_after})
            env.update(env_more or {})
            r = subprocess.run(["bash", str(HERE / "run_daily.sh")], capture_output=True, text=True, env=env)
            lines = r.stdout.splitlines()
            x_lines = [ln for ln in lines if ln.startswith("❌ ")]
            return {"rc": r.returncode, "x_lines": x_lines, "calls": log.read_text().split(),
                    "tail": lines[-1] if lines else r.stderr[-300:]}

        dec = [str(d.date()) for d in pd.bdate_range("2026-11-02", "2026-12-04") if str(d.date()) != "2026-11-24"]
        upto = lambda x: [d for d in dec if d <= x]  # noqa: E731
        set_data(upto("2026-12-01"), "2026-12-01")
        out["s1_new"] = run("2026-12-01")
        out["s2_same_nolag"] = run()
        set_data(upto("2026-12-02"), "2026-12-01")
        out["s3_stuck_day1_lag1"] = run()
        set_data(upto("2026-12-03"), "2026-12-01")
        out["s4_stuck_day2_lag2"] = run()
        set_data(upto("2026-12-02"), "2026-12-02")
        meta.unlink()
        out["s5_new_daily_rc4"] = run("2026-12-02", {"STUB_DAILY_RC": "4"})
        meta.unlink()
        out["s6_pull_fail"] = run("2026-12-02", {"STUB_PULL_RC": "1"})
        # Tết chưa khai báo: ticker_1m kẹt 02-05, ticker có 02-15 (1 phiên sau Tết) ⇒ lag 1 phiên QUAN SÁT ⇒ SAME, không ❌
        tet = [str(d.date()) for d in pd.bdate_range("2027-01-25", "2027-02-15")
               if not ("2027-02-08" <= str(d.date()) <= "2027-02-12")]
        set_data(tet, "2027-02-05")
        meta.write_text(json.dumps({"itf_asof": "2027-02-05"}))
        out["s7_tet_lag1_same"] = run()
        out["s8_env_missing"] = run(env_file=tdp / "nope.sh")
        lockf = wc / "data" / "pillar2_live" / "run_daily.sh.lock"
        lockf.parent.mkdir(parents=True, exist_ok=True)
        holder = subprocess.Popen(["flock", str(lockf), "sleep", "6"])
        import time
        time.sleep(0.5)
        out["s9_locked"] = run()
        holder.wait()

    def ok(r, rc, n_x, calls, needle=None):
        return r["rc"] == rc and len(r["x_lines"]) == n_x and r["calls"] == calls             and (needle is None or (len(r["x_lines"]) == 1 and needle in r["x_lines"][0]))
    out["PASS"] = bool(
        ok(out["s1_new"], 0, 0, ["PULL", "DAILY"]) and ok(out["s2_same_nolag"], 0, 0, [])
        and ok(out["s3_stuck_day1_lag1"], 0, 0, []) and ok(out["s4_stuck_day2_lag2"], 4, 1, [], "ASOF_LAG")
        and ok(out["s5_new_daily_rc4"], 4, 1, ["PULL", "DAILY"], "ASOF_LAG") and ok(out["s6_pull_fail"], 1, 1, ["PULL"], "pull_raw")
        and ok(out["s7_tet_lag1_same"], 0, 0, []) and ok(out["s8_env_missing"], 2, 1, [], "env")
        and ok(out["s9_locked"], 75, 1, [], "lượt trước"))
    return out


# ------------------------------------------------------------------------------------------- FULL (fixture)
def full(fx: str, work: str, skip_old: bool) -> dict:
    W = Path(work)
    W.mkdir(parents=True, exist_ok=True)
    fx_raw = os.path.join(fx, "raw")
    res: dict = {"fixture": fx, "work": work, "checks": {}}
    ck = res["checks"]
    before = _guard_hashes()
    prod_state = Path(WC_REAL) / "data" / "pillar2_live" / "state"
    prod_latest = [Path(WC_REAL) / "data" / f for f in ("pillar2_v22_shadow_latest.csv", "pillar2_v22_shadow_latest.meta.json")]
    prod_before = {str(p): (_sha(p) if p.exists() else None) for p in prod_latest} | {"state_exists": prod_state.exists()}
    man_ok = subprocess.run(["sha256sum", "-c", "--quiet", "MANIFEST.sha256"], cwd=fx, capture_output=True).returncode == 0
    ck["fixture_manifest_before"] = man_ok
    ck["u_unit"] = unit_checks()
    ck["u_unit"]["PASS"] = ck["u_unit"]["ALL_PASS"]
    raw = str(_make_raw(W / "raw_fx", fx_raw, FIXTURE_PULLED_AT))

    # (i) parity cũ vs mới trên cùng fixture, asof 2026-12-01
    old_csv = W / "old" / "pillar2_rating_eval_20261203" / "out" / "pillar2_v22_descriptive_shadow_current.csv"
    if not skip_old or not old_csv.exists():
        b = subprocess.run(["bash", str(HERE / "tools" / "old_harness" / "build_old_harness.sh"), fx, str(W / "old")],
                           capture_output=True, text=True)
        assert b.returncode == 0, b.stderr
        o = subprocess.run(["bash", str(W / "old" / "run_old.sh"), "2026-12-01"], capture_output=True, text=True)
        assert o.returncode == 0, o.stderr[-2000:]
    new_csv = str(W / "new_1201.csv")
    e = _emit(fx, raw, "2026-12-01", new_csv)
    par = compare(new_csv, str(old_csv)) if e["rc"] == 0 else {"PASS": False, "emit": e}
    ck["i_parity"] = {k: par.get(k) for k in ("PASS", "PASS_ALL_COLS", "rows_new", "rows_old", "max_score_diff",
                                             "key_mismatch", "strategy_tokens", "cols_not_identical", "emit")}
    ck["i_parity"]["PASS"] = bool(par.get("PASS") and par.get("PASS_ALL_COLS"))
    # (5) lệch ticker_1m vs ticker trong fixture (ticker 12-03, ticker_1m 12-01) phải được BÁO
    so = e.get("stdout", {})
    ck["v5_asof_lag"] = {"ticker_max": so.get("ticker_max"), "ticker_1m_max": so.get("ticker_1m_max"),
                         "asof_lag_sessions": so.get("asof_lag_sessions"), "n_in_universe": so.get("n_in_universe"),
                         "PASS": so.get("ticker_max") == "2026-12-03" and so.get("ticker_1m_max") == "2026-12-01"
                         and so.get("asof_lag_sessions") == 2 and 200 <= (so.get("n_in_universe") or 0) <= 600}

    # (iv) 3-TZ determinism (byte-identical frame)
    shas = {"inherit": e.get("sha256")}
    for label, kw in (("unset", {"unset_tz": True}), ("NY", {"env_extra": {"TZ": "America/New_York"}}),
                      ("ICT", {"env_extra": {"TZ": "Asia/Ho_Chi_Minh"}})):
        shas[label] = _emit(fx, raw, "2026-12-01", str(W / f"tz_{label}.csv"), **kw).get("sha256")
    ck["iv_3tz"] = {"sha256": shas, "PASS": len(set(shas.values())) == 1 and None not in shas.values()}

    # (ii) guard L2 end-to-end: biên 5 phiên (@11-30 hiện) / 6 phiên (@12-01 ẩn); prop_flow cắt 11-10 ⇒ ẩn;
    #      prop_flow nạp THIẾU ngày 11-20 (10 mã) ⇒ lùi 11-19 ⇒ @11-30 = 6 phiên ⇒ ẩn
    g5 = _emit(fx, raw, "2026-11-30", str(W / "g_b5.csv"))
    d5 = pd.read_csv(W / "g_b5.csv", low_memory=False) if g5["rc"] == 0 else None
    d6 = pd.read_csv(new_csv, low_memory=False) if e["rc"] == 0 else None
    raw_cut = W / "raw_pf_cut"
    raw_cut.mkdir(exist_ok=True)
    _write_flow_subset(os.path.join(fx_raw, "prop_flow_v2.parquet"), str(raw_cut / "prop_flow_v2.parquet"), "2026-11-10")
    _make_raw(raw_cut, fx_raw, FIXTURE_PULLED_AT, overrides={"prop_flow_v2": True})
    g2 = _emit(fx, str(raw_cut), "2026-11-25", str(W / "g_pfcut.csv"))
    d2 = pd.read_csv(W / "g_pfcut.csv", low_memory=False) if g2["rc"] == 0 else None
    raw_thin = W / "raw_pf_thin"
    raw_thin.mkdir(exist_ok=True)
    _write_flow_subset(os.path.join(fx_raw, "prop_flow_v2.parquet"), str(raw_thin / "prop_flow_v2.parquet"), None, thin_last_to=10)
    _make_raw(raw_thin, fx_raw, FIXTURE_PULLED_AT, overrides={"prop_flow_v2": True})
    gt = _emit(fx, str(raw_thin), "2026-11-30", str(W / "g_thin.csv"))
    dt_ = pd.read_csv(W / "g_thin.csv", low_memory=False) if gt["rc"] == 0 else None

    def shown(d):
        return d is not None and bool((~d["itf_l2_stale"]).all() and (d["itf_badge_status"] == "OK").all()
                                      and (d["itf_archetype_display"].fillna("") == d["ITF_ARCHETYPE"].fillna("")).all()
                                      and not d["risk_flags_summary"].fillna("").str.contains("L2_STALE").any())

    def hidden(d):
        return d is not None and bool(d["itf_l2_stale"].all() and (d["itf_archetype_display"].fillna("") == "").all()
                                      and (d["itf_badge_status"] == "HIDDEN_L2_STALE").all()
                                      and d["risk_flags_summary"].fillna("").str.contains("L2_STALE").all())
    ck["ii_guard_l2"] = {
        "b5_1130": {"sessions": None if d5 is None else int(d5["itf_l2_stale_sessions"].iloc[0]), "shown": shown(d5)},
        "b6_1201": {"sessions": None if d6 is None else int(d6["itf_l2_stale_sessions"].iloc[0]), "hidden": hidden(d6)},
        "pfcut_1125": {"guard_src": None if d2 is None else d2["itf_l2_guard_src"].iloc[0], "hidden": hidden(d2)},
        "pf_thin_1130": {"guard_date": None if dt_ is None else dt_["itf_l2_guard_date"].iloc[0],
                         "sessions": None if dt_ is None else int(dt_["itf_l2_stale_sessions"].iloc[0]), "hidden": hidden(dt_),
                         "itf_pf_max_date": None if dt_ is None else dt_["itf_pf_max_date"].iloc[0]},
        "rc": [g5["rc"], g2["rc"], gt["rc"]]}
    gi = ck["ii_guard_l2"]
    gi["PASS"] = bool(gi["b5_1130"]["sessions"] == 5 and gi["b5_1130"]["shown"] and gi["b6_1201"]["sessions"] == 6
                      and gi["b6_1201"]["hidden"] and gi["pfcut_1125"]["guard_src"] == "pf" and gi["pfcut_1125"]["hidden"]
                      and gi["pf_thin_1130"]["guard_date"] == "2026-11-19" and gi["pf_thin_1130"]["sessions"] == 6
                      and gi["pf_thin_1130"]["hidden"] and gi["pf_thin_1130"]["itf_pf_max_date"] == "2026-11-20")

    # (iii) P2 bất biến khi KHÔNG có L2: foreign_flow + prop_flow cắt về 2018-12-31 (L2 vắng mặt ~8 năm)
    raw_nol2 = W / "raw_no_l2"
    raw_nol2.mkdir(exist_ok=True)
    for f in ("foreign_flow_v2", "prop_flow_v2"):
        _write_flow_subset(os.path.join(fx_raw, f"{f}.parquet"), str(raw_nol2 / f"{f}.parquet"), "2018-12-31")
    _make_raw(raw_nol2, fx_raw, FIXTURE_PULLED_AT, overrides={"foreign_flow_v2": True, "prop_flow_v2": True})
    g3 = _emit(fx, str(raw_nol2), "2026-12-01", str(W / "nol2.csv"))
    if g3["rc"] == 0:
        a = pd.read_csv(new_csv, low_memory=False).set_index("ticker")
        b2 = pd.read_csv(W / "nol2.csv", low_memory=False).set_index("ticker")
        p2c = ["potential_score", "p2_quartile_route_ig", "p2_rank_pct_route_ig", "c1_durability", "c2_cf_quality",
               "c3_cap_alloc", "c4_growth", "c5_risk", "engine_label"]
        diff = {}
        for c in p2c:
            if pd.api.types.is_numeric_dtype(a[c]):
                x, y = a[c].to_numpy(float), b2.loc[a.index, c].to_numpy(float)
                diff[c] = int(((np.abs(x - y) > TOL) | (np.isnan(x) != np.isnan(y))).sum())
            else:
                diff[c] = int((a[c].astype(str) != b2.loc[a.index, c].astype(str)).sum())
        ck["iii_p2_independent_of_l2"] = {"n_diff": diff, "PASS": all(v == 0 for v in diff.values())}
        # tập trục ITF ĐỔI khi bỏ L2 (đo, không tin đọc code) phải ⊆ L2_MASK_COLS của read_latest (không rò khi L2 stale)
        sys.path.insert(0, str(HERE))
        import run_shadow_v22 as rs
        itf_d = {}
        for c in rs.ITF_VALUE_COLS:
            x, y = a[c].to_numpy(float), b2.loc[a.index, c].to_numpy(float)
            itf_d[c] = int(((np.abs(x - y) > TOL) | (np.isnan(x) != np.isnan(y))).sum())
        changed = sorted(c for c, v in itf_d.items() if v)
        ck["iii_l2_dependency_measured"] = {"n_diff": itf_d, "changed": changed,
                                            "not_masked": sorted(set(changed) - set(rs.L2_MASK_COLS)),
                                            "PASS": bool(changed) and set(changed) <= set(rs.L2_MASK_COLS)}
    else:
        ck["iii_p2_independent_of_l2"] = {"PASS": False, "run": g3}

    # (v) --daily: cache P2 + invalidation fingerprint + cờ sự kiện luôn tươi. rc 4 = ASOF_LAG (fixture có lệch thật).
    out_d, st_d = W / "daily_out", W / "daily_state"
    for p in (out_d, st_d):
        shutil.rmtree(p, ignore_errors=True)
    lockf = str(W / "pipeline.lock")

    def base(root=fx, rawd=raw, st=st_d, od=out_d):
        return ["--root", root, "--raw-dir", rawd, "--out-dir", str(od), "--state-dir", str(st), "--lock-file", lockf, "--daily"]
    R = {}
    R["s1_1120"] = _daily(base(), "2026-11-20")
    R["s2_1127_skip"] = _daily(base(), "2026-11-27", "--p2-refresh", "skip")
    R["s3_1127"] = _daily(base(), "2026-11-27")
    s3_sha = _sha(out_d / "pillar2_v22_shadow_latest.csv") if R["s3_1127"]["rc"] in (0, 4) else None
    shutil.copy(out_d / "pillar2_v22_shadow_latest.csv", W / "daily_s3_1127.csv")
    R["s4_1127"] = _daily(base(), "2026-11-27")
    s4_sha = _sha(out_d / "pillar2_v22_shadow_latest.csv") if R["s4_1127"]["rc"] in (0, 4) else None
    R["s5_1201"] = _daily(base(), "2026-12-01")
    m5 = _meta(out_d)
    shutil.copy(out_d / "pillar2_v22_shadow_latest.csv", W / "daily_s5_1201.csv")
    snap = W / "state_after_s5"
    shutil.rmtree(snap, ignore_errors=True)
    shutil.copytree(st_d, snap)

    def fresh_state(tag):
        p = W / f"state_{tag}"
        shutil.rmtree(p, ignore_errors=True)
        shutil.copytree(snap, p)
        return p
    st6 = fresh_state("tamper")
    with open(st6 / "p2_cache.parquet", "ab") as f:
        f.write(b"\0")
    R["s6_tamper"] = _daily(base(st=st6, od=W / "out_tamper"), "2026-12-01")
    root_rd = W / "root_rdnull"
    rd_info = _make_root_rdnull(fx, root_rd)
    st7 = fresh_state("rdnull")
    R["s7_rdnull"] = _daily(base(root=str(root_rd), st=st7, od=W / "out_rdnull"), "2026-12-01")
    m7 = _meta(W / "out_rdnull")
    st8 = fresh_state("before")
    R["s8_before"] = _daily(base(st=st8, od=W / "out_before"), "2026-11-25")
    st9 = fresh_state("force")
    R["s9_force"] = _daily(base(st=st9, od=W / "out_force"), "2026-12-01", "--p2-refresh", "force")
    same_as_emit = R["s9_force"]["rc"] in (0, 4) and _sha(W / "out_force" / "pillar2_v22_shadow_latest.csv") == _sha(new_csv)

    def reason(k):
        return (R[k].get("out") or {}).get("p2_refresh_reason")
    ev_hit = _event_diff(str(W / "daily_s5_1201.csv"), new_csv, EVENT_CMP_COLS) if R["s5_1201"]["rc"] in (0, 4) else None
    ev_frozen = _event_diff(str(W / "daily_s3_1127.csv"), new_csv, ["CAPITAL_RAISE_PENDING"])  # độ nhạy: nếu đóng băng
    itf_ok = p2_ok = None
    if R["s5_1201"]["rc"] in (0, 4):
        c5 = pd.read_csv(W / "daily_s5_1201.csv", low_memory=False).set_index("ticker")
        ce = pd.read_csv(new_csv, low_memory=False).set_index("ticker")
        c3 = pd.read_csv(W / "daily_s3_1127.csv", low_memory=False).set_index("ticker")
        itf_cols = [c for c in c5.columns if c.startswith(("ITF_", "itf_", "ins_")) or c in ("INSIDER_REVERSAL_FLAG", "in_universe",
                                                                                          "insider_sell_warning")]
        itf_ok = bool(_cmp_frames(c5[itf_cols].reset_index(), ce[itf_cols].reset_index())["identical"])
        common = c5.index.intersection(c3.index)
        p2_ok = bool(_cmp_frames(c5.loc[common, ["potential_score", "p2_quartile_route_ig", "p2_asof"]].reset_index(),
                                 c3.loc[common, ["potential_score", "p2_quartile_route_ig", "p2_asof"]].reset_index())["identical"])
    ck["v_daily"] = {
        "reasons": {k: reason(k) for k in R}, "rcs": {k: R[k]["rc"] for k in R},
        "s3_eq_s4_bytes": s3_sha is not None and s3_sha == s4_sha,
        "s5_meta": {k: m5.get(k) for k in ("p2_asof", "itf_asof", "latest_release_date", "asof_lag_warn", "raw_stale")},
        "cachehit_event_cols_vs_full": None if ev_hit is None else ev_hit["diff"],
        "frozen_crp_would_differ_n": ev_frozen["diff"].get("CAPITAL_RAISE_PENDING", 0),
        "cachehit_itf_fresh_eq_emit": itf_ok, "cachehit_p2_frozen_eq_s3": p2_ok,
        "rdnull": {**rd_info, "reason": reason("s7_rdnull"), "latest_release_date_same": m7.get("latest_release_date") == m5.get("latest_release_date")},
        "force_eq_emit_frame": same_as_emit}
    vd = ck["v_daily"]
    vd["PASS"] = bool(
        all(rc in (0, 4) for rc in vd["rcs"].values())
        and reason("s1_1120") == "no_cache" and (reason("s2_1127_skip") or "").startswith("skip:weekly_age_7d")
        and reason("s3_1127") == "weekly_age_7d" and reason("s4_1127") == "cache_hit" and vd["s3_eq_s4_bytes"]
        and reason("s5_1201") == "cache_hit" and m5.get("p2_asof") == "2026-11-27" and m5.get("itf_asof") == "2026-12-01"
        and m5.get("asof_lag_warn") is True and vd["rcs"]["s5_1201"] == 4
        and ev_hit is not None and ev_hit["identical"] and itf_ok and p2_ok
        and reason("s6_tamper") == "cache_sha_mismatch"
        and (reason("s7_rdnull") or "").startswith("fingerprint_changed:fin_known_sha256") and vd["rdnull"]["latest_release_date_same"]
        and reason("s8_before") == "asof_before_cache" and reason("s9_force") == "force" and same_as_emit)

    # (v2) guard raw: pull cũ (pulled_at 11-25, asof 12-01 = 4 phiên) ⇒ RAW_STALE rc=3 + che insider/CRP;
    #      sha lệch / thiếu manifest ⇒ rc≠0 và KHÔNG ghi gì
    raw_old = _make_raw(W / "raw_stale_pull", fx_raw, "2026-11-25T01:20:00+0700")
    od_rs = W / "out_rawstale"
    shutil.rmtree(od_rs, ignore_errors=True)
    rs_run = _daily(base(rawd=str(raw_old), st=W / "state_rawstale", od=od_rs), "2026-12-01")
    drs = pd.read_csv(od_rs / "pillar2_v22_shadow_latest.csv", low_memory=False) if (od_rs / "pillar2_v22_shadow_latest.csv").exists() else None
    mrs = _meta(od_rs)
    raw_bad = _make_raw(W / "raw_badsha", fx_raw, FIXTURE_PULLED_AT)
    mb = json.loads((raw_bad / "raw_manifest.json").read_text())
    mb["files"]["insider_v2"]["sha256"] = "0" * 64
    (raw_bad / "raw_manifest.json").write_text(json.dumps(mb))
    od_bad = W / "out_badsha"
    shutil.rmtree(od_bad, ignore_errors=True)
    bad_run = _daily(base(rawd=str(raw_bad), st=W / "state_badsha", od=od_bad), "2026-12-01")
    raw_nom = _make_raw(W / "raw_nomanifest", fx_raw, FIXTURE_PULLED_AT)
    (raw_nom / "raw_manifest.json").unlink()
    nom_run = _run(["--root", fx, "--raw-dir", str(raw_nom), "--asof", "2026-12-01", "--emit-frame", str(W / "nom.csv")])
    ck["v2_raw_guard"] = {
        "stale_rc": rs_run["rc"], "stale_meta": {k: mrs.get(k) for k in ("raw_stale",)} | {"lag": (mrs.get("raw_guard") or {}).get("lag_sessions")},
        "stale_masked": None if drs is None else bool((~drs["insider_sell_warning"]).all() and (~drs["CAPITAL_RAISE_PENDING"]).all()
                                                      and drs["risk_flags_summary"].str.contains("RAW_STALE_INSIDER").all()
                                                      and drs["risk_flags_summary"].str.contains("RAW_STALE_CA").all()),
        "fresh_has_warnings": None if d6 is None else [int(d6["insider_sell_warning"].sum()), int(d6["CAPITAL_RAISE_PENDING"].sum())],
        "badsha_rc": bad_run["rc"], "badsha_no_output": not od_bad.exists() or not any(od_bad.iterdir()),
        "badsha_msg": "RAW_INVALID" in bad_run["stderr_tail"],
        "nomanifest_rc": nom_run.returncode, "nomanifest_no_output": not (W / "nom.csv").exists()}
    v2 = ck["v2_raw_guard"]
    v2["PASS"] = bool(v2["stale_rc"] == 3 and mrs.get("raw_stale") is True and v2["stale_masked"]
                      and v2["fresh_has_warnings"] and min(v2["fresh_has_warnings"]) > 0
                      and v2["badsha_rc"] != 0 and v2["badsha_no_output"] and v2["badsha_msg"]
                      and v2["nomanifest_rc"] != 0 and v2["nomanifest_no_output"])

    # (v3) từ chối --asof lùi khi ghi thư mục prod mặc định (ở đây: state-dir prod) trừ --allow-backfill; prod không bị chạm
    pr = _run(["--root", fx, "--raw-dir", raw, "--out-dir", str(W / "out_prodguard"), "--lock-file", lockf,
               "--daily", "--asof", "2026-11-27"])
    ck["v3_prod_backfill_guard"] = {"rc": pr.returncode, "msg": "TỪ CHỐI" in pr.stderr,
                                    "prod_state_untouched": prod_state.exists() == prod_before["state_exists"],
                                    "no_out": not (W / "out_prodguard").exists()}
    ck["v3_prod_backfill_guard"]["PASS"] = bool(pr.returncode != 0 and ck["v3_prod_backfill_guard"]["msg"]
                                                and ck["v3_prod_backfill_guard"]["prod_state_untouched"]
                                                and ck["v3_prod_backfill_guard"]["no_out"])

    # (vi) --lock-cohort dry-run vào thư mục tạm + immutable + so với cohort harness cũ
    cdir = W / "cohort_dry"
    shutil.rmtree(cdir, ignore_errors=True)
    lk = ["--root", fx, "--raw-dir", raw, "--asof", "2026-12-01", "--lock-cohort", "2026-12", "--cohort-dir", str(cdir),
          "--lock-file", lockf]
    l1, l2 = _run(lk), _run(lk)
    old_live = W / "old" / "pillar2_rating_eval_20261203" / "out" / "live_cohorts"
    coh_cmp, base_cmp, sha_ok, bovl = None, None, None, None
    if l1.returncode == 0:
        cn = pd.read_parquet(cdir / "cohort_2026-12.parquet")
        co = pd.read_parquet(old_live / "cohort_2026-12.parquet")
        coh_cmp = _cmp_frames(cn, co)
        bn = pd.read_parquet(cdir / "cohort_2026-12_baselines.parquet")
        bo = pd.read_parquet(old_live / "cohort_2026-12_baselines.parquet")
        base_cmp = _cmp_frames(bn, bo)
        led = [json.loads(x) for x in (cdir / "cohort_ledger.jsonl").read_text().splitlines()]
        sha_ok = all(_sha(cdir / r["file"]) == r["sha256"] for r in led)
        jn = bn.set_index("ticker").join(bo.set_index("ticker"), rsuffix="_o")
        both = jn["known"].notna() & jn["known_o"].notna()
        bovl = {"overlap": int(both.sum()), "new_only": int((jn["known"].notna() & jn["known_o"].isna()).sum()),
                "old_only": int((jn["known"].isna() & jn["known_o"].notna()).sum()),
                "overlap_diff": _cmp_frames(jn.loc[both, ["roe", "ROE3Y", "roe_trim_min5y", "known"]].reset_index(),
                                            jn.loc[both, ["roe_o", "ROE3Y_o", "roe_trim_min5y_o", "known_o"]]
                                            .set_axis(["roe", "ROE3Y", "roe_trim_min5y", "known"], axis=1).reset_index())["diff"]}
    ck["vi_lock_cohort"] = {"rc_first": l1.returncode, "rc_second": l2.returncode,
                            "second_refused": l2.returncode != 0 and "immutable" in (l2.stderr + l2.stdout),
                            "cohort_vs_old": coh_cmp, "baselines_vs_old_rows": None if base_cmp is None else base_cmp["rows"],
                            "ledger_sha_ok": sha_ok, "baselines_overlap": bovl,
                            "stderr_first": l1.stderr[-800:] if l1.returncode else ""}
    ck["vi_lock_cohort"]["PASS"] = bool(l1.returncode == 0 and ck["vi_lock_cohort"]["second_refused"]
                                        and coh_cmp and coh_cmp["identical"] and sha_ok
                                        and bovl and bovl["old_only"] == 0 and not bovl["overlap_diff"])

    # (vii) khoá hash + prod + fixture sau
    after = _guard_hashes()
    prod_after = {str(p): (_sha(p) if p.exists() else None) for p in prod_latest} | {"state_exists": prod_state.exists()}
    ck["vii_guard"] = {"locked_and_prod_unchanged": before == after, "n_files": len(after),
                       "prod_latest_state_unchanged": prod_before == prod_after,
                       "fixture_manifest_after": subprocess.run(["sha256sum", "-c", "--quiet", "MANIFEST.sha256"], cwd=fx,
                                                                capture_output=True).returncode == 0}
    ck["vii_guard"]["PASS"] = bool(ck["vii_guard"]["locked_and_prod_unchanged"] and ck["vii_guard"]["fixture_manifest_after"]
                                   and ck["vii_guard"]["prod_latest_state_unchanged"] and man_ok)
    res["ALL_PASS"] = all(v.get("PASS") for v in ck.values() if isinstance(v, dict) and "PASS" in v)
    return res


def _cmp_frames(a: pd.DataFrame, b: pd.DataFrame) -> dict:
    a = a.sort_values("ticker", kind="mergesort").reset_index(drop=True)
    b = b.sort_values("ticker", kind="mergesort").reset_index(drop=True)
    out = {"rows": [len(a), len(b)], "cols_a_only": [c for c in a.columns if c not in b.columns],
           "cols_b_only": [c for c in b.columns if c not in a.columns], "diff": {}}
    if len(a) != len(b) or not (a["ticker"].values == b["ticker"].values).all():
        out["identical"] = False
        return out
    for c in [c for c in a.columns if c in b.columns]:
        x, y = a[c], b[c]
        if pd.api.types.is_numeric_dtype(x) and pd.api.types.is_numeric_dtype(y):
            xv, yv = x.to_numpy(float), y.to_numpy(float)
            n = int(((np.abs(xv - yv) > TOL) | (np.isnan(xv) != np.isnan(yv))).sum())
        else:
            n = int((_norm_obj(x) != _norm_obj(y)).sum())
        if n:
            out["diff"][c] = n
    out["identical"] = not out["diff"] and not out["cols_a_only"] and not out["cols_b_only"]
    return out


if __name__ == "__main__" and len(sys.argv) > 1 and sys.argv[1] in ("full", "unit"):
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd")
    ap.add_argument("--fixture", default=FX_DEFAULT)
    ap.add_argument("--work", default="/tmp/pillar2_live_selfcheck")
    ap.add_argument("--skip-old", action="store_true")
    a = ap.parse_args()
    r = unit_checks() if a.cmd == "unit" else full(a.fixture, a.work, a.skip_old)
    print(json.dumps(r, ensure_ascii=False, indent=1, default=str))
    sys.exit(0 if r["ALL_PASS"] else 1)
