"""Biểu đồ + PDF + HTML cho báo cáo DD nhà đầu tư DGC (dữ liệu tài chính đến 30/09/2026; giá đóng cửa 27/11/2026).

Chạy:  /home/trido/thanhdt/wc_venv/bin/python -I build_report.py [figs|pdf|html|all]
Nguồn số (không tạo số định giá mới):
  ../rev_r5b/model_r5b_out.json   — tâm, P10/P50/P90, độ nhạy r, Ke, trục ngoài base, phân phối kết cục (n=810), doanh thu/biên
  ./derived.json (derive_numbers.py) — cơ cấu giá trị từ cùng mô hình đã khoá
  ../post_lock/liq_post_out.json  — giá DNSE 27/11/2026, ADV, chiết khấu thanh khoản
  figs/price_raw.csv, BCTN 2025 tr.9, BCTC HN Q3/2026.
Mỗi hình ghi kèm CSV dữ liệu vẽ (figs/fig_XX_*.csv).
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DIR = os.path.dirname(HERE)
FIGS = os.path.join(HERE, "figs")
STEM = "DGC_DD_investor_report_20261129"

NAVY, ACCENT, GREY, LIGHT, GREEN = "#1F3A5F", "#C8553D", "#9AA5B1", "#D9DEE4", "#2E7D5B"
SK = "/home/trido/.claude/skills/dd-investor-report"
FONT = SK + "/fonts/BeVietnamPro-Regular.ttf"
FONT_B = SK + "/fonts/BeVietnamPro-Bold.ttf"

M = json.load(open(os.path.join(DIR, "rev_r5b", "model_r5b_out.json"), encoding="utf-8"))
D = json.load(open(os.path.join(HERE, "derived.json"), encoding="utf-8"))
LQ = json.load(open(os.path.join(DIR, "post_lock", "liq_post_out.json"), encoding="utf-8"))
PRICE = 30_000                       # DNSE close_price G1, 27/11/2026 14:45
DISC = LQ["adv250_5bn"]["disc"]
HL = M["headline"]
C_PRE, C_POST = HL["center_pre"], HL["center"]
P10, P50, P90 = HL["p10"], HL["p50"], HL["p90"]
PAR = M["parallel"]
RS, KE = M["r_sens"], M["ke_band"]   # đã sau chiết khấu thanh khoản


def vn(x, d=0):
    s = f"{x:,.{d}f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".")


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

    vals = np.array(M["outcomes_vals"]) * (1 - DISC)
    wts = np.array(M["outcomes_wts"])
    pct_below = float(wts[vals < PRICE].sum())

    # 00. Hero: chuỗi giá trị + bảng cân đối + thanh định giá
    fig = plt.figure(figsize=(7.4, 3.0))
    ax = fig.add_axes([0, 0.12, 1, 0.88]); ax.axis("off"); ax.set_xlim(0, 100); ax.set_ylim(0, 40)
    chain = [("Quặng apatit", "Lào Cai"), ("Phốt pho vàng", "P4, lò điện"), ("Axit H3PO4", "nhiệt, kỹ thuật"),
             ("Phân bón, phụ gia", "DAP/MAP, DCP")]
    for i, (a, b) in enumerate(chain):
        x = 2 + i * 12.2
        ax.add_patch(FancyBboxPatch((x, 26), 10.6, 9.5, boxstyle="round,pad=0.3", fc=NAVY if i == 1 else "#E8EDF3", ec="none"))
        ax.text(x + 5.3, 32.4, a, ha="center", va="center", fontsize=7.6, fontweight="bold", color="white" if i == 1 else NAVY)
        ax.text(x + 5.3, 28.6, b, ha="center", va="center", fontsize=6.6, color="white" if i == 1 else "#445")
        if i < 3:
            ax.annotate("", (x + 12.0, 30.7), (x + 10.9, 30.7), arrowprops=dict(arrowstyle="->", color=GREY))
    ax.text(2, 38.3, "Chuỗi giá trị: 49% doanh thu 2025 là phốt pho vàng", fontsize=8.6, fontweight="bold", color=NAVY)
    ax.add_patch(FancyBboxPatch((53, 25.6), 45, 10.3, boxstyle="round,pad=0.3", fc="#F6E3DE", ec="none"))
    ax.text(55, 33.4, "9.761 tỷ", fontsize=15, fontweight="bold", color=ACCENT, va="center")
    ax.text(70, 33.4, "tiền + tiền gửi có kỳ hạn (30/09/2026)", fontsize=7.4, color="#333", va="center")
    ax.text(55, 28.3, "Vay 1.391 tỷ · tiền ròng và khoản theo sổ ≈ 43% giá trị mô hình", fontsize=7.0, color="#333", va="center")
    # thanh định giá
    y0 = 9; lo, hi = 26_000, 56_000
    X = lambda v: 4 + (v - lo) / (hi - lo) * 92
    ax.text(2, 21.2, "Giá 27/11/2026 so với vùng giá trị hợp lý sau chiết khấu thanh khoản (P10–P90)", fontsize=8.6, fontweight="bold", color=NAVY)
    ax.add_patch(plt.Rectangle((X(lo), y0), X(hi) - X(lo), 4, color="#EEF1F4", lw=0))
    ax.add_patch(plt.Rectangle((X(P10), y0), X(P90) - X(P10), 4, color=NAVY, alpha=0.85, lw=0))
    ax.plot([X(C_POST)] * 2, [y0 - 1.2, y0 + 5.2], color="white", lw=2.2)
    ax.plot([X(PRICE)] * 2, [y0 - 2.5, y0 + 6.5], color=ACCENT, lw=2.4)
    ax.text(X(PRICE), y0 + 7.3, "Giá 30.000", ha="center", fontsize=7.8, color=ACCENT, fontweight="bold")
    ax.text(X(P10), y0 - 3.6, vn(P10), ha="center", fontsize=7.2, color=NAVY)
    ax.text(X(P90), y0 - 3.6, vn(P90), ha="center", fontsize=7.2, color=NAVY)
    ax.text(X(C_POST), y0 + 7.3, f"Tâm {vn(C_POST)}", ha="center", fontsize=7.8, color=NAVY, fontweight="bold")
    for v in range(28_000, 56_001, 4_000):
        ax.text(X(v), y0 - 7.2, f"{v // 1000}k", ha="center", fontsize=6.4, color="#888")
    save(fig, "fig_00_hero", "Nguồn: BCTN 2025 tr.9 (doanh thu theo mặt hàng); BCTC HN Q3/2026 (tiền, tiền gửi, vay); mô hình định giá của nhóm nghiên cứu (phân phối n = 810 kết cục, sau chiết khấu thanh khoản 0,79%); giá DNSE 27/11/2026.",
         pd.DataFrame({"muc": ["gia", "p10", "tam", "p90", "tien_tien_gui_ty", "vay_ty"], "gia_tri": [PRICE, P10, C_POST, P90, 9761.2, 1391.0]}))
    plt.close(fig)

    # 01. Cơ cấu doanh thu 2025 theo mặt hàng (BCTN 2025 tr.9)
    rev = pd.DataFrame([
        ("Phốt pho vàng", 5499.1, 29.3), ("Axit H3PO4 85%", 1269.9, -15.8), ("Phân MAP", 1115.5, -0.1),
        ("Phân DAP", 958.2, 48.7), ("Phụ gia TĂCN DCP", 950.0, 7.5), ("Phân lân các loại", 473.5, -3.2),
        ("Cồn", 225.9, 1316.0), ("Ắc quy", 191.8, 5.7), ("Khác (12 mặt hàng)", 578.5, None)],
        columns=["mat_hang", "dt_ty", "yoy_pct"])
    tot = 11262.4
    fig, ax = plt.subplots(figsize=(7.2, 3.1))
    yy = np.arange(len(rev))[::-1]
    ax.barh(yy, rev["dt_ty"], color=[ACCENT] + [NAVY] * (len(rev) - 1), height=0.62)
    for y, v in zip(yy, rev["dt_ty"]):
        ax.text(v + 60, y, f"{vn(v, 0)} tỷ · {vn(v / tot * 100, 1)}%", va="center", fontsize=7.4)
    ax.set_yticks(yy, rev["mat_hang"], fontsize=7.8); ax.set_xlim(0, 7200); ax.set_xlabel("Doanh thu 2025, tỷ đồng")
    ax.set_title("Phốt pho vàng là trụ: 5.499 tỷ, 49% doanh thu 11.262 tỷ năm 2025")
    fig.tight_layout(rect=(0, 0.07, 1, 1))
    save(fig, "fig_01_revenue_mix_2025", "Nguồn: Báo cáo thường niên 2025 (cập nhật theo BCTC kiểm toán), mục II.1.1, tr.9. 'Khác' gộp 12 mặt hàng còn lại (axit WPA, NPK, MCP, ferro, thạch cao, Na2SiF6, bột giặt, LAS, chất tẩy rửa, hoá chất tinh khiết, hoá chất kỹ thuật, khác).", rev)
    plt.close(fig)

    # 02. Doanh thu + LNST mẹ theo quý (BQ, khớp BCTC Q3)
    import pyarrow  # noqa: F401
    fin = pd.read_parquet("/home/trido/thanhdt/WorkingClaude/data/bq_cache/ticker_financial.parquet", filters=[("ticker", "==", "DGC")])
    fin = fin.sort_values("time")
    fin = fin[(fin["quarter"] >= "2024Q1") & (fin["quarter"] <= "2026Q3")].reset_index(drop=True)
    fin["rev"] = fin["Revenue_P0"] / 1e9; fin["np"] = fin["NP_P0"] / 1e9
    fin["lab"] = fin["quarter"].str[4:] + "/" + fin["quarter"].str[2:4]
    x = np.arange(len(fin)); is26 = fin["quarter"].str.startswith("2026")
    fig, ax = plt.subplots(figsize=(7.2, 3.1))
    ax.bar(x, fin["rev"], color=np.where(is26, NAVY, LIGHT), width=0.68, label="Doanh thu quý")
    ax.bar(x, fin["np"], color=np.where(is26, ACCENT, GREY), width=0.36, label="LNST cổ đông mẹ")
    for i, v in enumerate(fin["np"]):
        ax.text(i, v + 40, vn(v), ha="center", fontsize=6.8, color="#333")
    ax.set_xticks(x, fin["lab"], fontsize=7.4); ax.set_ylabel("tỷ đồng")
    ax.legend(fontsize=7.4, frameon=False, loc="upper right", ncol=2); ax.set_ylim(0, 3400)
    ax.set_title("LNST mẹ 2026 giảm còn ~380–480 tỷ/quý từ ~750–860 tỷ năm 2025")
    fig.tight_layout(rect=(0, 0.08, 1, 1))
    save(fig, "fig_02_quarterly", "Nguồn: tav2_bq.ticker_financial (Revenue_P0, NP_P0), cache 29/11/2026. Q3/2026 khớp BCTC HN Q3/2026: DT thuần 2.469,45 tỷ (BQ 2.470,2), LNST mẹ 478,16 tỷ. Biên gộp BCTC: Q3/2026 20,5%, Q3/2025 31,1%.",
         fin[["quarter", "rev", "np"]])
    plt.close(fig)

    # 03. Tiền + tiền gửi vs vay (BCTC)
    cb = pd.DataFrame({"moc": ["31/12/2025", "30/06/2026", "30/09/2026"], "tien_tien_gui": [13436.7, 10921.5, 9761.2], "vay": [1546.2, 1869.7, 1391.0]})
    cb["tien_rong"] = cb["tien_tien_gui"] - cb["vay"]
    fig, ax = plt.subplots(figsize=(7.2, 2.9))
    xi = np.arange(3); w = 0.32
    ax.bar(xi - w / 2, cb["tien_tien_gui"], w, color=NAVY, label="Tiền + tiền gửi có kỳ hạn")
    ax.bar(xi + w / 2, cb["vay"], w, color=ACCENT, label="Vay ngắn hạn")
    for i in range(3):
        ax.text(i - w / 2, cb["tien_tien_gui"][i] + 200, vn(cb["tien_tien_gui"][i], 1), ha="center", fontsize=7.6)
        ax.text(i + w / 2, cb["vay"][i] + 200, vn(cb["vay"][i], 1), ha="center", fontsize=7.6)
        ax.text(i, -1500, f"tiền ròng {vn(cb['tien_rong'][i], 0)}", ha="center", fontsize=7.4, color=GREEN, fontweight="bold")
    ax.set_xticks(xi, cb["moc"]); ax.set_ylim(-2200, 15500); ax.set_ylabel("tỷ đồng"); ax.axhline(0, color="#555", lw=0.6)
    ax.legend(fontsize=7.4, frameon=False, loc="upper right")
    ax.set_title("Tiền ròng 8.370 tỷ sau khi chi cổ tức: vẫn ≈ 73% vốn hoá tại giá 30.000")
    fig.tight_layout(rect=(0, 0.08, 1, 1))
    save(fig, "fig_03_cash_debt", "Nguồn: BCTC HN Q3/2026 (p05–p06, thuyết minh 4: tiền 230,2; tiền gửi có kỳ hạn 9.531,0; vay 1.391,0), BCTC soát xét bán niên 2026, BCTC kiểm toán 2025. Vốn hoá = 30.000 × 379,78 triệu CP.", cb)
    plt.close(fig)

    # 05. Football field (mọi số SAU chiết khấu thanh khoản)
    rows = [
        ("Phân phối kết cục mô hình (P10–P90)", P10, P90, C_POST),
        ("Lãi suất chiết khấu r ±100bp", RS["+100bp"], RS["-100bp"], C_POST),
        ("Ke nội địa 13,4% – 12,3%", KE["Ke13.4%"], KE["Ke12.3%"], None),
        ("Nghi Sơn biên 12% – mở lại mỏ ~5 năm", PAR["ns_csv12"]["center"], PAR["ore_finite_5y"]["center"], None),
        ("Dự phòng vĩnh viễn – biên gộp neo quý 3", PAR["prov_perp"]["center"], PAR["gm_lineQ3"]["center"], None),
        ("Trục pháp lý (cảnh báo, ngoài base)", PAR["legal_axis"]["center"] - 150, PAR["legal_axis"]["center"] + 150, None),
    ]
    ff = pd.DataFrame(rows, columns=["phuong_phap", "thap", "cao", "tam"])
    fig, ax = plt.subplots(figsize=(7.2, 3.2))
    for i, r in ff.iterrows():
        yv = len(ff) - 1 - i
        ax.barh(yv, r["cao"] - r["thap"], left=r["thap"], color=ACCENT if i == 0 else NAVY, height=0.5, alpha=0.88)
        if i == 5:
            ax.text(r["cao"] + 400, yv, vn(PAR["legal_axis"]["center"]), va="center", fontsize=7.4)
        else:
            ax.text(r["thap"] - 400, yv, vn(r["thap"]), ha="right", va="center", fontsize=7.4)
            ax.text(r["cao"] + 400, yv, vn(r["cao"]), ha="left", va="center", fontsize=7.4)
        if r["tam"] == r["tam"] and r["tam"] is not None:
            ax.plot(r["tam"], yv, "|", color="white", ms=14, mew=2)
    ax.set_yticks(range(len(ff)), ff["phuong_phap"][::-1], fontsize=7.6)
    ax.axvline(PRICE, color="#333", ls=":", lw=1.2, label="Giá 27/11/2026: 30.000")
    ax.axvline(C_POST, color=ACCENT, ls="--", lw=1.0, label=f"Tâm sau CK: {vn(C_POST)}")
    ax.legend(fontsize=7, frameon=True, framealpha=0.95, loc="lower right")
    ax.set_xlim(26000, 56000); ax.set_xlabel("đồng/cổ phiếu")
    ax.xaxis.set_major_formatter(lambda v, p: f"{v / 1e3:.0f}k")
    ax.set_title("Giá 30.000 nằm dưới cận thấp của mọi dải đã xét")
    fig.tight_layout(rect=(0, 0.08, 1, 1))
    save(fig, "fig_05_football_field", "Nguồn: mô hình định giá của nhóm nghiên cứu (dữ liệu đến 30/09/2026; r 13,5%). Vạch trắng = tâm. Mọi số sau chiết khấu thanh khoản 0,79% (lệnh 5 tỷ, ADV250 69,3 tỷ). Độ nhạy và trục pháp lý không vào tâm.", ff)
    plt.close(fig)

    # 06. Phân phối kết cục
    fig, ax = plt.subplots(figsize=(7.2, 2.9))
    bins = np.arange(26000, 62001, 1000)
    h, e = np.histogram(vals, bins=bins, weights=wts)
    ax.bar(e[:-1] + 500, h * 100, width=900, color=[ACCENT if b + 1000 <= PRICE else NAVY for b in e[:-1]])
    ax.axvline(PRICE, color="#333", ls=":", lw=1.2); ax.text(PRICE - 300, max(h) * 100 * 0.95, "Giá 30.000", ha="right", fontsize=7.6)
    for v, s in ((P10, "P10"), (P50, "P50"), (P90, "P90")):
        ax.axvline(v, color=GREY, ls="--", lw=0.8); ax.text(v + 200, max(h) * 100 * 0.82, f"{s} {vn(v)}", fontsize=7, color="#555")
    ax.set_xlabel("giá trị/cổ phiếu sau chiết khấu thanh khoản, đ"); ax.set_ylabel("% trọng số")
    ax.xaxis.set_major_formatter(lambda v, p: f"{v / 1e3:.0f}k")
    ax.set_title(f"Khoảng {vn(pct_below * 100, 1)}% trọng số kết cục nằm dưới giá 30.000")
    fig.tight_layout(rect=(0, 0.08, 1, 1))
    save(fig, "fig_06_outcomes", "Nguồn: mô hình định giá của nhóm nghiên cứu, 810 kết cục có trọng số (kịch bản EBIT × khai trường dừng/mở lại × dự phòng môi trường × điều chỉnh quanh Nghi Sơn × biên × r ±50bp), nhân (1 − 0,79%).",
         pd.DataFrame({"bin_lo": e[:-1], "weight": h}))
    plt.close(fig)

    # 07. Độ nhạy r / Ke
    rs = pd.DataFrame({"muc": ["r −100bp\n(12,5%)", "r −50bp\n(13,0%)", "r 13,5%\n(neo)", "r +50bp\n(14,0%)", "r +100bp\n(14,5%)"],
                       "gia_tri": [RS["-100bp"], RS["-50bp"], C_POST, RS["+50bp"], RS["+100bp"]]})
    fig, ax = plt.subplots(figsize=(7.2, 2.8))
    ax.bar(range(5), rs["gia_tri"], color=[NAVY, NAVY, ACCENT, NAVY, NAVY], width=0.6)
    for i, v in enumerate(rs["gia_tri"]):
        ax.text(i, v + 200, vn(v), ha="center", fontsize=7.8, fontweight="bold")
    ax.set_xticks(range(5), rs["muc"], fontsize=7.4); ax.set_ylim(38000, 50000); ax.set_ylabel("tâm sau CK, đ/cp")
    ax.axhline(KE["Ke12.3%"], color=GREEN, ls="--", lw=0.9); ax.text(4.35, KE["Ke12.3%"] + 350, f"Đứt xanh = Ke 12,3%: {vn(KE['Ke12.3%'])}", ha="right", fontsize=7, color=GREEN)
    ax.axhline(KE["Ke13.4%"], color=GREY, ls="--", lw=0.9); ax.text(4.35, 49100, f"Đứt xám = Ke 13,4%: {vn(KE['Ke13.4%'])}", ha="right", fontsize=7, color="#555")
    ax.set_title("Mỗi ±50bp lãi suất dịch tâm khoảng 2,3%: gần nửa giá trị là tiền và khoản theo sổ")
    fig.tight_layout(rect=(0, 0.08, 1, 1))
    save(fig, "fig_07_rate_sens", "Nguồn: mô hình của nhóm nghiên cứu. r = 13,5% tại lãi huy động 12T hiệu dụng 7,40% (neo 03/11/2026; 29/11 vẫn 7,40%), hệ số điều chỉnh 1:1. Đường ngang: cùng mô hình, chỉ đổi r sang hai đầu dải Ke nội địa.",
         rs.assign(muc=rs["muc"].str.replace("\n", " ")))
    plt.close(fig)

    # 08. Giá 12 tháng + sự kiện
    px = pd.read_csv(os.path.join(FIGS, "price_raw.csv"), parse_dates=["time"]).sort_values("time").reset_index(drop=True)
    fig, ax = plt.subplots(figsize=(7.2, 3.0))
    ax.plot(px["time"], px["Close"], color=NAVY, lw=1.3)
    ax.axhspan(P10, P90, color=ACCENT, alpha=0.08); ax.axhline(C_POST, color=ACCENT, ls="--", lw=0.9)
    ax.text(px["time"].iloc[-1], P90 + 900, f"Tâm sau CK {vn(C_POST)} (vạch đứt); dải P10–P90 tô nhạt", fontsize=7, color=ACCENT, ha="right")
    ax.yaxis.set_major_formatter(lambda v, p: vn(v))
    ev = [("2026-03-17", "17/03 khởi tố vụ án"), ("2026-07-22", "22/07 khởi tố bị can"), ("2026-10-28", "28/10 BCTC Q3")]
    ymax = px["Close"].max()
    for k, (d, s) in enumerate(ev):
        dd = pd.Timestamp(d); ax.axvline(dd, color=GREY, lw=0.8, ls=":")
        ax.text(dd, ymax * (1.0 - 0.07 * k), " " + s, fontsize=6.9, color="#444", ha="left" if k < 2 else "right")
    ax.plot(px["time"].iloc[-1], PRICE, "o", color=ACCENT, ms=5)
    ax.set_ylabel("đ/cp (điều chỉnh cổ tức)")
    lo_i, hi_i = px["Close"].idxmin(), px["Close"].idxmax()
    ax.set_title(f"Giá điều chỉnh giảm từ {vn(px['Close'][hi_i])} ({px['time'][hi_i]:%d/%m/%y}) về 30.000; đáy {vn(px['Close'][lo_i])} ({px['time'][lo_i]:%d/%m})")
    fig.tight_layout(rect=(0, 0.08, 1, 1))
    save(fig, "fig_08_price_12m", "Nguồn: tav2_bq.ticker (Close điều chỉnh cổ tức tiền mặt) 27/11/2025–27/11/2026; giá 27/11 khớp DNSE close_price G1. Mốc sự kiện là quan sát, không gán nhân quả. 17/03: báo chí dẫn Bộ Công an; 22/07: CBTT bất thường 23/07/2026.",
         px)
    plt.close(fig)

    # 11. Doanh thu theo dòng
    Y = M["years"]
    labs = ["2025A", "2026E", "KH 2026", "Q3×4", "2027", "2028"]
    cols = {k: [Y["2025A"][k], Y["2026E"][k], 0, 0, Y["2027"][k], Y["2028"][k]] for k in ("p4", "tpa", "other", "ns")}
    tot = [Y["2025A"]["rev"], Y["2026E"]["rev"], 10100.0, 2469.45 * 4, Y["2027"]["rev"], Y["2028"]["rev"]]
    fig, ax = plt.subplots(figsize=(7.2, 3.1)); bot = np.zeros(6); x = np.arange(6)
    for k, nm, c in (("p4", "Phốt pho vàng", NAVY), ("tpa", "TPA", "#5B7DA8"), ("other", "Khác", GREY), ("ns", "Nghi Sơn", ACCENT)):
        ax.bar(x, cols[k], bottom=bot, color=c, width=0.62, label=nm); bot += np.array(cols[k])
    ax.bar([2, 3], tot[2:4], color="white", edgecolor=NAVY, hatch="///", width=0.62, label="Tổng (không tách dòng)")
    for i, v in enumerate(tot):
        ax.text(i, v + 150, vn(v), ha="center", fontsize=7.8, fontweight="bold")
    ax.set_xticks(x, labs, fontsize=8); ax.set_ylim(0, 14500); ax.set_ylabel("tỷ đồng"); ax.legend(fontsize=7, frameon=False, ncol=5, loc="upper left")
    ax.set_title("Doanh thu thuần 2027 ≈ 10.046 tỷ: gần kế hoạch 2026, dưới 2025")
    fig.tight_layout(rect=(0, 0.08, 1, 1))
    save(fig, "fig_11_revenue_lines", "Nguồn: BCTN 2025 tr.9; BCTC HN Q1–Q3/2026; tờ trình ĐHĐCĐ 2026; 2026E–2028 là ước lượng của nhóm nghiên cứu, kịch bản cơ sở.",
         pd.DataFrame(dict(nam=labs, tong=tot, **cols)))
    plt.close(fig)

    # 10. Khung ảnh sản phẩm / hoạt động (website công ty)
    from PIL import Image, ImageDraw, ImageFont
    items = [("2020_05_quang-apatit2.jpg", "Khai thác quặng apatit", "nguyên liệu đầu chuỗi (Lào Cai)"),
             ("2014_12_lo-phospho-7-1.jpg", "Lò phốt pho vàng", "khâu tạo giá trị chính"),
             ("2020_04_5.jpg", "Phốt pho vàng đóng thùng", "49% doanh thu 2025, chủ yếu xuất khẩu"),
             ("2020_04_6-1.jpg", "Xưởng axit photphoric", "đầu vào phân bón, phụ gia, hoá chất")]
    W, H, cap = 352, 240, 64
    panel = Image.new("RGB", (W * 4 + 5 * 8, H + cap + 16), "white")
    fb, fr = ImageFont.truetype(FONT_B, 17), ImageFont.truetype(FONT, 14)
    d = ImageDraw.Draw(panel)
    for k, (f, t1, t2) in enumerate(items):
        im = Image.open(os.path.join(FIGS, "web_src", f)).convert("RGB")
        r = max(W / im.width, H / im.height); im = im.resize((int(im.width * r) + 1, int(im.height * r) + 1))
        l, tp = (im.width - W) // 2, (im.height - H) // 2
        im = im.crop((l, tp, l + W, tp + H))
        x0 = 8 + k * (W + 8); panel.paste(im, (x0, 8)); d.rectangle([x0, 8, x0 + W - 1, 8 + H - 1], outline="#C9D1DA")
        d.text((x0 + 2, H + 16), t1, font=fb, fill=NAVY); d.text((x0 + 2, H + 40), t2, font=fr, fill="#444")
    big = Image.new("RGB", (panel.width, panel.height + 26), "white"); big.paste(panel, (0, 0))
    ImageDraw.Draw(big).text((8, panel.height + 2), "Ảnh: website chính thức ducgiangchem.vn (truy cập 29/11/2026). BCTN 2025 bản CBTT là bản scan chữ, không có ảnh sản phẩm.", font=ImageFont.truetype(FONT, 13), fill="#666")
    big.save(os.path.join(FIGS, "fig_10_products.png"))
    pd.DataFrame(items, columns=["file", "nhan", "chu_thich"]).assign(nguon="https://ducgiangchem.vn/wp-content/uploads/...").to_csv(os.path.join(FIGS, "fig_10_products.csv"), index=False)

    # cắt lề trắng bản đồ (make_map để trống phần ngoài bbox)
    from PIL import ImageChops
    mp = Image.open(os.path.join(FIGS, "fig_09_map.png")).convert("RGB")
    bb = ImageChops.difference(mp, Image.new("RGB", mp.size, "white")).point(lambda v: 255 if v > 12 else 0).getbbox()
    if bb:
        mp.crop((0, 0, min(mp.width, bb[2] + 20), mp.height)).save(os.path.join(FIGS, "fig_09_map_crop.png"))

    print("pct_below(post CK) =", round(pct_below, 4), " P10/P50/P90 =", round(P10), round(P50), round(P90), " center =", round(C_POST))
    print("price 12m hi/lo:", px["Close"].max(), px["Close"].min())


# ------------------------------------------------------------------ PDF (khuôn SCL)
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
BREAK_BEFORE = ("4.", "Phụ lục A")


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
        page.insert_text((42, 34), "DGC — CTCP Tập đoàn Hoá chất Đức Giang · Báo cáo Due Diligence · dữ liệu đến 30/09/2026, giá 27/11/2026", fontname="dv", fontsize=7.2, color=(0.12, 0.23, 0.37))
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
