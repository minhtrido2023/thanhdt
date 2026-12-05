# -*- coding: utf-8 -*-
"""Selfcheck: sync_bq_cache.py --delta tự vá năm cũ khi corp-action ghi đè GIÁ mà KHÔNG đổi
số dòng (seam bq_cache/ticker, Pha 0-KHẨN, job Winston_20261205_100408).

Lỗi gốc: _drifted_years() chỉ so SỐ DÒNG theo năm ⇒ corp-action nhân lại Close/OHLC lịch sử
một mã không bao giờ bị thấy ⇒ file năm cũ kẹt hệ số cũ ⇒ lợi suất giả ở ranh giới năm
(executor.rvol_20d LIVE). Đo thật 2026-12-05: SUM(Close) 2013–2025 lệch 1,4e-3…2,5e-3,
số dòng khớp 13/13 năm.

Chạy trên cache TẠM với "BQ giả" = duckdb trên DataFrame (đi vòng CSV như bq CLI thật) —
KHÔNG chạm BigQuery, KHÔNG chạm data/bq_cache thật.

Ca:
  V1 không lệch ⇒ không vá, file năm cũ giữ nguyên byte.
  V2 corp-action AAA ×0,9 ở 2024+2025 (số dòng y nguyên) ⇒ vá đúng AAA, BBB giữ nguyên,
     cache == BQ, schema y nguyên, chỉ splice (không tải lại nguyên năm).
  V3 quá VALUE_DRIFT_MAX_TICKERS ⇒ tải lại nguyên năm, cache == BQ.
  V4 query checksum hỏng ⇒ fail-open (sync vẫn xong, log VALUE-DRIFT-CHECK BỎ QUA).
  V5 splice cast lỗi (BQ thêm cột) ⇒ rơi về tải nguyên năm, cache == BQ.
  V6 ticker bị lệch SỐ DÒNG riêng mã (tổng năm khớp) ⇒ vẫn vá.
Mutation (phải bị BẮT = selfcheck FAIL): M1 bỏ lớp value-drift; M2 RTOL=1.0; M3 bỏ cột Close
khỏi drift_sum_cols mà chỉ Close bị đổi.

Run: python3 sync_bq_cache_valuedrift_selfcheck.py            (exit 0 = all pass)
     python3 sync_bq_cache_valuedrift_selfcheck.py --mutants  (exit 0 = mọi mutant bị bắt)
"""
import importlib.util
import io
import os
import re
import shutil
import sys
import tempfile

import duckdb
import numpy as np
import pandas as pd
import pyarrow.parquet as pq

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(HERE, "sync_bq_cache.py")
YEARS = [2024, 2025, 2026]
TICKERS = ["AAA", "BBB", "CCC"]


def _truth():
    rows = []
    rng = np.random.default_rng(7)
    for yr in YEARS:
        for d in pd.bdate_range(f"{yr}-12-01", f"{yr}-12-31")[:8].append(
                pd.bdate_range(f"{yr}-01-01", f"{yr}-01-31")[:8]):
            for tk in TICKERS:
                c = float(round(rng.uniform(10000, 50000), -1))
                rows.append({"time": d.date(), "ticker": tk, "Open": c, "High": c + 100.0,
                             "Low": c - 100.0, "Close": c, "Price": c,
                             "Volume": float(rng.integers(1000, 9000)), "MA20": c * 0.99})
    return pd.DataFrame(rows)


def _load(modname):
    spec = importlib.util.spec_from_file_location(modname, SCRIPT)
    m = importlib.util.module_from_spec(spec)
    sys.modules[modname] = m
    spec.loader.exec_module(m)
    return m


class FakeBQ:
    def __init__(self, m, truth):
        self.m, self.truth, self.sqls, self.fail_checksum = m, truth, [], False
        self.extra_col = False

    def __call__(self, sql, max_rows=10_000_000, timeout=None):
        s = sql.replace("{project}", "P")
        self.sqls.append(s)
        if self.fail_checksum and "_tk" in s:
            raise RuntimeError("bq CLI error: giả lập checksum hỏng")
        s = re.sub(r"`[^`]*\.tav2_bq\.ticker`", "truth", s)
        con = duckdb.connect()
        t = self.truth.copy()
        t["time"] = pd.to_datetime(t["time"])
        if self.extra_col and "SELECT *" in s and "GROUP BY" not in s:
            t["NewCol"] = 1.0
        con.register("truth", t)
        out = con.execute(s).df()
        if "time" in out.columns:
            out["time"] = pd.to_datetime(out["time"]).dt.strftime("%Y-%m-%d")
        # vòng CSV như bq CLI --format=csv
        out = pd.read_csv(io.StringIO(out.to_csv(index=False)))
        return self.m._apply_date_dtypes(out)


