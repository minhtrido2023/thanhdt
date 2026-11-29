"""DGC r5 (job Taylor_20261129_150122, user duyet 'bat dau' 29/11 22:00 ICT). KHONG sua file r4/r4b/base_r3b: import tu ../calc.
Muc tieu: dung lai doanh thu 2027-28 tu duoi len theo dong san pham, Nghi Son thanh dong rieng (DCF, bo cong so sach XDCB cho phan da mo hinh),
bien gop + SG&A xet lai dong thoi voi doanh thu (khong giu gia von co dinh 7.452 = COGS_R2 cua model_r3.py).
Cong tac (cfg): rev5 (doanh thu moi) · gm ('R2pct' = giu % bien R2 cu, gia von co gian theo DT | 'line9T' = bien theo dong neo 9T/2026 bo du phong | 'lineQ3')
                sga ('fixed' 520 | 'pct' 5,67% DT) · ns_dcf (Nghi Son DCF hieu chinh NPV=0 thay so sach 1.408,8).
Tat ca tat => tai lap r4b 40.445,61 truoc CK / 40.127 sau CK (assert).
Chay: DD_R_ASOF=2026-11-29 $DNA_PYEXE model_r5.py -> model_r5_out.json. Gia dinh + nguon: assumptions_r5.json. KHONG doc gia co phieu."""
import itertools, json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
CALC = os.path.join(os.path.dirname(HERE), 'calc')
sys.path.insert(0, CALC)
os.environ.setdefault('DD_R_ASOF', '2026-11-29')
import model_r4b as B                      # noqa: E402  (import model_r4 -> base_r3b; khong ghi file khi import)
M4 = B.M4
M3B, M3, M1, MR2, R2, C = M4.M3B, M4.M3, M4.M1, M4.MR2, M4.R2, M4.C
A = json.load(open(os.path.join(HERE, 'assumptions_r5.json')))
LIQ = json.load(open(os.path.join(os.path.dirname(HERE), 'post_lock', 'liq_post_out.json')))
CK = LIQ['sigma250'] * math.sqrt(5e9 / LIQ['adv250'])           # = 0,79% (cung cong thuc post_lock/liq_post.py)

FX = A['fx_vnd_usd']['v']
def bn(kt, usd):
    return kt * usd * FX / 1e6
SPOT = A['p4_spot_cny_quarterly']; Q2L = A['q2_2026_by_line']
def p4px(q):
    return Q2L['p4_usd'] * SPOT[q] / SPOT['2026Q2']
P4_NOW = p4px('2026Q4_to_1127')

# ---------------- 9T/2026: tach theo dong (Q2 do DSC; Q1/Q3 [UL], 'khac' = phan du) ----------------
QA = A['quarters_2026']; QS = A['q1_q3_split_UL']
def split_quarter(q):
    if q == 'Q2':
        p4, tpa = Q2L['p4_bn'], Q2L['tpa_bn']
    else:
        p4 = bn(QS[q]['p4_kt'], p4px('2026' + q)); tpa = bn(QS[q]['tpa_kt'], QS[q]['tpa_usd'])
    return dict(p4=p4, tpa=tpa, other=QA['rev'][q] - p4 - tpa, rev=QA['rev'][q], gp_ex=QA['gp'][q] + QA['prov_in_cogs'][q])
SPLIT = {q: split_quarter(q) for q in ('Q1', 'Q2', 'Q3')}
PT9 = sum(SPLIT[q]['p4'] + SPLIT[q]['tpa'] for q in SPLIT); OTH9 = sum(SPLIT[q]['other'] for q in SPLIT)
GP9_EX = QA['gp_9t'] + 200.0
SGA_R = QA['sga_9t'] / QA['rev_9t']


def gm_pt(gm_oth, anchor='9T'):
    if anchor == 'Q3':
        s = SPLIT['Q3']; return (s['gp_ex'] - gm_oth * s['other']) / (s['p4'] + s['tpa'])
    return (GP9_EX - gm_oth * OTH9) / PT9


