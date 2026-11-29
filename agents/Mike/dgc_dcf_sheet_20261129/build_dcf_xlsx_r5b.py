#!/usr/bin/env python3
"""Bang tinh DCF DGC (cong thuc song) tai lap rev_r5b/model_r5b.py cua DD 29/11.
Chay: /home/trido/thanhdt/wc_venv/bin/python build_dcf_xlsx_r5b.py  -> DGC_DCF_20261129_r5b.xlsx
Kiem tinh lai: recalc_check_r5b.py (thu vien `formulas`)."""
import itertools, json, os
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

DD = '/home/trido/thanhdt/WorkingClaude/mike/agents/Taylor/research/dd_DGC_20261129'
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'DGC_DCF_20261129_r5b.xlsx')
MOD = json.load(open(f'{DD}/rev_r5b/model_r5b_out.json'))
A = json.load(open(f'{DD}/rev_r5/assumptions_r5.json'))
LIQ = json.load(open(f'{DD}/post_lock/liq_post_out.json'))
QA, QS, Q2L, SPOT, NS, AC = (A[k] for k in ('quarters_2026', 'q1_q3_split_UL', 'q2_2026_by_line', 'p4_spot_cny_quarterly', 'nghi_son', 'actual_2025_by_line'))

B, H, T = Font(bold=True), Font(bold=True, color='FFFFFF'), Font(bold=True, size=14)
BLUE = Font(color='0000FF')
HF, IF, OF = PatternFill('solid', fgColor='1F4E78'), PatternFill('solid', fgColor='FFF2CC'), PatternFill('solid', fgColor='E2EFDA')
N0, N1, PCT, PCT2 = '#,##0', '#,##0.0', '0.0%', '0.00%'
wb = Workbook()


def head(ws, row, vals):
    for i, v in enumerate(vals, 1):
        c = ws.cell(row, i, v); c.font = H; c.fill = HF; c.alignment = Alignment(wrap_text=True, vertical='center')


def widths(ws, *w):
    for i, x in enumerate(w, 1):
        ws.column_dimensions[get_column_letter(i)].width = x


def title(ws, text):
    ws['A1'] = text; ws['A1'].font = T


def put(ws, row, col, val, fmt=None):
    """Hang so (khong phai cong thuc, khong phai chu) = o nhap: chu xanh, nen vang."""
    c = ws.cell(row, col, val)
    if fmt:
        c.number_format = fmt
        if isinstance(val, (int, float)):
            c.font = BLUE; c.fill = IF
    return c


# ================= ThamSo =================
wr = wb.active; wr.title = 'TomTat'
p = wb.create_sheet('ThamSo'); P = {}
widths(p, 56, 16, 12, 10, 100)
title(p, 'THAM SỐ ĐẦU VÀO — ô vàng/chữ xanh sửa được, mọi tab tính lại theo')
p['A2'] = 'Bậc: A = văn bản gốc doanh nghiệp · B = dữ liệu thị trường/nguồn thứ cấp · UL = ước lượng, giả định của nhóm nghiên cứu · QT = tham số cố định của quy trình'
r = 3


def group(t):
    global r
    r += 1; p.cell(r, 1, t).font = Font(bold=True, size=12, color='1F4E78'); r += 1
    head(p, r, ['Tham số', 'Giá trị', 'Đơn vị', 'Bậc', 'Nguồn / lý do']); r += 1


def par(key, label, val, unit, grade, src, fmt=N1):
    global r
    p.cell(r, 1, label); put(p, r, 2, val, fmt); p.cell(r, 3, unit); p.cell(r, 4, grade); p.cell(r, 5, src)
    P[key] = f'ThamSo!$B${r}'; r += 1


group('1. Số liệu BCTC hợp nhất (mốc 30/09/2026)')
BC = 'BCTC hợp nhất Q3/2026'
for key, label, val, src in (
        ('cash', 'Tiền + tiền gửi có kỳ hạn', 9761.2, BC), ('debt', 'Vay', 1391.0, BC), ('prov', 'Dự phòng môi trường đã ghi sổ', 200.0, BC),
        ('fund', 'Số dư quỹ khen thưởng phúc lợi', 592.8, BC), ('eqt', 'Tổng vốn chủ sở hữu', 13474.6, BC), ('eqn', 'Lợi ích cổ đông không kiểm soát', 400.7, BC),
        ('np9', 'LNST hợp nhất 9T/2026', 1369.39, BC), ('npn', 'LNST phần cổ đông không kiểm soát 9T', 102.29, BC), ('lntt', 'LNTT 9T/2026', 1577.30, BC),
        ('taxamt', 'Thuế TNDN 9T (hiện hành + hoãn lại)', 207.91, BC), ('gp9', 'Lợi nhuận gộp 9T', QA['gp_9t'], BC), ('sell', 'Chi phí bán hàng 9T', 242.77, BC),
        ('ga', 'Chi phí quản lý 9T', 154.66, BC), ('rev9', 'Doanh thu thuần 9T', QA['rev_9t'], BC)):
    par(key, label, val, 'tỷ đồng', 'A', src, '#,##0.00')
for q in ('Q1', 'Q2', 'Q3'):
    par(f'rev_{q}', f'Doanh thu thuần {q}/2026', QA['rev'][q], 'tỷ đồng', 'A', 'BCTC quý', '#,##0.00')
    par(f'gp_{q}', f'Lợi nhuận gộp {q}/2026', QA['gp'][q], 'tỷ đồng', 'A', 'BCTC quý', '#,##0.00')
    par(f'pv_{q}', f'Dự phòng môi trường trong giá vốn {q}/2026', QA['prov_in_cogs'][q], 'tỷ đồng', 'A', 'BCTC quý', N1)
par('sh', 'Số cổ phiếu', 379779286, 'cp', 'A', 'Thuyết minh vốn BCTC Q3/2026', N0)

