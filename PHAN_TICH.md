# Phân tích và thiết kế: điện tiêu thụ theo ngày EVN

## 1. Input / Output

Với dữ liệu mẫu `make_usage()` có `n = 20` ngày (đánh số từ `1` đến `20`).

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem chỉ số từng ngày | Không nhập thêm (chọn `1`) | In 20 dòng `Ngày <i>: <kWh> kWh`, cuối cùng `Có <n> ngày, tổng <t> kWh` | Không có bẫy dữ liệu đầu vào |
| 2. Tổng điện trong khoảng ngày | `first`, `last` (chuỗi -> số nguyên `1..n`) | `Ngày <a> đến <b>: <t> kWh` | Sai kiểu/ngoài miền: `Lỗi: Ngày phải là số nguyên từ 1 đến <n>`. `a > b`: `Lỗi: Khoảng ngày không hợp lệ: <a> - <b>`. Với dữ liệu lớn (`300.000` ngày): vẫn chỉ 1 phép trừ (`O(1)`) |
| 3. So với kỳ liền trước | `first`, `last` (chuỗi -> số nguyên `1..n`) | `Ngày <a> đến <b>: <t> kWh, kỳ trước <p> kWh, chênh <+d hoặc -d> kWh` | Bẫy 1 (kỳ trước không đủ ngày, vd `3..5`): `Ngày <a> đến <b>: <t> kWh, chưa đủ dữ liệu kỳ trước`. Bẫy 1 (vừa đủ, vd `4..6`): in đủ kỳ trước `1..3`. Bẫy 2 (dấu): tăng `+31`, giảm `-1`, bằng nhau `+0`. `a > b`: `Lỗi: Khoảng ngày không hợp lệ: <a> - <b>`. Ngày sai: `Lỗi: Ngày phải là số nguyên từ 1 đến <n>` |
| 4. Kỳ dùng nhiều điện nhất | `k` (chuỗi -> số nguyên `1..n`) | `Kỳ <k> ngày dùng nhiều nhất: ngày <s> đến <e>, <t> kWh` | Bẫy 3: bằng nhau chọn kỳ sớm nhất (dùng `>`). Bẫy 4: `k = n` cho 1 kỳ (`1..n`); ở tầng hàm `k < 1` hoặc `k > n` trả `None`. Ở CLI: `Lỗi: Số ngày phải là số nguyên từ 1 đến <n>`. Bẫy 5: 300.000 ngày, `k = 100.000` xong trong `< 2s` |
| 5. Các kỳ vượt ngưỡng | `k` (`1..n`), `limit` (`0..1000000`) | Có kết quả: `Có <m> kỳ <k> ngày vượt <ngưỡng> kWh, bắt đầu từ ngày: <các ngày>`. Không có: `Không có kỳ <k> ngày nào vượt <ngưỡng> kWh` | Bẫy 3: vượt là **lớn hơn hẳn** (`>`), vd kỳ bắt đầu ngày 10 tổng đúng `50` không vượt ngưỡng `50`. Bẫy 4: `k` sai ở hàm trả `[]`. Ở CLI: `Lỗi: Số ngày phải là số nguyên từ 1 đến <n>`, `Lỗi: Ngưỡng phải là số nguyên từ 0 đến 1000000` |
| 6. Thoát | Chọn `6` | `Tạm biệt!` và kết thúc vòng lặp | Nhập lựa chọn menu khác `1..6`: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.` |

## 2. Luồng chương trình

1. Khởi tạo dữ liệu `usage = make_usage()`.
2. Dựng mảng cộng dồn **một lần duy nhất**: `prefix = build_prefix(usage)`.
3. Gán `days = len(usage)`.
4. Lặp vô hạn (`while True`):
   - In menu chính bằng `show_menu()`.
   - Đọc `choice = input("Chọn chức năng (1-6): ").strip()`.
   - Nếu `choice == "6"`: in `Tạm biệt!` rồi `break`.
   - Trong khối `try ... except ValueError as error`:
     - Nhánh `"1"`: duyệt `usage` in từng ngày, sau đó in `Có {days} ngày, tổng {prefix[-1]} kWh`.
     - Nhánh `"2"`: gọi `ask_range(days)` -> `usage_between(prefix, first, last)` -> in kết quả.
     - Nhánh `"3"`: gọi `ask_range(days)` -> `compare_previous(prefix, first, last)` -> nếu `previous is None` in thông báo chưa đủ dữ liệu, ngược lại in kèm `diff:+d`.
     - Nhánh `"4"`: nhập `k` qua `check_int(..., 1, days, "Số ngày")` -> `peak_period(prefix, k)` -> tính `end = start + k - 1` -> in kết quả.
     - Nhánh `"5"`: nhập `k` qua `check_int` và `limit` qua `check_int(..., 0, 1000000, "Ngưỡng")` -> `periods_over(prefix, k, limit)` -> in danh sách ngày hoặc thông báo không có.
     - Nhánh khác: in `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.`
   - Nếu bắt được `ValueError`: in `Lỗi: {error}` và quay lại menu (không dừng chương trình).

## 3. Mảng cộng dồn; công thức một kỳ và kỳ liền trước; chạy tay

### Bảng mảng cộng dồn cho 20 ngày mẫu

Với `prefix[0] = 0` và `prefix[i] = prefix[i - 1] + usage[i - 1]` (với `i = 1..20`):

| Ngày `i` | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 | 16 | 17 | 18 | 19 | 20 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `usage[i-1]` (kWh) | - | 8 | 7 | 9 | 12 | 15 | 14 | 9 | 8 | 8 | 11 | 18 | 21 | 19 | 10 | 9 | 7 | 8 | 16 | 20 | 17 |
| `prefix[i]` (kWh) | 0 | 8 | 15 | 24 | 36 | 51 | 65 | 74 | 82 | 90 | 101 | 119 | 140 | 159 | 169 | 178 | 185 | 193 | 209 | 229 | 246 |

### Công thức tổng một kỳ `[first, last]` (đánh số từ 1, gồm cả hai đầu)

$$T(\text{first}, \text{last}) = \text{prefix}[\text{last}] - \text{prefix}[\text{first} - 1]$$

### Công thức hai ô của kỳ liền trước và điều kiện "đủ ngày"

- Độ dài kỳ: `length = last - first + 1`.
- Kỳ liền trước kết thúc ngay trước `first`: `prev_last = first - 1`.
- Ngày bắt đầu kỳ liền trước: `prev_first = first - length = 2 * first - last - 1`.
- Điều kiện **đủ ngày**: `prev_first >= 1` (tương đương `first - 1 >= length`, tức `prev_first - 1 >= 0`).
- Nếu đủ ngày, tổng kỳ liền trước là:

$$P = \text{prefix}[\text{prev\_last}] - \text{prefix}[\text{prev\_first} - 1] = \text{prefix}[\text{first} - 1] - \text{prefix}[\text{first} - 1 - \text{length}]$$

- Độ chênh lệch: `diff = T - P`.

### Chạy tay

| Kỳ `[first, last]` | `length` | Tổng kỳ này `prefix[last] - prefix[first-1]` | `prev_first = first - length` | Đủ ngày? | Tổng kỳ trước `prefix[prev_last] - prefix[prev_first-1]` | Chênh lệch |
|---|---|---|---|---|---|---|
| `[4, 6]` (Bẫy 1 — vừa đủ) | `3` | `prefix[6] - prefix[3] = 65 - 24 = 41` | `4 - 3 = 1 >= 1` | Có (vừa đủ ngày `1..3`) | `prefix[3] - prefix[0] = 24 - 0 = 24` | `41 - 24 = +17` |
| `[3, 5]` (Bẫy 1 — không đủ) | `3` | `prefix[5] - prefix[2] = 51 - 15 = 36` | `3 - 3 = 0 < 1` | Không (cần "ngày 0") | `None` | `None` |
| `[11, 13]` | `3` | `prefix[13] - prefix[10] = 159 - 101 = 58` | `11 - 3 = 8 >= 1` | Có (ngày `8..10`) | `prefix[10] - prefix[7] = 101 - 74 = 27` | `58 - 27 = +31` |
| `[2, 2]` (Bẫy 2 — giảm) | `1` | `prefix[2] - prefix[1] = 15 - 8 = 7` | `2 - 1 = 1 >= 1` | Có (ngày `1..1`) | `prefix[1] - prefix[0] = 8 - 0 = 8` | `7 - 8 = -1` |

## 4. Kỳ k ngày: hai ô, phạm vi của ngày bắt đầu, số kỳ

- Với một kỳ dài `k` ngày bắt đầu ở ngày `s` (tính từ 1), ngày kết thúc là:
  $$e = s + k - 1$$
- Hai ô dùng để tính tổng kỳ trên `prefix`:
  $$\text{total}(s) = \text{prefix}[s + k - 1] - \text{prefix}[s - 1]$$
- Phạm vi hợp lệ của `s`: từ `1` đến `n - k + 1` (vì cần `e <= n`, tức `s + k - 1 <= n`).
- Số kỳ `k` ngày liên tiếp:
  $$\text{so\_ky} = n - k + 1$$
  - Ví dụ với `n = 20, k = 3`: `s` chạy từ `1` đến `18`, có `18` kỳ.
  - Ví dụ với `n = 20, k = 20`: `s` chỉ nhận `1`, có đúng `1` kỳ.

## 5. Cửa sổ trượt so với mảng cộng dồn; Big-O

### So sánh hai cách làm Chức năng 4 (khi đã có mảng `usage` dài `n`)

| Tiêu chí | Cửa sổ trượt cộng trừ (trên `usage`) | Phép trừ trên mảng cộng dồn (`prefix`) |
|---|---|---|
| Cách tính tổng mỗi kỳ | Kỳ đầu cộng `k` phần tử; mỗi bước dịch phải cộng `usage[i]` và trừ `usage[i - k]` | `prefix[s + k - 1] - prefix[s - 1]` |
| Số phép tính | `k - 1` phép cộng + `2 * (n - k)` phép cộng/trừ $\approx 2n - k$ | `n - k + 1` phép trừ (nếu không tính bước dựng `prefix` 1 lần dùng chung) |
| Bộ nhớ phụ | `O(1)` (chỉ vài biến lưu tổng cửa sổ, vị trí max) | `O(n)` cho mảng `prefix` (đã dựng 1 lần cho cả chương trình) |
| Ưu thế | Không cần lưu thêm mảng `prefix` nếu chỉ chạy duy nhất chức năng 4 | Tái sử dụng chung với chức năng 2, 3, 5; mỗi kỳ luôn chỉ 1 phép trừ |

### Độ phức tạp Big-O từng chức năng (cách cũ vs cách mới)

Với `n` là số ngày dữ liệu, `k` là độ dài kỳ:

| Chức năng | Cách cũ (cộng lại từng ngày mỗi lần hỏi) | Cách mới (dựng `prefix` 1 lần) |
|---|---|---|
| Tiền xử lý (`build_prefix`) | Không có — `O(1)` | `O(n)` thời gian, `O(n)` bộ nhớ (chạy 1 lần) |
| 1. Xem chỉ số từng ngày | `O(n)` | `O(n)` |
| 2. Tổng trong khoảng (`usage_between`) | `O(n)` mỗi truy vấn | `O(1)` mỗi truy vấn |
| 3. So với kỳ liền trước (`compare_previous`) | `O(n)` mỗi truy vấn | `O(1)` mỗi truy vấn |
| 4. Kỳ `k` ngày nhiều nhất (`peak_period`) | `O((n - k + 1) * k)` (xấu nhất `O(n^2)`) | `O(n - k + 1) = O(n)` |
| 5. Các kỳ vượt ngưỡng (`periods_over`) | `O((n - k + 1) * k)` (xấu nhất `O(n^2)`) | `O(n - k + 1) = O(n)` |
