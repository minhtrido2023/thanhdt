"""PVP r6 (V10). Gia dinh khoa V10_assumptions.md (md5 LOCK_r6_pre.txt). Import nguyen van mo hinh r3 trong tree/; chi doi dong EBITDA doi tau va them trich quy. Mu gia."""
import itertools, json, os, sys
import numpy as np
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, 'tree/dd_redo_20261105/PVP/calc_r3'))
import pvp_r3 as P  # noqa: E402
M1 = P.M1
# so do (ty dong)
Q = {'Q1': dict(rev=232.6, gp=76.0), 'Q2': dict(rev=365.5, gp=146.5), 'Q3': dict(rev=224.4, gp=70.4)}
DEP_Q = (54.468 + 73.716) / 3
REV_9M25, GP_9M25, DEP_T_9M25, DD_9M25 = 501.1, 140.7, 275.2 - 111.108, 53.1
KT_YR = 6.0
rv = np.array([q['rev'] for q in Q.values()]); cost = rv - np.array([q['gp'] for q in Q.values()]) - DEP_Q
V, F = np.polyfit(rv, cost, 1)                       # chi phi tien mat/quy = F + V x DT
rev_pre = REV_9M25 * 4 / 3
E_pre = (GP_9M25 + DEP_T_9M25) * 4 / 3
DD_YR = DD_9M25 * 4 / 3
rev_q3 = Q['Q3']['rev'] * 4; E_q3 = (Q['Q3']['gp'] + DEP_Q) * 4
rev_9m = sum(q['rev'] for q in Q.values()) * 4 / 3; E_9m = (sum(q['gp'] for q in Q.values()) + 3 * DEP_Q) * 4 / 3


def ebitda26(rev_yr, fq=None, v=None):
    return rev_yr - 4 * (F if fq is None else fq) - (V if v is None else v) * rev_yr


def paths():
    return dict(xau=dict(rev=(rev_pre, rev_pre), e=(ebitda26(rev_pre), ebitda26(rev_pre) - DD_YR)),
                coso=dict(rev=(rev_q3, rev_pre), e=(E_q3, E_pre)),
                tot=dict(rev=(rev_9m, rev_9m), e=(E_9m, E_9m - DD_YR)))


DEP_YR = DEP_Q * 4                                   # khau hao Era + Pride /nam
NBV = 342.5 + 495.7                                  # con lai 30/09/2026
TAXMODE = dict(nbv=True)


def tankers_pv(e, n, r, shield):
    y1, y2 = e
    left, v = NBV, 0.0
    for t in range(1, n + 1):
        x = y1 if t == 1 else y2
        d = min(DEP_YR, left); left -= d
        tax = M1.TAX * max(x - d, 0.0) if TAXMODE['nbv'] else M1.TAX * shield * x
        v += (x - tax) / (1 + r) ** t
    return v


MODE = dict(v10=True, kt=True, e=None, shift=0.0)
_parts = P.parts


def parts(s, n, r, b, fx, cfg):
    o = _parts(s, n, r, b, fx, cfg)
    if MODE['v10']:
        e = (MODE['e'] or paths())[s]['e']
        o['tankers'] = tankers_pv(e, n, r, P.A['tax_shield_frac'])
    if MODE['kt']:
        o['quy_kt'] = -M1.annuity(KT_YR, M1.CORP_YEARS, r)
    return o


P.parts = parts


def center(**kw):
    old = dict(MODE); MODE.update(kw)
    try:
        return P.center(P.R3, kw.get('r_base'))
    finally:
        MODE.clear(); MODE.update(old)