group('2. Chi phí vốn, tăng trưởng, thuế')
par('r_anchor', 'r neo (suất chiết khấu)', 0.135, '%/năm', 'QT', 'Neo ngày 03/11/2026', PCT2)
par('dep_anchor', 'Lãi huy động 12T hiệu dụng tại ngày neo', 0.074, '%/năm', 'B', 'max(Big-4 12T, CCTG 12T)', PCT2)
par('dep_now', 'Lãi huy động 12T hiệu dụng tại 29/11', 0.074, '%/năm', 'B', 'max(Big-4 12T, CCTG 12T)', PCT2)
par('beta', 'Hệ số truyền lãi huy động vào r', 1.0, 'lần', 'QT', 'r = r neo + β × (lãi hiện tại − lãi neo)', '0.00')
par('r0', 'r dùng cho tâm', f"={P['r_anchor']}+{P['beta']}*({P['dep_now']}-{P['dep_anchor']})", '%/năm', 'công thức', '', PCT2)
par('dr', 'Biên độ trục r trong lưới (±)', 0.005, '%/năm', 'UL', 'Trọng số 25% / 50% / 25%', PCT2)
par('g', 'Tăng trưởng dài hạn danh nghĩa (g)', 0.03, '%/năm', 'UL', 'Lợi nhuận trên vốn mới = r ⇒ tỷ lệ giữ lại sau tái đầu tư = 1 − g/r', PCT)
par('t_near', 'Thuế hiệu dụng 2026–2028 (lõi)', f"={P['taxamt']}/{P['lntt']}", '%', 'A', 'Đo từ 9T/2026', PCT2)
par('t_term', 'Thuế dài hạn (giá trị kết thúc lõi và toàn bộ Nghi Sơn)', 0.15, '%', 'UL', 'Nhập 20% để thử trường hợp hết ưu đãi', PCT)

group('3. Sản lượng, giá, doanh thu theo dòng')
par('fx', 'Tỷ giá', A['fx_vnd_usd']['v'], 'đ/USD', 'B', 'Hàm ý từ báo cáo CTCK 10/08/2026', N0)
par('p4_q2', 'Giá P4 thực hiện Q2/2026', Q2L['p4_usd'], 'USD/tấn', 'B', 'Báo cáo CTCK 10/08/2026', N0)
for q, k in (('2026Q1', 's1'), ('2026Q2', 's2'), ('2026Q3', 's3'), ('2026Q4_to_1127', 's4')):
    par(k, f'Giá P4 Trung Quốc giao ngay, trung bình {q}', SPOT[q], 'CNY/tấn', 'B', 'SunSirs (Q4 đến 27/11)', N0)
for k, s in (('p4px1', 's1'), ('p4px3', 's3'), ('p4now', 's4')):
    par(k, {'p4px1': 'Giá P4 DGC ước Q1', 'p4px3': 'Giá P4 DGC ước Q3', 'p4now': 'Giá P4 DGC ước hiện tại'}[k],
        f"={P['p4_q2']}*{P[s]}/{P['s2']}", 'USD/tấn', 'UL', 'Giá Q2 × (giao ngay kỳ / giao ngay Q2)', N0)
par('q2_p4', 'Doanh thu P4 Q2/2026', Q2L['p4_bn'], 'tỷ đồng', 'B', 'Báo cáo CTCK', N0)
par('q2_tpa', 'Doanh thu axit nhiệt (TPA) Q2/2026', Q2L['tpa_bn'], 'tỷ đồng', 'B', 'Báo cáo CTCK', N0)
for q in ('Q1', 'Q3'):
    par(f'p4kt_{q}', f'Sản lượng P4 {q}/2026', QS[q]['p4_kt'], 'nghìn tấn', 'UL', 'Không công bố theo mảng', N1)
    par(f'tpakt_{q}', f'Sản lượng TPA {q}/2026', QS[q]['tpa_kt'], 'nghìn tấn', 'UL', 'Không công bố theo mảng', N1)
    par(f'tpausd_{q}', f'Giá TPA {q}/2026', QS[q]['tpa_usd'], 'USD/tấn', 'UL', '', N0)
par('q4_p4kt', 'Sản lượng P4 Q4/2026E', 13.0, 'nghìn tấn', 'UL', '', N1)
par('q4_tpakt', 'Sản lượng TPA Q4/2026E', 17.2, 'nghìn tấn', 'UL', '', N1)
par('q4_tpausd', 'Giá TPA Q4/2026E', 1140, 'USD/tấn', 'UL', '', N0)
par('plan26', 'Kế hoạch doanh thu 2026', 10100, 'tỷ đồng', 'A', 'Tờ trình ĐHĐCĐ 2026', N0)

group('4. Biên gộp và chi phí bán hàng + quản lý (giá vốn = doanh thu × (1 − biên))')
par('go', 'Biên gộp dòng “khác” (phân bón, hoá chất khác)', A['gm']['other_line_gm']['v'], '%', 'UL', 'Thử 0% / 20%', PCT)
for k, lab, val in (('sp_xau', 'Xấu', -0.020), ('sp_coso', 'Cơ sở', 0.0), ('sp_tot', 'Tốt', 0.015)):
    par(k, f'Chênh biên gộp so cơ sở — kịch bản {lab} (mọi dòng)', val, 'điểm %', 'UL', '2028 dùng cùng biên 2027', PCT)
SGA_ROW = r
par('sga_r', 'Chi phí bán hàng + quản lý / doanh thu', f"=({P['sell']}+{P['ga']})/{P['rev9']}", '%', 'A', 'Tỷ lệ thực đo 9T/2026', PCT2)

group('5. Nghi Sơn (nhà máy mới, công ty con sở hữu 100%)')
par('ns_rev', 'Doanh thu ở 100% công suất', NS['rev_full_100pct']['v'], 'tỷ đồng', 'UL', '151 nghìn tấn/năm × giá ước', N0)
par('u27', 'Tỷ lệ tải 2027', NS['util']['2027'], '%', 'UL', '', PCT)
par('u28', 'Tỷ lệ tải 2028', NS['util']['2028'], '%', 'UL', '', PCT)
par('uss', 'Tỷ lệ tải ổn định', NS['util']['steady'], '%', 'UL', '', PCT)
par('ns_c', 'Biên đóng góp (1 − chi phí biến đổi / doanh thu)', MOD['ns_c'], '%', 'UL',
    'Chọn để giá trị hiện tại = vốn đã ghi sổ (NPV = 0) ở bộ tham số gốc; KHÔNG tự hiệu chỉnh lại khi sửa tham số khác', PCT2)
