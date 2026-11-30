"""MVC r4 (V10, job Taylor_20261130_170230). Gia dinh khoa: V10_assumptions.md (md5 LOCK_r4_pre.txt). Chay: $DNA_PYEXE -B model_r4.py
Import nguyen van mo hinh r3 trong tree/ (khong sua file); thay doi chi bang boc ham luc chay. Don vi d/cp, TRUOC chiet khau thanh khoan."""
import os, sys, json, itertools, contextlib
from multiprocessing import Pool
import numpy as np
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, 'tree/dd_redo_20261105/MVC/calc_r3'))
import mvc_redo_r3 as X  # noqa: E402
RM, S, N3, M, C = X.RM, X.S, X.N3, X.N3.M, X.C

KT_NNC, CASH_NNC = 0.10, -5.669128432 - 27.5
G_NNC = [(0.0, .25), (2.0, .5), (5.0, .25)]
Q4_NNC = [(55.0, .25), (69.290394920, .5), (88.0, .25)]
KT_MVC, NP9T_SEP = 0.11, 211.898625586
F_DIV = [(0.0, .25), (0.5, .5), (1.0, .25)]
s_, c_ = M.s_NNC, M.c_MVC
MULT = 1e9 / M.SH_M / (1 - s_ * c_)          # ty o tang MVC -> d/cp (so huu cheo)

SW = dict(nnc=False, tl=None, extra={})                # cong tac: nnc = chan NNC r4b; tl = None (r3) | 'flat130' | 'flat120' | 'flat140'
_tl0 = RM.tanlap
FLAT = dict(flat130=(1.30, 1.30), flat120=(1.20, 1.20), flat140=(1.40, 1.40))


def tanlap_v10(k, path, endA, P):
    mode = SW['tl']
    if mode and k == 'co_so':
        if mode == 'flat130':
            P = {**P, 'tl_vol': None}
        else:                                 # do nhay: SL phang khac 1,30 ap tu 2028 (2027 giu 1,30 nhu ham goc)
            P = {**P, 'tl_vol': FLAT[mode]}
    return _tl0(k, path, endA, P)


RM.tanlap = tanlap_v10; S.tanlap = tanlap_v10
_nnc0 = N3._nnc_ex6


def nnc_adj(k, path, P):
    if not SW['nnc']:
        return _nnc0(k, path, P)
    t0 = M.TAX; M.TAX = 1 - (1 - t0) * (1 - KT_NNC)
    try:
        v = _nnc0(k, path, P)
    finally:
        M.TAX = t0
    # phan khong phu thuoc G/Q4 (G, DQ4 cong tuyen tinh ngoai)
    return v - KT_NNC * M.n_q4 + CASH_NNC


N3._nnc_ex6 = nnc_adj


def static(k):
    return M.n_q4 + M.n_cash + M.n_nhc_book + (M.n_cip if k in ('tot', 'co_so') else 0) + N3.KYQUY + N3.DTA + (CASH_NNC - KT_NNC * M.n_q4 if SW['nnc'] else 0)


def shift_nnc(r):
    """phan bo (delta d/cp, trong so) tu G va LNST Q4 cua NNC, tuyen tinh qua so huu cheo."""
    out = []
    for g, pg in G_NNC:
        for q4, pq in Q4_NNC:
            dn = (q4 - M.n_q4) * (1 - KT_NNC) - M.pv([(y, g) for y in range(2027, 2044)], r)
            out.append((s_ * dn * MULT, pg * pq, g, q4))
    return out


