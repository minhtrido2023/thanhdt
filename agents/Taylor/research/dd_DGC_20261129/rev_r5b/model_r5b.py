"""DGC r5b (job Taylor_20261129_163234, user duyet 29/11 23:31 ICT). Sua CO HOC tren r5; import ../rev_r5/model_r5.py, KHONG sua file vong truoc.
Dung 3 thay doi: (1) no_step: bien 2028 = bien 2027 tung kich ban (bo buoc thoi gian thua ke tu r7: xau +0,5pp, co so +1,0pp, tot +1,0pp);
(2) ns_full_own: Nghi Son 100% so huu, khong nhan (1-S_EQ); (3) do nhay thue dai han T_TERM 20% (KHONG vao base).
r 13,5%, g 3%, mu gia giu nguyen. Chay (tu thu muc dd_DGC_20261129):
DD_R_ASOF=2026-11-29 /home/trido/thanhdt/wc_venv/bin/python rev_r5b/model_r5b.py -> rev_r5b/model_r5b_out.json"""
import contextlib, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
R5DIR = os.path.join(os.path.dirname(HERE), 'rev_r5')
sys.path.insert(0, R5DIR)
import model_r5 as F                      # noqa: E402  (import khong ghi file)
M1, CK = F.M1, F.CK
A = json.load(open(os.path.join(HERE, 'assumptions_r5b.json')))
_pnl_r5 = F.pnl


def pnl(s, y, cfg):
    mode = cfg.get('step')                # None = r5 (giu buoc) | 'flat' = r5b | 'common' = tru dung 1pp chung (do nhay)
    if mode and y == 2028 and cfg.get('rev5') and cfg['gm'] != 'R2pct':
        if mode == 'flat':
            return _pnl_r5(s, 2027, cfg)  # DT theo dong va SG&A 2027 = 2028 nen chi bo chenh bien
        d = _pnl_r5(s, 2028, cfg)
        cut = (F.gm_eff_old('coso', 2028) - F.gm_eff_old('coso', 2027)) * d['rev']
        return dict(d, gp=d['gp'] - cut, ebit=d['ebit'] - cut)
    return _pnl_r5(s, y, cfg)


F.pnl = pnl                               # core5/year_table goi pnl qua global cua model_r5

CFG_R5 = dict(F.CFG5)
CFG5B = dict(CFG_R5, step='flat', ns_full_own=True)


def cx(**kw):
    c = dict(CFG5B); c.update(kw); return c


def S(cfg, **kw):
    return F.summ(*F.grid5(cfg, **kw))


@contextlib.contextmanager
def tax(t):
    old = M1.T_TERM; M1.T_TERM = t
    try:
        yield
    finally:
        M1.T_TERM = old


