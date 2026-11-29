"""Buoc 6 (SAU KHOA r4): gia DNSE + ADV/sigma tu tav2_bq.ticker (cache parquet, lich su) -> CK thanh khoan + nhan.
Cung phuong phap common.py r3b: d(Q)=Y*sigma*sqrt(Q/ADV_med250), Y=1; ADV = trung vi Price*Volume 250 phien."""
import glob, json, math, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); DD = os.path.dirname(HERE)
PX, PX_DATE, PX_SRC = 30000.0, '2026-11-27', 'DNSE close_price G1 2026-11-27 14:45 (closePrice 30 nghin)'
fs = sorted(glob.glob('/home/trido/thanhdt/WorkingClaude/data/bq_cache/ticker/202[56]*.parquet'))
df = pd.concat([pd.read_parquet(f, columns=['time', 'ticker', 'Close', 'Price', 'Volume'], filters=[('ticker', '==', 'DGC')]) for f in fs]).sort_values('time')
df = df.dropna(subset=['Close']); d = df.tail(251)
val = (d.Price * d.Volume).values[1:]; lr = np.diff(np.log(d.Close.values)); sig = float(np.std(lr, ddof=1))
adv250 = float(np.median(val)); adv60 = float(np.median(val[-60:])); sig60 = float(np.std(lr[-60:], ddof=1))
o = json.load(open(os.path.join(DD, 'calc', 'model_r4_out.json')))
def wq(v, w, q):
    v = np.asarray(v, float); w = np.asarray(w, float); i = np.argsort(v); v, w = v[i], w[i]; cw = (np.cumsum(w) - 0.5 * w) / w.sum(); return float(np.interp(q, cw, v))
keys = [k for k in o if 'val' in k.lower() or 'wts' in k.lower() or 'center' in k.lower()]
vals = o.get('outcomes_vals'); wts = o.get('outcomes_wts')
res = dict(price=PX, price_date=PX_DATE, price_src=PX_SRC, window=f"{str(d.time.iloc[1])[:10]}..{str(d.time.iloc[-1])[:10]}", n=len(val),
           adv250=adv250, adv60=adv60, sigma250=sig, sigma60=sig60, keys=keys)
if vals:
    c = float(np.average(vals, weights=wts)); res['center_pre'] = c
    for lab, adv, s in (('adv250', adv250, sig), ('adv60', adv60, sig60)):
        for q in (5e9, 10e6, 20e6, 40e6):
            dsc = s * math.sqrt(q / adv)
            res[f'{lab}_{q/1e9:g}bn'] = dict(disc=dsc, q_adv=q / adv, center=c * (1 - dsc), p10=wq(vals, wts, .10) * (1 - dsc), p50=wq(vals, wts, .5) * (1 - dsc), p90=wq(vals, wts, .9) * (1 - dsc),
                                             pct_below_price=float(np.sum(np.asarray(wts)[np.asarray(vals) * (1 - dsc) < PX]) / np.sum(wts)))
json.dump(res, open(os.path.join(HERE, 'liq_post_out.json'), 'w'), indent=1, ensure_ascii=False)
print(json.dumps({k: (round(v, 4) if isinstance(v, float) else v) for k, v in res.items() if not isinstance(v, dict)}, ensure_ascii=False))
for k, v in res.items():
    if isinstance(v, dict): print(k, {a: round(b, 4) for a, b in v.items()})
