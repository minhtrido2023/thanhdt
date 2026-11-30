"""Viet post_lock/POST_LOCK.md tu post_lock_out.json (co 5bn). Dung: postlock_md.py <MA> <tam_truoc_CK> <p10> <p50> <p90>"""
import json, os, sys
t = sys.argv[1]; pre, p10, p50, p90 = map(float, sys.argv[2:6])
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', t)
o = json.load(open(os.path.join(D, 'post_lock/post_lock_out.json')))['5bn']
vn = lambda x: f'{x:,.0f}'.replace(',', '.')
pc = lambda x: f'{x:.2%}'.replace('.', ',')
lab = {'TRONG': 'TRONG', 'DUOI': 'DƯỚI', 'TREN': 'TRÊN'}[o['label']]
s = f"""# {t}: bước sau khoá (01/12/2026)
Công thức chiết khấu thanh khoản: `../../common/liq.py` (BQ tav2_bq.ticker tới 30/11, `../../MVC/post_lock/px.csv`).

| Chỉ tiêu | Trước CK | Sau CK 5 tỷ (ADV250 {o['adv250']/1e9:.2f} tỷ, −{pc(o['disc'])}) |
|---|---|---|
| Tâm | {vn(pre)} | **{vn(o['center'])}** |
| P10 / P50 / P90 | {vn(p10)} / {vn(p50)} / {vn(p90)} | **{vn(o['p10'])} / {vn(o['p50'])} / {vn(o['p90'])}** |

- Giá tham chiếu **{vn(o['price'])}** (đóng cửa {o['price_date']}, BQ): **{lab} vùng**; giá/tâm {o['px_over_center']:.3f}; luật 0,85×tâm = {vn(o['thr'])} {'ĐẠT' if o['rule4'] else 'KHÔNG đạt'}; {pc(o['pct_below'])} trọng số kết cục dưới giá.
"""
open(os.path.join(D, 'post_lock/POST_LOCK.md'), 'w').write(s); print(s)
