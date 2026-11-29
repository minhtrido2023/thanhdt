"""SIP r4 — pha SAU KHOÁ (bước 6), 29/11/2026. Đọc giá CHỈ sau khoá calc/LOCK_r4_md5.txt (14:35:54 ICT).
1) Giá DNSE (post_lock/dnse_SIP_20261129.json, close_price G1 27/11/2026 14:45).
2) Thanh khoản: CÙNG phương pháp đăng ký trước của r3 (ddr2.liquidity): nửa spread Corwin-Schultz 120 phiên
   + σ_ngày(120)·√(Q/ADV120 trung vị), Y=1; cỡ tham chiếu 5 tỷ + sleeve 10/20/40 tr. Dữ liệu: data/bq_cache/ticker/2025-2026.parquet.
3) Phân phối r4 (lưới đầy đủ, import calc/model_r4.py — KHÔNG sửa) ⇒ tâm/P10/P50/P90 sau quyền, trước/sau CK; nhãn.
4) V_mkt: P/E, P/B trung vị cùng ICB4 (và ICB3) từ ticker_1m.parquet phiên mới nhất × EPS/BVPS SIP (BCTC) — DISPLAY-ONLY.
5) Định giá ngược: hệ số tỷ/ha hoặc r làm tâm sau CK = giá.
6) V6 nội bộ theo định nghĩa skill (V_ngắn = trung vị LNST mẹ TTM/r; V_dài = FCFE TTM/r) — số TTM từ notes/recheck.
Chạy: python3 post_lock/post_lock.py  ⇒ post_lock/post_lock_out.json"""
import glob, itertools, json, math, os, statistics as st, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); DD = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(DD, "calc"))
import model_r4 as R4          # noqa: E402
M = R4.M

dn = json.load(open(os.path.join(HERE, "dnse_SIP_20261129.json")))
g1 = [p for p in dn["close_price"]["prices"] if p["boardId"] == "G1"][0]
PX = g1["closePrice"] * 1000; PX_DATE = g1["time"][:10]
SD = [s for s in dn["secdef"] if s["boardId"] == "G1"][0]

# ---- 2) thanh khoản ----
fs = sorted(glob.glob('/home/trido/thanhdt/WorkingClaude/data/bq_cache/ticker/202[56].parquet'))
df = pd.concat([pd.read_parquet(f, columns=['time', 'ticker', 'Open', 'High', 'Low', 'Close', 'Price', 'Volume'],
                                filters=[('ticker', '==', 'SIP')]) for f in fs]).dropna(subset=['Close']).sort_values('time')
rows = df.to_dict('records')
win = rows[-120:]
val = lambda rs: [r["Price"] * r["Volume"] for r in rs]
adv = {n: st.median(val(rows[-n:])) for n in (250, 120, 60)}
rets = [math.log(win[i]["Close"] / win[i - 1]["Close"]) for i in range(1, len(win))]
sigma = st.pstdev(rets)
kk = 3 - 2 * math.sqrt(2); cs = []
for a, b in zip(win[:-1], win[1:]):
    be = math.log(a["High"] / a["Low"]) ** 2 + math.log(b["High"] / b["Low"]) ** 2
    ga = math.log(max(a["High"], b["High"]) / min(a["Low"], b["Low"])) ** 2
    al = (math.sqrt(2 * be) - math.sqrt(be)) / kk - math.sqrt(ga / kk)
    cs.append(max(2 * (math.exp(al) - 1) / (1 + math.exp(al)), 0.0))
spread = st.mean(cs)
def disc(q, n=120):
    return spread / 2 + sigma * math.sqrt(q / adv[n])
LIQ = dict(window=f"{str(win[0]['time'])[:10]}..{str(win[-1]['time'])[:10]}", last_bq_close=win[-1]["Close"], last_bq_date=str(win[-1]["time"])[:10],
           adv250_ty=adv[250] / 1e9, adv120_ty=adv[120] / 1e9, adv60_ty=adv[60] / 1e9, sigma_d=sigma, cs_spread=spread,
           disc_5ty_adv120=disc(5e9), disc_5ty_adv60=disc(5e9, 60), disc_5ty_adv250=disc(5e9, 250),
           pct_adv120_5ty=5e9 / adv[120], days_exit_5ty_p10=5e9 / (0.10 * adv[120]), days_exit_5ty_p20=5e9 / (0.20 * adv[120]),
           sleeve={f"{q/1e6:.0f}tr": disc(q) for q in (10e6, 20e6, 40e6)})
D5 = LIQ["disc_5ty_adv120"]

