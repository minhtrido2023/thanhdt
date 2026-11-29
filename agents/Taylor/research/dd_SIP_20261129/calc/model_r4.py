"""SIP — mô hình r4 (cập nhật DD, mốc dữ liệu 30/09/2026, as-of 29/11/2026). ĐỊNH GIÁ MÙ GIÁ.
Import nguyên lõi r3 (calc/base_r3/model_core.py, KHÔNG sửa). Chỉ đổi theo inputs/ITEMS_OPEN_20261129.md (bậc A/B);
bậc C chỉ độ nhạy. Chạy: python3 calc/model_r4.py  ⇒ in CONTROL r3, cầu r3→r4, phân phối, độ nhạy; ghi calc/r4_output.json.
"""
import itertools, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "base_r3"))
import model_core as M  # noqa: E402
from wpct import wpct  # noqa: E402

sys.path.insert(0, "/home/trido/thanhdt/WorkingClaude")
from deposit_rate_vn import effective_deposit_rate  # noqa: E402

# ---------------- r (V1) ----------------
R_ANCHOR, ANCHOR_DATE = 0.135, "2026-11-03"
_dn = effective_deposit_rate("2026-11-29"); _da = effective_deposit_rate(ANCHOR_DATE)
R = round(R_ANCHOR + 1.0 * (_dn["rate"] - _da["rate"]), 6)

# ---------------- dữ kiện mới (ITEMS_OPEN_20261129) ----------------
KTPL_2026 = 97.5 / 1322.9          # #8: trích 2026 (9T, Q3 TM) / LNST mẹ 2025 kiểm toán = 7,37%
KTPL_2025 = M.KTPL_2025            # 7,25% (r3)
LEASE = dict(y1=1.251, y2_5=49.591, gt5=324.754)  # #1 TM33 6T soát xét tr.58 (30/06/2026), tỷ
LEASE_N_BASE = 30                  # giả định rải đều phần >5 năm (C) — độ nhạy 20/45
VAT, DTL = 890.5, 123.7            # #2 CĐKT Q3 (TM17/TM31.3 6T soát xét: 878,4 / 125,1 tại 30/06)
DIV_PS = 4500.0                    # #9 NQ HĐQT 5361 03/11/2026: 45% mệnh giá, GDKHQ 19/11, ĐKCC 20/11
ADV_LOSS_FULL = 643.7              # #7 (TM8: 635,5 là phải thu BLQ)


def pv_sched(flows, r):
    return sum(c / (1 + r) ** (t + 0.5) for t, c in enumerate(flows))


def lease_excess(r, N=LEASE_N_BASE):
    """#1 PV cam kết thuê VƯỢT mức 1,251 tỷ/năm đang chạy trong chi phí lõi; sau thuế, phần mẹ."""
    sched = [LEASE["y1"]] + [LEASE["y2_5"] / 4] * 4 + [LEASE["gt5"] / N] * N
    base = [LEASE["y1"]] * len(sched)
    return (pv_sched(sched, r) - pv_sched(base, r)) * (1 - M.TAX) * (1 - M.nci_profit)


def value4(r, gcore, perha, yrs, credit, nci_sub, recover, taxdef_mult, ktpl, *, ktpl_method="flow",
           lease_N=None, vat_mult=0.0, ha_less=0.0, gpm_mult=1.0, adv_loss=0.0, rights=0.0):
    """Tái hiện M.value (ronic_ke=True) + các điểm r4.
    ktpl_method: 'old' = r3 nhân (1−k) vào lõi; 'flow' = r4: trừ k×NOPAT/(r−g); 'none' = không trừ dòng trích ở lõi."""
    pe = 1 / r
    nopat = ((M.core_gp * gpm_mult) * M.k - M.sga * M.k) * (1 - M.TAX) + M.assoc * M.k
    nopat *= (1 - M.nci_profit)
    if ktpl_method == "old":
        core = nopat * (1 - ktpl) * pe
    elif ktpl_method == "flow":
        core = nopat * pe - ktpl * nopat / (r - gcore)
    elif ktpl_method == "none":
        core = nopat * pe
    else:
        raise ValueError(ktpl_method)
    extra = vat_mult * (VAT - DTL) * (1 - M.nci_profit)
    fin = M.parent_net + M.subs_net * (1 - nci_sub) - M.ktpl_fund + M.BOOK_ADD + extra
    loss = credit * (M.loans_unsec + M.bonds_unsec_ex_vhm)
    taxdef = M.pv_even(M.deferred_rev * 0.69 * M.TAX, 35, r) * taxdef_mult
    kdef = M.pv_even(M.deferred_rev * 0.69 * (1 - M.TAX) * (1 - M.nci_profit) * ktpl, 35, r)
    land = M.pv_even((M.LAND_HA - ha_less) * perha, yrs, r) * (1 - M.nci_profit) * (1 - ktpl)
    sunk = M.pv_even((M.spent_land + M.ADV) * recover, yrs, r) * (1 - M.nci_profit)
    lease = lease_excess(r, lease_N) if lease_N else 0.0
    return (core + fin - loss - taxdef - kdef + land + sunk - adv_loss - lease) / M.SH * 1000 - rights


