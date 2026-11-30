"""VGS SOTP r3c (29/11/2026, Bước 8 — áp đính chính skeptic r2; dòng ghi "# r3c"). Kế thừa r3b:
VGS SOTP r3b (29/11/2026, Bước 8 — áp đính chính skeptic r1). Kế thừa r3 nguyên văn + 4 thay đổi ghi "# r3b".
VGS SOTP r3 (29/11/2026) — mù giá thị trường. Cập nhật từ base_r2 (KHÔNG sửa file gốc).
Dữ liệu BCTC đọc từ base_r2/assumptions_r2.json (khoá 10/11) + tham số r3 ở R3 bên dưới (nguồn: inputs/ITEMS_VGS_20261129.md).
Chạy: DD_R_ASOF=2026-11-29 python3 calc/model_r3.py  -> calc/model_out_r3.json"""
import json, itertools, os, sys
from pathlib import Path

HERE = Path(__file__).parent
A = json.load(open(HERE / "base_r2" / "assumptions_r2.json"))
SH = A["shares_m"]
bs, pl = A["bs_20260930"], A["pl"]

# ---------------- tham số r3 (mỗi dòng có nguồn; bậc A/B/C) ----------------
R3 = {
    # #1a KTPL tồn: mã 323 BCTC HN Q3/2026 tr.2 (36,105) + trích 2025 theo tờ trình 02/2026 chưa ghi sổ tới 30/09 (KT 1,101 + PL 1,101) [A]
    "ktpl_balance_323": 36.105, "ktpl_2025_unbooked": 2.202,
    # NCI mã 429 BCTC HN Q3/2026 tr.2 [A] (r2 chưa trừ)
    "nci": 0.179,
    # #1b k = KTPL 2025 / LN lõi HN 2025 = 2,202 / (217,018 − 43,559) [A, mẫu số ước lượng]
    "k_ktpl": 2.202 / (217.018 - 43.559),
    "k_ktpl_cap_sens": 0.10,  # trần NQ 2026 KT ≤5% + PL ≤5% LNST — chỉ độ nhạy [A văn bản, C áp dụng]
    # #3 dự án đô thị: trọng số xấu 0,3 -> 0,4 (cơ sở: tờ trình 05/2026 tr.95–97 — gia hạn GĐ1+GĐ2, chưa xác định giá đất 21,44 ha, NOXH chờ 1/500, tổng mức NOXH tăng) [A sự kiện; w UL]
    "lgc_w": {"bear": 0.4, "base": 0.6},
    # #2 capex duy trì: base = khấu hao (sổ TSCĐ +4–5 tỷ/năm < KH ~12) [A]; độ nhạy 1,5×/2× KH [C]
    "da_bn": 12.0,  # KH 2024 12,62 · 2025 12,01 · 9T/26 9,11 (≈12,1/năm) [A]
    "capex_mult_sens": [1.5, 2.0],
    # #6 SG&A: giữ 1,5% (giữa FY25 1,28% và TTM 1,62%) [A hai chiều]; độ nhạy 1,28% / 1,62%
    "sga_sens": [0.0128, 0.0162],
    # #7 chiết khấu holding lên (liên kết + dự án đô thị) — hiển thị
    "holding_disc_sens": [0.2, 0.3],
    # #3 C: nghĩa vụ tiền đất bổ sung (phần VGS) — khong_cong_bo ⇒ độ nhạy giả định
    "land_fee_sens_bn": [50, 100, 200],
    # #3 B×C: trần LN NOXH 10% tổng chi phí; tỷ trọng NOXH trong vốn ròng khong_cong_bo ⇒ giả định 20%/40%; thời gian thu hồi 3 năm
    "noxh_share_sens": [0.2, 0.4], "noxh_margin_cap": 0.10, "noxh_years": 3,
    # #4 capex môi trường khong_cong_bo ⇒ độ nhạy một lần 10/50 tỷ (CASH_OUTFLOW nếu có số)
    "env_capex_sens_bn": [10, 50],
    # r3b (skeptic r1 killer): tài sản dự án đô thị ngoài XDCB, đối chiếu ảnh BCTC HN Q3/2026
    #  A: TM7 tr.18 tiền bồi thường GPMB 71,472 (ngắn hạn) + 0,187 (dài hạn) — chú thích (*) "sẽ được trừ vào tiền sử dụng đất phải nộp của khu đô thị"
    "lgc_extra_A": 71.472 + 0.187,
    #  B: TM6 tr.17 trả trước nhà thầu xây dựng Coteccons 14,045 + Huy An Vĩnh Phúc 6,898 + Vinaconex 38,021 — phân loại vào dự án là SUY LUẬN (lõi ống không thuê nhà thầu xây dựng); thuyết minh không ghi tên dự án
    "lgc_extra_B": 14.045 + 6.898 + 38.021,
    # r3b độ nhạy C: chênh lãi âm 9T/26 (DT tài chính 32,123 − CP tài chính 42,833 = −10,71) quy năm, sau thuế, vĩnh viễn
    "carry_sens_bn_at": (42.833 - 32.123) * 4 / 3 * 0.8,
}
R2_CTRL = {"ktpl_stock": False, "nci": False, "k": 0.0, "lgc_w": {"bear": 0.3, "base": 0.7}}
R3_BASE = {"ktpl_stock": True, "nci": True, "k": R3["k_ktpl"], "lgc_w": R3["lgc_w"]}
R3B_BASE = {**R3_BASE, "lgc_extra": R3["lgc_extra_A"] + R3["lgc_extra_B"]}  # r3b
# r3c: dự phòng phải trả ngắn hạn 10,022 tỷ (CĐKT HN 30/09/2026 mã 322, tr.2) [A] trừ như nợ tương đương tiền
R3["provision_322"] = 10.022
R3["recv_conc_bn"] = 284.485 + 196.721  # TM5 tr.17: 2 khách hàng, không dự phòng [độ nhạy C, tuổi nợ khong_cong_bo]
R3["gpmb_other_counterparty"] = 71.472 - 44.172
R3C_BASE = {**R3B_BASE, "provision": R3["provision_322"]}  # r3c