par('ns_fix', 'Định phí tiền mặt/năm', NS['fixed_cash_cost']['v'], 'tỷ đồng', 'UL', '', N0)
par('ns_da', 'Khấu hao/năm', NS['da']['v'], 'tỷ đồng', 'UL', '', N0)
par('ns_sga', 'Chi phí bán hàng + quản lý / doanh thu', NS['sga_ratio']['v'], '%', 'UL', '', PCT)
par('ns_wc', 'Vốn lưu động / doanh thu', NS['wc_ratio']['v'], '%', 'UL', '', PCT)
par('ns_capex', 'Vốn đầu tư còn phải chi', NS['capex_left'], 'tỷ đồng', 'A', 'Tổng vốn 2.400 − xây dựng dở dang 1.408,8', N1)
par('ns_cip', 'Xây dựng dở dang đã ghi sổ (30/09)', NS['cip_0930']['v'], 'tỷ đồng', 'A', 'Chỉ để đối chiếu, không cộng vào giá trị', N1)
par('ns_own', 'Tỷ lệ sở hữu của công ty mẹ', 1.0, '%', 'A', 'Công ty TNHH một thành viên', PCT)

group('6. Trọng số kịch bản và các trục bất định')
for k, nm, w in (('xau', 'Xấu', 0.25), ('coso', 'Cơ sở', 0.5), ('tot', 'Tốt', 0.25)):
    par(f'w_{k}', f'Trọng số kịch bản — {nm}', w, '%', 'UL', '', PCT)
par('w_ore', 'Xác suất mở lại khai trường (từ 2028)', 0.5, '%', 'UL', '', PCT)
par('up28', 'Mở lại: lợi nhuận gộp tăng thêm 2028', 500.0, 'tỷ đồng', 'UL', 'Nửa năm', N0)
par('upterm', 'Mở lại: phần tăng thêm trong giá trị kết thúc', 0.0, 'tỷ đồng', 'UL', 'Không cộng lợi thế mỏ vĩnh viễn', N0)
par('provq', 'Dự phòng môi trường mỗi quý nếu lặp lại', 100.0, 'tỷ đồng', 'A', 'Mức trích Q2, Q3/2026', N0)
par('shield', 'Lá chắn thuế của dự phòng', 0.0, '%', 'UL', '', PCT)
for k, nm in (('wp0', 'không lặp'), ('wp4', 'lặp thêm 4 quý'), ('wpv', 'lặp vĩnh viễn')):
    par(k, f'Trọng số dự phòng {nm}', 1 / 3, '%', 'UL', '', PCT)
par('nsadj', 'Biên độ ± điều chỉnh giá trị liên quan Nghi Sơn', 500.0, 'tỷ đồng', 'UL', 'Chênh tổng vốn đầu tư 2.900 so 2.400 tỷ', N0)
for k, nm, w in (('wnl', '−biên độ', 0.25), ('wnm', 'bằng 0', 0.5), ('wnh', '+biên độ', 0.25)):
    par(k, f'Trọng số điều chỉnh {nm}', w, '%', 'UL', '', PCT)
for i, m in enumerate((0.8, 0.9, 1.0, 1.1, 1.2), 1):
    par(f'm{i}', f'Hệ số nhân EBIT lõi — điểm {i} (trọng số 20%)', m, 'lần', 'UL', '', '0.00')

group('7. Quỹ khen thưởng phúc lợi trích từ lợi nhuận tương lai')
par('ktpl_amt', 'Trích quỹ (hợp nhất, phân bổ cho công ty mẹ)', 181.585141762, 'tỷ đồng', 'A', 'Thuyết minh vốn BCTC', '#,##0.000')
par('ktpl_np', 'LNST công ty mẹ 2025', 2990.397053977, 'tỷ đồng', 'A', 'Thuyết minh vốn BCTC', '#,##0.000')
par('k', 'Tỷ lệ trích', f"={P['ktpl_amt']}/{P['ktpl_np']}", '%', 'A', '', PCT2)

group('8. Công tắc ngoài kịch bản cơ sở (mặc định 0)')
par('legal', 'Chiết giảm tiền ròng do rủi ro pháp lý', 0.0, '%', 'UL', 'Pháp lý chỉ là cảnh báo, không vào giá trị cơ sở', PCT)
par('d3', 'Vốn đầu tư tuân thủ môi trường chi một lần', 0.0, 'tỷ đồng', 'UL', 'Chưa công bố', N0)

group('9. Chiết khấu thanh khoản và giá tham chiếu (chỉ để so, sau khi đã khoá giả định)')
par('sigma', 'Độ lệch chuẩn lợi suất ngày (250 phiên)', LIQ['sigma250'], '%', 'B', 'Đến 27/11/2026', PCT2)
par('adv', 'Giá trị giao dịch bình quân ngày (250 phiên)', LIQ['adv250'] / 1e9, 'tỷ đồng', 'B', '', N1)
par('order', 'Quy mô lệnh giả định', 5.0, 'tỷ đồng', 'UL', 'Chiết khấu = σ × √(lệnh / thanh khoản)', N1)
par('px', 'Giá đóng cửa 27/11/2026', 30000, 'đ/cp', 'B', 'DNSE', N0)

group('10. Giá trị trung gian (công thức)')
par('netcash', 'Tiền ròng', f"={P['cash']}-{P['debt']}", 'tỷ đồng', 'công thức', '')
par('q4ebit', 'EBIT lõi Q4/2026 trước dự phòng (bình quân 9T)', f"=({P['gp9']}-{P['sell']}-{P['ga']}+{P['prov']})/3", 'tỷ đồng', 'công thức', '')
par('s_np', 'Tỷ trọng cổ đông không kiểm soát trong lợi nhuận', f"={P['npn']}/{P['np9']}", '%', 'công thức', 'Áp cho kinh doanh lõi', PCT2)
par('s_eq', 'Tỷ trọng cổ đông không kiểm soát trong vốn chủ', f"={P['eqn']}/{P['eqt']}", '%', 'công thức', 'Áp cho tiền ròng và khoản theo sổ', PCT2)
p.freeze_panes = 'B4'


def bn(kt, usd):
    return f"{kt}*{usd}*{P['fx']}/1000000"


