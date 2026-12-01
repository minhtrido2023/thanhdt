"""PVP r7: r6 nguyen van, chi doi doi tuong bi NPV am (min(von mua, COVER)). Gia dinh khoa R7_assumptions.md. Khong doc gia."""
import json, os, sys
import numpy as np
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '../calc'))
import model_r6 as M  # noqa: E402
P, M1 = M.P, M.M1
COVER = dict(usd=56.5)
_r6parts = P.parts


def parts(s, n, r, b, fx, cfg):
    o = _r6parts(s, n, r, b, fx, cfg)
    o['ships_new'] = cfg['npv'][s] * min(P.BUY[b]['usd'], COVER['usd']) * P.A['vcb']
    return o


P.parts = parts


def at(cover, fn):
    old = COVER['usd']; COVER['usd'] = cover
    try:
        return fn()
    finally:
        COVER['usd'] = old


def run():
    r6 = json.load(open(os.path.join(HERE, '../calc/model_r6_out.json')))
    ctrl = at(1e9, M.center)
    assert abs(ctrl - r6['center_pre']) < 1e-6, (ctrl, r6['center_pre'])
    base = M.center()
    vals, wts, keys = P.grid(P.R3)
    out = dict(control_r6=ctrl, center_pre=base, cover_usd=COVER['usd'], vals=vals, wts=wts, r=P.R0)
    out['branch'] = {s: float(np.average([v for v, k in zip(vals, keys) if k.startswith(s + '|')], weights=[w for w, k in zip(wts, keys) if k.startswith(s + '|')])) for s in P.SCNS}
    out['ships_new_expected_bn'] = float(sum(w * P.parts(k.split('|')[0], 6, P.R0, k.split('|')[3], 'khong', P.R3)['ships_new'] for k, w in zip(keys, wts)) / sum(wts))
    sens = {}

    def add(k, v, ref=base):
        sens[k] = dict(mean=v, d=v - ref, pct=v / ref - 1)
    pt = M.paths()
    DD, V = M.DD_YR, M.V

    def with_e(fn):
        return {s: dict(p, e=fn(s, p)) for s, p in pt.items()}
    for k in (0.9, 1.1):
        add(f'DT_x{k}_chi_phi_co_gian', M.center(e=with_e(lambda s, p: tuple(e + (k - 1) * rv * (1 - V) for e, rv in zip(p['e'], p['rev'])))))
        add(f'DT_x{k}_chi_phi_co_dinh', M.center(e=with_e(lambda s, p: tuple(e + (k - 1) * rv for e, rv in zip(p['e'], p['rev'])))))
    add('coso_giu_Q3x4_ca_doi', M.center(e=with_e(lambda s, p: (M.E_q3, M.E_q3 - DD) if s == 'coso' else p['e'])))
    add('coso_truoc_soc_tu_nam_1', M.center(e=with_e(lambda s, p: (M.E_pre, M.E_pre) if s == 'coso' else p['e'])))
    add('coso_nam2_theo_chi_phi_2026', M.center(e=with_e(lambda s, p: (M.E_q3, M.ebitda26(M.rev_pre) - DD) if s == 'coso' else p['e'])))
    add('53_1_khong_phai_sua_chua_tau', M.center(e=with_e(lambda s, p: (p['e'][0], p['e'][1] - DD) if s == 'coso' else p['e'])))
    add('khong_tru_sua_chua_nam2_xau_tot', M.center(e=with_e(lambda s, p: (p['e'][0], p['e'][1] + (DD if s != 'coso' else 0)))))
    add('khong_trich_quy', M.center(kt=False))
    M.TAXMODE['nbv'] = False; add('la_chan_25pct_cu', M.center()); M.TAXMODE['nbv'] = True
    add('trong_so_lech_xuong_40_45_15', P.center(dict(P.R3, w={'xau': 0.40, 'coso': 0.45, 'tot': 0.15})))
    for usd in (8.0, 13.0, 16.0):
        add(f'phe_lieu_{usd:.0f}trUSD', P.center(dict(P.R3, scrap_usd=usd)))
    for rr in (-0.01, -0.005, 0.005, 0.01, 0.123 - P.R0, 0.134 - P.R0):
        add(f'r={P.R0 + rr:.3f}', M.center(r_base=P.R0 + rr))
    add('tau_moi_NPV0_moi_nhanh', P.center(dict(P.R3, npv={s: 0.0 for s in P.SCNS})))
    add('tau_moi_-30_moi_nhanh_cuoc', P.center(dict(P.R3, npv={s: -0.30 for s in P.SCNS})))
    add('FSO_bo_sau_nam_5', P.center(dict(P.R3, drop_fso_gt5=True)))
    keep = P.BUY['chi_2']['usd']; P.BUY['chi_2']['usd'] = 80.0
    add('mot_tau_80_phu_56_5', M.center())
    add('mot_tau_80_phu_80', at(80.0, M.center))
    P.BUY['chi_2']['usd'] = keep
    add('phu_80_ca_hai_nhanh_mua_chi2_giu_56_5', at(80.0, M.center))
    add('phu_ca_goi_nhu_r6', ctrl)
    out['sens'] = sens
    json.dump(out, open(os.path.join(HERE, 'model_r7_out.json'), 'w'), indent=1, ensure_ascii=False)
    print(json.dumps({k: v for k, v in out.items() if k not in ('vals', 'wts')}, indent=1, ensure_ascii=False))


if __name__ == '__main__':
    run()