def ttm(k):
    return pl["fy25"][k] - pl["9m25"][k] + pl["9m26"][k]


TTM = {k: ttm(k) for k in ["net_rev", "gp", "fin_inc", "fin_exp", "assoc", "sell", "ga", "other", "pbt", "tax", "np_parent"]}
TTM["core_ebit"] = TTM["gp"] - TTM["sell"] - TTM["ga"]


def value(r, P):
    cs, asn, lg = A["core_scenarios"], A["associate_scenarios"], A["legend_city"]
    core = {}
    for s in ["bear", "base", "bull"]:
        c = cs[s]
        sga = P.get("sga", c["sga"])
        np_ = c["rev"] * (c["gpm"] - sga) * (1 - cs["tax"])
        np_ -= P.get("capex_extra_at", 0.0)  # capex duy trì vượt KH (sau thuế), /năm
        epv = np_ / r
        epv_net = epv * (1 - P["k"])  # luồng KTPL = k × EPV lõi (g=0), không áp lên liên kết
        core[s] = (epv_net, c["w"], np_, epv)
    assoc = {
        "bear": (bs["associate_carrying"] * asn["bear"]["factor"], asn["bear"]["w"]),
        "base": (sum(asn["base"]["earn"]) / 3 / r, asn["base"]["w"]),
        "bull": (TTM["assoc"] * asn["bull"]["pe"], asn["bull"]["w"]),
    }
    if "assoc_base_val" in P:
        assoc["base"] = (P["assoc_base_val"], assoc["base"][1])
    if "assoc_w" in P:
        assoc = {k: (assoc[k][0], P["assoc_w"][k]) for k in assoc}
    lgc_net = bs["xdcb_legend_city"] + bs["xdcb_cc4_van_canh"] - bs["vinaconex_bcc_payable_lt"] + P.get("lgc_extra", 0.0)  # r3b
    # nghĩa vụ đất (phần VGS) và hụt giá trị NOXH do trần LN: trừ toàn phần ở mọi nhánh (không nhân hệ số xấu 0,7)
    adj = P.get("land_fee", 0.0)
    if P.get("noxh_share"):
        f = (1 + R3["noxh_margin_cap"]) / (1 + r) ** R3["noxh_years"]
        adj += lgc_net * P["noxh_share"] * (1 - f)
    lgc = {k: (lgc_net * lg["factors"][k][0] - adj, P["lgc_w"][k]) for k in ("bear", "base")}
    hd = P.get("holding_disc", 0.0)
    net_cash = bs["cash"] + bs["htm_deposits"] - bs["st_loans"]
    if P["ktpl_stock"]:
        net_cash -= R3["ktpl_balance_323"] + R3["ktpl_2025_unbooked"]
    net_cash -= P.get("env_capex", 0.0)
    net_cash -= P.get("carry_at", 0.0) / r  # r3b độ nhạy chênh lãi
    net_cash -= P.get("provision", 0.0)  # r3c
    net_cash -= P.get("recv_loss", 0.0)  # r3c độ nhạy C (trước thuế, không lá chắn thuế — cận xấu)
    nci = R3["nci"] if P["nci"] else 0.0
    out = []
    for (ck, (cv, cw, _, _)), (ak, (av, aw)), (lk, (lv, lw)) in itertools.product(core.items(), assoc.items(), lgc.items()):
        eq = cv + (av + lv) * (1 - hd) + net_cash - nci
        out.append({"core": ck, "assoc": ak, "lgc": lk, "eq_bn": eq, "vps": eq / SH * 1000, "w": cw * aw * lw})
    return out, core, assoc, lgc, net_cash, lgc_net, nci


