#!/usr/bin/env python3
"""Build mike/data/bank_aq_quarterly_2026Q3.csv (Dot 1: 18 banks + Dot 2: 6 IU banks = 24) from primary Q3/2026 BCTC PDFs + VCI.

Schema matches mike/data/fiinprox_bank_ratios_quarterly_20260914.csv:
  ticker, year, quarter, npl_ratio_3_5_pct, nim_pct, casa_ratio_pct, llr_coverage_pct, flags
Preserves all 1,392 historical rows (2010Q1..2026Q2) and appends 2026Q3 rows for all 24 IU BANK tickers.
"""
import glob
import json
import os
import re
import tempfile

import pandas as pd

BASE = "/home/trido/thanhdt/WorkingClaude"
RESEARCH_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(RESEARCH_DIR, "out")  # intermediate data (git-ignored)
FIIN_CSV = os.path.join(BASE, "mike/data/fiinprox_bank_ratios_quarterly_20260914.csv")
OUT_CSV = os.path.join(BASE, "mike/data/bank_aq_quarterly_2026Q3.csv")
VERIFY_CSV = os.path.join(DATA_DIR, "verification_2026q3.csv")
# Reference copy WITH the VCI-proxy NIM (not delivered; formula != FiinPro, see registry "Bẫy NIM").
OUT_CSV_WITH_VCI_NIM = os.path.join(DATA_DIR, "bank_aq_quarterly_2026Q3_with_vci_nim.csv")
# Delivered file withholds 2026Q3 nim_pct: VCI YTD-annualised proxy back-verifies vs FiinPro Q2 at MAE 0.118pp /
# max 0.80pp (SHB) -> splicing it would break d_nim/d_nim_4q. Reopen only when a formula matches <=0.02pp.
NIM_WITHHELD_FLAG = "nim_withheld_formula_mismatch"
TF_PARQUET = os.path.join(BASE, "data/bq_cache/ticker_financial.parquet")

with open(os.path.join(DATA_DIR, "vnstock_vci_cache.json")) as f:
    VCI = json.load(f)