# ================= DoanhThu =================
SC = [('xau', 'Xấu'), ('coso', 'Cơ sở'), ('tot', 'Tốt')]
d = wb.create_sheet('DoanhThu'); widths(d, 44, 14, 14, 14, 14, 14, 14, 14, 14)
title(d, 'Doanh thu lõi theo dòng và theo kịch bản (tỷ đồng). Dòng sản lượng/giá là ô nhập')
head(d, 3, ['Chỉ tiêu'] + [f'{nm} {y}' for _, nm in SC for y in (2027, 2028)])
labels = {4: 'P4: sản lượng (nghìn tấn)', 5: 'P4: giá (USD/tấn)', 6: 'Axit nhiệt TPA: sản lượng (nghìn tấn)', 7: 'TPA: giá (USD/tấn)',
          8: 'Doanh thu P4', 9: 'Doanh thu TPA', 10: 'Doanh thu khác', 11: 'DOANH THU LÕI'}
for k, v in labels.items():
    d.cell(k, 1, v)
SCN = {'xau': (50.0, 3950, 66.0, 1080, 1264), 'coso': (52.0, f"={P['p4now']}", 68.0, 1140, 1700), 'tot': (54.0, 4450, 70.0, 1200, 2180)}
COL = {}
for i, (s, _) in enumerate(SC):
    for j, y in enumerate((2027, 2028)):
        c = 2 + 2 * i + j; L = get_column_letter(c); COL[(s, y)] = L
        prev = get_column_letter(c - 1)
        for row, v, fmt in zip((4, 5, 6, 7, 10), SCN[s], (N1, N0, N1, N0, N0)):
            put(d, row, c, v if y == 2027 else f'={prev}{row}', fmt)
        d[f'{L}8'] = '=' + bn(f'{L}4', f'{L}5'); d[f'{L}9'] = '=' + bn(f'{L}6', f'{L}7'); d[f'{L}11'] = f'={L}8+{L}9+{L}10'
        for row in (8, 9, 11):
            d[f'{L}{row}'].number_format = N0
d['A13'] = 'Cột 2028 mặc định = cột 2027 (không giả định tăng giá/sản lượng); ghi đè ô 2028 để thử khác đi.'

# Q-split 9T (nen bien)
d['A15'] = '9 tháng 2026 tách theo dòng (nền hiệu chỉnh biên)'; d['A15'].font = B
head(d, 16, ['Chỉ tiêu', 'Q1', 'Q2', 'Q3', 'Q4E', 'Cả năm 2026E'])
for row, lab in zip(range(17, 21), ('Doanh thu P4', 'Doanh thu TPA', 'Doanh thu khác (phần còn lại)', 'DOANH THU THUẦN')):
    d.cell(row, 1, lab)
d['B17'] = '=' + bn(P['p4kt_Q1'], P['p4px1']); d['B18'] = '=' + bn(P['tpakt_Q1'], P['tpausd_Q1'])
d['C17'] = f"={P['q2_p4']}"; d['C18'] = f"={P['q2_tpa']}"
d['D17'] = '=' + bn(P['p4kt_Q3'], P['p4px3']); d['D18'] = '=' + bn(P['tpakt_Q3'], P['tpausd_Q3'])
d['E17'] = '=' + bn(P['q4_p4kt'], P['p4now']); d['E18'] = '=' + bn(P['q4_tpakt'], P['q4_tpausd'])
for L, q in zip('BCD', ('Q1', 'Q2', 'Q3')):
    d[f'{L}19'] = f"={P['rev_' + q]}-{L}17-{L}18"; d[f'{L}20'] = f"={P['rev_' + q]}"
d['E19'] = '=D19'; d['E20'] = '=E17+E18+E19'
for row in (17, 18, 19):
    d[f'F{row}'] = f'=SUM(B{row}:E{row})'
d['F20'] = f"={P['rev9']}+E20"
for row in range(17, 21):
    for L in 'BCDEF':
        d[f'{L}{row}'].number_format = N0

# ================= GiaVon_EBIT =================
e = wb.create_sheet('GiaVon_EBIT'); widths(e, 48, 14, 14, 14, 14, 14, 14)
title(e, 'Giá vốn tính theo doanh thu từng dòng: giá vốn = doanh thu × (1 − biên gộp). Chưa gồm dự phòng môi trường')
e['A3'] = 'Biên gộp P4 + TPA hiệu chỉnh theo 9T/2026'; e['B3'] = f"=(({P['gp9']}+{P['pv_Q1']}+{P['pv_Q2']}+{P['pv_Q3']})-{P['go']}*(DoanhThu!B19+DoanhThu!C19+DoanhThu!D19))/(DoanhThu!B17+DoanhThu!C17+DoanhThu!D17+DoanhThu!B18+DoanhThu!C18+DoanhThu!D18)"
e['B3'].number_format = PCT2
head(e, 5, ['Chỉ tiêu'] + [f'{nm} {y}' for _, nm in SC for y in (2027, 2028)])
rows = {6: 'Biên gộp P4', 7: 'Biên gộp TPA', 8: 'Biên gộp dòng khác', 9: 'Doanh thu P4', 10: 'Doanh thu TPA', 11: 'Doanh thu khác', 12: 'Doanh thu lõi',
        13: 'Giá vốn P4', 14: 'Giá vốn TPA', 15: 'Giá vốn khác', 16: 'GIÁ VỐN LÕI', 17: 'Lợi nhuận gộp lõi', 18: 'Biên gộp lõi', 19: 'Chi phí bán hàng + quản lý', 20: 'EBIT LÕI'}
for k, v in rows.items():
    e.cell(k, 1, v)
