#!/usr/bin/env python3
"""rating_8l.py — 8L Quality Rating 1-5 (credit-agency-style), sector-aware.

═══ VERSION: 8L v2 (2026-06-16) — 2-axis composite valuation ═══
  v1 = quality rating (axis 1) × pb_z-only valuation (axis 2).
  v2 upgrades axis 2 to a COMPOSITE value_score = 0.35·pb_z(relative) + 0.65·(1/PE sector-neutral, absolute)
     + CFO-3Y confirm(±) + track-record bonus(proven-5Y-cash + ROE_Min5Y>0.10); chronic-destroyer TRAP gate
     = ROE_Min3Y<0 (not 5Y — spares recovered one-off COVID scars); PERCENTILE zones (top30/40/30, no fitted
     cutoff). Walk-forward + correct-universe (rating≤3) validated. Paper-diff gating to go-live 2026-06-30.


One axis = business durability / permanent-capital-impairment risk (NOT a buy signal).
  1 AAA/AA · 2 A · 3 BBB (lowest investment grade) | 4 BB · 5 B/CCC (speculative).
Router: BANK(ICB8355) / POWER(ICB7535) / CYCLICAL(commodity map+sugar) / COMPOUNDER(rest).
Through-the-cycle (uses _Min5Y floors), sticky, hard red-flag gate. Spec: rating_8l_criteria.md.
Validated (a): bins monotonic on fwd-12M return + downside; 3/4 boundary = dip-opportunity vs trap.

★★ STANDING RULE — MOAT UPGRADE REQUIRES AUDIT (user 2026-06-14) ★★
A moat may LIFT a rating (the +1 notch, prelim 2/3 -> top tier) ONLY when it has passed a 5F
competitive audit recorded in data/moat_tags.csv. Concretely:
  • moat_tier == WIDE (5F-validated)  -> notch allowed (can reach rating 1 / AAA).
  • registry NARROW / NONE            -> NO notch (a NARROW moat can erode — e.g. FPT −40% on AI
                                          fear despite stable earnings — so it must not reach AAA).
  • ticker ABSENT from the registry   -> quant notch TOLERATED ONLY as a temporary placeholder
                                          ("audit dần"); it is NOT a trusted upgrade. The moment such
                                          a name becomes screener/decision-relevant (liquid, surfaced
                                          in a list), it MUST be 5F-audited (added to moat_tags.csv)
                                          BEFORE the moat upgrade is relied upon.
The crude quant moat_tag() (GPM/ROE) is a PROXY, never a substitute for the 5F audit. Do NOT widen
what the moat notch can do without a corresponding audited moat_tags.csv entry. (Quant-fortress names
with core_score>=10 reach rating 1 on the scorecard alone — that is moat-INDEPENDENT and unaffected.)

WIRED into the live pipeline (pt_8l_daily.bat): exports data/rating_8l.csv + rating_8l_top30.csv +
rating_8l_buynow.csv + rating_8l_screener.csv (the default 2-axis quality×value list).
Usage: python rating_8l.py
"""
import warnings; warnings.filterwarnings("ignore")
import os, sys, subprocess, tempfile
try: sys.stdout.reconfigure(encoding="utf-8")
except Exception: pass
from datetime import datetime
from io import StringIO
from zoneinfo import ZoneInfo
import numpy as np, pandas as pd

_HERE_8L = os.path.dirname(os.path.abspath(__file__))
if _HERE_8L not in sys.path:
    sys.path.insert(0, _HERE_8L)
from rating_8l_core import (  # noqa: E402
    COMMODITY_MAP, SUGAR_SET, CEMENT_SET,
    HOLDING_OVERRIDE, REALESTATE_OVERRIDE, INSURANCE_ICB, SECURITIES_ICB,
    route_of as _core_route_of,
    real_lev, moat_tag, core_score, stability, redflag, bin_core,
    eq_flag_detail,
    rate_securities_detail as rate_securities,
    rate_insurance_detail as rate_insurance,
    rate_realestate_detail as rate_realestate,
    rate_power_proxy_detail,
    active_forensic_map,
)
eq_flag = eq_flag_detail

WORKDIR = os.environ.get("WORKDIR_8L", r"/home/trido/thanhdt/WorkingClaude")
PROJECT = "lithe-record-440915-m9"
BQ_BIN  = os.environ.get("BQ_BIN", (r"bq" if os.name=="nt" else "bq"))
# D&A_HEAVY value-route (2026-07-04, job Taylor_20260704_102937). NAME-LEVEL whitelist of capital-intensive
# names whose heavy depreciation depresses reported earnings, so 1/PE understates value; EVEB (EV/EBITDA,
# pre-D&A) is the cleaner value lens. Membership verified NAME-LEVEL (DA/Revenue>=5% TTM, job
# Taylor_20260704_100727) — NOT by ICB: gas/oil-distribution (GAS/PLX/BSR) are D&A-LIGHT false candidates and
# are excluded; all real-estate excluded (DA_margin proxy contaminated). This is a VALUE-AXIS route ONLY:
# it re-weights value_score/zone in the screener under VALUE_VERSION=v3_da/v3_div (v3_div = default); it does NOT touch the 8L quality
# rating (1-5), and NOTHING downstream (custom30V/BAL/LAG or any trading selector) reads it. POWER
# (GEG/POW/QTP/NT2) keeps its own rating+value route (handled separately below), not merged here.
DA_HEAVY_SET = {
 "ACV","GMD","HAH","PHP","VSC",        # ports
 "PVT","PVP","VOS",                    # tankers
 "CII","HHV","CTI","PC1",             # BOT-toll
 "FOX","VGI",                          # telecom
 "PVD","BWE","REE","VGC","KSV","MSR","VPL","HAG","AAA"}

def bq(sql):
    with tempfile.NamedTemporaryFile(mode="w", suffix=".sql", delete=False, encoding="utf-8") as f:
        f.write(sql); tmp = f.name
    try:
        r = subprocess.run(f'{"type" if os.name=="nt" else "cat"} "{tmp}" | "{BQ_BIN}" query --use_legacy_sql=false '
                           f'--project_id={PROJECT} --format=csv --max_rows=100000',
                           capture_output=True, text=True, timeout=300, shell=True)
    finally:
        try: os.unlink(tmp)
        except Exception: pass
    if not r.stdout.strip(): raise RuntimeError("bq no rows. stderr:\n"+r.stderr[-1500:])
    return pd.read_csv(StringIO(r.stdout.strip()))

MAIN_SQL = """
WITH L AS (SELECT MAX(time) mx FROM tav2_bq.ticker_1m)
SELECT t.ticker, t.ICB_Code,
  t.ROIC3Y, t.ROIC_Min3Y, t.ROE_Min3Y, t.ROIC_Trailing, t.ROIC5Y, t.ROIC_Min5Y, t.ROE_Min5Y, t.ROE5Y, t.Debt_Eq_P0, t.FSCORE,
  t.CF_OA_P0, t.CF_OA_P1, t.CF_OA_P2, t.CF_OA_P3,
  t.NP_P0, t.NP_P1, t.NP_P2, t.NP_P3,
  t.PB, t.PE, t.PCF, t.EVEB, ROUND(SAFE_DIVIDE(t.PB-t.PB_MA5Y, NULLIF(t.PB_SD5Y,0)),2) AS pb_z,
  t.Close, t.Price, t.OShares, t.Dividend_Min3Y,
  ROUND(t.Trading_Value_1M_P50/1e9,2) AS liq_bn,
  ROUND((SAFE_DIVIDE(t.Close,t.HI_3M_T1)-1)*100,1) AS drop_pct
FROM tav2_bq.ticker_1m AS t, L
WHERE t.time = L.mx
"""
# GPM_P0 + ROE_Trailing + REAL leverage (STLTDebt_Eq = interest-bearing debt/equity, NOT total-liab)
# + UnearnRev (người mua trả tiền trước / deferred revenue = RE forward-recognition pipeline)
FIN_SQL = """
SELECT ticker, GPM_P0,GPM_P1,GPM_P2,GPM_P3,GPM_P4,GPM_P5,GPM_P6,GPM_P7,
       Revenue_P0,Revenue_P1,Revenue_P2,Revenue_P3,Revenue_P4,Revenue_P5,Revenue_P6,Revenue_P7,
       NP_P4,NP_P5,NP_P6,NP_P7, CF_OA_5Y, CF_OA_3Y,
       ROE_Trailing, ROE3Y, STLTDebt_Eq_P0, STLTDebt_Eq_P4, Debt_Eq_P4, UnearnRev_P0, totalAsset_P0,
       (SELECT COUNTIF(n<0) FROM UNNEST([NP_P0,NP_P1,NP_P2,NP_P3,NP_P4,NP_P5,NP_P6,NP_P7]) n) AS neg_q
FROM (
  SELECT t.*, ROW_NUMBER() OVER (PARTITION BY t.ticker ORDER BY t.time DESC) rn
  FROM tav2_bq.ticker_financial AS t)
WHERE rn = 1
"""