# All values in MILLION VND (triệu đồng) unless noted (OCB raw VND converted to triệu đồng).
# Sources: consolidated Q3/2026 BCTC PDFs in pdfs/<TICKER>_Q3_2026.pdf
OCR_Q3 = {
    "VCB": dict(
        p_npl=39, p_casa=44,
        g1=1_798_281_191, g2=4_994_510, g3=2_571_437, g4=1_657_212, g5=8_588_936,
        extra=0, table_total=1_816_093_286, prov_ocr=None,
        demand=566_125_581, dep_total=1_781_703_044,
        src="vietstock_Hopnhat",
    ),
    "BID": dict(
        p_npl=21, p_casa=25,
        g1=2_474_803_969, g2=39_505_202, g3=13_047_116, g4=7_465_547, g5=26_973_347,
        extra=0, table_total=2_561_795_181, prov_ocr=18_967_424 + 15_903_880,
        demand=469_723_783, dep_total=2_360_524_779,
        src="vietstock_Hopnhat",
    ),
    "CTG": dict(
        p_npl=40, p_casa=43,
        g1=2_092_613_792, g2=23_062_745, g3=7_522_913, g4=2_957_001, g5=15_301_348,
        extra=0, table_total=2_141_457_799, prov_ocr=15_945_603 + 25_406_962,
        demand=440_840_324, dep_total=1_944_301_019,
        src="vietstock_Hopnhat",
    ),
    "TCB": dict(
        p_npl=47, p_casa=58,
        g1=795_044_933, g2=7_640_722, g3=3_235_156, g4=2_462_069, g5=5_350_874,
        extra=54_739_638, table_total=868_473_392, prov_ocr=None,
        demand=205_336_117, dep_total=661_390_195,
        src="vietstock_Hopnhat",
    ),
    "MBB": dict(
        p_npl=31, p_casa=43,
        g1=1_249_640_585, g2=17_013_532, g3=7_230_947, g4=4_778_315, g5=9_465_064,
        extra=0, table_total=1_288_128_443, prov_ocr=None,
        demand=326_388_841, dep_total=993_988_042,
        src="vietstock_Hopnhat",
    ),
    "ACB": dict(
        p_npl=18, p_casa=21,
        g1=726_792_556, g2=7_094_063, g3=2_334_513, g4=1_566_755, g5=5_193_004,
        extra=22_633_524, table_total=765_614_415, prov_ocr=None,
        demand=114_871_443, dep_total=596_302_324,  # narrow demand (excludes 10,119,152 demand savings)
        src="vietstock_Hopnhat",
    ),
    "VPB": dict(
        p_npl=40, p_casa=54,
        g1=1_091_298_467, g2=43_181_552, g3=13_871_940, g4=15_176_903, g5=8_746_072,
        extra=39_868_849, table_total=1_212_143_783, prov_ocr=None,
        # p40 image: g4/extra fixed 2026-12-04 (were 15_176_803/39_868_949 -> offsetting, A1 still passed)
        demand=97_211_634, dep_total=793_047_430,
        src="vpbank_IR_BCTC-hop-nhat-3Q26.pdf",
    ),
    "HDB": dict(
        p_npl=26, p_casa=31,
        g1=667_432_504, g2=27_821_455, g3=9_855_435, g4=6_128_282, g5=8_658_740,
        extra=0, table_total=719_896_416, prov_ocr=None,
        demand=53_658_884, dep_total=709_166_544,
        src="vietstock_Hopnhat_1",
    ),
    "STB": dict(
        p_npl=29, p_casa=31,
        g1=631_269_501, g2=17_710_496, g3=19_359_309, g4=9_440_512, g5=22_566_694,
        extra=0, table_total=700_346_512, prov_ocr=None,
        demand=147_005_867, dep_total=775_421_554,
        src="vietstock_Hopnhat",
    ),
    "SHB": dict(
        p_npl=27, p_casa=33,
        g1=646_096_610, g2=9_316_176, g3=2_351_598, g4=4_614_920, g5=7_922_518,
        extra=0, table_total=670_301_822, prov_ocr=4_974_547 + 7_184_571,
        demand=43_036_091, dep_total=646_402_306,
        src="vietstock_Hopnhat",
    ),
    "TPB": dict(
        p_npl=39, p_casa=46,
        g1=315_580_874, g2=8_759_882, g3=2_608_964, g4=1_936_359, g5=2_483_919,
        extra=2_790_153, table_total=334_160_151, prov_ocr=None,
        demand=49_323_474, dep_total=301_633_971,
        src="vietstock_Hopnhat",
    ),
    "MSB": dict(
        p_npl=31, p_casa=38,
        g1=222_757_879, g2=3_903_964, g3=1_233_021, g4=1_389_493, g5=3_662_305,
        extra=0, table_total=232_946_662, prov_ocr=None,
        demand=44_390_526, dep_total=217_397_520,
        src="vietstock_Hopnhat",
    ),
    "OCB": dict(
        p_npl=24, p_casa=26,
        g1=206_987_523.539906, g2=3_737_732.934246,
        g3=1_408_459.979312, g4=1_508_483.205453, g5=5_851_717.338845,
        extra=304_754.681039, table_total=219_798_671.678801,
        prov_ocr=(1_602_316_506_778 + 3_494_573_426_305) / 1e6,
        demand=18_158_573.081946, dep_total=152_005_951.704491,
        demand_parts=(16_883_149.055943, 1_275_424.026003),  # p26 VND + FX; OCR total line has 1 bad digit
        src="vietstock_Hopnhat",
    ),
    "LPB": dict(
        p_npl=79, p_casa=49,
        g1=465_946_269, g2=6_614_305, g3=2_748_607, g4=2_610_568, g5=3_650_004,
        extra=0, table_total=481_569_753, prov_ocr=None,
        demand=27_625_768, dep_total=421_830_585,
        src="vietstock_LPB_Q3_2026",
    ),
    "EIB": dict(
        p_npl=25, p_casa=27,
        g1=143_279_026, g2=4_613_600, g3=1_868_926, g4=437_981, g5=1_666_058,
        extra=0, table_total=151_865_591, prov_ocr=1_126_497 + 518_002,
        demand=20_488_749, dep_total=158_298_919,
        src="vietstock_Hopnhat",
    ),
    "NAB": dict(
        p_npl=25, p_casa=29,
        g1=214_148_241, g2=1_448_101, g3=463_587, g4=714_517, g5=2_339_984,
        extra=0, table_total=219_114_430, prov_ocr=None,
        demand=10_267_288, dep_total=207_704_016,
        src="vietstock_Hopnhat",
    ),
    "SSB": dict(
        p_npl=36, p_casa=44,
        g1=249_966_235, g2=2_604_983, g3=596_919, g4=598_847, g5=4_687_845,
        extra=0, table_total=258_454_829, prov_ocr=None,
        demand=21_228_863, dep_total=196_599_765,
        src="vietstock_Hopnhat_1",
    ),
    # Reviewed consolidated Q3/2026 from cafef (not on vietstock):
    # cafefnew.mediacdn.vn/Images/Uploaded/DuLieuDownload/BCTC/VIB_202610282020VIB2020BCTC20hop20nhat20soat20xet20Quy203202026_29102026160932.pdf
    # sha256 21ab3ac7480435cca48b3e10c30550bddc20ea4189fa494990f34825e04ce4e4
    "VIB": dict(
        p_npl=65, p_casa=45,
        g1=386_678_267, g2=11_466_365, g3=3_991_047, g4=3_525_680, g5=5_650_339,
        extra=0, table_total=411_311_698, prov_ocr=3_042_460 + 2_457_440,
        demand=36_575_629, dep_total=322_211_430,
        src="cafef_Hopnhat_soatxet",
    ),
    # --- Dot 2 (6 remaining IU BANK tickers asof 2026-12-01) ---
    "ABB": dict(
        p_npl=16, p_casa=19,
        g1=130_384_906, g2=2_296_591, g3=541_670, g4=375_610, g5=993_026,
        extra=0, table_total=134_591_803, prov_ocr=None,
        demand=12_947_088, dep_total=152_913_845,
        src="abbank_IR_Q3_2026",
    ),
    "BVB": dict(
        p_npl=27, p_casa=35,
        g1=81_305_523, g2=1_189_912, g3=584_136, g4=648_062, g5=1_219_780,
        extra=65_559, table_total=85_012_972, prov_ocr=None,
        demand=7_682_938, dep_total=88_465_691,
        src="vietstock_Hopnhat",
    ),
    "KLB": dict(
        p_npl=26, p_casa=30,
        g1=76_012_816, g2=894_986, g3=354_285, g4=422_861, g5=780_350,
        extra=0, table_total=78_465_298, prov_ocr=None,
        demand=4_745_132 + 137_174, dep_total=81_826_711,
        demand_parts=(4_745_132, 137_174),  # narrow demand (excludes 12,024 + 1,775 demand savings; matches FiinPro 2025Q4)
        src="vietstock_Hopnhat",
    ),
    "NVB": dict(
        p_npl=32, p_casa=39,
        g1=142_460_465, g2=856_308, g3=362_135, g4=410_394, g5=6_571_384,
        extra=0, table_total=150_660_686, prov_ocr=None,
        demand=18_233_796, dep_total=185_184_051,
        demand_parts=(18_109_323, 124_473),
        src="cafef_Hopnhat",
    ),
    "PCB": dict(
        p_npl=32, p_casa=42,
        g1=165_180_176, g2=1_388_643, g3=549_183, g4=216_174, g5=4_117_772,
        extra=0, table_total=171_451_948, prov_ocr=None,
        demand=20_337_497, dep_total=208_893_170,
        src="pvcombank_IR_Hopnhat_Q3_2026",
    ),
    "VAB": dict(
        p_npl=32, p_casa=39,
        g1=95_261_508, g2=84_866, g3=1_302_093, g4=7_876, g5=23_877,
        extra=0, table_total=96_680_220, prov_ocr=719_945 + 11_639,
        demand=6_960_224 + 112_740, dep_total=107_187_561,
        demand_parts=(6_960_224, 112_740),
        src="vietstock_Hopnhat",
    ),
}

