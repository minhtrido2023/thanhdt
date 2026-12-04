"""Snapshot trước/sau cho lag_dd_pack.read_bank_ratios + render_message trên DỮ LIỆU SỐNG (VPB, MSB, ABB, VCB).
Trước = bin/lag_dd_pack.py ở commit GHIM BASE (trước F8, không phải master — sau merge master đã là 'sau');
sau = bản trong cây này. Ca logic (fallback/PIT/sha/mutant) nằm ở bin/lag_dd_gate_selfcheck.py (fixture tmpdir).
Ghi JSON vào /tmp (mặc định) — chỉ ghi đè bản đã commit khi truyền --write-json."""
import importlib.util
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
WT = os.path.abspath(os.path.join(HERE, "../../../.."))
BASE = "aa7894e49"   # cha của 27a5cebaf (F8 r1) = lag_dd_pack trước khi đổi nguồn bank
ASOF = "2026-11-20"  # Q3 đã biết (q_end+45 = 11-14) cho mọi mã


def load(path, name):
    sys.path.insert(0, os.path.join(WT, "bin"))
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    sys.path.pop(0)
    return m


tmp = tempfile.mkdtemp()
bp = os.path.join(tmp, "lag_dd_pack_before.py")
with open(bp, "wb") as fh:
    fh.write(subprocess.run(["git", "-C", WT, "show", f"{BASE}:bin/lag_dd_pack.py"], check=True,
                            capture_output=True).stdout)
before, after = load(bp, "ldp_before"), load(os.path.join(WT, "bin", "lag_dd_pack.py"), "ldp_after")
# bản "before" nạp từ tmpdir ⇒ find_wc_root trả "/" — neo lại đúng gốc của cây (không dựa env WC_ROOT)
before.WC_ROOT = after.WC_ROOT
fails = []


def ck(name, ok, info=""):
    print(("PASS " if ok else "FAIL ") + name + (f" | {info}" if info and not ok else ""))
    if not ok:
        fails.append(name)


out = {}
for t in ("VPB", "MSB"):
    b, a = before.read_bank_ratios(t), after.read_bank_ratios(t, ASOF, ["2026Q3"], "2026Q3")
    out[t] = {"before": b, "after": a}
    def pk(bank):
        return [{"ticker": t, "release_date": "2026-10-30", "status": "FLAG", "candidate": {"entry_date": "2026-11-03"},
                 "flags": [{"code": "X", "severity": "FLAG", "evidence": "e"}], "flags_hash": "h", "warnings": [],
                 "earnings_quality": {"bank": bank}, "macro_note": {}}]
    ck(f"{t}: render_message byte-identical (render không hiện mục bank)",
       before.render_message(pk(b)) == after.render_message(pk(a)))
    ck(f"{t}: before = 2026Q2 FiinPro", b["latest_quarter"] == "2026Q2" and "trial hết hạn 09-28" in b["note"])
    ck(f"{t}: after = 2026Q3 BCTC gốc OCR, ĐÚNG quý đang xét, không CŨ",
       a["latest_quarter"] == "2026Q3" and a["source_label"].startswith("BCTC") and "ĐÚNG quý công bố" in a["note"]
       and a["stale"] is False, a)
    ck(f"{t}: lịch sử ≤2026Q2 giữ nguyên byte (dòng 2026Q2 file mới == FiinPro)",
       after.read_bank_ratios(t, "2026-10-01")["latest"] == b["latest"])
    print(f"  {t} after : {a['note'][:160]}")
for t in ("ABB", "PCB"):
    a = after.read_bank_ratios(t, ASOF)
    ck(f"{t} (Đợt 2): 2026Q3 từ file mới", a.get("latest_quarter") == "2026Q3" and a["source_label"].startswith("BCTC"), a)
a = after.read_bank_ratios("VCB", "2026-10-30", [], "2026Q3")
ck("VCB asof 2026-10-30 (Q3 công bố 11-02) ⇒ 2026Q2", a.get("latest_quarter") == "2026Q2", a)
dest = os.path.join(HERE, "snapshot_before_after.json") if "--write-json" in sys.argv else \
    os.path.join(tmp, "snapshot_before_after.json")
with open(dest, "w") as fh:
    json.dump(out, fh, ensure_ascii=False, indent=1)
print("json:", dest)
print("ALL_PASS" if not fails else f"FAILED {len(fails)}")
sys.exit(1 if fails else 0)