# Sector router maps/lambdas (INSURANCE_ICB, SECURITIES_ICB, HOLDING_OVERRIDE, REALESTATE_OVERRIDE)
# are imported from rating_8l_core.py (single source of truth).
# 5F-AUDITED moat governance (user 2026-06-14, "siết A-mềm"): the quant moat_tag()=STRONG +1 notch (which
# lifts a prelim-2/3 name to the top) may fire ONLY when the 5F competitive audit (data/moat_tags.csv,
# moat_tier) rates the moat WIDE — a NARROW moat can erode (e.g. FPT −40% on AI fear despite stable
# earnings) so it must NOT reach AAA via the notch. Registry NARROW/NONE -> NO notch (scorecard stands).
# Ticker ABSENT from registry -> NO upgrade (marked 'moat_audit_cand' for 5F audit queue). NOTE: this only
# gates the MOAT NOTCH; a quant-fortress (core_score>=10 -> prelim 1) still earns rating 1 (moat-independent).
MOAT_TIER = {}   # {ticker: 'WIDE'/'NARROW'/'NONE'} loaded from data/moat_tags.csv in main()
# FORENSIC OVERRIDE REGISTRY (2026-06-20): persists HUMAN forensic findings (related-party earnings,
# manipulation, accounting/governance) that quant ratios can't reliably catch (e.g. KSF: 50% ROE but
# profit from internal transactions -> AR/rev 2.0x, no cash collection). Mirrors moat_tags.csv but NEGATIVE.
# severity 'exclude' = remove from golden-floor + BUY/ACC (force 4_TRAP); 'watch' = keep but flag. Data in
# data/forensic_flags.csv. This is the persistence layer so a once-found forensic case is remembered forever.
FORENSIC = {}    # {ticker: (severity, flag_type, note)}

# Cờ "state DT5G đọc được có thể là của HÔM QUA" — mặc định False, chỉ `dt5g_state_today()`
# bật lên. Để MODULE-LEVEL (không đổi chữ ký hàm nào) vì rating_8l có >20 caller: thêm tham
# số/giá trị trả về mới sẽ phá caller chưa sẵn sàng. Caller nào quan tâm thì đọc thêm
# `rating_8l.DT5G_STALE` / `DT5G_STALE_REASON`; caller cũ không đọc thì hành vi y hệt trước.
DT5G_STALE = False
DT5G_STALE_REASON = ""


def dt5g_state_today(quiet=False):
    """State DT5G của phiên gần nhất + cờ "publisher CỦA TA đã chạy xong hôm nay chưa".

    `SELECT state ... ORDER BY time DESC LIMIT 1` KHÔNG đủ để biết state có tươi không:
    bảng `vnindex_5state_dt5g_live` có writer thứ hai (pipeline kaffa_v2 ~17:12 ICT) đẩy
    MAX(time)=hôm nay kể cả khi chain của ta chết sạch — query vẫn trả 1 dòng "của hôm nay"
    (audit §14, job Winston_20260731_062642). Bằng chứng DUY NHẤT cho việc publisher của ta
    chạy xong là `golive_state_today.json`, dùng lại y nguyên artifact + luật của gate
    `bq_freshness_check.sh` (module `dt5g_freshness`), KHÔNG dựng cơ chế freshness thứ hai.

    Trả (state:int|None, stale:bool). KHÔNG chặn: state cũ vẫn trả về, chỉ gắn cờ + in WARN.
    """
    dt5g_freshness_flag(quiet=quiet)
    st = bq("SELECT state FROM tav2_bq.vnindex_5state_dt5g_live ORDER BY time DESC LIMIT 1")
    return (int(st["state"].iloc[0]) if len(st) else None), DT5G_STALE


def dt5g_freshness_flag(quiet=False):
    """Chỉ phần KIỂM ĐỘ TƯƠI (đọc 1 file, không chạm BQ) — tách khỏi `dt5g_state_today` để
    gọi được SỚM trong main(): chỗ đọc state nằm sâu trong khối `try` deposit-tilt, một lỗi
    không liên quan ở đó (thiếu deposit_rate_vn…) sẽ nuốt luôn cảnh báo độ tươi.
    """
    global DT5G_STALE, DT5G_STALE_REASON
    try:
        from dt5g_freshness import dt5g_publisher_evidence
        ev = dt5g_publisher_evidence()
    except Exception as e:                      # thiếu module ⇒ coi như KHÔNG biết ⇒ cảnh báo
        ev = {"is_stale": True, "reason": f"không kiểm được bằng chứng publisher ({e})"}
    DT5G_STALE, DT5G_STALE_REASON = bool(ev["is_stale"]), ev.get("reason", "")
    if DT5G_STALE and not quiet:
        print(f"  ⚠️ DT5G có thể là state HÔM QUA — {DT5G_STALE_REASON}")
    return DT5G_STALE


# ---------- scorecards (imported from rating_8l_core.py) ----------
# Note: rating_8l_core exports real_lev, moat_tag, core_score, stability, redflag, bin_core,
# eq_flag_detail (aliased above as eq_flag for tuple compatibility), rate_securities, rate_insurance, rate_realestate.


def rate_row(r):
    """returns dict with rating + diagnostics."""
    route = r["route"]
    s, cfo_np, ttm_np = core_score(r)
    moat = moat_tag(r, r["ROE5Y"])
    rf = redflag(r, ttm_np)
    note = ""
    if route == "SECURITIES":
        rating, note = rate_securities(r)
    elif route == "INSURANCE":
        rating, note = rate_insurance(r)
    elif route == "REALESTATE":
        rating, note = rate_realestate(r, cfo_np, ttm_np)
    elif route == "BANK":
        rating, note = rate_bank(r)
    elif route == "POWER":
        rating, note = rate_power(r)
    elif route == "CYCLICAL":
        if rf: rating = 5; note = "redflag:"+rf
        elif pd.notna(real_lev(r)) and real_lev(r) > 1.5: rating = 5; note = "debt/eq>1.5 trough-fragile"
        else:
            prelim = bin_core(s)
            fortress = (pd.notna(real_lev(r)) and real_lev(r)<=0.2 and pd.notna(r.get("ROIC3Y")) and r["ROIC3Y"]>=0.20)
            rating = prelim if prelim>=2 else (1 if fortress else 2)  # cap at 2 unless fortress
            note = "cap2" if (prelim<2 and not fortress) else ("fortress" if fortress else "")
    else:  # COMPOUNDER
        if rf: rating = 5; note = "redflag:"+rf
        else:
            prelim = bin_core(s)
            # Moat notch (prelim 2/3 -> one better) fires ONLY for a 5F-WIDE moat (siết A-mềm): NARROW/NONE
            # cannot earn AAA via the notch, and unaudited (absent from registry) cannot upgrade either
            # (marked moat_audit_cand for 5F review). Quant-fortress (prelim 1, core>=10) is moat-independent.
            rating = prelim
            if moat=="STRONG" and prelim in (2,3):
                _tier = MOAT_TIER.get(r.get("ticker"))
                if _tier == "WIDE":
                    rating = prelim-1; note = "moat↑1"
                elif _tier is None:
                    note = "moat_audit_cand"
                else:
                    note = f"moat↑1 REVOKED(5F:{_tier})"
            # Cyclical-peak / unstable-profitability cap: wire the EXISTING stability() metric into the
            # rating (it was computed for display only — a latent gap vs its own intent "high ROE ≠ moat").
            # stab<=0.5 means trailing ROE is a cyclical peak (ROE_Trailing/ROE3Y>1.8) or margins are highly
            # volatile => not investment-grade, demote to >=3. NOT a ROE_Min hard-gate (a single weak quarter
            # never triggers it). Surgical & validated 2026-06-05: catches the float/leverage-inflated ROE
            # mirage (e.g. VVS ROE_TTM 74% on GPM 7.6% / ROE_Min5Y 6.4%) with ZERO false positives in tier-1.
            stab_cap = stability(r)
            if pd.notna(stab_cap) and stab_cap <= 0.5 and rating < 3:
                rating = 3; note = (note+" " if note else "")+"stab≤.5→cap3"
            # No ROE_Min/ROIC_Min hard gate (user): a single weak quarter in 3Y must not cap a name whose
            # annual result is fine. The scorecard's ROIC/ROE/cash axes already score weak names low.
            # Rating 5 = IMPAIRED (lossmaking / over-leveraged = the red-flag branch). A PROFITABLE company,
            # however thin (e.g. CTD: GPM 4%, weak CFO, but NP+ & net-cash), is at worst speculative=4 not 5.
            if rating == 5: rating = 4; note = (note+" " if note else "")+"profitable→4"
    # EARNINGS-QUALITY gate (operating routes only): downgrade non-core/one-off-driven earnings in a
    # levered company even if the scorecard looks fine (HAG: ROIC/ROE/FSCORE recovered -> rating 2, but
    # NP≈GP & CFO5Y<0 & levered). FLOOR (max = worse), never an upgrade; after moat so it can't be rescued.
    if route in ("COMPOUNDER", "CYCLICAL"):
        eq, eqn = eq_flag_detail(r)
        if eq > rating: rating = eq; note = (note+" " if note else "")+eqn
    rf_disp = rf if route in ("COMPOUNDER", "CYCLICAL") else ""  # D/E doesn't apply to bank/power/realestate
    return dict(rating=rating, core_score=s, moat=moat, stab=stability(r), cfo_np=cfo_np, note=note, redflag=rf_disp)

