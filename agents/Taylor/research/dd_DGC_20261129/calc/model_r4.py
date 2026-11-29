"""DGC — VONG 4 (cap nhat DD, moc du lieu 30/09/2026, as-of 29/11/2026). KHONG doc gia/von hoa/boi so/KL.
Tai dung goi base_r3b (import, KHONG sua): hang so BCTC HN Q3/2026 (model.py), truc du phong/Nghi Son (model_r2.py),
nen bien R2 + w 0,25/0,5/0,25 + RONIC=Ke (model_r3.py), nhanh mo lai w=0,5 cach B (model_r3b.py).
Chay: DD_R_ASOF=2026-11-29 $DNA_PYEXE model_r4.py  -> model_r4_out.json (cung thu muc calc/).
Doi so so voi r3b (xem REPORT.md §2):
 s1 r tai as-of 29/11 (V1): lai huy dong hieu dung 7,40% = tai neo 03/11 => r = 13,5% (Δ0).
 s2 TRICH QUY KTPL tu LNST (TM 20 BCTC HN Q3/2026 p37: trich 181,585 ty phan me 9T/2026 tren LNST me 2025 2.990,398 ty = 6,07%) —
    du kien bac A da co tu 28/10 nhung r3b CHI tru SO DU quy (592,8), CHUA tru dong trich tuong lai => dinh chinh phuong phap (lint L13), khong phai du kien moi.
 Khong doi: truc du phong 1/3-1/3-1/3 (2 quy x 100 ty da biet khi dat w o r2 05/11 -> khong co du kien moi), mo lai w=0,5 cach B
 (#1 khong_cong_bo), Nghi Son NPV=0 so sach +-500, phap ly ngoai base. Bac C (CTCK '~5 nam/mo', capex tuan thu D3) chi do nhay."""
import itertools, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.join(HERE, 'base_r3b')
sys.path.insert(0, BASE)
import model_r3b as M3B        # noqa: E402
import wpct as WP              # noqa: E402
M3, M1, MR2, R2, C = M3B.M3, M3B.M1, M3B.MR2, M3B.R2, M3B.C

ASOF_R3B, ASOF_R4 = '2026-11-04', os.environ.get('DD_R_ASOF', '2026-11-29')
KTPL_K = 181.585141762 / 2990.397053977        # TM20 p37: trich KTPL phan me 9T/2026 / LNST me 2025 (restated) [A]
FIN_TAX = M1.T_TERM


def ore_finite_pv(r, years):
    """[C] nhanh mo lai co bien +1.000 ty LN gop/nam tu 2029 toi het 'years' nam ke tu giua 2028 (nua nam cuoi), sau thue dai han,
    KHONG nhan reinv (dong tien huu han, khong tang truong). up28 (+500, 2028) da nam trong core cach B."""
    pv, t, left = 0.0, 2.75, years - 0.5
    while left > 1e-9:
        f = min(1.0, left)
        pv += 1000.0 * f * (1 - FIN_TAX) / (1 + r) ** (t - 0.5 + f / 2)
        left -= f; t += 1.0
    return pv


def value_ps(s, o, p, ns, m, r, cfg, legal_h=0.0):
    core = M3B.core(s, o, m, r, cfg)
    if o == 'molai' and cfg.get('ore_finite_years'):
        core += ore_finite_pv(r, cfg['ore_finite_years'])
    core *= (1 - cfg.get('ktpl_k', 0.0))
    other = (M1.CASH_DEP - M1.DEBT) * (1 - legal_h) - M1.PROV - M1.FUND_KTPL + M1.NS_CIP + MR2.NS[ns]['adj'] - cfg.get('d3_bn', 0.0)
    eq = (core - M3.prov_pv(p, r, cfg)) * (1 - M1.S_NP) + other * (1 - M1.S_EQ)
    return eq * 1e9 / M1.SH


def grid(cfg, legal=False, r_fixed=None):
    ws = dict(zip(('xau', 'coso', 'tot'), cfg['w_scn']))
    ore = {'dung': 1 - cfg['w_ore'], 'molai': cfg['w_ore']}
    prov = cfg.get('prov_w') or {k: v['w'] for k, v in MR2.PROV.items()}
    lg = MR2.LEGAL if legal else {'none': dict(w=1.0, h=0.0)}
    rp = R2.r_points() if r_fixed is None else [(r_fixed, 1.0, None)]
    vals, wts = [], []
    for s, (o, wo), (p, pw), (n, nc), m, (r, rw, _), (l, lc) in itertools.product(ws, ore.items(), prov.items(), MR2.NS.items(), M1.MULTS, rp, lg.items()):
        if wo == 0 or pw == 0:
            continue
        vals.append(value_ps(s, o, p, n, m, r, cfg, lc['h'])); wts.append(ws[s] * wo * pw * nc['w'] / len(M1.MULTS) * rw * lc['w'])
    return vals, wts


mean = M3.mean
CFG3B = dict(M3B.CFG3B)
CFG4 = dict(CFG3B, ktpl_k=KTPL_K)
def cx(**kw):
    c = dict(CFG4); c.update(kw); return c


