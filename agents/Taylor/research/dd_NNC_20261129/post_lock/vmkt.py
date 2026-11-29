"""Trụ cột 3 (SAU KHOÁ): V_mkt cùng ICB4 (2353) / ICB3 (235x) — trung vị P/E, P/B peer (ticker_1m cache, phiên mới nhất),
peer lọc: PE>0, PB>0, Trading_Value_1M_P50 >= 1 tỷ, trừ chính mã. Áp lên EPS TTM, EPS chuẩn hoá (ROE5Y×BVPS) và BVPS của mã.
DISPLAY-ONLY (tham chiếu thị trường), không đổi tâm."""
import json, os
import pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__))
d = pd.read_parquet('/home/trido/thanhdt/WorkingClaude/data/bq_cache/ticker_1m.parquet'); t = d[d.time == d.time.max()].copy()
me = t[t.ticker == 'NNC'].iloc[0]; px = float(me.Price); eps_ttm = px / float(me.PE); bvps = float(me.BVPS); eps_norm = float(me.ROE5Y) * bvps
t['icb'] = t.ICB_Code.astype('Int64')
peer = t[(t.ticker != 'NNC') & (t.PE > 0) & (t.PB > 0) & (t.Trading_Value_1M_P50 >= 1e9)]
out = dict(asof=str(t.time.max())[:10], price=px, eps_ttm=eps_ttm, eps_norm_roe5y=eps_norm, bvps=bvps, roe5y=float(me.ROE5Y), pe_self=float(me.PE), pb_self=float(me.PB))
for lab, m in (('ICB4_2353', peer.icb == 2353), ('ICB3_235x', (peer.icb // 10) == 235)):
    p = peer[m]
    pe, pb = float(p.PE.median()), float(p.PB.median())
    out[lab] = dict(n=int(len(p)), tickers=sorted(p.ticker.tolist()), pe_med=pe, pb_med=pb, pe_q25=float(p.PE.quantile(.25)), pe_q75=float(p.PE.quantile(.75)),
                    v_pe_ttm=pe * eps_ttm, v_pe_norm=pe * eps_norm, v_pb=pb * bvps)
json.dump(out, open(os.path.join(HERE, 'vmkt_out.json'), 'w'), indent=1, ensure_ascii=False)
print(json.dumps(out, ensure_ascii=False, indent=1, default=lambda x: round(x, 3)))
