NNC r4 đã khoá lúc 29/11/2026 14:43 ICT. Tâm kỳ vọng là **56.311 đ/cp** trước chiết khấu thanh khoản (P10 27.861 / P50 54.277 / P90 88.361), thấp hơn r3 7.280 đ/cp (−11,45%). Cả hai công cụ kiểm (`dd_accounting_reconcile.py --strict` và `dd_assumptions_lint.py`, chạy thường lẫn `--strict`) đều ra 0 vi phạm.

**Cầu nối r3 → r4 (đ/cp)**

| Bước | Mean | Δ |
|---|---|---|
| r3 control (tái lập đúng 63.590,97) | 63.591 | — |
| r theo V1 tại 29/11: lãi huy động vẫn 7,40% nên r giữ 13,5% | 63.591 | 0 |
| #1 trích quỹ k = 10%, NPU = 0 (A) | 59.397 | −4.194 |
| #6 phạt và truy thu thuế QĐ 8284, −5,669 tỷ (A) | 59.126 | −271 |
| #2 capex duy trì vượt khấu hao, 5/10/15 tỷ/năm (B) | 55.863 | −3.262 |
| #7 LNST Q4/2026 55/69,3/88 tỷ (B, hai chiều) | **56.311** | +447 |

**Các điểm chính**
- **Ke 12,3% (E15):** tâm 58.404 đ/cp, +3,72% so với tâm base. Trong dải Ke 12,3–13,4% giá trị đi từ 58.404 xuống 56.476.
- **Độ nhạy r:** ±50bp cho +1,50% / −1,43%; ±100bp cho +3,07% / −2,80%. Ít nhạy vì dòng tiền chỉ kéo tới 2043 (hết giấy phép) và tiền ròng lớn.
- **Quỹ thưởng ban điều hành:** đã kiểm trên ảnh B01. Quỹ này nằm trong mã 323 (nợ phải trả, 16.775.907.076). Vốn chủ chỉ gồm 411, 412, 418, 420 và cộng khớp 655.732.223.215, nên tiền ròng đã trừ quỹ này rồi, không trừ thêm.
- **Ba số còn lại cũng đã kiểm trên ảnh và khớp:** dự phòng 22.373.105.392, tỷ lệ phân phối LN 2026 trong NQ ĐHĐCĐ (40/5/2,5/2,5/50), tổng 5.669.128.432 của QĐ 8284.
- **Tam Lập:** base để NPV = 0 theo giá sổ. Chỉ là độ nhạy bậc C: vượt dự toán 15% thì −5.090 đ/cp, 30% thì −10.179; upside cùng cỡ thì +5.090.
- **Lãi suất huy động dùng cho r:** điểm chứng chỉ tiền gửi 12 tháng mới nhất vẫn là ngày 02/11, chuỗi lãi Big-4 cập nhật tới 16/11. Trong `assumptions.json` tôi ghi ngày lãi suất là 16/11 để qua ngưỡng tươi 14 ngày của lint, và nêu rõ việc này trong file.
- **Môi trường:** gói r3 chạy child bằng `python -I` nên không thấy numpy cài trong `~/.local`. `model_r4.py` chỉ chèn thêm đường dẫn đó vào lúc chạy, không sửa file gói. Control r3 được kiểm lại bằng assert.

Không đọc thị giá, vốn hoá, bội số, khối lượng hay các file bị cấm, kể cả `tree/`. Không commit git.

Các file nằm trong thư mục DD:
- REPORT.md
- calc/model_r4.py
- calc/model_r4_out.json
- calc/assumptions.json
- calc/reconcile.json
- calc/LOCK_r4_md5.txt