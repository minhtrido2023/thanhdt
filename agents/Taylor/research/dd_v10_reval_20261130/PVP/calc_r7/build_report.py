"""Dung REPORT_r7.md: so tu model_r7_out.json + post_lock_r7; muc 2-3 chep nguyen van tu REPORT.md (r6)."""
import json, os, re
import numpy as np
D = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
o = json.load(open(D + '/calc_r7/model_r7_out.json'))
q = json.load(open(D + '/post_lock_r7/post_lock_out.json'))['5bn']
old = open(D + '/REPORT.md', encoding='utf-8').read()
sec = lambda a, b: old[old.index(a):old.index(b)]
S = o['sens']
n = lambda x: f'{x:,.0f}'.replace(',', '.')
d = lambda k: f"{'+' if S[k]['d'] >= 0.5 else '−' if S[k]['d'] <= -0.5 else '±'}{n(abs(S[k]['d']))}"
m = lambda k: n(S[k]['mean'])
r = lambda lab, k: f'| {lab} | {m(k)} | {d(k)} |'
V, W = np.array(o['vals']), np.array(o['wts']); W = W / W.sum(); i = np.argsort(V); cw = np.cumsum(W[i]) - 0.5 * W[i]
pre = [float(np.interp(k, cw, V[i])) for k in (0.1, 0.5, 0.9)]
c, b = o['center_pre'], o['branch']
mid = sec('## 2. Doanh thu theo dòng', '## 4. Dự án mua tàu')
mid = mid.replace('có thể ở §6.', 'có thể ở §6.')
txt = f"""# DD PVP r7: thu hẹp khoản trừ NPV tàu mới về đúng đối tượng có bằng chứng · mốc BCTC 30/09/2026 (lập 01/12/2026)

Mô hình: `calc_r7/model_r7.py` (import nguyên văn r6 `calc/model_r6.py`, chỉ đổi đối tượng bị NPV âm; control tái lập tâm r6 {n(o['control_r6'])} bằng assert) → `calc_r7/model_r7_out.json`. Giả định khoá trước khi tính: `calc_r7/R7_assumptions.md` (md5 trong `calc_r7/LOCK_r7_pre.txt`). Đơn vị đ/cp, tỷ đồng. 103.702.452 cp. Báo cáo không chứa giá/bội số thị trường của mã.
Khai báo: người dựng đã thấy giá tham chiếu và một con số thử do người giao việc tính trước khi khoá; phạm vi trừ NPV do luật user quyết, không chọn theo giá.
Luật áp (user chốt): dự án mới NPV = 0 là mặc định; chỉ trừ khi có bằng chứng cụ thể, và chỉ phủ đúng đối tượng có bằng chứng.
Mọi khối khác giữ nguyên r6 (`REPORT.md`) và r3 (`../../dd_redo_20261105/PVP/REPORT_r3.md`).

## 1. Kết quả (trước chiết khấu thanh khoản)
| | r6 | r7 |
|---|---|---|
| Tâm kỳ vọng trọng số (270 kết cục) | {n(o['control_r6'])} | **{n(c)}** (+{(c / o['control_r6'] - 1) * 100:.1f}%) |
| Nhánh cước xấu / cơ sở / tốt (0,275 / 0,45 / 0,275) | 15.239 / 25.284 / 27.978 | {n(b['xau'])} / {n(b['coso'])} / {n(b['tot'])} |
| P10 / P50 / P90 | 13.342 / 24.837 / 29.128 | {' / '.join(n(x) for x in pre)} |

Thay đổi duy nhất: ở nhánh cước xấu, −30% áp trên tối đa 56,5 triệu USD (Aframax số 2) thay vì cả gói 116 triệu USD. Kỳ vọng trọng số của khoản trừ còn {n(-o['ships_new_expected_bn'])} tỷ ({n(-S['tau_moi_NPV0_moi_nhanh']['d'])} đ/cp).
- Tâm @ Ke 12,3%: {m('r=0.123')} đ/cp ({S['r=0.123']['pct'] * 100:+.1f}%).
- **Rủi ro số 1:** biên của đội tàu hiện hữu khi cước về mức trước cú sốc. Nhánh cơ sở dùng biên đo 9T/2025 (EBITDA 406 trên doanh thu 668); nếu chi phí 2026 giữ nguyên ở doanh thu đó, tâm {d('coso_nam2_theo_chi_phi_2026')} ({S['coso_nam2_theo_chi_phi_2026']['pct'] * 100:.1f}%).

""" + mid + f"""## 4. Dự án mua tàu: bằng chứng theo từng đối tượng
| Đối tượng | Vốn (tr USD) | Trạng thái | Bằng chứng riêng | Xử lý trong base |
|---|---|---|---|---|
| Aframax số 2 (DT-07/26/TBD) | 56,5 | NQ 01-2026 ngày 23/06 thông qua | Báo cáo khả thi, Phụ lục 11 (tr.37–45) | −30% ở nhánh cước xấu; 0 ở cơ sở/tốt |
| Aframax số 3 hoặc 2 tàu MR | 59,5 | NQ 01-2026 thông qua danh mục (Phụ lục 04, tr.21) | Không có báo cáo khả thi trong bộ NQ (rà ảnh thu nhỏ tr.36–70, đọc tr.21, 37, 43, 44) | NPV 0 |
| Tàu dầu thô ≤120k DWT (DT-08/26/TBD) | ≤ 80 | Dự thảo tờ trình ĐHĐCĐ 30/11; báo đưa tin đã thông qua; chưa thấy NQ đã ký | Chỉ tiêu trong dự thảo: IRR 7,67%, NPV dự án 33.856 USD, NPV chủ đầu tư 1.865.664 USD | Không vào base (như r6); độ nhạy §6 |

**Báo cáo khả thi Aframax số 2 nói gì, cả hai chiều:** IRR cấp dự án 7,67%, thấp hơn IRRmin 11% (10% suất sinh lợi chủ sở hữu + 1% rủi ro ngành) công ty tự đặt (tr.43). Cùng bảng đó ghi **NPV dự án +43.719 USD (xấp xỉ 0)** và **NPV vốn chủ sở hữu +2.237.928 USD** (tr.44), ROE 10,03%; vốn vay tới 70%. Suất chiết khấu báo cáo dùng để ra NPV dự án chưa được trích. Tức là theo chính các NPV công ty công bố, dự án không âm; dấu âm trong mô hình đến từ việc so IRR với suất yêu cầu (và mô hình dùng r 13,5%).
**Mức −30% là ước lượng**, không đọc được từ báo cáo khả thi. Đối chiếu thô (r3): niên kim 20 năm ở IRR 7,67% chiết khấu 13,5% cho −32% (25 năm −42%); vay rẻ hơn Ke nên độ lớn thật không xác định. Việc chỉ đặt vào nhánh cước xấu cũng là ước lượng (giữ r3).
Báo cáo khả thi giả định cước định hạn bình quân đời dự án 30.240 USD/ngày (tr.44).

## 5. ĐHĐCĐ bất thường 30/11/2026
Tra ~00:05 ngày 01/12 (r6): website công ty chỉ có dự thảo và bài tin; chưa thấy nghị quyết/biên bản đã ký; không tra lại trong r7. Dự thảo gộp hai dòng 56,5 + 59,5 thành "01 đến 03 tàu", tổng 116 không đổi, và trình riêng dự án DT-08 ≤ 80 triệu USD. Theo quy tắc, chưa vào base.
**Hệ quả cần biết khi có nghị quyết đã ký:** dòng "Aframax số 2" riêng không còn trong danh mục; đối tượng có bằng chứng khi đó là DT-08 (≤ 80, báo cáo của chính nó). Phải dựng rev mới: nếu phủ −30% lên 80, tâm {m('mot_tau_80_phu_80')} ({d('mot_tau_80_phu_80')}). Bằng chứng của Aframax số 2 (báo cáo 06/2026) có thể coi là đã được thay thế; r7 chưa quyết điểm này.

## 6. Độ nhạy (trước CK; KHÔNG vào tâm; khoản trừ tàu mới phủ 56,5 trừ khi ghi khác)
| Hạng mục | Tâm | Δ |
|---|---|---|
| Doanh thu đội tàu −10% / +10%, chi phí co giãn | {m('DT_x0.9_chi_phi_co_gian')} / {m('DT_x1.1_chi_phi_co_gian')} | {d('DT_x0.9_chi_phi_co_gian')} / {d('DT_x1.1_chi_phi_co_gian')} |
| Doanh thu −10% / +10%, chi phí cố định | {m('DT_x0.9_chi_phi_co_dinh')} / {m('DT_x1.1_chi_phi_co_dinh')} | {d('DT_x0.9_chi_phi_co_dinh')} / {d('DT_x1.1_chi_phi_co_dinh')} |
{r('Cơ sở năm 2+ dùng cơ cấu chi phí 2026', 'coso_nam2_theo_chi_phi_2026')}
{r('Khoản 53,1 tỷ 9T/25 không phải sửa chữa tàu (cơ sở năm 2+ trừ thêm 70,8)', '53_1_khong_phai_sua_chua_tau')}
{r('Trọng số cước lệch xuống 0,40/0,45/0,15', 'trong_so_lech_xuong_40_45_15')}
{r('Cơ sở giữ Q3×4 cả đời tàu (trừ sửa chữa)', 'coso_giu_Q3x4_ca_doi')}
{r('Cơ sở về mức trước sốc từ năm 1', 'coso_truoc_soc_tu_nam_1')}
{r('Không trừ sửa chữa năm 2+ ở xấu/tốt (cận trên phần trùng dự phòng 232,9)', 'khong_tru_sua_chua_nam2_xau_tot')}
| Thanh lý tàu hiện hữu 8 / 13 / 16 triệu USD (không có nguồn) | {m('phe_lieu_8trUSD')} / {m('phe_lieu_13trUSD')} / {m('phe_lieu_16trUSD')} | {d('phe_lieu_8trUSD')} / {d('phe_lieu_13trUSD')} / {d('phe_lieu_16trUSD')} |
{r('Lá chắn thuế cũ 25% EBITDA', 'la_chan_25pct_cu')}
{r('Không trích quỹ', 'khong_trich_quy')}
{r('Tàu mới NPV 0 mọi nhánh', 'tau_moi_NPV0_moi_nhanh')}
{r('Aframax số 2 −30% ở mọi nhánh cước', 'tau_moi_-30_moi_nhanh_cuoc')}
{r('Nhánh "một tàu" = 80 triệu USD, trừ vẫn phủ 56,5', 'mot_tau_80_phu_56_5')}
{r('Nhánh "một tàu" = 80 và phủ đủ 80 (bằng chứng riêng DT-08, cả hai nhánh mua)', 'mot_tau_80_phu_80')}
{r('Chỉ nhánh "cả hai" phủ 80 (phần DT-08 trong gói 116)', 'phu_80_ca_hai_nhanh_mua_chi2_giu_56_5')}
{r('Phủ cả gói 116 như r6 (đối chiếu)', 'phu_ca_goi_nhu_r6')}
{r('Bỏ dòng FSO sau năm 5', 'FSO_bo_sau_nam_5')}
| r 12,5% / 13,0% / 14,0% / 14,5% | {m('r=0.125')} / {m('r=0.130')} / {m('r=0.140')} / {m('r=0.145')} | {d('r=0.125')} / {d('r=0.130')} / {d('r=0.140')} / {d('r=0.145')} |
| Ke 12,3% / 13,4% | {m('r=0.123')} / {m('r=0.134')} | {d('r=0.123')} / {d('r=0.134')} |

## 7. Bảng điều kiện đổi số (hai chiều)
| Dữ kiện | Chiều lên | Chiều xuống |
|---|---|---|
| BCTC Q4/2026 (~20/01/2027): doanh thu vận tải | ≥ 300: tăng trọng số nhánh tốt (~+1.000, ước lượng) | ≤ 170: cơ sở về mức trước sốc từ năm 1 và thấp hơn |
| BCTC Q4/2026 – Q2/2027: biên đội tàu khi doanh thu giảm | giữ ≥ 55% ⇒ xác nhận cơ sở | ≤ 45% ⇒ {d('coso_nam2_theo_chi_phi_2026')} |
| NQ đã ký của ĐHĐCĐ 30/11 | không thông qua DT-08: giữ | thông qua: dựng rev mới, đến {d('mot_tau_80_phu_80')}; có phát hành cổ phiếu: dựng lại |
| Mua tàu | huỷ/hoãn hẳn: {d('tau_moi_NPV0_moi_nhanh')} | giá/cước cho thấy IRR < suất yêu cầu ở mọi kịch bản cước: {d('tau_moi_-30_moi_nhanh_cuoc')} |
| Phụ lục FSO tới 2036 | ký đúng điều khoản: giữ | ngắn/rẻ hơn: đến {d('FSO_bo_sau_nam_5')} |
| Lãi huy động 12T | −50bp: {d('r=0.130')} | +50bp: {d('r=0.140')} |

## 8. Đối chiếu, cảnh báo, việc còn mở
- `dd_accounting_reconcile --strict` (`calc/reconcile.json`, r6): 0 vi phạm; r7 không đổi số kế toán.
- 5F (08/11): NONE. So lịch sử 10 năm: TRUNG TÍNH (tái dùng r6, không tính lại).
- WARNING (không vào tâm): mua tàu lớn so quy mô công ty ở vùng giá tàu cũ cao; giao dịch bên liên quan 63,3% doanh thu 6T không có trần; phụ lục gia hạn FSO chưa ký; đổi Giám đốc/Phó Giám đốc 2026; tỷ lệ tự do chuyển nhượng ~28%.
- Còn mở: NQ đã ký 30/11; doanh thu vận tải cả năm 2025 theo mảng; tuổi tàu và cơ cấu hợp đồng; phần 177 tỷ FSO năm 1; trọng lượng tàu rỗng đội hiện hữu.
"""
open(D + '/REPORT_r7.md', 'w', encoding='utf-8').write(txt)
open(D + '/post_lock_r7/POST_LOCK.md', 'w', encoding='utf-8').write(f"""# PVP r7: bước sau khoá (01/12/2026)
Công thức chiết khấu thanh khoản: `../../common/liq.py` (BQ tav2_bq.ticker tới 30/11).

| Chỉ tiêu | Trước CK | Sau CK 5 tỷ (ADV250 {q['adv250'] / 1e9:.2f} tỷ, −{q['disc'] * 100:.2f}%) |
|---|---|---|
| Tâm | {n(c)} | **{n(q['center'])}** |
| P10 / P50 / P90 | {' / '.join(n(x) for x in pre)} | **{n(q['p10'])} / {n(q['p50'])} / {n(q['p90'])}** |

- Giá tham chiếu **{n(q['price'])}** (đóng cửa {q['price_date']}, BQ): **{q['label']} vùng**; giá/tâm {q['px_over_center']:.3f}; luật 0,85×tâm = {n(q['thr'])} {'ĐẠT' if q['rule4'] else 'KHÔNG đạt'}; {q['pct_below'] * 100:.2f}% trọng số kết cục dưới giá.
""")
print(txt)