def _setup(tmp, m, truth):
    m.CACHE_DIR = tmp
    m.MANIFEST_PATH = os.path.join(tmp, "manifest.json")
    m.LOCK_PATH = os.path.join(tmp, ".sync.lock")
    cfg = dict(m.TABLES["ticker"])
    cfg["chunk_years"] = YEARS
    cfg["query_timeout"] = 30
    m.TABLES = {"ticker": cfg}
    fake = FakeBQ(m, truth)
    m.bq_query_to_df = fake
    manifest = {"tables": {}, "verified": False}
    m.download_table("ticker", cfg, manifest, delta=False)        # full ban đầu
    fake.sqls.clear()
    return cfg, fake, manifest


def _local(tmp, yr):
    df = pq.read_table(os.path.join(tmp, "ticker", f"{yr}.parquet")).to_pandas(ignore_metadata=True)
    df["time"] = pd.to_datetime(df["time"])
    return df.sort_values(["time", "ticker"]).reset_index(drop=True)


def _equal_truth(tmp, truth, yr):
    t = truth.copy()
    t["time"] = pd.to_datetime(t["time"])
    t = t[t["time"].dt.year == yr].sort_values(["time", "ticker"]).reset_index(drop=True)
    loc = _local(tmp, yr)[t.columns]
    return len(loc) == len(t) and np.allclose(loc[["Close", "Open", "High", "Low", "MA20"]].values,
                                              t[["Close", "Open", "High", "Low", "MA20"]].values,
                                              rtol=0, atol=1e-9)


def _corp_action(truth, tk, years, k, cols=("Close", "Open", "High", "Low", "MA20")):
    t = truth.copy()
    yrs = pd.to_datetime(t["time"]).dt.year
    msk = (t["ticker"] == tk) & yrs.isin(years)
    for c in cols:
        t.loc[msk, c] = (t.loc[msk, c] * k).round(2)
    return t