def cell(a):
    n, ca, rel, vi, en, am, tm, cb, icd = a
    X.set_icd(icd)
    base = {'ca': ca, 'REL': rel, 'endA': en, 'tl_m': tm, **X.NODELAY, **SW['extra']}
    bT = X.branch(n, base, v_rev=X.V8.VRs[vi], cap_basis=cb, admin=am)['res']
    bF = X.branch(n, {**base, 'rent': False}, v_rev=X.V8.VRs[vi], cap_basis=cb, admin=am)['res']
    rows = []
    for ra in X.RENT:
        for k in X.SCN:
            for p in X.PATHS:
                T, F = bT[(k, p)], bF[(k, p)]
                f = {'2043': 0.0, 'none': 1.0}.get(ra, X.FR_RENT_POST2030)
                g = lambda key: T[key] - f * (T[key] - F[key])  # noqa: E731
                ops = g('A') + g('BOT') + g('gach_xang') + g('Q4')
                nop = g('N_ex') - static(k)
                rows.append((X.CW[n] * X.W0[k] * X.PW0[p], g('ps'), ops, nop, tm, n, k, g('A'), g('V_NNC_ps')))
    return rows


def grid(nnc, tl, pool_args):
    SW.update(nnc=nnc, tl=tl)
    with Pool(8) as pool:                    # fork sau khi dat cong tac
        rows = [r for c in pool.map(cell, pool_args, chunksize=40) for r in c]
    return rows


def finish(rows, quy=True, f_div=F_DIV, r=None, nnc=True, hold_f=True):
    """tra (V, w) gom tich chap G x Q4 (NNC) va f co tuc."""
    W = np.array([x[0] for x in rows]); V = np.array([x[1] for x in rows])
    ops = np.array([x[2] for x in rows]); nop = np.array([x[3] for x in rows]); tm = np.array([str(x[4]) for x in rows])
    m = np.isin(tm, ['0.3', 'nnc', '0.38'])
    W, V, ops, nop = W[m], V[m], ops[m], nop[m]
    W = W / W.sum()
    Vs, Ws = [], []
    sh = shift_nnc(r or X.R) if nnc else [(0.0, 1.0, 0, 0)]
    fd = f_div if quy else [(0.0, 1.0)]
    for d, pd_, g, q4 in sh:
        for f, pf in fd:
            q = KT_MVC * (ops + NP9T_SEP + f * s_ * nop) * MULT if quy else 0.0
            # co tuc tinh tren gia tri NNC co so cua o (khong dieu chinh G/Q4 — bac hai)
            Vs.append(V + d - q); Ws.append(W * pd_ * pf)
    return np.concatenate(Vs), np.concatenate(Ws)


def st(V, W, f=1.0):
    i = np.argsort(V); v, w = V[i] * f, W[i]; cw = np.cumsum(w) - 0.5 * w; cw = cw / w.sum()
    p = {q: float(np.interp(q / 100, cw, v)) for q in (10, 25, 50, 75, 90)}
    return dict(mean=float((V * W).sum() / W.sum() * f), p10=p[10], p25=p[25], p50=p[50], p75=p[75], p90=p[90], min=float(v[0]), max=float(v[-1]))


def args_for(r=None):
    ax = dict(X.AXV)
    return [(*a, X.ICD_R3) for a in itertools.product(X.CW, *ax.values())]