# ---------------- doanh thu 2027-28 theo dong ----------------
REV = {'coso': dict(p4_kt=52.0, p4_usd=P4_NOW, tpa_kt=68.0, tpa_usd=1140.0, other=1700.0),
       'xau': dict(p4_kt=50.0, p4_usd=3950.0, tpa_kt=66.0, tpa_usd=1080.0, other=1264.0),
       'tot': dict(p4_kt=54.0, p4_usd=4450.0, tpa_kt=70.0, tpa_usd=1200.0, other=2180.0)}


def rev_lines(s, cfg):
    d = dict(REV[s]); d.update(cfg.get('rev_over', {}).get(s, {}))
    return dict(p4=bn(d['p4_kt'], d['p4_usd']), tpa=bn(d['tpa_kt'], d['tpa_usd']), other=d['other'])


def gm_eff_old(s, y):
    return float(M3.F[(M3.KEY[s], y)]['gm_eff'])


def pnl(s, y, cfg):
    """(doanh thu loi, LN gop, SG&A, EBIT loi) — loi = khong gom Nghi Son, khong gom lai tien gui, bo du phong moi truong."""
    i = y - 2027
    if not cfg.get('rev5'):
        rev = float(M3.F[(M3.KEY[s], y)]['rev_core']); e = M3.ebit(s, y, cfg['basis']); return dict(rev=rev, gp=e + M3.OPEX[s], sga=M3.OPEX[s], ebit=e)
    L = rev_lines(s, cfg); rev = L['p4'] + L['tpa'] + L['other']
    if cfg['gm'] == 'R2pct':
        gp = (gm_eff_old(s, y) + M3.SH_R2[i]) * rev
    else:
        go = cfg.get('gm_oth', A['gm']['other_line_gm']['v'])
        gp = gm_pt(go, 'Q3' if cfg['gm'] == 'lineQ3' else '9T') * (L['p4'] + L['tpa']) + go * L['other'] + (gm_eff_old(s, y) - gm_eff_old('coso', 2027)) * rev
    sga = SGA_R * rev if cfg.get('sga') == 'pct' else M3.OPEX[s]
    return dict(rev=rev, gp=gp, sga=sga, ebit=gp - sga, **L)


# ---------------- Nghi Son ----------------
NS = A['nghi_son']
def ns_flows(cfg, c):
    R = NS['rev_full_100pct']['v']; u = cfg.get('ns_util', (NS['util']['2027'], NS['util']['2028'], NS['util']['steady']))
    revs = [R * x for x in u]
    def ebit(rv):
        return c * rv - NS['fixed_cash_cost']['v'] - NS['da']['v'] - NS['sga_ratio']['v'] * rv
    def nopat(e):
        return e - M1.T_TERM * max(e, 0.0)
    return revs, [ebit(x) for x in revs], [nopat(ebit(x)) for x in revs]


def ns_pv(r, cfg, c):
    revs, eb, npt = ns_flows(cfg, c); wc = NS['wc_ratio']['v']
    pv = -NS['capex_left'] / (1 + r) ** 0.125
    pv += (npt[0] - wc * revs[0]) / (1 + r) ** 0.75
    pv += (npt[1] - wc * (revs[1] - revs[0])) / (1 + r) ** 1.75
    pv += npt[2] * (1 - M1.G / r) / (r - M1.G) / (1 + r) ** 2.25 - wc * (revs[2] - revs[1]) / (1 + r) ** 2.75
    return pv


def calib_c(r, cfg):
    lo, hi = 0.0, 1.5
    for _ in range(200):
        mid = (lo + hi) / 2
        if ns_pv(r, cfg, mid) < M1.NS_CIP: lo = mid
        else: hi = mid
    return (lo + hi) / 2


# ---------------- dinh gia ----------------
def core5(s, o, m, r, cfg, ronic=None):
    u = M3B.ore_tab(cfg['ore_term'])[o]; ron = ronic if ronic is not None else (r if cfg['ronic'] == 'ke' else cfg['ronic'])
    reinv = 1 - M1.G / ron; t = M1.T_NEAR
    e27, e28 = pnl(s, 2027, cfg)['ebit'], pnl(s, 2028, cfg)['ebit']
    v = MR2.Q4_EX * m * (1 - t) / (1 + r) ** 0.125
    v += e27 * m * (1 - t) * reinv / (1 + r) ** 0.75
    v += (e28 * m + u['up28']) * (1 - t) * reinv / (1 + r) ** 1.75
    v += (e28 * m + u['up']) * (1 + M1.G) * (1 - M1.T_TERM) * reinv / (r - M1.G) / (1 + r) ** 2.25
    return v