E = {}
for (s, y), L in COL.items():
    if y == 2027:
        e[f'{L}6'] = f"=$B$3+{P['sp_' + s]}"; e[f'{L}7'] = f"=$B$3+{P['sp_' + s]}"; e[f'{L}8'] = f"={P['go']}+{P['sp_' + s]}"
    else:
        prev = COL[(s, 2027)]
        for row in (6, 7, 8):
            e[f'{L}{row}'] = f'={prev}{row}'
    for row, src in ((9, 8), (10, 9), (11, 10), (12, 11)):
        e[f'{L}{row}'] = f'=DoanhThu!{L}{src}'
    for row, rv, m in ((13, 9, 6), (14, 10, 7), (15, 11, 8)):
        e[f'{L}{row}'] = f'={L}{rv}*(1-{L}{m})'
    e[f'{L}16'] = f'={L}13+{L}14+{L}15'; e[f'{L}17'] = f'={L}12-{L}16'; e[f'{L}18'] = f'={L}17/{L}12'
    e[f'{L}19'] = f"={P['sga_r']}*{L}12"; e[f'{L}20'] = f'={L}17-{L}19'
    for row in range(6, 21):
        e[f'{L}{row}'].number_format = PCT2 if row in (6, 7, 8, 18) else N0
    for row in (6, 7, 8):
        e[f'{L}{row}'].fill = IF
    E[(s, y)] = f'GiaVon_EBIT!${L}$20'
e['A22'] = 'Ô biên gộp (nền vàng) ghi đè được bằng số để thử; giá vốn luôn tính theo doanh thu cùng cột.'
e['A23'] = 'EBIT Q4/2026 dùng bình quân 9T (ThamSo mục 10), không lấy từ bảng này.'
e.freeze_panes = 'B6'

# ================= NghiSon =================
n = wb.create_sheet('NghiSon'); widths(n, 52, 16, 16, 16)
title(n, 'Nghi Sơn — DCF riêng, sở hữu 100% (tỷ đồng)')
head(n, 3, ['Vận hành', '2027', '2028', 'Ổn định'])
for row, lab in zip(range(4, 11), ('Doanh thu', 'Chi phí biến đổi', 'Định phí tiền mặt + khấu hao', 'Chi phí bán hàng + quản lý', 'EBIT', 'Lợi nhuận sau thuế hoạt động', 'Biên EBIT')):
    n.cell(row, 1, lab)
for L, u in zip('BCD', ('u27', 'u28', 'uss')):
    n[f'{L}4'] = f"={P['ns_rev']}*{P[u]}"; n[f'{L}5'] = f"={L}4*(1-{P['ns_c']})"; n[f'{L}6'] = f"={P['ns_fix']}+{P['ns_da']}"
    n[f'{L}7'] = f"={P['ns_sga']}*{L}4"; n[f'{L}8'] = f'={L}4-{L}5-{L}6-{L}7'; n[f'{L}9'] = f"={L}8-{P['t_term']}*MAX({L}8,0)"; n[f'{L}10'] = f'={L}8/{L}4'
    for row in range(4, 11):
        n[f'{L}{row}'].number_format = PCT if row == 10 else N1
head(n, 12, ['Giá trị hiện tại theo suất chiết khấu', 'r − biên độ', 'r', 'r + biên độ'])
for row, lab in zip(range(13, 21), ('r', 'PV vốn đầu tư còn lại (t = 0,125)', 'PV 2027 (sau vốn lưu động, t = 0,75)', 'PV 2028 (t = 1,75)', 'PV giá trị kết thúc (t = 2,25)',
                                    'PV bổ sung vốn lưu động cuối (t = 2,75)', 'PV NGHI SƠN', 'PV − xây dựng dở dang đã ghi sổ')):
    n.cell(row, 1, lab)
for L, sh in zip('BCD', (-1, 0, 1)):
    R = f'{L}13'; wc, g = P['ns_wc'], P['g']
    n[R] = f"={P['r0']}+({sh})*{P['dr']}"
    n[f'{L}14'] = f"=-{P['ns_capex']}/(1+{R})^0.125"
    n[f'{L}15'] = f"=($B$9-{wc}*$B$4)/(1+{R})^0.75"
    n[f'{L}16'] = f"=($C$9-{wc}*($C$4-$B$4))/(1+{R})^1.75"
    n[f'{L}17'] = f"=$D$9*(1-{g}/{R})/({R}-{g})/(1+{R})^2.25"
    n[f'{L}18'] = f"=-{wc}*($D$4-$C$4)/(1+{R})^2.75"
    n[f'{L}19'] = f'=SUM({L}14:{L}18)'; n[f'{L}20'] = f"={L}19-{P['ns_cip']}"
    n[R].number_format = PCT2
    for row in range(14, 21):
        n[f'{L}{row}'].number_format = N1
n['A22'] = 'Giới hạn: giá trị ghi sổ chỉ đạt được khi biên EBIT ổn định bằng ô D10; chưa có số vận hành để kiểm chứng (xem tab DoNhay, biên 12%).'
NSPV = {-1: 'NghiSon!$B$19', 0: 'NghiSon!$C$19', 1: 'NghiSon!$D$19'}

# ================= DoiChieu =================
q = wb.create_sheet('DoiChieu'); widths(q, 34, 14, 14, 16, 14, 14, 14, 14, 14)
title(q, 'Đối chiếu doanh thu và biên gộp (kịch bản cơ sở; tỷ đồng; giá vốn/biên chưa gồm dự phòng môi trường)')
head(q, 3, ['Chỉ tiêu', '2025A', '2026E', 'Kế hoạch 2026', 'Q3/2026 × 4', '2027', '2028', '2027 Xấu', '2027 Tốt'])
for row, lab in zip(range(4, 12), ('P4', 'TPA', 'Khác', 'Doanh thu lõi', 'Nghi Sơn', 'TỔNG DOANH THU THUẦN', 'Lợi nhuận gộp lõi', 'Biên gộp lõi')):
    q.cell(row, 1, lab)
