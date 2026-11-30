"""FPT r7 (V10). Gia dinh khoa V10_assumptions.md (md5 LOCK_r7_pre.txt). Import nguyen van r4b trong tree/; chi doi duong LNST loi 5 nam. Mu gia."""
import json, os, sys
import numpy as np
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
os.environ.setdefault('DD_R_ASOF', '2026-11-29')
sys.path.insert(0, os.path.join(HERE, 'tree', 'calc'))
import model_r4b as B  # noqa: E402
M, C = B.M, B.C
SEG = ('nuoc_ngoai', 'trong_nuoc', 'gd_khac', 'loai_tru')
REV26 = dict(nuoc_ngoai=28537.966, trong_nuoc=6976.698, gd_khac=5108.695, loai_tru=-600.699)
COST26 = dict(nuoc_ngoai=24186.116, trong_nuoc=6535.121, gd_khac=3983.503, loai_tru=-581.915)
REV25 = dict(nuoc_ngoai=25573.503, trong_nuoc=5375.991, gd_khac=5416.174)
COST25 = dict(nuoc_ngoai=22042.551, trong_nuoc=5213.859, gd_khac=4131.519)
REV6 = dict(nuoc_ngoai=18901.928, trong_nuoc=4236.061, gd_khac=3477.309)
COST6 = dict(nuoc_ngoai=16010.899, trong_nuoc=3995.302, gd_khac=2723.630)
m26 = {s: 1 - COST26[s] / REV26[s] for s in SEG}
m25 = {s: 1 - COST25[s] / REV25[s] for s in REV25}
mq3 = {s: 1 - (COST26[s] - COST6[s]) / (REV26[s] - REV6[s]) for s in REV6}
REV0 = {s: REV26[s] * 4 / 3 for s in SEG}
EBIT0 = sum(REV0[s] * m26[s] for s in SEG)


def g(a, b):
    return [a] + [b] * 4


SC = {
    'CO_SO': dict(g=dict(nuoc_ngoai=g(.116, .081), trong_nuoc=g(.298, .081), gd_khac=g(0, 0)), m=m26),
    'TOT': dict(g=dict(nuoc_ngoai=g(.184, .116), trong_nuoc=g(.298, .116), gd_khac=g(0, 0)), m=m26),
    'XAU': dict(g=dict(nuoc_ngoai=g(.081, .015), trong_nuoc=g(0, 0), gd_khac=g(-.057, 0)), m=dict(m26, nuoc_ngoai=m25['nuoc_ngoai'], trong_nuoc=m25['trong_nuoc'])),
}
OV = dict(g={}, m={}, rev_k=1.0)          # do nhay


def forecast(scen):
    s_ = SC[scen]; rev = dict(REV0); rows = []
    for t in range(5):
        for s in ('nuoc_ngoai', 'trong_nuoc', 'gd_khac'):
            gg = OV['g'].get((scen, s), s_['g'][s])[t]
            rev[s] *= 1 + gg
        rev['loai_tru'] = REV0['loai_tru'] * sum(rev[s] for s in REV6) / sum(REV0[s] for s in REV6)
        mm = {k: v + OV['m'].get(k, 0.0) for k, v in s_['m'].items()}
        ebit = sum(rev[s] * OV['rev_k'] * mm[s] for s in SEG)       # chi phi co gian: giu ty le bien khi doi doanh thu
        R_ = sum(rev.values()) * OV['rev_k']
        rows.append(dict(year=2027 + t, rev={s: rev[s] * OV['rev_k'] for s in SEG}, total=R_, ebit=ebit, op_margin=ebit / R_, ratio=ebit / EBIT0))
    return rows


MODE = dict(v10=True)
_value = B.value


def value(r, scen, dconv, dg, frt_d, oth, cfg, ext=False):
    if not MODE['v10']:
        return _value(r, scen, dconv, dg, frt_d, oth, cfg, ext)
    _, cv, gT = C.SC[scen]; gT = gT + dg; c = cv + dconv
    ratios = [x['ratio'] for x in forecast(scen)]
    if cfg['cap'] is not None:
        c = min(c, 1 - (ratios[-1] ** 0.2 - 1) / cfg['cap'])
    c = max(c, 0.10)
    base = C.core_op(cfg['q4a'])
    e5 = base * ratios[-1]
    pv = sum(base * x * c / (1 + r) ** t for t, x in enumerate(ratios, 1)) + e5 * (1 + gT) * (1 - gT / r) / (r - gT) / (1 + r) ** 5
    full = sum(base * x / (1 + r) ** t for t, x in enumerate(ratios, 1)) + e5 * (1 + gT) / (r - gT) / (1 + r) ** 5
    v = (pv - cfg['k'] * full) * (1 + r) ** cfg.get('stub', 0.0)
    E = (v + cfg['fox'] + cfg['frt'] * (1 + frt_d) + C.OTHER_ASSOC_BOOK + C.INV_OTHER + C.CIP_EDU + cfg['cip_other'] + cfg.get('inv_k', 0.0)
         + C.NC - C.NCI - cfg['div'] - cfg['ktpl_bal'] - cfg['adv'] - cfg['capex_c'] - cfg.get('prov', 0.0))
    E += oth * C.SH / 1e3
    return M.dilute(E, r, gT, ext) if cfg['esop'] else E / C.SH * 1e3


