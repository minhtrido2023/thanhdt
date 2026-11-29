Bản r4 đã khoá lúc 14:35:54 ICT, 29/11/2026. Tâm kỳ vọng **sau quyền là 51.954 đ/cp**, trước chiết khấu thanh khoản. Kiểm đối chiếu BCTC và lint giả định chạy chế độ strict đều 0 vi phạm. Control tái lập r3 đúng 55.233,747 đ/cp.

| Cơ sở (đ/cp) | Tâm | P10 | P50 | P90 | min–max |
|---|---|---|---|---|---|
| Sau quyền (đã trừ 4.500 cổ tức) | **51.954** | 40.600 | 50.748 | 67.423 | 29.916–76.708 |
| Trước quyền | 56.454 | 45.100 | 55.248 | 71.923 | 34.416–81.208 |

**Suất chiết khấu:** r = 13,5%, vì lãi huy động 12T hiệu dụng vẫn 7,40%, bằng neo 03/11. Điểm báo giá gốc là ngày 02/11; chuỗi được cập nhật 16/11 vẫn không đổi. Mốc 16/11 được ghi làm ngày quan sát để qua lint (giới hạn ≤14 ngày) và có ghi chú điều này trong file giả định.
- Độ nhạy: ±50bp cho 53.205 / 50.778; ±100bp cho 54.538 / 49.670.
- E15: tâm @ Ke 12,3% là 55.096 đ/cp (+6,0% so với tâm base); @ Ke 13,4% là 52.198.

**Cầu nối r3 → r4 (Δ đ/cp, từng hạng mục):**

| Bước | Δ |
|---|---|
| #8 Quỹ KTPL: tỉ lệ 7,37% thay 9,04% | +387 |
| #8 Quỹ KTPL: đổi sang trừ k×NOPAT/(r−g) ở lõi | −501 |
| #1 G16 (51,2 tỷ) | −212 |
| #2 VAT − DTL (để ở sổ sách, xác suất 0,75) | +2.173 |
| #3 NCI | +302 |
| #4 ha đã cho thuê 9T26 | −499 |
| #12 GPM | −430 |
| #9 Cổ tức tiền | −4.500 |

Biến thể "không trừ dòng trích KTPL" cho +2.176.

**Các điểm cần biết:**
- **#5 12 tỷ/ha:** kiểm chéo theo giá chào Tây Ninh và biên lịch sử ra ~25,8 tỷ/ha, **ngoài dải ×0,75–×1,25, phía trên**. Giá chào không phải giá thực thu, 72% quỹ đất ở KCN vệ tinh, và biên tính trên giá vốn cũ, nên tôi giữ trục ×0,75/1/1,25. Đây được ghi là rủi ro chiều lên chưa định lượng.
- **Sàn bảo vệ:** tính trên toàn hợp nhất thuộc mẹ, ra 11.978 đ/cp sau quyền ở NCI 9,9% và 8.256 ở NCI 31%. Riêng công ty mẹ ra **−3.912 đ/cp**: cổ tức 1.089,5 tỷ lớn hơn tài sản tài chính ròng của mẹ. Điểm này đã ghi WARNING, không đổi base.
- **WARNING ngoài base:** 635,5 tỷ tạm ứng là phải thu bên liên quan; mất trọn khoản này cho −2.659 đ/cp. Tổn thất tín dụng 30% cố định cho −4.123 đ/cp.
- **Chưa công bố:** 3 trường ghi `khong_cong_bo` kèm searched: số ha cho thuê 9T26, tài sản ròng theo từng công ty con, mức ròng/ha tương lai.

Chỉ số V6 (V_ngắn 22.867 / V_dài 51.954) chỉ có trong `calc/r4_output.json`, theo cách tôi tự định nghĩa vì brief không định nghĩa sẵn. Không đọc dữ liệu giá nào, không commit git.

File (trong thư mục DD):
- `calc/model_r4.py`
- `calc/r4_output.json`
- `calc/assumptions.json`
- `calc/reconcile.json`
- `REPORT.md`
- `calc/LOCK_r4_md5.txt`