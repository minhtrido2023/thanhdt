"""NNC DD r4 (cập nhật r3 khoá 08/11/2026) — mốc dữ liệu 30/09/2026 + văn bản tới 29/11/2026. MÙ GIÁ.
Chỉ gọi calc/base_r3/run_pre.run(...) (không mở/sửa tree/). Đơn vị: tỷ đồng; đầu ra đ/cp TRƯỚC chiết khấu thanh khoản.

Ghi chú môi trường: run_pre chạy child bằng `python -I` (bỏ user site-packages) nên không thấy numpy cài ở
~/.local. Ta CHỈ chèn 1 dòng sys.path.append(<user site>) vào đầu chuỗi CHILD lúc chạy (không sửa file gói);
control r3 được assert lại = 63.590,97151076781 để chứng minh tái lập.

Hạng mục (inputs/ITEMS_20261129.md):
 #1 KT = 0,10 (NQ ĐHĐCĐ 17/04/2026: KTPL 5% + thù lao HĐQT/BKS 2,5% + thưởng BĐH 2,5%) [A]; NPU = 0 vì LNST 9T/2026
    đã trích 8,004 + 8,004 trong kỳ (B V22) ⇒ chỉ trừ k × LN Q4/2026. Tồn TK 353 (mã 323) 16,776 đã là nợ phải trả
    (gồm cả quỹ thưởng BĐH — TK 3534 thuộc 353; VCSH 400 chỉ có 411/412/418/420, cộng khớp 655,732) ⇒ không trừ thêm.
 #2 G = capex duy trì vượt khấu hao (tỷ/năm 2027–2043) [B]: {5, 10, 15} w {0,25, 0,50, 0,25}; tách Tam Lập (CIP 83,51, NPV0).
 #6 CASH = −5,669128432 (QĐ 8284, 20/11/2026) [A].
 #7 DQ4 so với n_q4 = 60 [B, hai chiều]: LNST Q4 {55,0; 69,29; 88,0} ⇒ DQ4 {−5,0; +9,29; +28,0} w {0,25; 0,50; 0,25}.
 #3 #4 #5 #8 đóng (0). #9 Tam Lập base NPV=0 sổ sách; vượt dự toán/upside = độ nhạy C (CASH tương đương).
"""
import os, sys, json, hashlib, datetime
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, 'base_r3'))
import run_pre  # noqa: E402
from concurrent.futures import ThreadPoolExecutor
POOL = ThreadPoolExecutor(12)

USER_SITE = '/home/trido/.local/lib/python3.10/site-packages'
run_pre.CHILD = "import sys; sys.path.append(%r)\n" % USER_SITE + run_pre.CHILD

ASOF = '2026-11-29'
KT = 0.10
NPU = 0.0
CASH_TAX = -5.669128432
G_GRID = [(5.0, 0.25), (10.0, 0.50), (15.0, 0.25)]
Q4_GRID = [(55.0, 0.25), (69.290394920, 0.50), (88.0, 0.25)]  # LNST Q4/2026 tỷ


def wq(v, w, q):
    idx = sorted(range(len(v)), key=lambda i: v[i]); tot = sum(w); c = 0.0
    for i in idx:
        c += w[i]
        if c >= q * tot - 1e-12:
            return v[i]
    return v[idx[-1]]


def stats(v, w):
    tot = sum(w); m = sum(a * b for a, b in zip(v, w)) / tot
    return dict(mean=m, p10=wq(v, w, .1), p50=wq(v, w, .5), p90=wq(v, w, .9))


def mix(KT=KT, NPU=NPU, CASH=CASH_TAX, ggrid=G_GRID, qgrid=Q4_GRID, R_OVR=None, ASOF_R=ASOF, n_q4=60.0):
    V, W, cells, meta = [], [], [], None
    jobs = [(g, pg, q4, pq) for g, pg in ggrid for q4, pq in qgrid]
    res = list(POOL.map(lambda j: run_pre.run(KT=KT, G=j[0], DQ4=j[2] - n_q4, CASH=CASH, NPU=NPU, ASOF_R=ASOF_R, R_OVR=R_OVR), jobs))
    for (g, pg, q4, pq), o in zip(jobs, res):
            meta = meta or o
            V += o['v']; W += [x * pg * pq for x in o['w']]
            cells.append(dict(G=g, Q4=q4, p=pg * pq, mean=o['pre']['mean']))
    return dict(pre=stats(V, W), cells=cells, r=meta['r'], dep=meta['dep'], dep_src=meta['dep_src'])


