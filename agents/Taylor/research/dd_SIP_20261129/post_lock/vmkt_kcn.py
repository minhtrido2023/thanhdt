"""V_mkt tập con KCN trong ICB4 8633 (display-only). Danh sách KCN chọn theo hoạt động chính (chủ đầu tư hạ tầng KCN), không theo giá."""
import json, pandas as pd
KCN = ['BCM','KBC','IDC','SZC','NTC','LHG','D2D','TIP','SZL','ITA','SNZ','TID','IJC','VRG','PHR','GVR','SZB','HPI','DTD']
t1 = pd.read_parquet('/home/trido/thanhdt/WorkingClaude/data/bq_cache/ticker_1m.parquet'); L = t1[t1.time == t1.time.max()]
P = L[L.ticker.isin(KCN)][['ticker','ICB_Code','PE','PB','Price']].copy()
o = json.load(open('post_lock/post_lock_out.json')); vm = o['v_mkt']
P = P[P.ICB_Code.round() == 8633]  # chỉ giữ cùng ICB4 8633 (bỏ cao su 1353, SNZ 2357)
ok = P[(P.PE > 0) & (P.PE < 100) & (P.PB > 0)]
pe, pb = ok.PE.median(), ok.PB.median()
res = dict(asof=str(t1.time.max())[:10], peers=P.to_dict('records'), n_used=len(ok), pe_med=float(pe), pb_med=float(pb),
           v_pe=vm['eps_ttm_parent'] * pe, v_pb_ex=vm['bvps_ex'] * pb, v_pb_cum_minus_div=vm['bvps_cum'] * pb - 4500)
json.dump(res, open('post_lock/vmkt_kcn_out.json', 'w'), ensure_ascii=False, indent=1, default=float)
print(P.sort_values('PE').to_string(index=False)); print({k: (round(v, 2) if isinstance(v, float) else v) for k, v in res.items() if k != 'peers'})