put(q, 4, 2, AC['p4'], N0); put(q, 5, 2, AC['tpa_h3po4_85'], N0); put(q, 6, 2, AC['total'] - AC['p4'] - AC['tpa_h3po4_85'], N0)
q['B7'] = '=SUM(B4:B6)'; q['B8'] = 0; q['B9'] = '=B7+B8'
q['C4'] = '=DoanhThu!F17'; q['C5'] = '=DoanhThu!F18'; q['C6'] = '=DoanhThu!F19'; q['C7'] = '=DoanhThu!F20'; q['C8'] = 0; q['C9'] = '=C7+C8'
q['C10'] = f"={P['gp9']}+{P['pv_Q1']}+{P['pv_Q2']}+{P['pv_Q3']}+GiaVon_EBIT!B3*(DoanhThu!E17+DoanhThu!E18)+{P['go']}*DoanhThu!E19"; q['C11'] = '=C10/C7'
q['D9'] = f"={P['plan26']}"
q['E9'] = f"={P['rev_Q3']}*4"; q['E10'] = f"=({P['gp_Q3']}+{P['pv_Q3']})*4"; q['E11'] = '=E10/E9'
for L, key, nsc in (('F', ('coso', 2027), 'B'), ('G', ('coso', 2028), 'C'), ('H', ('xau', 2027), 'B'), ('I', ('tot', 2027), 'B')):
    c = COL[key]
    for row, src in ((4, 8), (5, 9), (6, 10), (7, 11)):
        q[f'{L}{row}'] = f'=DoanhThu!{c}{src}'
    q[f'{L}8'] = f'=NghiSon!{nsc}4'; q[f'{L}9'] = f'={L}7+{L}8'; q[f'{L}10'] = f'=GiaVon_EBIT!{c}17'; q[f'{L}11'] = f'=GiaVon_EBIT!{c}18'
for row in range(4, 12):
    for L in 'BCDEFGHI':
        q[f'{L}{row}'].number_format = PCT if row == 11 else N0
head(q, 13, ['Biên gộp thực đo (bỏ dự phòng)', 'Biên'])
for row, lab, f in ((14, 'Q2/2026', f"=({P['gp_Q2']}+{P['pv_Q2']})/{P['rev_Q2']}"), (15, 'Q3/2026', f"=({P['gp_Q3']}+{P['pv_Q3']})/{P['rev_Q3']}"),
                    (16, '9T/2026', f"=({P['gp9']}+{P['pv_Q1']}+{P['pv_Q2']}+{P['pv_Q3']})/{P['rev9']}")):
    q.cell(row, 1, lab); q.cell(row, 2, f).number_format = PCT
q['A18'] = '2025A theo Báo cáo thường niên 2025 (dòng “khác” gồm chuỗi phân bón dùng quặng và các sản phẩm ngoài quặng). Biên gộp 2025 không đưa vào vì khác cơ sở.'


def prov_f(kind, rc):
    qv = f"{P['provq']}*(1-{P['shield']})"
    if kind == '0':
        return '0'
    if kind == '4':
        return qv + '*(' + '+'.join(f'1/(1+{rc})^{0.125 + 0.25 * i}' for i in range(4)) + ')'
    return qv + '*(' + '+'.join(f'1/(1+{rc})^{0.125 + 0.25 * i}' for i in range(9)) + f'+1/((1+{rc})^0.25-1)/(1+{rc})^2.125)'


# ================= DCF tung buoc =================
t = wb.create_sheet('DCF_TungBuoc'); widths(t, 60, 16, 16, 16, 16, 16, 16)
title(t, 'DCF diễn giải: 6 tổ hợp tại r tâm, hệ số EBIT 1,0, dự phòng lặp 4 quý, điều chỉnh Nghi Sơn 0 (tỷ đồng)')
combos = [(s, nm, o) for s, nm in SC for o in (0, 1)]
head(t, 2, ['Dòng'] + [f"{nm} / {'mở lại' if o else 'dừng'}" for _, nm, o in combos])
labels = ['r', 'Tỷ lệ giữ lại sau tái đầu tư (1 − g/r)', 'EBIT Q4/2026 (trước dự phòng)', 'EBIT 2027', 'EBIT 2028 (gồm phần tăng khi mở lại)', 'EBIT cho giá trị kết thúc',
          'PV Q4/2026 sau thuế (t = 0,125)', 'PV 2027 sau thuế, trước tái đầu tư (t = 0,75)', 'PV 2028 sau thuế, trước tái đầu tư (t = 1,75)', 'PV giá trị kết thúc, trước tái đầu tư (t = 2,25)',
          'Giá trị lõi sau tái đầu tư', 'Giá trị lõi trước tái đầu tư (cơ sở trích quỹ)', 'Trừ quỹ khen thưởng phúc lợi tương lai', 'Trừ PV dự phòng lặp 4 quý', 'Giá trị lõi thuần',
          'Lõi thuộc cổ đông mẹ', 'Tiền ròng (sau chiết giảm pháp lý nếu bật)', 'Trừ dự phòng đã ghi sổ', 'Trừ số dư quỹ khen thưởng phúc lợi', 'Trừ vốn đầu tư tuân thủ (nếu bật)',
          'Tiền và khoản theo sổ thuộc cổ đông mẹ', 'PV Nghi Sơn thuộc cổ đông mẹ', 'GIÁ TRỊ VỐN CHỦ cổ đông mẹ', 'GIÁ TRỊ MỖI CỔ PHIẾU (đ, trước chiết khấu thanh khoản)',
          '  trong đó: kinh doanh lõi (đ/cp)', '  trong đó: tiền ròng + khoản theo sổ (đ/cp)', '  trong đó: Nghi Sơn (đ/cp)']
for i, lab in enumerate(labels):
    t.cell(3 + i, 1, lab)
for j, (s, nm, o) in enumerate(combos):
    c = 'BCDEFG'[j]; x = lambda i: f'{c}{i}'
    f = [f"={P['r0']}", f"=1-{P['g']}/{x(3)}", f"={P['q4ebit']}", f"={E[(s, 2027)]}", f"={E[(s, 2028)]}+{o}*{P['up28']}", f"={E[(s, 2028)]}+{o}*{P['upterm']}",
         f"={x(5)}*(1-{P['t_near']})/(1+{x(3)})^0.125", f"={x(6)}*(1-{P['t_near']})/(1+{x(3)})^0.75", f"={x(7)}*(1-{P['t_near']})/(1+{x(3)})^1.75",
         f"={x(8)}*(1+{P['g']})*(1-{P['t_term']})/({x(3)}-{P['g']})/(1+{x(3)})^2.25",
         f"={x(9)}+{x(4)}*({x(10)}+{x(11)}+{x(12)})", f"={x(9)}+{x(10)}+{x(11)}+{x(12)}", f"=-{P['k']}*{x(14)}", '=-' + prov_f('4', x(3)), f'={x(13)}+{x(15)}+{x(16)}',
         f"={x(17)}*(1-{P['s_np']})", f"={P['netcash']}*(1-{P['legal']})", f"=-{P['prov']}", f"=-{P['fund']}", f"=-{P['d3']}",
         f"=SUM({c}19:{c}22)*(1-{P['s_eq']})", f"={NSPV[0]}*{P['ns_own']}", f'={x(18)}+{x(23)}+{x(24)}', f"={x(25)}*1000000000/{P['sh']}",
         f"={x(18)}*1000000000/{P['sh']}", f"={x(23)}*1000000000/{P['sh']}", f"={x(24)}*1000000000/{P['sh']}"]
    for i, v in enumerate(f):
        cell = t.cell(3 + i, 2 + j, v); cell.number_format = PCT2 if i < 2 else N0
        if i == 23:
            cell.fill = OF; cell.font = B
