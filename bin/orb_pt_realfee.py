#!/home/trido/thanhdt/wc_venv/bin/python
# -*- coding: utf-8 -*-
"""orb_pt_realfee.py — số paper ORB theo PHÍ THẬT + cổng bật lại ORB LIVE (user duyệt 2026-12-02).

KHÔNG sửa orb_pt.py / data/orb_pt_log.csv (sổ paper append-only, phí giả định 0,6bps giữ nguyên). Script này
ĐỌC sổ đó, thay phí 0,6bps bằng phí đo từ sao kê DNSE (báo cáo khớp lệnh 30/11 + 01/12/2026, 2 vòng khớp):
    phí/vòng/HĐ = 12.500đ cố định (sở 2.700×2 + DNSE 1.000×2 + bù trừ VSD 2.550×2) + thuế 0,0085% giá trị mỗi chiều
    ⇒ 42.437đ (30/11) và 42.470đ (01/12) — khớp TỪNG ĐỒNG với used−lỗ đọc từ API broker.
Trượt giá GIỮ GIẢ ĐỊNH paper (1 tick/chiều): chỉ 2 phiên thật, chưa đủ để thay.

Mẫu: tape ghép 1.129 phiên 2022-02-17..2026-09-25 (data/orb_ext_tape_*.csv, từ commit 220c70bd1 — file gốc đã bị
dọn khỏi research/) + sổ paper các ngày SAU 2026-09-25. DSR đúng phương pháp analyse.py (N=20, SR0 = e/√n).

CỔNG BẬT LẠI (user duyệt 2026-12-02; chi tiết kb/projects/orb-futures-sleeve-20261116.md):
  1 [tay] có CƠ CHẾ kinh tế HOẶC biến thể Sharpe năm ≥1,7 sau phí thật (khai trước, tính vào số trial)
  2 [máy] ≥250 phiên paper MỚI kể từ FORWARD_SINCE + Sharpe(phí thật) ≥1,0 + DSR(toàn mẫu) ≥0,95
  3 [tay] vốn chịu được sụt giảm lịch sử (1 HĐ: −47…−55tr) + điểm dừng lỗ cộng dồn 25tr ⇒ về paper
  4 [tay] áp diff cọc Deal; xử việc stop 2,5% nằm sau mức DNSE tự đóng
Đổi cấu hình paper (orb_pt.py) hoặc chọn biến thể ⇒ ĐẶT LẠI FORWARD_SINCE. Chỉ ĐỌC; không đụng broker.
"""
import json, os, sys
import numpy as np
import pandas as pd
from scipy import stats as st

WC = os.environ.get("ORB_RF_WC") or "/home/trido/thanhdt/WorkingClaude"
MULT = 100_000
OLD_FEE = 6e-5                      # phí giả định trong orb_pt.py
FIX_FEE_VND = 12_500                # đo sao kê 30/11 + 01/12
TAX_RATE_PER_SIDE = 0.000085        # 14.926/175.590.000 = 0,0085%
FORWARD_SINCE = "2026-12-03"        # đếm phiên forward SAU khi duyệt cổng; đổi config ⇒ đặt lại
GATE_N, GATE_SHARPE, GATE_DSR, TRIALS = 250, 1.0, 0.95, 20


def real_fee(entry):
    return FIX_FEE_VND / (entry * MULT) + 2 * TAX_RATE_PER_SIDE


def stats(x, trials=TRIALS):
    x = np.asarray(x, float); n = len(x); mu = x.mean(); sd = x.std(ddof=1); sr = mu / sd
    sk, ku = st.skew(x), st.kurtosis(x, fisher=False)
    psr = lambda sr_, sr0: st.norm.cdf((sr_ - sr0) * np.sqrt(n - 1) / np.sqrt(1 - sk * sr_ + (ku - 1) / 4 * sr_ ** 2))
    g = 0.5772156649
    e = (1 - g) * st.norm.ppf(1 - 1 / trials) + g * st.norm.ppf(1 - 1 / (trials * np.e))
    nav = np.cumprod(1 + x); dd = (nav / np.maximum.accumulate(nav) - 1).min()
    t = mu / (sd / np.sqrt(n))
    need = (2 * sd / mu) ** 2 if mu > 0 else None            # phiên để t=2 nếu mean/sd giữ nguyên
    return {"n": n, "mean_bps": round(mu * 1e4, 2), "sd_bps": round(sd * 1e4, 1), "sharpe": round(sr * np.sqrt(252), 2),
            "t": round(t, 2), "psr0": round(float(psr(sr, 0)), 4), "dsr": round(float(psr(sr, e / np.sqrt(n))), 4),
            "maxdd_cum": round(float(dd), 4), "cum": round(float(nav[-1] - 1), 4),
            "sessions_for_t2": None if need is None else int(need)}


def main():
    paper = pd.read_csv(f"{WC}/data/orb_pt_log.csv"); paper["date"] = paper["date"].astype(str)
    ext = pd.read_csv(f"{WC}/data/orb_ext_tape_20220217_20260925.csv"); ext["date"] = ext["date"].astype(str)
    for df in (paper, ext):
        df["fee_real"] = real_fee(df["entry"])
        df["net_real"] = df["net"] + OLD_FEE - df["fee_real"]
    tail = paper[~paper["date"].isin(set(ext["date"])) & (paper["date"] > ext["date"].max())]
    comb = pd.concat([ext[["date", "net", "net_real", "entry"]], tail[["date", "net", "net_real", "entry"]]], ignore_index=True)
    fwd = paper[paper["date"] >= FORWARD_SINCE]
    out = {"asof_paper": paper["date"].iloc[-1], "fee_bps_typical": round(float(real_fee(1750) * 1e4), 2),
           "paper_since_0609": {"phi_giả_định": stats(paper["net"]), "phi_thật": stats(paper["net_real"])},
           "ghép_2022_nay": {"phi_giả_định": stats(comb["net"]), "phi_thật": stats(comb["net_real"])},
           "forward": {"since": FORWARD_SINCE, "n": int(len(fwd))}}
    if len(fwd) >= 2:
        out["forward"]["phi_thật"] = stats(fwd["net_real"])
    sh_fwd = out["forward"].get("phi_thật", {}).get("sharpe")
    dsr = out["ghép_2022_nay"]["phi_thật"]["dsr"]
    out["cổng_2"] = {"n_forward": f"{len(fwd)}/{GATE_N}", "sharpe_forward": f"{sh_fwd}/{GATE_SHARPE}",
                     "dsr_toàn_mẫu": f"{dsr}/{GATE_DSR}",
                     "đạt": bool(len(fwd) >= GATE_N and sh_fwd is not None and sh_fwd >= GATE_SHARPE and dsr >= GATE_DSR)}
    paper[["date", "sig", "entry", "net", "fee_real", "net_real"]].to_csv(f"{WC}/data/orb_pt_realfee.csv", index=False, float_format="%.10g")
    with open(f"{WC}/data/orb_pt_realfee_status.json", "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print(json.dumps(out, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