# Per-cell transcription attestation. The sum invariant (A1) cannot catch two offsetting typos (VPB 2026-12-04),
# so every loan-quality cell g1..g5/extra and the demand-deposit cell must be attested by ONE of:
#   ocr    : the exact formatted number appears in this bank's own OCR text (ocr_300dpi / ocr_150dpi)
#   visual : read off the rendered PDF page image (page recorded here)
#   parts  : demand == sum of its sub-lines, each OCR-attested
#   sum    : the ONLY unattested loan cell -> uniquely implied by A1 + A2 (table_total == VCI gross)
VISUAL_ATTESTED = {  # (ticker, cell): (page, value read off the image) -- value is pinned, not just the key
    ("VPB", "g4"): (40, 15_176_903), ("VPB", "extra"): (40, 39_868_849),  # OCR garbled; also quant-skeptic 12-04
    ("VCB", "g5"): (39, 8_588_936),                                       # OCR page lost the numbers
    # Dot 2 visual attestations (scanned PDFs where tesseract misread digits)
    ("BVB", "g2"): (27, 1_189_912), ("BVB", "extra"): (27, 65_559), ("BVB", "demand"): (35, 7_682_938),
    ("NVB", "demand"): (39, 18_233_796),
    ("PCB", "g1"): (32, 165_180_176), ("PCB", "g2"): (32, 1_388_643), ("PCB", "g3"): (32, 549_183),
    ("PCB", "g4"): (32, 216_174), ("PCB", "g5"): (32, 4_117_772), ("PCB", "demand"): (42, 20_337_497),
}
LOAN_CELLS = ("g1", "g2", "g3", "g4", "g5", "extra")


