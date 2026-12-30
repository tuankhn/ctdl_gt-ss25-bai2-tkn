"""Theo dõi điện tiêu thụ theo ngày của khách hàng EVN: mảng cộng dồn cho câu hỏi theo khoảng, cửa sổ trượt cho k ngày liên tiếp."""


def make_usage():
    """Có sẵn. Số kWh tiêu thụ mỗi ngày trong 20 ngày của một hộ (ngày 1 là phần tử đầu)."""
    return [8, 7, 9, 12, 15, 14, 9, 8, 8, 11, 18, 21, 19, 10, 9, 7, 8, 16, 20, 17]


def check_int(text, low, high, name):
    """Có sẵn. Số nguyên từ low đến high; sai thì báo "<name> phải là số nguyên từ <low> đến <high>"."""
    t = text.strip()
    if not t.isdigit() or not low <= int(t) <= high:
        raise ValueError("%s phải là số nguyên từ %d đến %d" % (name, low, high))
    return int(t)


def build_prefix(usage):
    """Mảng cộng dồn có số 0 ở đầu."""
    prefix = [0]
    running_total = 0
    for amount in usage:
        running_total += amount
        prefix.append(running_total)
    return prefix


def usage_between(prefix, first, last):
    """Tổng kWh từ ngày first đến ngày last (từ 1, gồm cả hai đầu) bằng một phép trừ. first > last thì báo lỗi."""
    days = len(prefix) - 1
    if first > last or first < 1 or last > days:
        raise ValueError(f"Khoảng ngày không hợp lệ: {first} - {last}")
    return prefix[last] - prefix[first - 1]


def compare_previous(prefix, first, last):
    """So kỳ [first, last] với kỳ LIỀN TRƯỚC có cùng số ngày: trả (kWh kỳ này, kWh kỳ trước, chênh lệch); kỳ trước không đủ ngày thì trả (kWh kỳ này, None, None)."""
    days = len(prefix) - 1
    if first > last or first < 1 or last > days:
        raise ValueError(f"Khoảng ngày không hợp lệ: {first} - {last}")
    current_usage = prefix[last] - prefix[first - 1]
    period_length = last - first + 1
    prev_first = first - period_length
    if prev_first < 1:
        return (current_usage, None, None)
    prev_last = first - 1
    previous_usage = prefix[prev_last] - prefix[prev_first - 1]
    diff = current_usage - previous_usage
    return (current_usage, previous_usage, diff)


def peak_period(prefix, k):
    """k ngày liên tiếp dùng nhiều điện nhất: trả (ngày bắt đầu từ 1, tổng kWh); bằng nhau chọn kỳ SỚM nhất; k không hợp lệ trả None. Mỗi kỳ tính bằng một phép trừ trên prefix."""
    days = len(prefix) - 1
    if k < 1 or k > days:
        return None
    best_start = 1
    best_total = prefix[k] - prefix[0]
    for start in range(2, days - k + 2):
        total = prefix[start + k - 1] - prefix[start - 1]
        # Chỉ cập nhật khi lớn hơn hẳn để giữ kỳ sớm nhất nếu bằng nhau.
        if total > best_total:
            best_total = total
            best_start = start
    return (best_start, best_total)


def periods_over(prefix, k, limit):
    """Ngày bắt đầu (từ 1) của mọi kỳ k ngày liên tiếp có tổng kWh LỚN HƠN limit, tăng dần. k không hợp lệ trả list rỗng."""
    days = len(prefix) - 1
    if k < 1 or k > days:
        return []
    result = []
    for start in range(1, days - k + 2):
        total = prefix[start + k - 1] - prefix[start - 1]
        if total > limit:
            result.append(start)
    return result
