# SIP r4 — Pha SAU KHOÁ (bước 6), 29/11/2026
Khoá giả định: `calc/LOCK_r4_md5.txt` 14:35:54 ICT. Mọi số dưới đây đọc SAU khoá (`post_lock/post_lock.py` → `post_lock_out.json`, log `post_lock_run.txt`; `vmkt_kcn.py` → `vmkt_kcn_out.json`); không sửa giả định đã khoá. Cơ sở: SAU quyền (đã trừ cổ tức tiền 4.500 đ/cp, GDKHQ 19/11/2026).

## Giá + thanh khoản
- Giá: **41.950 đ** — DNSE `close_price` bảng G1, phiên 27/11/2026 14:45 (29/11 Chủ nhật). DNSE `secdef`: tham chiếu 41,95, `admin = NRM`. Giá đã ở cơ sở sau quyền (ex 19/11) ⇒ cùng cơ sở với tâm (A4).
- ADV (trung vị Price×Volume, BQ cache, 09/06–27/11/2026): ADV120 **3,95 tỷ**, ADV60 3,84 tỷ, ADV250 9,39 tỷ; σ ngày 1,12%; spread Corwin-Schultz 0,41%.
- CK thanh khoản: 5 tỷ ⇒ **1,46%** (ADV120; 126% ADV, thoát 6,3–12,6 phiên ở 10–20% tham gia) · ADV60 1,48% · sleeve 40 tr 0,32%.

| (đ/cp) | Trước CK | Sau CK 5 tỷ (ADV120) | Sau CK sleeve 40 tr |
|---|---|---|---|
| Tâm | 51.954 | **51.193** | 51.789 |
| P10 / P50 / P90 | 40.600 / 50.748 / 67.423 | **40.006 / 50.005 / 66.436** | 40.471 / 50.587 / 67.209 |
| min / max | 29.916 / 76.708 | 29.478 / 75.585 | 29.821 / 76.465 |
| % trọng số kết cục dưới giá | 14,8% | 17,4% | 15,4% |

**Nhãn: TRONG vùng** (cả 5 tỷ và sleeve) — giá/tâm = **0,819** (≤ 0,85×tâm = 43.514 ⇒ luật 4 thoả). E15 @Ke 12,3% sau CK: 54.289. Độ nhạy r sau CK: −100bp 53.739 · −50bp 52.426 · +50bp 50.034 · +100bp 48.943.

## Trụ cột 3: tham chiếu thị trường + định giá ngược + sàn
- **V_mkt cùng ICB4 8633 (n=64) / ICB3 863 (n=68)** — trung vị PE 13,51, PB 0,68 (BQ `ticker_1m` 27/11): V_PE 78.058 · V_PB(ex) 11.490 · mid **44.774**. Nhóm rộng (BĐS dân dụng lẫn KCN), PB trung vị bị kéo bởi BĐS dân dụng ⇒ chỉ tham khảo.
- **Nhóm KCN thuần (13 mã: KBC, BCM, IJC, TIP, D2D, VRG, SZL, SZB, LHG, DTD, NTC, SZC, IDC)**: PE trung vị 8,04, PB 1,01 ⇒ V_PE **46.460** · V_PB(ex) 16.995. SIP @giá: P/E TTM 7,26 · P/B(ex) 2,49 (EPS mẹ TTM 5.778; BVPS sau quyền 16.878). V_PB thấp vì VCSH SIP nhỏ so với DT chưa thực hiện (tiền thuê trả trước không vào VCSH) — P/B không so được trực tiếp với KCN ghi nhận một lần.
- **Định giá ngược**: giá 41.950 ⇔ giá trị/ha quỹ đất chưa cho thuê ×0,33 (≈ 3,96 tỷ/ha ròng thay cơ sở 12) HOẶC r ngụ ý 18,6%. Nếu 937 ha = 0 hoàn toàn: tâm sau CK 37.395 (thấp hơn giá 10,9%) ⇒ giá đang trả cho quỹ đất khoảng 1/3 cơ sở.
- **Sàn bảo vệ** (REPORT §6): HN thuộc mẹ sau quyền 11.978 (NCI 9,9%) / 8.256 (NCI 31%); mẹ riêng −3.912. Sàn tài sản tài chính chỉ phủ ~20–29% giá ⇒ phần lớn giá dựa vào dòng tiền vận hành (điện/nước/phí KCN) + quỹ đất.

## E16 (nội bộ, chỉ hiển thị)
`dd_history_label.py --ticker SIP` (asof panel 2026-11-20, ledger rev 5): **KHÔNG CHẮC (N hiệu dụng thấp, 1.88)** (v1 = RẺ). ROE TTM/5Y = 0,82 — không cờ ĐỈNH/SỤT. Không làm cổng, không vào luật 0,85×tâm/nhãn/sổ.

## V6 (nội bộ, không vào tâm)
V_ngắn 40.547 · V_dài 36.438 · D = 0,107 (< ln2, không cờ). Cơ sở TTM trước quyền, NP tổng chưa tách NCI.

## Vị thế (V8)
Chuẩn 2–4% NAV/mã. ADV120 3,95 tỷ ⇒ 3% NAV ở NAV ~2 tỷ (60 tr) thoát < 1 phiên; quy mô 5 tỷ cần 6–13 phiên. Không đặt lệnh, không sửa plan/rules.
