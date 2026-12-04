#!/usr/bin/env python3
"""Bước 2.1b — áp qua ĐƯỜNG CACHE (user duyệt 04/12 13:45 ICT: "ưu tiên gọi VCI thật, cache dùng tạm").

Dùng khi VCI `Company` vẫn lỗi KeyError('data'). Gọi NGUYÊN `apply_bank_lens_q3.main()` (giữ mọi bất biến:
cửa sổ cấm 18:30–20:00, preflight sha bản A, validate 18/18 + so wd_B, backup .bak_2026Q2, atomic replace),
chỉ thay `runner`: CSV dựng bằng `bank_lens_v3_fromcache.py` (cache VCI 04/12 ~12:02, sha256 7c6cdb1c…,
parity với pull() prod: selfcheck_pull_vs_fromcache.py 22/0), MD render theo đúng khối in của
bank_lens_v3.py (bank_lens_v3_iso.py dòng 164–199) — chỉ đổi dòng tiêu đề/NOTE cho đúng nguồn.

Thêm kiểm: sha cache = CACHE_SHA; loanG_basis mọi dòng = '2025-Q4->2026-Q3' (nit arch-review r2).
Mặc định DRY-RUN; ghi prod chỉ với --apply --user-approval "...". Thay bằng VCI thật: backlog F13.
"""
import hashlib, os, subprocess, sys

import numpy as np
import pandas as pd

H = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, H)
import apply_bank_lens_q3 as A  # noqa: E402

CACHE = os.path.join(H, "..", "bank_aq_ocr_2026q3", "out", "vnstock_vci_cache.json")
CACHE_SHA = "7c6cdb1c70a54620"
FROMCACHE = os.path.join(H, "bank_lens_v3_fromcache.py")
BASIS = "2025-Q4->2026-Q3"


def render_md(df):
    df = df.copy()
    ranked = df[df["gate"] != "AVOID"].copy()
    if len(ranked) >= 2:
        def rk(s, asc=True): return s.rank(pct=True) if asc else (1 - s.rank(pct=True))
        ranked["q_profit"] = (rk(ranked["NIM"]) + rk(ranked["CIR"], asc=False)) / 2
        ranked["roe_pb"] = ranked["ROE"] / ranked["PB"]
        b = np.polyfit(ranked["ROE"], ranked["PB"], 1); ranked["pb_resid"] = ranked["PB"] - (b[0] * ranked["ROE"] + b[1])
        ranked["q_value"] = (rk(ranked["roe_pb"]) + rk(ranked["pb_resid"], asc=False)) / 2
        ranked["SCORE"] = 0.5 * rk(ranked["ROE"]) + 0.25 * ranked["q_profit"] + 0.25 * ranked["q_value"]
        ranked = ranked.sort_values("SCORE", ascending=False)
    L = []
    L.append("# Bank lens v3 — ROE-based gate (NPL/coverage OCR'd 18/18 mã BCTC Q3/2026; CAR/CASA still unavailable)")
    L.append("GATE: AVOID(ROE<8%) else DATA_GAP (profitable, asset-quality unverified — see data_gap col)")
    L.append("")
    L.append(f"{'tkr':<5}{'ROE%':>6}{'NIM%':>6}{'CIR%':>6}{'PB':>5}{'loanG%':>8}{'gate':>10}")
    L.append("-" * 46)
    for _, r in df.sort_values(["gate", "ROE"], ascending=[True, False]).iterrows():
        L.append(f"{r['ticker']:<5}{r['ROE']*100:>6.1f}{r['NIM']*100:>6.2f}{r['CIR']*100:>6.0f}{r['PB']:>5.2f}{r['loanG']*100:>+8.1f}{r['gate']:>10}")
    L.append("")
    if len(ranked) >= 2:
        L.append("## Ranked (excl. ROE<8% AVOID) — 0.5*ROE + 0.25*profit(NIM/CIR) + 0.25*value(ROE/PB)")
        L.append(f"{'rank tkr':<10}{'SCORE':>6}{'ROE%':>6}{'PB':>5}")
        for i, (_, r) in enumerate(ranked.iterrows(), 1):
            L.append(f"{i:>2} {r['ticker']:<6}{r['SCORE']:>6.2f}{r['ROE']*100:>6.1f}{r['PB']:>5.2f}")
    L.append("")
    L.append("AVOID (ROE<8%): " + ", ".join(df[df['gate'] == 'AVOID']['ticker'].tolist() or ['none']))
    L.append("DATA_GAP (profitable, AQ unverified): " + ", ".join(df[df['gate'] == 'DATA_GAP']['ticker'].tolist() or ['none']))
    L.append("")
    L.append(f"NOTE: built 2026-12-04 from CACHED VCI balance_sheet/income_statement (fetched ~12:02 ICT, sha256 {CACHE_SHA}…)")
    L.append("because vnstock VCI Company endpoint returned KeyError('data'). Formulas = bank_lens_v3.py::pull()")
    L.append("(parity selfcheck 22/0). loanG basis 2025-Q4->2026-Q3. PB carried from the 2026-08-28 lens.")
    L.append("NPL/coverage: 18/18 OCR'd from BCTC Q3/2026 thuyet minh (npl_source col). CAR/CASA still NaN.")
    L.append("Re-run bank_lens_v3.py against live VCI when it recovers (backlog F13).")
    return "\n".join(L)


def cache_runner(tmp):
    got = hashlib.sha256(open(CACHE, "rb").read()).hexdigest()
    csv_path = os.path.join(tmp, "data", "bank_lens_v3.csv")
    md_path = os.path.join(tmp, "data", "bank_lens_v3.md")
    if not got.startswith(CACHE_SHA):
        return 9, f"cache sha {got[:16]} != {CACHE_SHA}", csv_path, md_path
    p = subprocess.run([A.PYEXE, FROMCACHE, csv_path], capture_output=True, text=True, timeout=600)
    log = p.stdout + p.stderr
    if p.returncode != 0 or not os.path.exists(csv_path):
        return p.returncode or 9, log, csv_path, md_path
    df = pd.read_csv(csv_path)
    bad = sorted(df.loc[df["loanG_basis"].astype(str) != BASIS, "ticker"])
    if bad:
        return 9, log + f"\nloanG_basis != {BASIS}: {bad}", csv_path, md_path
    with open(md_path, "w", encoding="utf-8") as f:
        f.write(render_md(df))
    return 0, log, csv_path, md_path


if __name__ == "__main__":
    sys.exit(A.main(runner=cache_runner))
