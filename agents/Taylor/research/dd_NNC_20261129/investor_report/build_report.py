"""Biểu đồ + PDF + HTML cho báo cáo DD nhà đầu tư NNC (dữ liệu tài chính đến 30/09/2026; giá đóng cửa 27/11/2026).

Chạy:  /home/trido/thanhdt/wc_venv/bin/python -I build_report.py [figs|pdf|html|all]
Nguồn số (không tạo số định giá mới):
  ../calc/model_r4b_out.json      — tâm, P10/P50/P90 trước/sau CK, độ nhạy r, Ke, các trục ngoài base
  figs/outcomes_base.csv          — phân phối kết cục base (52.488 kết cục có trọng số), dump_outcomes.py chạy lại ../calc/model_r4b.py
                                    và assert mean/P10/P90 khớp model_r4b_out.json (không đổi giả định)
  ../post_lock/liq_post_out.json  — giá DNSE 27/11/2026, ADV, chiết khấu thanh khoản
  ../post_lock/vmkt_out.json      — đối chiếu bội số cùng ngành ICB4 2353 / ICB3
  ../post_lock/POST_LOCK.md       — định giá ngược theo nhánh trạng thái ngành (ô trung tâm của lưới)
  figs/price_raw.csv              — tav2_bq.ticker (cache local) NNC 27/11/2025–27/11/2026
  BCTC riêng Q3/2026, BCTC kiểm toán 2025, BCTN 2025 (ảnh sản phẩm tr.6–7).
Mỗi hình ghi kèm CSV dữ liệu vẽ (figs/fig_XX_*.csv).
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DIR = os.path.dirname(HERE)
FIGS = os.path.join(HERE, "figs")
STEM = "NNC_DD_investor_report_20261129"

NAVY, ACCENT, GREY, LIGHT, GREEN = "#1F3A5F", "#C8553D", "#9AA5B1", "#D9DEE4", "#2E7D5B"
SK = "/home/trido/.claude/skills/dd-investor-report"
FONT = SK + "/fonts/BeVietnamPro-Regular.ttf"
FONT_B = SK + "/fonts/BeVietnamPro-Bold.ttf"

M = json.load(open(os.path.join(DIR, "calc", "model_r4b_out.json"), encoding="utf-8"))
LIQ = json.load(open(os.path.join(DIR, "post_lock", "liq_post_out.json"), encoding="utf-8"))
VM = json.load(open(os.path.join(DIR, "post_lock", "vmkt_out.json"), encoding="utf-8"))
PO = M["post_ck_5bn_adv250"]
PRICE = PO["price"]                  # 44.750, DNSE close_price G1 27/11/2026 14:45
DISC = PO["disc"]                    # 3,70% (lệnh 5 tỷ, ADV250 2,02 tỷ)
C_PRE, C_POST = M["base_pre"]["mean"], PO["mean"]
P10, P50, P90 = PO["p10"], PO["p50"], PO["p90"]
S = M["sens"]
BRANCH = {"CYCLICAL": 48227, "ADMIN_GATED": 52738, "STRUCTURAL": 78257}   # POST_LOCK.md, ô trung tâm lưới, trước CK
NET_CASH_BN, SH_M = 256.248, 21.92
FLOOR = NET_CASH_BN * 1e9 / (SH_M * 1e6)     # ≈ 11.690 đ/cp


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

    oc = pd.read_csv(os.path.join(FIGS, "outcomes_base.csv"))
    vals = oc["value_pre_ck"].to_numpy() * (1 - DISC)
    wts = oc["weight"].to_numpy()
    pct_below = float(wts[vals < PRICE].sum() / wts.sum())

    # 00. Hero: chuỗi giá trị + bảng cân đối + thanh định giá
    fig = plt.figure(figsize=(7.4, 3.0))
    ax = fig.add_axes([0, 0.12, 1, 0.88]); ax.axis("off"); ax.set_xlim(0, 100); ax.set_ylim(0, 40)
    chain = [("Mỏ Mũi Tàu", "GP tới 2043"), ("Khai thác", "1,0 tr m³/năm"),
             ("Đá thành phẩm", "1x2, 4x6, 0x4, mi"), ("Khách hàng", "nhà thầu, bê tông")]
    for i, (a, b) in enumerate(chain):
        x = 2 + i * 12.2
        ax.add_patch(FancyBboxPatch((x, 26), 10.6, 9.5, boxstyle="round,pad=0.3", fc=NAVY if i == 0 else "#E8EDF3", ec="none"))
        ax.text(x + 5.3, 32.4, a, ha="center", va="center", fontsize=7.4, fontweight="bold", color="white" if i == 0 else NAVY)
        ax.text(x + 5.3, 28.6, b, ha="center", va="center", fontsize=5.9, color="white" if i == 0 else "#445")
        if i < 3:
            ax.annotate("", (x + 12.0, 30.7), (x + 10.9, 30.7), arrowprops=dict(arrowstyle="->", color=GREY))
    ax.text(2, 38.3, "Một mỏ chủ lực, bán đá xây dựng cho cụm đô thị TP.HCM", fontsize=8.6, fontweight="bold", color=NAVY)
    ax.add_patch(FancyBboxPatch((53, 25.6), 45, 10.3, boxstyle="round,pad=0.3", fc="#F6E3DE", ec="none"))
    ax.text(55, 33.4, "256,2 tỷ", fontsize=15, fontweight="bold", color=ACCENT, va="center")
    ax.text(71, 33.4, "tiền ròng sau nghĩa vụ (30/09/2026)", fontsize=7.4, color="#333", va="center")
    ax.text(55, 28.3, f"≈ {vn(FLOOR)} đ/cp · LNST 9T/2026 160,1 tỷ (+70% so cùng kỳ)", fontsize=7.0, color="#333", va="center")
    y0 = 9; lo, hi = 20_000, 95_000
    X = lambda v: 4 + (v - lo) / (hi - lo) * 92  # noqa: E731
    ax.text(2, 21.2, "Giá 27/11/2026 so với vùng giá trị hợp lý sau chiết khấu thanh khoản (P10–P90)", fontsize=8.6, fontweight="bold", color=NAVY)
    ax.add_patch(plt.Rectangle((X(lo), y0), X(hi) - X(lo), 4, color="#EEF1F4", lw=0))
    ax.add_patch(plt.Rectangle((X(P10), y0), X(P90) - X(P10), 4, color=NAVY, alpha=0.85, lw=0))
    ax.plot([X(C_POST)] * 2, [y0 - 1.2, y0 + 5.2], color="white", lw=2.2)
    ax.plot([X(PRICE)] * 2, [y0 - 2.5, y0 + 6.5], color=ACCENT, lw=2.4)
    ax.text(X(PRICE) - 1, y0 + 7.3, f"Giá {vn(PRICE)}", ha="right", fontsize=7.8, color=ACCENT, fontweight="bold")
    ax.text(X(C_POST) + 1, y0 + 7.3, f"Tâm {vn(C_POST)}", ha="left", fontsize=7.8, color=NAVY, fontweight="bold")
    ax.text(X(P10), y0 - 3.6, vn(P10), ha="center", fontsize=7.2, color=NAVY)
    ax.text(X(P90), y0 - 3.6, vn(P90), ha="center", fontsize=7.2, color=NAVY)
    for v in range(20_000, 95_001, 10_000):
        ax.text(X(v), y0 - 7.2, f"{v // 1000}k", ha="center", fontsize=6.4, color="#888")
    save(fig, "fig_00_hero", "Nguồn: BCTN 2025 (tr.3, 6: mỏ Mũi Tàu, công suất); BCTC riêng Q3/2026 (tiền, tiền gửi, vay, quỹ khen thưởng phúc lợi); mô hình định giá của nhóm nghiên cứu (sau chiết khấu thanh khoản 3,70% cho lệnh 5 tỷ); giá DNSE 27/11/2026.",
         pd.DataFrame({"muc": ["gia", "p10", "tam", "p90", "tien_rong_sau_nghia_vu_ty", "tien_rong_dcp"], "gia_tri": [PRICE, P10, C_POST, P90, NET_CASH_BN, FLOOR]}))
    plt.close(fig)

    # 01. Doanh thu + LNST theo quý + biên gộp 4 quý (BQ, khớp BCTC Q3)
    import pyarrow  # noqa: F401
    fin = pd.read_parquet("/home/trido/thanhdt/WorkingClaude/data/bq_cache/ticker_financial.parquet", filters=[("ticker", "==", "NNC")])
    fin = fin.sort_values("time")
    fin = fin[(fin["quarter"] >= "2024Q1") & (fin["quarter"] <= "2026Q3")].reset_index(drop=True)
    fin["rev"] = fin["Revenue_P0"] / 1e9; fin["np"] = fin["NP_P0"] / 1e9; fin["gpm4q"] = fin["GPM_P0"] * 100
    fin["lab"] = fin["quarter"].str[4:] + "/" + fin["quarter"].str[2:4]
    x = np.arange(len(fin)); is26 = fin["quarter"].str.startswith("2026")
    fig, ax = plt.subplots(figsize=(7.2, 3.1))
    ax.bar(x, fin["rev"], color=np.where(is26, NAVY, LIGHT), width=0.68, label="Doanh thu thuần quý")
    ax.bar(x, fin["np"], color=np.where(is26, ACCENT, GREY), width=0.36, label="LNST quý")
    for i, v in enumerate(fin["np"]):
        ax.text(i, v + 2, vn(v, 1), ha="center", fontsize=6.6, color="white" if is26[i] else "#333", fontweight="bold" if is26[i] else "normal")
    ax.set_xticks(x, fin["lab"], fontsize=7.4); ax.set_ylabel("tỷ đồng"); ax.set_ylim(0, 200)
    ax2 = ax.twinx(); ax2.plot(x, fin["gpm4q"], color=GREEN, marker="o", ms=3, lw=1.4, label="Biên gộp 4 quý (trục phải)")
    ax2.set_ylim(0, 70); ax2.set_ylabel("%"); ax2.grid(False); ax2.spines["right"].set_visible(True)
    h1, l1 = ax.get_legend_handles_labels(); h2, l2 = ax2.get_legend_handles_labels()
    ax.legend(h1 + h2, l1 + l2, fontsize=7.2, frameon=False, loc="upper left", ncol=3)
    ax.set_title("Doanh thu và LNST quý cao nhất trong 11 quý; biên gộp 4 quý từ 26% lên 53%")
    fig.tight_layout(rect=(0, 0.08, 1, 1))
    save(fig, "fig_01_quarterly", "Nguồn: tav2_bq.ticker_financial (Revenue_P0, NP_P0, GPM_P0 = biên gộp 4 quý), cache 29/11/2026. Q3/2026 khớp BCTC riêng Q3/2026: DT thuần 149,49 tỷ, LNST 69,29 tỷ; biên gộp riêng Q3/2026 57,9%.",
         fin[["quarter", "rev", "np", "gpm4q"]])
    plt.close(fig)

    # 03. Tiền + tiền gửi vs vay (BCTC)
    cb = pd.DataFrame({"moc": ["31/12/2025", "30/09/2026"], "tien": [87.53, 25.47], "tien_gui_ky_han": [238.75, 322.44], "vay": [28.89, 74.89]})
    cb["tong_tien"] = cb["tien"] + cb["tien_gui_ky_han"]
    fig, ax = plt.subplots(figsize=(7.2, 2.7))
    xi = np.arange(2); w = 0.3
    ax.bar(xi - w / 2, cb["tong_tien"], w, color=NAVY, label="Tiền + tiền gửi có kỳ hạn")
    ax.bar(xi + w / 2, cb["vay"], w, color=ACCENT, label="Vay ngắn + dài hạn")
    for i in range(2):
        ax.text(i - w / 2, cb["tong_tien"][i] + 8, vn(cb["tong_tien"][i], 1), ha="center", fontsize=7.6)
        ax.text(i + w / 2, cb["vay"][i] + 8, vn(cb["vay"][i], 1), ha="center", fontsize=7.6)
    ax.set_xticks(xi, cb["moc"]); ax.set_ylim(0, 420); ax.set_ylabel("tỷ đồng")
    ax.legend(fontsize=7.4, frameon=False, loc="upper center")
    ax.set_title("Tiền + tiền gửi 347,9 tỷ; vay tăng lên 74,9 tỷ để đền bù đất mỏ Tam Lập")
    fig.tight_layout(rect=(0, 0.08, 1, 1))
    save(fig, "fig_03_cash_debt", "Nguồn: BCTC riêng Q3/2026 (BCĐKT; V2: tiền gửi 6 tháng 278,97 + 12 tháng 43,47 tỷ), BCTC kiểm toán 2025. Tiền gửi 52,13 tỷ tại Public Bank đang bảo lãnh khoản vay đền bù Tam Lập.", cb)
    plt.close(fig)

    # 05. Football field
    rows = [
        ("Phân phối kết cục mô hình (P10–P90, sau CK)", P10, P90, C_POST),
        ("Lãi suất chiết khấu r ±100bp (trước CK)", S["r+100bp"]["mean"], S["r-100bp"]["mean"], C_PRE),
        ("Ke nội địa 13,4% – 12,3% (trước CK)", S["Ke_0.134"]["mean"], S["Ke_0.123"]["mean"], None),
        ("Tam Lập: vượt dự toán 30% – thấp hơn 15% (trước CK)", S["TamLap_vuot_30pct_C"]["mean"], S["TamLap_upside_C"]["mean"], C_PRE),
        ("Ba trạng thái ngành (ô trung tâm, trước CK)", BRANCH["CYCLICAL"], BRANCH["STRUCTURAL"], BRANCH["ADMIN_GATED"]),
        ("Bội số ngành ICB4 (P/B – P/E chuẩn hoá), chỉ đối chiếu", VM["ICB4_2353"]["v_pb"], VM["ICB4_2353"]["v_pe_norm"], None),
        ("Sàn: tiền ròng sau nghĩa vụ / cp", FLOOR - 400, FLOOR + 400, None),
    ]
    ff = pd.DataFrame(rows, columns=["phuong_phap", "thap", "cao", "tam"])
    fig, ax = plt.subplots(figsize=(7.2, 3.5))
    for i, r in ff.iterrows():
        yv = len(ff) - 1 - i
        ax.barh(yv, r["cao"] - r["thap"], left=r["thap"], color=ACCENT if i == 0 else (GREY if i >= 5 else NAVY), height=0.5, alpha=0.88)
        if i == 6:
            ax.text(r["cao"] + 900, yv, vn(FLOOR), va="center", fontsize=7.4)
        else:
            ax.text(r["thap"] - 900, yv, vn(r["thap"]), ha="right", va="center", fontsize=7.2)
            ax.text(r["cao"] + 900, yv, vn(r["cao"]), ha="left", va="center", fontsize=7.2)
        if r["tam"] is not None and r["tam"] == r["tam"]:
            ax.plot(r["tam"], yv, "|", color="white", ms=14, mew=2)
    ax.set_yticks(range(len(ff)), ff["phuong_phap"][::-1], fontsize=7.2)
    ax.axvline(PRICE, color="#333", ls=":", lw=1.2, label=f"Giá 27/11/2026: {vn(PRICE)}")
    ax.axvline(C_POST, color=ACCENT, ls="--", lw=1.0, label=f"Tâm sau CK: {vn(C_POST)}")
    ax.legend(fontsize=7, frameon=True, framealpha=0.95, loc="lower right")
    ax.set_xlim(0, 100000); ax.set_xlabel("đồng/cổ phiếu")
    ax.xaxis.set_major_formatter(lambda v, p: f"{v / 1e3:.0f}k")
    ax.set_title("Giá 44.750: trong vùng P10–P90, dưới các dải độ nhạy trước CK")
    fig.tight_layout(rect=(0, 0.08, 1, 1))
    save(fig, "fig_05_football_field", "Nguồn: mô hình định giá của nhóm nghiên cứu (dữ liệu đến 30/09/2026; r 13,5%). Vạch trắng = tâm hoặc nhánh giữa. CK = chiết khấu thanh khoản 3,70% (lệnh 5 tỷ, ADV250 2,02 tỷ). Bội số ngành: tav2_bq.ticker_1m 27/11/2026, ICB4 2353 n = 9. Thanh xám: chỉ đối chiếu, không vào tâm.", ff)
    plt.close(fig)

    # 06. Phân phối kết cục
    fig, ax = plt.subplots(figsize=(7.2, 2.9))
    bins = np.arange(0, 140001, 4000)
    h, e = np.histogram(vals, bins=bins, weights=wts / wts.sum())
    ax.bar(e[:-1] + 2000, h * 100, width=3600, color=[ACCENT if b + 4000 <= PRICE else NAVY for b in e[:-1]])
    ax.axvline(PRICE, color="#333", ls=":", lw=1.2); ax.text(PRICE - 800, max(h) * 100 * 0.97, f"Giá {vn(PRICE)}", ha="right", fontsize=7.6)
    for k, (v, s) in enumerate(((P10, "P10"), (P50, "P50"), (P90, "P90"))):
        ax.axvline(v, color=GREY, ls="--", lw=0.8); ax.text(v + 700, max(h) * 100 * (1.04 if k == 1 else 0.84), f"{s} {vn(v)}", fontsize=7, color="#555")
    ax.set_xlabel("giá trị/cổ phiếu sau chiết khấu thanh khoản, đ"); ax.set_ylabel("% trọng số"); ax.set_ylim(0, max(h) * 100 * 1.12)
    ax.xaxis.set_major_formatter(lambda v, p: f"{v / 1e3:.0f}k")
    ax.set_title(f"{vn(pct_below * 100, 1)}% trọng số kết cục nằm dưới giá {vn(PRICE)}; dải rộng vì biên đá sau 2028 chưa biết")
    fig.tight_layout(rect=(0, 0.08, 1, 1))
    save(fig, "fig_06_outcomes", f"Nguồn: mô hình định giá của nhóm nghiên cứu, {vn(len(vals))} kết cục có trọng số (lưới giả định của mô hình gốc gồm ba trạng thái ngành, × capex duy trì × LNST Q4/2026), nhân (1 − 3,70%). Cột đỏ: dưới giá.",
         pd.DataFrame({"bin_lo": e[:-1], "weight": h}))
    plt.close(fig)

    # 07. Độ nhạy r / Ke
    rs = pd.DataFrame({"muc": ["r −100bp\n(12,5%)", "r −50bp\n(13,0%)", "r 13,5%\n(neo)", "r +50bp\n(14,0%)", "r +100bp\n(14,5%)"],
                       "gia_tri": [S["r-100bp"]["mean"], S["r-50bp"]["mean"], C_PRE, S["r+50bp"]["mean"], S["r+100bp"]["mean"]]})
    fig, ax = plt.subplots(figsize=(7.2, 2.8))
    ax.bar(range(5), rs["gia_tri"], color=[NAVY, NAVY, ACCENT, NAVY, NAVY], width=0.6)
    for i, v in enumerate(rs["gia_tri"]):
        ax.text(i, v + 150, vn(v), ha="center", fontsize=7.8, fontweight="bold")
    ax.set_xticks(range(5), rs["muc"], fontsize=7.4); ax.set_ylim(54000, 61000); ax.set_ylabel("tâm trước CK, đ/cp")
    ax.axhline(S["Ke_0.123"]["mean"], color=GREEN, ls="--", lw=0.9); ax.text(4.35, S["Ke_0.123"]["mean"] + 100, f"Ke 12,3%: {vn(S['Ke_0.123']['mean'])}", ha="right", fontsize=7, color=GREEN)
    ax.axhline(S["Ke_0.134"]["mean"], color=GREY, ls="--", lw=0.9); ax.text(4.35, S["Ke_0.134"]["mean"] + 100, f"Ke 13,4%: {vn(S['Ke_0.134']['mean'])}", ha="right", fontsize=7, color="#555")
    ax.set_title("Mỗi ±50bp lãi suất dịch tâm ~1,5%: mỏ có hạn 2043 và nhiều tiền ròng nên ít nhạy với r")
    fig.tight_layout(rect=(0, 0.08, 1, 1))
    save(fig, "fig_07_rate_sens", "Nguồn: mô hình của nhóm nghiên cứu. r = 13,5% tại lãi huy động 12T hiệu dụng 7,40% (neo 03/11/2026; 29/11 vẫn 7,40%), điều chỉnh 1:1. Đường ngang: cùng mô hình, chỉ đổi r sang hai đầu dải Ke nội địa.",
         rs.assign(muc=rs["muc"].str.replace("\n", " ")))
    plt.close(fig)

    # 08. Giá 12 tháng + sự kiện
    px = pd.read_csv(os.path.join(FIGS, "price_raw.csv"), parse_dates=["time"]).sort_values("time").reset_index(drop=True)
    fig, ax = plt.subplots(figsize=(7.2, 3.0))
    ax.plot(px["time"], px["Close"], color=NAVY, lw=1.3)
    ax.axhline(C_POST, color=ACCENT, ls="--", lw=0.9)
    ax.text(px["time"].iloc[0], C_POST + 600, f"Tâm sau CK {vn(C_POST)}", fontsize=7, color=ACCENT, ha="left")
    ax.yaxis.set_major_formatter(lambda v, p: vn(v))
    ev = [("2026-04-13", "13/04 CBTT trúng đấu giá Tam Lập"), ("2026-04-17", "17/04 ĐHĐCĐ"), ("2026-10-20", "20/10 BCTC Q3"), ("2026-11-20", "20/11 QĐ 8284")]
    ymax = px["Close"].max()
    for k, (d, s) in enumerate(ev):
        dd = pd.Timestamp(d); ax.axvline(dd, color=GREY, lw=0.8, ls=":")
        ax.text(dd, ymax * (1.04 - 0.05 * k), " " + s, fontsize=6.7, color="#444", ha="left" if k < 2 else "right")
    ax.plot(px["time"].iloc[-1], PRICE, "o", color=ACCENT, ms=5)
    ax.set_ylabel("đ/cp (điều chỉnh cổ tức)"); ax.set_ylim(px["Close"].min() * 0.9, ymax * 1.09)
    lo_i, hi_i = px["Close"].idxmin(), px["Close"].idxmax()
    ax.set_title(f"Giá 12 tháng: cao {vn(px['Close'][hi_i])} ({px['time'][hi_i]:%d/%m/%y}), thấp {vn(px['Close'][lo_i])} ({px['time'][lo_i]:%d/%m/%y})")
    fig.tight_layout(rect=(0, 0.08, 1, 1))
    save(fig, "fig_08_price_12m", "Nguồn: tav2_bq.ticker (Close điều chỉnh cổ tức tiền mặt) 27/11/2025–27/11/2026; giá 27/11 khớp DNSE close_price G1. Mốc sự kiện là quan sát, không gán nhân quả cho biến động giá.",
         px)
    plt.close(fig)

    # 10. Khung ảnh sản phẩm / hoạt động (BCTN 2025)
    from PIL import Image, ImageDraw, ImageFont
    items = [("p06_x53.jpeg", "Khoan nổ tại mỏ Mũi Tàu", "khâu khai thác, Đồng Phú"),
             ("p07_x60.jpeg", "Đá 4x6", "bê tông lót, móng đường"),
             ("p07_x80.jpeg", "Đá hộc", "kè, tường chắn, rọ đá"),
             ("p07_x91.jpeg", "Đá 0x4", "cấp phối nền đường, sân bãi")]
    W, H = 352, 240
    panel = Image.new("RGB", (W * 4 + 5 * 8, H + 80), "white")
    fb, fr = ImageFont.truetype(FONT_B, 17), ImageFont.truetype(FONT, 14)
    d = ImageDraw.Draw(panel)
    for k, (f, t1, t2) in enumerate(items):
        im = Image.open(os.path.join(FIGS, "ar_src", f)).convert("RGB")
        r = max(W / im.width, H / im.height); im = im.resize((int(im.width * r) + 1, int(im.height * r) + 1))
        l, tp = (im.width - W) // 2, (im.height - H) // 2
        im = im.crop((l, tp, l + W, tp + H))
        x0 = 8 + k * (W + 8); panel.paste(im, (x0, 8)); d.rectangle([x0, 8, x0 + W - 1, 8 + H - 1], outline="#C9D1DA")
        d.text((x0 + 2, H + 16), t1, font=fb, fill=NAVY); d.text((x0 + 2, H + 40), t2, font=fr, fill="#444")
    big = Image.new("RGB", (panel.width, panel.height + 26), "white"); big.paste(panel, (0, 0))
    ImageDraw.Draw(big).text((8, panel.height + 2), "Ảnh: Báo cáo thường niên 2025 của công ty (bản tiếng Anh, tr.6–7). Công dụng theo mô tả của công ty. Công ty không công bố sản lượng theo sản phẩm.", font=ImageFont.truetype(FONT, 13), fill="#666")
    big.save(os.path.join(FIGS, "fig_10_products.png"))
    pd.DataFrame(items, columns=["file", "nhan", "chu_thich"]).assign(nguon="src/20260324_AR2025_EN.pdf tr.6-7 (pymupdf extract_image)").to_csv(os.path.join(FIGS, "fig_10_products.csv"), index=False)

    from PIL import ImageChops
    mp = Image.open(os.path.join(FIGS, "fig_09_map.png")).convert("RGB")
    bb = ImageChops.difference(mp, Image.new("RGB", mp.size, "white")).point(lambda v: 255 if v > 12 else 0).getbbox()
    if bb:
        mp.crop((0, 0, min(mp.width, bb[2] + 20), mp.height)).save(os.path.join(FIGS, "fig_09_map_crop.png"))

    print("pct_below(post CK) =", round(pct_below, 4), " P10/P50/P90 =", round(P10), round(P50), round(P90), " center =", round(C_POST), " floor =", round(FLOOR))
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
        page.insert_text((42, 34), "NNC — CTCP Đá Núi Nhỏ · Báo cáo Due Diligence · dữ liệu đến 30/09/2026, giá 27/11/2026", fontname="dv", fontsize=7.2, color=(0.12, 0.23, 0.37))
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