def wq(rows, q):
    rows = sorted(rows, key=lambda x: x["vps"])
    cum = 0
    for x in rows:
        if cum + x["w"] / 2 >= q:
            return x["vps"]
        cum += x["w"]
    return rows[-1]["vps"]


def summarize(r, P):
    rows, core, assoc, lgc, nc, lgc_net, nci = value(r, P)
    assert abs(sum(x["w"] for x in rows) - 1) < 1e-9
    center = sum(x["vps"] * x["w"] for x in rows)
    E = lambda d, i=0: sum(v[0] * v[1] for v in d.values())
    blocks = {"core_gross_vps": sum(v[3] * v[1] for v in core.values()) / SH * 1000,
              "ktpl_flow_vps": -sum(v[3] * P["k"] * v[1] for v in core.values()) / SH * 1000,
              "assoc_vps": E(assoc) / SH * 1000 * (1 - P.get("holding_disc", 0)),
              "lgc_vps": E(lgc) / SH * 1000 * (1 - P.get("holding_disc", 0)),
              "net_cash_vps": nc / SH * 1000, "nci_vps": -nci / SH * 1000}
    return {"r": r, "center": center, "p10": wq(rows, .10), "p25": wq(rows, .25), "p50": wq(rows, .50),
            "p75": wq(rows, .75), "p90": wq(rows, .90), "min": min(x["vps"] for x in rows), "max": max(x["vps"] for x in rows),
            "blocks": blocks,
            "core": {k: {"np_bn": v[2], "epv_gross_bn": v[3], "val_net_ktpl_bn": v[0], "vps": v[0] / SH * 1000, "w": v[1]} for k, v in core.items()},
            "assoc": {k: {"val_bn": v[0], "w": v[1], "vps": v[0] / SH * 1000} for k, v in assoc.items()},
            "lgc": {k: {"val_bn": v[0], "w": v[1], "vps": v[0] / SH * 1000} for k, v in lgc.items()},
            "net_cash_bn": nc, "lgc_net_bn": lgc_net, "n_outcomes": len(rows), "rows": rows}


def C(r, **kw):
    return summarize(r, {**R3C_BASE, **kw})["center"]  # r3c


# ---------------- r (V1) ----------------
sys.path.insert(0, str(HERE))
os.environ.setdefault("DD_R_ASOF", "2026-11-29")
import common  # noqa: E402
RINFO = common.anchor_info()
r0 = RINFO["r"]
if len(sys.argv) > 1:
    r0 = float(sys.argv[1])

# ---------------- control r2 ----------------
ctrl = summarize(0.135, R2_CTRL)["center"]
r2_saved = json.load(open(HERE / "base_r2" / "model_out_r2.json"))["center"]
assert abs(ctrl - r2_saved) < 0.5, (ctrl, r2_saved)

r3_saved = json.load(open(HERE / "model_out_r3.json"))["center"]
ctrl_r3 = summarize(r0, R3_BASE)["center"]
assert abs(ctrl_r3 - r3_saved) < 0.5, (ctrl_r3, r3_saved)
r3b_saved = json.load(open(HERE / "model_out_r3b.json"))["center"]
ctrl_r3b = summarize(r0, R3B_BASE)["center"]
assert abs(ctrl_r3b - r3b_saved) < 0.5, (ctrl_r3b, r3b_saved)
res = summarize(r0, R3C_BASE)  # r3c
res.pop("rows")
res["r_info"] = RINFO
res["control_r3"] = {"center_reproduced": ctrl_r3, "center_model_out_r3": r3_saved}
res["control_r3b"] = {"center_reproduced": ctrl_r3b, "center_model_out_r3b": r3b_saved}
res["control_r2"] = {"center_reproduced": ctrl, "center_model_out_r2": r2_saved, "match": abs(ctrl - r2_saved) < 0.5}

