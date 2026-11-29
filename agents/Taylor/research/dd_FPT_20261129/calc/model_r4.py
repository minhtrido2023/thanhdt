"""FPT r4 (as-of 29/11/2026, moc du lieu BCTC HN Q3/2026) — cap nhat r3 (khoa 09/11/2026). MU GIA.
Import NGUYEN goi base_r3 (fpt_r3_core.py, common.py) — KHONG sua. Don vi ty dong; ket qua d/cp TRUOC chiet khau thanh khoan.
Chay: DD_R_ASOF=2026-11-29 /usr/bin/python3 calc/model_r4.py  -> calc/model_r4_out.json
"""
import os, sys, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
os.environ.setdefault('DD_R_ASOF', '2026-11-29')
sys.path.insert(0, os.path.join(HERE, 'base_r3'))
import fpt_r3_core as C          # noqa: E402
import common                     # noqa: E402

ROOT = os.path.dirname(HERE)
MV = json.load(open(os.path.join(ROOT, 'inputs', 'assoc_mv_20261127.json')))

# ---------------- du kien r4 (bac A/B) ----------------
FOX_27 = MV['FOX']['stake_value_bn']          # 18.215,2 — FTEL 45,66% @ 27/11 (cum quyen co tuc 2.000d + thuong 100:15, chot 10/12)
FRT_27 = MV['FRT']['stake_value_bn']          # 12.150,2 — FRT 46,54% @ 27/11
DIV_PAY = 1.0 * C.SH                          # A4/ITEMS#4: 1.000 d/cp x 1.885.727.648 = 1.885,7 ty; GDKHQ 27/11, tra 10/12 [NQ HDQT 02.10-2026 p02]
KTPL_BAL = 1476.946474828                     # ITEMS#2: ma 323 30/09/2026 [Q3HN p05]
K_KTPL = 510.167707669 / 9376.127629501       # ITEMS#2: trich 2025 (tai cty con, gom FTEL) / LNST me 2025 = 5,44% (can tren) [AGM p36; Q3HN p43]
Q4A_R4 = 403.9 + 134.7 + 135.3                # ITEMS#5 (bac B): FTEL + FRT + LK khac Q4/25 = 673,9 (thay 600)
CIP_OTHER = 371.099447553                     # ITEMS#8: "Cac cong trinh khac" XDCB [Q3HN p37] — V4a NPV0 theo so
P0 = 10.0                                     # menh gia ESOP 10.000 d/cp = 0,01 ty d/cp -> dung don vi ty/trieu cp: 10.000 d = 10 (ty/trieu cp)
# ESOP da duyet con lai [AGM p07 (L3+ 2026-2028: <=0,5%/nam, dot 2027/2028/2029); NQAGM p11 (QLCC 2026-2030, 5 dot, muc thuc 2026 0,135% E0519 p05)]
# thoi diem: phat hanh sau BCTC kiem toan (~thang 6) => t = 0,55 + i nam tu 29/11/2026
ESOP_APPROVED = [(0.55, 0.005), (1.55, 0.005), (2.55, 0.005)] + [(0.55 + i, 0.00135) for i in range(4)]
# nhanh GIA HAN (bac B, lich su gia han lien tuc 2023-2025 -> 2026-2028): L3+ 0,5%/nam tu 2030, QLCC 0,135%/nam tu 2031, vo han (cat 300 nam, hoi tu)
ESOP_EXT = [(3.55 + i, 0.005) for i in range(300)] + [(4.55 + i, 0.00135) for i in range(300)]
W_ESOP_EXT = 0.5                              # trong so nhanh gia han (B: co lich su gia han, nhung quy mo/thoi han vo han khong co van ban)
ROIC5Y = 0.177                                # r3 (chi do nhay chan RONIC 5 nam)
DEP_R4 = common.anchor_info()


def esop_list(ext):
    return ESOP_APPROVED + (ESOP_EXT if ext else [])