def run():
    ref = json.load(open(os.path.join(HERE, 'tree/dd_redo_20261105/PVP/calc_r3/pvp_r3_out.json')))
    ctrl = center(v10=False, kt=False)
    assert abs(ctrl - ref['center_pre']) < 1e-6, (ctrl, ref['center_pre'])
    pt = paths()
    out = dict(control_r3=ctrl, r=P.R0, cost_fit=dict(F_q=F, v=V, resid=(cost - (F + V * rv)).tolist(), cost_q=cost.tolist()), paths=pt,
               measured=dict(rev_pre=rev_pre, E_pre=E_pre, rev_q3=rev_q3, E_q3=E_q3, rev_9m=rev_9m, E_9m=E_9m, DD_yr=DD_YR))
    TAXMODE['nbv'] = False; s1 = center(kt=False); s2 = center(); TAXMODE['nbv'] = True
    base = center(); s1b = center(kt=False)
    out['bridge'] = [dict(step='0 r3 control', mean=ctrl), dict(step='1 EBITDA doi tau theo doanh thu', mean=s1, delta=s1 - ctrl), dict(step='2 trich quy 6 ty/nam', mean=s2, delta=s2 - s1), dict(step='3 thue theo khau hao BCTC (sau skeptic r1)', mean=base, delta=base - s2)]
    vals, wts, keys = P.grid(P.R3)
    out['center_pre'] = base; out['vals'] = vals; out['wts'] = wts
    out['branch'] = {s: float(np.average([v for v, k in zip(vals, keys) if k.startswith(s + '|')], weights=[w for w, k in zip(wts, keys) if k.startswith(s + '|')])) for s in P.SCNS}
    out['life_avg_ebitda_n6'] = {s: (p['e'][0] + 5 * p['e'][1]) / 6 for s, p in pt.items()}
    sens = {}

    def add(k, v):
        sens[k] = dict(mean=v, d=v - base, pct=v / base - 1)

    def with_e(fn):
        return {s: dict(p, e=fn(s, p)) for s, p in pt.items()}
    for k in (0.9, 1.1):                              # doanh thu +-10%, chi phi co gian theo F + v x DT
        add(f'DT_doi_tau_x{k}', center(e=with_e(lambda s, p: tuple(e + (k - 1) * rv_ * (1 - V) for e, rv_ in zip(p['e'], p['rev'])))))
        add(f'DT_x{k}_chi_phi_co_dinh', center(e=with_e(lambda s, p: tuple(e + (k - 1) * rv_ for e, rv_ in zip(p['e'], p['rev'])))))
    add('coso_giu_Q3x4_ca_doi', center(e=with_e(lambda s, p: (E_q3, E_q3 - DD_YR) if s == 'coso' else p['e'])))
    add('coso_truoc_soc_tu_nam_1', center(e=with_e(lambda s, p: (E_pre, E_pre) if s == 'coso' else p['e'])))
    add('coso_nam2_theo_chi_phi_2026', center(e=with_e(lambda s, p: (E_q3, ebitda26(rev_pre) - DD_YR) if s == 'coso' else p['e'])))
    add('khong_tru_sua_chua_nam2_xau_tot', center(e=with_e(lambda s, p: (p['e'][0], p['e'][1] + (DD_YR if s != 'coso' else 0)))))
    add('khong_trich_quy', s1b)
    TAXMODE['nbv'] = False; add('la_chan_25pct_cu', center()); TAXMODE['nbv'] = True
    for usd in (8.0, 13.0, 16.0):
        add(f'phe_lieu_{usd:.0f}trUSD', P.center(dict(P.R3, scrap_usd=usd)))
    for rr in (-0.01, -0.005, 0.005, 0.01, 0.123 - P.R0, 0.134 - P.R0):
        add(f'r={P.R0 + rr:.3f}', center(r_base=P.R0 + rr))
    for k, cfg in (('tau_moi_NPV0_moi_nhanh', dict(P.R3, npv={s: 0.0 for s in P.SCNS})), ('tau_moi_-30_vo_dieu_kien', dict(P.R3, npv={s: -0.30 for s in P.SCNS})),
                   ('FSO_bo_sau_nam_5', dict(P.R3, drop_fso_gt5=True)), ('phe_lieu_1trUSD', dict(P.R3, scrap_usd=1.0))):
        add(k, P.center(cfg))
    keep = P.BUY['chi_2']['usd']; P.BUY['chi_2']['usd'] = 80.0; add('nhanh_mot_tau_80trUSD', center()); P.BUY['chi_2']['usd'] = keep
    out['sens'] = sens
    # tau moi: dong tien can de NPV = 0
    cap = P.BUY['ca_hai']['usd'] * P.A['vcb']
    need = {n: cap * P.R0 / (1 - (1 + P.R0) ** -n) for n in (10, 12, 15)}
    out['new_ships'] = dict(capex_bn=cap, cf_after_tax_needed=need, ebitda_needed={n: v / (1 - M1.TAX * P.A['tax_shield_frac']) for n, v in need.items()})
    json.dump(out, open(os.path.join(HERE, 'model_r6_out.json'), 'w'), indent=1, ensure_ascii=False)
    print(json.dumps({k: v for k, v in out.items() if k not in ('vals', 'wts')}, indent=1, ensure_ascii=False, default=float))


if __name__ == '__main__':
    run()
