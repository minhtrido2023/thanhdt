"""Gói mô hình gốc NNC r3 (khoá 08/11/2026, LOCK_r3_md5) — chỉ phần định giá TRƯỚC chiết khấu thanh khoản.
Phần thanh khoản/giá của nnc_redo_r3.py bị CẮT (không chạy) — gói này không đọc giá.
API: run(KT=0, G=0, DQ4=0, ASOF_R=None, cfg_extra=None) -> dict(pre=stats, center_param_nodelay, r, dep, branch_pre, v, w)
  KT  : tỷ lệ trích quỹ (KTPL + thù lao/thưởng) trên LNST — áp như thuế hiệu dụng 1-(1-0,2)(1-KT) CHỈ trong dòng tiền NNC
        (tức trừ KT × NOPAT mỗi năm, cùng chiết khấu, cùng g; MVC không đổi) và trừ KT×(_NP_UNAPPR + n_q4 + DQ4)
  _NP_UNAPPR: LNST 2026 CHƯA trích quỹ còn nằm trong tiền ròng (tỷ đồng) — tham số, mặc định 160.08 như rerun_combo 24/11
  G   : capex vượt khấu hao, tỷ/năm 2027–2043 (trừ PV cùng r của ô lưới)
  DQ4 : điều chỉnh LNST Q4/2026 so với ước lượng n_q4 (tỷ)
  CASH: điều chỉnh tiền ròng một lần (tỷ đồng, âm = chi ra), quy /cp bằng N3.N_SH
  ASOF_R: ngày lấy lãi huy động cho r (V1); None = ngày gốc của r3.
  R_OVR: ép r (vd 0.123 cho E15 / độ nhạy ±bp); None = r theo V1.
Control: run() mặc định ⇒ pre.mean 63590.97151076781 (r3 gốc).
"""
import os, sys, json, subprocess, hashlib
HERE = os.path.dirname(os.path.abspath(__file__))
CALC = os.path.join(HERE, 'tree', 'dd_redo_20261105', 'NNC', 'calc')
MARK = "# ---------- bridge r2 -> r3"
CHILD = r'''
import sys, os, json
CALC, KT, G, DQ4, CASH, NPU, ASOF_R, R_OVR = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5]), float(sys.argv[6]), sys.argv[7], sys.argv[9]
MARK = sys.argv[8]
os.chdir(CALC); f = os.path.join(CALC, 'nnc_redo_r3.py'); src = open(f, encoding='utf-8').read()
src = src[:src.index(MARK)]
A2 = "assert abs(c0_r2 - r2['center_param_nodelay']) < 1e-6, (c0_r2, r2['center_param_nodelay'])"
ANCH = "N5, N4, N3, S = N6.N5, N6.N4, N6.N3, N6.S\n"
assert src.count(ANCH) == 1
if ASOF_R != 'none':
    a0 = "_d = DEP.effective_deposit_rate(ASOF)"; assert src.count(a0) == 1
    src = src.replace(a0, "_d = DEP.effective_deposit_rate(%r)" % ASOF_R)
HOOK = """
_KT, _G, _DQ4, _CASH, _NPU = %r, %r, %r, %r, %r
_orig6 = N3._nnc_ex6; _M = N3.M
def _nnc_ex_adj(k, path, P):
    t0 = _M.TAX; _M.TAX = 1 - (1 - t0) * (1 - _KT)
    try:
        v = _orig6(k, path, P)
    finally:
        _M.TAX = t0
    v += _DQ4 - _KT * (_NPU + _M.n_q4 + _DQ4) + _CASH
    v -= _M.pv([(y, _G) for y in range(2027, 2044)], P['r'])
    return v
N3._nnc_ex6 = _nnc_ex_adj
""" % (KT, G, DQ4, CASH, NPU)
if R_OVR != 'none':
    a1 = "R = C.r_of(dep)"; assert src.count(a1) == 1
    src = src.replace(a1, "R = %r" % float(R_OVR))
PATCH = R_OVR != 'none' or KT != 0 or G != 0 or DQ4 != 0 or CASH != 0 or ASOF_R != 'none'
if PATCH:
    src = src.replace(ANCH, ANCH + HOOK); assert src.count(A2) == 1; src = src.replace(A2, 'pass')
g = {'__name__': '__main__', '__file__': f}
exec(compile(src, f, 'exec'), g)
o = g['out']; v, w = g['v'], g['w']
print(json.dumps(dict(pre=o['pre'], branch_pre=o['branch_pre'], center_param_nodelay=o['center_param_nodelay'], r=o['r'], dep=o['dep'], dep_src=o['dep_src'], n_sh=g['N3'].N_SH, n_q4=g['N3'].M.n_q4, v=list(map(float, v)), w=list(map(float, w))), default=float))
'''
def run(KT=0.0, G=0.0, DQ4=0.0, CASH=0.0, NPU=160.08, ASOF_R=None, R_OVR=None):
    p = subprocess.run([sys.executable, '-I', '-B', '-c', CHILD, CALC, repr(KT), repr(G), repr(DQ4), repr(CASH), repr(NPU), ASOF_R or 'none', MARK, 'none' if R_OVR is None else repr(R_OVR)],
                       capture_output=True, text=True)
    assert p.returncode == 0, p.stderr[-3000:]
    return json.loads(p.stdout.strip().splitlines()[-1])
if __name__ == '__main__':
    o = run(); print('CONTROL pre.mean', o['pre']['mean'], 'r', o['r'], 'n_sh', o['n_sh'], 'n_q4', o['n_q4'])
    assert abs(o['pre']['mean'] - 63590.97151076781) < 1e-6
    o3 = run(R_OVR=0.123); print('R 12,3% pre.mean', o3['pre']['mean'], o3['r'])
    o2 = run(ASOF_R='2026-11-29'); print('ASOF 29/11 pre.mean', o2['pre']['mean'], 'r', o2['r'], o2['dep'], o2['dep_src'])
