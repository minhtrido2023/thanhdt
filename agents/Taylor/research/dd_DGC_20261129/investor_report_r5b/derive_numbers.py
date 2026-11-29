"""Tach thanh phan tu mo hinh DA KHOA (khong doi gia dinh): trung binh co dieu kien cua 810 ket cuc, co cau gia tri, ty trong terminal.
Chay: DD_R_ASOF=2026-11-29 wc_venv/bin/python -B derive_numbers.py -> derived.json"""
import itertools, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); DD = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(DD, 'rev_r5b'))
import model_r5b as B
F, M1 = B.F, B.M1
MR2, M3 = F.MR2, F.M3
cfg, CK = B.CFG5B, B.CK
vals, wts = F.grid5(cfg)
keys = list(itertools.product(('xau', 'coso', 'tot'), ('dung', 'molai'), list(MR2.PROV), list(MR2.NS), M1.MULTS, [x[0] for x in F.R2.r_points()]))
assert len(keys) == len(vals) == 810
def cond(**kw):
    n = ('s', 'o', 'p', 'ns', 'm', 'r')
    sel = [(v, w) for k, v, w in zip(keys, vals, wts) if all(dict(zip(n, k))[a] == b for a, b in kw.items())]
    return sum(v * w for v, w in sel) / sum(w for _, w in sel) * (1 - CK)
center = F.mean(vals, wts) * (1 - CK)
assert round(center) == 44166
# thanh phan (ty trong theo trong so)
def parts(s, o, p, ns, m, r):
    k = cfg['ktpl_k']; u = F.M3B.ore_tab(cfg['ore_term'])[o]
    core = F.core5(s, o, m, r, cfg) - k * F.core5(s, o, m, r, cfg, ronic=1e18)
    term_gross = (F.pnl(s, 2028, cfg)['ebit'] * m + u['up']) * (1 + M1.G) * (1 - M1.T_TERM) / (r - M1.G) / (1 + r) ** 2.25
    term = term_gross * ((1 - M1.G / r) - k)
    kd = (core - M3.prov_pv(p, r, cfg)) * (1 - M1.S_NP)
    book = (M1.CASH_DEP - M1.DEBT - M1.PROV - M1.FUND_KTPL + MR2.NS[ns]['adj']) * (1 - M1.S_EQ)
    nsv = F.ns_pv(r, cfg, cfg['ns_c'])
    return kd, book, nsv, term * (1 - M1.S_NP)
acc = [0.0] * 4
for k, v, w in zip(keys, vals, wts):
    x = parts(*k)
    assert abs((x[0] + x[1] + x[2]) * 1e9 / M1.SH - v) < 1e-6
    for i in range(4):
        acc[i] += w * x[i] * 1e9 / M1.SH * (1 - CK) / sum(wts)
nsf = F.ns_flows(cfg, cfg['ns_c']); Rss = F.NS['rev_full_100pct']['v'] * F.NS['util']['steady']
out = dict(center=center, scen={s: cond(s=s) for s in ('xau', 'coso', 'tot')}, ore={o: cond(o=o) for o in ('dung', 'molai')},
           prov={p: cond(p=p) for p in MR2.PROV}, bad_combo=cond(s='xau', o='dung', p='vinh_vien'), min_outcome=min(vals) * (1 - CK),
           kd=acc[0], book=acc[1], ns=acc[2], term_core=acc[3], term_core_share=acc[3] / center, ns_margin_ss=nsf[1][2] / Rss, ns_pv=F.ns_pv(F.R0, cfg, cfg['ns_c']))
json.dump(out, open(os.path.join(HERE, 'derived.json'), 'w'), indent=1)
print(json.dumps(out))