# ---------------- trục ----------------
AX_R3 = dict(M.AX)
AX_KEYS_EXTRA = ("ha", "gpm", "vat")


def axes(step):
    """Cầu từng bước: mỗi bước thêm MỘT hạng mục so với bước trước."""
    a = dict(AX_R3)
    a["ha"] = [("0ha", 0.0, 1.0)]; a["gpm"] = [("x1", 1.0, 1.0)]; a["vat"] = [("0", 0.0, 1.0)]
    opt = dict(ktpl_method="old", lease_N=None)
    if step >= 1:   # #8a tỉ lệ đúng cơ sở
        a["ktpl"] = [("7.25%", KTPL_2025, 0.5), ("7.37%", KTPL_2026, 0.5)]
    if step >= 2:   # #8b phương pháp dòng trích
        opt["ktpl_method"] = "flow"
    if step >= 3:   # #1 G16
        opt["lease_N"] = LEASE_N_BASE
    if step >= 4:   # #2 VAT − DTL
        a["vat"] = [("sổ", 1.0, 0.75), ("0", 0.0, 0.25)]
    if step >= 5:   # #3 NCI
        a["nci"] = [("9.9%", 0.099, 0.40), ("20%", 0.20, 0.40), ("31%", 0.31, 0.20)]
    if step >= 6:   # #4 ha đã cho thuê 9T26
        a["ha"] = [("21.5ha", 21.5, 0.5), ("43ha", 43.0, 0.5)]
    if step >= 7:   # #12 GPM
        a["gpm"] = [("x1", 1.0, 0.65), ("x0.9457", 0.9457, 0.35)]
    return a, opt


def run4(ax, r, **opt):
    names = list(ax)
    for n in names:
        assert abs(sum(p for _, _, p in ax[n]) - 1) < 1e-9, n
    v, w = [], []
    for combo in itertools.product(*[ax[n] for n in names]):
        x = {n: c[1] for n, c in zip(names, combo)}
        wt = 1.0
        for c in combo:
            wt *= c[2]
        v.append(value4(r, x["gcore"], x["land"][0] * x["perha_mult"], x["land"][1], x["credit"], x["nci"],
                        x["recover"], x["taxdef"], x["ktpl"], vat_mult=x["vat"], ha_less=x["ha"], gpm_mult=x["gpm"], **opt))
        w.append(wt)
    E = sum(a * b for a, b in zip(v, w)) / sum(w)
    P = wpct(v, w, (0.10, 0.25, 0.50, 0.75, 0.90))
    return dict(n=len(v), center=E, p10=P[0.10], p25=P[0.25], p50=P[0.50], p75=P[0.75], p90=P[0.90], min=min(v), max=max(v))


def post(d):
    return {k: (x - DIV_PS if k != "n" else x) for k, x in d.items()}


