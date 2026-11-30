"""Buoc 6 VGS (SAU KHOA r3 14:33 ICT; ban r3c sau dinh chinh skeptic r1+r2): gia DNSE + ADV/sigma (bq_cache ticker, lich su) -> CK thanh khoan, nhan, V_mkt ICB4/3, dinh gia nguoc.
CK: d(Q)=sigma*sqrt(Q/ADV), cung phuong phap r2. Khong sua gia dinh da khoa."""
import glob, json, math, os, sys, importlib.util, io, contextlib
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); DD = os.path.dirname(HERE)
PX, PX_DATE, PX_SRC = 18700.0, '2026-11-30', 'DNSE close_price G1 2026-11-30 14:45:01 (closePrice 18,7 nghin)'
os.environ.setdefault("DD_R_ASOF", "2026-11-30")
spec = importlib.util.spec_from_file_location("m3", os.path.join(DD, "calc", "model_r4.py")); m3 = importlib.util.module_from_spec(spec)
sys.path.insert(0, os.path.join(DD, 'calc'))
with contextlib.redirect_stdout(io.StringIO()): spec.loader.exec_module(m3)
_run = m3.run
m4, m3 = m3, m3.m
m3.A['core_scenarios'] = {**m3.A['core_scenarios'], **{k: {**m4.OLD[k], 'rev': m4.REV[k], 'gpm': m4.GPM[k], 'sga': m4.SGA} for k in m4.REV}}
rows, *_ = m3.value(m3.r0, m3.R3C_BASE)
vals = np.array([x["vps"] for x in rows]); wts = np.array([x["w"] for x in rows])
center = float(np.average(vals, weights=wts))
assert abs(center - json.load(open(os.path.join(DD, "calc", "model_out_r4.json")))["center"]) < 0.5
fs = sorted(glob.glob('/home/trido/thanhdt/WorkingClaude/data/bq_cache/ticker/202[56]*.parquet'))
df = pd.concat([pd.read_parquet(f, columns=['time', 'ticker', 'Close', 'Price', 'Volume'], filters=[('ticker', '==', 'VGS')]) for f in fs]).sort_values('time').dropna(subset=['Close'])
d = df.tail(251); val = (d.Price * d.Volume).values[1:]; lr = np.diff(np.log(d.Close.values))
sig = float(np.std(lr, ddof=1)); sig60 = float(np.std(lr[-60:], ddof=1)); adv250 = float(np.median(val)); adv60 = float(np.median(val[-60:])); adv20 = float(np.median(val[-20:]))
def wq(q, f=1.0):
    v = vals * f; i = np.argsort(v); vv, ww = v[i], wts[i]; cw = np.cumsum(ww) - ww / 2
    return float(vv[np.searchsorted(cw, q)]) if q <= cw[-1] else float(vv[-1])
res = dict(price=PX, price_date=PX_DATE, price_src=PX_SRC, window=f"{str(d.time.iloc[1])[:10]}..{str(d.time.iloc[-1])[:10]}",
           adv250_bn=adv250 / 1e9, adv60_bn=adv60 / 1e9, adv20_bn=adv20 / 1e9, sigma250=sig, sigma60=sig60, center_pre=center,
           p10_pre=wq(.10), p50_pre=wq(.5), p90_pre=wq(.9), sizes={})
for q in (1e9, 0.5e9, 40e6):
    for lab, adv, s in (('adv250', adv250, sig), ('adv60', adv60, sig60)):
        dsc = s * math.sqrt(q / adv); f = 1 - dsc
        res['sizes'][f'{q/1e9:g}bn_{lab}'] = dict(disc=dsc, q_adv=q / adv, sessions_10pct=q / (0.1 * adv), center=center * f, p10=wq(.10, f), p50=wq(.5, f), p90=wq(.9, f),
                                               pct_w_below_price=float(wts[vals * f < PX].sum()))
H = res['sizes']['1bn_adv250']  # co ghi so: 1 ty, ADV250 (lien tuc voi r2); ADV60 bao kem
res['headline'] = dict(size='1 ty, ADV250', center_post=H['center'], p10_post=H['p10'], p90_post=H['p90'], price_over_center=PX / H['center'],
                       label='DUOI' if PX < H['p10'] else ('TREN' if PX > H['p90'] else 'TRONG'), rule4_threshold=0.85 * H['center'], rule4_pass=PX <= 0.85 * H['center'],
                       gap_vs_p10=PX / H['p10'] - 1)
# dinh gia nguoc: r ngam dinh de tam truoc CK = gia (giu nguyen cau truc, chi doi r)
lo, hi = 0.10, 0.60
for _ in range(80):
    mid = (lo + hi) / 2; c = m3.summarize(mid, m3.R3C_BASE)["center"]
    lo, hi = (mid, hi) if c > PX else (lo, mid)
res['reverse_r_implied'] = (lo + hi) / 2
o = json.load(open(os.path.join(DD, "calc", "model_out_r4.json"))); b = o["blocks"]; SH = m3.SH
res['reverse_blocks'] = dict(core_net_plus_cash=b["core_gross_vps"] + b["ktpl_flow_vps"] + b["net_cash_vps"] + b["nci_vps"], assoc=b["assoc_vps"], lgc=b["lgc_vps"])
res['reverse_blocks']['price_minus_core_cash'] = PX - res['reverse_blocks']['core_net_plus_cash']
res['reverse_blocks']['implied_share_of_assoc_lgc'] = res['reverse_blocks']['price_minus_core_cash'] / (b["assoc_vps"] + b["lgc_vps"])
# loi nhuan loi ngam dinh trong gia neu lien ket + du an = 0 va = co so
res['reverse_core_np_bn_if_holdings_zero'] = (PX / 1000 * SH - b["net_cash_vps"] / 1000 * SH) * m3.r0 / (1 - m3.R3["k_ktpl"])
# V_mkt (tham chieu, display-only)
P = json.load(open(os.path.join(HERE, "vmkt_peers.json"))); T = m3.TTM; eps_ttm = T["np_parent"] / SH * 1000
np_norm = o["core"]["base"]["np_bn"] + sum(m3.A["associate_scenarios"]["base"]["earn"]) / 3
eps_norm = np_norm / SH * 1000; bvps = m3.A and json.load(open(os.path.join(DD, "calc", "model_out_r3c.json")))["floors"]["bvps_parent"]
res['vmkt'] = {lab: dict(pe_med=P[lab]['pe_med'], pb_med=P[lab]['pb_med'], n_pe=P[lab]['pe_n'], n_pb=P[lab]['pb_n'],
                         v_pb=P[lab]['pb_med'] * bvps, v_pe_ttm=P[lab]['pe_med'] * eps_ttm, v_pe_norm=P[lab]['pe_med'] * eps_norm) for lab in ('ICB4_1757', 'ICB3_1750')}
res['vmkt_inputs'] = dict(eps_ttm=eps_ttm, eps_norm=eps_norm, np_norm_bn=np_norm, bvps=bvps, peers_asof=P['asof'], peers_icb4=P['ICB4_1757']['tickers'])
res['vgs_mult_at_price'] = dict(pe_ttm=PX / eps_ttm, pe_norm=PX / eps_norm, pb=PX / bvps)
json.dump(res, open(os.path.join(HERE, 'post_lock_out_r4.json'), 'w'), indent=1, ensure_ascii=False)
print(json.dumps({k: v for k, v in res.items() if k != 'sizes'}, indent=1, ensure_ascii=False, default=float))
for k, v in res['sizes'].items(): print(k, {a: round(x, 4) for a, x in v.items()})