# bank rating from cached lens v3 (gate + metrics)
BANKD = {}
def rate_bank(r):
    """ROE (franchise strength) is the BASE; asset quality (NPL+coverage) is a DIFFERENTIATOR for the
    top grades, NOT a hard kill-switch. Market prizes AQ as a PREMIUM (VCB→1) but a high-NPL bank with
    strong ROE+capital is still investable (VPB: NPL 3.6% but ROE 15.5%/CAR 14.3% → 3, not 5).
    Only a genuinely weak franchise (low ROE) → 5. (Replaces the old NPL>3%-AVOID cliff, user 2026-06-02.)"""
    b = BANKD.get(r["ticker"])
    # FAIL-CLOSED 2026-11-19 (user duyệt, job Taylor_20261119_095521): mã ngân hàng KHÔNG có trong
    # data/bank_lens_v3.csv ⇒ 4 (trước đây 3 = điểm BỊA, lọt cổng ≤3 dù không có số liệu nào chống lưng).
    # Phía fa_ratings_8l: rating_8l_history.override_current_bank_aq (phương án B 2026-11-19) đưa nhãn này
    # vào dòng mới nhất dạng CHỈ HẠ HẠNG max(proxy, live, 4), có cổng chặn khi lens đọc lỗi.
    # Giữ NGUYÊN chuỗi nhãn "bank-nodata": override history khớp theo chuỗi này. "bank-noROE" vẫn 3 ở đây
    # (history áp sàn 4 cho nó ở dòng live).
    if not b: return 4, "bank-nodata"
    roe, npl, cov = b.get("ROE"), b.get("NPL"), b.get("coverage")
    if pd.isna(roe): return 3, "bank-noROE"
    if roe < 0.08: return 5, "weak franchise (ROE<8%)"          # only genuine weakness -> 5
    pristine = pd.notna(npl) and npl<=0.012 and pd.notna(cov) and cov>=1.5
    strong   = pd.notna(npl) and npl<=0.020 and pd.notna(cov) and cov>=0.9
    if roe>=0.15 and pristine: return 1, "elite asset-quality"
    if roe>=0.14 and strong:   return 2, "strong asset-quality"
    if roe>=0.12: return 3, "profitable (AQ-modulated)"         # high-NPL-but-profitable (VPB/HDB) land here
    return 4, "modest ROE"

POWERD = {}
def rate_power(r):
    p = POWERD.get(r["ticker"])
    if not p:
        ttm_np = sum(r.get(f"NP_P{i}", np.nan) for i in range(4))
        if pd.notna(r.get("STLTDebt_Eq_P0")) or pd.notna(r.get("Debt_Eq_P0")):
            return rate_power_proxy_detail(r, ttm_np)
        return 3, "power-nodata"
    v = str(p["verdict"]).upper(); cfo = p.get("cfo_ttm_bn", np.nan)
    if "MATURE" in v: return 2, "MATURE_YIELD"
    if "PRE_INFLECTION" in v: return 3, "PRE_INFLECTION buy-zone"
    if "STRESS" in v or "AVOID" in str(p.get("action","")).upper():
        return (5 if (pd.notna(cfo) and cfo<0) else 4), "DEBT_STRESS"
    return 3, "power-other"

def _reconcile_oshares(df):
    """ĐỐI SOÁT `OShares` với nguồn corp-action, FAIL-SAFE về đúng số đang dùng (2026-08-13).

    `OShares` ở đây chỉ nuôi MỘT thứ: `out["ps"] = Price × OShares / doanh thu TTM` → `sales_yield`
    = 1/PS, một trong các trục của composite value v3. Nó là số CP theo QUÝ, nên đứng im tới ~3
    tháng: một đợt cổ tức CP 15% đã ex làm mẫu số sai 15% cho tới khi quý sau công bố.

    `oshares_pit.oshares_reconciled` gọi thêm `oshares_live` (dựng số CP point-in-time từ
    `tav2_bq.corporate_action`) và **chỉ lấy số mới khi HAI NGUỒN KHỚP trong 0,1%**. Lệch, thiếu,
    hay lỗi ⇒ giữ nguyên số của bq_admin mà file này vẫn dùng. Đây là một wrapper AN TOÀN, KHÔNG
    phải một cải tiến: `corp_action_daily.py` mới lên cron HÔM NAY (2026-08-13) và chưa chạy qua
    một lượt vendor đổi lô hay một lần backfill thật nào trong sản xuất, nên nguồn tươi chưa được
    quyền đè lên số đang dùng để chấm rating. Cái nó đem lại lúc này là **đếm được mỗi ngày** hai
    nguồn lệch nhau bao nhiêu mã và mã nào (`data/oshares_reconcile_log.csv`) — cơ sở để user
    quyết có lật nhánh "lệch thì ưu tiên số mới" sau đợt burn-in hay không.

    Bất biến: hàm này KHÔNG BAO GIỜ được làm hỏng/ngưng phiên chấm rating. Mọi lỗi ⇒ trả `df`
    nguyên vẹn. Mọi mã không lấy được số mới ⇒ giữ nguyên giá trị cũ, từng đồng.
    """
    if os.environ.get("OSHARES_RECONCILE", "1") != "1":
        print("  [oshares] TẮT qua OSHARES_RECONCILE=0 -> dùng thẳng OShares của bq_admin "
              "(đây cũng là đường rollback một biến môi trường)")
        return df
    try:
        from oshares_pit import append_log, oshares_reconciled, summarize
        asof = str(bq("SELECT CAST(MAX(time) AS STRING) AS asof FROM tav2_bq.ticker_1m")
                   ["asof"].iloc[0])[:10]
    except Exception as e:
        print(f"  [oshares] bỏ qua đối soát ({type(e).__name__}: {e}) -> giữ OShares của bq_admin")
        return df
    try:
        fb = {t: v for t, v in zip(df["ticker"], df["OShares"])}
        rec = oshares_reconciled(list(fb), asof, fb)
        df["OShares"] = df["ticker"].map({t: r["value"] for t, r in rec.items()})
        s = summarize(rec)
        print(f"  [oshares] asof={asof} n={s['n']} khớp(dùng live)={s['n_live']} "
              f"lệch->giữ số cũ={s['n_fallback_diverge']} "
              f"nghi lỗi DL->giữ số cũ={s['n_fallback_implausible']} "
              f"live từ chối={s['n_fallback_declined']} thiếu={s['n_no_value']}"
              + (f" | lệch nhất {s['worst_ticker']} {s['worst_rel_diff']*100:.2f}%"
                 if s["worst_ticker"] else ""))
        if s["diverged_tickers"]:
            print(f"  [oshares] lệch (giữ số bq_admin): {s['diverged_tickers']}")
        if s["implausible_tickers"]:
            print(f"  [oshares] nghi lỗi dữ liệu vendor: {s['implausible_tickers']}")
        append_log("rating_8l", asof, s)
    except Exception as e:
        print(f"  [oshares] đối soát LỖI giữa chừng ({type(e).__name__}: {e}) -> "
              f"KHÔNG đổi OShares")
    return df


