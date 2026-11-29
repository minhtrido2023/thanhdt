"""Bước 6 (SAU KHOÁ r4 NNC): giá DNSE + ADV/sigma từ tav2_bq.ticker (cache parquet, lịch sử) -> CK thanh khoản + nhãn.
Cùng phương pháp đợt 29/11 (DGC): d(Q) = sigma250 * sqrt(Q/ADV_med250), Y=1; ADV = trung vị Price*Volume 250 phiên.
Phân phối kết cục dựng lại bằng chính model_r4 (G_GRID x Q4_GRID, KT, CASH) — không đổi giả định khoá."""
import glob, json, math, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); DD = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(DD, 'calc')); import model_r4 as M4  # noqa: E402
PX, PX_DATE, PX_SRC = 44750.0, '2026-11-27', 'DNSE close_price G1 2026-11-27 14:45:03 (closePrice 44,75 nghìn); secdef basicPrice 44,75, NRM'
fs = sorted(glob.glob('/home/trido/thanhdt/WorkingClaude/data/bq_cache/ticker/202[56]*.parquet'))
df = pd.concat([pd.read_parquet(f, columns=['time', 'ticker', 'Close', 'Price', 'Volume'], filters=[('ticker', '==', 'NNC')]) for f in fs]).sort_values('time')
df = df.dropna(subset=['Close']); d = df.tail(251)
val = (d.Price * d.Volume).values[1:]; lr = np.diff(np.log(d.Close.values)); sig = float(np.std(lr, ddof=1))
adv250 = float(np.median(val)); adv60 = float(np.median(val[-60:])); sig60 = float(np.std(lr[-60:], ddof=1))
V, W = [], []
jobs = [(g, pg, q4, pq) for g, pg in M4.G_GRID for q4, pq in M4.Q4_GRID]
res = list(M4.POOL.map(lambda j: M4.run_pre.run(KT=M4.KT, G=j[0], DQ4=j[2] - 60.0, CASH=M4.CASH_TAX, NPU=M4.NPU, ASOF_R=M4.ASOF), jobs))
for (g, pg, q4, pq), o in zip(jobs, res):
    V += o['v']; W += [x * pg * pq for x in o['w']]
V, W = np.array(V), np.array(W); c = float((V * W).sum() / W.sum())
lock = json.load(open(os.path.join(DD, 'calc', 'model_r4_out.json')))['base']['pre']['mean']; assert abs(c - lock) < 1e-6, (c, lock)
def wq(q, f):
    i = np.argsort(V); v, w = V[i] * f, W[i]; cw = np.cumsum(w) / w.sum(); return float(v[np.searchsorted(cw, q - 1e-12)])
out = dict(price=PX, price_date=PX_DATE, price_src=PX_SRC, window=f"{str(d.time.iloc[1])[:10]}..{str(d.time.iloc[-1])[:10]}", n=len(val),
           adv250=adv250, adv60=adv60, sigma250=sig, sigma60=sig60, center_pre=c,
           pre=dict(p10=wq(.1, 1), p50=wq(.5, 1), p90=wq(.9, 1), pct_below=float(W[V < PX].sum() / W.sum())))
for lab, adv, s in (('adv250', adv250, sig), ('adv60', adv60, sig60)):
    for q in (5e9, 10e6, 40e6):
        dsc = s * math.sqrt(q / adv); f = 1 - dsc
        out[f'{lab}_{q/1e9:g}bn'] = dict(disc=dsc, q_adv=q / adv, center=c * f, p10=wq(.1, f), p50=wq(.5, f), p90=wq(.9, f),
                                         pct_below_price=float(W[V * f < PX].sum() / W.sum()))
json.dump(out, open(os.path.join(HERE, 'liq_post_out.json'), 'w'), indent=1, ensure_ascii=False)
print(json.dumps(out, ensure_ascii=False, indent=0, default=lambda x: round(x, 4)))