t.freeze_panes = 'B3'

# ================= Luoi 810 =================
g = wb.create_sheet('Luoi810'); widths(g, 9, 9, 10, 9, 9, 8, 9, 13, 13, 12, 14, 12, 14)
head(g, 1, ['Kịch bản', 'Mở lại (0/1)', 'Dự phòng (0/4/V)', 'Điều chỉnh NS', 'Hệ số EBIT', 'Dịch r', 'r', 'Lõi sau tái ĐT', 'Lõi trước tái ĐT', 'PV dự phòng', 'Giá trị đ/cp', 'Trọng số', 'Khoá sắp xếp'])
WP = {'0': 'wp0', '4': 'wp4', 'V': 'wpv'}; NSW = {-1: 'wnl', 0: 'wnm', 1: 'wnh'}
row = 2
for (s, nm), o, pv, adj, mi, (rs, rw) in itertools.product(SC, (0, 1), ('0', '4', 'V'), (-1, 0, 1), range(1, 6), ((-1, 0.25), (0, 0.5), (1, 0.25))):
    R = f'G{row}'; m = P[f'm{mi}']
    a = f"{P['q4ebit']}*{m}*(1-{P['t_near']})/(1+{R})^0.125"
    bx = (f"({E[(s, 2027)]}*{m}*(1-{P['t_near']})/(1+{R})^0.75+({E[(s, 2028)]}*{m}+{o}*{P['up28']})*(1-{P['t_near']})/(1+{R})^1.75"
          f"+({E[(s, 2028)]}*{m}+{o}*{P['upterm']})*(1+{P['g']})*(1-{P['t_term']})/({R}-{P['g']})/(1+{R})^2.25)")
    ow = P['w_ore'] if o else f"(1-{P['w_ore']})"
    vals = [nm, o, pv, adj, f'={m}', rs, f"={P['r0']}+F{row}*{P['dr']}", f"={a}+(1-{P['g']}/{R})*{bx}", f'={a}+{bx}', '=' + prov_f(pv, R),
            f"=((H{row}-{P['k']}*I{row}-J{row})*(1-{P['s_np']})+({P['netcash']}*(1-{P['legal']})-{P['prov']}-{P['fund']}+D{row}*{P['nsadj']}-{P['d3']})*(1-{P['s_eq']})+{NSPV[rs]}*{P['ns_own']})*1000000000/{P['sh']}",
            f"={P['w_' + s]}*{ow}*{P[WP[pv]]}*{P[NSW[adj]]}*0.2*{rw}", f'=K{row}+ROW()/1000000000']
    for i, v in enumerate(vals, 1):
        cell = g.cell(row, i, v)
        cell.number_format = {5: '0.00', 7: PCT2, 8: N0, 9: N0, 10: N0, 11: N0, 12: '0.00000%', 13: N0}.get(i, 'General')
    row += 1
LAST = row - 1
g.freeze_panes = 'A2'
VR, WR, KR = f'Luoi810!$K$2:$K${LAST}', f'Luoi810!$L$2:$L${LAST}', f'Luoi810!$M$2:$M${LAST}'

# ================= Phan vi =================
s_ = wb.create_sheet('PhanVi'); widths(s_, 8, 14, 14, 14, 14)
head(s_, 1, ['Thứ tự', 'Giá trị đ/cp', 'Trọng số', 'Luỹ kế', 'Luỹ kế giữa khối'])
for i in range(1, LAST):
    k = i + 1
    for j, v in enumerate([i, f'=SMALL({KR},A{k})', f'=INDEX({WR},MATCH(B{k},{KR},0))', f'=C{k}' if i == 1 else f'=D{k - 1}+C{k}', f'=D{k}-C{k}/2'], 1):
        s_.cell(k, j, v).number_format = {2: N0, 3: '0.00000%', 4: PCT2, 5: PCT2}.get(j, 'General')
SV, SCD = f'PhanVi!$B$2:$B${LAST}', f'PhanVi!$E$2:$E${LAST}'


def pct(qv):
    i = f'MATCH({qv},{SCD},1)'
    x0, x1 = f'INDEX({SCD},{i})', f'INDEX({SCD},{i}+1)'
    v0, v1 = f'INDEX({SV},{i})', f'INDEX({SV},{i}+1)'
    return f'={v0}+({qv}-{x0})/({x1}-{x0})*({v1}-{v0})'


# ================= Do nhay (tinh) =================
dn = wb.create_sheet('DoNhay'); widths(dn, 70, 18, 14, 14, 14)
title(dn, 'Độ nhạy — số TĨNH từ mô hình (không tự tính lại khi sửa ThamSo). Đ/cp, SAU chiết khấu thanh khoản')
head(dn, 3, ['Biến thể', 'Tâm', 'So tâm cơ sở', 'P10', 'P90'])
base = MOD['headline']['center']; par_ = MOD['parallel']
lines = [('Cơ sở', MOD['headline']),
         ('Thuế dài hạn 20%, giữ biên Nghi Sơn', MOD['tax20']['c_ns_fixed']), ('Thuế dài hạn 20%, hiệu chỉnh lại Nghi Sơn về NPV = 0 (chỉ lõi chịu thuế)', MOD['tax20']['c_ns_recalibrated'])]
