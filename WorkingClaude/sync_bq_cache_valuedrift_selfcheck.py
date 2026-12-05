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
  — vòng 2 (arch-review r1, kb .../arch_review_q0_r1.md) —
  _equal_truth so TOÀN BỘ cột (time, ticker, quarter, OHLC, Price, Volume, MA20), NaN-aware.
  V4 log lỗi khớp grep cảnh báo của sync_bq_cache_daily.sh (đọc regex từ CHÍNH file .sh).
  V7 đổi mã ở năm cũ (CCC→DDD), tổng dòng năm khớp ⇒ vá.
  V8 dòng OHLC NULL chuyển BBB→AAA (SUM + tổng năm khớp, chỉ COUNT theo mã lệch) ⇒ vá.
  V9 BQ NULL hoá cột Price của 1 mã-năm (COUNT khớp) ⇒ vá.
  V10 corp-action nhỏ ×0,9995 (lệch SUM ~5e-4) ⇒ vá.
  V11 BQ trả THIẾU 1 dòng ở query vá ⇒ kiểm sau splice bắt ⇒ tải nguyên năm, log FAILED.
  V12 lỗi ngoài dự kiến trong lớp value-drift ⇒ sync không sập, năm max vẫn tải lại, log FAILED.
Mutation (phải bị BẮT = selfcheck FAIL): M1 bỏ lớp value-drift; M2 RTOL=1.0; M3 bỏ cột Close
khỏi drift_sum_cols mà chỉ Close bị đổi; S1 bỏ so COUNT theo mã; S2 bỏ fillna(0); S3 splice ghi
Volume=0; S4 splice ghi Price=Close; S4b = S4 + bỏ kiểm sau splice; S5 bỏ kiểm sau splice;
S6 RTOL=1e-3; S7 bỏ try bọc cả lớp; S8 log lỗi không khớp grep cảnh báo; S9 bỏ Price khỏi
drift_sum_cols.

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
import types

import duckdb
import numpy as np
import pandas as pd
import pyarrow.parquet as pq

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(HERE, "sync_bq_cache.py")
DAILY_SH = os.path.join(HERE, "sync_bq_cache_daily.sh")

# Mutant = vá CHUỖI nguồn sync_bq_cache.py trước khi exec (mỗi cặp phải khớp đúng 1 lần).
_FAILLOG = 'log(f"  {name}: {_VD_FAIL} — lớp value-drift lỗi ngoài dự kiến "'
SRC_MUTANTS = {
    "S1": [('bad = m["_n_l"] != m["_n_b"]', 'bad = m["_n_l"] != m["_n_l"]')],
    "S2": [('lsuffix="_l", rsuffix="_b").fillna(0.0)', 'lsuffix="_l", rsuffix="_b")')],
    "S3": [("add = pa.Table.from_pandas(part[old.schema.names]",
            "part = part.assign(Volume=0.0)\n            add = pa.Table.from_pandas(part[old.schema.names]")],
    "S4": [("add = pa.Table.from_pandas(part[old.schema.names]",
            "part = part.assign(Price=part[\"Close\"])\n            add = pa.Table.from_pandas(part[old.schema.names]")],
    "S5": [("            if still:\n", "            if False:\n")],
    "S6": [("VALUE_DRIFT_RTOL = 1e-9", "VALUE_DRIFT_RTOL = 1e-3")],
    "S7": [("            except Exception as e:\n                " + _FAILLOG,
            "            except ZeroDivisionError as e:\n                " + _FAILLOG)],
    "S8": [('_VD_FAIL = "VALUE-DRIFT FAILED (fail-open)"', '_VD_FAIL = "VALUE-DRIFT bỏ qua"')],
    "S9": [('"drift_sum_cols": ["Close", "Open", "High", "Low", "Price"]',
            '"drift_sum_cols": ["Close", "Open", "High", "Low"]')],
}
SRC_MUTANTS["S4b"] = SRC_MUTANTS["S4"] + SRC_MUTANTS["S5"]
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
                rows.append({"time": d.date(), "ticker": tk, "quarter": f"{yr}Q{(d.month - 1) // 3 + 1}",
                             "Open": c, "High": c + 100.0,
                             "Low": c - 100.0, "Close": c, "Price": c,
                             "Volume": float(rng.integers(1000, 9000)), "MA20": c * 0.99})
    return pd.DataFrame(rows)


