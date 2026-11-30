"""Do nhay bo sung sau skeptic r1 (khong doi base): mo moi tai tham so trung tam, qui 11% tren mo moi."""
import json, os, sys
import importlib.util
sp = importlib.util.spec_from_file_location('mvc_v10', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'model_r4.py'))
M = importlib.util.module_from_spec(sp); sys.modules['mvc_v10'] = M; sp.loader.exec_module(M)
X = M.X
M.SW.update(nnc=True, tl='flat130')
c0 = X.EVc()
o = dict(center_param=c0)
for k, ov in (('mine_two_sided', {'up': True, 'mine_xau': True}), ('mine_xau_only', {'mine_xau': True}), ('mine_up_only', {'up': True})):
    o[k] = X.EVc(ov) - c0
o['quy11_on_spent_book_389.7'] = -0.11 * X.RM.BOOK_MINE * M.MULT
o['quy11_on_total_1500'] = -0.11 * 1500 * M.MULT
o['BOOK_MINE'] = X.RM.BOOK_MINE
json.dump(o, open(os.path.join(M.HERE, 'sens_r4b_out.json'), 'w'), indent=1)
print(o)