# ---- 3) lưới r4 (tái tạo vòng lặp run4 để lấy từng kết cục) ----
AX4, OPT4 = R4.axes(7)
def outcomes(ax, r, **opt):
    names = list(ax); v, w = [], []
    for combo in itertools.product(*[ax[n] for n in names]):
        x = {n: c[1] for n, c in zip(names, combo)}; wt = 1.0
        for c in combo:
            wt *= c[2]
        v.append(R4.value4(r, x["gcore"], x["land"][0] * x["perha_mult"], x["land"][1], x["credit"], x["nci"], x["recover"],
                           x["taxdef"], x["ktpl"], vat_mult=x["vat"], ha_less=x["ha"], gpm_mult=x["gpm"], **opt) - R4.DIV_PS)
        w.append(wt)
    return np.asarray(v), np.asarray(w)
def wq(v, w, q):
    i = np.argsort(v, kind="mergesort"); vv, ww = v[i], w[i] / w.sum(); cdf = np.cumsum(ww) - ww / 2
    return float(np.interp(q, cdf, vv))
def summ(v, w, d):
    vp = v * (1 - d)
    return dict(center=float(np.average(vp, weights=w)), p10=wq(vp, w, .1), p25=wq(vp, w, .25), p50=wq(vp, w, .5), p75=wq(vp, w, .75),
                p90=wq(vp, w, .9), min=float(vp.min()), max=float(vp.max()), pct_w_below_px=float(w[vp < PX].sum() / w.sum()), disc=d)
v, w = outcomes(AX4, R4.R, **OPT4)
assert abs(np.average(v, weights=w) - (R4.run4(AX4, R4.R, **OPT4)["center"] - R4.DIV_PS)) < 1e-6
PRE = summ(v, w, 0.0); POST = summ(v, w, D5); SLV = summ(v, w, LIQ["sleeve"]["40tr"])
def label(s):
    return "DƯỚI vùng" if PX < s["p10"] else ("TRÊN vùng" if PX > s["p90"] else "TRONG vùng")
E15 = R4.run4(AX4, 0.123, **OPT4)["center"] - R4.DIV_PS
SENS = {f"{bp:+d}bp": (R4.run4(AX4, R4.R + bp / 1e4, **OPT4)["center"] - R4.DIV_PS) * (1 - D5) for bp in (-100, -50, 50, 100)}

# ---- 4) V_mkt ----
t1 = pd.read_parquet('/home/trido/thanhdt/WorkingClaude/data/bq_cache/ticker_1m.parquet')
L = t1[t1.time == t1.time.max()].copy()
icb = L.loc[L.ticker == 'SIP', 'ICB_Code'].iloc[0]; icb4 = f"{int(round(float(icb))):04d}"; icb3 = icb4[:3]
L["icb4"] = L.ICB_Code.apply(lambda c: f"{int(round(float(c))):04d}" if pd.notna(c) else None)
L["tv"] = L.Price * L.Volume
def peers(mask):
    P = L[mask & (L.ticker != 'SIP')]
    P = P[(P.PE > 0) & (P.PE < 100) & (P.PB > 0)]
    return P
P4 = peers(L.icb4 == icb4); P3 = peers(L.icb4.str[:3] == icb3)
NP_TTM_PARENT = 1399.0                       # notes_read: 1.322,9 − 1.001,9 + 1.078,0 (FY25 KT + 9T26 − 9T25)
EQ_PARENT = 5744.4 - 568.4                    # CĐKT 30/09/2026
EPS = NP_TTM_PARENT / M.SH * 1000; BVPS_cum = EQ_PARENT / M.SH * 1000; BVPS_ex = BVPS_cum - R4.DIV_PS
def vm(P):
    pe, pb = float(P.PE.median()), float(P.PB.median())
    return dict(n=len(P), tickers=sorted(P.ticker.tolist()), pe_med=pe, pb_med=pb, v_pe=EPS * pe, v_pb_ex=BVPS_ex * pb,
                v_mkt_mid=(EPS * pe + BVPS_ex * pb) / 2)
VM = dict(asof=str(t1.time.max())[:10], icb4=icb4, icb3=icb3, eps_ttm_parent=EPS, bvps_cum=BVPS_cum, bvps_ex=BVPS_ex,
          sip_pe_at_px=PX / EPS, sip_pb_ex_at_px=PX / BVPS_ex, ICB4=vm(P4), ICB3=vm(P3))

# ---- 5) định giá ngược ----
def solve(f, lo, hi, tgt):
    for _ in range(28):
        m = (lo + hi) / 2
        if (f(m) - tgt) * (f(lo) - tgt) > 0: lo = m
        else: hi = m
    return (lo + hi) / 2
def ctr_scale(s):
    ax = dict(AX4); ax["land"] = [(n, (x[0] * s, x[1]), p) for n, x, p in AX4["land"]]
    return (R4.run4(ax, R4.R, **OPT4)["center"] - R4.DIV_PS) * (1 - D5)