def _load(modname, patches=()):
    src = open(SCRIPT, encoding="utf-8").read()
    for old, new in patches:
        if src.count(old) != 1:
            raise SystemExit(f"mutant patch không khớp đúng 1 chỗ ({src.count(old)}): {old[:60]!r}")
        src = src.replace(old, new)
    m = types.ModuleType(modname)
    m.__file__ = SCRIPT
    sys.modules[modname] = m
    exec(compile(src, SCRIPT, "exec"), m.__dict__)
    return m


class FakeBQ:
    def __init__(self, m, truth):
        self.m, self.truth, self.sqls, self.fail_checksum = m, truth, [], False
        self.extra_col = False
        self.drop_one_in_splice = False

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
        if self.drop_one_in_splice and "t.ticker IN" in s and len(out):
            out = out.iloc[1:]                      # BQ trả THIẾU dòng ở query vá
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
    """Cache năm `yr` == BQ trên TOÀN BỘ cột (NaN == NaN), không chỉ 5 cột giá."""
    t = truth.copy()
    t["time"] = pd.to_datetime(t["time"])
    t = t[t["time"].dt.year == yr].sort_values(["time", "ticker", "Close"]).reset_index(drop=True)
    loc = _local(tmp, yr)
    if set(loc.columns) != set(t.columns) or len(loc) != len(t):
        return False
    loc = loc[t.columns].sort_values(["time", "ticker", "Close"]).reset_index(drop=True)
    for c in t.columns:
        a, b = loc[c], t[c]
        if pd.api.types.is_numeric_dtype(b):
            if not np.allclose(a.astype(float).values, b.astype(float).values,
                               rtol=0, atol=1e-9, equal_nan=True):
                return False
        elif not (a.astype(str).values == b.astype(str).values).all():
            return False
    return True


