# Phân tích và thiết kế: kiểm tra voucher Lazada

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1 (Xem lô voucher) | Cách xem `str` (`"1"` hoặc `"2"`); nếu `"2"` nhập thêm `k` (`str` -> `int > 0`) | `1`: danh sách đánh số `1..n` kèm `"Tổng: <n> voucher, giá trị <tổng>k"`. `2`: `k` voucher mới nhất trước. | Lô trống: `"Lô voucher đang trống."`. `k` không nguyên dương: `"Lỗi: Số voucher phải là số nguyên dương"`. |
| 2 (Phát thêm voucher) | Mã `code_text: str`, giá trị `value_text: str` | `"Đã phát <MÃ> trị giá <giá_trị>k. Lô có <n> voucher."` (cho phép phát trùng mã) | Sai định dạng mã: `"Lỗi: Mã voucher phải có 8 ký tự chữ hoặc số, bắt đầu bằng LZ"`. Sai mệnh giá: `"Lỗi: Giá trị phải là 10, 20, 50 hoặc 100 (nghìn đồng)"` (lô giữ nguyên). |
| 3 (Kiểm tra mã trùng) | Chọn giải pháp `"1"` hoặc `"2"` | `"Mã trùng: <mã> (<k> lần), ..."` xếp tăng dần theo mã; lô gốc không đổi | Lô rỗng, 1 voucher hoặc không có trùng: `"Không có mã trùng."` |
| 4 (Đo so sánh) | Chọn `"4"` từ menu chính | Bảng thời gian chạy 2 giải pháp (ms) với `n = 1000, 2000, 4000` | Không có dữ liệu nhập từ người dùng. |
| 5 & Menu chính/phụ | Lựa chọn `str` | Chọn `"5"`: `"Đã khóa lô voucher. Tạm biệt!"` | Menu phụ sai: `"Lựa chọn không hợp lệ."`. Menu chính sai: `"Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5."` |

## 2. Luồng chương trình

```text
Khởi tạo vouchers = make_vouchers()
Lặp vô hạn:
    In menu chính (1..5), đọc choice
    Nếu choice == "1": chọn xem toàn bộ (in từng dòng + tổng) hoặc k gần nhất (kiểm tra k > 0 rồi duyệt ngược)
    Nếu choice == "2": đọc mã & mệnh giá -> gọi issue() trong try/except ValueError -> in thông báo phát thành công hoặc "Lỗi: ..."
    Nếu choice == "3": chọn giải pháp 1 hoặc 2 -> gọi find_duplicates_v1/v2 -> in danh sách mã trùng hoặc "Không có mã trùng."
    Nếu choice == "4": gọi benchmark((1000, 2000, 4000)) -> in bảng thời gian & tỉ lệ tăng
    Nếu choice == "5": in "Đã khóa lô voucher. Tạm biệt!" -> kết thúc
    Ngược lại: báo lựa chọn không hợp lệ (1-5)
```

## 3. Hai giải pháp tìm mã trùng

### Giải pháp 1: Dò tuần tự cả lô cho từng mã (`O(n²)`)
- **Ý tưởng:** Duyệt từng voucher; nếu mã chưa nằm trong `checked_codes` thì quét lại toàn bộ lô để đếm số lần xuất hiện. Nếu `count >= 2` thì lưu `(code, count)`, cuối cùng sắp xếp kết quả tăng dần theo mã.
- **Minh họa trên lô mẫu 7 mã:**
  `[LZ8K2Q1A, LZ3M9P0B, LZ8K2Q1A, LZ7T4R2C, LZ3M9P0B, LZ1X5W6D, LZ8K2Q1A]`
  - Xét `LZ8K2Q1A`: quét 7 phần tử -> đếm `3` -> lưu `('LZ8K2Q1A', 3)`.
  - Xét `LZ3M9P0B`: quét 7 phần tử -> đếm `2` -> lưu `('LZ3M9P0B', 2)`.
  - Bỏ qua `LZ8K2Q1A` (đã xét); `LZ7T4R2C` đếm `1`; bỏ qua `LZ3M9P0B`; `LZ1X5W6D` đếm `1`.
  - Sắp xếp kết quả: `[('LZ3M9P0B', 2), ('LZ8K2Q1A', 3)]`.
