"""NNC r4b (29/11/2026) — áp đính chính skeptic r1 (skeptic/r1.json, model_integrity REFUTED) lên r4 khoá (LOCK_r4_md5.txt). Mù giá trong phần định giá.
Sửa 1 (#2, bậc B): G cũ {5/10/15} so capex dòng 21 (gồm tài sản dài hạn khác) với CHỈ khấu hao TSCĐ, trong khi phân bổ chi phí trả trước DH
  (2025: 11.106.609.078, A p.51; Q3/2026 ~3,48 tỷ/quý, B p.30) đã nằm trong giá vốn/NOPAT ⇒ đếm hai lần.
  Dựng lại: 9T/2026 capex ngoài Tam Lập/NHC 23,05 vs KH 15,34 + phân bổ trả trước ~10,4 (3 × 3,48, ước lượng) ⇒ vượt ≈ −2,7 (≈0);
  2024: 22,88 vs KH 10,12 + phân bổ trả trước (chưa trích số 2024) ⇒ vượt ≤ +12,8 trần, ≈ +2,8 nếu phân bổ ~10 (ước lượng).
  ⇒ G {0 / 2 / 5} tỷ/năm, w {0,25 / 0,50 / 0,25} (bậc B, dải hai chiều).
Sửa 2 (bậc A): phần còn lại hợp đồng mua 2 dây chuyền của NHC theo NQ ĐHĐCĐ 17/04/2026 (≤ 52,0 tỷ; đã ghi nhận 24,50 vào XDCB) ≈ 27,5 tỷ.
  Mũi Tàu bị chặn công suất theo giấy phép ⇒ dây chuyền là THAY THẾ/duy trì, không tăng sản lượng ⇒ không NPV0 ⇒ trừ một lần CASH −27,5 (trần; chi thực có thể thấp hơn).
Sửa 3 (ghi rõ, KHÔNG vào base): k trên lãi tiền gửi — mô hình giữ tiền ròng theo sổ và KHÔNG ghi giá trị lãi tương lai, nên trừ k×lãi là lệch một chiều;
  chỉ độ nhạy C: lãi sau thuế ≈ 322,44 × 5% (ước lượng) × 0,8 = 12,9 tỷ/năm × k 10% × niên kim 2027–2043 ⇒ CASH ≈ −8,45 tỷ.
Không đổi: KT 0,10, NPU 0, QĐ 8284 −5,669, Q4 {55/69,29/88}, r V1 13,5%.
"""
import os, sys, json, math, datetime
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); DD = os.path.dirname(HERE)
sys.path.insert(0, HERE); import model_r4 as M  # noqa: E402
G_NEW = [(0.0, 0.25), (2.0, 0.50), (5.0, 0.25)]
NHC_REST = -27.5
CASH_NEW = M.CASH_TAX + NHC_REST
q = 1.135; ANN = sum(1 / q ** (y - 2026) for y in range(2027, 2044))
CASH_KINT = -(322.44 * 0.05 * 0.8 * 0.10) * ANN
LIQ = json.load(open(os.path.join(DD, 'post_lock', 'liq_post_out.json'))); D5 = LIQ['adv250_5bn']['disc']; PX = LIQ['price']


def mixv(KT=M.KT, CASH=CASH_NEW, ggrid=G_NEW, qgrid=M.Q4_GRID, R_OVR=None):
    V, W = [], []
    jobs = [(g, pg, q4, pq) for g, pg in ggrid for q4, pq in qgrid]
    res = list(M.POOL.map(lambda j: M.run_pre.run(KT=KT, G=j[0], DQ4=j[2] - 60.0, CASH=CASH, NPU=M.NPU, ASOF_R=M.ASOF, R_OVR=R_OVR), jobs))
    for (g, pg, q4, pq), o in zip(jobs, res):
        V += o['v']; W += [x * pg * pq for x in o['w']]
    return np.array(V), np.array(W), res[0]['r']


def st(V, W, f=1.0):
    i = np.argsort(V); v, w = V[i] * f, W[i]; cw = np.cumsum(w) / w.sum()
    p = lambda qq: float(v[np.searchsorted(cw, qq - 1e-12)])  # noqa: E731
    return dict(mean=float((V * W).sum() / W.sum() * f), p10=p(.1), p50=p(.5), p90=p(.9))


def main():
    r4 = json.load(open(os.path.join(HERE, 'model_r4_out.json')))
    m4 = r4['base']['pre']['mean']
    out = dict(r4_center_pre=m4, fixes=dict(G=G_NEW, NHC_REST=NHC_REST, CASH=CASH_NEW, KINT_sens=CASH_KINT))
    b = [('r4 khoá', m4)]
    V, W, _ = mixv(CASH=M.CASH_TAX); b.append(('Sửa 1: G {0/2/5}', st(V, W)['mean']))
    V, W, r = mixv(); base = st(V, W); b.append(('Sửa 2: NHC còn lại −27,5', base['mean']))
    out['bridge'] = [dict(step=s, mean=m, delta=m - b[i - 1][1] if i else 0.0) for i, (s, m) in enumerate(b)]
    out['base_pre'] = base; out['r'] = r
    post = st(V, W, 1 - D5); post['pct_below_price'] = float(W[V * (1 - D5) < PX].sum() / W.sum())
    out['post_ck_5bn_adv250'] = dict(disc=D5, **post, price=PX, px_vs_center=PX / post['mean'], rule4=bool(PX <= 0.85 * post['mean']),
                                     label='TRONG' if post['p10'] <= PX <= post['p90'] else ('DƯỚI' if PX < post['p10'] else 'TRÊN'))
    out['shift_vs_r4_pct'] = base['mean'] / m4 - 1
    sens = {}
    for bp in (-100, -50, 50, 100):
        m = st(*mixv(R_OVR=round(r + bp / 1e4, 6))[:2])['mean']; sens['r%+dbp' % bp] = dict(mean=m, d=m - base['mean'], pct=m / base['mean'] - 1)
    for rr in (0.123, 0.134):
        m = st(*mixv(R_OVR=rr)[:2])['mean']; sens['Ke_%.3f' % rr] = dict(mean=m, d=m - base['mean'], pct=m / base['mean'] - 1)
    def one(name, **kw):
        m = st(*mixv(**kw)[:2])['mean']; sens[name] = dict(mean=m, d=m - base['mean'], pct=m / base['mean'] - 1)
    one('G_0', ggrid=[(0.0, 1.0)]); one('G_10_r4cu', ggrid=[(10.0, 1.0)])
    one('NHC_0', CASH=M.CASH_TAX); one('k_lai_tien_gui_C', CASH=CASH_NEW + CASH_KINT)
    one('KT_0.08_lich_su', KT=0.08)
    one('TamLap_vuot_15pct_C', CASH=CASH_NEW - 106.5); one('TamLap_vuot_30pct_C', CASH=CASH_NEW - 213.0); one('TamLap_upside_C', CASH=CASH_NEW + 106.5)
    out['sens'] = sens
    out['run_at_ict'] = (datetime.datetime.utcnow() + datetime.timedelta(hours=7)).strftime('%Y-%m-%d %H:%M ICT')
    json.dump(out, open(os.path.join(HERE, 'model_r4b_out.json'), 'w'), ensure_ascii=False, indent=1, default=float)
    print(json.dumps({k: v for k, v in out.items()}, ensure_ascii=False, indent=1, default=lambda x: round(x, 4)))


if __name__ == '__main__':
    main()
