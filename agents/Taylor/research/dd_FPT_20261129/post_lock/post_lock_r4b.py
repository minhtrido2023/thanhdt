"""Buoc 6 cho r4b (sau dinh chinh skeptic r1): CK thanh khoan + nhan + dinh gia nguoc tren model_r4b. Gia/ADV lay tu post_lock_out.json (cung phien)."""
import json, math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); DD = os.path.dirname(HERE)
sys.path[:0] = [os.path.join(DD, 'calc'), os.path.join(DD, 'calc', 'base_r3')]
os.environ.setdefault('DD_R_ASOF', '2026-11-29')
import model_r4b as B
M, C = B.M, B.C
P = json.load(open(os.path.join(HERE, 'post_lock_out.json'))); PX = P['price']
o = json.load(open(os.path.join(DD, 'calc', 'model_r4b_out.json'))); v = np.array(o['outcomes_vals']); w = np.array(o['outcomes_wts'])
res = dict(price=PX, price_date=P['price_date'], pre=C.summ(v, w))
for lab, adv, s in (('adv250', P['adv250'], P['sigma250']), ('adv60', P['adv60'], P['sigma60'])):
    for q in (5e9, 40e6, 10e6):
        d = s * math.sqrt(q / adv); p = C.wpct(v * (1 - d), w)
        res[f'{lab}_{q/1e9:g}bn'] = dict(disc=d, center=float(np.average(v, weights=w)) * (1 - d), p10=p[0.1], p50=p[0.5], p90=p[0.9],
                                         pct_below_price=float(w[v * (1 - d) < PX].sum() / w.sum()))
D = res['adv250_5bn']['disc']; tgt = PX / (1 - D)
def solve(f, lo, hi):
    up = f(hi) > f(lo)
    for _ in range(50):
        m = (lo + hi) / 2
        if (f(m) > tgt) != up: lo = m
        else: hi = m
    return m
R = B.R4B
imp = dict(r=solve(lambda rr: M.S(rr, R)['center'], 0.10, 0.30), cap_ronic5y=solve(lambda c: M.S(0.135, dict(R, cap=c))['center'], 0.05, 0.80),
           g1_coso_central=solve(lambda g: M.central(0.135, dict(R, g1_override={'CO_SO': g})), -0.10, 0.20))
imp['dep12_implied'] = imp['r'] - 0.135 + 0.074
imp['w_xau_055'] = M.S(0.135, R, w={'XAU': 0.55, 'CO_SO': 0.45, 'TOT': 0.0})['center']; imp['w_xau_1'] = M.S(0.135, R, w={'XAU': 1.0, 'CO_SO': 0.0, 'TOT': 0.0})['center']
res['implied'] = imp; c5 = res['adv250_5bn']
res['label'] = 'DUOI vung' if PX < c5['p10'] else ('TREN vung' if PX > c5['p90'] else 'TRONG vung')
res['p_over_center'] = PX / c5['center']; res['rule_085'] = 0.85 * c5['center']
json.dump(res, open(os.path.join(HERE, 'post_lock_r4b_out.json'), 'w'), ensure_ascii=False, indent=1, default=float)
print(json.dumps({'pre': res['pre'], 'adv250_5bn': c5, 'adv60_5bn': res['adv60_5bn']['center'], 'label': res['label'], 'p/c': res['p_over_center'], 'rule085': res['rule_085'], 'implied': imp}, ensure_ascii=False, indent=0, default=float))