def dilute(E, ke, gps, ext):
    """Chuyen giao gia tri ESOP phat hanh o menh gia P0. Moi dot t: n_t = s_t x N_(t-) co phieu moi, cong ty thu P0*n_t,
    nguoi nhan duoc n_t*(V_t - P0), voi V_t = V0*(1+gps)^t (gia tri/cp tang theo g dai han). Giai diem bat dong:
      V0*N0 = E - sum_t n_t*(V0*(1+gps)^t - P0)/(1+ke)^t
      => V0 = (E + P0*sum n_t d_t) / (N0 + sum n_t (1+gps)^t d_t),  d_t = (1+ke)^-t.
    E = gia tri von chu (ty), N0 = SH (trieu cp). Tra ve d/cp."""
    N, cum = C.SH, 1.0
    num, den = E, C.SH
    for t, s in sorted(esop_list(ext)):
        n = s * C.SH * cum; cum *= 1 + s
        d = (1 + ke) ** -t
        num += P0 * n * d; den += n * (1 + gps) ** t * d
    return num / den * 1e3


def nopat_pv_full(base, g1, gT, ke, n=5):
    """PV NOPAT KHONG tai dau tu (conv = 1 moi nam va terminal), cung chiet khau va g voi dcf()."""
    pv, e = 0.0, base
    for t in range(1, n + 1):
        e *= 1 + g1; pv += e / (1 + ke) ** t
    return pv + e * (1 + gT) / (ke - gT) / (1 + ke) ** n


DEFAULT = dict(fox=C.R3_FOX, frt=C.R3_FRT, div=0.0, ktpl_bal=0.0, k=0.0, esop=False, q4a=600.0, cip_other=0.0,
               cap=None, adv=0.0, capex_c=0.0, g1_override=None)
STEPS = [
    ('s1', 'r tai 29/11 (V1)', {}),
    ('s2', 'Gia tri phan so huu FTEL/FRT 27/11', dict(fox=FOX_27, frt=FRT_27)),
    ('s3', 'A4 co tuc 1.000 d (GDKHQ 27/11) tru tien rong', dict(div=DIV_PAY)),
    ('s4', 'Tru so du quy KTPL 1.476,9', dict(ktpl_bal=KTPL_BAL)),
    ('s5', 'Trich KTPL hang nam k x PV(NOPAT khong tai dau tu)', dict(k=K_KTPL)),
    ('s6', 'ESOP da duyet (base) + nhanh gia han w=0,5', dict(esop=True)),
    ('s7', 'Lai lien ket Q4/25 673,9 thay 600 (B)', dict(q4a=Q4A_R4)),
    ('s8', 'XDCB khac 371,1 theo so (V4a)', dict(cip_other=CIP_OTHER)),
]
R4 = dict(DEFAULT)
for _, _, d in STEPS: R4.update(d)


def value(r, scen, dconv, dg, frt_d, oth, cfg, ext=False):
    g1, cv, gT = C.SC[scen]
    if cfg['g1_override'] and scen in cfg['g1_override']: g1 = cfg['g1_override'][scen]
    gT = gT + dg
    c = cv + dconv
    if cfg['cap'] is not None: c = min(c, 1 - g1 / cfg['cap'])
    base = C.core_op(cfg['q4a'])
    v = C.dcf(base, g1, max(c, 0.10), gT, r)
    v -= cfg['k'] * nopat_pv_full(base, g1, gT, r)
    E = (v + cfg['fox'] + cfg['frt'] * (1 + frt_d) + C.OTHER_ASSOC_BOOK + C.INV_OTHER + C.CIP_EDU + cfg['cip_other']
         + C.NC - C.NCI - cfg['div'] - cfg['ktpl_bal'] - cfg['adv'] - cfg['capex_c'])
    E += oth * C.SH / 1e3                       # truc LK khac/TPB-FTS (d/cp) dua ve ty truoc pha loang
    if not cfg['esop']:
        return E / C.SH * 1e3
    return dilute(E, r, gT, ext)


def grid(r, cfg, w_ext=W_ESOP_EXT, w=C.W):
    vals, wts = [], []
    branches = [(False, 1 - w_ext), (True, w_ext)] if cfg['esop'] else [(False, 1.0)]
    for s, ws in w.items():
        for dc in C.DCV:
            for dg in C.DG:
                for fd, wf in C.FRT_AX:
                    for o, wo in C.OTH_AX:
                        for ext, we in branches:
                            if we == 0: continue
                            vals.append(value(r, s, dc, dg, fd, o, cfg, ext)); wts.append(ws * 0.2 / 3 * wf * wo * we)
    return np.array(vals), np.array(wts)


