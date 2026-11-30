"""FPT r3 (khoa 09/11/2026) — GOI SACH cho cap nhat r4 (29/11/2026). Chep NGUYEN VAN hang so + ham tu
dd_redo_20261105/FPT/calc_r3/model_r3.py (khoi phuc: git archive 14ad1c925^, md5 c15138774b3da3a33625201fcf08f082),
BO toan bo phan doc gia/thanh khoan cua chinh ma (pha mu gia). Gia tri phan so huu FOX/FRT la THAM SO (ty dong).
Don vi: ty dong; ket qua d/cp TRUOC chiet khau thanh khoan.
Control: control() tai lap tam r3 TRUOC CK = 57.419,98 d/cp (r 13,5%, FOX/FRT gia tri dung o r3) — assert."""
import numpy as np

SH = 1885.727648                     # trieu cp (Q3HN p44: 1.885.727.648 phat hanh = luu hanh, quy 0)
cash, htm, htm_l, st_debt, lt_debt = 7377.3, 21449.7, 2.5, 14316.5, 2280.0   # Q3HN p03-p05
NC = cash + htm + htm_l - st_debt - lt_debt
pat9, assoc9 = 7776.4, 2220.3        # LNST hop nhat 9T26, lai LD-LK 9T26 [Q3HN p07-08]
Q4_25_PAT = 2509.5                   # LNST me Q4/25 [BCTN25]
NET_INT9 = 1283 - 612                # lai tien gui - lai vay 9T [Q3HN p45]
OTHER_ASSOC_BOOK = 1500.0            # lien ket khac theo so (uoc luong; BCTC khong tach)
INV_OTHER = 494.4 + 451.1            # TPBank, FPTS gia goc [Q3HN p32]
CIP_EDU = 415 + 247 + 61 + 37        # XDCB khuon vien GD Binh Duong/Hoa Lac/Quy Nhon/Long An [Q3HN p37]
NCI = 1165.791218519                 # ma 429 [Q3HN p05]
ADV_CUST = 2370.0                    # tien khach ung truoc (chi do nhay)

SC = {'XAU': (0.03, 0.40, 0.030), 'CO_SO': (0.09, 0.75, 0.040), 'TOT': (0.14, 0.85, 0.040)}   # g1 5 nam, conv, gT
W = {'XAU': 0.275, 'CO_SO': 0.45, 'TOT': 0.275}
FRT_AX = ((0.20, 0.25), (0.0, 0.50), (-0.20, 0.25))                # FRT quanh gia tri thi truong phan so huu [UL]
OTH_AX = ((-1300, 0.20), (0, 0.30), (1100, 0.30), (2600, 0.20))     # d/cp: LK khac + TPB/FTS lech so [UL]
DCV = (-0.20, -0.10, 0.0, 0.10, 0.20); DG = (-0.01, 0.0, 0.01)
R3_FOX, R3_FRT = 18147.78356967204, 11817.3147106872                # gia tri phan so huu dung o r3 (chi de CONTROL)


def core_op(q4a=600.0):
    return (pat9 - assoc9) + (Q4_25_PAT - q4a) - NET_INT9 * 4 / 3 * 0.85


def dcf(base, g1, conv, gT, ke, n=5):
    """RONIC terminal = Ke => convT = 1 - gT/Ke (r3 D2)."""
    pv, e = 0.0, base
    for t in range(1, n + 1):
        e *= 1 + g1; pv += e * conv / (1 + ke) ** t
    tv = e * (1 + gT) * (1 - gT / ke) / (ke - gT)
    return pv + tv / (1 + ke) ** n


def value_ps(r, scen, dconv, dg, frt_d, oth, fox=R3_FOX, frt=R3_FRT, q4a=600.0, cap=None):
    g1, cv, gT = SC[scen]
    c = cv + dconv
    if cap is not None: c = min(c, 1 - g1 / cap)
    v = dcf(core_op(q4a), g1, max(c, 0.10), gT + dg, r)
    tot = v + fox + frt * (1 + frt_d) + OTHER_ASSOC_BOOK + INV_OTHER + CIP_EDU + NC - NCI
    return tot / SH * 1e3 + oth


def outcomes(fn, w=W):
    vals, wts = [], []
    for s, ws in w.items():
        for dc in DCV:
            for dg in DG:
                for fd, wf in FRT_AX:
                    for o, wo in OTH_AX:
                        vals.append(fn(scen=s, dconv=dc, dg=dg, frt_d=fd, oth=o)); wts.append(ws * 0.2 * (1 / 3) * wf * wo)
    return np.array(vals), np.array(wts)


def wpct(v, w, qs=(0.10, 0.50, 0.90)):
    o = np.argsort(v, kind='mergesort'); v, w = v[o], w[o] / w.sum(); cdf = np.cumsum(w) - w / 2
    return {q: float(np.interp(q, cdf, v)) for q in qs}


def summ(v, w):
    p = wpct(v, w); return dict(center=float(np.average(v, weights=w)), p10=p[0.1], p50=p[0.5], p90=p[0.9], n=len(v))


def control():
    s = summ(*outcomes(lambda **kw: value_ps(0.135, **kw)))
    assert abs(s['center'] - 57419.9802495023) < 0.01 and abs(s['p10'] - 45354.96461697352) < 0.01 and abs(s['p90'] - 68595.5444636521) < 0.01, s
    return s


if __name__ == '__main__':
    print(control())