def run(mutant=None):
    fails = []

    def check(name, cond, detail=""):
        print(f"  [{'PASS' if cond else 'FAIL'}] {name}" + (f"  — {detail}" if detail else ""))
        if not cond:
            fails.append(name)

    def fresh(tag):
        m = _load(f"sbc_vd_{tag}")
        if mutant == "M1":
            m._value_drift_tickers = lambda *a, **k: {}
        if mutant == "M2":
            m.VALUE_DRIFT_RTOL = 1.0
        return m

    base = _truth()
    # ── V1 ──
    tmp = tempfile.mkdtemp(prefix="vd_v1_")
    try:
        m = fresh("v1")
        cfg, fake, man = _setup(tmp, m, base)
        if mutant == "M3":
            cfg["drift_sum_cols"] = ["Open", "High", "Low"]
        b = {y: open(os.path.join(tmp, "ticker", f"{y}.parquet"), "rb").read() for y in (2024, 2025)}
        m.download_table("ticker", cfg, man, delta=True)
        same = all(open(os.path.join(tmp, "ticker", f"{y}.parquet"), "rb").read() == b[y]
                   for y in (2024, 2025))
        check("V1 không lệch ⇒ năm cũ giữ nguyên byte", same)
        check("V1 có chạy đúng 1 query checksum (năm, mã)",
              sum("_tk" in s for s in fake.sqls) == (0 if mutant == "M1" else 1),
              f"{sum('_tk' in s for s in fake.sqls)} query")
    finally:
        shutil.rmtree(tmp)
    # ── V2 ──
    tmp = tempfile.mkdtemp(prefix="vd_v2_")
    try:
        m = fresh("v2")
        cfg, fake, man = _setup(tmp, m, base)
        if mutant == "M3":
            cfg["drift_sum_cols"] = ["Open", "High", "Low"]
        sch = {y: pq.read_schema(os.path.join(tmp, "ticker", f"{y}.parquet")) for y in (2024, 2025)}
        bbb_before = _local(tmp, 2024).query("ticker == 'BBB'").reset_index(drop=True)
        cols = ("Close", "MA20") if mutant == "M3" else ("Close", "Open", "High", "Low", "MA20")
        fake.truth = _corp_action(base, "AAA", [2024, 2025, 2026], 0.9, cols)
        m.download_table("ticker", cfg, man, delta=True)
        check("V2 2024 == BQ sau corp-action (số dòng không đổi)", _equal_truth(tmp, fake.truth, 2024))
        check("V2 2025 == BQ sau corp-action", _equal_truth(tmp, fake.truth, 2025))
        check("V2 2026 == BQ (năm max luôn tải lại)", _equal_truth(tmp, fake.truth, 2026))
        bbb_after = _local(tmp, 2024).query("ticker == 'BBB'").reset_index(drop=True)
        check("V2 BBB 2024 giữ nguyên", bbb_after.equals(bbb_before))
        check("V2 schema năm cũ y nguyên",
              all(pq.read_schema(os.path.join(tmp, "ticker", f"{y}.parquet")).equals(sch[y])
                  for y in (2024, 2025)))
        whole = [s for s in fake.sqls if "t.ticker IN" not in s and "GROUP BY" not in s
                 and ("'2024-01-01'" in s or "'2025-01-01'" in s)]
        check("V2 chỉ splice, không tải lại nguyên năm 2024/2025", not whole or mutant, f"{len(whole)} query nguyên năm")
        # đọc nhiều năm một lượt như executor
        try:
            pq.read_table(sorted(os.path.join(tmp, "ticker", f) for f in os.listdir(os.path.join(tmp, "ticker"))),
                          columns=["time", "ticker", "Close", "Price"])
            ok = True
        except Exception as e:
            ok = False
        check("V2 read_table nhiều năm (kiểu executor) vẫn đọc được", ok)
    finally:
        shutil.rmtree(tmp)
    if mutant:
        return fails
    # ── V3 ──
    tmp = tempfile.mkdtemp(prefix="vd_v3_")
    try:
        m = fresh("v3")
        m.VALUE_DRIFT_MAX_TICKERS = 0
        cfg, fake, man = _setup(tmp, m, base)
        fake.truth = _corp_action(base, "AAA", [2024, 2025], 1.1)
        m.download_table("ticker", cfg, man, delta=True)
        whole = [s for s in fake.sqls if "t.ticker IN" not in s and "GROUP BY" not in s and "'2024-01-01'" in s]
        check("V3 >MAX mã ⇒ tải lại nguyên năm 2024", len(whole) == 1, f"{len(whole)}")
        check("V3 2024/2025 == BQ", _equal_truth(tmp, fake.truth, 2024) and _equal_truth(tmp, fake.truth, 2025))
    finally:
        shutil.rmtree(tmp)
    # ── V4 ──
    tmp = tempfile.mkdtemp(prefix="vd_v4_")
    try:
        m = fresh("v4")
        logs = []
        cfg, fake, man = _setup(tmp, m, base)
        m.log = lambda msg: logs.append(msg)
        fake.truth = _corp_action(base, "AAA", [2024], 0.9)
        fake.fail_checksum = True
        err = None
        try:
            m.download_table("ticker", cfg, man, delta=True)
        except Exception as e:
            err = e
        check("V4 checksum hỏng ⇒ sync KHÔNG sập (fail-open)", err is None, str(err))
        check("V4 log to VALUE-DRIFT-CHECK BỎ QUA", any("VALUE-DRIFT-CHECK BỎ QUA" in x for x in logs))
        check("V4 2024 vẫn lệch (đúng hành vi trước vá, không đoán)", not _equal_truth(tmp, fake.truth, 2024))
    finally:
        shutil.rmtree(tmp)
    # ── V5 ──
    tmp = tempfile.mkdtemp(prefix="vd_v5_")
    try:
        m = fresh("v5")
        cfg, fake, man = _setup(tmp, m, base)
        fake.truth = _corp_action(base, "AAA", [2025], 0.8)
        fake.extra_col = True                     # BQ thêm cột ⇒ splice từ chối
        m.download_table("ticker", cfg, man, delta=True)
        loc = _local(tmp, 2025)
        check("V5 cột lệch ⇒ rơi về tải nguyên năm (có NewCol)", "NewCol" in loc.columns)
        fake.extra_col = False
        check("V5 2025 == BQ", _equal_truth(tmp, fake.truth, 2025))
    finally:
        shutil.rmtree(tmp)
    # ── V6 ──
    tmp = tempfile.mkdtemp(prefix="vd_v6_")
    try:
        m = fresh("v6")
        cfg, fake, man = _setup(tmp, m, base)
        t = base.copy()
        yrs = pd.to_datetime(t["time"]).dt.year
        i_aaa = t.index[(t.ticker == "AAA") & (yrs == 2024)][0]
        i_bbb = t.index[(t.ticker == "BBB") & (yrs == 2024)][0]
        dup = t.loc[[i_bbb]].copy()
        dup["time"] = pd.Timestamp("2024-06-03").date()
        t = pd.concat([t.drop(index=i_aaa), dup], ignore_index=True)   # tổng năm 2024 khớp
        fake.truth = t
        m.download_table("ticker", cfg, man, delta=True)
        check("V6 lệch số dòng riêng mã (tổng năm khớp) ⇒ vá", _equal_truth(tmp, t, 2024))
    finally:
        shutil.rmtree(tmp)
    return fails


if __name__ == "__main__":
    if "--mutants" in sys.argv:
        bad = []
        for mu in ("M1", "M2", "M3"):
            print(f"== mutant {mu} ==")
            f = run(mu)
            caught = bool(f)
            print(f"  => mutant {mu} {'BỊ BẮT' if caught else 'SỐNG SÓT'} ({len(f)} check FAIL)")
            if not caught:
                bad.append(mu)
        print("MUTANTS:", "ALL KILLED" if not bad else f"SỐNG SÓT {bad}")
        sys.exit(1 if bad else 0)
    print("== sync_bq_cache value-drift selfcheck ==")
    f = run()
    print("ALL PASS" if not f else f"FAIL {len(f)}: {f}")
    sys.exit(1 if f else 0)
