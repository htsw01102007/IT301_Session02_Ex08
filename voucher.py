"""Nghiệp vụ kiểm tra mã voucher phát trùng trong một đợt khuyến mãi của Lazada.

Mỗi voucher là một list: [mã voucher, giá trị (nghìn đồng)]. Voucher được phát từ nhiều máy chủ nên một mã có thể bị phát nhiều lần.
"""
import timeit

SAMPLE_VOUCHERS = [
    ["LZ8K2Q1A", 50], ["LZ3M9P0B", 20], ["LZ8K2Q1A", 50], ["LZ7T4R2C", 100],
    ["LZ3M9P0B", 20], ["LZ1X5W6D", 10], ["LZ8K2Q1A", 50],
]
VALUES = (10, 20, 50, 100)


def make_vouchers():
    """Có sẵn. Trả về bản sao lô voucher mẫu."""
    return [v[:] for v in SAMPLE_VOUCHERS]


def make_big_vouchers(n):
    """Có sẵn. Lô giả lập n voucher, khoảng 1% số mã bị phát trùng."""
    return [[f"LZ{(k * 7919) % (n - n // 100):06d}", 10] for k in range(n)]


def issue(vouchers, code_text, value_text):
    """Phát thêm một voucher vào cuối lô (mã trùng vẫn được phát), trả về voucher. Lỗi (lô giữ nguyên):
    "Mã voucher phải có 8 ký tự chữ hoặc số, bắt đầu bằng LZ", "Giá trị phải là 10, 20, 50 hoặc 100 (nghìn đồng)"."""
    code = code_text.strip().upper()
    if len(code) != 8 or not code.startswith("LZ") or not (code.isascii() and code.isalnum()):
        raise ValueError("Mã voucher phải có 8 ký tự chữ hoặc số, bắt đầu bằng LZ")

    try:
        value = int(value_text.strip())
    except ValueError:
        raise ValueError("Giá trị phải là 10, 20, 50 hoặc 100 (nghìn đồng)")
    if value not in VALUES:
        raise ValueError("Giá trị phải là 10, 20, 50 hoặc 100 (nghìn đồng)")

    new_voucher = [code, value]
    vouchers.append(new_voucher)
    return new_voucher


def total_value(vouchers):
    """Tổng giá trị lô (nghìn đồng)."""
    total = 0
    for voucher in vouchers:
        total += voucher[1]
    return total


def find_duplicates_v1(vouchers):
    """Giải pháp 1. List bộ (mã, số lần xuất hiện) của các mã xuất hiện từ 2 lần, xếp tăng dần theo mã;
    không làm đổi vouchers."""
    # Dò tuần tự cả lô cho từng mã chưa xét -> thời gian O(n^2), bộ nhớ phụ O(n).
    checked_codes = []
    duplicates = []
    for voucher in vouchers:
        code = voucher[0]
        if code in checked_codes:
            continue
        checked_codes.append(code)
        count = 0
        for item in vouchers:
            if item[0] == code:
                count += 1
        if count >= 2:
            duplicates.append((code, count))
    duplicates.sort()
    return duplicates


def find_duplicates_v2(vouchers):
    """Giải pháp 2: cùng đầu ra với giải pháp 1, cách làm khác và nhanh hơn rõ rệt khi lô lớn."""
    # Tạo bản sao danh sách mã rồi sắp xếp O(n log n), sau đó duyệt 1 lượt đếm đoạn liên tiếp trùng nhau.
    if len(vouchers) < 2:
        return []
    codes = sorted(voucher[0] for voucher in vouchers)
    duplicates = []
    current_code = codes[0]
    run_count = 1
    for i in range(1, len(codes)):
        if codes[i] == current_code:
            run_count += 1
        else:
            if run_count >= 2:
                duplicates.append((current_code, run_count))
            current_code = codes[i]
            run_count = 1
    if run_count >= 2:
        duplicates.append((current_code, run_count))
    return duplicates


def benchmark(sizes, number=1):
    """Với từng n trong sizes, trên make_big_vouchers(n): đo bằng timeit một lần mỗi giải pháp (ms).
    Trả về list bộ (n, ms giải pháp 1, ms giải pháp 2)."""
    rows = []
    for n in sizes:
        big_vouchers = make_big_vouchers(n)
        ms_v1 = (timeit.timeit(lambda: find_duplicates_v1(big_vouchers), number=number) / number) * 1000
        ms_v2 = (timeit.timeit(lambda: find_duplicates_v2(big_vouchers), number=number) / number) * 1000
        rows.append((n, ms_v1, ms_v2))
    return rows