def _alert_re():
    """Regex grep cảnh báo LẤY TỪ CHÍNH sync_bq_cache_daily.sh (đổi grep ⇒ selfcheck thấy)."""
    src = open(DAILY_SH, encoding="utf-8").read()
    mm = re.search(r'grep -E "([^"]+)"', src)
    return re.compile(mm.group(1)) if mm else None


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
        m = _load(f"sbc_vd_{tag}", SRC_MUTANTS.get(mutant, ()))
        if mutant == "M1":
            m._value_drift_tickers = lambda *a, **k: ({}, None)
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
        check("V2 chỉ splice, không tải lại nguyên năm 2024/2025", not whole, f"{len(whole)} query nguyên năm")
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
    if mutant in ("M1", "M2", "M3"):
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
        rx = _alert_re()
        hit = [x for x in logs if "VALUE-DRIFT" in x and "BỎ QUA" in x]
        check("V4 log checksum BỎ QUA có mặt", bool(hit))
        check("V4 log đó KHỚP grep cảnh báo của sync_bq_cache_daily.sh (tới notify/ops_autofix)",
              rx is not None and any(rx.search(x) for x in hit), f"regex={rx.pattern if rx else None}")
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
        t5 = fake.truth.copy()
        t5["NewCol"] = 1.0                         # BQ (giả) có thêm cột ⇒ chuẩn so cũng có
        check("V5 2025 == BQ (kể cả NewCol)", _equal_truth(tmp, t5, 2025))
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

    def scenario(tag, base_df, new_df, label, **fake_kw):
        tmp = tempfile.mkdtemp(prefix=f"vd_{tag}_")
        try:
            m = fresh(tag)
            logs = []
            cfg, fake, man = _setup(tmp, m, base_df)
            m.log = lambda msg: logs.append(msg)
            fake.truth = new_df
            for k, v in fake_kw.items():
                setattr(fake, k, v)
            err = None
            try:
                m.download_table("ticker", cfg, man, delta=True)
            except Exception as e:
                err = e
            check(f"{tag} {label}: sync không sập", err is None, repr(err))
            fake.drop_one_in_splice = False
            return tmp, m, fake, logs
        except BaseException:
            shutil.rmtree(tmp)
            raise

    # ── V7 đổi mã ở năm cũ ──
    t7 = base.copy()
    y7 = pd.to_datetime(t7["time"]).dt.year
    t7.loc[(t7.ticker == "CCC") & (y7 == 2024), "ticker"] = "DDD"
    tmp, *_ = scenario("V7", base, t7, "đổi mã CCC→DDD 2024")
    try:
        check("V7 đổi mã năm cũ (tổng dòng khớp) ⇒ 2024 == BQ", _equal_truth(tmp, t7, 2024))
    finally:
        shutil.rmtree(tmp)
    # ── V8 dòng OHLC NULL chuyển mã (SUM + tổng năm khớp) ──
    b8 = base.copy()
    nul = {"time": pd.Timestamp("2024-06-03").date(), "ticker": "BBB", "quarter": "2024Q2",
           "Open": np.nan, "High": np.nan, "Low": np.nan, "Close": np.nan, "Price": np.nan,
           "Volume": 0.0, "MA20": np.nan}
    b8 = pd.concat([b8, pd.DataFrame([nul])], ignore_index=True)
    t8 = b8.copy()
    t8.loc[t8.index[-1], "ticker"] = "AAA"
    tmp, *_ = scenario("V8", b8, t8, "dòng NULL BBB→AAA")
    try:
        check("V8 dòng OHLC NULL đổi mã (chỉ COUNT theo mã lệch) ⇒ 2024 == BQ", _equal_truth(tmp, t8, 2024))
    finally:
        shutil.rmtree(tmp)
    # ── V9 BQ NULL hoá Price của 1 mã-năm ──
    t9 = base.copy()
    y9 = pd.to_datetime(t9["time"]).dt.year
    t9.loc[(t9.ticker == "BBB") & (y9 == 2025), "Price"] = np.nan
    tmp, *_ = scenario("V9", base, t9, "Price BBB 2025 → NULL")
    try:
        check("V9 BQ NULL hoá Price 1 mã-năm (COUNT khớp) ⇒ 2025 == BQ", _equal_truth(tmp, t9, 2025))
    finally:
        shutil.rmtree(tmp)
    # ── V10 corp-action nhỏ ──
    t10 = _corp_action(base, "AAA", [2024], 0.9995)
    tmp, *_ = scenario("V10", base, t10, "AAA ×0,9995")
    try:
        check("V10 corp-action nhỏ ×0,9995 ⇒ 2024 == BQ", _equal_truth(tmp, t10, 2024))
    finally:
        shutil.rmtree(tmp)
    # ── V11 BQ trả thiếu dòng ở query vá ⇒ kiểm sau splice ──
    t11 = _corp_action(base, "AAA", [2024], 0.9)
    tmp, m11, fake11, logs11 = scenario("V11", base, t11, "query vá thiếu 1 dòng",
                                        drop_one_in_splice=True)
    try:
        whole = [s for s in fake11.sqls if "t.ticker IN" not in s and "GROUP BY" not in s
                 and "'2024-01-01'" in s]
        check("V11 kiểm sau splice bắt dòng thiếu ⇒ tải nguyên năm 2024", len(whole) == 1, f"{len(whole)}")
        check("V11 2024 == BQ (không ghi file thiếu dòng)", _equal_truth(tmp, t11, 2024))
        rx = _alert_re()
        check("V11 có log FAILED khớp grep cảnh báo",
              any("kiểm sau vá" in x and rx.search(x) for x in logs11))
    finally:
        shutil.rmtree(tmp)
    # ── V12 lỗi ngoài dự kiến trong lớp value-drift (fail-open toàn lớp) ──
    tmp = tempfile.mkdtemp(prefix="vd_v12_")
    try:
        m = fresh("v12")
        logs = []
        cfg, fake, man = _setup(tmp, m, base)
        m.log = lambda msg: logs.append(msg)

        def boom(*a, **k):
            raise KeyError("bug giả lập trong so sánh theo năm")
        m._drift_mismatch = boom
        fake.truth = _corp_action(base, "AAA", [2024, 2025, 2026], 0.9)
        err = None
        try:
            m.download_table("ticker", cfg, man, delta=True)
        except Exception as e:
            err = e
        check("V12 bug lớp value-drift ⇒ sync KHÔNG sập", err is None, repr(err))
        check("V12 năm max 2026 vẫn tải lại == BQ", err is None and _equal_truth(tmp, fake.truth, 2026))
        rx = _alert_re()
        check("V12 log FAILED khớp grep cảnh báo",
              any("lớp value-drift lỗi" in x and rx.search(x) for x in logs))
    finally:
        shutil.rmtree(tmp)
    return fails


if __name__ == "__main__":
    if "--mutants" in sys.argv:
        bad = []
        for mu in ("M1", "M2", "M3") + tuple(SRC_MUTANTS):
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
