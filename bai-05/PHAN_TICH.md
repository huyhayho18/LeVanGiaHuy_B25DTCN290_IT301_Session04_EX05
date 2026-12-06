# Phân tích và thiết kế: lịch sử ví ZaloPay

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| Chức năng 1 — Xem số dư và khoản chi lớn nhất | Không nhập tham số trực tiếp (đọc danh sách giao dịch hiện tại `txs`) | `Số dư: <tiền> (tính bằng <đệ quy/vòng lặp>, <n> giao dịch)` và (khi `n <= 500` và có khoản `CHI`) `Khoản chi lớn nhất: <mã> <tiền>` | - `n > 500` (vd `20006` hoặc `100000` giao dịch): dùng `vòng lặp`, chạy nhanh < 2s, bỏ qua `largest_spend` đệ quy<br>- Không có khoản `CHI` hoặc list rỗng: `largest_spend` trả `None` |
| Chức năng 2 — Nạp hoặc chi | `kind_text: str` (`NAP`/`CHI`, không phân biệt hoa thường), `amount_text: str` (số nguyên dương) | `Đã ghi <mã>. Số dư: <tiền>` | - Loại sai: `Lỗi: Loại phải là NAP hoặc CHI`<br>- Số tiền sai (`0`, âm, thập phân, chữ, rỗng): `Lỗi: Số tiền phải là số nguyên dương`<br>- Chi vượt số dư: `Lỗi: Số dư không đủ: còn <tiền>` (chi đúng bằng số dư hợp lệ) |
| Chức năng 3 — Nạp lịch sử dài | Không cần tham số (thêm `20.000` giao dịch từ `make_big_txs(20000)`) | `Đã nạp lịch sử <tổng_số> giao dịch.` | - Khi `n > 500`, các lần xem số dư sau đó tự chuyển sang `vòng lặp` |
| Chức năng 4 — Đo đệ quy và vòng lặp | Kích thước `SIZES = (200, 400, 800)` và kiểm thử `5000` giao dịch | Bảng `n \| đệ quy (ms) \| vòng lặp (ms)` và kết quả thử `5000` giao dịch | - Bản đệ quy với `5000` giao dịch vượt giới hạn call stack $\rightarrow$ `Đệ quy với 5000 giao dịch: gặp RecursionError` |

## 2. Luồng chương trình

1. Khởi tạo `txs = make_txs()` và chạy vòng lặp `while True` trong `main()`.
2. Hiển thị menu qua `show_menu()` và đọc `choice` từ `input()`.
3. Nếu `choice` là `"1"` gọi `summary(txs)`; `"2"` đọc loại và số tiền, gọi `add_tx(...)` trong khối `try/except ValueError` để in `Lỗi: ...` mà không dừng chương trình; `"3"` nối thêm `make_big_txs(20000)` vào `txs`; `"4"` gọi `benchmark_menu()`; `"5"` in `"Đã đăng xuất ví. Tạm biệt!"` và thoát; các giá trị khác in `"Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5."`.

## 3. Call stack của net_rec

Hình call stack với 3 giao dịch:

Số khung cùng lúc với n giao dịch, bộ nhớ phụ: 
- Với n giao dịch, có tối đa n + 1 khung gọi (i = 0, 1, ..., n) trên call stack cùng lúc.
- Bộ nhớ phụ (kể cả call stack) của net_rec là $O(n)$ (không cắt list sao chép, nhưng giữ n + 1 khung gọi trên stack).

sys.getrecursionlimit() trên máy của bạn: 1000

## 4. Đệ quy và vòng lặp

Phiên bản Python, máy đo: 3.14

| n | Đệ quy (ms) | Vòng lặp (ms) |
|---|---|---|
| 200 | 3.455| 0.778
| 400 | 4.922| 1.179|
| 800 | 7.975| 1.717|

| Tiêu chí | Đệ quy | Vòng lặp |
|---|---|---|
| Thời gian | O(n), chậm hơn do chi phí gọi và trả về qua từng tầng| O(n), nhanh hơn nhờ duyệt tuần tự một lượt|
| Bộ nhớ phụ | O(n) trên call stack (n + 1 khung gọi)| O(1) (chỉ dùng vài biến tích lũy)|
| An toàn với lịch sử dài | Không an toàn khi n lớn (gây RecursionError với 5.000 hoặc 20.000 giao dịch)| An toàn với lịch sử dài (20.000–100.000 giao dịch), không phụ thuộc call stack|

Vì sao không tăng giới hạn đệ quy: sys.setrecursionlimit() chỉ nới ngưỡng đếm khung gọi của trình thông dịch Python chứ không tăng dung lượng ngăn xếp vật lý của luồng hệ điều hành; đặt quá cao cho lịch sử dài dễ gây tràn stack ở tầng hệ điều hành
