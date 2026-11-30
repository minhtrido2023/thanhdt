"""VGS r4 = r3c (nguyen van) + V10: doanh thu loi theo 3 dong, gia von co gian. Gia dinh khoa: V10_assumptions.json (LOCK_r4_pre.txt).
Chay: DD_R_ASOF=2026-11-30 python3 calc/model_r4.py"""
import contextlib, copy, io, json, os
from pathlib import Path
HERE = Path(__file__).parent
os.environ.setdefault("DD_R_ASOF", "2026-11-30")
with contextlib.redirect_stdout(io.StringIO()):
    import model_r3c as m
L = json.load(open(HERE / "lines.json"))
r0, P = m.r0, m.R3C_BASE
OLD = copy.deepcopy(m.A["core_scenarios"])
ctrl = m.summarize(r0, P)["center"]
assert abs(ctrl - 27474) < 1, ctrl

def net(k):
    d = L[k]
    return {"goods": d["goods"][0], "product": d["product"][0] - d["deductions"], "service": d["service"][0]}
def cogs(k):
    return {x: L[k][x][1] for x in ("goods", "product", "service")}
n9, h1 = net("9M26"), net("H1_26")
base = {x: v * 4 / 3 for x, v in n9.items()}
q3 = {x: n9[x] - h1[x] for x in n9}
bull = {x: v * 4 for x, v in q3.items()}
bear = {x: v * 6700 / sum(base.values()) for x, v in base.items()}
REV = {"bear": sum(bear.values()), "base": sum(base.values()), "bull": sum(bull.values())}
GPM = {"bear": 0.025, "base": 0.036, "bull": 0.043}
SGA = 0.015

def run(rev=REV, gpm=GPM, sga=SGA, r=r0, **kw):
    cs = copy.deepcopy(OLD)
    for s in ("bear", "base", "bull"):
        cs[s].update(rev=rev[s], gpm=gpm[s], sga=sga)
    m.A["core_scenarios"] = cs
    try:
        return m.summarize(r, {**P, **kw})
    finally:
        m.A["core_scenarios"] = OLD

def line_margin(k):
    n, c = net(k), cogs(k)
    out = {x: 1 - c[x] / n[x] for x in n}
    out["blended"] = 1 - sum(c.values()) / sum(n.values())
    out["net_rev"] = sum(n.values())
    return out

res = run()
rows = res.pop("rows")
M = {k: line_margin(k) for k in ("FY24", "FY25", "9M25", "9M26", "H1_26")}
q3c = {x: cogs("9M26")[x] - cogs("H1_26")[x] for x in q3}
M["Q3_26"] = {"blended": 1 - sum(q3c.values()) / sum(q3.values()), "net_rev": sum(q3.values()),
              **{x: 1 - q3c[x] / q3[x] for x in q3}}
avg = {x: sum(M[k][x] for k in ("FY24", "FY25", "9M26")) / 3 for x in ("goods", "product", "service")}
gpm_lineavg = sum(base[x] * avg[x] for x in base) / REV["base"]
implied_product = (GPM["base"] * REV["base"] - base["goods"] * M["9M26"]["goods"] - base["service"] * M["9M26"]["service"]) / base["product"]
S = {"rev_all_+10pct": run(rev={k: v * 1.1 for k, v in REV.items()}),
     "rev_all_-10pct": run(rev={k: v * 0.9 for k, v in REV.items()}),
     "rev_old_r3c": run(rev={k: OLD[k]["rev"] for k in REV}),
     "gpm_base_9M26": run(gpm={**GPM, "base": M["9M26"]["blended"]}),
     "gpm_base_Q3": run(gpm={**GPM, "base": M["Q3_26"]["blended"]}),
     "gpm_base_lineavg": run(gpm={**GPM, "base": gpm_lineavg}),
     "gpm_all_+0.1pp": run(gpm={k: v + .001 for k, v in GPM.items()}),
     "gpm_all_-0.1pp": run(gpm={k: v - .001 for k, v in GPM.items()}),
     "sga_1.28": run(sga=.0128), "sga_1.62": run(sga=.0162), "sga_1.65": run(sga=.0165)}
assert abs(S["rev_old_r3c"]["center"] - ctrl) < 0.5
out = {"r": r0, "r_info": m.RINFO, "control_r3c": ctrl, **res,
       "revenue_lines": {"bear": bear, "base": base, "bull": bull, "total": REV, "q3": q3},
       "margins_actual": M, "gpm_used": GPM, "gpm_lineavg": gpm_lineavg, "implied_product_margin_base": implied_product,
       "expected_revenue": .25 * REV["bear"] + .5 * REV["base"] + .25 * REV["bull"],
       "sens": {k: {"center": v["center"], "delta": v["center"] - res["center"]} for k, v in S.items()},
       "sens_r": {f"{b:+d}bp": run(r=r0 + b / 1e4)["center"] for b in (-100, -50, 50, 100)},
       "sens_beta05": {f"{b:+d}bp": run(r=r0 + .5 * b / 1e4)["center"] for b in (-100, -50, 50, 100)},
       "ke": {k: run(r=v)["center"] for k, v in (("12.3", .123), ("13.4", .134))},
       "sens_other": {"recv_loss_10pct": run(recv_loss=.1 * m.R3["recv_conc_bn"])["center"],
                      "land_fee_100": run(land_fee=100)["center"], "carry_neg": run(carry_at=m.R3["carry_sens_bn_at"])["center"],
                      "capex_2x": run(capex_extra_at=12 * .8)["center"], "holding_20": run(holding_disc=.2)["center"],
                      "holding_30": run(holding_disc=.3)["center"], "ktpl_cap10": run(k=.10)["center"]}}
lgc = res["lgc_net_bn"]
out["legend_city_npv0"] = {"von_rong_bn": lgc, "ln_sau_thue_ngu_y_vinh_vien_bn": lgc * r0, "roe_ngu_y": r0,
                           "so_voi_np_loi_base_bn": res["core"]["base"]["np_bn"]}
json.dump(out, open(HERE / "model_out_r4.json", "w"), indent=1, ensure_ascii=False)
rd = lambda d: {k: (round(v, 4) if isinstance(v, float) and abs(v) < 1 else round(v)) if isinstance(v, (int, float)) else v for k, v in d.items()}
print("r", r0, "control", round(ctrl))
print("center", round(res["center"]), "P", [round(res[k]) for k in ("p10", "p25", "p50", "p75", "p90")], "min/max", round(res["min"]), round(res["max"]))
print("REV", rd(REV), "E", round(out["expected_revenue"]), "base lines", rd(base), "q3", rd(q3))
for k, v in M.items(): print(" margin", k, rd(v))
print("lineavg", round(gpm_lineavg, 4), "implied product", round(implied_product, 4))
print("blocks", rd(res["blocks"])); print("core", {k: (round(v["np_bn"], 1), round(v["vps"])) for k, v in res["core"].items()})
for k, v in out["sens"].items(): print(" sens", k, round(v["center"]), f"{v['delta']:+.0f}")
print("r", rd(out["sens_r"]), "b05", rd(out["sens_beta05"]), "ke", rd(out["ke"])); print(rd(out["sens_other"])); print(rd(out["legend_city_npv0"]))
