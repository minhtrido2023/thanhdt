"""Buoc 6 (SAU KHOA r4, LOCK 14:41 ICT): gia DNSE + ADV/sigma (tav2_bq.ticker cache) -> CK thanh khoan (d = sigma*sqrt(Q/ADV250), Y=1, nhu r3)
+ V_mkt (P/E trailing trung vi peer cung ICB4/ICB3/ICB2, ticker_1m 27/11) + dinh gia nguoc tren mo hinh r4 (khong sua gia dinh)."""
import glob, json, math, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); DD = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(DD, 'calc')); sys.path.insert(0, os.path.join(DD, 'calc', 'base_r3'))
os.environ.setdefault('DD_R_ASOF', '2026-11-29')
import model_r4 as M
PX, PX_DATE, PX_SRC = 44600.0, '2026-11-27', 'DNSE close_price G1 27/11/2026 14:45 (44,6 nghin; secdef 30/11 tham chieu 44,6) — da qua GDKHQ co tuc 1.000 d'
fs = sorted(glob.glob('/home/trido/thanhdt/WorkingClaude/data/bq_cache/ticker/202[56]*.parquet'))
df = pd.concat([pd.read_parquet(f, columns=['time', 'ticker', 'Close', 'Price', 'Volume'], filters=[('ticker', '==', 'FPT')]) for f in fs]).sort_values('time').dropna(subset=['Close'])
d = df.tail(251); val = (d.Price * d.Volume).values[1:]; lr = np.diff(np.log(d.Close.values))
sig = float(np.std(lr, ddof=1)); adv250 = float(np.median(val)); adv60 = float(np.median(val[-60:])); sig60 = float(np.std(lr[-60:], ddof=1))
r = M.C2.r_now() if hasattr(M, 'C2') else 0.135
v, w = M.grid(0.135, M.R4); base = M.C.summ(v, w)
res = dict(price=PX, price_date=PX_DATE, price_src=PX_SRC, window=f"{str(d.time.iloc[1])[:10]}..{str(d.time.iloc[-1])[:10]}", n=len(val),
           adv250=adv250, adv60=adv60, sigma250=sig, sigma60=sig60, pre=base)
for lab, adv, s in (('adv250', adv250, sig), ('adv60', adv60, sig60)):
    for q in (5e9, 40e6, 10e6):
        dsc = s * math.sqrt(q / adv); p = M.C.wpct(v * (1 - dsc), w)
        res[f'{lab}_{q/1e9:g}bn'] = dict(disc=dsc, q_adv=q / adv, center=base['center'] * (1 - dsc), p10=p[0.1], p50=p[0.5], p90=p[0.9],
                                         pct_below_price=float(w[v * (1 - dsc) < PX].sum() / w.sum()))
D = res['adv250_5bn']['disc']
# V_mkt: P/E trailing peer (ticker_1m 27/11), EPS TTM me = (LNST me 9T26 7.778,1 + Q4/25 2.509,5) / 1.885,73 tr cp
t = pd.read_parquet('/home/trido/thanhdt/WorkingClaude/data/bq_cache/ticker_1m.parquet'); x = t[(t.time == t.time.max()) & t.ICB_Code.notna()].copy(); x['icb'] = x.ICB_Code.astype(int).astype(str)
eps = (7778.081 + 2509.522) / 1885.727648 * 1e3; bvps = 42873.59 / 1885.727648 * 1e3
vm = {}
for n, nm in ((4, 'ICB4_9537'), (3, 'ICB3_953'), (2, 'ICB2_95')):
    g = x[(x.icb.str[:n] == '9537'[:n]) & (x.ticker != 'FPT') & (x.PE > 0)]
    vm[nm] = dict(peers=sorted(g.ticker.tolist()), n=len(g), pe_med=float(g.PE.median()), pb_med=float(g.PB.median()),
                  v_mkt_pe=float(g.PE.median() * eps), v_mkt_pb=float(g.PB.median() * bvps), peer_tv_1m_sum_bn=float((g.Price * g.Volume_1M).sum() / 1e9))
fpt_row = x[x.ticker == 'FPT'][['PE', 'PB']].iloc[0].to_dict()
res['v_mkt'] = dict(eps_ttm=eps, bvps=bvps, fpt_pe_bq=fpt_row['PE'], fpt_pb_bq=fpt_row['PB'], groups=vm,
                    caveat='peer ICB 953x/95xx la doanh nghiep nho, thanh khoan thap (tong GT 1M < 1% FPT) => tham chieu yeu; khong co peer IT-services khu vuc co ngay (G8)')
# Dinh gia nguoc (truoc CK): gia = tam khi ...
def solve(f, lo, hi, tgt):
    up = f(hi) > f(lo)
    for _ in range(50):
        m = (lo + hi) / 2
        if (f(m) > tgt) != up: lo = m
        else: hi = m
    return m
tgt = PX / (1 - D)
imp = dict(r=solve(lambda rr: M.C.summ(*M.grid(rr, M.R4))['center'], 0.10, 0.30, tgt))
imp['w_xau'] = solve(lambda xx: M.C.summ(*M.grid(0.135, M.R4, w={'XAU': xx, 'CO_SO': 0.45, 'TOT': 0.55 - xx}))['center'], 0.0, 0.55, tgt)
imp['cap_ronic5y'] = solve(lambda c: M.C.summ(*M.grid(0.135, dict(M.R4, cap=c)))['center'], 0.05, 0.80, tgt)
imp['dep12_implied'] = imp['r'] - 0.135 + 0.074
# g CO_SO 5 nam ngu y (giu conv 0,75, cac truc khac)
imp['g1_coso_at_central'] = solve(lambda gg: M.central(0.135, dict(M.R4, g1_override={'CO_SO': gg})), -0.10, 0.20, tgt)
res['implied'] = imp
res['center_after_ck'] = base['center'] * (1 - D)
res['p_over_center'] = PX / res['center_after_ck']
res['rule_085'] = 0.85 * res['center_after_ck']
json.dump(res, open(os.path.join(HERE, 'post_lock_out.json'), 'w'), ensure_ascii=False, indent=1, default=float)
print(json.dumps({k: (round(v, 4) if isinstance(v, float) else v) for k, v in res.items() if k not in ('v_mkt',)}, ensure_ascii=False, indent=0, default=float)[:3000])
print(json.dumps(res['v_mkt'], ensure_ascii=False, default=float)[:1500])