# ---------------- cầu nối r2 -> r3 (cộng dồn, cùng r) ----------------
steps = [("r2 (control)", R2_CTRL),
         ("#1a tồn quỹ KTPL 36,105 + trích 2025 chưa ghi sổ 2,202", {**R2_CTRL, "ktpl_stock": True}),
         ("NCI 0,179 (mã 429)", {**R2_CTRL, "ktpl_stock": True, "nci": True}),
         ("#1b luồng KTPL k=%.2f%% × EPV lõi" % (R3["k_ktpl"] * 100), {**R2_CTRL, "ktpl_stock": True, "nci": True, "k": R3["k_ktpl"]}),
         ("#3 trọng số dự án đô thị xấu 0,3→0,4", R3_BASE),
         ("r3b A: bồi thường GPMB 71,659 (TM7) vào vốn ròng dự án", {**R3_BASE, "lgc_extra": R3["lgc_extra_A"]}),
         ("r3b B: trả trước nhà thầu 58,964 (TM6) vào vốn ròng dự án", R3B_BASE),
         ("r3c: dự phòng phải trả ngắn hạn 10,022 (mã 322)", R3C_BASE)]
bridge, prev = [], None
for name, P in steps:
    c = summarize(r0, P)["center"]
    bridge.append({"step": name, "center": c, "delta": None if prev is None else c - prev})
    prev = c
res["bridge_r2_r3"] = bridge
res["r_change_vs_r2"] = r0 - A["r"]["anchor_r"]

# ---------------- độ nhạy ----------------
res["sens_r"] = {f"{bp:+d}bp": C(r0 + bp / 1e4) for bp in (-100, -50, 50, 100)}
res["sens_beta05"] = {f"{bp:+d}bp": C(r0 + 0.5 * bp / 1e4) for bp in (-100, -50, 50, 100)}
res["E15_center_ke_12_3"] = C(0.123)
res["ke_band"] = {"0.123": C(0.123), "0.134": C(0.134), "0.135": res["center"]}
S = {}
S["ktpl_k_cap_10pct"] = C(r0, k=R3["k_ktpl_cap_sens"])
S["ktpl_k_0"] = C(r0, k=0.0)
for m in R3["capex_mult_sens"]:
    S[f"capex_maint_{m}x_DA"] = C(r0, capex_extra_at=(m - 1) * R3["da_bn"] * (1 - A["core_scenarios"]["tax"]))
for s in R3["sga_sens"]:
    S[f"sga_{s}"] = C(r0, sga=s)
for h in R3["holding_disc_sens"]:
    S[f"holding_disc_{int(h*100)}pct"] = C(r0, holding_disc=h)
for x in R3["land_fee_sens_bn"]:
    S[f"land_fee_{x}bn"] = C(r0, land_fee=x)
for x in R3["noxh_share_sens"]:
    S[f"noxh_cap_share_{x}"] = C(r0, noxh_share=x)
for x in R3["env_capex_sens_bn"]:
    S[f"env_capex_{x}bn"] = C(r0, env_capex=x)
S["lgc_w_r2_0.3"] = C(r0, lgc_w=R2_CTRL["lgc_w"])
S["lgc_w_bear_0.5"] = C(r0, lgc_w={"bear": 0.5, "base": 0.5})
S2 = A["sens_r2"]
ae = A["associate_scenarios"]["base"]["earn"]
S["assoc_base_book"] = C(r0, assoc_base_val=bs["associate_carrying"])
S["assoc_w2_reading_b"] = C(r0, assoc_base_val=(ae[0] + S2["assoc_w2_reading_b_2025"] + ae[2]) / 3 / r0)
S["assoc_m1_mid_weights"] = C(r0, assoc_w=S2["m1_mid_weights"])
S["r3b_excl_B_prepay"] = C(r0, lgc_extra=R3["lgc_extra_A"])
S["r3c_gpmb_only_ban_qlda"] = C(r0, lgc_extra=R3["lgc_extra_A"] + R3["lgc_extra_B"] - R3["gpmb_other_counterparty"])  # r3c
for _p in (0.1, 0.2, 0.3):
    S[f"r3c_recv_loss_{int(_p*100)}pct"] = C(r0, recv_loss=_p * R3["recv_conc_bn"])  # r3c  # r3b: bỏ phần bậc B