def main():
    out = {}
    c = run_pre.run()
    assert abs(c['pre']['mean'] - 63590.97151076781) < 1e-6, c['pre']['mean']
    n_q4 = c['n_q4']; assert n_q4 == 60.0
    out['control_r3'] = dict(pre=c['pre'], r=c['r'], dep=c['dep'], dep_src=c['dep_src'], n_sh=c['n_sh'], n_q4=n_q4,
                             branch_pre=c['branch_pre'])
    print('CONTROL r3 pre.mean', c['pre']['mean'], 'r', c['r'], c['dep_src'])

    # --- cầu nối r3 -> r4 (cộng dồn từng bước)
    b = []
    b.append(('0. r3 khoá (control)', c['pre']['mean'], c['r']))
    s1 = run_pre.run(ASOF_R=ASOF); b.append(('1. r theo V1 as-of 29/11', s1['pre']['mean'], s1['r']))
    s2 = run_pre.run(KT=KT, NPU=NPU, ASOF_R=ASOF); b.append(('2. #1 trích quỹ k=10%, NPU=0 (chỉ k×LN Q4 ước 60)', s2['pre']['mean'], s2['r']))
    s3 = run_pre.run(KT=KT, NPU=NPU, CASH=CASH_TAX, ASOF_R=ASOF); b.append(('3. #6 QĐ 8284 CASH −5,669', s3['pre']['mean'], s3['r']))
    s4 = mix(qgrid=[(n_q4, 1.0)]); b.append(('4. #2 capex duy trì > KH, G {5/10/15} w{.25/.5/.25}', s4['pre']['mean'], s4['r']))
    base = mix(); b.append(('5. #7 LNST Q4/2026 {55/69,3/88} w{.25/.5/.25}', base['pre']['mean'], base['r']))
    out['bridge'] = [dict(step=s, mean=m, r=r, delta=(m - b[i - 1][1]) if i else 0.0) for i, (s, m, r) in enumerate(b)]
    for x in out['bridge']:
        print('%-60s %12.2f  Δ %+10.2f  r=%.4f' % (x['step'], x['mean'], x['delta'], x['r']))
    out['base'] = base
    out['base_branch_pre_center_cell'] = run_pre.run(KT=KT, G=10.0, DQ4=Q4_GRID[1][0] - n_q4, CASH=CASH_TAX, NPU=NPU, ASOF_R=ASOF)['branch_pre']
    r0 = base['r']; m0 = base['pre']['mean']
    print('BASE r4', base['pre'], 'r', r0, base['dep'], base['dep_src'])

    # --- độ nhạy r (qua R_OVR, toàn lưới)
    sens = {}
    for bp in (-100, -50, 50, 100):
        m = mix(R_OVR=round(r0 + bp / 1e4, 6))['pre']['mean']; sens['r%+dbp' % bp] = dict(r=r0 + bp / 1e4, mean=m, d=m - m0, pct=m / m0 - 1)
    for rr in (0.123, 0.134):
        m = mix(R_OVR=rr)['pre']; sens['R_OVR_%.3f' % rr] = dict(r=rr, mean=m['mean'], pre=m, d=m['mean'] - m0, pct=m['mean'] / m0 - 1)
    # --- độ nhạy giả định (bậc C / dải)
    def one(name, **kw):
        m = mix(**kw)['pre']['mean']; sens[name] = dict(mean=m, d=m - m0, pct=m / m0 - 1)
    one('KT_0.08_lich_su', KT=0.08)
    one('G_0', ggrid=[(0.0, 1.0)]); one('G_20', ggrid=[(20.0, 1.0)])
    one('Q4_45_xau', qgrid=[(45.0, 1.0)]); one('Q4_100_tot', qgrid=[(100.0, 1.0)])
    one('TamLap_vuot_15pct_-106.5', CASH=CASH_TAX - 106.5); one('TamLap_vuot_30pct_-213', CASH=CASH_TAX - 213.0)
    one('TamLap_upside_+106.5_C', CASH=CASH_TAX + 106.5)
    out['sens'] = sens
    for k, x in sens.items():
        print('%-28s %12.2f  Δ %+10.2f  %+.2f%%' % (k, x['mean'], x['d'], 100 * x['pct']))
    out['inputs'] = dict(KT=KT, NPU=NPU, CASH=CASH_TAX, G_GRID=G_GRID, Q4_GRID=Q4_GRID, ASOF_R=ASOF, n_q4=n_q4)
    out['run_at_ict'] = (datetime.datetime.utcnow() + datetime.timedelta(hours=7)).strftime('%Y-%m-%d %H:%M ICT')
    json.dump(out, open(os.path.join(HERE, 'model_r4_out.json'), 'w'), ensure_ascii=False, indent=1, default=float)


if __name__ == '__main__':
    main()