def value_ps5(s, o, p, ns, m, r, cfg, legal_h=0.0):
    k = cfg.get('ktpl_k', 0.0)
    core = core5(s, o, m, r, cfg); core_nr = core5(s, o, m, r, cfg, ronic=1e18)
    if o == 'molai' and cfg.get('ore_finite_years'):
        f = M4.ore_finite_pv(r, cfg['ore_finite_years']); core += f; core_nr += f
    core = core - k * core_nr
    ns_term = ns_pv(r, cfg, cfg['ns_c']) if cfg.get('ns_dcf') else M1.NS_CIP
    other = (M1.CASH_DEP - M1.DEBT) * (1 - legal_h) - M1.PROV - M1.FUND_KTPL + MR2.NS[ns]['adj'] - cfg.get('d3_bn', 0.0) - k * cfg.get('dep_int_pv_bn', 0.0)
    eq = (core - M3.prov_pv(p, r, cfg)) * (1 - M1.S_NP) + other * (1 - M1.S_EQ) + ns_term * (1 - (0.0 if cfg.get('ns_full_own') else M1.S_EQ))
    return eq * 1e9 / M1.SH


def grid5(cfg, legal=False, r_fixed=None):
    ws = dict(zip(('xau', 'coso', 'tot'), cfg['w_scn']))
    ore = {'dung': 1 - cfg['w_ore'], 'molai': cfg['w_ore']}
    prov = cfg.get('prov_w') or {kk: v['w'] for kk, v in MR2.PROV.items()}
    lg = MR2.LEGAL if legal else {'none': dict(w=1.0, h=0.0)}
    rp = R2.r_points() if r_fixed is None else [(r_fixed, 1.0, None)]
    vals, wts = [], []
    for s, (o, wo), (p, pw), (n, nc), m, (r, rw, _), (l, lc) in itertools.product(ws, ore.items(), prov.items(), MR2.NS.items(), M1.MULTS, rp, lg.items()):
        if wo == 0 or pw == 0:
            continue
        vals.append(value_ps5(s, o, p, n, m, r, cfg, lc['h'])); wts.append(ws[s] * wo * pw * nc['w'] / len(M1.MULTS) * rw * lc['w'])
    return vals, wts


mean = M3.mean
def summ(v, w):
    q = M4.WP.wpct(v, w); c = mean(v, w)
    return dict(center_pre=c, p10_pre=q[0.1], p50_pre=q[0.5], p90_pre=q[0.9], center=c * (1 - CK), p10=q[0.1] * (1 - CK), p50=q[0.5] * (1 - CK), p90=q[0.9] * (1 - CK), n=len(v))


R0 = C.r_now()
OFF = dict(B.CFG, rev5=False, gm='R2pct', sga='fixed', ns_dcf=False, ns_c=None)
S1 = dict(OFF, rev5=True)
S2 = dict(S1, gm='line9T')
S3 = dict(S2, sga='pct')
NS_C = calib_c(R0, S3)
CFG5 = dict(S3, ns_dcf=True, ns_c=NS_C)


def cx(**kw):
    c = dict(CFG5); c.update(kw); return c


def ns_c_margin(margin, cfg=None):
    """c sao cho bien EBIT on dinh = margin (do nhay theo CSV)."""
    R = NS['rev_full_100pct']['v'] * (cfg or CFG5).get('ns_util', (0, 0, NS['util']['steady']))[2]
    return (margin * R + NS['fixed_cash_cost']['v'] + NS['da']['v'] + NS['sga_ratio']['v'] * R) / R