def _fmt(v):
    if isinstance(v, float) and v != int(v):  # OCB is in raw VND (stored /1e6)
        return f"{round(v * 1e6):,}".replace(",", ".")
    return f"{int(v):,}".replace(",", ".")


def _in_ocr(v, txt):
    return re.search(r"(?<![\d.])" + re.escape(_fmt(v)) + r"(?![\d])", txt) is not None


def attest_cells(t, d):
    files = glob.glob(os.path.join(DATA_DIR, "ocr_300dpi", f"{t}_p*.txt")) + \
        glob.glob(os.path.join(DATA_DIR, "ocr_150dpi", t, "p*.txt"))
    txt = "\n".join(open(f, encoding="utf-8").read().replace(",", ".") for f in files)
    how = {}
    for k in LOAN_CELLS + ("demand",):
        if not d[k]:
            how[k] = "zero"
        elif _in_ocr(d[k], txt):
            how[k] = "ocr"
        elif (t, k) in VISUAL_ATTESTED and VISUAL_ATTESTED[(t, k)][1] == d[k]:
            how[k] = f"visual_p{VISUAL_ATTESTED[(t, k)][0]}"
        elif k == "demand" and d.get("demand_parts") and all(_in_ocr(x, txt) for x in d["demand_parts"]) \
                and abs(sum(d["demand_parts"]) - d["demand"]) < 1e-4:
            how[k] = "parts"
    open_loan = [k for k in LOAN_CELLS if k not in how]
    if len(open_loan) == 1:
        how[open_loan[0]] = "sum"
    missing = [k for k in LOAN_CELLS + ("demand",) if k not in how]
    assert not missing, f"{t}: unattested cells {missing} (two+ unattested loan cells can hide offsetting typos)"
    return how


T18 = [
    "VCB", "BID", "CTG", "TCB", "MBB", "ACB",
    "VPB", "VIB", "HDB", "STB", "SHB", "TPB",
    "MSB", "OCB", "LPB", "EIB", "NAB", "SSB",
]
T6 = ["ABB", "BVB", "KLB", "NVB", "PCB", "VAB"]
T24 = T18 + T6


def calc_nim_ytd_9m(t):
    bs, inc = VCI[t]["bs"], VCI[t]["inc"]
    nii_9m = sum((inc["net_interest_income"].get(q) or 0.0) for q in ("2026-Q1", "2026-Q2", "2026-Q3"))
    ea_keys = [
        "balances_with_the_sbv",
        "placements_with_and_loans_to_other_credit_institutions",
        "trading_securities_net",
        "loans_and_advances_to_customers_net",
        "investment_securities",
    ]
    eas = []
    for q in ("2025-Q4", "2026-Q1", "2026-Q2", "2026-Q3"):
        eas.append(sum((bs.get(k, {}).get(q) or 0.0) for k in ea_keys))
    avg_ea = sum(eas) / 4.0
    return round(nii_9m * (4.0 / 3.0) / avg_ea * 100.0, 3)


def _atomic_to_csv(df, path):
    """tmp cùng thư mục + os.replace: người đọc (lag_dd_pack) không bao giờ thấy file ghi dở."""
    fd, tmp = tempfile.mkstemp(prefix=os.path.basename(path) + ".", suffix=".tmp", dir=os.path.dirname(path))
    os.close(fd)
    try:
        df.to_csv(tmp, index=False)
        os.replace(tmp, path)
    except BaseException:
        os.unlink(tmp)
        raise


