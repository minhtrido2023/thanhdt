"""Biểu đồ + PDF + HTML cho báo cáo DD nhà đầu tư SIP (dữ liệu tài chính đến 30/09/2026; giá đóng cửa 27/11/2026).

Chạy:  /home/trido/thanhdt/wc_venv/bin/python -I -B build_report.py [figs|pdf|html|all]
Nguồn số (không tạo số định giá mới):
  ../calc/r4_output.json, ../calc/model_r4.py (import, KHÔNG ghi file) — phân phối 11.664 kết cục, độ nhạy, sàn
  ../post_lock/post_lock_out.json, vmkt_kcn_out.json — giá DNSE 27/11/2026, ADV, CK thanh khoản, V_mkt, định giá ngược
  ../inputs/notes_read_q3_2026.md — số BCTC HN Q3/2026; BCTN 2025 (figs/dl_bctn/, ảnh figs/bctn_img/)
  figs/price_raw.csv — tav2_bq.ticker (cache local) SIP Close/Price 27/11/2025–27/11/2026
Mỗi hình ghi kèm CSV dữ liệu vẽ (figs/fig_XX_*.csv).
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DIR = os.path.dirname(HERE)
FIGS = os.path.join(HERE, "figs")
STEM = "SIP_DD_investor_report_20261129"

NAVY, ACCENT, GREY, LIGHT, GREEN, GOLD = "#1F3A5F", "#C8553D", "#9AA5B1", "#D9DEE4", "#2E7D5B", "#E0A526"
SK = "/home/trido/.claude/skills/dd-investor-report"
FONT = SK + "/fonts/BeVietnamPro-Regular.ttf"
FONT_B = SK + "/fonts/BeVietnamPro-Bold.ttf"

R4 = json.load(open(os.path.join(DIR, "calc", "r4_output.json"), encoding="utf-8"))
PL = json.load(open(os.path.join(DIR, "post_lock", "post_lock_out.json"), encoding="utf-8"))
VK = json.load(open(os.path.join(DIR, "post_lock", "vmkt_kcn_out.json"), encoding="utf-8"))
PRICE = PL["price"]                       # 41.950, DNSE close_price G1 27/11/2026 14:45
DISC = PL["liq"]["disc_5ty_adv120"]       # 1,46%
C_PRE, C_POST = PL["pre"]["center"], PL["post_5ty"]["center"]
P10, P50, P90 = PL["post_5ty"]["p10"], PL["post_5ty"]["p50"], PL["post_5ty"]["p90"]
SRC_BCTC = "Nguồn: BCTC hợp nhất Q3/2026 (chưa soát xét), BCTC 6T/2026 soát xét, BCTC 2025 kiểm toán (EY), BCTN 2025; tính toán của nhóm nghiên cứu."


def vn(x, d=0):
    s = f"{x:,.{d}f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".")


def outcomes():
    """Tái tạo phân phối 11.664 kết cục từ mô hình đã khoá (import, không ghi file); sau quyền, sau CK."""
    import itertools
    sys.path.insert(0, os.path.join(DIR, "calc"))
    sys.path.insert(0, os.path.join(DIR, "calc", "base_r3"))
    import model_r4 as R
    a, opt = R.axes(7)
    names = list(a)
    V, W, L = [], [], []
    for combo in itertools.product(*[a[n] for n in names]):
        x = {n: c[1] for n, c in zip(names, combo)}
        wt = 1.0
        for c in combo:
            wt *= c[2]
        v = R.value4(R.R, x["gcore"], x["land"][0] * x["perha_mult"], x["land"][1], x["credit"], x["nci"], x["recover"],
                     x["taxdef"], x["ktpl"], vat_mult=x["vat"], ha_less=x["ha"], gpm_mult=x["gpm"], **opt)
        V.append((v - R.DIV_PS) * (1 - DISC)); W.append(wt); L.append(dict(zip(names, [c[0] for c in combo])))
    sw = sum(W)
    c = sum(v * w for v, w in zip(V, W)) / sw
    assert abs(c - C_POST) < 0.5, (c, C_POST)       # khớp post_lock_out.json
    return V, W, L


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
    fig.text(0.01, 0.01, "\n".join(textwrap.wrap(source, 150)), fontsize=6.4, color="#666", ha="left", va="bottom")
    fig.savefig(os.path.join(FIGS, name + ".png"), dpi=200)
    if df is not None:
        df.to_csv(os.path.join(FIGS, name + ".csv"), index=False)


def crop_to(im, ratio):
    w, h = im.size
    if w / h > ratio:
        nw = int(h * ratio); x = (w - nw) // 2
        return im.crop((x, 0, x + nw, h))
    nh = int(w / ratio); y = (h - nh) // 2
    return im.crop((0, y, w, y + nh))


def figs():
    import numpy as np
    import pandas as pd
    from PIL import Image, ImageDraw, ImageFont
    plt = setup_mpl()
    from matplotlib.patches import FancyBboxPatch
    V, W, L = outcomes()
    V, W = np.array(V), np.array(W); W = W / W.sum()
    pct_below = float(W[V < PRICE].sum())
    scen = {}
    for lb in ("xau", "co_so", "tot"):
        m = np.array([d["land"] == lb for d in L])
        scen[lb] = (float(W[m].sum()), float((V[m] * W[m]).sum() / W[m].sum()))
    k = lambda v: f"{vn(v / 1000, 1)}k"

    # 00 HERO -----------------------------------------------------------------
    fig = plt.figure(figsize=(7.4, 3.2))
    axp = fig.add_axes([0.0, 0.10, 0.38, 0.90]); axp.axis("off")
    im = crop_to(Image.open(os.path.join(FIGS, "bctn_img", "ph_p004_x36.png")).convert("RGB"), 0.38 * 7.4 / (0.90 * 3.2))
    axp.imshow(im, aspect="auto")
    axp.text(0.04, 0.05, "KCN của SIP — ảnh: BCTN 2025", transform=axp.transAxes, color="white", fontsize=6.2,
             bbox=dict(fc="#0d1b2a", ec="none", alpha=0.75, pad=2))
    axk = fig.add_axes([0.41, 0.50, 0.58, 0.48]); axk.axis("off")
    kpis = [("Giá 27/11/2026", "41.950 đ"), ("Tâm sau CK", "51.193 đ"), ("LNST mẹ 9T/26 · YoY", "1.078 tỷ · +7,6%"),
            ("Tiền thuê nhận trước", "15.077 tỷ"), ("Quỹ đất KCN còn lại", "937 ha"), ("Tín dụng phi ngân hàng", "6.016 tỷ")]
    for i, (lab, v) in enumerate(kpis):
        x, y = (i % 3) * 0.34, 0.55 if i < 3 else 0.02
        axk.add_patch(plt.Rectangle((x, y), 0.31, 0.42, color="#F3F5F7", transform=axk.transAxes))
        axk.text(x + 0.02, y + 0.25, v, fontsize=12.5 if len(v) < 10 else 9.4, weight="bold", color=ACCENT if i == 5 else NAVY, transform=axk.transAxes)
        axk.text(x + 0.02, y + 0.07, lab, fontsize=6.3, color="#444", transform=axk.transAxes)
    axv = fig.add_axes([0.43, 0.17, 0.54, 0.22])
    lo, hi = 25_000, 80_000
    axv.barh(0, PL["post_5ty"]["max"] - PL["post_5ty"]["min"], left=PL["post_5ty"]["min"], color=LIGHT, height=0.5)
    axv.barh(0, P90 - P10, left=P10, color="#7F95AE", height=0.5)
    axv.plot([C_POST] * 2, [-0.25, 0.25], color="white", lw=2.4)
    axv.text(C_POST, 0.42, f"tâm {vn(C_POST)}", ha="center", fontsize=7, color=NAVY, weight="bold")
    axv.axvline(PRICE, color=ACCENT, lw=2, ls="--"); axv.text(PRICE - 700, 0.42, f"giá {vn(PRICE)}", ha="right", fontsize=7, color=ACCENT, weight="bold")
    axv.text(P10, -0.68, f"P10 {k(P10)}", ha="center", fontsize=6.4, color="#444"); axv.text(P90, -0.68, f"P90 {k(P90)}", ha="center", fontsize=6.4, color="#444")
    axv.set_xlim(lo, hi); axv.set_ylim(-0.9, 0.8); axv.set_yticks([]); axv.grid(False); axv.spines["left"].set_visible(False)
    ticks = list(range(30_000, 80_001, 10_000)); axv.set_xticks(ticks); axv.set_xticklabels([f"{t // 1000}k" for t in ticks], fontsize=7)
    axv.set_title("Giá TRONG vùng giá trị hợp lý, nửa dưới (đ/cp, sau quyền, sau CK)", fontsize=8, pad=3)
    save(fig, "fig_00_hero", "Nguồn: DNSE (đóng cửa 27/11/2026); BCTC HN Q3/2026; mô hình của nhóm nghiên cứu (11.664 kết cục; dải nhạt = min–max, dải đậm = P10–P90; sau chiết khấu thanh khoản 1,46%). Ảnh: BCTN 2025 SIP tr.4.",
         pd.DataFrame({"chi_so": [a for a, _ in kpis] + ["p10", "p90", "tam_sau_ck"], "gia_tri": [b for _, b in kpis] + [round(P10), round(P90), round(C_POST)]}))
    plt.close(fig)

    # 01 Mô hình kinh doanh ------------------------------------------------------
    fig, ax = plt.subplots(figsize=(7.2, 2.9)); ax.axis("off"); ax.set_xlim(0, 100); ax.set_ylim(0, 60)

    def box(x, y, w, h, t, fc, tc="white", fs=7.0):
        ax.add_patch(plt.Rectangle((x, y), w, h, fc=fc, ec="none"))
        ax.text(x + w / 2, y + h / 2, t, ha="center", va="center", fontsize=fs, color=tc, weight="bold")

    def arrow(x1, y1, x2, y2):
        ax.annotate("", (x2, y2), (x1, y1), arrowprops=dict(arrowstyle="-|>", color=GREY, lw=1.2))
    box(1, 40, 22, 14, "Doanh nghiệp FDI\nthuê đất KCN\n(cả thời hạn)", "#E8EEF5", NAVY)
    box(31, 40, 30, 14, "Tiền thuê trả trước\nDT chưa thực hiện 15.077 tỷ\n(+1.702 trong 9T/26)", NAVY)
    box(69, 40, 30, 14, "Phân bổ dần vào DT\n9T/26: 342 tỷ, biên gộp 69%\n(phi tiền mặt)", "#E8EEF5", NAVY)
    box(31, 21, 30, 13, "Tiền gửi, cho vay CTCK, trái phiếu\n13.808 tỷ tài sản tài chính", GOLD, "#1d2731", 6.6)
    box(69, 21, 30, 13, "Lãi tài chính ròng 9T/26\n379 tỷ ≈ 26% LNTT", "#FBEFD6", "#1d2731", 6.8)
    box(1, 2, 22, 13, "EVN / nhà máy nước\n(mua đầu vào)", "#E8EEF5", NAVY)
    box(31, 2, 30, 13, "Bán lại điện, nước + dịch vụ KCN\nDT 9T/26: 6.245 tỷ", GREEN)
    box(69, 2, 30, 13, "LN gộp 735 tỷ\n(điện nước biên 8,7%; dịch vụ 46%)", "#E3EEE8", "#1d2731", 6.8)
    arrow(23, 47, 31, 47); arrow(61, 47, 69, 47); arrow(46, 40, 46, 34); arrow(61, 27.5, 69, 27.5)
    arrow(23, 8.5, 31, 8.5); arrow(61, 8.5, 69, 8.5)
    ax.set_title("Ba dòng lãi: phân bổ tiền thuê đất, lãi trên tiền nhận trước, bán lại điện nước trong KCN", fontsize=9)
    save(fig, "fig_01_model", "Số 9T/2026, tỷ đồng (DT tiện ích = điện nước 5.730,3 + dịch vụ KCN 514,8; LN gộp 497,0 + 238,4; lãi tài chính ròng = DT tài chính 646,1 − CP tài chính 267,6). " + SRC_BCTC,
         pd.DataFrame({"khoi": ["dt_chua_th_3009", "tang_9T", "phan_bo_9T", "tai_san_tc", "lai_tc_rong_9T", "dt_tien_ich_9T", "lng_tien_ich_9T"],
                       "ty_dong": [15077.2, 1701.8, 341.8, 13808.1, 378.5, 6245.1, 735.4]}))
    plt.close(fig)

    # 02 LN gộp theo mảng + cầu nối LNTT -------------------------------------------
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(7.2, 3.0), gridspec_kw={"width_ratios": [1, 1.25]})
    fig.subplots_adjust(bottom=0.27, top=0.82, left=0.17, right=0.98, wspace=0.32)
    seg = ["Điện, nước KCN", "Dịch vụ KCN khác", "Phân bổ thuê đất", "BĐS + khác"]
    g25 = [439.9, 212.9, 211.8, 977.5 - 439.9 - 212.9 - 211.8]; g26 = [497.0, 238.4, 235.8, 1072.2 - 497.0 - 238.4 - 235.8]
    y = np.arange(4)[::-1]
    a1.barh(y + 0.19, g25, 0.38, color=LIGHT, label="9T/2025"); a1.barh(y - 0.19, g26, 0.38, color=NAVY, label="9T/2026")
    for yi, a_, b_ in zip(y, g25, g26):
        a1.text(b_ + 8, yi - 0.19, f"{vn(b_)} ({'+' if b_ >= a_ else ''}{vn((b_ / a_ - 1) * 100, 0)}%)", va="center", fontsize=6.8, weight="bold")
    a1.set_yticks(y); a1.set_yticklabels(seg, fontsize=7.2); a1.set_xlim(0, 720); a1.legend(fontsize=6.6, frameon=False, loc="lower right")
    a1.set_title("LN gộp theo mảng (tỷ)", fontsize=8.6)
    wf = [("Tiện ích\n+dịch vụ", 735.4), ("Phân bổ\nđất", 235.8), ("BĐS\n+khác", 101.0), ("BH\n+QL", -108.4),
          ("Tài chính\nròng", 378.5), ("Liên\nkết", 47.8), ("Khác", 75.6)]
    cum = 0
    for i, (lab, v) in enumerate(wf):
        c = ACCENT if v < 0 else (GOLD if "Tài chính" in lab else (GREY if lab == "Khác" else NAVY))
        a2.bar(i, v, bottom=cum if v >= 0 else cum + v, color=c, width=0.62)
        a2.text(i, cum + max(v, 0) + 20, vn(v), ha="center", fontsize=6.6)
        cum += v
    a2.bar(len(wf), cum, color="#1d2731", width=0.62); a2.text(len(wf), cum + 20, vn(cum), ha="center", fontsize=7, weight="bold")
    a2.set_xticks(range(len(wf) + 1)); a2.set_xticklabels([w[0] for w in wf] + ["LNTT\n9T/26"], fontsize=6.4)
    a2.set_ylim(0, 1650); a2.set_title("Từ LN gộp tới LNTT 9T/2026 (tỷ)", fontsize=8.6)
    fig.suptitle("LN gộp tiện ích và dịch vụ KCN tăng 12–13%; lãi tài chính ròng ≈26% LNTT", x=0.01, ha="left", fontsize=9.6, weight="bold", color="#1d2731")
    save(fig, "fig_02_profit", "BĐS + khác = hàng hoá, xây dựng, bán BĐS, dịch vụ khác. Khác = LN khác 75,6 (gồm lãi thanh lý hợp đồng hợp tác 67,8, một lần). " + SRC_BCTC,
         pd.DataFrame({"mang": seg, "lng_9T25": g25, "lng_9T26": g26}))
    pd.DataFrame(wf + [("LNTT", round(cum, 1))], columns=["khoan", "ty_dong"]).to_csv(os.path.join(FIGS, "fig_02_waterfall.csv"), index=False)
    plt.close(fig)

    # 04 Bản đồ (make_map.py) — cắt lề trắng phần bản đồ --------------------------
    from PIL import ImageChops
    mp = Image.open(os.path.join(FIGS, "fig_04_map_raw.png")).convert("RGB")
    import textwrap
    body = mp.crop((0, 0, 1490, 1135))
    srcl = textwrap.wrap("Ranh giới: geoBoundaries VNM-ADM1 (2008, tỉnh cũ; Bình Dương nay thuộc TP.HCM). Toạ độ: OpenStreetMap Nominatim (tra 01/11/2026), vị trí gần đúng theo tên KCN/xã, không phải ranh dự án. Diện tích còn lại: BCTN 2025 (31/12/2025).", 120)
    out = Image.new("RGB", (body.width, body.height + 30 * len(srcl) + 16), "white"); out.paste(body, (0, 0))
    fs_ = ImageFont.truetype(FONT, 21)
    for i_, ln in enumerate(srcl):
        ImageDraw.Draw(out).text((30, body.height + 6 + 30 * i_), ln, font=fs_, fill="#777")
    out.save(os.path.join(FIGS, "fig_04_map.png"))
    pd.read_csv(os.path.join(FIGS, "map_points.csv")).to_csv(os.path.join(FIGS, "fig_04_map.csv"), index=False)

    # 05 Khung ảnh BCTN ---------------------------------------------------------
    names = [("ph_p020_x492.png", "Cổng KCN Phước Đông (Tây Ninh) —\nKCN lớn nhất, 2.189 ha", "BCTN 2025 SIP, trang PDF 20"),
             ("ph_p031_x614.png", "Khu liên hợp Phước Đông – Bời Lời:\nnhà máy thuê đất dài hạn", "BCTN 2025 SIP, trang PDF 31"),
             ("ph_p030_x609.png", "KCN Đông Nam (TP.HCM):\nđất thương phẩm đã thuê 88,7%", "BCTN 2025 SIP, trang PDF 30"),
             ("ph_p022_x528.png", "Điện mặt trời áp mái, điện nước KCN:\n86% doanh thu 2025", "BCTN 2025 SIP, trang PDF 22")]
    fb = ImageFont.truetype(FONT_B, 21)
    tw, th = 700, 400; cap = 70; pad = 14
    can = Image.new("RGB", (2 * tw + 3 * pad, 2 * (th + cap) + 3 * pad + 30), "white"); dr = ImageDraw.Draw(can)
    for kk, (fn, c, _) in enumerate(names):
        gx, gy = kk % 2, kk // 2
        im = crop_to(Image.open(os.path.join(FIGS, "bctn_img", fn)).convert("RGB"), tw / th).resize((tw, th))
        x0 = pad + gx * (tw + pad); y0 = pad + gy * (th + cap + pad)
        can.paste(im, (x0, y0)); dr.rectangle([x0, y0, x0 + tw - 1, y0 + th - 1], outline="#C9D2DC")
        dr.multiline_text((x0 + 4, y0 + th + 6), c, font=fb, fill=NAVY, spacing=4)
    dr.text((pad, can.height - 30), "Ảnh: Báo cáo thường niên 2025 của SIP (trang PDF 20, 22, 30, 31), saigonvrg.com.vn.", font=ImageFont.truetype(FONT, 18), fill="#666")
    can.save(os.path.join(FIGS, "fig_05_photos.png"))
    pd.DataFrame(names, columns=["anh", "chu_thich", "nguon"]).assign(chu_thich=lambda d: d["chu_thich"].str.replace("\n", " ")).to_csv(os.path.join(FIGS, "fig_05_photos.csv"), index=False)

    # 06 Bảng cân đối ---------------------------------------------------------------
    fig, ax = plt.subplots(figsize=(7.2, 2.7)); fig.subplots_adjust(bottom=0.25, top=0.86, left=0.20, right=0.97)
    A = [("Tiền + tiền gửi", 400.8 + 7187.6, NAVY), ("Cho vay CTCK", 4223.4, ACCENT), ("Trái phiếu DN", 1792.4, "#E08A6F"), ("Cổ phiếu", 203.9, GREY)]
    Lb = [("Vay ngân hàng", 5494.2, "#555"), ("CP hạ tầng phải trả", 3262.8, GREY)]
    for row, parts in ((1, A), (0, Lb)):
        left_ = 0
        for lab, v, c in parts:
            ax.barh(row, v, left=left_, color=c, height=0.55)
            if v > 900:
                ax.text(left_ + v / 2, row, f"{lab}\n{vn(v)}", ha="center", va="center", fontsize=6.6, color="white", weight="bold")
            left_ += v
        ax.text(left_ + 120, row, vn(left_), va="center", fontsize=7.6, weight="bold")
    ax.set_yticks([1, 0]); ax.set_yticklabels(["Tài sản tài chính", "Nghĩa vụ"], fontsize=8); ax.set_xlim(0, 16_000)
    ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: vn(v)))
    ax.set_title("Ròng 5.051 tỷ; 6.016 tỷ trong đó là cho vay CTCK và trái phiếu doanh nghiệp")
    save(fig, "fig_06_balance", "Tỷ đồng, 30/09/2026 (hợp nhất). Phần nhỏ cuối thanh tài sản: cổ phiếu 203,9 (giá trị hợp lý). Chưa trừ quỹ khen thưởng phúc lợi 638,8 và cổ tức 1.089,5 chi 11/12/2026. Trái phiếu: Thời Đại Mới T&T 1.000,7; Vinhomes 363,6; Phước Sơn 200,0; khác 228,1. Công ty mẹ riêng ròng 781 tỷ. " + SRC_BCTC,
         pd.DataFrame([("tai_san", l, v) for l, v, _ in A] + [("nghia_vu", l, v) for l, v, _ in Lb], columns=["nhom", "khoan", "ty_dong"]))
    plt.close(fig)

    # 07 Giá 12 tháng -----------------------------------------------------------------
    px = pd.read_csv(os.path.join(FIGS, "price_raw.csv"), parse_dates=["time"]).sort_values("time").reset_index(drop=True)
    fig, ax = plt.subplots(figsize=(7.2, 2.9))
    ax.plot(px["time"], px["Close"], color=NAVY, lw=1.3)
    ax.axhspan(P10, P90, color=ACCENT, alpha=0.07); ax.axhline(C_POST, color=ACCENT, ls="--", lw=0.9)
    ax.text(px["time"].iloc[0], P10 + 600, f"tâm sau CK {vn(C_POST)} (vạch đứt); dải P10–P90 tô nhạt", fontsize=7, color=ACCENT)
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: vn(v)))
    ev = [("2026-04-21", "21/04 ĐHĐCĐ"), ("2026-06-10", "10/06 Chủ tịch bán 3,7 tr cp"), ("2026-10-30", "30/10 BCTC Q3"), ("2026-11-19", "19/11 GDKHQ 4.500 đ")]
    ytop = max(px["Close"].max(), P90) * 1.02
    for kk, (d, s) in enumerate(ev):
        dd = pd.Timestamp(d); ax.axvline(dd, color=GREY, lw=0.8, ls=":")
        ax.text(dd, ytop - kk * 2600, " " + s, fontsize=6.6, color="#444", ha="left" if kk < 2 else "right")
    ax.plot(px["time"].iloc[-1], PRICE, "o", color=ACCENT, ms=5)
    ax.set_ylim(min(px["Close"].min(), P10) * 0.95, ytop + 1500); ax.set_ylabel("đ/cp (điều chỉnh cổ tức)")
    r12 = px["Close"].iloc[-1] / px["Close"].iloc[0] - 1
    ax.set_title(f"12 tháng: {vn(r12 * 100, 1)}% (giá điều chỉnh cổ tức); giá 27/11 gần cận dưới dải P10–P90")
    fig.tight_layout(rect=(0, 0.08, 1, 1))
    save(fig, "fig_07_price", "Nguồn: tav2_bq.ticker (Close điều chỉnh cổ tức tiền) 27/11/2025–27/11/2026; giá 27/11 khớp DNSE. Sự kiện: CBTT công ty. Mốc là quan sát, không gán nhân quả.", px)
    plt.close(fig)

    # 08 Football field (ba trụ cột) ---------------------------------------------------------
    rs = R4["r_sens_post"]; vm = PL["v_mkt"]; rv = PL["reverse"]; fl = R4["floor"]
    rows = [("Trụ 1 · Phân phối kết cục P10–P90 (sau CK)", P10, P90, C_POST, ACCENT),
            ("Trụ 1 · r ±100bp (trước CK)", rs["+100bp"], rs["-100bp"], C_PRE, NAVY),
            ("Trụ 1 · Ke 13,4% – 12,3% (trước CK)", rs["Ke 13.4%"], rs["Ke 12.3%"], None, NAVY),
            ("Trụ 2 · Nhóm KCN thuần P/E 8,0× – BĐS ICB P/E 13,5×", VK["v_pe"], vm["ICB4"]["v_pe"], None, GOLD),
            ("Trụ 3 · Sàn tài sản tài chính ròng (thiểu số 31%–9,9%)", 8256, fl["group_attrib_post"], None, GREY),
            ("Trụ 3 · Bỏ hẳn quỹ đất 937 ha (sau CK)", rv["center_post_no_unleased_land"] - 300, rv["center_post_no_unleased_land"] + 300, None, GREY)]
    ff = pd.DataFrame([r[:4] for r in rows], columns=["phuong_phap", "thap", "cao", "tam"])
    fig, ax = plt.subplots(figsize=(7.2, 3.2)); fig.subplots_adjust(bottom=0.2, top=0.88, left=0.43, right=0.97)
    for i, (lab, lo_, hi_, ce, col) in enumerate(rows):
        yv = len(rows) - 1 - i
        ax.barh(yv, hi_ - lo_, left=lo_, color=col, height=0.5, alpha=0.9)
        if i == 5:
            ax.text(lo_ - 700, yv, vn(rv["center_post_no_unleased_land"]), ha="right", va="center", fontsize=6.8)
        else:
            ax.text(lo_ - 700, yv, vn(lo_), ha="right", va="center", fontsize=6.8); ax.text(hi_ + 700, yv, vn(hi_), ha="left", va="center", fontsize=6.8)
        if ce:
            ax.plot(ce, yv, "|", color="white", ms=13, mew=2)
    ax.set_yticks(range(len(rows))); ax.set_yticklabels([r[0] for r in rows][::-1], fontsize=6.9)
    ax.axvline(PRICE, color="#333", ls=":", lw=1.3); ax.text(PRICE, len(rows) - 0.45, "giá 41.950", ha="center", fontsize=7.2, weight="bold")
    ax.set_xlim(0, 90_000); ax.set_ylim(-0.6, len(rows) - 0.2); ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v / 1e3:.0f}k"))
    ax.set_title("Giá nằm giữa sàn tài sản tài chính và vùng giá trị nội tại")
    save(fig, "fig_08_football_field", "Đ/cp, cơ sở sau quyền. Vạch trắng = tâm. Trụ 2: P/B nhóm ICB (11.490) không vẽ vì không so được (tiền thuê trả trước không vào vốn chủ). Trụ 3 sàn: 8.256–11.978, chưa trừ tổn thất tín dụng. Nguồn: mô hình của nhóm nghiên cứu; bội số nhóm so sánh 27/11/2026.",
         ff)
    plt.close(fig)

    # 09 Phân phối kết cục --------------------------------------------------------------
    fig, ax = plt.subplots(figsize=(7.2, 2.8))
    bins = np.arange(28000, 78001, 2000)
    h, e = np.histogram(V, bins=bins, weights=W)
    ax.bar(e[:-1] + 1000, h * 100, width=1800, color=[ACCENT if b + 2000 <= PRICE else NAVY for b in e[:-1]])
    ax.axvline(PRICE, color="#333", ls=":", lw=1.2); ax.text(PRICE - 400, h.max() * 100 * 0.92, "giá 41.950", ha="right", fontsize=7.4, weight="bold")
    for v, s in ((P10, "P10"), (P50, "P50"), (P90, "P90")):
        ax.axvline(v, color=GREY, ls="--", lw=0.8); ax.text(v + 300, h.max() * 100 * 1.06, f"{s} {vn(v)}", fontsize=6.8, color="#555")
    ax.set_xlabel("giá trị/cổ phiếu sau quyền, sau chiết khấu thanh khoản, đ"); ax.set_ylabel("% trọng số"); ax.set_ylim(0, h.max() * 100 * 1.16)
    ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v / 1e3:.0f}k"))
    ax.set_title(f"Khoảng {vn(pct_below * 100, 1)}% trọng số kết cục nằm dưới giá 41.950")
    fig.tight_layout(rect=(0, 0.08, 1, 1))
    save(fig, "fig_09_outcomes", "Nguồn: mô hình của nhóm nghiên cứu, 11.664 kết cục có trọng số (đất × tăng trưởng lõi × tín dụng × lợi ích thiểu số × thuế hoãn lại × quỹ phúc lợi × số ha × biên gộp × thuế GTGT), trừ 4.500 đ/cp, nhân (1 − 1,46%).",
         pd.DataFrame({"bin_lo": e[:-1], "weight": h}))
    plt.close(fig)

    # 10 Độ nhạy ngoài tâm (tornado, trước CK) ---------------------------------------------
    vp = R4["variants_post"]
    tor = [("Giá đất ròng ×0,75 / ×1,25 cố định", vp["perha ×0,75 cố định"]["delta"], vp["perha ×1,25 cố định"]["delta"]),
           ("Tổn thất tín dụng 30% cố định", vp["tín dụng 30% cố định (C)"]["delta"], 0),
           ("Mất trọn tạm ứng bên liên quan", vp["#7 mất trọn tạm ứng 643,7 (C)"]["delta"], 0),
           ("Thu hồi chi phí đất đã chi 60%", vp["recover 60% (C)"]["delta"], 0),
           ("Thuế GTGT khấu trừ = 0 / theo sổ chắc chắn", vp["VAT−DTL: 0 (p1)"]["delta"], 724),
           ("Lợi ích thiểu số trục 8,5/20/31% / 9,9% cố định", vp["NCI: trục r3 8,5/20/31"]["delta"], vp["NCI: 9,9% cố định (A)"]["delta"]),
           ("Biên gộp ×0,9457 chắc chắn / ×1", -800, vp["GPM: ×1 (p1)"]["delta"])]
    tdf = pd.DataFrame(tor, columns=["bien", "xuong", "len"])
    fig, ax = plt.subplots(figsize=(7.2, 3.0)); fig.subplots_adjust(bottom=0.29, top=0.88, left=0.36, right=0.97)
    for i, (lab, dn, up) in enumerate(tor):
        yv = len(tor) - 1 - i
        ax.barh(yv, dn, color=ACCENT, height=0.55); ax.barh(yv, up, color=GREEN, height=0.55)
        ax.text(dn - 120, yv, vn(dn), ha="right", va="center", fontsize=6.8)
        if up:
            ax.text(up + 120, yv, "+" + vn(up), ha="left", va="center", fontsize=6.8)
    ax.axvline(0, color="#333", lw=0.8); ax.set_yticks(range(len(tor))); ax.set_yticklabels([t[0] for t in tor][::-1], fontsize=7)
    ax.set_xlim(-5600, 4800); ax.set_xlabel("thay đổi tâm, đ/cp (trước CK; tâm 51.954)")
    ax.set_title("Hai biến chi phối: giá đất ròng và chất lượng tín dụng")
    save(fig, "fig_10_sensitivity", "Nguồn: mô hình của nhóm nghiên cứu; mỗi dòng đổi MỘT giả định so với tâm, các trục khác giữ phân phối. Các nhánh tiêu cực chưa có dữ liệu chỉ là độ nhạy, không vào tâm. Thuế GTGT +724 và biên gộp −800 theo bảng điều kiện đổi số.", tdf)
    plt.close(fig)

    pd.DataFrame([(k_, round(p, 4), round(v)) for k_, (p, v) in scen.items()], columns=["nhanh_dat", "xac_suat", "tam_sau_ck"]).to_csv(os.path.join(FIGS, "tab_scenarios.csv"), index=False)
    print("pct_below(post CK) =", round(pct_below, 4), " scen =", {k_: (round(p, 3), round(v)) for k_, (p, v) in scen.items()})
    print("12m return", round(r12 * 100, 2), "hi/lo", px["Close"].max(), px["Close"].min())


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
BREAK_BEFORE = ("7.", "Phụ lục A")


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
        page.insert_text((42, 34), "SIP — CTCP Đầu tư Sài Gòn VRG · Báo cáo Due Diligence · dữ liệu đến 30/09/2026, giá 27/11/2026", fontname="dv", fontsize=7.2, color=(0.12, 0.23, 0.37))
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