def main():
    A = args_for()
    out = {'r': X.R, 'dep': X.dep}
    # control: r3
    r3 = grid(False, None, A); V, W = finish(r3, quy=False, nnc=False)
    out['control_r3'] = st(V, W)
    pinned = json.load(open(os.path.join(HERE, 'control_r3_pre.json')))['mean']
    assert abs(out['control_r3']['mean'] - pinned) < 1e-6, (out['control_r3']['mean'], pinned)
    br = [('0 r3 (control)', out['control_r3']['mean'])]
    a = grid(True, None, A); br.append(('1 chan NNC = r4b', st(*finish(a, quy=False))['mean']))
    b = grid(True, 'flat130', A); br.append(('2 SL Tan Lap co so 1,30 phang', st(*finish(b, quy=False))['mean']))
    br.append(('3a quy MVC: LNST 9T+Q4+hoat dong truc tiep', st(*finish(b, f_div=[(0.0, 1.0)]))['mean']))
    V, W = finish(b); base = st(V, W); br.append(('3b quy MVC: + co tuc NNC f{0/.5/1}', base['mean']))
    out['bridge_pre'] = [dict(step=s, mean=m, delta=m - br[i - 1][1] if i else 0.0) for i, (s, m) in enumerate(br)]
    out['base_pre'] = base; out['n_outcomes'] = int(len(V))
    vn = np.array([x[8] for x in b]); wn = np.array([x[0] for x in b]); out['V_NNC_implied_pre_noG'] = float((vn * wn).sum() / wn.sum())
    out['V_NNC_implied_pre'] = out['V_NNC_implied_pre_noG'] + sum(d * p for d, p, g, q in shift_nnc(X.R)) / s_ / MULT * 1e9 / M.SH_N
    sens = {}

    def add(k, rows, **kw):
        m = st(*finish(rows, **kw))['mean']; sens[k] = dict(mean=m, d=m - base['mean'], pct=m / base['mean'] - 1)
    add('quy_f_div_0', b, f_div=[(0.0, 1.0)]); add('quy_f_div_1', b, f_div=[(1.0, 1.0)]); add('khong_quy_MVC', b, quy=False)
    add('SL_TL_1,20_tu_2028', grid(True, 'flat120', A)); add('SL_TL_1,40_tu_2028', grid(True, 'flat140', A)); add('SL_TL_truc_NNC_cu', a)
    def at_r(rr):
        old = X.N6.R_ANCHOR; X.N6.R_ANCHOR = rr
        try:
            return st(*finish(grid(True, 'flat130', A), r=rr))
        finally:
            X.N6.R_ANCHOR = old
    for k, rr in (('r-100bp', X.R - .01), ('r-50bp', X.R - .005), ('r+50bp', X.R + .005), ('r+100bp', X.R + .01), ('Ke_12,3', .123), ('Ke_13,4', .134)):
        s_r = at_r(rr); sens[k] = dict(r=rr, mean=s_r['mean'], d=s_r['mean'] - base['mean'], pct=s_r['mean'] / base['mean'] - 1, p10=s_r['p10'], p90=s_r['p90'])
    SW['extra'] = {'hold': 0.20}
    add('CK_holding_20', grid(True, 'flat130', A))
    SW['extra'] = {}
    out['sens'] = sens
    SW.update(nnc=True, tl='flat130')
    V0, W0_ = finish(b)
    np.savez(os.path.join(HERE, 'dist_r4.npz'), V=V0, W=W0_)
    # kiem tuyen tinh cong tac G/Q4: so voi chay truc tiep 1 diem
    SW.update(nnc=True, tl='flat130'); v_lin = X.EVc()
    old = N3._nnc_ex6
    N3._nnc_ex6 = lambda k, path, P: old(k, path, P) + (88.0 - M.n_q4) * (1 - KT_NNC) - M.pv([(y, 5.0) for y in range(2027, 2044)], P['r'])
    v_dir = X.EVc(); N3._nnc_ex6 = old
    pred = v_lin + s_ * ((88.0 - M.n_q4) * (1 - KT_NNC) - M.pv([(y, 5.0) for y in range(2027, 2044)], X.R)) * MULT
    out['linearity_check'] = dict(direct=v_dir, linear=pred); assert abs(v_dir - pred) < 0.5, out['linearity_check']
    # bang GP theo kich ban co_so (V10 b/c)
    gp = []
    cap_vol = 1.30
    for y in (2027, 2028):
        P = {**RM.BASE, 'r': X.R}
        px = S.nprice('co_so', y, P); cost = RM.costA(P) * X.V8.fixfac(cap_vol)
        rev = cap_vol * P['REL'] * px * RM.g(y, 'g2031'); gpv = rev - cap_vol * cost * 1.03 ** (y - 2026)
        gp.append(dict(year=y, vol=cap_vol, price=P['REL'] * px, rev_stone=rev, gp_stone=gpv, gm=gpv / rev))
    out['tl_gp_structural_co_so'] = gp
    json.dump(out, open(os.path.join(HERE, 'model_r4_out.json'), 'w'), ensure_ascii=False, indent=1, default=float)
    print(json.dumps(out, ensure_ascii=False, indent=1, default=lambda x: round(float(x), 4)))


if __name__ == '__main__':
    main()
