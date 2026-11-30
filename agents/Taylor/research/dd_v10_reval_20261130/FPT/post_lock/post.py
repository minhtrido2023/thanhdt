import os, sys, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '../../common')); import liq  # noqa: E402
d = json.load(open(os.path.join(HERE, '../calc/model_r7_out.json')))
V, W = np.array(d['outcomes_vals']), np.array(d['outcomes_wts']); W = W / W.sum()
o = {}
for lab, q in (('5bn', 5e9), ('40m', 4e7)):
    L = liq.liq('FPT', q); f = 1 - L['disc']
    i = np.argsort(V); v = V[i] * f; cw = np.cumsum(W[i]) - 0.5 * W[i]
    p = {k: float(np.interp(k / 100, cw, v)) for k in (10, 50, 90)}; m = float((V * W).sum() * f)
    o[lab] = dict(**L, center=m, p10=p[10], p50=p[50], p90=p[90], px_over_center=L['price'] / m, thr=0.85 * m, rule4=bool(L['price'] <= 0.85 * m),
                  pct_below=float(W[V * f < L['price']].sum()), label='DUOI' if L['price'] < p[10] else ('TREN' if L['price'] > p[90] else 'TRONG'))
json.dump(o, open(os.path.join(HERE, 'post_lock_out.json'), 'w'), indent=1)
for k, x in o.items(): print(k, {a: (round(b, 4) if isinstance(b, float) else b) for a, b in x.items()})
