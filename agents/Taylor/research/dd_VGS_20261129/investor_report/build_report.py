"""Biểu đồ + PDF + HTML cho báo cáo DD nhà đầu tư VGS (dữ liệu tài chính đến 30/09/2026; giá đóng cửa 27/11/2026).

Chạy:  /home/trido/thanhdt/wc_venv/bin/python -I build_report.py [figs|pdf|html|all]
Nguồn số (không tạo số định giá mới):
  ../calc/model_out_r3c.json          — tâm, P10–P90, khối SOTP, kết cục (dựng lại 18 kết cục = tích 3 lõi × 3 liên kết × 2 dự án), độ nhạy
  ../post_lock/post_lock_out_r3c.json — giá DNSE 27/11/2026, ADV, chiết khấu thanh khoản, định giá ngược, V_mkt
  figs/price_raw.csv                  — tav2_bq.ticker (cache local) VGS Close/Price 27/11/2025–27/11/2026
  BQ ticker_financial (cache local)   — doanh thu/LNST quý, biên gộp 12T
  BCTN 2025, BCTC HN Q3/2026 (thuyết minh 5, CĐKT, LCTT) — số kế toán dẫn trong REPORT đã phản biện.
Mỗi hình ghi kèm CSV dữ liệu vẽ (figs/fig_XX_*.csv).
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DIR = os.path.dirname(HERE)
FIGS = os.path.join(HERE, "figs")
STEM = "VGS_DD_investor_report_20261129"

NAVY, ACCENT, GREY, LIGHT, GREEN, MID = "#1F3A5F", "#C8553D", "#9AA5B1", "#D9DEE4", "#2E7D5B", "#6B8FB5"
SK = "/home/trido/.claude/skills/dd-investor-report"
FONT = SK + "/fonts/BeVietnamPro-Regular.ttf"
FONT_B = SK + "/fonts/BeVietnamPro-Bold.ttf"

M = json.load(open(os.path.join(DIR, "calc", "model_out_r3c.json"), encoding="utf-8"))
PL = json.load(open(os.path.join(DIR, "post_lock", "post_lock_out_r3c.json"), encoding="utf-8"))
H1 = PL["sizes"]["1bn_adv250"]
PRICE = PL["price"]                     # 18.700, DNSE close_price 27/11/2026
DISC = H1["disc"]                       # 0,97% (lệnh 1 tỷ, ADV250 6,13 tỷ)
C_PRE, C_POST = M["center"], H1["center"]
P10, P50, P90 = H1["p10"], H1["p50"], H1["p90"]


def vn(x, d=0):
    s = f"{x:,.{d}f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".")


def outcomes():
    """18 kết cục: lõi (3) × liên kết (3) × dự án (2); cộng tiền ròng + NCI (khớp center/min/max model_out)."""
    B = M["blocks"]; v, w = [], []
    for c in ("bear", "base", "bull"):
        for a in ("bear", "base", "bull"):
            for g in ("bear", "base"):
                v.append(M["core"][c]["vps"] + M["assoc"][a]["vps"] + M["lgc"][g]["vps"] + B["net_cash_vps"] + B["nci_vps"])
                w.append(M["core"][c]["w"] * M["assoc"][a]["w"] * M["lgc"][g]["w"])
    assert abs(sum(x * y for x, y in zip(v, w)) - C_PRE) < 1 and abs(min(v) - M["min"]) < 1 and abs(max(v) - M["max"]) < 1
    return v, w


def setup_mpl():
    import matplotlib
    matplotlib.use("Agg")
    from matplotlib import font_manager as fm
    import matplotlib.pyplot as plt
    for f in (FONT, FONT_B):
        fm.fontManager.addfont(f)
    plt.rcParams.update({
        "font.family": "Be Vietnam Pro", "font.size": 9, "axes.titlesize": 9.8,
        "axes.titleweight": "bold", "axes.titlelocation": "left",
        "axes.spines.top": False, "axes.spines.right": False,
        "axes.edgecolor": "#555", "axes.labelcolor": "#333", "xtick.color": "#333",
        "ytick.color": "#333", "figure.facecolor": "white", "savefig.facecolor": "white",
        "axes.grid": True, "grid.color": "#ECEFF2", "grid.linewidth": 0.8, "axes.axisbelow": True})
    return plt


def save(fig, name, source, df=None):
    import textwrap
    fig.text(0.01, 0.01, "\n".join(textwrap.wrap(source, 150)), fontsize=6.6, color="#666", ha="left", va="bottom")
    fig.savefig(os.path.join(FIGS, name + ".png"), dpi=200)
    if df is not None:
        df.to_csv(os.path.join(FIGS, name + ".csv"), index=False)


def figs():
    import numpy as np
    import pandas as pd
    plt = setup_mpl()
    from matplotlib.patches import FancyBboxPatch
    B = M["blocks"]
    vals, wts = outcomes()
    vals_post = np.array(vals) * (1 - DISC); wts = np.array(wts)
    pct_below = float(wts[vals_post < PRICE].sum())
    hold = B["assoc_vps"] + B["lgc_vps"]

    # 00. Hero: chuỗi giá trị + cơ cấu giá trị + thanh định giá
    fig = plt.figure(figsize=(7.4, 3.0))
    ax = fig.add_axes([0, 0.12, 1, 0.88]); ax.axis("off"); ax.set_xlim(0, 100); ax.set_ylim(0, 40)
    chain = [("Thép cuộn", "HRC đầu vào"), ("Ống, tôn mạ", "600 nghìn t/năm"),
             ("Phân phối", "bán nội địa"), ("Công trình", "ống hàn +5,2%")]
    for i, (a, b) in enumerate(chain):
        x = 2 + i * 12.2
        ax.add_patch(FancyBboxPatch((x, 26), 10.6, 9.5, boxstyle="round,pad=0.3", fc=NAVY if i == 1 else "#E8EDF3", ec="none"))
        ax.text(x + 5.3, 32.4, a, ha="center", va="center", fontsize=7.2, fontweight="bold", color="white" if i == 1 else NAVY)
        ax.text(x + 5.3, 28.6, b, ha="center", va="center", fontsize=6.3, color="white" if i == 1 else "#445")
        if i < 3:
            ax.annotate("", (x + 12.0, 30.7), (x + 10.9, 30.7), arrowprops=dict(arrowstyle="->", color=GREY))
    ax.text(2, 38.3, "Chuỗi giá trị lõi: gia công ống thép, biên gộp mỏng", fontsize=8.6, fontweight="bold", color=NAVY)
    ax.add_patch(FancyBboxPatch((53, 25.6), 45, 10.3, boxstyle="round,pad=0.3", fc="#F6E3DE", ec="none"))
    ax.text(55, 33.4, f"{vn(hold / C_PRE * 100)}%", fontsize=15, fontweight="bold", color=ACCENT, va="center")
    ax.text(64, 33.4, "giá trị nằm ở liên kết 28,6% + dự án đô thị", fontsize=7.4, color="#333", va="center")
    ax.text(55, 28.3, f"Lõi + tiền ròng: {vn(PL['reverse_blocks']['core_net_plus_cash'])} đ/cp, thấp hơn giá {vn(PRICE)}", fontsize=7.0, color="#333", va="center")
    y0 = 9; lo, hi = 14_000, 38_000
    X = lambda v: 4 + (v - lo) / (hi - lo) * 92
    ax.text(2, 21.2, "Giá 27/11/2026 so với vùng giá trị hợp lý sau chiết khấu thanh khoản (P10–P90)", fontsize=8.6, fontweight="bold", color=NAVY)
    ax.add_patch(plt.Rectangle((X(lo), y0), X(hi) - X(lo), 4, color="#EEF1F4", lw=0))
    ax.add_patch(plt.Rectangle((X(P10), y0), X(P90) - X(P10), 4, color=NAVY, alpha=0.85, lw=0))
    ax.plot([X(C_POST)] * 2, [y0 - 1.2, y0 + 5.2], color="white", lw=2.2)
    ax.plot([X(PRICE)] * 2, [y0 - 2.5, y0 + 6.5], color=ACCENT, lw=2.4)
    ax.text(X(PRICE), y0 + 7.3, f"Giá {vn(PRICE)}", ha="center", fontsize=7.8, color=ACCENT, fontweight="bold")
    ax.text(X(P10), y0 - 3.6, vn(P10), ha="center", fontsize=7.2, color=NAVY)
    ax.text(X(P90), y0 - 3.6, vn(P90), ha="center", fontsize=7.2, color=NAVY)
    ax.text(X(C_POST), y0 + 7.3, f"Tâm {vn(C_POST)}", ha="center", fontsize=7.8, color=NAVY, fontweight="bold")
    for v in range(16_000, 38_001, 4_000):
        ax.text(X(v), y0 - 7.2, f"{v // 1000}k", ha="center", fontsize=6.4, color="#888")
    save(fig, "fig_00_hero", "Nguồn: BCTN 2025 (công suất, sản phẩm); đọc ngành độc lập 31/10/2026 (ống hàn bán 6T/2026 +5,2%, VSA); mô hình định giá của nhóm nghiên cứu (dữ liệu đến 30/09/2026, 18 kết cục, CK thanh khoản 0,97% cho lệnh 1 tỷ); giá DNSE 27/11/2026.",
         pd.DataFrame({"muc": ["gia", "p10", "tam", "p90", "lien_ket_du_an_vps", "loi_tien_rong_vps"],
                       "gia_tri": [PRICE, P10, C_POST, P90, hold, PL["reverse_blocks"]["core_net_plus_cash"]]}))
    plt.close(fig)

    # 01. SOTP waterfall
    parts = [("Lõi ống thép\n(EPV, g = 0)", B["core_gross_vps"]), ("Trích quỹ\nKT-PL", B["ktpl_flow_vps"]),
             ("Liên kết\n28,6%", B["assoc_vps"]), ("Dự án đô thị\n(giá gốc)", B["lgc_vps"]),
             ("Tiền ròng", B["net_cash_vps"]), ("Lợi ích\nthiểu số", B["nci_vps"])]
    fig, ax = plt.subplots(figsize=(7.2, 3.1))
    cum = 0
    for i, (lab, v) in enumerate(parts):
        bottom = cum if v >= 0 else cum + v
        ax.bar(i, abs(v), bottom=bottom, color=NAVY if i == 0 else (MID if v > 0 else ACCENT), width=0.62)
        ax.text(i, cum + max(v, 0) + 450, ("+" if v > 0 and i else "") + vn(v), ha="center", fontsize=7.8, fontweight="bold")
        cum += v
    ax.bar(6, cum, color=GREEN, width=0.62); ax.text(6, cum + 450, vn(cum), ha="center", fontsize=8.2, fontweight="bold")
    ax.axhline(PRICE, color=ACCENT, ls="--", lw=1.2); ax.text(-0.45, PRICE + 350, f"Giá {vn(PRICE)}", color=ACCENT, ha="left", fontsize=7.6)
    ax.set_xticks(range(7), [p[0] for p in parts] + ["Tâm có trọng số\n(trước CK)"], fontsize=7.0)
    ax.set_ylabel("đ/cổ phiếu"); ax.set_ylim(0, 31000); ax.yaxis.set_major_formatter(lambda v, p: vn(v))
    ax.set_title("Lõi ống thép + tiền ròng ≈ 13.348 đ, thấp hơn giá; phần còn lại là liên kết và dự án đô thị")
    fig.tight_layout(rect=(0, 0.07, 1, 1))
    save(fig, "fig_01_sotp", "Nguồn: mô hình SOTP của nhóm nghiên cứu, giá trị kỳ vọng có trọng số từng khối, r 13,5%, trước chiết khấu thanh khoản. Tiền ròng = tiền + tiền gửi đáo hạn − vay ngắn hạn − quỹ KT-PL tồn − dự phòng phải trả.",
         pd.DataFrame([(p[0].replace("\n", " "), p[1]) for p in parts] + [("tam_truoc_CK", cum)], columns=["khoi", "dong_cp"]))
    plt.close(fig)

    # 02. Doanh thu quý + LNST + biên gộp 12T (BQ)
    fin = pd.read_parquet("/home/trido/thanhdt/WorkingClaude/data/bq_cache/ticker_financial.parquet", filters=[("ticker", "==", "VGS")])
    fin = fin.sort_values("time")
    fin = fin[(fin["quarter"] >= "2024Q1") & (fin["quarter"] <= "2026Q3")].reset_index(drop=True)
    fin["rev"] = fin["Revenue_P0"] / 1e9; fin["np"] = fin["NP_P0"] / 1e9; fin["gpm_ttm"] = fin["GPM_P0"] * 100
    fin["lab"] = fin["quarter"].str[4:] + "/" + fin["quarter"].str[2:4]
    x = np.arange(len(fin)); is26 = fin["quarter"].str.startswith("2026")
    fig, ax = plt.subplots(figsize=(7.2, 3.0))
    ax.bar(x, fin["rev"], color=np.where(is26, NAVY, LIGHT), width=0.68, label="Doanh thu quý")
    ax2 = ax.twinx(); ax2.grid(False); ax2.spines["right"].set_visible(True)
    ax2.plot(x, fin["np"], color=ACCENT, marker="o", ms=3.5, lw=1.5, label="LNST cổ đông mẹ (trục phải)")
    for i, v in enumerate(fin["np"]):
        ax2.text(i, v + 4, vn(v, 0), ha="center", fontsize=6.6, color=ACCENT)
    for i, g in enumerate(fin["gpm_ttm"]):
        ax.text(i, 80, vn(g, 1) + "%", ha="center", fontsize=6.2, color="white" if is26[i] else "#333")
    ax.set_xticks(x, fin["lab"], fontsize=7.4); ax.set_ylabel("doanh thu, tỷ đồng"); ax2.set_ylabel("LNST, tỷ đồng")
    ax.set_ylim(0, 2800); ax2.set_ylim(0, 120)
    h1, l1 = ax.get_legend_handles_labels(); h2, l2 = ax2.get_legend_handles_labels()
    ax.legend(h1 + h2, l1 + l2, fontsize=7.2, frameon=False, loc="upper left", ncol=2)
    ax.set_title("LNST quý lên 96 tỷ ở Q3/2026; biên gộp 12 tháng (số trong cột) từ 2,3% lên 4,3%")
    fig.tight_layout(rect=(0, 0.08, 1, 1))
    save(fig, "fig_02_quarterly", "Nguồn: tav2_bq.ticker_financial (Revenue_P0 = doanh thu quý trước giảm trừ, NP_P0, GPM_P0 = biên gộp 12 tháng), cache 29/11/2026. Q3/2026 khớp BCTC HN Q3/2026: LNST mẹ 96,2 tỷ; doanh thu thuần 2.138,7 tỷ (BQ 2.151,6 trước giảm trừ).",
         fin[["quarter", "rev", "np", "gpm_ttm"]])
    plt.close(fig)

    # 03. Phải thu tập trung + CFO vs LNST
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(7.2, 3.0), gridspec_kw={"width_ratios": [1, 1.25]})
    rc = pd.DataFrame({"moc": ["01/01/2026", "30/09/2026"], "kh_a": [8.0, 284.5], "kh_b": [69.1, 196.7], "tong": [262.6, 651.1]})
    rc["khac"] = rc["tong"] - rc["kh_a"] - rc["kh_b"]
    xi = np.arange(2)
    a1.bar(xi, rc["kh_a"], color=ACCENT, width=0.55, label="Khách hàng A")
    a1.bar(xi, rc["kh_b"], bottom=rc["kh_a"], color="#E39A8A", width=0.55, label="Khách hàng B")
    a1.bar(xi, rc["khac"], bottom=rc["kh_a"] + rc["kh_b"], color=LIGHT, width=0.55, label="Khách hàng khác")
    for i in range(2):
        a1.text(i, rc["tong"][i] + 12, vn(rc["tong"][i], 1), ha="center", fontsize=7.6, fontweight="bold")
    a1.text(1, 240, "2 khách\n481,2 tỷ\n(74%)", ha="center", fontsize=7, color="white", fontweight="bold")
    a1.set_xticks(xi, rc["moc"], fontsize=7.4); a1.set_ylabel("tỷ đồng"); a1.set_ylim(0, 760)
    a1.legend(fontsize=6.4, frameon=False, loc="upper left"); a1.set_title("Phải thu khách hàng ×2,5 trong 9 tháng", fontsize=8.8)
    cf = pd.DataFrame({"ky": ["2024", "2025", "9T/2026"], "lnst": [109.9, 217.0, 199.3], "cfo": [93.6, 440.7, 40.3]})
    xx = np.arange(3)
    a2.bar(xx - 0.18, cf["lnst"], 0.36, color=LIGHT, label="LNST"); a2.bar(xx + 0.18, cf["cfo"], 0.36, color=NAVY, label="Dòng tiền kinh doanh")
    for i in range(3):
        a2.text(xx[i] - 0.18, cf["lnst"][i] + 8, vn(cf["lnst"][i], 1), ha="center", fontsize=6.6)
        a2.text(xx[i] + 0.18, cf["cfo"][i] + 8, vn(cf["cfo"][i], 1), ha="center", fontsize=6.6)
    a2.set_xticks(xx, cf["ky"], fontsize=7.4); a2.legend(fontsize=6.6, frameon=False, loc="upper left"); a2.set_ylim(0, 500)
    a2.set_title("Dòng tiền kinh doanh 9T/2026 chỉ 40 tỷ", fontsize=8.8)
    fig.tight_layout(rect=(0, 0.1, 1, 1))
    save(fig, "fig_03_receivables_cfo", "Nguồn: BCTC HN Q3/2026 thuyết minh 5 (A = Công ty TNHH Kinh doanh Thiết bị Vật tư Xây dựng; B = Công ty TNHH Điện Xanh Châu Á; không trích dự phòng), LCTT HN 2024, 2025 kiểm toán và 9T/2026. Đơn vị tỷ đồng.",
         rc.merge(cf, how="cross") if False else pd.concat([rc, cf], axis=1))
    plt.close(fig)

    # 04. Football field
    S = M["sens"]; V = PL["vmkt"]; F = M["floors"]
    rows = [
        ("Phân phối kết cục mô hình (P10–P90, sau CK)", P10, P90, C_POST),
        ("Lãi suất chiết khấu r ±100bp (trước CK)", M["sens_r"]["+100bp"], M["sens_r"]["-100bp"], C_PRE),
        ("Ke nội địa 13,4% – 12,3% (trước CK)", M["ke_band"]["0.134"], M["ke_band"]["0.123"], None),
        ("Chiết khấu holding 30% – 20% (liên kết + dự án)", S["holding_disc_30pct"]["center"], S["holding_disc_20pct"]["center"], None),
        ("Bội số ngành: P/B trung vị ICB4 – ICB3", V["ICB4_1757"]["v_pb"], V["ICB3_1750"]["v_pb"], None),
        ("Bội số ngành: P/E trung vị × EPS chuẩn hoá", V["ICB3_1750"]["v_pe_norm"], V["ICB4_1757"]["v_pe_norm"], None),
        ("Sàn sổ sách: sau cắt 30% liên kết + dự án – sổ", F["bvps_ex_lgc_assoc_at_bear"], F["bvps_parent"], None),
    ]
    ff = pd.DataFrame(rows, columns=["phuong_phap", "thap", "cao", "tam"])
    fig, ax = plt.subplots(figsize=(7.2, 3.5))
    n = len(ff)
    for i, r in ff.iterrows():
        yv = n - 1 - i
        ax.barh(yv, max(r["cao"] - r["thap"], 120), left=r["thap"], color=ACCENT if i == 0 else (GREY if i >= 4 else NAVY), height=0.52, alpha=0.9)
        ax.text(r["thap"] - 250, yv, vn(r["thap"]), ha="right", va="center", fontsize=7.2)
        ax.text(r["cao"] + 250, yv, vn(r["cao"]), ha="left", va="center", fontsize=7.2)
        if r["tam"] is not None and r["tam"] == r["tam"]:
            ax.plot(r["tam"], yv, "|", color="white", ms=13, mew=2)
    ax.set_yticks(range(n), ff["phuong_phap"][::-1], fontsize=7.2)
    ax.axvline(PRICE, color="#333", ls=":", lw=1.3, label=f"Giá 27/11/2026: {vn(PRICE)}")
    ax.axvline(C_POST, color=ACCENT, ls="--", lw=1.0, label=f"Tâm sau CK: {vn(C_POST)}")
    ax.legend(fontsize=7, frameon=True, framealpha=0.95, loc="lower right")
    ax.set_xlim(13000, 39000); ax.set_xlabel("đồng/cổ phiếu"); ax.xaxis.set_major_formatter(lambda v, p: f"{v / 1e3:.0f}k")
    ax.set_title("Giá 18.700 thấp hơn mọi dải nội tại; chỉ cận P/B ngành ICB4 dưới giá")
    fig.tight_layout(rect=(0, 0.08, 1, 1))
    save(fig, "fig_04_football_field", "Nguồn: mô hình của nhóm nghiên cứu (dữ liệu đến 30/09/2026; r 13,5%); bội số ngành từ tav2_bq.ticker_1m 27/11/2026 (ICB4 Thép: HPG, HSG, NKG, POM, SHI, TVN; ICB3 thêm CLI; lọc GT trung vị 1T ≥ 1 tỷ) — chỉ tham chiếu, màu xám. Vạch trắng = tâm.", ff)
    plt.close(fig)

    # 05. Phân phối kết cục
    fig, ax = plt.subplots(figsize=(7.2, 2.8))
    agg = pd.DataFrame({"v": np.round(vals_post), "w": wts}).groupby("v", as_index=False)["w"].sum()
    ax.bar(agg["v"], agg["w"] * 100, width=420, color=[ACCENT if v < PRICE else NAVY for v in agg["v"]])
    top = agg["w"].max() * 100
    ax.axvline(PRICE, color="#333", ls=":", lw=1.2); ax.text(PRICE - 300, top * 1.12, f"Giá {vn(PRICE)}", ha="right", fontsize=7.6)
    for v, s in ((P10, "P10"), (P50, "P50"), (P90, "P90")):
        ax.axvline(v, color=GREY, ls="--", lw=0.8); ax.text(v + 200, top * 1.12, f"{s} {vn(v)}", fontsize=7, color="#555")
    ax.set_ylim(0, top * 1.25)
    ax.set_xlabel("giá trị/cổ phiếu sau chiết khấu thanh khoản, đ"); ax.set_ylabel("% trọng số")
    ax.xaxis.set_major_formatter(lambda v, p: f"{v / 1e3:.0f}k")
    ax.set_title(f"{vn(pct_below * 100, 1)}% trọng số kết cục thấp hơn giá 18.700 (cột đỏ)")
    fig.tight_layout(rect=(0, 0.08, 1, 1))
    save(fig, "fig_05_outcomes", "Nguồn: mô hình của nhóm nghiên cứu, 18 kết cục = 3 kịch bản lõi (trọng số 0,25/0,5/0,25) × 3 cách định giá liên kết (0,25/0,5/0,25) × 2 nhánh dự án (0,4/0,6); trọng số là giả định. Nhân (1 − 0,97%).",
         pd.DataFrame({"gia_tri_sau_CK": vals_post, "trong_so": wts}))
    plt.close(fig)

    # 06. Độ nhạy hạng mục (tornado)
    tl = [("Phải thu 2 khách: tổn thất 10% / 30%", S["r3c_recv_loss_10pct"]["delta_vps"], S["r3c_recv_loss_30pct"]["delta_vps"]),
          ("Nghĩa vụ tiền đất bổ sung: 50 / 200 tỷ", S["land_fee_50bn"]["delta_vps"], S["land_fee_200bn"]["delta_vps"]),
          ("Chênh lãi âm vĩnh viễn", S["r3b_carry_neg_perp"]["delta_vps"], S["r3b_carry_neg_perp"]["delta_vps"]),
          ("Capex duy trì 1,5× / 2× khấu hao", S["capex_maint_1.5x_DA"]["delta_vps"], S["capex_maint_2.0x_DA"]["delta_vps"]),
          ("Capex môi trường 10 / 50 tỷ", S["env_capex_10bn"]["delta_vps"], S["env_capex_50bn"]["delta_vps"]),
          ("Quỹ KT-PL: k = 0 / k = 10%", S["ktpl_k_0"]["delta_vps"], S["ktpl_k_cap_10pct"]["delta_vps"]),
          ("Chi phí bán hàng + QLDN: 1,28% / 1,62%", S["sga_0.0128"]["delta_vps"], S["sga_0.0162"]["delta_vps"]),
          ("Liên kết: cách đọc trình bày khác / theo sổ", S["assoc_w2_reading_b"]["delta_vps"], S["assoc_base_book"]["delta_vps"])]
    td = pd.DataFrame(tl, columns=["hang_muc", "delta_a", "delta_b"])
    fig, ax = plt.subplots(figsize=(7.2, 3.1))
    for i, r in td.iterrows():
        yv = len(td) - 1 - i
        ds = sorted({r["delta_a"], r["delta_b"]}, key=abs, reverse=True)
        for j, d in enumerate(ds):
            ax.barh(yv, d, color=GREEN if d > 0 else ACCENT, height=0.55, alpha=0.55 if (j == 0 and len(ds) > 1 and ds[1] * d > 0) else 0.9)
        for d in ds:
            inner = len(ds) > 1 and ds[0] * d > 0 and d != ds[0]
            if inner:
                ax.text(d / 2, yv, vn(d), va="center", ha="center", fontsize=6.6, color="white", fontweight="bold")
            else:
                ax.text(d + (60 if d > 0 else -60), yv, ("+" if d > 0 else "") + vn(d), va="center", ha="left" if d > 0 else "right", fontsize=7)
    ax.axvline(0, color="#333", lw=0.8)
    ax.set_yticks(range(len(td)), td["hang_muc"][::-1], fontsize=7.2); ax.set_xlim(-4200, 2300)
    ax.set_xlabel("thay đổi tâm trước CK, đ/cổ phiếu (tâm 27.474)")
    ax.set_title("Phần chưa công bố nghiêng chiều xuống; tiền đất và phải thu lớn nhất")
    fig.tight_layout(rect=(0, 0.08, 1, 1))
    save(fig, "fig_06_sensitivity", "Nguồn: mô hình của nhóm nghiên cứu. Các hạng mục không vào tâm; mức 200 tỷ tiền đất và 30% tổn thất phải thu là mức minh hoạ vì dữ liệu không công bố.", td)
    plt.close(fig)

    # 07. Giá 12 tháng
    px = pd.read_csv(os.path.join(FIGS, "price_raw.csv"), parse_dates=["time"]).sort_values("time").reset_index(drop=True)
    fig, ax = plt.subplots(figsize=(7.2, 2.8))
    ax.plot(px["time"], px["Close"], color=NAVY, lw=1.3)
    ax.axhspan(P10, P90, color=ACCENT, alpha=0.08); ax.axhline(C_POST, color=ACCENT, ls="--", lw=0.9)
    ax.text(px["time"].iloc[0], P90 + 500, f"Dải P10–P90 sau CK (tô nhạt); tâm {vn(C_POST)} (vạch đứt)", fontsize=7, color=ACCENT)
    ax.yaxis.set_major_formatter(lambda v, p: vn(v))
    ev = [("2026-10-30", "30/10 BCTC Q3")]
    for d, s in ev:
        dd = pd.Timestamp(d); ax.axvline(dd, color=GREY, lw=0.8, ls=":"); ax.text(dd, 33500, s + " ", fontsize=6.9, color="#444", ha="right")
    ax.plot(px["time"].iloc[-1], PRICE, "o", color=ACCENT, ms=5)
    lo_i, hi_i = px["Close"].idxmin(), px["Close"].idxmax()
    ax.set_ylabel("đ/cp (điều chỉnh cổ tức)"); ax.set_ylim(12000, 37000)
    ax.set_title(f"Giá đi từ {vn(px['Close'][hi_i])} ({px['time'][hi_i]:%d/%m/%y}) về đáy {vn(px['Close'][lo_i])} ({px['time'][lo_i]:%d/%m/%y}), nay 18.700")
    fig.tight_layout(rect=(0, 0.08, 1, 1))
    save(fig, "fig_07_price_12m", "Nguồn: tav2_bq.ticker (Close điều chỉnh cổ tức tiền mặt) 27/11/2025–27/11/2026; giá 27/11 khớp DNSE close_price. Mốc sự kiện là quan sát, không gán nhân quả.", px)
    plt.close(fig)

    # 08. Khung ảnh hoạt động (BCTN 2025)
    from PIL import Image, ImageDraw, ImageFont
    items = [("factory_p16.jpg", "Nhà máy KCN Bình Xuyên", "ống thép, tôn mạ (BCTN tr.13)"),
             ("line_p43.jpg", "Dây chuyền sản xuất ống", "ảnh trong BCTN tr.40"),
             ("pipes_p11.jpg", "Ống thép thành phẩm", "ống đen, mạ kẽm, tôn mạ (BCTN tr.08)"),
             ("legend_p27b.jpg", "Trang dự án Legend City", "hình công ty đăng, 62 ha (BCTN tr.24)")]
    W, Hh = 352, 240
    panel = Image.new("RGB", (W * 4 + 5 * 8, Hh + 80), "white")
    fb, fr = ImageFont.truetype(FONT_B, 17), ImageFont.truetype(FONT, 14)
    d = ImageDraw.Draw(panel)
    for k, (f, t1, t2) in enumerate(items):
        im = Image.open(os.path.join(FIGS, "pdf_src", f)).convert("RGB")
        r = max(W / im.width, Hh / im.height); im = im.resize((int(im.width * r) + 1, int(im.height * r) + 1))
        l, tp = (im.width - W) // 2, (im.height - Hh) // 2
        im = im.crop((l, tp, l + W, tp + Hh))
        x0 = 8 + k * (W + 8); panel.paste(im, (x0, 8)); d.rectangle([x0, 8, x0 + W - 1, 8 + Hh - 1], outline="#C9D1DA")
        d.text((x0 + 2, Hh + 16), t1, font=fb, fill=NAVY); d.text((x0 + 2, Hh + 40), t2, font=fr, fill="#444")
    big = Image.new("RGB", (panel.width, panel.height + 26), "white"); big.paste(panel, (0, 0))
    ImageDraw.Draw(big).text((8, panel.height + 2), "Ảnh: Báo cáo thường niên 2025 của công ty (trang in 08, 13, 24, 40; trích nguyên ảnh, cắt khung). Ảnh dự án là hình công ty đăng ở mục dự án, không xác định là ảnh thực địa hay phối cảnh.", font=ImageFont.truetype(FONT, 12), fill="#666")
    big.save(os.path.join(FIGS, "fig_08_products.png"))
    pd.DataFrame(items, columns=["file", "nhan", "chu_thich"]).assign(nguon="BCTN 2025 VGS (Trang-dau-BCTN.VGS-vietnam-final-up.pdf, vgpipe.com.vn)").to_csv(os.path.join(FIGS, "fig_08_products.csv"), index=False)

    # cắt lề trắng bản đồ
    from PIL import ImageChops
    mp = Image.open(os.path.join(FIGS, "fig_09_map.png")).convert("RGB")
    bb = ImageChops.difference(mp, Image.new("RGB", mp.size, "white")).point(lambda v: 255 if v > 12 else 0).getbbox()
    if bb:
        mp.crop((0, 0, min(mp.width, bb[2] + 20), mp.height)).save(os.path.join(FIGS, "fig_09_map_crop.png"))

    print("pct_below(post CK) =", round(pct_below, 4), " P10/P50/P90 =", round(P10), round(P50), round(P90), " center =", round(C_POST),
          " hold share =", round(hold / C_PRE, 4))
    print("price 12m hi/lo:", px["Close"].max(), px["Close"].min())


# ------------------------------------------------------------------ PDF (khuôn DGC 29/11)
CSS = """
@font-face {font-family: dv; src: url(BeVietnamPro-Regular.ttf);}
@font-face {font-family: dv; src: url(BeVietnamPro-Bold.ttf); font-weight: bold;}
* {font-family: dv;}
body {margin: 0; padding: 0; font-size: 8.6pt; line-height: 1.38; color: #1d2731;}
h1 {font-size: 15pt; color: #1F3A5F; margin: 0 0 4pt 0;}
h2 {font-size: 11.5pt; color: #1F3A5F; margin: 10pt 0 4pt 0;}
h3 {font-size: 9.6pt; color: #1F3A5F; margin: 7pt 0 3pt 0;}
p {margin: 3pt 0;}
table {border-collapse: collapse; width: 100%; margin: 4pt 0 6pt 0;}
th {background-color: #1F3A5F; color: #ffffff; font-size: 7.4pt; padding: 2pt 3pt; text-align: left;}
td {font-size: 7.4pt; padding: 2pt 3pt; border-bottom: 1px solid #D9DEE4;}
li {margin: 1pt 0;}
img {width: 100%;}
"""
IMG_W = 470
BREAK_BEFORE = ("Phụ lục A",)


def md_to_html(md, for_pdf=True):
    import html as H
    import re

    def inl(s):
        s = H.escape(s, quote=False)
        return re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
    out, lines, i, lst = [], md.split("\n"), 0, None

    def close():
        nonlocal lst
        if lst:
            out.append(f"</{lst}>"); lst = None
    while i < len(lines):
        s = lines[i].strip()
        if not s or s.startswith("<!--"):
            close(); i += 1; continue
        m = re.fullmatch(r"!\[([^\]]*)\]\(([^)]+)\)", s)
        if m:
            close()
            if for_pdf:
                from PIL import Image
                with Image.open(os.path.join(HERE, m.group(2))) as im:
                    hh = int(IMG_W * im.height / im.width)
                out.append(f'<IMG {m.group(2)} {hh}/>')
            else:
                out.append(f'<p><img src="{H.escape(m.group(2), quote=True)}" alt="{H.escape(m.group(1), quote=True)}" style="max-width:100%"/></p>')
            i += 1; continue
        if re.fullmatch(r"-{3,}", s):
            close(); i += 1; continue
        m = re.match(r"^(#{1,4})\s+(.*)$", s)
        if m:
            close(); lv = len(m.group(1))
            if for_pdf and lv == 1:
                i += 1; continue   # tiêu đề đã nằm trong ảnh banner
            if for_pdf and lv == 2 and m.group(2).startswith(BREAK_BEFORE):
                out.append("<PAGEBREAK/>")
            out.append(f"<h{lv}>{inl(m.group(2))}</h{lv}>"); i += 1; continue
        if s.startswith("|") and i + 1 < len(lines) and re.fullmatch(r"\|[\s:|-]+\|", lines[i + 1].strip()):
            close(); rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")]); i += 1
            hdr, body = rows[0], rows[2:]
            t = "<table><tr>" + "".join(f"<th>{inl(c)}</th>" for c in hdr) + "</tr>"
            for k, r in enumerate(body):
                bg = ' style="background-color:#F3F5F7"' if k % 2 else ""
                t += f"<tr{bg}>" + "".join(f"<td>{inl(c)}</td>" for c in r) + "</tr>"
            out.append(t + "</table>"); continue
        m = re.match(r"^[-*]\s+(.*)$", s) or re.match(r"^\d+\.\s+(.*)$", s)
        if m:
            tag = "ol" if re.match(r"^\d+\.", s) else "ul"
            if lst != tag:
                close(); out.append(f"<{tag}>"); lst = tag
            item = [m.group(1)]; i += 1
            while i < len(lines) and lines[i].strip() and not re.match(r"^([-*]\s|\d+\.\s|#|\||!\[)", lines[i].strip()):
                item.append(lines[i].strip()); i += 1
            out.append(f"<li>{inl(' '.join(item))}</li>"); continue
        close(); para = [s]; i += 1
        while i < len(lines) and lines[i].strip() and not re.match(r"^([-*]\s|\d+\.\s|#|\||!\[|<!--)", lines[i].strip()):
            para.append(lines[i].strip()); i += 1
        out.append(f"<p>{inl(' '.join(para))}</p>")
    close()
    return "\n".join(out)


def pdf(md_path, pdf_path):
    sys.path.insert(0, "/tmp/pdflib")
    import pymupdf
    import re
    import shutil
    md = open(md_path, encoding="utf-8").read()
    chunks = md_to_html(md).split("<PAGEBREAK/>")
    for f in (FONT, FONT_B):
        shutil.copy(f, os.path.join(HERE, os.path.basename(f)))
    arch = pymupdf.Archive(HERE)
    A4 = pymupdf.paper_rect("a4")
    where = A4 + (42, 54, -42, -50)
    tmp = pdf_path + ".tmp"
    writer = pymupdf.DocumentWriter(tmp)
    state = {"dev": None, "y": where.y0}
    first_img = [True]

    def new_page():
        if state["dev"] is not None:
            writer.end_page()
        state["dev"] = writer.begin_page(A4); state["y"] = where.y0

    def place_html(h, keep=False):
        mk = lambda: pymupdf.Story(html=f"<body>{h}</body>", user_css=CSS, archive=arch)
        story = mk(); more = 1
        while more:
            if state["dev"] is None or where.y1 - state["y"] < 30:
                new_page()
            r = pymupdf.Rect(where.x0, state["y"], where.x1, where.y1)
            more, filled = story.place(r)
            if more and keep and state["y"] > where.y0 + 1:
                new_page(); story = mk(); more = 1; continue
            story.draw(state["dev"])
            if more:
                new_page()
            else:
                state["y"] = pymupdf.Rect(filled).y1 + 1

    for ci, ch in enumerate(chunks):
        if ci:
            new_page()
        for part in re.split(r"(<IMG [^>]+/>)", ch):
            m = re.fullmatch(r"<IMG (\S+) (\d+)/>", part)
            if m:
                hh, ww = int(m.group(2)), IMG_W
                room = where.y1 - state["y"] - 12 if state["dev"] is not None else 0
                if room < hh and room >= (0.40 if first_img[0] else 0.75) * hh:
                    ww, hh = int(IMG_W * room / hh), int(room)
                elif room < hh:
                    new_page()
                place_html(f'<p><img src="{m.group(1)}" width="{ww}" height="{hh}"/></p>')
                first_img[0] = False
            else:
                raw = [b for b in part.split("\n") if b.strip()]
                blocks, cur = [], None
                for b in raw:
                    if cur is not None:
                        cur += b
                        if b in ("</ul>", "</ol>"):
                            blocks.append(cur); cur = None
                    elif b in ("<ul>", "<ol>"):
                        cur = b
                    else:
                        blocks.append(b)
                k = 0
                while k < len(blocks):
                    grp = blocks[k]
                    while re.match(r"<h[1-4]>", blocks[k]) and k + 1 < len(blocks):
                        k += 1; grp += blocks[k]
                    place_html(grp, keep="<table" in grp); k += 1
    writer.end_page(); writer.close()
    doc = pymupdf.open(tmp); n = doc.page_count
    for k, page in enumerate(doc):
        page.insert_font(fontname="dv", fontfile=FONT)
        page.draw_line((42, 40), (A4.width - 42, 40), color=(0.12, 0.23, 0.37), width=0.6)
        page.insert_text((42, 34), "VGS — CTCP Ống thép Việt-Đức VG PIPE · Báo cáo Due Diligence · dữ liệu đến 30/09/2026, giá 27/11/2026", fontname="dv", fontsize=7.2, color=(0.12, 0.23, 0.37))
        page.insert_text((A4.width - 132, 34), "Nhóm nghiên cứu · 29/11/2026", fontname="dv", fontsize=7.2, color=(0.4, 0.4, 0.4))
        page.draw_line((42, A4.height - 36), (A4.width - 42, A4.height - 36), color=(0.75, 0.78, 0.82), width=0.5)
        page.insert_text((42, A4.height - 24), "Thông tin nghiên cứu, không phải lời khuyên đầu tư cá nhân hoá. Xem tuyên bố miễn trừ ở Phụ lục F.", fontname="dv", fontsize=6.8, color=(0.4, 0.4, 0.4))
        page.insert_text((A4.width - 90, A4.height - 24), f"Trang {k + 1}/{n}", fontname="dv", fontsize=7.5, color=(0.2, 0.2, 0.2))
    doc.save(pdf_path, garbage=3, deflate=True); doc.close(); os.remove(tmp)
    for f in (FONT, FONT_B):
        os.remove(os.path.join(HERE, os.path.basename(f)))
    print("pages", n)


def html(md_path, html_path):
    import html as H
    md = open(md_path, encoding="utf-8").read()
    title = md.split("\n", 1)[0].lstrip("# ").strip()
    body = md_to_html(md, for_pdf=False)
    body = body.replace("<h1>", '<h1 style="display:none">', 1)
    page = f"""<!DOCTYPE html><html lang="vi"><head><meta charset="utf-8"><title>{H.escape(title)}</title>
<style>body{{font-family:'Segoe UI','Helvetica Neue',Arial,Tahoma,sans-serif;max-width:860px;margin:auto;color:#1d2731;font-size:14px;line-height:1.45}}
h2,h3{{color:#1F3A5F}} table{{border-collapse:collapse;width:100%;font-size:12.5px}} th{{background:#1F3A5F;color:#fff;text-align:left;padding:3px 5px}}
td{{border-bottom:1px solid #D9DEE4;padding:3px 5px}}</style></head><body>
{body}
</body></html>"""
    open(html_path, "w", encoding="utf-8").write(page)
    print("html", html_path)


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "all"
    if mode in ("figs", "all"):
        figs()
    if mode in ("pdf", "all"):
        pdf(os.path.join(HERE, STEM + ".md"), os.path.join(HERE, STEM + ".pdf"))
    if mode in ("html", "all"):
        html(os.path.join(HERE, STEM + ".md"), os.path.join(HERE, STEM + ".html"))
