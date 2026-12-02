"""PVP r8: r7 nguyen van + tach Apollo khoi doi tau (do nhay hai chieu). Gia dinh khoa R8_assumptions.md. Khong doc gia."""
import json, os, sys
import numpy as np
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '../calc_r7'))
import model_r7 as R7  # noqa: E402
M, P, M1 = R7.M, R7.P, R7.M1
VCB = P.A['vcb']; TAX = M1.TAX
PRICE_LDT = 435.0
MODE = dict(on=False, s=0.0, nA=3, apollo_ldt=0.0, mr_ldt_each=0.0)
_prev = P.parts


def fleet_pv(e, n, r, s, nA, apollo_ldt, mr_ldt_each):
    y1, y2 = e
    left, v = M.NBV, 0.0
    for t in range(1, n + 1):
        x = y1 if t == 1 else y2
        d = min(M.DEP_YR, left); left -= d
        xa = s * x if t <= nA else 0.0
        xm = (1 - s) * x
        v += (xa * (1 - TAX) + xm - TAX * max(xm - d, 0.0)) / (1 + r) ** t
    if apollo_ldt and nA >= 1:       # NBV Apollo = 0 => thue 20% tren toan bo thu
        v += apollo_ldt * PRICE_LDT / 1e6 * VCB * (1 - TAX) / (1 + r) ** nA
    if mr_ldt_each:
        proc = 2 * mr_ldt_each * PRICE_LDT / 1e6 * VCB
        v += (proc - TAX * max(proc - left, 0.0)) / (1 + r) ** n
    return v


def parts(sc, n, r, b, fx, cfg):
    o = _prev(sc, n, r, b, fx, cfg)
    if MODE['on']:
        e = (M.MODE['e'] or M.paths())[sc]['e']
        o['tankers'] = fleet_pv(e, n, r, MODE['s'], MODE['nA'], MODE['apollo_ldt'], MODE['mr_ldt_each'])
    return o


P.parts = parts


def c(**kw):
    old = dict(MODE); MODE.update(on=True, **kw)
    try:
        return M.center()
    finally:
        MODE.clear(); MODE.update(old)


def run():
    base = M.center()                      # r7 (MODE off)
    r7 = json.load(open(os.path.join(HERE, '../calc_r7/model_r7_out.json')))
    assert abs(base - r7['center_pre']) < 1e-6, (base, r7['center_pre'])
    ctrl = c(s=0.0, nA=8)
    # control 2: Apollo song bang n (khong ngung) voi s bat ky, chi khac thue khi MR bi kep -> kiem s nho
    ctrl2 = c(s=0.25, nA=8)
    out = dict(center_r7=base, ctrl_s0=ctrl, ctrl_s025_nA8=ctrl2)
    assert abs(ctrl - base) < 1e-6, (ctrl, base)
    g = {}
    for s in (0.25, 0.40, 0.55):
        for nA in (2, 3, 4):
            for al in (0.0, 14000, 17000, 19000):
                g[f's{s}_nA{nA}_LDT{int(al)}'] = c(s=s, nA=nA, apollo_ldt=al) - base
    out['delta_grid'] = g
    out['mr_unit_1000ldt_each'] = c(s=0.0, nA=8, mr_ldt_each=1000.0) - base
    out['apollo_unit_1000ldt'] = c(s=0.40, nA=3, apollo_ldt=1000.0) - c(s=0.40, nA=3)
    json.dump(out, open(os.path.join(HERE, 'model_r8_out.json'), 'w'), indent=1)
    print(json.dumps(out, indent=1))


if __name__ == '__main__':
    run()
