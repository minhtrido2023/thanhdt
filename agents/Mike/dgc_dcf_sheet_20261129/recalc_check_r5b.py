#!/usr/bin/env python3
"""Tinh lai DGC_DCF_20261129_r5b.xlsx bang thu vien `formulas` (khong co LibreOffice tren may), doi chieu voi model_r5b_out.json,
thu +10% san luong P4 co so 2027 va thue dai han 20%.
Chay: PYTHONPATH=/tmp/xlcalc_dgc wc_venv/bin/python recalc_check_r5b.py (cai: pip install --target /tmp/xlcalc_dgc formulas)."""
import json, os, shutil, sys, tempfile
import formulas
from openpyxl import load_workbook

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, 'DGC_DCF_20261129_r5b.xlsx')
MOD = json.load(open('/home/trido/thanhdt/WorkingClaude/mike/agents/Taylor/research/dd_DGC_20261129/rev_r5b/model_r5b_out.json'))


def calc(edit=None):
    tmp = tempfile.mkdtemp(); path = os.path.join(tmp, 'x.xlsx')
    if edit:
        wb = load_workbook(SRC); edit(wb); wb.save(path)
    else:
        shutil.copy(SRC, path)
    sol = formulas.ExcelModel().loads(path).finish().calculate()
    shutil.rmtree(tmp)
    vals = {}
    for k, v in sol.items():
        if '!' not in k or ':' in k.split('!')[-1]:
            continue
        sheet, cell = k.rsplit('!', 1)
        vals[(sheet.split(']')[-1].strip("'").upper(), cell)] = v.value[0, 0]
    return lambda sheet, cell: vals[(sheet.upper(), cell)], vals


def snap(get):
    out = {k: float(get('TomTat', f'C{r}')) for k, r in (('center', 5), ('p10', 6), ('p50', 7), ('p90', 8))}
    out['center_pre'] = float(get('TomTat', 'B5')); out['ck'] = float(get('TomTat', 'B10'))
    return out


def cogs(get):
    return {k: round(float(get('GiaVon_EBIT', f'{c}{r}')), 2) for k, c, r in (
        ('rev_p4_2027', 'D', 9), ('cogs_p4_2027', 'D', 13), ('rev_core_2027', 'D', 12), ('cogs_core_2027', 'D', 16), ('gp_2027', 'D', 17), ('sga_2027', 'D', 19), ('ebit_2027', 'D', 20), ('cogs_core_2028', 'E', 16))}


get, vals = calc()
errs = sorted(f'{k}={v}' for k, v in vals.items() if str(v).startswith('#'))
base = snap(get)
diff = {k: round(base[k] - MOD['headline'][k], 4) for k in ('center', 'center_pre', 'p10', 'p50', 'p90')}
grid = max(abs(float(get('Luoi810', f'K{i + 2}')) - v) for i, v in enumerate(MOD['outcomes_vals']))
wts = max(abs(float(get('Luoi810', f'L{i + 2}')) - v) for i, v in enumerate(MOD['outcomes_wts']))
recon = {r: [round(float(get('DoiChieu', f'{c}{r}')), 3) for c in cs] for r, cs in ((9, 'BCDEFG'), (11, 'CEFG'))}


def p4_up(wb):
    wb['DoanhThu']['D4'] = 52.0 * 1.1


def tax20(wb):
    ws = wb['ThamSo']
    row = next(c.row for c in ws['A'] if str(c.value).startswith('Thuế dài hạn'))
    ws.cell(row, 2).value = 0.20


g1, v1 = calc(p4_up)
g2, v2 = calc(tax20)
res = dict(engine=f'formulas {formulas.__version__}', n_cells=len(vals), error_cells=errs[:10], n_errors=len(errs), base=base, diff_vs_model=diff, grid_max_abs_diff=grid,
           weights_max_abs_diff=wts, recon_rev_gm=recon, price_weight_below=float(get('TomTat', 'B13')), label=str(get('TomTat', 'B16')),
           p4_plus10=dict(before=cogs(get), after=cogs(g1), center_before=base['center'], center_after=snap(g1)['center']),
           tax20=dict(**snap(g2), model_center=MOD['tax20']['c_ns_fixed']['center']))
json.dump(res, open(os.path.join(HERE, 'recalc_check_r5b.json'), 'w'), indent=1, ensure_ascii=False, default=float)
print(json.dumps(res, ensure_ascii=False, default=float))
ok = not errs and max(abs(v) for v in diff.values()) <= 1 and grid <= 1
sys.exit(0 if ok else 1)