def summ(v, w):
    q = WP.wpct(v, w)
    return dict(center=mean(v, w), p10=q[0.1], p50=q[0.5], p90=q[0.9], n=len(v))


VARIANTS = {   # bac C / doi chieu — KHONG vao tam
 'ore_finite_5y': ('[C] mo lai w=0,5 + bien 1.000 ty/nam toi het ~5 nam (CTCK, bao 29/10) roi 0', cx(ore_finite_years=5)),
 'ore_finite_3y': ('[C] nhu tren, 3 nam', cx(ore_finite_years=3)),
 'ore_finite_7y': ('[C] nhu tren, 7 nam', cx(ore_finite_years=7)),
 'ore_w0': ('mo lai w=0 (khai truong dung vinh vien)', cx(w_ore=0.0)),
 'ore_w0.25': ('mo lai w=0,25', cx(w_ore=0.25)),
 'ore_w0.75': ('mo lai w=0,75', cx(w_ore=0.75)),
 'prov_lap_nghieng': ('[C] du phong nghieng lap: mot lan/4q/vinh vien 0,2/0,4/0,4', cx(prov_w=dict(mot_lan=0.2, huu_han_4q=0.4, vinh_vien=0.4))),
 'prov_motlan_nghieng': ('[C] du phong nghieng mot lan: 0,5/0,3/0,2', cx(prov_w=dict(mot_lan=0.5, huu_han_4q=0.3, vinh_vien=0.2))),
 'prov_vinhvien': ('[C] du phong lap vinh vien 100 ty/quy (w=1)', cx(prov_w=dict(mot_lan=0, huu_han_4q=0, vinh_vien=1.0))),
 'd3_100': ('[C] capex tuan thu D3 mot lan 100 ty (khong cong bo so)', cx(d3_bn=100.0)),
 'd3_500': ('[C] capex tuan thu D3 mot lan 500 ty', cx(d3_bn=500.0)),
 'd3_1000': ('[C] capex tuan thu D3 mot lan 1.000 ty', cx(d3_bn=1000.0)),
 'no_ktpl_flow': ('KHONG tru dong trich KTPL (= phuong phap r3b, r4 asof)', cx(ktpl_k=0.0)),
 'shield20': ('la chan thue du phong 20% [UL]', cx(shield=0.20)),
 'w_scn_r2': ('trong so kich ban 0,3/0,5/0,2', cx(w_scn=(0.3, 0.5, 0.2))),
}


def v6_internal(r):
    """V6 (chi HIEN THI noi bo). V_ngan = LNST me chuan hoa x (1-g/ROE)/(r-g); thieu chuoi 3 nam trong src => proxy TTM Q3/2026."""
    np_ttm = 2990.397053977 - 2403.22 + 1267.099873183         # FY2025 me (TM20) - 9T/2025 me (extract r07) + 9T/2026 me (TM20)
    eq_me = M1.EQ_TOT - M1.EQ_NCI; roe = np_ttm / eq_me; g = M1.G
    reinv = min(max(g / roe, 0.0), 0.8)
    v_short = np_ttm * (1 - KTPL_K) * (1 - reinv) / (r - g) * 1e9 / M1.SH
    return dict(np_ttm_parent_bn=np_ttm, roe=roe, reinv_g_over_roe=reinv, v_short=v_short,
                note='proxy TTM (khong du 3 nam TTM trong src); da tru trich KTPL 6,07%; chi noi bo, khong vao tam/so')


