"""Chạy lại phân phối kết cục base (KHÔNG đổi giả định) từ ../calc/model_r4b.py, kiểm mean khớp model_r4b_out.json, ghi figs/outcomes_base.csv."""
import os, sys, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); CALC = os.path.join(os.path.dirname(HERE), "calc")
sys.dont_write_bytecode = True
sys.path.insert(0, CALC)
import model_r4b as B  # noqa: E402
V, W, r = B.mixv()
ref = json.load(open(os.path.join(CALC, "model_r4b_out.json")))["base_pre"]
st = B.st(V, W)
print("mean", st["mean"], "ref", ref["mean"], "p10", st["p10"], ref["p10"], "p90", st["p90"], ref["p90"], "n", len(V), "r", r)
assert abs(st["mean"] - ref["mean"]) < 0.5 and abs(st["p10"] - ref["p10"]) < 0.5 and abs(st["p90"] - ref["p90"]) < 0.5
np.savetxt(os.path.join(HERE, "figs", "outcomes_base.csv"), np.c_[V, W], delimiter=",", header="value_pre_ck,weight", comments="")