if __name__ == '__main__':
    # ---- SELFCHECK: tat thay doi => r5 45.078 va so rev5 40.127 ----
    ref = json.load(open(os.path.join(R5DIR, 'model_r5_out.json')))
    v, w = F.grid5(CFG_R5); off_r5 = F.mean(v, w) * (1 - CK)
    assert round(off_r5) == 45078, off_r5
    assert len(v) == len(ref['outcomes_vals']) == 810 and all(abs(a - b) < 1e-6 for a, b in zip(v, ref['outcomes_vals'])), 'ket cuc khong khop r5'
    assert all(abs(a - b) < 1e-12 for a, b in zip(w, ref['outcomes_wts']))
    v0, w0 = F.grid5(F.OFF); off_r4b = F.mean(v0, w0) * (1 - CK)
    v4, w4 = F.M4.grid(F.B.CFG)
    assert round(off_r4b) == 40127, off_r4b
    assert all(abs(a - b) < 1e-6 for a, b in zip(v0, v4)), 'ket cuc khong khop r4b'
    assert M1.T_TERM == 0.15
    selfcheck = dict(off_r5_center=off_r5, off_r4b_center=off_r4b, n=len(v), outcomes_identical_r5=True, outcomes_identical_r4b=True, ok=True)

    bridge, prev = [], None
    for nm, c in (('r5 (tat thay doi r5b)', CFG_R5), ('(1) bo buoc bien 2028', dict(CFG_R5, step='flat')), ('(2) Nghi Son so huu 100%', CFG5B)):
        s = S(c)
        bridge.append(dict(step=nm, center=s['center'], delta=None if prev is None else s['center'] - prev)); prev = s['center']
    vals, wts = F.grid5(CFG5B); head = F.summ(vals, wts)

    with tax(0.20):
        tax20 = dict(c_ns_fixed=S(CFG5B), c_ns_recalibrated=S(cx(ns_c=F.calib_c(F.R0, CFG5B))),
                     ns_pv_c_fixed=F.ns_pv(F.R0, CFG5B, F.NS_C), r5_with_step=S(CFG_R5))
    assert M1.T_TERM == 0.15 and abs(S(CFG5B)['center'] - head['center']) < 1e-9

    par = {k: dict(desc=d, **S(c)) for k, (d, c) in {
        'step_common_1pp': ('cach doc khac cua (1): tru dung 1pp o moi kich ban 2028', cx(step='common')),
        'gm_R2pct': ('bien % R2 cu', cx(gm='R2pct')),
        'gm_lineQ3': ('bien neo Q3/2026', cx(gm='lineQ3')),
        'gm_oth0': ('bien "khac" 0%', cx(gm_oth=0.0)), 'gm_oth20': ('bien "khac" 20%', cx(gm_oth=0.20)),
        'p4_px_9t_avg': ('gia P4 = TB 9T', cx(rev_over={'coso': dict(p4_usd=sum(F.p4px('2026Q' + q) for q in '123') / 3)})),
        'p4_vol_48': ('P4 48 kt', cx(rev_over={'coso': dict(p4_kt=48.0)})),
        'other_q2_only': ('"khac" = Q2x4', cx(rev_over={'coso': dict(other=1264.0)})),
        'ns_csv12': ('Nghi Son bien EBIT on dinh 12%', cx(ns_c=F.ns_c_margin(0.12))),
        'ns_dsc_ramp': ('ramp 30/55/80%', cx(ns_util=(0.30, 0.55, 0.80))),
        'w_scn_r2': ('trong so 0,3/0,5/0,2', cx(w_scn=(0.3, 0.5, 0.2))),
        'ore_w0': ('mo lai w=0', cx(w_ore=0.0)),
        'prov_perp': ('du phong lap vinh vien', cx(prov_w=dict(mot_lan=0.0, huu_han_4q=0.0, vinh_vien=1.0))),
        'ore_finite_5y': ('[C] mo lai ~5 nam', cx(ore_finite_years=5))}.items()}
    par['legal_axis'] = dict(desc='truc phap ly (WARNING)', **S(CFG5B, legal=True))
    rs = {f'{bp:+d}bp': F.mean(*F.grid5(CFG5B, r_fixed=F.C.r_now(shift=bp / 1e4))) * (1 - CK) for bp in (-100, -50, 50, 100)}
    band = {f'Ke{k:.1%}': F.mean(*F.grid5(CFG5B, r_fixed=k)) * (1 - CK) for k in (0.123, 0.134)}

    years = F.year_table(CFG5B, F.NS_C)
    gm = {'9T/2026 bo du phong': F.GP9_EX / F.QA['rev_9t'], 'Q3/2026 bo du phong': F.SPLIT['Q3']['gp_ex'] / F.SPLIT['Q3']['rev'],
          'Q2/2026 bo du phong': F.SPLIT['Q2']['gp_ex'] / F.SPLIT['Q2']['rev'], '2026E': years['2026E']['gp_ex_prov'] / years['2026E']['rev']}
    for s in F.REV:
        for y in (2027, 2028):
            p5b, p5 = pnl(s, y, CFG5B), pnl(s, y, CFG_R5)
            gm[f'{y} {s}'] = dict(rev_core=p5b['rev'], gp=p5b['gp'], gm=p5b['gp'] / p5b['rev'], ebit=p5b['ebit'], gm_r5=p5['gp'] / p5['rev'])
    price = 30000.0
    below = sum(wt for x, wt in zip(vals, wts) if x * (1 - CK) < price) / sum(wts)
    label = dict(price=price, price_date='2026-11-27', pct_weight_below=below, price_over_center=price / head['center'], below_p10=1 - price / head['p10'])
    out = dict(ticker='DGC', round='5b', job='Taylor_20261129_163234', asof=F.C.ASOF, r=F.R0, g=M1.G, ck=CK, t_term=M1.T_TERM, selfcheck=selfcheck,
               headline=head, bridge=bridge, tax20=tax20, parallel=par, r_sens=rs, ke_band=band, gross_margin=gm, years=years,
               post_lock=label, ns_c=F.NS_C, outcomes_vals=vals, outcomes_wts=wts)
    json.dump(out, open(os.path.join(HERE, 'model_r5b_out.json'), 'w'), indent=1, ensure_ascii=False, default=float)
    print(json.dumps({k: out[k] for k in ('selfcheck', 'headline', 'bridge', 'tax20', 'r_sens', 'ke_band', 'gross_margin', 'post_lock')}, ensure_ascii=False, default=float))
    print(json.dumps({k: (round(x['center']), round(x['p10']), round(x['p90'])) for k, x in par.items()}))
    print(json.dumps({y: {k: round(x) for k, x in d.items() if isinstance(x, (int, float))} for y, d in years.items()}))