def year_table(cfg, c_ns):
    """Bang 2025A / 2026E / 2027 / 2028 (kich ban co so) — doanh thu theo dong, LN gop, EBIT, LNST chi dan."""
    a = A['actual_2025_by_line']
    ore_chain = sum(a[k] for k in ('dap', 'map', 'phan_lan', 'npk', 'dcp', 'mcp', 'wpa'))
    non_ore = a['total'] - a['p4'] - a['tpa_h3po4_85'] - ore_chain
    go = cfg.get('gm_oth', A['gm']['other_line_gm']['v']); gpt = gm_pt(go)
    q4 = dict(p4=bn(13.0, P4_NOW), tpa=bn(17.2, 1140.0), other=SPLIT['Q3']['other'])
    q4['rev'] = q4['p4'] + q4['tpa'] + q4['other']; q4['gp_ex'] = gpt * (q4['p4'] + q4['tpa']) + go * q4['other']; q4['sga'] = SGA_R * q4['rev']
    fin_q4 = M1.CASH_DEP * 0.0662 / 4 - 10.0                              # [UL] lai tien gui ~6,62%/nam (9T do) - lai vay
    y26 = dict(p4=sum(SPLIT[q]['p4'] for q in SPLIT) + q4['p4'], tpa=sum(SPLIT[q]['tpa'] for q in SPLIT) + q4['tpa'],
               other=OTH9 + q4['other'], ns=0.0)
    y26['rev'] = QA['rev_9t'] + q4['rev']; y26['gp_ex_prov'] = GP9_EX + q4['gp_ex']; y26['sga'] = QA['sga_9t'] + q4['sga']
    y26['ebit_ex_prov'] = y26['gp_ex_prov'] - y26['sga']
    y26['np_cons_indicative_ex_q4prov'] = M1.NP_9T + (q4['gp_ex'] - q4['sga'] + fin_q4) * (1 - M1.T_NEAR)
    y26['np_cons_indicative_q4prov100'] = y26['np_cons_indicative_ex_q4prov'] - 100 * (1 - 0.0)
    out = {'2025A': dict(p4=a['p4'], tpa=a['tpa_h3po4_85'], other=ore_chain + non_ore, other_ore_chain=ore_chain, other_non_ore=non_ore, ns=0.0, rev=a['total'],
                         np_cons=3153.0, note='LNST hop nhat 3.153 (BCTN 2025 tr.9)'),
           '2026E': dict(y26, q4e=q4, note='9T thuc (BCTC) + Q4E [UL]; 9T tach dong: Q2 DSC, Q1/Q3 [UL]')}
    revs, eb, npt = ns_flows(cfg, c_ns)
    cash27 = M1.CASH_DEP - NS['capex_left']
    for j, y in enumerate((2027, 2028)):
        p = pnl('coso', y, cfg)
        fin = cash27 * 0.0662 - M1.DEBT * 0.031                          # [UL] chi dan; dinh gia tinh tien nhu so du, KHONG dung dong nay
        np_ind = (p['ebit'] + eb[j] + fin) * (1 - M1.T_NEAR)
        out[str(y)] = dict(p4=p.get('p4'), tpa=p.get('tpa'), other=p.get('other'), core_rev=p['rev'], ns=revs[j], rev=p['rev'] + revs[j],
                           gp_core=p['gp'], gm_core=p['gp'] / p['rev'], sga_core=p['sga'], ebit_core=p['ebit'], ebit_ns=eb[j], fin_net_ind=fin,
                           np_cons_indicative_ex_prov=np_ind, np_cons_indicative_prov400=np_ind - 400 * (1 - 0.0),
                           xau_rev=pnl('xau', y, cfg)['rev'] + revs[j], tot_rev=pnl('tot', y, cfg)['rev'] + revs[j])
    return out