lines += [(f'r {k.replace("bp", " điểm cơ bản")}', dict(center=v)) for k, v in MOD['r_sens'].items()]
lines += [(f'r cố định {k[2:]}', dict(center=v)) for k, v in MOD['ke_band'].items()]
lines += [(lab, par_[k]) for k, lab in (
    ('ns_csv12', 'Nghi Sơn biên EBIT ổn định 12%'), ('ns_dsc_ramp', 'Nghi Sơn tải 30% / 55% / 80%'), ('prov_perp', 'Dự phòng môi trường lặp vĩnh viễn chắc chắn'),
    ('gm_R2pct', 'Biên gộp lõi cơ sở thấp: 19,5% (2027) / 20,7% (2028)'), ('gm_lineQ3', 'Biên gộp neo theo Q3/2026'), ('gm_oth0', 'Biên dòng “khác” 0%'),
    ('gm_oth20', 'Biên dòng “khác” 20%'), ('p4_px_9t_avg', 'Giá P4 = bình quân 9T'), ('p4_vol_48', 'Sản lượng P4 48 nghìn tấn'), ('other_q2_only', 'Doanh thu “khác” = Q2 × 4'),
    ('w_scn_r2', 'Trọng số kịch bản 0,3 / 0,5 / 0,2'), ('ore_w0', 'Khai trường không mở lại'), ('ore_finite_5y', 'Mở lại có thêm biên ~5 năm (nguồn CTCK, chưa kiểm chứng)'),
    ('legal_axis', 'Có trục rủi ro pháp lý (cảnh báo)'))]
for i, (lab, v) in enumerate(lines, 4):
    dn.cell(i, 1, lab); dn.cell(i, 2, round(v['center'])).number_format = N0; dn.cell(i, 3, v['center'] / base - 1).number_format = '+0.0%;-0.0%;0.0%'
    for j, k in ((4, 'p10'), (5, 'p90')):
        if k in v:
            dn.cell(i, j, round(v[k])).number_format = N0

# ================= Tom tat =================
title(wr, 'DGC — Bảng tính DCF, dữ liệu tài chính đến 30/09/2026, ngày định giá 29/11/2026')
wr['A2'] = 'Đơn vị đ/cp trừ khi ghi khác. Thông tin nghiên cứu, không phải khuyến nghị mua/bán.'
widths(wr, 58, 20, 20, 20, 14)
head(wr, 4, ['Kết quả', 'Trước chiết khấu thanh khoản', 'Sau chiết khấu thanh khoản', 'Số công bố ở bộ tham số gốc (sau CK)', 'Chênh'])
hl = MOD['headline']
for i, (lab, f, ref) in enumerate([('TÂM kỳ vọng có trọng số (810 kết cục)', f'=SUMPRODUCT({VR},{WR})/SUM({WR})', hl['center']),
                                    ('P10 (cận dưới vùng giá trị)', pct(0.1), hl['p10']), ('P50', pct(0.5), hl['p50']), ('P90 (cận trên)', pct(0.9), hl['p90'])], 5):
    wr.cell(i, 1, lab); wr.cell(i, 2, f); wr.cell(i, 3, f'=B{i}*(1-$B$10)'); wr.cell(i, 4, round(ref)); wr.cell(i, 5, f'=C{i}-D{i}')
    for j in range(2, 6):
        wr.cell(i, j).number_format = N0
    wr.cell(i, 3).fill = OF
for row, lab, f, fmt in ((10, 'Chiết khấu thanh khoản', f"={P['sigma']}*SQRT({P['order']}/{P['adv']})", PCT2), (11, 'Giá đóng cửa 27/11/2026 (chỉ để so)', f"={P['px']}", N0),
                         (12, 'Giá / tâm sau chiết khấu', '=B11/C5', '0.00'), (13, 'Trọng số kết cục nằm dưới giá', f'=SUMIF({VR},"<"&(B11/(1-B10)),{WR})/SUM({WR})', PCT),
                         (14, 'Tổng trọng số lưới (phải = 100%)', f'=SUM({WR})', PCT), (15, 'r dùng cho tâm', f"={P['r0']}", PCT2),
                         (16, 'Vị trí giá so với vùng P10–P90', '=IF(B11<C6,"DƯỚI vùng",IF(B11>C8,"TRÊN vùng","TRONG vùng"))', 'General')):
    wr.cell(row, 1, lab); wr.cell(row, 2, f).number_format = fmt
wr['A18'] = 'Cách đọc'; wr['A18'].font = Font(bold=True, size=12, color='1F4E78')
notes = ['ThamSo: toàn bộ tham số, nguồn, bậc tin cậy (sửa ô vàng để thử). DoanhThu: sản lượng × giá × tỷ giá theo dòng, ba kịch bản.',
         'GiaVon_EBIT: giá vốn = doanh thu × (1 − biên gộp) theo dòng; chi phí bán hàng + quản lý = tỷ lệ % doanh thu.',
         'NghiSon: DCF riêng. DoiChieu: 2025A / 2026E / kế hoạch / Q3×4 / 2027 / 2028. DCF_TungBuoc: từng dòng chiết khấu.',
         'Luoi810: 3 kịch bản × 2 khai trường × 3 dự phòng × 3 điều chỉnh × 5 hệ số EBIT × 3 mức r. PhanVi: lấy P10/P50/P90.',
         'Giá trị = [(lõi sau tái đầu tư − quỹ khen thưởng phúc lợi − dự phòng lặp) × (1 − cổ đông thiểu số lợi nhuận) + (tiền ròng − nghĩa vụ ± điều chỉnh) × (1 − thiểu số vốn) + PV Nghi Sơn] / số cp.',
         'Giới hạn: DCF 2 năm tường minh + Gordon, không phải mô hình 3 báo cáo; vốn đầu tư và vốn lưu động của lõi gộp trong tỷ lệ g/r.',
         'Cột “Số công bố” và “Chênh” chỉ có ý nghĩa khi tham số giữ mặc định.']
for i, txt in enumerate(notes, 19):
    wr.cell(i, 1, '• ' + txt)

for ws in wb.worksheets:
    ws.page_setup.orientation = 'landscape'; ws.page_setup.fitToWidth = 1; ws.page_setup.fitToHeight = 0
    ws.sheet_properties.pageSetUpPr.fitToPage = True
wb.save(OUT)
print(OUT, 'grid rows', LAST - 1, os.path.getsize(OUT))