def main():
    # Kiểm độ tươi DT5G NGAY ĐẦU run: dòng WARN này nằm trong log pt_8l_daily và là thứ
    # eod_trading_report/telegram_run_daily soi để chèn cảnh báo vào báo cáo người đọc.
    dt5g_freshness_flag()
    df = _reconcile_oshares(bq(MAIN_SQL))
    try:
        fin = bq(FIN_SQL); df = df.merge(fin, on="ticker", how="left")
    except Exception as e:
        print("financial merge skipped:", e); df["GPM_P0"] = np.nan; df["ROE_Trailing"] = np.nan

    # load 5F-audited moat tiers (only WIDE earns the moat notch)
    global MOAT_TIER
    try:
        _mg = pd.read_csv(os.path.join(WORKDIR,"data","moat_tags.csv"))
        MOAT_TIER = dict(zip(_mg["ticker"], _mg["moat_tier"]))
        _wide = sorted(t for t,v in MOAT_TIER.items() if v=="WIDE")
        print(f"  [moat-gov] {len(MOAT_TIER)} 5F tiers; only WIDE earns +1 notch: {_wide}; registry NARROW/NONE -> no notch")
    except Exception as e:
        print("moat_tags load fail (quant proxy ungated):", e); MOAT_TIER = {}

    # load forensic override registry (human findings that quant can't catch)
    global FORENSIC
    # FAIL-CLOSED tu 2026-09-27 (user duyet). Truoc day la
    #   `except Exception as e: print("forensic_flags load fail (no overrides):", e); FORENSIC = {}`
    # = fail-OPEN tren CONG LIVE: mat overrides thi ma bi co giu nguyen rating that va LOT
    # cong `rating<=3` cua BAL/custom30V/CAPIT, log chi noi "load fail". Day la chieu KHONG
    # an toan (mua mot ma da bi loai bang phan tich forensic), nen chan la dung.
    # Opt-out TUONG MINH: RATING8L_FORENSIC_FLAGS="" (khai bao chay KHONG overrides);
    # dat mot duong dan => dung dung file do, thieu/hong => TU CHOI (khong am tham doi cay).
    _forx_env = os.environ.get("RATING8L_FORENSIC_FLAGS")
    if _forx_env == "":
        print("  [forensic-gov] TAT TUONG MINH (RATING8L_FORENSIC_FLAGS= rong) — KHONG overrides")
        FORENSIC = {}
    else:
        _fpath = _forx_env or os.path.join(WORKDIR, "data", "forensic_flags.csv")
        try:
            from datetime import datetime as _dt
            from zoneinfo import ZoneInfo as _ZI
            from rating_8l_core import active_forensic_map as _afm
            _ict_today = _dt.now(_ZI("Asia/Ho_Chi_Minh")).strftime("%Y-%m-%d")
            FORENSIC = _afm(_fpath, _ict_today)
            _excl = sorted(t for t,(s,_,_) in FORENSIC.items() if s == "exclude")
            print(f"  [forensic-gov] {len(FORENSIC)} flagged active@{_ict_today} ({len(_excl)} exclude: {_excl}); excluded from golden-floor + BUY/ACC")
        except Exception as e:
            # §29: trich exception THAT, khong doan nguyen nhan.
            raise SystemExit(
                "[forensic-gov] TU CHOI CHAY — khong doc duoc registry forensic, va bo qua no"
                " se cho ma da bi co giu nguyen rating that roi LOT cong rating<=3 (BAL /"
                " custom30V / CAPIT)." + os.linesep
                + f"  Duong dan: {_fpath}" + os.linesep
                + f"  Loi that: {type(e).__name__}: {e}" + os.linesep
                + '  Chay KHONG overrides mot cach co y: RATING8L_FORENSIC_FLAGS=""')

    # load sector lenses
    global BANKD, POWERD
    try:
        bank = pd.read_csv(os.path.join(WORKDIR,"data","bank_lens_v3.csv"))
        BANKD = {row["ticker"]: row.to_dict() for _, row in bank.iterrows()}
        bank_set = set(bank["ticker"])
    except Exception as e:
        print("bank lens load fail:", e); bank_set = set()
    try:
        power = pd.read_csv(os.path.join(WORKDIR,"data","power_lens.csv"))
        POWERD = {row["ticker"]: row.to_dict() for _, row in power.iterrows()}
    except Exception as e:
        print("power lens load fail:", e)

    def route_of(r):
        return _core_route_of(r["ticker"], r["ICB_Code"], bank_set=bank_set)
    df["route"] = df.apply(route_of, axis=1)

    res = df.apply(lambda r: pd.Series(rate_row(r)), axis=1)
    out = pd.concat([df, res], axis=1)

    # FORENSIC RATING CAP (2026-06-20, user: extend exclude to trade-universe): a human-flagged 'exclude'
    # name (related-party/manipulation) is capped to rating>=4 so it FAILS the rating<=3 gate everywhere
    # downstream (top30, buynow, live custom30 eligibility). custom30 PIT history is capped date-aware in
    # custom_basket.rating_asof (no hindsight); this is the live snapshot.
    _fx = {t for t, (s, _, _) in FORENSIC.items() if s == "exclude"}
    if _fx:
        _m = out["ticker"].isin(_fx)
        if _m.any():
            out.loc[_m, "rating"] = out.loc[_m, "rating"].clip(lower=4)
            print(f"  [forensic rating-cap] {int(_m.sum())} capped rating>=4 (fails gate<=3): {list(out.loc[_m,'ticker'])}")

    # ---- CFO-yield axis (validated 2026-06-16: orthogonal value-IC vs pb_z, custom30 PIT IC +0.10/t5.2,
    #      robust 10/12yr incl 2022) used as a SECONDARY SORT below — surfaces cash-cheap quality within a
    #      rating×pb_z band. Paired with a cashflow-PEAK guard so we don't rank up peak-cycle value traps. ----
    out["cfo_yield"] = np.where(out["PCF"] > 0, (1.0 / out["PCF"]).round(4), np.nan)   # 1/PCF = CFO yield (noisy ref)
    # PRIMARY stable yield axis = earnings yield (1/PE). Chosen over 1/PCF (user 2026-06-16: CFO not always
    # positive over 4Q -> sign-unstable/cyclical, only ~67% populated). 1/PE: 94-100% populated, highest
    # signal persistence (0.96 vs 0.90), 11/13yr-consistent, equal-or-better IC. (EVEB/DY tested & rejected.)
    # ⚠️ DO NOT rescale PE by (Price/Close). The stored PE is ALREADY on the unadjusted, point-in-time
    # price basis of its own day (PE = Price_raw/EPS_ttm) — proven 2026-08-02 (job Taylor_20260802_054825,
    # in-period-constant test over 2014-2021: PE/Price constant in 93.1% of report periods vs PE/Close 11.0%;
    # hand-verified VNM 2015-06-30 / FPT). Multiplying by Price/Close INJECTS look-ahead (the factor depends
    # on bonus/dividend events AFTER day t) and measurably degrades the book: A/B on custom30V cost
    # −1.70pp CAGR / −0.19 Calmar. A wrong `_pe_adj_factor` multiply lived here 2026-06-24 → 2026-08-02;
    # see kb/incidents/2026-08/2026-08-02-pe-price-close-adjustment-saga.md and
    # kb/data_registry/fundamentals/valuation_pe_pb_pcf_ps.md "Bẫy (4)".
    out["earn_yield"] = np.where(out["PE"] > 0, (1.0 / out["PE"]).round(4), np.nan)
    # SALES yield = 1/PS, current-price PS = mktcap/TTM-revenue. Value-IC validated 2026-06-19: PS is the
    # DOMINANT value lens for CONSUMER/RETAIL (IC +0.135) and strong broadly (+0.072, 99% cov) -> v3 lens.
    # ⚠️ mktcap MUST use `Price` (unadjusted, point-in-time), NOT `Close` (retro-adjusted). Same saga as the
    # PE note above but the OPPOSITE direction: PE was already Price-based (so rescaling it was wrong), while
    # this lens self-computes mktcap and so must pick the PIT basis itself. `OShares` is the PIT share count
    # of its own quarter, so pairing it with an adjusted price mixes two bases. Proven 2026-08-02 (job
    # Taylor_20260802_081308, exp_ps_basis/measure_ps_basis.py, n=7,377 rows 2014-2016 vs the stored
    # ticker_financial.PS): Price*OShares/Rev_ttm reproduces stored PS in 98.9% of rows (median rel-err
    # 0.0000); Close*OShares/Rev_ttm only 11.8% (median rel-err 0.5261). A `Close` basis lived here until
    # 2026-08-02: live impact 0 (Price==Close 859/859 on the latest snapshot, adj-factor is 1 on the newest
    # date), but any backward-looking recompute was distorted — median sales_yield off 47.5-56.7%, Spearman
    # 0.889-0.909, 10-15 of the 30 cheapest-on-PS names swapped (2014/2015/2016 cuts).
    # See kb/incidents/2026-08/2026-08-02-pe-price-close-adjustment-saga.md (Phần 2) and
    # kb/data_registry/fundamentals/valuation_pe_pb_pcf_ps.md.
    _ttm_rev = out[[f"Revenue_P{i}" for i in range(4)]].sum(axis=1, min_count=1)
    out["ps"] = np.where((_ttm_rev > 0) & out["OShares"].notna() & out["Price"].notna(),
                         (out["Price"] * out["OShares"] / _ttm_rev), np.nan)
    out["sales_yield"] = np.where(out["ps"] > 0, (1.0 / out["ps"]).round(4), np.nan)
    # DIVIDEND yield = Dividend_Min3Y (VND/sh, MINIMUM cash dividend over 3Y, event-based from VCI ex-dates)
    # / unadjusted Price. Validated 2026-07-14 (job Taylor_20260714_033021, dividend_upgrade_test.py): the
    # NEW event-based Dividend_Min3Y lifts usable-signal coverage from 26% (old sparse DY>0) to ~98% and is
    # a genuinely ORTHOGONAL value lens — xsec rank-corr vs 1/PE only 0.18, residual IC +0.031 IS/+0.030 OOS
    # (t2.4/1.7) vs profit_3M, and (unlike the old DY it replaces, which SIGN-FLIPPED IS -0.061/OOS +0.029)
    # it is SIGN-STABLE positive both segments (+0.033 IS / +0.055 OOS). Non-payer -> Dividend_Min3Y=0 ->
    # div_yield=0 (valid lowest-yield rank, NOT NaN); truly-missing -> NaN (coverage-aware abstain). Weighted
    # ONLY under VALUE_VERSION=v3_div (weight 0 else) — value axis, does NOT touch the 8L quality rating (1-5).
    out["div_yield"] = np.where((out["Price"] > 0) & out["Dividend_Min3Y"].notna(),
                                (out["Dividend_Min3Y"] / out["Price"]).round(4), np.nan)
    # EVEB yield = 1/(EV/EBITDA) — value lens PRE-depreciation. For capital/D&A-heavy names heavy
    # depreciation depresses reported earnings so 1/PE understates cheapness; EBITDA (pre-D&A) is cleaner.
    # Computed for ALL names but weighted ONLY for D&A_HEAVY/POWER under VALUE_VERSION=v3_da (weight 0 else).
    out["eveb_yield"] = np.where(out["EVEB"] > 0, (1.0 / out["EVEB"]).round(4), np.nan)
    _ttm_cf  = out[["CF_OA_P0", "CF_OA_P1", "CF_OA_P2", "CF_OA_P3"]].sum(axis=1, min_count=1)  # TTM CFO/assets
    _norm_cf = out.get("CF_OA_5Y", pd.Series(np.nan, index=out.index)) / 5.0                   # 5Y-sum -> annual norm
    # cf_peak = trailing cashflow >= 1.5x its own 5Y norm => current high yield may be peak-cycle, not durable cheap
    out["cf_peak"] = (_ttm_cf > 0) & (_norm_cf > 0) & (_ttm_cf >= 1.5 * _norm_cf)
    # cycle-normalized cashflow yield = 1/PCF rescaled by (norm / TTM) cashflow ratio — counters the cyclical
    # distortion of trailing CFO. Calibrated 2026-06-16: 3Y-norm > 5Y-norm (IC +0.076 vs +0.072, perfect
    # 13/13-yr consistency, + rescues coverage for newer names with <5Y history). Used as CONFIRM axis below.
    _norm_cf3 = out.get("CF_OA_3Y", pd.Series(np.nan, index=out.index)) / 3.0
    out["cfo_normy"] = np.where((out["PCF"] > 0) & (_ttm_cf > 0) & (_norm_cf3 > 0),
                                ((1.0/out["PCF"]) * np.clip(_norm_cf3/_ttm_cf, 0.3, 3.0)).round(4), np.nan)
    # PROVEN long cashflow record (CF_OA_5Y>0) = tenure/credibility. Backtested 2026-06-16: forward +2.80%
    # vs +1.19% (no valid 5Y) AND lower crash freq (10.6% vs 15.8% P(fwd<-20%)). So we ADD points for it
    # (user: reward long-tenured stability), not exclude names lacking 5Y history.
    out["proven5y"] = (out.get("CF_OA_5Y", pd.Series(np.nan, index=out.index)) > 0)

    cols = ["ticker","route","rating","core_score","stab","moat","note","redflag",
            "ROIC3Y","ROIC_Min3Y","ROE_Min3Y","ROE_Trailing","ROE3Y","ROIC_Trailing","neg_q","ROE_Min5Y","ROIC_Min5Y","STLTDebt_Eq_P0","Debt_Eq_P0","cfo_np","FSCORE","GPM_P0",
            "PB","pb_z","PE","earn_yield","cfo_yield","cfo_normy","sales_yield","eveb_yield","div_yield","Dividend_Min3Y","cf_peak","proven5y","CF_OA_3Y","ROE5Y","drop_pct","liq_bn","ICB_Code"]
    out = out[cols].sort_values(["route","rating","core_score"], ascending=[True,True,False])
    os.makedirs(os.path.join(WORKDIR,"data"), exist_ok=True)
    path = os.path.join(WORKDIR,"data","rating_8l.csv")
    try:
        out.to_csv(path, index=False)
    except PermissionError:
        path = os.path.join(WORKDIR,"data","rating_8l_NEW.csv")
        out.to_csv(path, index=False)
        print(f"[!] data/rating_8l.csv is locked (open in Excel?) -> wrote {os.path.basename(path)} instead")

    # ---- summary ----
    print(f"rated {len(out)} tickers -> data/rating_8l.csv")
    print("\ndistribution by route x rating:")
    print(pd.crosstab(out["route"], out["rating"]).to_string())
    known = ["VNM","FPT","MWG","HPG","QTP","MBB","VCB","ACB","VCS","DGC","REE","PVT","GAS","PNJ","DHC","BMP","NT2","DRI","PHR","SAB","VHC","GVR"]
    sub = out[out["ticker"].isin(known)].copy()
    sub["k"] = pd.Categorical(sub["ticker"], categories=known, ordered=True)
    sub = sub.sort_values("k")
    print("\nknown names (review):")
    print(sub[["ticker","route","rating","core_score","moat","ROIC3Y","ROE_Trailing","ROE_Min3Y","STLTDebt_Eq_P0","cfo_np","FSCORE","note","redflag"]].to_string(index=False))

    # ---- TOP 30 INVESTABLE (rating<=3), ranked by rating then a route-aware quality score ----
    LIQ_MIN = 3.0   # bn VND/day — needs to be actually tradable to count as "investable"
    FIN = {"BANK","INSURANCE","SECURITIES"}
    def qual(r):
        if r["route"] in FIN:   # financials: scorecard N/A -> quality = ROE (trailing, fallback 3Y)
            roe = r["ROE_Trailing"] if pd.notna(r["ROE_Trailing"]) else r["ROE3Y"]
            return min(12.0, (roe if pd.notna(roe) else 0)*60)   # ROE 0.20 -> 12 (≈ top core_score)
        return r["core_score"]
    inv = out[(out["rating"]<=3) & (out["liq_bn"]>=LIQ_MIN)].copy()
    inv["qual"] = inv.apply(qual, axis=1)
    # STABILITY is prioritized (user): quality is discounted by how stable/through-cycle it is, so a
    # cyclical-peak high-ROE broker (VIX/CTS) ranks BELOW a stable compounder of similar headline quality.
    inv["qual_adj"] = (inv["qual"] * inv["stab"]).round(1)
    inv["rank_score"] = (3 - inv["rating"])*100 + inv["qual_adj"]   # rating dominates; stability-adj quality breaks ties
    top = inv.sort_values(["rank_score","liq_bn"], ascending=False).head(30).reset_index(drop=True)
    top.index = top.index + 1
    top.to_csv(os.path.join(WORKDIR,"data","rating_8l_top30.csv"))
    # valuation state per name (axis 2): PB vs its OWN 5Y history (pb_z) + drawdown. For quality names
    # "cheap" = pb_z<0 (below own normal), DISLOCATED = pb_z<=-1 (the golden-cell buy zone, ~+59%/96% 12M).
    def val_state(r):
        z, roemin3 = r["pb_z"], r.get("ROE_Min3Y", np.nan)
        if pd.isna(z): return "n/a"
        # GUARD: a CHRONIC capital-destroyer has unreliable book/earnings -> low pb_z is an artifact, not
        # cheapness (HAG). Use ROE_Min3Y (not 5Y) — backtested 2026-06-16: a name whose negative year was
        # OLD but the last 3Y are clean (ROE_Min3Y>=0) forward-perform at universe level (+2.28%≈+2.26%),
        # i.e. one-off COVID-style scars (HVN/airlines 2020-21) are NOT destroyers. Only ROE_Min3Y<0
        # (still losing in the recent 3Y) is the genuine chronic trap. (user 2026-06-16)
        if z <= -0.3 and pd.notna(roemin3) and roemin3 < 0: return "0_PBz-TRAP(capital-destroyer)"
        if z <= -1.0: return "1_DISLOCATED"        # cheap vs own history = buy zone (book trustworthy)
        if z <= -0.3: return "2_below-avg"
        if z <=  0.6: return "3_fair"
        return "4_rich"
    out["val"] = out.apply(val_state, axis=1)
    top = top.merge(out[["ticker","val"]], on="ticker", how="left")
    print(f"\n=== TOP 30 INVESTABLE (rating<=3, liq>={LIQ_MIN}bn) — ranked by rating x STABILITY-adj quality ===")
    show = top[["ticker","route","rating","qual_adj","moat","ROE_Trailing","PB","pb_z","drop_pct","val"]].copy()
    print(show.to_string())

    # ---- BUY-NOW: quality (rating<=3) x cheap-vs-own-history (pb_z<=-0.3) x BOOK TRUSTWORTHY x liquid ----
    cheap = out[(out["rating"]<=3) & (out["liq_bn"]>=LIQ_MIN) & (out["pb_z"]<=-0.3)].copy()
    trap = cheap[cheap["ROE_Min3Y"]<0]                       # CHRONIC destroyer (recent-3Y loss) -> pb_z artifact
    buy  = cheap[~(cheap["ROE_Min3Y"]<0)].copy()             # book trustworthy (no loss in recent 3Y; one-off scars OK)
    # sort: rating, then cheap-vs-own-history (pb_z), then high EARNINGS-yield (stable secondary axis).
    # earn_yield (1/PE) replaced 1/PCF (2026-06-16): more populated/stable, orthogonal to pb_z.
    # cf_peak shown as a FLAG only — NOT a demotion key (tested: peak-cashflow not return-negative at 1-3mo).
    buy = buy.sort_values(["rating","pb_z","earn_yield"],
                          ascending=[True,True,False]).reset_index(drop=True); buy.index = buy.index+1
    buy.to_csv(os.path.join(WORKDIR,"data","rating_8l_buynow.csv"))
    print(f"\n=== BUY-NOW (rating<=3 + pb_z<=-0.3 + ROE_Min5Y>=0 book-trustworthy + liq>={LIQ_MIN}bn) — {len(buy)} names ===")
    if len(buy):
        print(buy[["ticker","route","rating","moat","stab","PB","pb_z","earn_yield","cfo_yield","cf_peak","drop_pct","ROE_Trailing","ROE_Min5Y","liq_bn","val"]].to_string())
    else:
        print("none — quality names not dislocated right now (market rich). Wait for the pitch.")
    if len(trap):
        print(f"\n  [EXCLUDED as PB_z-traps — chronic capital-destroyers (ROE_Min3Y<0), distorted book/PB]: "
              + ", ".join(f"{t.ticker}(z{t.pb_z:.1f},ROEmin3 {t.ROE_Min3Y:.0%})" for t in trap.itertuples()))

    # ====== CANONICAL 2-AXIS SCREENER — the DEFAULT actionable list (user 2026-06-14) ======
    # A quality-only list (top-30 by rating) surfaces uninvestable names (e.g. MCH/VTP at top-0.2% PB) and
    # is low-value as a buy list. The default must be BOTH axes: quality (rating<=3, MOAT-AUDITED) × value
    # (pb_z vs own history) × liquidity, split into actionability zones so the reader sees what to BUY now
    # vs what is great-but-too-expensive (WATCH-RICH) vs a statistical pb_z trap.
    scr = out[(out["rating"] <= 3) & (out["liq_bn"] >= LIQ_MIN)].copy()
    scr["moat5f"] = scr["ticker"].map(lambda t: MOAT_TIER.get(t, "—"))   # 5F-audited tier ("—" = chưa audit)

    # ====== COMPOSITE VALUE SCORE (research 2026-06-16) — valuation is now TWO orthogonal axes ======
    # axis A (relative) : pb_z, cheap-vs-own-5Y-history (timing/dislocation; conditional golden-cell).
    # axis B (absolute) : stable earnings yield 1/PE percentile within the investable set (cheap in
    #                     absolute terms — catches names pb_z misses, e.g. fair-vs-own-history but
    #                     outright cheap). 1/PE chosen over 1/PCF (94-100% pop, persistence 0.96).
    # confirm           : cycle-normalized 5Y cashflow yield (cfo_normy) — boosts when the cheapness is
    #                     through-cycle-cashflow-backed, penalizes when cashflow contradicts a low PE
    #                     (earnings-trap risk). Used as confirm only (56% coverage too low for a main axis).
    # absolute cheapness = earnings-yield percentile, SECTOR-NEUTRAL (rank WITHIN route). Banks/cyclicals
    # have structurally low PE -> a market-wide rank falsely flags the whole sector "cheap"; rank within
    # route = "cheap for its TYPE". Routes with <5 names fall back to the global rank. (IC was measured
    # pooled; sector-neutral is the correct SCREENER design — value vs peers, not a low-PE-sector tilt.)
    def _ey_rank(g):
        return g.rank(pct=True) if g.notna().sum() >= 5 else pd.Series(np.nan, index=g.index)
    scr["value_yield_pct"] = scr.groupby("route")["earn_yield"].transform(_ey_rank)
    scr["value_yield_pct"] = scr["value_yield_pct"].fillna(scr["earn_yield"].rank(pct=True))
    _rel = (0.5 - scr["pb_z"] / 2.0).clip(0, 1)                            # relative cheapness (pb_z=-1→1, 0→.5, +1→0)
    _cfo_pct = scr["cfo_normy"].rank(pct=True)                             # NaN where no cashflow data
    scr["cfo_confirm"] = (_cfo_pct >= 0.5).fillna(False)                   # cashflow-backed cheapness
    _adj = np.where(_cfo_pct.notna() & (_cfo_pct >= 0.5), 0.05,
            np.where(_cfo_pct.notna() & (_cfo_pct < 0.2), -0.08, 0.0))     # confirm / contradict / neutral
    # weight calibrated 2026-06-16: linear-IC rises monotonically with the ABS weight (pb_z linear-dead);
    # use 0.65 ABS — abs-dominant per data, but RETAIN pb_z (0.35) for its NON-linear value the IC can't see
    # (golden-cell pb_z<=-1 dislocation +59%/96% 12M, timing, and the capital-destroyer TRAP guard below).
    W_ABS = 0.65
    # TRACK-RECORD bonus (asymmetric: GOOD 5Y floor -> +points; missing/weak -> no bonus, NOT excluded).
    # Backtested 2026-06-16 — SELECTIVE, not a blanket "count of floors": ROE floors help BOTH return &
    # downside (ROE_Min5Y>0.10: +0.56pp fwd, -3.1pp crash), but ROIC floors HURT return (priced-in premium)
    # and the highest-track-record names (count 4-5) underperform on return (overpriced) -> reward only the
    # validated ROE floor + proven 5Y cashflow, kept SMALL so the value axis still leads (avoid the
    # quality-only "MCH/VTP at top-0.2% PB" trap).
    _track_bonus = (np.where(scr["proven5y"].fillna(False), 0.03, 0.0)                       # proven 5Y cash (P3)
                    + np.where(scr["ROE_Min5Y"].fillna(-9) > 0.10, 0.03, 0.0))               # strong 5Y ROE floor
    scr["value_score_v2"] = ((1 - W_ABS) * _rel + W_ABS * scr["value_yield_pct"].fillna(0.5)
                          + _adj + _track_bonus).clip(0, 1).round(3)

    # ====== COMPOSITE VALUE v3 (validated 2026-06-19, behind VALUE_VERSION flag; default v2) ======
    # Sector-aware, COVERAGE-AWARE composite of 3 IC-validated cross-sectional lenses (route-neutral pct):
    #   ey = 1/PE (workhorse +0.094 broad, robust every yr) · cfy = 1/PCF (orthogonal diversifier, resid
    #   +0.085 vs pb_z t5.1; DOMINANT in CYCLICAL +0.141 / MOAT +0.124) · ps = 1/PS (DOMINANT consumer +0.135).
    # Coverage-aware: value = Σ(wᵢ·pctᵢ over PRESENT lenses)/Σ(wᵢ present) — NO fillna(0.5) bias (a loss-maker
    # with PE<=0 gets NO ey reward, not a neutral 0.5). pb_z is LINEAR-DEAD (golden-cell flag only) + TRAP guard.
    # Negatives: PE/PCF/PS<=0 -> that lens NaN (no reward). PB<0 -> whole score 0. Weights = robust PLATEAU
    # (IC flat +0.089-0.091 across the grid). Applied ONLY to COMPOUNDER/CYCLICAL/RETAIL; financials/RE/POWER
    # KEEP v2 (preserves BANK's real pb_z +0.136 signal; RE value-dead per matrix). New RETAIL value-route =
    # consumer ICB (35xx-37xx food/bev/household, 53xx retail) split out of COMPOUNDER for ps-led weights.
    # VALUE_VERSION gate — read EARLY because _val_route()/weights below branch on it. "v3_da" is now the
    # DEFAULT (promoted 2026-07-04, user-approved, job Taylor_20260704_111020): it adds the D&A_HEAVY
    # value-route + EVEB co-primary lens (1/EVEB, pre-D&A) and moves POWER onto the composite too (dropping
    # its v2 pb_z-linear term, which has NEGATIVE value-IC for these capital-heavy names — verify jobs
    # Taylor_20260704_072114 golden-tier IC +0.01 OOS-robust, pb_z NEGATIVE-IC there; membership NAME-LEVEL
    # DA/Rev>=5% job Taylor_20260704_100727). Promotion self-check (job Taylor_20260704_111020): 8L rating
    # (1-5) BYTE-IDENTICAL v3 vs v3_da (0/108 differ) -> value-axis ONLY; exactly 19 in-scope names
    # re-weighted (15 D&A_HEAVY + 4 POWER); all production selectors (custom30V/BAL/LAG) read gate_rating<=3
    # off fa_ratings_8l.rating, NOT value_score/zone -> ZERO NAV impact. Old "v3" (pre-promotion, byte-
    # identical to v2 on the D&A_HEAVY/POWER routes) and "v3_da" are retained for rollback: set
    # VALUE_VERSION=v3 or v3_da.
    # v3_div is now the DEFAULT (promoted 2026-07-14, user-approved, job Taylor_20260714_040245). It is a
    # SUPERSET of v3_da: same routes/EVEB + golden floor, PLUS a modest dividend-yield lens (div_yield,
    # Dividend_Min3Y event-based). Chosen because the event-based Dividend_Min3Y (coverage 98.2% vs the old
    # sparse DY 27%) turns a sign-UNSTABLE signal (old DY IC -0.061 IS / +0.029 OOS, which is why DY was
    # rejected) into a sign-STABLE positive value lens (+0.033 IS / +0.055 OOS vs profit_3M), orthogonal to
    # 1/PE (xsec corr 0.18, residual IC +0.031 IS / +0.030 OOS). Promotion self-check (job
    # Taylor_20260714_040245): 8L rating (1-5) BYTE-IDENTICAL v3_da vs v3_div (0/107 differ) -> value-axis
    # ONLY, ZERO NAV impact (same reasoning as the v3_da promotion above). Rollback: VALUE_VERSION=v3_da.
    # div lens weight ~0.15 was chosen from a
    # walk-forward weight sweep (dividend_upgrade_test.py): adding div at 0.10-0.25 is a PARETO improvement
    # of the ey+div composite IC (IS +0.0096->+0.016, OOS +0.1057->+0.110 — BOTH up, no OOS dilution below
    # ~0.35). Coverage-aware, so a non-payer just gets the lowest div-rank and ey/cfy/ps carry.
    # Deliberately a value-LENS, NOT a golden-floor gate: the gate test (dividend_upgrade_test.py) is
    # NEGATIVE — golden & non-payer match golden & payer on mean fwd-3M (payer only mildly better win-rate
    # + tail p10), so requiring a 3Y dividend track-record does NOT add to ROE_Min3Y>=0 & CF_OA_3Y>0. The
    # signal's value is as a persistent (99% m/m) orthogonal (corr 0.18 vs 1/PE) cheapness lens, and its
    # edge over the OLD DY it replaces is SIGN-STABILITY: old DY IC sign-flipped (IS -0.061 / OOS +0.029,
    # why it was rejected), Dividend_Min3Y is +0.033 IS / +0.055 OOS. NB the event-based vs old financial-
    # estimate _fin level diff is ~0 (median 0%); the gain is the dense min-3Y form + point-in-time ex-dates.
    VALUE_VERSION = os.environ.get("VALUE_VERSION", "v3_div").lower()
    _DA = (VALUE_VERSION in ("v3_da", "v3_div"))   # v3_div inherits the D&A_HEAVY/POWER + EVEB machinery
    _DIV = (VALUE_VERSION == "v3_div")
    def _route_pct_raw(col):
        rr = scr.groupby("route")[col].transform(
            lambda g: g.rank(pct=True) if g.notna().sum() >= 5 else pd.Series(np.nan, index=g.index))
        gg = scr[col].rank(pct=True)                       # global fallback for tiny routes
        m = rr.isna() & scr[col].notna(); rr = rr.copy(); rr[m] = gg[m]
        return rr                                          # NaN exactly where the lens value is missing
    scr["ey_pct"]  = _route_pct_raw("earn_yield")
    # cfy lens (2026-06-20, noise audit): cfo_normy (TTM-3Y normalized) is steadier than raw 1/PCF
    # (q-to-q rank persistence 0.44 vs 0.32) AND PCF is TTM-based (single-Q sign flips 43%->lens flips
    # only ~20%; coverage-aware means a neg-CFO name just abstains, ey+ps carry — NO downgrade cliff).
    # BUT per-route IC: cfo_normy HELPS compounders yet HURTS CYCLICAL (+0.141 raw vs +0.066 normy —
    # cycle-norm clips the cash surge that IS the cyclical signal) -> use normy for COMPOUNDER/RETAIL,
    # KEEP raw 1/PCF for CYCLICAL. Non-cyclical: pure cfo_normy (NaN where missing -> coverage-aware
    # uses ey+ps, NO raw fallback per user choice 2026-06-20 = swap, not blend).
    scr["cfy_input"] = np.where(scr["route"] == "CYCLICAL", scr["cfo_yield"], scr["cfo_normy"])
    scr["cfy_pct"] = _route_pct_raw("cfy_input")
    scr["ps_pct"]  = _route_pct_raw("sales_yield")
    scr["eveb_pct"] = _route_pct_raw("eveb_yield")   # only weighted for D&A_HEAVY/POWER under v3_da (else w=0)
    scr["dy_pct"]   = _route_pct_raw("div_yield")    # only weighted under v3_div (else column dropped, w=0)
    scr["golden_cell"] = (scr["pb_z"] <= -1).astype(float)
    def _is_consumer(c): return pd.notna(c) and ((3500 <= c < 3800) or (5300 <= c < 5400))
    # CYCLICAL ps=0 (audit 2026-06-20: PS in cyclical IC +0.053 t1.1 NOT sig, redundant ⟂ey,cfy (t0.2),
    # lumpy 2023 −0.19 -> dropped; cyclical is cfy-led anyway +0.141). PS KEPT for COMPOUNDER/RETAIL where
    # it's robust 12/12yr & additive (resid +0.057/+0.105). financials keep v2 (never use PS).
    # weight tuples are (ey, cfy, ps, eveb). eveb col is 0 for the base routes so v3/v2 stay byte-identical.
    VR_W = {"COMPOUNDER": (.45,.30,.25,.00), "CYCLICAL": (.40,.60,.00,.00), "RETAIL": (.35,.20,.45,.00)}
    if _DA:  # EVEB co-primary WITH 1/PE (both .35) + cfy .30, ps 0 — value axis for capital/D&A-heavy names.
        VR_W["D&A_HEAVY"] = (.35,.30,.00,.35)   # ports/tankers/BOT/telecom/etc (name-level DA_HEAVY_SET)
        VR_W["POWER"]     = (.35,.30,.00,.35)   # power producers — where the pb_z-linear fix matters most
    def _val_route(r):
        if _DA and r["ticker"] in DA_HEAVY_SET: return "D&A_HEAVY"      # v3_da only; value axis, not rating
        if r["route"] == "COMPOUNDER" and _is_consumer(r["ICB_Code"]): return "RETAIL"
        return r["route"]
    scr["val_route"] = scr.apply(_val_route, axis=1)
    _lens_cols = ["ey_pct","cfy_pct","ps_pct","eveb_pct"]
    if _DIV:
        # append dividend lens as a 5th column with a modest per-route weight. CYCLICAL keeps div=0 (cyclical
        # cash/dividends are lumpiest and cfy already leads there); yield-relevant routes get 0.15. Coverage-
        # aware add: effective ~0.15/(Σpresent) ≈ 13%, matching the Pareto-improving sweep band.
        _DIV_W = {"COMPOUNDER": .15, "CYCLICAL": .00, "RETAIL": .15, "D&A_HEAVY": .15, "POWER": .15}
        VR_W = {rt: w + (_DIV_W.get(rt, .00),) for rt, w in VR_W.items()}
        _lens_cols = _lens_cols + ["dy_pct"]
    P = scr[_lens_cols].to_numpy()                                    # N x 4 (or N x 5 under v3_div)
    _defW = VR_W["COMPOUNDER"]
    Wm = np.array([VR_W.get(vr, _defW) for vr in scr["val_route"]])   # matches P width
    present = ~np.isnan(P)
    num = np.nansum(np.where(present, P*Wm, 0.0), axis=1)
    den = np.nansum(np.where(present, Wm, 0.0), axis=1)
    comp = np.where(den > 0, num/den, np.nan)
    # PEAK-EARNINGS GUARD (validated 2026-06-20): the dominant BUY-NOW failure mode is no-moat cyclical whose
    # yield looks cheap only because earnings are at a CYCLICAL PEAK (VVS/BFC-type). Among cheap names, those
    # with ROE_Trailing >> ROE5Y (peak) crash 14.9% vs 6.4% (T2). GENTLE demotion only (robust: T3 gap is
    # lumpy/positive in bulls, so an aggressive penalty would overfit crash-years). peak_earn>1.5 -> penalty
    # ramping to max 0.20 at ~3.5x. Also surfaced as a column so the analyst SEES cyclical-peak risk.
    _peak_earn = (scr["ROE_Trailing"] / scr["ROE5Y"].replace(0, np.nan)).clip(0, 6)
    scr["peak_earn"] = _peak_earn.round(2)
    _peak_pen = np.where(_peak_earn.notna(), np.clip((_peak_earn.values - 1.5) / 2.0, 0, 1) * 0.20, 0.0)
    comp = comp - _peak_pen
    comp = comp + 0.10*scr["golden_cell"].fillna(0).to_numpy() + _track_bonus    # golden bonus (within-zone ordering) + track
    comp = np.where(scr["PB"].to_numpy() < 0, 0.0, comp)                          # PB<0 -> 0
    scr["value_score_v3"] = pd.Series(np.clip(comp, 0, 1), index=scr.index).round(3)
    # gentle NEUTRAL-ONLY deposit tilt (validated 2026-06-19: per-stock deposit hurdle adds a clean +1.2pp
    # ONLY in NEUTRAL; near-inactive/perverse in bear/crisis, off in bull). Soft ±0.03, non-financials only.
    try:
        # Big-4+CCTG effective rate wired 2026-10-01 (job Taylor_20261001_054110, user-approved) --
        # rollback knob DEPOSIT_RATE_CCTG_OVERLAY=0 reverts to Big-4-only. See
        # mike/kb/data_registry/macro/cctg_rate_vn.md for the diff table that justified this.
        # consumer_deposit_rate_detail() (round-2 fix R2) also gives the DRIVER -- printed below so
        # a CCTG-unavailable/stale fallback is visible here too, not just silently Big-4 (§29).
        from deposit_rate_vn import consumer_deposit_rate_detail
        _dep_detail = consumer_deposit_rate_detail()
        _dep = _dep_detail["rate_pct"]
        _st, _dt5g_stale = dt5g_state_today()   # state cũ VẪN dùng (hành vi không đổi), chỉ thêm cờ
        if int(_st) == 3 and os.environ.get("DEPOSIT_TILT", "1") == "1":          # NEUTRAL only
            _spread = scr["earn_yield"] * 100 - _dep                              # 1/PE(%) - deposit(%)
            _tilt = np.where(scr["val_route"].isin(["COMPOUNDER","CYCLICAL","RETAIL"]) & _spread.notna(),
                             np.where(_spread >= 3, 0.03, np.where(_spread < 0, -0.03, 0.0)), 0.0)
            scr["value_score_v3"] = (scr["value_score_v3"] + _tilt).clip(0, 1).round(3)
            print(f"  [deposit tilt] NEUTRAL state -> applied gentle ±0.03 hurdle "
                  f"(deposit={_dep:.1f}%, driver={_dep_detail['rate_source']}, hurdle 3pp)")
    except Exception as e:
        print(f"  [deposit tilt] skipped ({e})")
    # only the validated routes adopt v3; the rest keep v2 unchanged. v3_da additionally moves D&A_HEAVY+POWER
    # onto the composite (VALUE_VERSION read early above; go-live v3 2026-06-19, set v2 to fall back).
    _v3routes_list = ["COMPOUNDER","CYCLICAL","RETAIL"] + (["D&A_HEAVY","POWER"] if _DA else [])
    _v3routes = scr["val_route"].isin(_v3routes_list)
    if VALUE_VERSION in ("v3","v3_da","v3_div"):
        scr["value_score"] = scr["value_score_v2"].where(~_v3routes, scr["value_score_v3"]).round(3)
        print(f"  [VALUE_VERSION={VALUE_VERSION}] composite on {_v3routes.sum()} {'/'.join(_v3routes_list)} names; "
              f"{(~_v3routes).sum()} others keep v2")
    else:
        scr["value_score"] = scr["value_score_v2"]

    # FRIENDLY zoning (2026-06-16): PERCENTILE bands on value_score, NOT a fitted hard cutoff — the user's
    # point that a hard threshold is brittle/overfit-prone. value_pct self-calibrates each run (top 30% =
    # BUY, next 40% = ACC, bottom 30% = WATCH) so it's robust to overall market richness and there's no
    # magic number to overfit. WALK-FORWARD validated: BUY-WATCH fwd-3M spread +1.45pp IS / +5.15pp OOS
    # (vs hard-cutoff +1.01/+4.07). value_score decile is cleanly monotone (+4.3% cheapest → -1.9% richest),
    # and value_score is shown so borderline names near a band edge are visible (soft, not brittle).
    P_BUY, P_ACC = 0.70, 0.30
    scr["value_pct"] = scr["value_score"].rank(pct=True).round(3)
    def _zone(r):
        # TRAP: a CHRONIC destroyer (ROE_Min3Y<0 = lost money in the recent 3Y) that would otherwise be
        # actionable. 3Y not 5Y so recovered one-off COVID scars are NOT trapped (P2, backtested).
        if pd.notna(r.get("ROE_Min3Y", np.nan)) and r["ROE_Min3Y"] < 0 and r["value_pct"] >= P_ACC:
            return "4_TRAP"
        if r["value_pct"] >= P_BUY: return "1_BUY-NOW"
        if r["value_pct"] >= P_ACC: return "2_ACCUMULATE"
        return "3_WATCH-RICH"
    scr["zone"] = scr.apply(_zone, axis=1)
    # GOLDEN-CELL FLOOR (v3, validated 2026-06-19): a book-trustworthy dislocation (pb_z<=-1, ROE_Min3Y>=0)
    # earns +2.6%/+5.0% fwd-2M/3M (54% win) and SURVIVES weak cashflow (golden&cfy-low still +1.9%/+4.2%),
    # robust 8/12yr. The pooled IC can't see it (golden ~5% of names) so it's free on IC but strong on event
    # return -> floor it to BUY-NOW (restores the v2 'DISLOCATED' rule the cross-sectional composite buried).
    # NB v3_div MUST be included here (it is a SUPERSET of v3_da) — omitting it silently disabled the golden
    # floor under v3_div (dropped BUY-NOW 46->32, 14 dislocations lost the floor); same bug class as the
    # line-~755 value_score omission fixed in job Taylor_20260714_033021, caught here when v3_div was promoted
    # to default (job Taylor_20260714_040245).
    if VALUE_VERSION in ("v3","v3_da","v3_div"):
        # golden floor gate (2026-06-20, CTF catch): pb_z<=-1 + book-OK is NOT enough — a name cheap-on-book
        # but BURNING CASH through-cycle (CF_OA_3Y<0, e.g. CTF: CFO_3Y −0.83T, IntCov 1.1, op-margin ~0,
        # ROE 0.9% razor-thin) is a value-trap, not a quality dislocation. REQUIRE CF_OA_3Y>0 (genuinely
        # cash-generative) so the floor only rescues real quality temporarily out of favor.
        _fexcl = {t for t,(s,_,_) in FORENSIC.items() if s == "exclude"}
        _book_ok = ~(scr["ROE_Min3Y"] < 0) & (scr["CF_OA_3Y"] > 0) & ~scr["ticker"].isin(_fexcl)
        _gfloor = (scr["golden_cell"] == 1) & _book_ok & (scr["zone"] != "1_BUY-NOW")
        scr.loc[_gfloor, "zone"] = "1_BUY-NOW"
        # golden but cash-burning (CF_OA_3Y<=0) -> NOT floored; let it sit at its (low) composite zone
        _gskip = (scr["golden_cell"] == 1) & ~_book_ok & (scr["ROE_Min3Y"] >= 0)
        if _gfloor.sum(): print(f"  [golden floor] {_gfloor.sum()} cash-generative dislocations floored to BUY-NOW: {list(scr.loc[_gfloor,'ticker'])}")
        if _gskip.sum(): print(f"  [golden floor SKIP] {_gskip.sum()} pb_z<=-1 but CFO_3Y<=0 (cash-burn) NOT floored: {list(scr.loc[_gskip,'ticker'])}")
    # FORENSIC OVERRIDE (always, any value version): human-flagged 'exclude' (related-party/manipulation)
    # forced out of BUY/ACC -> 4_TRAP. The persistence layer so a once-found forensic case stays remembered.
    _fmask = scr["ticker"].isin({t for t,(s,_,_) in FORENSIC.items() if s == "exclude"})
    if _fmask.sum():
        scr.loc[_fmask, "zone"] = "4_TRAP"
        print(f"  [forensic exclude] {int(_fmask.sum())} forced to 4_TRAP (human forensic flag): {list(scr.loc[_fmask,'ticker'])}")
    scr["forensic"] = scr["ticker"].map(lambda t: FORENSIC[t][1] if t in FORENSIC else "")

    # OLD pb_z-only zone for transparency (what the composite changed)
    def _zone_old(r):
        v = str(r["val"])
        if v.startswith("0_"): return "4_TRAP"
        if v.startswith(("1_", "2_")): return "1_BUY-NOW"
        if v.startswith("3_"): return "2_ACCUMULATE"
        return "3_WATCH-RICH"
    scr["zone_old"] = scr.apply(_zone_old, axis=1)

    # v2-zone (paper-diff target for VALUE_VERSION=v3): zone the SAME way but off value_score_v2
    _vpct_v2 = scr["value_score_v2"].rank(pct=True)
    def _zone_v2(r, vp):
        if pd.notna(r.get("ROE_Min3Y", np.nan)) and r["ROE_Min3Y"] < 0 and vp >= P_ACC: return "4_TRAP"
        return "1_BUY-NOW" if vp >= P_BUY else "2_ACCUMULATE" if vp >= P_ACC else "3_WATCH-RICH"
    scr["zone_v2"] = [_zone_v2(r, vp) for (_, r), vp in zip(scr.iterrows(), _vpct_v2)]

    # sort within zone by value_score DESC (cheapest-on-composite first), then rating
    scr = scr.sort_values(["zone", "value_score", "rating"],
                          ascending=[True, False, True]).reset_index(drop=True); scr.index = scr.index + 1
    scr[["ticker","route","rating","moat5f","pb_z","value_yield_pct","cfo_normy","cfo_confirm","value_score","value_pct","cf_peak","drop_pct","ROE_Trailing","liq_bn","zone","zone_old",
         "val_route","ey_pct","cfy_pct","ps_pct","eveb_pct","golden_cell","peak_earn","value_score_v2","value_score_v3","zone_v2","forensic"]].to_csv(
        os.path.join(WORKDIR,"data","rating_8l_screener.csv"))
    # PAPER-DIFF v3 vs v2 (the go-live gate): name-by-name zone migrations + safety asserts
    _d = scr[scr["zone"] != scr["zone_v2"]].sort_values(["zone_v2","zone"])
    print(f"\n  [v3-vs-v2 paper-diff] VALUE_VERSION={VALUE_VERSION}: {len(_d)} names changed zone "
          f"(BUY-NOW v3 {(scr.zone=='1_BUY-NOW').sum()} vs v2 {(scr.zone_v2=='1_BUY-NOW').sum()}):")
    for t in _d.itertuples():
        _kept = "" if t.val_route in ("COMPOUNDER","CYCLICAL","RETAIL") else " (kept-v2; reshuffle)"
        print(f"    {t.ticker:5} {t.zone_v2:13}->{t.zone:13} [{t.val_route:10}] "
              f"ey%{(t.ey_pct or 0)*100:3.0f} cfy%{(0 if pd.isna(t.cfy_pct) else t.cfy_pct)*100:3.0f} "
              f"ps%{(0 if pd.isna(t.ps_pct) else t.ps_pct)*100:3.0f} pb_z{t.pb_z:+.1f} "
              f"score {t.value_score_v2:.2f}->{t.value_score:.2f}{_kept}")
    _bad = scr[(scr.zone == "1_BUY-NOW") & ((scr.PB < 0) | (scr.PE <= 0))]
    if len(_bad): print(f"  ⚠️ ASSERT FAIL: {len(_bad)} BUY-NOW with PB<0 or PE<=0: {list(_bad.ticker)}")
    else: print("  ✓ assert: no PB<0 / PE<=0 name surfaces as BUY-NOW")
    # validation: zone migrations driven by the absolute-yield axis
    _moved = scr[scr["zone"] != scr["zone_old"]]
    print(f"\n  [composite value] {len(_moved)} names changed zone vs pb_z-only "
          f"(BUY-NOW {(scr.zone=='1_BUY-NOW').sum()} vs old {(scr.zone_old=='1_BUY-NOW').sum()}):")
    for t in _moved.itertuples():
        print(f"    {t.ticker:5} {t.zone_old:13}->{t.zone:13} (pb_z {t.pb_z:+.2f}, ey_pct {t.value_yield_pct:.0%}, "
              f"vscore {t.value_score:.2f}, cfo_confirm {t.cfo_confirm})")
    print(f"\n=== 2-AXIS SCREENER (DEFAULT) — quality(rating<=3) × COMPOSITE value (relative pb_z + absolute 1/PE + CFO-confirm) × liq>={LIQ_MIN}bn ===")
    for z, lbl in [("1_BUY-NOW","🟢 BUY-NOW  (rẻ trên trục TỔNG HỢP relative+absolute, book-OK)"),
                   ("2_ACCUMULATE","🟡 ACCUMULATE  (định giá hợp lý)"),
                   ("3_WATCH-RICH","🔴 WATCH-RICH  (chất lượng nhưng ĐẮT cả 2 trục — đừng đuổi)")]:
        zz = scr[scr["zone"] == z]
        print(f"\n  {lbl} — {len(zz)} mã:")
        if len(zz):
            print(zz[["ticker","route","rating","moat5f","pb_z","value_yield_pct","cfo_confirm","value_score","cf_peak","drop_pct","liq_bn"]].head(25).to_string())

if __name__ == "__main__":
    main()
