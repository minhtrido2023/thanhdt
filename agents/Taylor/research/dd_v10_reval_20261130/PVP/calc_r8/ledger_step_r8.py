"""r8: Them 1 rev vao so (ban chi duong dan o argv[1]) cho ma argv[2]; noi dung o <MA>/ledger_fields.json. Chay tu mike/."""
import copy, datetime as dt, hashlib, json, sys
sys.path.insert(0, 'bin')
import dd_ledger_append_confirmed as t
L, tk = sys.argv[1], sys.argv[2]
D = 'agents/Taylor/research/dd_v10_reval_20261130/' + tk
md = lambda p: hashlib.md5(open(p, 'rb').read()).hexdigest()
text = open(L, encoding='utf-8').read()
last = t.latest(json.loads(text)['entries'], tk)
F = json.load(open(D + '/ledger_fields_r8.json'))
assert int(last['rev']) == F['prev_rev'], last['rev']
e = copy.deepcopy(last)
for k in ('center_adj', 'center_adj_low', 'center_adj_high', 'center_adj_basis', 'center_adj_md5', 'center_adj_tier_a_up', 'center_alt', 'center_alt_kind', 'model_md5', 'null_reason', 'center_range'):
    e.pop(k, None)
o = json.load(open(D + '/post_lock_r7/post_lock_out.json'))['5bn']
pl = D + '/post_lock_r7/POST_LOCK.md'
q = lambda key: next(x for x in open(pl, encoding='utf-8').read().split('\n') if key in x)
v = json.load(open(D + '/skeptic/' + F['verdict']))
e.update(rev=F['prev_rev'] + 1, supersedes='%s@%s#%d' % (tk, last['dd_date'], F['prev_rev']), zone_low=round(o['p10']), center=round(o['center']), zone_high=round(o['p90']),
         center_range=None, null_reason='center_range: nguồn không cho khoảng tâm', center_alt=F['center_pre'], center_alt_kind='expected_weighted',
         price_ref=round(o['price']), price_date=o['price_date'], center_desc=F['center_desc'], verdict_label=F['verdict_label'], correction_reason=F['correction_reason'],
         skeptic_final='CONFIRMED' if False else F['skeptic_final'], skeptic_final_basis='skeptic_run', skeptic_verdict_path=D + '/skeptic/' + F['verdict'],
         skeptic_status=F['skeptic_status'], source_file=D + '/REPORT_r8.md', report_md5=md(D + '/REPORT_r8.md'), model_md5=md(D + '/' + F['model']),
         assumptions_file=D + '/' + F['lock'], assumptions_md5=md(D + '/' + F['lock']), notes=F['notes'], recorded_at=dt.datetime.now(t.ICT).isoformat(timespec='seconds'),
         evidence=[dict(file=pl, quote=q('| Tâm |'), fields=['center']), dict(file=pl, quote=q('| P10 / P50 / P90 |'), fields=['zone_low', 'zone_high']),
                   dict(file=pl, quote=q('Giá tham chiếu'), fields=['price_ref']),
                   dict(file=D + '/REPORT_r8.md', quote=next(x for x in open(D + '/REPORT_r8.md', encoding='utf-8').read().split('\n') if F['alt_quote_key'] in x), fields=['center_alt'])])
new, why = t.render(text, e)
assert new, why
open(L, 'w', encoding='utf-8').write(new)
print('OK', tk, e['rev'], e['zone_low'], e['center'], e['zone_high'], e['skeptic_final'], v['verdict'])