if __name__ == '__main__':
    # ---- CONTROL: tai lap r3b o ASOF goc (04/11) ----
    C.ASOF = ASOF_R3B
    r_r3b = C.r_now()
    r3j = json.load(open(os.path.join(BASE, 'model_r3_out.json')))
    v3, w3 = M3B.grid(M3B.CFG3); assert abs(mean(v3, w3) - r3j['center_pre']) < 1e-6, 'r3 headline khong tai lap'
    vb, wb = M3B.grid(CFG3B); r3b_center = mean(vb, wb)
    vb2, wb2 = grid(CFG3B); assert abs(mean(vb2, wb2) - r3b_center) < 1e-6, 'grid r4 != grid r3b voi cfg r3b'
    control = dict(asof=ASOF_R3B, r=r_r3b, r3_center_repro=mean(v3, w3), r3_center_json=r3j['center_pre'], r3b_center=r3b_center,
                   r3b_p=summ(vb, wb))
    # ---- r4 @ as-of 29/11 ----
    C.ASOF = ASOF_R4
    info = C.anchor_info(); r0 = info['r']
    steps = [('r3b @ ASOF 04/11 (control)', None, r3b_center),
             ('s1 r @ 29/11 (lai huy dong 7,40% = neo => r 13,5%)', CFG3B, None),
             ('s2 tru dong trich quy KTPL 6,07% LNST (TM20, dinh chinh L13)', CFG4, None)]
    bridge, prev = [], None
    for nm, c, x in steps:
        if x is None:
            v, w = grid(c); x = mean(v, w)
        bridge.append(dict(step=nm, center=x, delta=None if prev is None else x - prev)); prev = x
    vals, wts = grid(CFG4); head = summ(vals, wts)
    cp = value_ps('coso', 'dung', 'huu_han_4q', 'so_sach', 1.0, r0, CFG4)
    par = {k: dict(desc=d, **summ(*grid(c))) for k, (d, c) in VARIANTS.items()}
    par['legal_axis'] = dict(desc='CO truc phap ly haircut tien rong 3/9/29% (w 0,2/0,5/0,3) — WARNING, ngoai base', **summ(*grid(CFG4, legal=True)))
    rs = {f'{bp:+d}bp': mean(*grid(CFG4, r_fixed=C.r_now(shift=bp / 1e4))) for bp in (-100, -50, 50, 100)}
    rs_beta05 = {f'{bp:+d}bp': mean(*grid(CFG4, r_fixed=C.r_now(beta=0.5, shift=bp / 1e4))) for bp in (-100, 100)}
    band = {f'Ke{k:.1%}': mean(*grid(CFG4, r_fixed=k)) for k in (0.123, 0.134, 0.105, 0.14)}
    band['Ke13.5%_fixed'] = mean(*grid(CFG4, r_fixed=r0))
    e15 = dict(value=band['Ke12.3%'], vs_center_pct=band['Ke12.3%'] / head['center'] - 1)
    d3_ps = {f'{b}bn': -b * (1 - M1.S_EQ) * 1e9 / M1.SH for b in (100, 500, 1000)}
    prov_ps = {p: -M3.prov_pv(p, r0, CFG4) * (1 - KTPL_K) * (1 - M1.S_NP) * 1e9 / M1.SH for p in MR2.PROV}
    branch = {o: mean(*grid(dict(CFG4, w_ore=wo))) for o, wo in (('dung', 0.0), ('molai', 1.0))}
    v6 = v6_internal(r0); v6['v_long'] = head['center']
    import math; v6['D'] = abs(math.log(v6['v_short'] / v6['v_long'])); v6['flag'] = 'D>ln3' if v6['D'] > math.log(3) else ('D>ln2' if v6['D'] > math.log(2) else 'none')
    parts = dict(net_cash_bn=M1.CASH_DEP - M1.DEBT, prov_bn=M1.PROV, fund_ktpl_bn=M1.FUND_KTPL, ns_cip_bn=M1.NS_CIP, s_np=M1.S_NP, s_eq=M1.S_EQ,
                 t_near=M1.T_NEAR, ktpl_k=KTPL_K, other_ps=(M1.CASH_DEP - M1.DEBT - M1.PROV - M1.FUND_KTPL + M1.NS_CIP) * (1 - M1.S_EQ) * 1e9 / M1.SH,
                 shares=M1.SH, shares_outstanding_ex_treasury=379_778_413)
    out = dict(ticker='DGC', round='4', asof=ASOF_R4, data_cutoff='2026-09-30', r=r0, r_info=info, cfg=CFG4, headline=head, center_param=cp,
               control_r3b=control, bridge=bridge, parallel=par, r_sens=rs, r_sens_beta05=rs_beta05, ke_band=band, e15=e15,
               d3_ps=d3_ps, prov_axis_ps=prov_ps, ore_branch=branch, parts=parts, outcomes_vals=vals, outcomes_wts=wts,
               v6_internal=v6,
               grid_desc='nhu r3b (kich ban 0,25/0,5/0,25 x khai truong dung/mo lai 0,5/0,5 cach B x du phong 1/3 x NS -500/0/+500 x m 0,8..1,2 x r +-50bp); n=810; core x (1 - 6,07% trich KTPL)')
    json.dump(out, open(os.path.join(HERE, 'model_r4_out.json'), 'w'), indent=1, ensure_ascii=False)
    R = lambda x: round(x)
    print(json.dumps(dict(r=r0, dep=info['dep_asof'], control={k: (R(v) if isinstance(v, float) and v > 1 else v) for k, v in control.items() if k != 'r3b_p'},
                          r3b_p={k: R(v) for k, v in control['r3b_p'].items()},
                          bridge=[(b['step'], R(b['center']), None if b['delta'] is None else R(b['delta'])) for b in bridge],
                          head={k: R(v) for k, v in head.items()}, cp=R(cp), branch={k: R(v) for k, v in branch.items()},
                          par={k: (R(x['center']), R(x['p10']), R(x['p90'])) for k, x in par.items()}, rs={k: R(v) for k, v in rs.items()},
                          rs_b05={k: R(v) for k, v in rs_beta05.items()}, band={k: R(v) for k, v in band.items()}, e15=(R(e15['value']), round(e15['vs_center_pct'] * 100, 2)),
                          d3={k: R(v) for k, v in d3_ps.items()}, prov={k: R(v) for k, v in prov_ps.items()},
                          v6={k: (round(v, 4) if isinstance(v, float) else v) for k, v in v6.items()}), ensure_ascii=False))
