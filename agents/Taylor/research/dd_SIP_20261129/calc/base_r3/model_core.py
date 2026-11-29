"""SIP — LÕI mô hình r3 (khoá 09/11/2026), bản KHÔNG GIÁ cho định giá mù 29/11/2026.
Chép NGUYÊN VĂN hằng số BCTC + hàm value() + trục AX từ dd_redo_20261105/SIP/calc_r3/model_r3.py
(md5 gốc 343f4b43…, đã khôi phục ở dd_recheck_20261124/SIP/calc/mirror). Đã BỎ: đọc giá, thanh khoản, nhãn, giá ngụ ý.
Hằng số BCTC = BCTC HN Q3/2026 (chưa soát xét, ký 29/10/2026) + riêng Q3/2026; xem notes_read_q3_2026.md.
CONTROL: center_pre(AX, r=0.135) phải = 55.233,747 đ/cp (orig_model_r3_out.json dist.center_pre) — assert ở cuối file khi chạy trực tiếp.
"""
import itertools, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from wpct import wpct  # noqa: E402

A = json.load(open(os.path.join(HERE, "assumptions_r3_blind.json")))
SH = 242.112943
cash, deposits, loans_sc, bonds, stocks_fv = 400.8, 7187.6, 4223.4, 1792.4, 203.9
debt = 4599.3 + 894.9
infra_accrued = 3262.8
ktpl_fund = 638.8
deferred_rev = 457.2 + 14620.0
nci_profit = 100.3 / 1178.3
bonds_unsec_ex_vhm = 1792.4 - 363.6
loans_unsec = loans_sc * 0.6893
parent_net = 221.2 + 1792.4 + 6912.2 - 5491.9 - 2652.8
spent_land = 2529.6 + 290.6 + 1268.9 + 204.7 + 163.5
LAND_HA = 937.1
ROE5Y = 0.297
k = 4 / 3
gp = dict(util=497.0, land=235.8, kcn_svc=238.4, goods=25.9, constr=3.6, re=43.3, other=28.3)
sga = 33.2 + 75.2
assoc = 47.8
TAX = 0.20
KTPL_9T = 97.5 / 1078.0
KTPL_2025 = 0.0725
core_gp = sum(gp.values()) - gp["land"]
subs_net = (cash + deposits + loans_sc + bonds + stocks_fv - debt - infra_accrued) - parent_net
BOOK_ADD = sum(v for kk, v in A["book_assets_added_ty"].items() if kk != "basis")
ADV = A["advance_insiders_ty"]["value"]
S = A["sensitivities_not_in_center"]


def pv_even(total, yrs, r):
    return sum(total / yrs / (1 + r) ** (t + 0.5) for t in range(yrs))


def value(r, gcore, perha, yrs, credit_loss, nci_sub, recover, taxdef_mult, ktpl=KTPL_9T, *, ronic_ke=True, book_add=BOOK_ADD,
          adv=ADV, ktpl_def=True, adv_loss=0.0, ha_less=0.0, gpm_mult=1.0, extra=0.0):
    pe = 1 / r if ronic_ke else (1 - gcore / ROE5Y) / (r - gcore)
    core_pt = (core_gp * gpm_mult) * k - sga * k
    core = (core_pt * (1 - TAX) + assoc * k) * (1 - nci_profit) * (1 - ktpl) * pe
    fin = parent_net + subs_net * (1 - nci_sub) - ktpl_fund + book_add + extra
    loss = credit_loss * (loans_unsec + bonds_unsec_ex_vhm)
    taxdef = pv_even(deferred_rev * 0.69 * TAX, 35, r) * taxdef_mult
    kdef = pv_even(deferred_rev * 0.69 * (1 - TAX) * (1 - nci_profit) * ktpl, 35, r) if ktpl_def else 0.0
    land = pv_even((LAND_HA - ha_less) * perha, yrs, r) * (1 - nci_profit) * (1 - ktpl)
    sunk = pv_even((spent_land + adv) * recover, yrs, r) * (1 - nci_profit)
    return (core + fin - loss - taxdef - kdef + land + sunk - adv_loss) / SH * 1000


W = A["land_weights"]; SC = A["land_scenarios"]
LAND = [(n, tuple(SC[n]), W[n]) for n in ("tot", "co_so", "xau")]
AX = dict(
    land=LAND,
    perha_mult=[("x0.75", 0.75, 1 / 3), ("x1", 1.0, 1 / 3), ("x1.25", 1.25, 1 / 3)],
    gcore=[("g2", 0.02, 0.25), ("g3", 0.03, 0.50), ("g4", 0.04, 0.25)],
    credit=[("0%", 0.00, 0.60), ("10%", 0.10, 0.25), ("30%", 0.30, 0.15)],
    nci=[("8.5%", 0.085, 0.25), ("20%", 0.20, 0.50), ("31%", 0.31, 0.25)],
    recover=[("100%", A["recover"]["value"], 1.0)],
    taxdef=[("x0.8", 0.8, 0.25), ("x1", 1.0, 0.50), ("x1.2", 1.2, 0.25)],
    ktpl=[("7.25%", KTPL_2025, 0.5), ("9.04%", KTPL_9T, 0.5)],
)


def build_grid(axes, fn):
    """Như ddr2.build_grid: tích Descartes các trục độc lập; trọng số = tích xác suất."""
    for name, lv in axes.items():
        assert abs(sum(p for _, _, p in lv) - 1) < 1e-9, name
    names = list(axes); out = []
    for combo in itertools.product(*[axes[n] for n in names]):
        w = 1.0
        for _, _, p in combo:
            w *= p
        if w == 0:
            continue
        out.append(dict(labels={n: c[0] for n, c in zip(names, combo)}, w=w, v=fn(**{n: c[1] for n, c in zip(names, combo)})))
    return out


def run(axes, r, **opt):
    def fn(land, perha_mult, gcore, credit, nci, recover, taxdef, ktpl, **extra_axes):
        return value(r, gcore, land[0] * perha_mult, land[1], credit, nci, recover, taxdef, ktpl, **opt)
    outs = build_grid(axes, fn)
    v = [o["v"] for o in outs]; w = [o["w"] for o in outs]
    E = sum(a * b for a, b in zip(v, w)) / sum(w)
    P = wpct(v, w, (0.10, 0.25, 0.50, 0.75, 0.90))
    return outs, dict(n=len(v), center_pre=E, P_pre={f"p{int(round(q*100))}": x for q, x in P.items()}, min_pre=min(v), max_pre=max(v))


if __name__ == "__main__":
    _, D = run(AX, 0.135)
    print(f"CONTROL r3 @ r 13,5%: center_pre {D['center_pre']:.3f} n {D['n']} P {D['P_pre']}")
    assert abs(D["center_pre"] - 55233.74714388714) < 0.01, D["center_pre"]
    print("CONTROL OK")