perha_scale = solve(ctr_scale, 0.0, 3.0, PX)
r_impl = solve(lambda rr: (R4.run4(AX4, rr, **OPT4)["center"] - R4.DIV_PS) * (1 - D5), 0.08, 0.40, PX)
# giá trị đất ngụ ý khi tắt hẳn nhánh đất chưa cho thuê
ax0 = dict(AX4); ax0["land"] = [(n, (0.0, x[1]), p) for n, x, p in AX4["land"]]
no_land = (R4.run4(ax0, R4.R, **OPT4)["center"] - R4.DIV_PS) * (1 - D5)
REV = dict(perha_scale=perha_scale, perha_coso_implied=12 * perha_scale, r_implied=r_impl, center_post_no_unleased_land=no_land)

# ---- 6) V6 nội bộ (định nghĩa skill: V_ngắn = trung vị LNST TTM/r; V_dài = FCFE TTM/r) ----
V6 = dict(np_ttm_med=1325.3, fcfe_ttm=1191.0, src="dd_recheck_20261124/SIP §3 V6 (BQ ticker_financial, NP tổng chưa tách NCI)",
          V_ngan=1325.3 / R4.R / M.SH * 1000, V_dai=1191.0 / R4.R / M.SH * 1000)
V6["D"] = abs(math.log(V6["V_ngan"] / V6["V_dai"])); V6["note"] = "chỉ hiển thị nội bộ; cơ sở TRƯỚC quyền (TTM), không vào tâm/sổ"

out = dict(price=PX, price_date=PX_DATE, price_src="DNSE close_price G1 " + g1["time"], secdef=dict(basic=SD["basicPrice"], admin=SD["symbolAdminStatusCode"]),
           r=R4.R, liq=LIQ, pre=PRE, post_5ty=POST, post_sleeve40=SLV, label_5ty=label(POST), label_sleeve40=label(SLV),
           rule4_5ty=PX <= 0.85 * POST["center"], px_over_center=PX / POST["center"], e15_post=E15 * (1 - D5), e15_pre=E15,
           sens_r_post=SENS, v_mkt=VM, reverse=REV, v6_internal=V6)
json.dump(out, open(os.path.join(HERE, "post_lock_out.json"), "w"), ensure_ascii=False, indent=1, default=float)
f = lambda x: f"{x:,.0f}".replace(",", ".")
print(f"Giá {f(PX)} ({PX_DATE}) | r {R4.R:.4f} | ADV120 {LIQ['adv120_ty']:.2f} tỷ ADV60 {LIQ['adv60_ty']:.2f} ADV250 {LIQ['adv250_ty']:.2f} | σ {sigma:.4f} | CS {spread:.4f}")
print(f"CK 5 tỷ (ADV120) {D5:.2%} [{LIQ['pct_adv120_5ty']:.0%} ADV, {LIQ['days_exit_5ty_p20']:.1f}–{LIQ['days_exit_5ty_p10']:.1f} phiên] · ADV60 {LIQ['disc_5ty_adv60']:.2%} · sleeve 40tr {LIQ['sleeve']['40tr']:.2%}")
for nm, s in (("TRƯỚC CK", PRE), ("SAU CK 5 tỷ", POST), ("SAU CK sleeve 40tr", SLV)):
    print(f"{nm}: tâm {f(s['center'])} P10 {f(s['p10'])} P50 {f(s['p50'])} P90 {f(s['p90'])} min {f(s['min'])} max {f(s['max'])} | dưới giá {s['pct_w_below_px']:.1%}")
print(f"Nhãn 5 tỷ: {out['label_5ty']} · sleeve: {out['label_sleeve40']} · giá/tâm {out['px_over_center']:.3f} · luật4 (≤0,85×tâm={f(0.85*POST['center'])}) {out['rule4_5ty']}")
print(f"E15 @Ke12,3% sau CK {f(out['e15_post'])} | r ±: " + " ".join(f"{k} {f(x)}" for k, x in SENS.items()))
for k in ("ICB4", "ICB3"):
    x = VM[k]; print(f"V_mkt {k} {VM[k.lower()] if k=='ICB4' else VM['icb3']} n={x['n']} PE med {x['pe_med']:.2f} PB med {x['pb_med']:.2f} ⇒ V_PE {f(x['v_pe'])} V_PB(ex) {f(x['v_pb_ex'])} mid {f(x['v_mkt_mid'])} | {x['tickers'][:20]}")
print(f"SIP @giá: P/E TTM {VM['sip_pe_at_px']:.2f} P/B(ex) {VM['sip_pb_ex_at_px']:.2f} (EPS {f(EPS)} BVPS ex {f(BVPS_ex)})")
print(f"Ngược: tỷ/ha ×{perha_scale:.3f} (cơ sở {12*perha_scale:.2f} tỷ/ha) | r {r_impl:.4f} | tâm sau CK nếu 937 ha = 0: {f(no_land)}")
print(f"V6 nội bộ: V_ngắn {f(V6['V_ngan'])} V_dài {f(V6['V_dai'])} D {V6['D']:.3f}")
