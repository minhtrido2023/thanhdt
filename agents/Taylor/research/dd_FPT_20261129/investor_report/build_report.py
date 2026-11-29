"""Biểu đồ + PDF + HTML cho báo cáo DD nhà đầu tư FPT (dữ liệu tài chính đến 30/09/2026; giá đóng cửa 27/11/2026).

Chạy:  /home/trido/thanhdt/wc_venv/bin/python -I build_report.py [figs|pdf|html|all]
Nguồn số (không tạo số định giá mới):
  ../calc/model_r4b_out.json           — tâm, P10/P50/P90, độ nhạy r, Ke, độ nhạy ngoài base, phân phối kết cục (n=1.080)
  ../post_lock/post_lock_r4b_out.json  — giá DNSE 27/11/2026, chiết khấu thanh khoản, kết cục sau CK, định giá ngược
  ../post_lock/post_lock_out.json      — ADV, V_mkt peer ICB
  figs/price_raw.csv                   — data/bq_cache/ticker (tav2_bq.ticker) FPT Close/Price 27/11/2025–27/11/2026
  Thông cáo KQKD 9T/2026 (p02–p03), BCTC HN Q3/2026 (p03–p07, p37, p43–p44), BCTN 2025 (ảnh trang PDF 26, 50, 54).
Mỗi hình ghi kèm CSV dữ liệu vẽ (figs/fig_XX_*.csv). Bản đồ: scripts/make_maps.sh (make_map.py của skill).
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DIR = os.path.dirname(HERE)
FIGS = os.path.join(HERE, "figs")
STEM = "FPT_DD_investor_report_20261129"

NAVY, ACCENT, GREY, LIGHT, GREEN = "#1F3A5F", "#E8711A", "#9AA5B1", "#D9DEE4", "#2E7D5B"
SK = "/home/trido/.claude/skills/dd-investor-report"
FONT = SK + "/fonts/BeVietnamPro-Regular.ttf"
FONT_B = SK + "/fonts/BeVietnamPro-Bold.ttf"

M = json.load(open(os.path.join(DIR, "calc", "model_r4b_out.json"), encoding="utf-8"))
PL = json.load(open(os.path.join(DIR, "post_lock", "post_lock_r4b_out.json"), encoding="utf-8"))
PL0 = json.load(open(os.path.join(DIR, "post_lock", "post_lock_out.json"), encoding="utf-8"))
PRICE = PL["price"]                  # 44.600, DNSE close_price G1 27/11/2026 14:45
DISC = PL["adv250_5bn"]["disc"]      # 0,19% (lệnh 5 tỷ, ADV250 558,5 tỷ)
C_PRE, C_POST = PL["pre"]["center"], PL["adv250_5bn"]["center"]
P10, P50, P90 = PL["adv250_5bn"]["p10"], PL["adv250_5bn"]["p50"], PL["adv250_5bn"]["p90"]
SH = 1885.727648                     # triệu CP (Q3HN p44)
FLOOR_NC = 4086.0       # đ/cp, POST_LOCK.md: (12.232,5 − 1.885,7 − 1.476,9 − 1.165,8)/1,8857 (làm tròn)
FLOOR_LISTED = 16103.0  # đ/cp, POST_LOCK.md: (18.215,2 + 12.150,2)/1,8857 (làm tròn)
VM3 = PL0["v_mkt"]["groups"]["ICB3_953"]["v_mkt_pe"]
VM4 = PL0["v_mkt"]["groups"]["ICB4_9537"]["v_mkt_pe"]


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
    pct_below = float(wts[vals < PRICE].sum() / wts.sum())
    scen = {}
    raw = np.array(M["outcomes_vals"])
    for i, s in enumerate(("XAU", "CO_SO", "TOT")):   # lưới: kịch bản là vòng ngoài cùng, 360 kết cục/kịch bản
        scen[s] = float(np.average(raw[i * 360:(i + 1) * 360], weights=wts[i * 360:(i + 1) * 360]))
    pd.DataFrame({"kich_ban": list(scen), "trong_so": [0.275, 0.45, 0.275], "tam_truoc_ck": list(scen.values())}).to_csv(
        os.path.join(FIGS, "scenario_centers.csv"), index=False)

    # 00. Hero: cơ cấu lợi nhuận 9T + sàn tài sản + thanh định giá
    fig = plt.figure(figsize=(7.4, 3.0))
    ax = fig.add_axes([0, 0.12, 1, 0.88]); ax.axis("off"); ax.set_xlim(0, 100); ax.set_ylim(0, 40)
    blocks = [("Khối Công nghệ", "89% DT · 58% LNTT 9T", "LNTT +16,6%"),
              ("Giáo dục, Đầu tư, Khác", "11% DT · 42% LNTT 9T", "LNTT +17,6%"),
              ("Liên kết FTEL · FRT", "45,66% · 46,54%", "theo thị giá 27/11")]
    for i, (a, b, c) in enumerate(blocks):
        x = 2 + i * 16.4
        ax.add_patch(FancyBboxPatch((x, 24.5), 15.0, 11.0, boxstyle="round,pad=0.3", fc=NAVY if i == 0 else "#E8EDF3", ec="none"))
        ax.text(x + 7.5, 32.9, a, ha="center", va="center", fontsize=7.4, fontweight="bold", color="white" if i == 0 else NAVY)
        ax.text(x + 7.5, 29.6, b, ha="center", va="center", fontsize=6.5, color="white" if i == 0 else "#445")
        ax.text(x + 7.5, 26.6, c, ha="center", va="center", fontsize=6.5, color="#F6C9A6" if i == 0 else ACCENT)
    ax.text(2, 38.3, "Lõi CNTT xuất khẩu + giáo dục + hai cổ phần niêm yết lớn", fontsize=8.6, fontweight="bold", color=NAVY)
    ax.add_patch(FancyBboxPatch((52, 24.3), 46, 11.4, boxstyle="round,pad=0.3", fc="#FCE9DA", ec="none"))
    ax.text(54, 32.6, f"≈ {vn(FLOOR_NC + FLOOR_LISTED)} đ/cp", fontsize=14, fontweight="bold", color=ACCENT, va="center")
    ax.text(78.5, 32.6, f"≈ {vn((FLOOR_NC + FLOOR_LISTED) / PRICE * 100)}% giá", fontsize=9, fontweight="bold", color=ACCENT, va="center")
    ax.text(54, 27.4, f"Tiền ròng sau nghĩa vụ {vn(FLOOR_NC)} + FTEL/FRT theo thị giá {vn(FLOOR_LISTED)}", fontsize=6.9, color="#333", va="center")
    y0 = 9; lo, hi = 36_000, 66_000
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
    for v in range(38_000, 66_001, 4_000):
        ax.text(X(v), y0 - 7.2, f"{v // 1000}k", ha="center", fontsize=6.4, color="#888")
    save(fig, "fig_00_hero", "Nguồn: thông cáo KQKD 9T/2026 (cơ cấu khối); BCTC HN Q3/2026 (tiền ròng, quỹ KTPL, lợi ích thiểu số), cổ tức phải trả 1.885,7 tỷ; phần FTEL/FRT theo thị giá 27/11/2026; mô hình định giá của nhóm nghiên cứu (1.080 kết cục, sau chiết khấu thanh khoản 0,19%); giá DNSE 27/11/2026.",
         pd.DataFrame({"muc": ["gia", "p10", "tam", "p90", "tien_rong_sau_nghia_vu_dcp", "ftel_frt_thi_gia_dcp"],
                       "gia_tri": [PRICE, P10, C_POST, P90, FLOOR_NC, FLOOR_LISTED]}))
    plt.close(fig)

    # 01. Tăng trưởng 9T/2026 theo mảng + thị trường xuất khẩu (thông cáo KQKD 9T/2026)
    g = pd.DataFrame([("Ký mới CNTT nước ngoài", 23.1), ("DT CNTT nước ngoài", 11.6), ("DT CNTT trong nước", 29.8),
                      ("LNTT CNTT trong nước", 108.5), ("LNTT Khối Công nghệ", 16.6), ("DT GD, ĐT và Khác", -3.1),
                      ("LNTT GD, ĐT và Khác", 17.6), ("LNST cổ đông mẹ", 13.3)], columns=["chi_tieu", "yoy_pct"])
    ex = pd.DataFrame([("Nhật Bản", 13197, 17.2), ("Mỹ", 6485, 6.5), ("Châu Á–TBD", 5434, -4.6), ("Châu Âu", 3422, 35.3)],
                      columns=["thi_truong", "dt_9T_ty", "yoy_pct"])
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(7.4, 3.1), gridspec_kw={"width_ratios": [1.15, 1]})
    yy = np.arange(len(g))[::-1]
    cl = [GREEN if v >= 0 else ACCENT for v in g["yoy_pct"]]
    a1.barh(yy, np.clip(g["yoy_pct"], -10, 40), color=cl, height=0.6)
    for y, v in zip(yy, g["yoy_pct"]):
        a1.text(min(v, 40) + (1 if v >= 0 else -1), y, f"{'+' if v > 0 else ''}{vn(v, 1)}%", va="center", ha="left" if v >= 0 else "right", fontsize=7.2)
    a1.set_yticks(yy, g["chi_tieu"], fontsize=7.2); a1.set_xlim(-12, 50); a1.axvline(0, color="#555", lw=0.6)
    a1.set_title("9T/2026 so cùng kỳ (cùng phạm vi), %", fontsize=8.6)
    xi = np.arange(len(ex))
    a2.bar(xi, ex["dt_9T_ty"], color=NAVY, width=0.6)
    for i, r in ex.iterrows():
        a2.text(i, r["dt_9T_ty"] + 250, f"{vn(r['dt_9T_ty'])}\n{'+' if r['yoy_pct'] > 0 else ''}{vn(r['yoy_pct'], 1)}%", ha="center", fontsize=7)
    a2.set_xticks(xi, ex["thi_truong"], fontsize=7.4); a2.set_ylim(0, 16500); a2.set_ylabel("tỷ đồng")
    a2.set_title("DT CNTT nước ngoài 9T: 28.538 tỷ", fontsize=8.6)
    fig.suptitle("Tăng trưởng còn hai chữ số; Nhật lớn nhất, châu Âu nhanh nhất, châu Á–TBD giảm", x=0.01, ha="left", fontsize=9.6, fontweight="bold")
    fig.tight_layout(rect=(0, 0.07, 1, 0.94))
    save(fig, "fig_01_growth_export", "Nguồn: thông cáo KQKD 9T/2026 của FPT (21/10/2026, p02–p03); số 2025 công ty điều chỉnh theo cùng phương pháp hợp nhất 2026 (FTEL là liên kết). Nhật Bản +25,2% nếu tính theo JPY.",
         pd.concat([g.assign(nhom="tang_truong"), ex.assign(nhom="thi_truong")]))
    plt.close(fig)

    # 02. Cầu nối LNTT 9T/2025 (điều chỉnh) -> 9T/2026
    br = pd.DataFrame([("LNTT 9T/2025\n(điều chỉnh)", 7495.5), ("Khối\nCông nghệ", 718.6), ("Lãi công ty\nliên kết", 663.4),
                       ("GD, lãi ròng\nvà khác", -107.3), ("LNTT\n9T/2026", 8770.2)], columns=["buoc", "ty_dong"])
    fig, ax = plt.subplots(figsize=(7.2, 2.9))
    cum = 0
    for i, (lab, v) in enumerate(zip(br["buoc"], br["ty_dong"])):
        if i in (0, len(br) - 1):
            ax.bar(i, v, color=NAVY, width=0.6); top = v; cum = v if i == 0 else cum
        else:
            ax.bar(i, v, bottom=cum if v >= 0 else cum + v, color=GREEN if v >= 0 else ACCENT, width=0.6)
            cum += v; top = cum if v >= 0 else cum - v
        ax.text(i, top + 80, ("+" if 0 < i < len(br) - 1 and v > 0 else "") + vn(v, 1), ha="center", fontsize=7.6, fontweight="bold")
    ax.set_xticks(range(len(br)), br["buoc"], fontsize=7.4); ax.set_ylim(6800, 9200); ax.set_ylabel("tỷ đồng")
    ax.set_title("LNTT +1.275 tỷ: 52% từ lãi liên kết, 56% từ Khối Công nghệ, phần còn lại âm")
    fig.tight_layout(rect=(0, 0.08, 1, 1))
    save(fig, "fig_02_profit_bridge", "Nguồn: thông cáo KQKD 9T/2026 (Khối Công nghệ LNTT 5.052 tỷ +16,6%; khối GD, ĐT và Khác 3.719 tỷ +17,6%); BCTC HN Q3/2026 (lãi công ty liên kết 2.220 tỷ). Trục tung không bắt đầu từ 0.",
         br.assign(buoc=br["buoc"].str.replace("\n", " ")))
    plt.close(fig)

    # 03. Sàn tài sản tài chính và niêm yết (tỷ đồng -> đ/cp)
    st = pd.DataFrame([("Tiền + tiền gửi", 28829.5), ("Vay", -16596.4), ("Cổ tức phải trả", -1885.7), ("Quỹ KTPL", -1476.9),
                       ("Lợi ích thiểu số", -1165.8), ("FTEL (thị giá)", 18215.2), ("FRT (thị giá)", 12150.2)], columns=["khoan", "ty_dong"])
    st["dcp"] = st["ty_dong"] / SH * 1e3
    fig, ax = plt.subplots(figsize=(7.2, 3.0))
    cum = 0
    for i, r in st.iterrows():
        v = r["dcp"]
        ax.bar(i, v, bottom=cum if v >= 0 else cum + v, color=(NAVY if i == 0 else (GREEN if v >= 0 else ACCENT)), width=0.62)
        cum += v
        ax.text(i, max(cum, cum - v) + 300, ("+" if v > 0 else "") + vn(v), ha="center", fontsize=7.2)
    ax.bar(len(st), cum, color=NAVY, width=0.62); ax.text(len(st), cum + 300, vn(FLOOR_NC + FLOOR_LISTED), ha="center", fontsize=7.8, fontweight="bold")
    ax.axhline(PRICE, color="#333", ls=":", lw=1.1); ax.text(len(st) + 0.4, PRICE + 300, f"Giá {vn(PRICE)}", ha="right", fontsize=7.4)
    ax.set_xticks(range(len(st) + 1), list(st["khoan"]) + ["Sàn tài sản"], fontsize=7.0, rotation=0)
    ax.set_ylabel("đ/cổ phiếu"); ax.set_ylim(0, 48000); ax.yaxis.set_major_formatter(lambda v, p: vn(v))
    ax.set_title(f"Tiền ròng sau nghĩa vụ {vn(FLOOR_NC)} + FTEL/FRT {vn(FLOOR_LISTED)} ≈ {vn(FLOOR_NC + FLOOR_LISTED)} đ/cp, ~45% giá")
    fig.tight_layout(rect=(0, 0.08, 1, 1))
    save(fig, "fig_03_floor", "Nguồn: BCTC HN Q3/2026 (p03–p05: tiền 7.377,3; tiền gửi đáo hạn 21.452,2; vay 16.596,4; quỹ KTPL 1.476,9; lợi ích thiểu số 1.165,8), NQ HĐQT 02.10-2026 (cổ tức 1.000 đ, đã qua GDKHQ 27/11); phần FTEL 45,66% và FRT 46,54% theo giá 27/11/2026. 1.885,73 triệu CP. Chưa tính lõi CNTT.",
         st)
    plt.close(fig)

    # 05. Football field
    S = M["sens"]
    sens_lo, sens_hi = S["cap_ronic5y_ke"]["center"], S["k_ktpl_0"]["center"]
    rows = [
        ("Kết cục mô hình P10–P90 (sau CK)", P10, P90, C_POST),
        ("r ±100bp (trước CK)", M["r_sens"]["beta1.0_+100bp"], M["r_sens"]["beta1.0_-100bp"], C_PRE),
        ("Ke nội địa 13,4% – 12,3% (trước CK)", M["ke_band"]["0.134"], M["ke_band"]["0.123"], None),
        ("Độ nhạy ngoài base", sens_lo, sens_hi, None),
        ("P/E peer ICB4 – ICB3 (yếu)", VM4, VM3, None),
    ]
    ff = pd.DataFrame(rows, columns=["phuong_phap", "thap", "cao", "tam"])
    fig, ax = plt.subplots(figsize=(7.2, 3.2))
    for i, r in ff.iterrows():
        yv = len(ff) - 1 - i
        ax.barh(yv, r["cao"] - r["thap"], left=r["thap"], color=ACCENT if i == 0 else (GREY if i == 4 else NAVY), height=0.5, alpha=0.9)
        ax.text(r["thap"] - 400, yv, vn(r["thap"]), ha="right", va="center", fontsize=7.4)
        ax.text(r["cao"] + 400, yv, vn(r["cao"]), ha="left", va="center", fontsize=7.4)
        if r["tam"] is not None and r["tam"] == r["tam"]:
            ax.plot(r["tam"], yv, "|", color="white", ms=14, mew=2)
    ax.set_yticks(range(len(ff)), ff["phuong_phap"][::-1], fontsize=7.4)
    ax.axvline(PRICE, color="#333", ls=":", lw=1.2, label=f"Giá 27/11/2026: {vn(PRICE)}")
    ax.axvline(C_POST, color=ACCENT, ls="--", lw=1.0, label=f"Tâm sau CK: {vn(C_POST)}")
    ax.legend(fontsize=7, frameon=True, framealpha=0.95, loc="lower right")
    ax.set_xlim(30000, 68000); ax.set_xlabel("đồng/cổ phiếu")
    ax.xaxis.set_major_formatter(lambda v, p: f"{v / 1e3:.0f}k")
    ax.set_title("Giá 44.600 nằm trong vùng, dưới mọi tâm của các dải mô hình")
    fig.tight_layout(rect=(0, 0.08, 1, 1))
    save(fig, "fig_05_football_field", "Nguồn: mô hình định giá của nhóm nghiên cứu (dữ liệu đến 30/09/2026; r 13,5%). Vạch trắng = tâm. CK = chiết khấu thanh khoản 0,19% (lệnh 5 tỷ, ADV250 558,5 tỷ). Peer: P/E 4 quý trung vị (tav2_bq.ticker_1m 27/11/2026) × EPS 4 quý 5.456 đ; peer nhỏ, thanh khoản thấp. Độ nhạy ngoài base: từ RONIC 5 năm = Ke (45.609) tới không trích quỹ phúc lợi (54.518), không vào tâm.", ff)
    plt.close(fig)

    # 06. Phân phối kết cục
    fig, ax = plt.subplots(figsize=(7.2, 2.9))
    bins = np.arange(34000, 72001, 1000)
    h, e = np.histogram(vals, bins=bins, weights=wts)
    ax.bar(e[:-1] + 500, h * 100, width=900, color=[ACCENT if b + 1000 <= PRICE else NAVY for b in e[:-1]])
    ax.axvline(PRICE, color="#333", ls=":", lw=1.2); ax.text(PRICE - 300, max(h) * 100 * 0.92, f"Giá {vn(PRICE)}", ha="right", fontsize=7.6, bbox=dict(fc="white", ec="none", pad=0.5)); ax.set_ylim(0, max(h) * 100 * 1.15)
    for v, s in ((P10, "P10"), (P50, "P50"), (P90, "P90")):
        ax.axvline(v, color=GREY, ls="--", lw=0.8); ax.text(v + 200, max(h) * 100 * 1.06, f"{s} {vn(v)}", fontsize=7, color="#555", bbox=dict(fc="white", ec="none", pad=0.5))
    ax.set_xlabel("giá trị/cổ phiếu sau chiết khấu thanh khoản, đ"); ax.set_ylabel("% trọng số")
    ax.xaxis.set_major_formatter(lambda v, p: f"{v / 1e3:.0f}k")
    ax.set_title(f"Khoảng {vn(pct_below * 100, 1)}% trọng số kết cục nằm dưới giá {vn(PRICE)}")
    fig.tight_layout(rect=(0, 0.08, 1, 1))
    save(fig, "fig_06_outcomes", "Nguồn: mô hình định giá của nhóm nghiên cứu, 1.080 kết cục có trọng số (3 kịch bản × chuyển tiền × g dài hạn × FRT × liên kết khác × 2 nhánh ESOP), nhân (1 − 0,19%).",
         pd.DataFrame({"bin_lo": e[:-1], "weight": h}))
    plt.close(fig)

    # 07. Độ nhạy r / Ke
    R = M["r_sens"]
    rs = pd.DataFrame({"muc": ["r −100bp\n(12,5%)", "r −50bp\n(13,0%)", "r 13,5%\n(neo)", "r +50bp\n(14,0%)", "r +100bp\n(14,5%)"],
                       "gia_tri": [R["beta1.0_-100bp"], R["beta1.0_-50bp"], C_PRE, R["beta1.0_+50bp"], R["beta1.0_+100bp"]]})
    fig, ax = plt.subplots(figsize=(7.2, 2.8))
    ax.bar(range(5), rs["gia_tri"], color=[NAVY, NAVY, ACCENT, NAVY, NAVY], width=0.6)
    for i, v in enumerate(rs["gia_tri"]):
        ax.text(i, v + 150, vn(v), ha="center", fontsize=7.8, fontweight="bold")
    ax.set_xticks(range(5), rs["muc"], fontsize=7.4); ax.set_ylim(46000, 57000); ax.set_ylabel("tâm trước CK, đ/cp")
    ax.axhline(M["ke_band"]["0.123"], color=GREEN, ls="--", lw=0.9); ax.text(4.35, M["ke_band"]["0.123"] + 120, f"Ke 12,3%: {vn(M['ke_band']['0.123'])}", ha="right", fontsize=7, color=GREEN)
    ax.set_title("Mỗi ±50bp lãi suất dịch tâm khoảng ±2%: khoảng 43% giá trị không phụ thuộc r")
    fig.tight_layout(rect=(0, 0.08, 1, 1))
    save(fig, "fig_07_rate_sens", "Nguồn: mô hình của nhóm nghiên cứu. r = 13,5% tại lãi huy động 12T hiệu dụng 7,40% (neo 03/11/2026; 29/11 vẫn 7,40%), hệ số điều chỉnh 1:1. Đường ngang: cùng mô hình, chỉ đổi r sang Ke 12,3%. Giá 44.600 nằm dưới trục; định giá ngược: giá tương đương r ≈ 17,5%.",
         rs.assign(muc=rs["muc"].str.replace("\n", " ")))
    plt.close(fig)

    # 08. Giá 12 tháng + sự kiện (quan sát, không gán nhân quả)
    px = pd.read_csv(os.path.join(FIGS, "price_raw.csv"), parse_dates=["time"]).sort_values("time").reset_index(drop=True)
    fig, ax = plt.subplots(figsize=(7.2, 3.0))
    ax.plot(px["time"], px["Close"], color=NAVY, lw=1.3)
    ax.axhspan(P10, P90, color=ACCENT, alpha=0.08); ax.axhline(C_POST, color=ACCENT, ls="--", lw=0.9)
    ax.text(px["time"].iloc[-1], P90 + 1200, f"Tâm sau CK {vn(C_POST)} (vạch đứt); dải P10–P90 tô nhạt", fontsize=7, color=ACCENT, ha="right")
    ax.yaxis.set_major_formatter(lambda v, p: vn(v))
    ev = [("2026-04-16", "16/04 ĐHĐCĐ"), ("2026-09-21", "21/09 thưởng CP 10:1"), ("2026-10-21", "21/10 KQKD 9T")]
    ymax = px["Close"].max()
    for k, (d, s) in enumerate(ev):
        dd = pd.Timestamp(d); ax.axvline(dd, color=GREY, lw=0.8, ls=":")
        ax.text(dd, ymax * (1.0 - 0.06 * k), " " + s, fontsize=6.9, color="#444", ha="left" if k < 1 else "right")
    ax.plot(px["time"].iloc[-1], PRICE, "o", color=ACCENT, ms=5)
    ax.set_ylabel("đ/cp (điều chỉnh)")
    lo_i, hi_i = px["Close"].idxmin(), px["Close"].idxmax()
    ax.set_title(f"Giá điều chỉnh từ {vn(px['Close'][hi_i])} ({px['time'][hi_i]:%d/%m/%y}) về {vn(PRICE)}; thấp nhất {vn(px['Close'][lo_i])} ({px['time'][lo_i]:%d/%m})")
    fig.tight_layout(rect=(0, 0.08, 1, 1))
    save(fig, "fig_08_price_12m", "Nguồn: tav2_bq.ticker (Close điều chỉnh cổ tức tiền và cổ phiếu thưởng) 27/11/2025–27/11/2026; giá 27/11 khớp DNSE close_price G1. Mốc sự kiện là quan sát, không gán nhân quả.",
         px)
    plt.close(fig)

    # 09. Ghép 3 bản đồ khu vực (scripts/make_maps.sh)
    from PIL import Image, ImageDraw, ImageFont
    mp = [Image.open(os.path.join(FIGS, f)).convert("RGB") for f in ("map_north.png", "map_central.png", "map_south.png")]
    H = 1000
    mp = [m.resize((int(m.width * H / m.height), H)) for m in mp]
    W = mp[0].width + mp[1].width + 20
    pan = Image.new("RGB", (W, 2 * H + 90), "white")
    pan.paste(mp[0], (0, 0)); pan.paste(mp[1], (mp[0].width + 20, 0)); pan.paste(mp[2], (0, H + 20))
    ImageDraw.Draw(pan).multiline_text((mp[2].width + 60, H + 200), "Cơ sở chính (vị trí gần đúng):\n· Trụ sở 10 Phạm Văn Bạch, Hà Nội\n· ĐH FPT Hòa Lạc: XDCB dở dang 246,6 tỷ\n· FPT Complex và ĐH FPT Đà Nẵng\n· Quy Nhơn (Gia Lai): tổ hợp GD 61,0 tỷ\n· ĐH FPT TP.HCM (Khu CNC), Cần Thơ\n· Tổ hợp GD Bình Dương 415,4 tỷ,\n  Long An 36,9 tỷ (tô tỉnh)", font=ImageFont.truetype(FONT, 34), fill="#1F3A5F", spacing=14)
    ImageDraw.Draw(pan).text((20, 2 * H + 40), "Ba bản đồ khu vực (không phải bản đồ toàn quốc). Toạ độ: OpenStreetMap Nominatim, vị trí gần đúng; ranh giới tỉnh bản 2008. XDCB dở dang theo BCTC HN Q3/2026 p37.",
                              font=ImageFont.truetype(FONT, 26), fill="#555")
    pan.save(os.path.join(FIGS, "fig_09_maps.png"))

    # 10. Khung ảnh hoạt động (BCTN 2025)
    items = [("p54_4340.jpeg", "Kỹ sư phần mềm", "CNTT nước ngoài: 71% doanh thu 9T/2026", "BCTN 2025, tr. PDF 54"),
             ("p26_4063.jpeg", "Trung tâm dữ liệu", "thuộc FTEL, nay là công ty liên kết", "BCTN 2025, tr. PDF 26"),
             ("p50_4325.jpeg", "Khởi công trung tâm AI", "tỉnh Gia Lai (lễ khởi công)", "BCTN 2025, tr. PDF 50"),
             ("p26_4064.jpeg", "Sinh viên ĐH FPT", "khối GD: kế hoạch đầu tư 2026 3.000 tỷ", "BCTN 2025, tr. PDF 26")]
    W, H, cap = 352, 240, 64
    panel = Image.new("RGB", (W * 4 + 5 * 8, H + cap + 16), "white")
    fb, fr = ImageFont.truetype(FONT_B, 17), ImageFont.truetype(FONT, 13)
    d = ImageDraw.Draw(panel)
    for k, (f, t1, t2, _) in enumerate(items):
        im = Image.open(os.path.join(DIR, "src", "bctn_img", f)).convert("RGB")
        r = max(W / im.width, H / im.height); im = im.resize((int(im.width * r) + 1, int(im.height * r) + 1))
        l, tp = (im.width - W) // 2, (im.height - H) // 2
        im = im.crop((l, tp, l + W, tp + H))
        x0 = 8 + k * (W + 8); panel.paste(im, (x0, 8)); d.rectangle([x0, 8, x0 + W - 1, 8 + H - 1], outline="#C9D1DA")
        d.text((x0 + 2, H + 16), t1, font=fb, fill=NAVY); d.text((x0 + 2, H + 40), t2, font=fr, fill="#444")
    big = Image.new("RGB", (panel.width, panel.height + 26), "white"); big.paste(panel, (0, 0))
    ImageDraw.Draw(big).text((8, panel.height + 2), "Ảnh: Báo cáo thường niên 2025 của FPT (fpt.com, tải 29/11/2026), trang PDF 26, 50, 54. Ảnh chỉ minh hoạ hoạt động do công ty công bố.", font=ImageFont.truetype(FONT, 13), fill="#666")
    big.save(os.path.join(FIGS, "fig_10_photos.png"))
    pd.DataFrame(items, columns=["file", "nhan", "chu_thich", "nguon"]).to_csv(os.path.join(FIGS, "fig_10_photos.csv"), index=False)

    print("pct_below(post CK) =", round(pct_below, 4), " P10/P50/P90 =", round(P10), round(P50), round(P90), " center =", round(C_POST))
    print("scenario centers:", {k: round(v) for k, v in scen.items()}, " floor:", round(FLOOR_NC), round(FLOOR_LISTED))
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
BREAK_BEFORE = ("1.", "4.", "Phụ lục A")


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
        page.insert_text((42, 34), "FPT — CTCP FPT · Báo cáo Due Diligence cập nhật 29/11/2026 · dữ liệu đến 30/09/2026, giá 27/11/2026", fontname="dv", fontsize=7.2, color=(0.12, 0.23, 0.37))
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