VARIANTS = {
    'gm_R2pct_all_else_r5': ('bien % R2 cu (19,5/20,7%) + doanh thu r5 + SG&A % + NS DCF (doi chieu: neu bien 9T khong ben)', cx(gm='R2pct')),
    'gm_lineQ3': ('bien neo Q3/2026 (quang nhap 100%, bo du phong 24,6%) thay 9T', cx(gm='lineQ3')),
    'gm_oth0': ('bien dong "khac" 0% (P4+TPA gánh toan bo LN gop 9T)', cx(gm_oth=0.0)),
    'gm_oth20': ('bien dong "khac" 20%', cx(gm_oth=0.20)),
    'p4_px_9t_avg': ('gia P4 co so = TB 9T thuc hien (Q1-Q3 theo spot) thay spot Q4', cx(rev_over={'coso': dict(p4_usd=sum(p4px('2026Q' + q) for q in '123') / 3)})),
    'p4_vol_48': ('san luong P4 co so 48 kt (-7,7%)', cx(rev_over={'coso': dict(p4_kt=48.0)})),
    'other_q2_only': ('dong "khac" co so = Q2 do x4 (1.264)', cx(rev_over={'coso': dict(other=1264.0)})),
    'ns_csv_margin12': ('Nghi Son bien EBIT on dinh 12% (neo CSV 10,8% LNST) thay NPV=0', cx(ns_c=ns_c_margin(0.12))),
    'ns_dsc_ramp': ('Nghi Son ramp DSC 30%/55%/80%, giu c hieu chinh', cx(ns_util=(0.30, 0.55, 0.80))),
    'ns_full_own': ('[LOI phat hien, KHONG ap] Nghi Son so huu 100% nhung bi nhan (1-S_EQ) tu r2', cx(ns_full_own=True)),
    'w_scn_r2': ('trong so kich ban 0,3/0,5/0,2', cx(w_scn=(0.3, 0.5, 0.2))),
    'ore_w0': ('mo lai khai truong w=0', cx(w_ore=0.0)),
    'prov_perp_certain': ('du phong lap vinh vien chac chan', cx(prov_w=dict(mot_lan=0.0, huu_han_4q=0.0, vinh_vien=1.0))),
    'ore_finite_5y': ('[C] mo lai + bien 1.000/nam ~5 nam (CTCK)', cx(ore_finite_years=5)),
}