def main():
    tf = pd.read_parquet(TF_PARQUET)
    tf_q3 = tf[(tf["ticker"].isin(T24)) & (tf["quarter"] == "2026Q3")].set_index("ticker")

    verify_rows = []
    new_rows = []

    for t in T24:
        bs = VCI[t]["bs"]
        vci_gross = bs["loans_and_advances_to_customers"]["2026-Q3"] / 1e6
        vci_prov = abs(bs["less_provision_for_losses_on_loans_and_advances_to_customers"]["2026-Q3"]) / 1e6
        vci_dep = bs["deposits_from_customers"]["2026-Q3"] / 1e6
        nim = calc_nim_ytd_9m(t)
        rel_date = str(tf_q3.loc[t, "Release_Date"])[:10] if t in tf_q3.index else None

        if t not in OCR_Q3:
            verify_rows.append(dict(
                ticker=t, quarter="2026Q3", release_date=rel_date,
                inv_a_sum=False, inv_b_vci_loans=False, inv_c_vci_dep=False, inv_prov=None,
                npl_ratio_3_5_pct=None, nim_pct=nim, casa_ratio_pct=None, llr_coverage_pct=None,
                flags="nim_only|pdf_not_located", src="VCI_only",
            ))
            new_rows.append(dict(
                ticker=t, year=2026, quarter=3,
                npl_ratio_3_5_pct=None, nim_pct=nim, casa_ratio_pct=None, llr_coverage_pct=None,
                flags="nim_only|pdf_not_located",
            ))
            continue

        d = OCR_Q3[t]
        how = attest_cells(t, d)
        comp_sum = d["g1"] + d["g2"] + d["g3"] + d["g4"] + d["g5"] + d["extra"]
        tol = 1.0 if t == "VAB" else 1e-4  # VAB PDF rounds to integer million VND while VCI keeps raw VND decimals
        inv_a = abs(comp_sum - d["table_total"]) < 1e-4
        inv_b = abs(d["table_total"] - vci_gross) < tol
        inv_c = abs(d["dep_total"] - vci_dep) < tol
        inv_p = None if d["prov_ocr"] is None else (abs(d["prov_ocr"] - vci_prov) < tol)

        assert inv_a, f"{t} inv_a failed: {comp_sum} vs {d['table_total']}"
        assert inv_b, f"{t} inv_b failed: {d['table_total']} vs {vci_gross}"
        assert inv_c, f"{t} inv_c failed: {d['dep_total']} vs {vci_dep}"
        if inv_p is not None:
            assert inv_p, f"{t} inv_p failed: {d['prov_ocr']} vs {vci_prov}"

        npl_abs = d["g3"] + d["g4"] + d["g5"]
        prov = d["prov_ocr"] if d["prov_ocr"] is not None else vci_prov
        # Same basis as the 2010Q1..2026Q2 history: NET loans (gross - provision). See backverify_cols.py.
        npl_pct = round(npl_abs / (d["table_total"] - prov) * 100.0, 3)
        npl_gross_pct = round(npl_abs / d["table_total"] * 100.0, 3)  # verification file only
        llr_pct = round(prov / npl_abs * 100.0, 3)
        casa_pct = round(d["demand"] / d["dep_total"] * 100.0, 3)

        flags = "no_fiinpro_history" if t == "PCB" else ""
        verify_rows.append(dict(
            ticker=t, quarter="2026Q3", release_date=rel_date,
            inv_a_sum=inv_a, inv_b_vci_loans=inv_b, inv_c_vci_dep=inv_c, inv_prov=inv_p,
            npl_ratio_3_5_pct=npl_pct, nim_pct=nim, casa_ratio_pct=casa_pct, llr_coverage_pct=llr_pct,
            flags=flags, src=d["src"], npl_gross_basis_pct=npl_gross_pct,
            attest="|".join(f"{k}:{v}" for k, v in how.items()),
        ))
        new_rows.append(dict(
            ticker=t, year=2026, quarter=3,
            npl_ratio_3_5_pct=npl_pct, nim_pct=nim, casa_ratio_pct=casa_pct, llr_coverage_pct=llr_pct,
            flags=flags,
        ))

    vdf = pd.DataFrame(verify_rows)
    _atomic_to_csv(vdf, VERIFY_CSV)
    print(vdf.to_string(index=False))

    hist = pd.read_csv(FIIN_CSV)
    new_df = pd.DataFrame(new_rows)
    for path, withhold in ((OUT_CSV_WITH_VCI_NIM, False), (OUT_CSV, True)):
        q3 = new_df.copy()
        if withhold:
            q3["nim_pct"] = float("nan")
            q3["flags"] = [NIM_WITHHELD_FLAG if not f else f + "|" + NIM_WITHHELD_FLAG for f in q3["flags"]]
        combined = pd.concat([hist, q3], ignore_index=True)
        combined = combined.sort_values(["ticker", "year", "quarter"], kind="mergesort").reset_index(drop=True)
        _atomic_to_csv(combined, path)
        print(f"\nSaved {path}: {len(combined)} rows ({len(hist)} hist + {len(q3)} new 2026Q3, nim withheld={withhold})")


if __name__ == "__main__":
    main()