M.value = value


def S(r, cfg=B.R4B, **kw):
    return M.S(r, cfg, **kw)


def main():
    r = M.DEP_R4['r']; o = dict(r=r)
    MODE['v10'] = False; ctrl = S(r); MODE['v10'] = True
    ref = json.load(open(os.path.join(HERE, 'tree', 'calc', 'model_r4b_out.json')))['r4b']['center']
    assert abs(ctrl['center'] - ref) < 0.02, (ctrl, ref)
    # kiem co che: duong (1+g1)^t cua r4b phai ra dung r4b
    keep = forecast
    globals()['forecast'] = lambda s: [dict(ratio=(1 + C.SC[s][0]) ** t) for t in range(1, 6)]
    mech = S(r)['center']; globals()['forecast'] = keep
    assert abs(mech - ref) < 0.02, (mech, ref)
    o['control_r4b'] = ref
    base = S(r); o['r7'] = base
    v, w = M.grid(r, B.R4B); o['outcomes_vals'] = [float(x) for x in v]; o['outcomes_wts'] = [float(x) for x in w]
    o['forecast'] = {s: forecast(s) for s in SC}
    o['cagr_ebit'] = {s: forecast(s)[-1]['ratio'] ** 0.2 - 1 for s in SC}
    o['old_g1'] = {s: C.SC[s][0] for s in SC}
    o['measured'] = dict(m26=m26, m25=m25, mq3=mq3, rev0=REV0, ebit0=EBIT0, core_op=C.core_op(B.R4B['q4a']),
                         rev_q3x4={s: (REV26[s] - REV6[s]) * 4 for s in REV6}, tax_implied=1 - C.core_op(B.R4B['q4a']) / EBIT0)
    sens = {}

    def add(k, val):
        sens[k] = dict(center=val, d=val - base['center'], pct=val / base['center'] - 1)

    def with_ov(k, rr=r, **ov):
        old = {a: (dict(b) if isinstance(b, dict) else b) for a, b in OV.items()}
        OV.update(ov); add(k, S(rr)['center']); OV.update(old)
    with_ov('coso_ngoai_giu_11,6_ca_5_nam', g={('CO_SO', 'nuoc_ngoai'): g(.116, .116)})
    with_ov('coso_ngoai_8,1_tu_nam_1', g={('CO_SO', 'nuoc_ngoai'): g(.081, .081)})
    with_ov('coso_theo_KH_nam1', g={('CO_SO', 'nuoc_ngoai'): g(.184, .081)})
    with_ov('coso_gd_+5', g={('CO_SO', 'gd_khac'): g(.05, .05)})
    with_ov('doanh_thu_-10pct_bien_giu', rev_k=0.9); with_ov('doanh_thu_+10pct_bien_giu', rev_k=1.1)
    for d in (-0.01, 0.01):
        with_ov(f'bien_CNTT_ngoai_moi_kich_ban_{d:+.2f}', m={'nuoc_ngoai': d})
    add('trong_so_0,35/0,45/0,20', S(r, w={'XAU': .35, 'CO_SO': .45, 'TOT': .20})['center'])
    add('k_ktpl_0', S(r, dict(B.R4B, k=0.0))['center']); add('esop_ext_w0', S(r, w_ext=0.0)['center']); add('esop_ext_w1', S(r, w_ext=1.0)['center'])
    add('ftel_ck_15', S(r, dict(B.R4B, fox=M.FOX_27 * .85))['center']); add('khong_tru_du_phong', S(r, dict(B.R4B, prov=0.0))['center'])
    add('tru_tien_ung_truoc', S(r, dict(B.R4B, adv=C.ADV_CUST))['center']); add('cap_ronic_ke', S(r, dict(B.R4B, cap=r))['center'])
    for rr in (r - .01, r - .005, r + .005, r + .01, .123, .134):
        add(f'r={rr:.3f}', S(rr)['center'])
    o['sens'] = sens
    json.dump(o, open(os.path.join(HERE, 'model_r7_out.json'), 'w'), indent=1, ensure_ascii=False)
    print(json.dumps({k: v for k, v in o.items() if not k.startswith('outcomes')}, indent=1, ensure_ascii=False, default=float))


if __name__ == '__main__':
    main()