if __name__ == '__main__':
    # ---- SELFCHECK: tat het thay doi => r4b ----
    v_ref, w_ref = M4.grid(B.CFG); ref = mean(v_ref, w_ref)
    v0, w0 = grid5(OFF); c0 = mean(v0, w0)
    assert abs(c0 - ref) < 1e-6 and abs(c0 - 40445.60970731516) < 1e-6, (c0, ref)
    assert all(abs(a - b) < 1e-6 for a, b in zip(v0, v_ref)), 'tung ket cuc khong khop r4b'
    assert round(c0 * (1 - CK)) == 40127, c0 * (1 - CK)
    assert abs(ns_pv(R0, CFG5, NS_C) - M1.NS_CIP) < 1e-6
    selfcheck = dict(r4b_center_pre=ref, r5_off_center_pre=c0, r5_off_center_after_ck=c0 * (1 - CK), ck=CK, n=len(v0), outcomes_identical=True, ok=True)
    # ---- cau noi ----
    steps = [('r4b (tat moi thay doi) = control', OFF),
             ('s1 doanh thu dung lai theo dong (P4 52kt x spot, TPA 68kt x 1.140, khac 1.700); gia von co gian theo DT o % bien R2 cu', S1),
             ('s2 bien gop theo dong neo 9T/2026 bo du phong (23,56%), khac 10% [UL]; thay % R2 (gia von Q3x4 co dinh)', S2),
             ('s3 SG&A = 5,67% DT (ty le 9T) thay 520 co dinh', S3),
             ('s4 Nghi Son: DCF rieng (DT ramp 40/65/80%, capex con 991,2, WC 15%), hieu chinh NPV=0 => thay so sach 1.408,8', CFG5)]
    bridge, prev = [], None
    for nm, c in steps:
        v, w = grid5(c); x = mean(v, w)
        bridge.append(dict(step=nm, center_pre=x, center=x * (1 - CK), delta_pre=None if prev is None else x - prev,
                           delta=None if prev is None else (x - prev) * (1 - CK))); prev = x
    vals, wts = grid5(CFG5); head = summ(vals, wts)
    par = {k: dict(desc=d, **summ(*grid5(c))) for k, (d, c) in VARIANTS.items()}
    par['legal_axis'] = dict(desc='truc phap ly haircut tien rong (WARNING, ngoai base)', **summ(*grid5(CFG5, legal=True)))
    rs = {f'{bp:+d}bp': mean(*grid5(CFG5, r_fixed=C.r_now(shift=bp / 1e4))) for bp in (-100, -50, 50, 100)}
    band = {f'Ke{k:.1%}': mean(*grid5(CFG5, r_fixed=k)) for k in (0.123, 0.134)}
    pnl_tab = {s: {y: pnl(s, y, CFG5) for y in (2027, 2028)} for s in REV}
    pnl_old = {s: {y: pnl(s, y, OFF) for y in (2027, 2028)} for s in REV}
    revs, eb, npt = ns_flows(CFG5, NS_C); Rss = NS['rev_full_100pct']['v'] * NS['util']['steady']
    ns_info = dict(c_calibrated=NS_C, steady_rev=Rss, ebit=dict(zip(('2027', '2028', 'steady'), eb)), rev=dict(zip(('2027', '2028', 'steady'), revs)),
                   steady_ebit_margin=eb[2] / Rss, steady_roic_on_2400=npt[2] / 2400.0, pv_at_r0=ns_pv(R0, CFG5, NS_C),
                   pv_csv12=ns_pv(R0, CFG5, ns_c_margin(0.12)), c_csv12=ns_c_margin(0.12))
    calib = dict(split_9t=SPLIT, pt_9t=PT9, other_9t=OTH9, gp_9t_ex_prov=GP9_EX, gm_9t_ex_prov=GP9_EX / QA['rev_9t'], gm_pt=gm_pt(0.10), gm_pt_q3=gm_pt(0.10, 'Q3'),
                 sga_ratio=SGA_R, p4_now_usd=P4_NOW, p4_q1=p4px('2026Q1'), p4_q3=p4px('2026Q3'),
                 old_cogs_r2=M3.COGS_R2, old_sh_r2=M3.SH_R2, q3_runrate_rev=QA['rev']['Q3'] * 4, q3_runrate_gp_ex=(QA['gp']['Q3'] + 100) * 4)
    years = year_table(CFG5, NS_C)
    out = dict(ticker='DGC', round='5', job='Taylor_20261129_150122', asof=C.ASOF, r=R0, ck=CK, selfcheck=selfcheck, headline=head, bridge=bridge,
               parallel=par, r_sens_pre=rs, ke_band_pre=band, pnl_r5=pnl_tab, pnl_r4b=pnl_old, nghi_son=ns_info, calib=calib, years=years,
               cfg={k: v for k, v in CFG5.items() if k != 'rev_over'}, outcomes_vals=vals, outcomes_wts=wts)
    json.dump(out, open(os.path.join(HERE, 'model_r5_out.json'), 'w'), indent=1, ensure_ascii=False, default=float)
    R = lambda x: None if x is None else round(x)
    print(json.dumps(dict(selfcheck={k: (R(v) if isinstance(v, float) and v > 1 else v) for k, v in selfcheck.items()},
                          bridge=[(b['step'][:60], R(b['center_pre']), R(b['center']), R(b['delta'])) for b in bridge],
                          head={k: R(v) for k, v in head.items()}, par={k: (R(x['center']), R(x['p10']), R(x['p90'])) for k, x in par.items()},
                          rs={k: R(v) for k, v in rs.items()}, band={k: R(v) for k, v in band.items()},
                          pnl={s: {y: {k: R(v) for k, v in d.items()} for y, d in t.items()} for s, t in pnl_tab.items()},
                          pnl_old={s: {y: {k: R(v) for k, v in d.items()} for y, d in t.items()} for s, t in pnl_old.items()},
                          ns={k: (round(v, 4) if isinstance(v, float) and abs(v) < 2 else (R(v) if isinstance(v, float) else {a: R(b) for a, b in v.items()})) for k, v in ns_info.items()},
                          calib={k: v for k, v in calib.items() if k != 'split_9t'}, split={q: {k: R(v) for k, v in d.items()} for q, d in SPLIT.items()},
                          years={y: {k: (R(v) if isinstance(v, (int, float)) and abs(v) > 2 else v) for k, v in d.items() if k != 'q4e'} for y, d in years.items()}),
                     ensure_ascii=False, default=str))
