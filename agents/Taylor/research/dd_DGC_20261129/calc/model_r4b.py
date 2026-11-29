"""DGC r4b — AP DINH CHINH skeptic r1 (DD_GENERAL, CONFIRMED, 29/11 13:45) len model_r4 (import, KHONG sua model_r4.py).
 c1 [A, phuong phap] Quy KTPL trich tren LNST TRUOC tai dau tu: khoan tru = k x core_khong_tai_dau_tu (cung chiet khau, cung g),
    thay cho core x (1-k) cua r4 (thieu he so 1/reinv). core_khong_tai_dau_tu = M3B.core voi RONIC -> vo cung (reinv = 1).
 c2 [GIU 6,07%, khong doi sang 5,72%] 181,585 ty la so DA TRICH thuc te tren BCTC HOP NHAT (TM20 p37) = quy cua ca nhom phan bo cho me;
    6% x LN de phan phoi (NQ DHDCD p20) la ty le cua RIENG cong ty me => khong ap cho LNST hop nhat. Do nhay 5,72% bao kem.
 c3 [do nhay, KHONG vao tam] KTPL tren lai tien gui: phu thuoc thoi gian giu tien (khong cong bo; co tuc 80% 2025 + Nghi Son 2.400 tieu tien)
    => bien do: giu 1 nam / 3 nam / vinh vien (can tren skeptic). Lai tien gui sau thue: 9T/2026 DT tai chinh 576,1 / so du TB tien+HTM.
Chay: DD_R_ASOF=2026-11-29 $DNA_PYEXE model_r4b.py -> model_r4b_out.json"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import model_r4 as M4          # noqa: E402
M3B, M3, M1, MR2 = M4.M3B, M4.M3, M4.M1, M4.MR2
K_BOOK = M4.KTPL_K
K_NQ = 0.06 * 2848.6 / 2990.397053977          # NQ DHDCD 2026 p20 (ty le cong ty me) — chi do nhay


def value_ps(s, o, p, ns, m, r, cfg, legal_h=0.0):
    k = cfg.get('ktpl_k', 0.0)
    core = M3B.core(s, o, m, r, cfg)
    core_nr = M3B.core(s, o, m, r, dict(cfg, ronic=1e18))       # reinv = 1 - G/1e18 = 1
    if o == 'molai' and cfg.get('ore_finite_years'):
        f = M4.ore_finite_pv(r, cfg['ore_finite_years']); core += f; core_nr += f
    core = core - k * core_nr
    other = (M1.CASH_DEP - M1.DEBT) * (1 - legal_h) - M1.PROV - M1.FUND_KTPL + M1.NS_CIP + MR2.NS[ns]['adj'] - cfg.get('d3_bn', 0.0)
    other -= k * cfg.get('dep_int_pv_bn', 0.0)
    eq = (core - M3.prov_pv(p, r, cfg)) * (1 - M1.S_NP) + other * (1 - M1.S_EQ)
    return eq * 1e9 / M1.SH


M4.value_ps = value_ps          # grid() cua model_r4 goi value_ps qua ten module => dung ban sua
CFG = dict(M4.CFG4)


def dep_int_pv(years, r):
    """PV lai tien gui sau thue tren so du 30/09 giu 'years' nam (vinh vien = None)."""
    avg_bal = (12396.2 + 1040.5 + 9531.0 + 230.2) / 2            # TB dau/cuoi 9T tien+HTM (BCTC p05, TM4)
    i_at = 576.09 / 0.75 / avg_bal * (1 - M1.T_TERM)              # DT tai chinh 9T nam hoa / so du TB, sau thue dai han
    flow = (M1.CASH_DEP) * i_at
    if years is None:
        return flow / r, i_at
    return sum(flow / (1 + r) ** (t + 0.5) for t in range(years)), i_at


if __name__ == '__main__':
    r0 = M4.C.r_now()
    v, w = M4.grid(CFG); c = M4.mean(v, w)
    v4, w4 = M4.grid(dict(CFG, ktpl_k=0.0)); c_nok = M4.mean(v4, w4)
    out = dict(round='4b', r=r0, k_book=K_BOOK, k_nq=K_NQ, center_pre=c, center_no_ktpl_flow=c_nok, outcomes_vals=v, outcomes_wts=w, summ=M4.summ(v, w), sens={})
    out['sens']['k_nq_5.72'] = M4.mean(*M4.grid(dict(CFG, ktpl_k=K_NQ)))
    for nm, yrs in (('dep_int_1y', 1), ('dep_int_3y', 3), ('dep_int_perp', None)):
        pv, i_at = dep_int_pv(yrs, r0); out['sens'][nm] = M4.mean(*M4.grid(dict(CFG, dep_int_pv_bn=pv))); out['i_after_tax'] = i_at
    for bp in (-100, -50, 50, 100):
        out['sens'][f'r{bp:+d}bp'] = M4.mean(*M4.grid(CFG, r_fixed=None)) if False else None
    out['sens'] = {k: x for k, x in out['sens'].items() if x is not None}
    out['ke_12.3'] = M4.mean(*M4.grid(CFG, r_fixed=0.123)); out['ke_13.4'] = M4.mean(*M4.grid(CFG, r_fixed=0.134))
    out['legal_axis'] = M4.mean(*M4.grid(CFG, legal=True))
    out['ore_finite_5y'] = M4.mean(*M4.grid(dict(CFG, ore_finite_years=5)))
    out['prov_perp_certain'] = M4.mean(*M4.grid(dict(CFG, prov_w={k: (1.0 if k == 'vinh_vien' else 0.0) for k in MR2.PROV})))
    json.dump(out, open(os.path.join(HERE, 'model_r4b_out.json'), 'w'), indent=1, ensure_ascii=False)
    print(json.dumps({k: (round(x) if isinstance(x, float) and abs(x) > 1 else x) for k, x in out.items() if k not in ('outcomes_vals', 'outcomes_wts')}, ensure_ascii=False, default=str))