S["r3b_assoc_avg3_nonoverlap_9m26x4_3"] = C(r0, assoc_base_val=(ae[0] + ae[1] + 87.628 * 4 / 3) / 3 / r0)  # r3b: bỏ trùng Q4/25
S["r3b_carry_neg_perp"] = C(r0, carry_at=R3["carry_sens_bn_at"])  # r3b độ nhạy C
res["sens"] = {k: {"center": v, "delta_vps": v - res["center"]} for k, v in S.items()}

# ---------------- sàn bảo vệ ----------------
res["floors"] = {
    "bvps_parent": bs["equity_parent"] / SH * 1000,
    "bvps_ex_lgc_assoc_at_bear": (bs["equity_parent"] - (bs["xdcb_legend_city"] + bs["xdcb_cc4_van_canh"] - bs["vinaconex_bcc_payable_lt"] + R3["lgc_extra_A"] + R3["lgc_extra_B"]) * 0.3 - bs["associate_carrying"] * 0.3) / SH * 1000,
    "div_cash_last_vps": 1000.0,  # 10% mệnh giá năm 2025 (BCTN 2025 tr.35 bảng cổ tức; trả 61,49 tỷ LCTT 9T/26)
    "div_cash_avg_2019_2025_vps": (700 + 1000 + 0 + 0 + 0 + 0 + 1000) / 7,
    "div_floor_last_perp": 1000.0 / r0,
    "div_floor_avg_perp": (700 + 1000 + 1000) / 7 / r0,
}

# ---------------- V6 nội bộ (không bày REPORT) ----------------
fcfe = {"2024": 93.57 - 77.0, "2025": 440.68 - 46.96}
v_long = sum(fcfe.values()) / len(fcfe) / r0 / SH * 1000
res["V6_internal"] = {"V_ngan": res["center"], "V_dai_fcfe_avg2y": v_long, "fcfe_bn": fcfe,
                      "D": abs(__import__("math").log(res["center"] / v_long)),
                      "note": "chưa qua tiêu chí khoá trước, chỉ theo dõi. CFO 9T/26 40,31 vs 9T/25 609,32 (trượt CFO) ⇒ theo V6 chỉ dùng V_ngắn; capex mã 21 gồm chi Legend City (không tách được) ⇒ FCFE 2 năm là xấp xỉ thô."}
res["ttm"] = TTM
res["params_r3"] = R3
json.dump(res, open(HERE / "model_out_r3c.json", "w"), indent=1, ensure_ascii=False)

rd = lambda v: round(v) if isinstance(v, float) else v
print("r", round(r0, 4), RINFO["dep_asof"])
print("CONTROL r2 center @13,5%:", round(ctrl), "(model_out_r2.json:", round(r2_saved), ")")
print("CONTROL r3:", round(ctrl_r3), round(r3_saved), "r3b:", round(ctrl_r3b), round(r3b_saved)); print("r3c center", round(res["center"]), "P10/P25/P50/P75/P90", [round(res[k]) for k in ("p10", "p25", "p50", "p75", "p90")], "min/max", round(res["min"]), round(res["max"]))
for b in bridge:
    print("  bridge", b["step"], round(b["center"]), "" if b["delta"] is None else f"{b['delta']:+.0f}")
print("blocks", {k: round(v) for k, v in res["blocks"].items()})
print("core", {k: (round(v["np_bn"], 1), round(v["vps"])) for k, v in res["core"].items()})
print("assoc", {k: round(v["vps"]) for k, v in res["assoc"].items()}, "lgc", {k: round(v["vps"]) for k, v in res["lgc"].items()})
print("sens_r", {k: round(v) for k, v in res["sens_r"].items()}, "beta05", {k: round(v) for k, v in res["sens_beta05"].items()})
print("E15 @12,3%", round(res["E15_center_ke_12_3"]), "band", {k: round(v) for k, v in res["ke_band"].items()})
for k, v in res["sens"].items():
    print("  sens", k, round(v["center"]), f"{v['delta_vps']:+.0f}")
print("floors", {k: round(v) for k, v in res["floors"].items()})
print("V6", round(v_long), round(res["V6_internal"]["D"], 3))