def main():
    out = {}
    # CONTROL 1: r3 gốc
    _, D3 = M.run(M.AX, 0.135)
    assert abs(D3["center_pre"] - 55233.74714388714) < 0.01
    # CONTROL 2: value4(old) ≡ M.value trên toàn lưới r3
    a0, o0 = axes(0)
    c0 = run4(a0, 0.135, **o0)
    assert abs(c0["center"] - D3["center_pre"]) < 1e-6, c0["center"]
    print(f"CONTROL r3 @13,5%: center_pre {D3['center_pre']:.3f} (value4 old {c0['center']:.3f}) OK")
    out["control"] = dict(r3_center_pre=D3["center_pre"], value4_old=c0["center"], r3_P=D3["P_pre"])

    print(f"r = {R:.4f} (lãi 12T hiệu dụng 29/11 {_dn['rate_pct']}% [{_dn['rate_source']}, cập nhật {_dn['last_update']}] − neo 03/11 {_da['rate_pct']}%)")
    out["r"] = dict(r=R, now=_dn, anchor=_da)

    labels = ["r3 (control)", "#8a KTPL 9,04%→7,37% (cách cũ)", "#8b KTPL trừ k×NOPAT/(r−g) ở lõi",
              "#1 G16 PV thuê vượt run-rate (N=30)", "#2 VAT−DTL 766,8 (p sổ 0,75)", "#3 NCI 9,9/20/31 (0,4/0,4/0,2)",
              "#4 ha đã thuê 9T26 21,5/43 (đều)", "#12 GPM ×0,9457 p0,35"]
    bridge, prev = [], None
    for s, lab in enumerate(labels):
        a, o = axes(s)
        d = run4(a, R if s else 0.135, **o) if s else c0
        bridge.append(dict(step=s, item=lab, center_pre=d["center"], delta=(d["center"] - prev) if prev is not None else 0.0))
        prev = d["center"]
    if abs(R - 0.135) > 1e-9:
        bridge.insert(1, dict(step="r", item=f"r 13,5%→{R:.2%}", center_pre=None, delta=None))
    bridge.append(dict(step=8, item="#9 trừ cổ tức tiền 4.500 đ/cp (GDKHQ 19/11)", center_pre=prev - DIV_PS, delta=-DIV_PS))
    print("\nCẦU r3 → r4 (đ/cp, trước CK thanh khoản):")
    for b in bridge:
        if b["center_pre"] is not None:
            print(f"  {str(b['step']):>2} {b['item']:<45} {b['center_pre']:>10,.0f}  Δ {b['delta']:>+8,.0f}")
    out["bridge"] = bridge

    AX4, OPT4 = axes(7)
    D = run4(AX4, R, **OPT4)
    out["r4_pre_rights"] = D; out["r4_post_rights"] = post(D)
    print("\nr4 TRƯỚC quyền:", {k: round(x) for k, x in D.items()})
    print("r4 SAU quyền  :", {k: round(x) for k, x in post(D).items()})

    sens = {}
    for bp in (-100, -50, 50, 100):
        sens[f"{bp:+d}bp"] = run4(AX4, R + bp / 1e4, **OPT4)["center"] - DIV_PS
    for ke in (0.123, 0.134):
        sens[f"Ke {ke:.1%}"] = run4(AX4, ke, **OPT4)["center"] - DIV_PS
    out["r_sens_post"] = sens
    print("\nĐộ nhạy r (tâm SAU quyền):", {k: round(x) for k, x in sens.items()})
    c = D["center"] - DIV_PS
    print(f"E15 Tâm @ Ke 12,3%: {sens['Ke 12.3%']:,.0f} đ/cp ({sens['Ke 12.3%']/c-1:+.1%} so với tâm base)")

    # biến thể (mỗi dòng đổi MỘT thứ so với r4), tâm SAU quyền
    var = {}
    def vrun(label, ax=None, **o):
        oo = dict(OPT4); oo.update(o)
        var[label] = run4(ax or AX4, R, **oo)["center"] - DIV_PS
    vrun("KTPL: không trừ dòng trích ở lõi", ktpl_method="none")
    vrun("KTPL: cách cũ r3 (1−k)", ktpl_method="old")
    vrun("G16: rải >5 năm trong 20 năm", lease_N=20)
    vrun("G16: rải >5 năm trong 45 năm", lease_N=45)
    vrun("G16: không trừ", lease_N=None)
    vrun("#7 mất trọn tạm ứng 643,7 (C)", adv_loss=ADV_LOSS_FULL)
    for nm, lv in [("VAT−DTL: 0 (p1)", [("0", 0.0, 1.0)]), ("NCI: 9,9% cố định (A)", None), ("NCI: trục r3 8,5/20/31", None),
                   ("ha: 0 (r3)", [("0", 0.0, 1.0)]), ("ha: 60 ha", [("60", 60.0, 1.0)]), ("GPM: ×1 (p1)", [("x1", 1.0, 1.0)]),
                   ("perha ×0,75 cố định", None), ("perha ×1,25 cố định", None), ("tín dụng 30% cố định (C)", None),
                   ("recover 60% (C)", None)]:
        ax = dict(AX4)
        if nm.startswith("VAT"): ax["vat"] = lv
        elif nm.startswith("ha"): ax["ha"] = lv
        elif nm.startswith("GPM"): ax["gpm"] = lv
        elif nm == "NCI: 9,9% cố định (A)": ax["nci"] = [("9.9", 0.099, 1.0)]
        elif nm.startswith("NCI: trục r3"): ax["nci"] = M.AX["nci"]
        elif nm == "perha ×0,75 cố định": ax["perha_mult"] = [("x.75", 0.75, 1.0)]
        elif nm == "perha ×1,25 cố định": ax["perha_mult"] = [("x1.25", 1.25, 1.0)]
        elif nm.startswith("tín dụng"): ax["credit"] = [("30", 0.30, 1.0)]
        elif nm.startswith("recover"): ax["recover"] = [("60", 0.60, 1.0)]
        vrun(nm, ax)
    out["variants_post"] = {k: dict(center=x, delta=x - c) for k, x in var.items()}
    print("\nBiến thể (tâm SAU quyền, Δ so với r4):")
    for k_, x in var.items():
        print(f"  {k_:<38} {x:>10,.0f}  Δ {x - c:>+8,.0f}")

    # #5 kiểm chéo 12 tỷ/ha
    usd_m2, fx = 179.6, 26000
    gross = usd_m2 * 1e4 * fx / 1e9
    xc = dict(gross_ty_ha=gross, margin_hist=0.69, net_at_ask_hist_margin=gross * 0.69 * (1 - M.TAX))
    xc["band"] = [12 * 0.75, 12 * 1.25]
    xc["implied_price_cut_for_12_at_50pct_margin"] = 1 - 12 / (gross * 0.50 * (1 - M.TAX))
    out["crosscheck_perha"] = xc
    print(f"\n#5 kiểm chéo: giá gộp {gross:.1f} tỷ/ha × biên 69% × (1−20%) = {xc['net_at_ask_hist_margin']:.1f} tỷ/ha (dải ×0,75–1,25: 9–15)")

    # Sàn bảo vệ (CĐKT, không thị giá)
    div_total = DIV_PS * M.SH / 1000
    grp_net = M.parent_net + M.subs_net
    floor = dict(
        parent_only_pre=(M.parent_net - M.ktpl_fund) / M.SH * 1000,
        parent_only_post=(M.parent_net - M.ktpl_fund - div_total) / M.SH * 1000,
        group_attrib_pre=(M.parent_net + M.subs_net * (1 - 0.099) - M.ktpl_fund) / M.SH * 1000,
        group_attrib_post=(M.parent_net + M.subs_net * (1 - 0.099) - M.ktpl_fund - div_total) / M.SH * 1000,
        parent_net_ty=M.parent_net, subs_net_ty=M.subs_net, group_net_ty=grp_net, div_total_ty=div_total)
    out["floor"] = floor
    print("Sàn:", {k: round(x) for k, x in floor.items()})

    # V6 (nội bộ): V_ngắn = sàn HN thuộc mẹ sau quyền + PV 5 năm NOPAT lõi; V_dài = tâm r4 sau quyền
    nopat = ((M.core_gp * M.k - M.sga * M.k) * (1 - M.TAX) + M.assoc * M.k) * (1 - M.nci_profit)
    pv5 = pv_sched([nopat * (1 - KTPL_2026)] * 5, R)
    out["V6_internal"] = dict(V_ngan=floor["group_attrib_post"] + pv5 / M.SH * 1000, V_dai=c,
                              definition="V_ngắn = tài sản tài chính ròng HN thuộc mẹ (NCI 9,9%) − KTPL − cổ tức 4.500 + PV 5 năm NOPAT lõi sau KTPL; V_dài = tâm kỳ vọng r4 sau quyền")
    out["lease_excess_ty_base"] = lease_excess(R)
    out["ktpl_rates"] = dict(k2026=KTPL_2026, k2025=KTPL_2025, r3_9t=M.KTPL_9T)
    json.dump(out, open(os.path.join(HERE, "r4_output.json"), "w"), ensure_ascii=False, indent=1, default=float)
    print("\n→ calc/r4_output.json")


if __name__ == "__main__":
    main()
