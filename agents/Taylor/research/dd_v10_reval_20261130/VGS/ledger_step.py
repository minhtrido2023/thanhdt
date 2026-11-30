import json, hashlib, sys, shutil, datetime as dt, copy
sys.path.insert(0, 'bin')
import dd_ledger_append_confirmed as t, dd_price_zones_selfcheck as sc
D = 'agents/Taylor/research/dd_v10_reval_20261130/VGS'
L = sys.argv[1]
md = lambda p: hashlib.md5(open(p, 'rb').read()).hexdigest()
text = open(L, encoding='utf-8').read()
last = t.latest(json.loads(text)['entries'], 'VGS')
assert int(last['rev']) == 5, last['rev']
e = copy.deepcopy(last)
pl = D + '/post_lock/POST_LOCK_r4.md'
def q(f, key):
    return next(l for l in open(f, encoding='utf-8').read().split('\n') if key in l)
e.update(rev=6, supersedes='VGS@2026-11-10#5', zone_low=20341, center=28068, zone_high=36588, center_alt=28345,
  price_ref=18700, price_date='2026-11-30',
  center_desc='kỳ vọng trọng số lưới 18 kết cục r4 (V10: doanh thu lõi 6.700/8.274/8.555 tỷ theo dòng, giá vốn co giãn, GPM 2,5/3,6/4,3%; các khối khác như r3c), r 13,5%, sau CK 0,97% @1 tỷ',
  verdict_label='DƯỚI vùng: giá 18.700 (DNSE 30/11) thấp hơn P10 sau CK 20.341 8,1%; giá/tâm 0,666 (< 0,85×tâm 23.858). Rủi ro số 1: biên gộp cơ sở 3,6% (qua chu kỳ) so với 9T 4,07%; phải thu 481,2 tỷ tập trung 2 khách hàng chưa giới hạn; moat NONE',
  correction_reason='V10 (user duyệt 30/11): doanh thu lõi cũ 7.000/7.700/8.000 kế thừa từ 10/11, thấp hơn run-rate ⇒ dựng lại theo 3 dòng BCTC (6.700/8.274/8.555); biên và mọi khối khác giữ nguyên. Tâm sau CK 27.206 → 28.068 (+3,2%)',
  skeptic_final='FIXED_UNVERIFIED', skeptic_final_basis='skeptic_run', skeptic_verdict_path=D + '/skeptic/r1.json',
  skeptic_status='r4 V10: skeptic r1 DD_GENERAL = CONFIRMED medium · model_integrity CONFIRMED · gap MEDIUM (bước 1/2 ghi sổ; nhãn CONFIRMED ghi bằng dd_ledger_append_confirmed)',
  source_file=D + '/REPORT.md', report_md5=md(D + '/REPORT.md'), model_md5=md(D + '/calc/model_r4.py'),
  assumptions_file=D + '/calc/LOCK_r4_md5.txt', assumptions_md5=md(D + '/calc/LOCK_r4_md5.txt'),
  notes='Ke 12,3%/13,4% trước CK 30.196/28.486. Độ nhạy trước CK: GPM cơ sở 3,86/4,07/4,60% +1.025/+1.838/+3.936; DT ±10% ±1.555; SG&A 1,65% −1.134; phải thu tổn thất 10% −783; đất 100 tỷ −1.625; CK holding 20/30% −2.825/−4.238. Skeptic nêu thêm: thuê đất tới 2051 (≈−2,3% tâm), chất lượng doanh thu gắn phải thu (≈−3,5% nếu ~400 tỷ không lặp lại). V8: ngoại lệ 5% NAV đã duyệt riêng. Chưa gửi email.',
  recorded_at=dt.datetime.now(t.ICT).isoformat(timespec='seconds'),
  evidence=[
   dict(file=pl, quote=q(pl, '| Tâm | 28.345'), fields=['center']),
   dict(file=pl, quote=q(pl, '| P10 / P50 / P90 |'), fields=['zone_low', 'zone_high']),
   dict(file=pl, quote=q(pl, 'Giá DNSE'), fields=['price_ref']),
   dict(file=D + '/REPORT.md', quote=q(D + '/REPORT.md', 'Tâm kỳ vọng trọng số'), fields=['center_alt'])])
new, why = t.render(text, e)
assert new, why
open(L, 'w', encoding='utf-8').write(new)
