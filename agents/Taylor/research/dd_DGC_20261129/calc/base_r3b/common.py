"""Ban RUT GON cua dd_redo_20261105/_common_014127/common.py (29/11/2026): CHI giu r (V1). Da BO moi ham doc gia/thanh khoan.
r = 13,5% @ neo lai huy dong 12T hieu dung 03/11/2026; r_moi = 13,5% + beta*(dep_moi - dep_neo), beta=1.
ASOF doc tu env DD_R_ASOF (mac dinh 2026-11-04 = ASOF goc cua r3b, de tai lap)."""
import os, sys
WC = '/home/trido/thanhdt/WorkingClaude'
sys.path.insert(0, WC)
R_ANCHOR = 0.135
ANCHOR_DATE = '2026-11-03'
ASOF = os.environ.get('DD_R_ASOF', '2026-11-04')


def dep(asof):
    from deposit_rate_vn import effective_deposit_rate
    d = effective_deposit_rate(asof)
    return d['rate'], d['rate_source']


def r_now(beta=1.0, shift=0.0):
    d0, _ = dep(ANCHOR_DATE); d1, _ = dep(ASOF)
    return R_ANCHOR + beta * (d1 + shift - d0)


def anchor_info():
    d0, s0 = dep(ANCHOR_DATE); d1, s1 = dep(ASOF)
    return dict(r=r_now(), r_anchor=dict(r=R_ANCHOR, rate=d0, source=s0, date=ANCHOR_DATE), dep_asof=dict(rate=d1, source=s1, date=ASOF))
