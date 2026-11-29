"""Kiểm (29/11): chân MVC (model_r6.tanlap) trong NNC r3 có đi qua bản vá trần-chu-kỳ-theo-lạm-phát (np_bottom, D1) không.
Đếm số lời gọi np_bottom có 'tanlap' trong call stack. Chạy: wc_venv python -I -B calc/check_mvc_cap_patch.py"""
import os, collections, traceback
CALC = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'base_r3/tree/dd_redo_20261105/NNC/calc'); os.chdir(CALC)
src = open('nnc_redo_r3.py').read(); src = src[:src.index('# ---------- bridge r2 -> r3')]
A = 'N4._np6 = np_bottom; RM.cell = cell_ctx'; assert src.count(A) == 1
src = src.replace(A, '''
_npb = np_bottom
def np_bottom(k, y, P):
    st = [f.name for f in traceback.extract_stack(limit=8)]
    CNT['tanlap' if 'tanlap' in st else 'other'] += 1
    return _npb(k, y, P)
''' + A)
CNT = collections.Counter()
g = {'__name__': '__main__', '__file__': os.path.abspath('nnc_redo_r3.py'), 'collections': collections, 'traceback': traceback, 'CNT': CNT}
exec(compile(src, 'nnc_redo_r3.py', 'exec'), g)
print('S.nprice module:', g['S'].nprice.__module__, '| calls np_bottom:', dict(CNT))
assert CNT['tanlap'] > 0
