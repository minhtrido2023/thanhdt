"""Do nhay r5 (BOT 0 / 6 nam). Base = model_r4 khong doi. Chay: $DNA_PYEXE -B sens_r5.py"""
import importlib.util, json, os, sys
sys.dont_write_bytecode = True
_H = os.path.dirname(os.path.abspath(__file__))
sys.path = [p for p in sys.path if os.path.abspath(p or '.') != _H]    # tranh trung ten voi tree/.../model_r4.py cua NNC
_sp = importlib.util.spec_from_file_location('mvc_r4', os.path.join(_H, 'model_r4.py'))
R4 = importlib.util.module_from_spec(_sp); sys.modules['mvc_r4'] = R4; _sp.loader.exec_module(R4)
M = next(m for m in list(sys.modules.values()) if hasattr(m, 'BOT_YRS'))
HERE = os.path.dirname(os.path.abspath(__file__))
A = R4.args_for()
pin = json.load(open(os.path.join(HERE, 'model_r4_out.json')))['base_pre']['mean']


def mean():
    return R4.st(*R4.finish(R4.grid(True, 'flat130', A)))['mean']


base = mean(); assert abs(base - pin) < 1e-6, (base, pin)
old = dict(M.BOT_YRS); out = {'base_pre': base, 'bot_yrs_base': old, 'bot_gp': M.BOT_GP}
for lab, n in (('BOT_0_nam', 0), ('BOT_6_nam', 6)):
    M.BOT_YRS.update({k: n for k in old}); v = mean(); out[lab] = dict(mean=v, d=v - base)
M.BOT_YRS.update(old)
for lab, bn in (('thu_hoi_ky_quy_4,084', 4.084), ('nghia_vu_chua_ghi_10', -10), ('nghia_vu_chua_ghi_20', -20)):
    out[lab] = dict(d=bn * R4.MULT)
json.dump(out, open(os.path.join(HERE, 'sens_r5_out.json'), 'w'), indent=1, ensure_ascii=False)
print(json.dumps(out, indent=1, ensure_ascii=False))
