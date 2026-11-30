"""FPT r4b — AP DINH CHINH skeptic r1 (DD_GENERAL, model_integrity CONFIRMED / disclosure MEDIUM, 29/11 14:43) len model_r4
(import, KHONG sua model_r4.py / base_r3). Lam SAU khoa r4 (14:41) => day la rev moi co ly do, khong phai sua vi thay gia.
 c1 [A] "Dau tu vao don vi khac - Cac khoan khac" gia tri ghi so 1.419,15 ty (Q3HN TM6c p33; notes_q3 dong 278) bi bo sot -> cong theo so.
 c2 [A, phuong phap] Lech thoi diem: tien rong/no la so 30/09, co tuc chi sau 30/09 da tru, nhung gia tri loi DCF tinh tai 30/09
    -> doi moc gia tri loi (DCF - trich KTPL) ve 29/11: x (1+r)^(60/365).
 c3 [A] Du phong phai tra ma 322 + 343 = 289,58 + 503,78 = 793,36 ty (Q3HN p05): nghia vu da ghi so tu chi phi QUA KHU,
    tien se chi ra, khong nam trong NOPAT tuong lai -> tru nhu khoan tuong no. Ban chat chi tiet khong co thuyet minh rieng
    o cac trang da doc (p37, p40, p42) -> ghi ro; ban KHONG tru bao kem (do nhay).
Chay: DD_R_ASOF=2026-11-29 $DNA_PYEXE model_r4b.py -> model_r4b_out.json"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
os.environ.setdefault('DD_R_ASOF', '2026-11-29')
import model_r4 as M          # noqa: E402
C = M.C
INV_K = 1419.150492334        # TM6c p33
PROV = 289.577357611 + 503.778592741
STUB_Y = 60 / 365             # 30/09 -> 29/11
M.DEFAULT.update(inv_k=0.0, prov=0.0, stub=0.0)
for k in ('inv_k', 'prov', 'stub'): M.R4.setdefault(k, 0.0)


def value(r, scen, dconv, dg, frt_d, oth, cfg, ext=False):
    g1, cv, gT = C.SC[scen]
    if cfg['g1_override'] and scen in cfg['g1_override']: g1 = cfg['g1_override'][scen]
    gT = gT + dg
    c = cv + dconv
    if cfg['cap'] is not None: c = min(c, 1 - g1 / cfg['cap'])
    base = C.core_op(cfg['q4a'])
    v = C.dcf(base, g1, max(c, 0.10), gT, r) - cfg['k'] * M.nopat_pv_full(base, g1, gT, r)
    v *= (1 + r) ** cfg.get('stub', 0.0)
    E = (v + cfg['fox'] + cfg['frt'] * (1 + frt_d) + C.OTHER_ASSOC_BOOK + C.INV_OTHER + C.CIP_EDU + cfg['cip_other'] + cfg.get('inv_k', 0.0)
         + C.NC - C.NCI - cfg['div'] - cfg['ktpl_bal'] - cfg['adv'] - cfg['capex_c'] - cfg.get('prov', 0.0))
    E += oth * C.SH / 1e3
    if not cfg['esop']:
        return E / C.SH * 1e3
    return M.dilute(E, r, gT, ext)


M.value = value
R4 = dict(M.R4); R4B = dict(R4, inv_k=INV_K, stub=STUB_Y, prov=PROV)


def main():
    r = M.DEP_R4['r']
    o = {}
    s_r4 = M.S(r, R4); o['control_r4'] = s_r4
    assert abs(s_r4['center'] - 51113.47) < 0.05, s_r4
    br, cfg, prev = [], dict(R4), s_r4
    for sid, desc, d in (('c1', 'Cong dau tu khac 1.419,15 theo so (TM6c p33)', dict(inv_k=INV_K)),
                         ('c2', 'Doi moc gia tri loi 30/09 -> 29/11 (x(1+r)^(60/365))', dict(stub=STUB_Y)),
                         ('c3', 'Tru du phong phai tra 322+343 = 793,36', dict(prov=PROV))):
        cfg.update(d); cur = M.S(r, cfg)
        br.append(dict(step=sid, desc=desc, center=cur['center'], delta=round(cur['center'] - prev['center'], 2), p10=cur['p10'], p50=cur['p50'], p90=cur['p90'])); prev = cur
    o['bridge_r4_r4b'] = br
    o['r4b'] = M.S(r, R4B)
    v, w = M.grid(r, R4B); o['outcomes_vals'] = [float(x) for x in v]; o['outcomes_wts'] = [float(x) for x in w]
    o['r4b_central_params'] = round(M.central(r, R4B), 2)
    o['r_sens'] = {f'beta{b}_{bp:+d}bp': M.S(M.common.r_now(beta=b, shift=bp / 1e4), R4B)['center'] for b in (1.0, 0.5) for bp in (-100, -50, 50, 100)}
    o['ke_band'] = {f'{k:.3f}': M.S(k, R4B)['center'] for k in (0.105, 0.123, 0.134, 0.135, 0.14)}
    e15 = o['ke_band']['0.123']
    vn = lambda x: f"{x:,.0f}".replace(',', '.')
    o['E15'] = f"Tâm @ Ke 12,3% (cùng mô hình, chỉ đổi r): {vn(e15)} đ/cp ({f"{(e15 / o['r4b']['center'] - 1) * 100:+.1f}".replace('.', ',')}% so với tâm base)"
    o['sens'] = {
        'khong_tru_du_phong': M.S(r, dict(R4B, prov=0.0)), 'k_ktpl_half': M.S(r, dict(R4B, k=M.K_KTPL / 2)), 'k_ktpl_0': M.S(r, dict(R4B, k=0.0)),
        'esop_ext_w0': M.S(r, R4B, w_ext=0.0), 'esop_ext_w1': M.S(r, R4B, w_ext=1.0), 'q4a_600': M.S(r, dict(R4B, q4a=600.0)), 'q4a_740': M.S(r, dict(R4B, q4a=740.0)),
        'cap_ronic5y_roic17.7': M.S(r, dict(R4B, cap=M.ROIC5Y)), 'cap_ronic5y_ke': M.S(r, dict(R4B, cap=r)),
        'g1_coso_12pct': M.S(r, dict(R4B, g1_override={'CO_SO': 0.12})), 'g1_coso_6pct': M.S(r, dict(R4B, g1_override={'CO_SO': 0.06})),
        'tru_tien_khach_ung_truoc_2370': M.S(r, dict(R4B, adv=C.ADV_CUST)), 'capex_tuan_thu_500': M.S(r, dict(R4B, capex_c=500.0)),
        'w_0.35_0.45_0.20': M.S(r, R4B, w={'XAU': 0.35, 'CO_SO': 0.45, 'TOT': 0.20}),
        'ftel_ck_holding_15pct': M.S(r, dict(R4B, fox=M.FOX_27 * 0.85)),
    }
    o['delta_vs_r4_pct'] = o['r4b']['center'] / s_r4['center'] - 1
    json.dump(o, open(os.path.join(HERE, 'model_r4b_out.json'), 'w'), ensure_ascii=False, indent=1, sort_keys=True)
    print(json.dumps({k: o[k] for k in ('control_r4', 'bridge_r4_r4b', 'r4b', 'r4b_central_params', 'E15', 'delta_vs_r4_pct', 'ke_band', 'r_sens')}, ensure_ascii=False, indent=1))
    print(json.dumps({k: v['center'] for k, v in o['sens'].items()}, ensure_ascii=False, indent=0))


if __name__ == '__main__':
    main()