def S(r, cfg=None, **kw):
    c = dict(R4 if cfg is None else cfg); c.update({k: v for k, v in kw.items() if k in DEFAULT})
    g = {k: v for k, v in kw.items() if k in ('w_ext', 'w')}
    s = C.summ(*grid(r, c, **g))
    return {k: (round(v, 2) if isinstance(v, float) else v) for k, v in s.items()}


def central(r, cfg, ext_w=W_ESOP_EXT):
    """Tham so trung tam: CO_SO, dconv 0, dg 0, FRT 0, oth 0 (trung binh nhanh ESOP)."""
    a = value(r, 'CO_SO', 0, 0, 0, 0, cfg, False)
    if not cfg['esop']: return a
    return (1 - ext_w) * a + ext_w * value(r, 'CO_SO', 0, 0, 0, 0, cfg, True)


def main():
    out = {}
    ctrl = C.control()
    r = DEP_R4['r']
    out['control_r3'] = dict(center=round(ctrl['center'], 2), p10=round(ctrl['p10'], 2), p90=round(ctrl['p90'], 2),
                             note='fpt_r3_core.control() assert tam r3 truoc CK 57.419,98 @ r 13,5%, FOX/FRT r3')
    out['r'] = dict(r=r, **{k: v for k, v in DEP_R4.items() if k != 'r'},
                    effective_detail=dict(big4_12m_pct=6.8, big4_last_update='2026-11-16', cctg_12m_pct=7.4, cctg_date='2026-11-02',
                                          rule='deposit_rate_vn.effective_deposit_rate = max(Big-4 12M, CCTG 12M)'))
    # cau noi
    cfg, prev = dict(DEFAULT), S(0.135, DEFAULT)
    br = [dict(step='s0', desc='Control r3 tai lap (r 13,5%)', center=prev['center'], delta=0.0)]
    for sid, desc, d in STEPS:
        cfg.update(d) if sid != 's1' else None
        cur = S(r, cfg)
        br.append(dict(step=sid, desc=desc, center=cur['center'], delta=round(cur['center'] - prev['center'], 2),
                       p10=cur['p10'], p50=cur['p50'], p90=cur['p90'])); prev = cur
    out['bridge'] = br
    base = S(r); out['r4'] = base
    out['r4_central_params'] = round(central(r, R4), 2)
    out['esop_branches'] = dict(no_ext=S(r, w_ext=0.0)['center'], ext=S(r, w_ext=1.0)['center'], w_ext=W_ESOP_EXT,
                                central_no_ext=round(value(r, 'CO_SO', 0, 0, 0, 0, R4, False), 2),
                                central_ext=round(value(r, 'CO_SO', 0, 0, 0, 0, R4, True), 2),
                                approved_only_vs_no_esop=round(value(r, 'CO_SO', 0, 0, 0, 0, R4, False) - value(r, 'CO_SO', 0, 0, 0, 0, dict(R4, esop=False)), 2))
    out['ktpl_flow_central'] = round(central(r, R4) - central(r, dict(R4, k=0.0)), 2)
    # r: do nhay
    sens = {}
    for beta in (1.0, 0.5):
        for bp in (-100, -50, 50, 100):
            rr = common.r_now(beta=beta, shift=bp / 1e4)
            sens[f'beta{beta}_{bp:+d}bp'] = dict(r=round(rr, 5), center=S(rr)['center'])
    out['r_sens'] = sens
    out['ke_band'] = {f'{k:.3f}': S(k)['center'] for k in (0.105, 0.123, 0.134, 0.135, 0.14)}
    e15 = out['ke_band']['0.123']
    vn0 = f"{e15:,.0f}".replace(',', '.'); pct = f"{(e15 / base['center'] - 1) * 100:+.1f}".replace('.', ',')
    out['E15'] = f"Tâm @ Ke 12,3% (cùng mô hình, chỉ đổi r): {vn0} đ/cp ({pct}% so với tâm base)"
    # do nhay bac C / song song (ngoai base)
    par = {
        'cap_ronic5y_roic17.7': S(r, cap=ROIC5Y),
        'cap_ronic5y_ke': S(r, cap=r),
        'tru_tien_khach_ung_truoc_2370': S(r, adv=C.ADV_CUST),
        'tru_312_319_337_3199.3': S(r, adv=761.185251149 + 2164.614328538 + 273.47850612),
        'k_ktpl_half_2.72pct': S(r, k=K_KTPL / 2),
        'k_ktpl_0': S(r, k=0.0),
        'q4a_600': S(r, q4a=600.0), 'q4a_740': S(r, q4a=740.0),
        'capex_tuan_thu_100': S(r, capex_c=100.0), 'capex_tuan_thu_500': S(r, capex_c=500.0), 'capex_tuan_thu_1000': S(r, capex_c=1000.0),
        'g1_coso_12pct': S(r, g1_override={'CO_SO': 0.12}), 'g1_coso_6pct': S(r, g1_override={'CO_SO': 0.06}),
        'g1_all_+3pp': S(r, g1_override={k: v[0] + 0.03 for k, v in C.SC.items()}),
        'esop_ext_w0': S(r, w_ext=0.0), 'esop_ext_w1': S(r, w_ext=1.0),
        'w_0.35_0.45_0.20': S(r, w={'XAU': 0.35, 'CO_SO': 0.45, 'TOT': 0.20}),
        'w_0.20_0.45_0.35': S(r, w={'XAU': 0.20, 'CO_SO': 0.45, 'TOT': 0.35}),
    }
    out['parallel'] = {k: dict(center=v['center'], p10=v['p10'], p90=v['p90'], d_vs_base=round(v['center'] - base['center'], 2)) for k, v in par.items()}
    # thanh phan gia tri tai tham so trung tam (d/cp, truoc ESOP)
    g1, cv, gT = C.SC['CO_SO']; b = C.core_op(Q4A_R4)
    comp = dict(core_dcf=C.dcf(b, g1, cv, gT, r), ktpl_flow=-K_KTPL * nopat_pv_full(b, g1, gT, r), fox=FOX_27, frt=FRT_27,
                other_assoc_book=C.OTHER_ASSOC_BOOK, tpb_fts_cost=C.INV_OTHER, cip_edu=C.CIP_EDU, cip_other=CIP_OTHER,
                net_cash=C.NC, nci=-C.NCI, div_payable=-DIV_PAY, ktpl_balance=-KTPL_BAL)
    out['components_central_dps'] = {k: round(v / C.SH * 1e3, 1) for k, v in comp.items()}
    out['core_op_ttm'] = round(b, 2)
    # V6 noi bo (chi hien thi, KHONG vao tam): V_ngan = LNST loi chuan hoa x (1 - g/ROE)/(r-g); V_dai = tam DCF
    gT0 = C.SC['CO_SO'][2]; reinv = min(max(gT0 / ROIC5Y, 0), 0.8)
    v_core_short = b * (1 + gT0) * (1 - reinv) * (1 - K_KTPL) / (r - gT0)
    E_short = v_core_short + FOX_27 + FRT_27 + C.OTHER_ASSOC_BOOK + C.INV_OTHER + C.CIP_EDU + CIP_OTHER + C.NC - C.NCI - DIV_PAY - KTPL_BAL
    v_s = dilute(E_short, r, gT0, False); v_l = base['center']
    out['v6_internal'] = dict(V_ngan=round(v_s, 1), V_dai=round(v_l, 1), D=round(abs(np.log(v_s / v_l)), 4),
                              note='CHI HIEN THI NOI BO. V_ngan: LNST loi TTM (9T26 + Q4/25, tru LK & lai tien gui rong) x (1+g) x (1 - g/ROIC5Y 17,7%) x (1-k) / (r-g), '
                                   'g 4%, + cung cac khoan SOTP, ESOP da duyet; nen LNST la TTM 1 ky (khong co trung vi 3 nam pham vi moi) => xap xi. C4: khong tinh (khong co CFO 3 nam pham vi moi).')
    out['inputs'] = dict(FOX_27=FOX_27, FRT_27=FRT_27, DIV_PAY=round(DIV_PAY, 4), KTPL_BAL=KTPL_BAL, K_KTPL=round(K_KTPL, 6), Q4A_R4=Q4A_R4,
                         CIP_OTHER=CIP_OTHER, ESOP_APPROVED=ESOP_APPROVED, W_ESOP_EXT=W_ESOP_EXT, SH=C.SH, NC=C.NC)
    json.dump(out, open(os.path.join(HERE, 'model_r4_out.json'), 'w'), ensure_ascii=False, indent=1)
    return out


if __name__ == '__main__':
    o = main()
    print(json.dumps({k: o[k] for k in ('control_r3', 'bridge', 'r4', 'r4_central_params', 'esop_branches', 'ktpl_flow_central', 'E15')}, ensure_ascii=False, indent=1))