- **Mã giả:**
  ```text
  checked_codes = [], duplicates = []
  Cho mỗi v trong vouchers:
      Nếu v.code chưa có trong checked_codes:
          Thêm v.code vào checked_codes
          Đếm count số phần tử trong vouchers có mã == v.code
          Nếu count >= 2: thêm (v.code, count) vào duplicates
  Sắp xếp duplicates tăng dần -> trả về duplicates
  ```

### Giải pháp 2: Sắp xếp bản sao danh sách mã rồi đếm đoạn liên tiếp (`O(n log n)`)
- **Ý tưởng:** Trích danh sách các mã ra bản sao `codes` và sắp xếp tăng dần (`sorted`). Sau khi sắp xếp, mọi mã giống nhau đều nằm liền kề nhau; chỉ cần duyệt 1 lượt đếm độ dài từng đoạn mã liên tiếp trùng nhau.
- **Minh họa trên lô mẫu:**
  `codes` sau khi sắp xếp:
  `['LZ1X5W6D', 'LZ3M9P0B', 'LZ3M9P0B', 'LZ7T4R2C', 'LZ8K2Q1A', 'LZ8K2Q1A', 'LZ8K2Q1A']`
  -> Duyệt 1 lượt các cụm liền kề: `LZ1X5W6D (1)`, **`LZ3M9P0B (2)`**, `LZ7T4R2C (1)`, **`LZ8K2Q1A (3)`** -> thu ngay `[('LZ3M9P0B', 2), ('LZ8K2Q1A', 3)]` đã có sẵn thứ tự tăng dần.
- **Mã giả:**
  ```text
  Nếu len(vouchers) < 2: trả về []
  codes = sorted(lấy mã của từng voucher)
  Duyệt codes từ đầu đến cuối, đếm run_count của mã liên tiếp giống nhau:
      Mỗi khi đổi sang mã mới (hoặc hết mảng), nếu run_count >= 2 thì thêm (current_code, run_count)
  Trả về duplicates
  ```

## 4. So sánh

| Tiêu chí | Giải pháp 1 | Giải pháp 2 |
|---|---|---|
| Tốc độ (Big-O, số đo) | `O(n²)` — `n` gấp đôi thì thời gian tăng ~4 lần (`577.4 ms` ở `n = 4.000`) | `O(n log n)` — `n` gấp đôi thì thời gian chỉ tăng ~2 lần (`0.52 ms` ở `n = 4.000`) |
| Bộ nhớ phụ | `O(n)` (lưu `checked_codes` và `duplicates`) | `O(n)` (bản sao `codes` đã sắp xếp và `duplicates`) |
| Độ dễ đọc | Rất trực quan, sát cách đếm thủ công | Rõ ràng, chỉ thêm bước gom nhóm liên tiếp |
| Dễ bảo trì | Dễ viết nhưng khó mở rộng khi dữ liệu lớn | Cấu trúc chuẩn mực, không phụ thuộc kích thước lô |
| Phù hợp lô 200.000 mã | **Không phù hợp** (ước tính mất hơn 20 phút) | **Rất phù hợp** (xử lý 200.000 mã trong ~0,08 giây, dưới ngưỡng 2 giây rất xa) |

Phiên bản Python, máy đo: Python 3.13, Windows 11 (CPU Intel64)

| n | Giải pháp 1 (ms) | Giải pháp 2 (ms) |
|---|---|---|
| 1.000 | `33.9` | `0.13` |
| 2.000 | `121.6 (x3.6)` | `0.21 (x1.5)` |
| 4.000 | `577.4 (x4.7)` | `0.52 (x2.5)` |

Lựa chọn và lý do: Chọn **Giải pháp 2** cho lô thật 200.000 mã vì có độ phức tạp `O(n log n)` thay vì `O(n²)`: vừa giữ nguyên lô gốc, vừa tốn cùng bộ nhớ phụ `O(n)`, nhưng hoàn tất kiểm tra trước giờ mở bán chỉ trong chưa đầy `0,1 giây` thay vì hàng chục phút.
