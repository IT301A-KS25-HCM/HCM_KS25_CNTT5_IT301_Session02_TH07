"""Nghiệp vụ đối soát giao dịch cuối ngày giữa hệ thống cổng thanh toán VNPAY và sao kê ngân hàng.

Mỗi giao dịch là một list: [mã giao dịch, số tiền (đồng)]. Trong mỗi sổ, mã không trùng nhau;
thứ tự trong sổ là thứ tự ghi nhận, không xếp theo mã.
"""
import timeit

SAMPLE_SYSTEM = [["VP1001", 150000], ["VP1002", 2300000], ["VP1003", 89000], ["VP1005", 560000], ["VP1006", 1200000]]
SAMPLE_BANK = [["VP1006", 1200000], ["VP1001", 150000], ["VP1003", 98000], ["VP1004", 45000], ["VP1002", 2300000]]


def make_books():
    """Có sẵn. Trả về (bản sao sổ hệ thống, bản sao sao kê ngân hàng)."""
    return [tx[:] for tx in SAMPLE_SYSTEM], [tx[:] for tx in SAMPLE_BANK]


def make_big_books(n):
    """Có sẵn. Hai sổ giả lập khoảng n giao dịch, có vài giao dịch thiếu và lệch tiền, thứ tự xáo trộn."""
    system = [[f"VP{(k * 7919) % (n + 17):07d}", 10000 + k] for k in range(n)]
    bank = [[code, amount + (1 if k % 97 == 0 else 0)] for k, (code, amount) in enumerate(system) if k % 50]
    bank.reverse()
    return system, bank


def money(amount):
    """Có sẵn. 2300000 -> "2.300.000đ"."""
    return f"{amount:,}".replace(",", ".") + "đ"


def add_tx(book, code_text, amount_text):
    """Thêm giao dịch vào cuối sổ, trả về giao dịch. Lỗi (sổ giữ nguyên):
    "Mã giao dịch phải gồm VP và 4 chữ số trở lên", "Mã <MÃ> đã có trong sổ", "Số tiền phải là số nguyên dương"."""
    # Chuẩn hóa mã: bỏ khoảng trắng, viết hoa (" vp1005" -> "VP1005")
    code = str(code_text).strip().upper()
    digits = code[2:]
    if not (code.startswith("VP") and len(digits) >= 4 and digits.isdigit() and digits.isascii()):
        raise ValueError("Mã giao dịch phải gồm VP và 4 chữ số trở lên")
    # Mã không được trùng trong cùng một sổ: duyệt tuyến tính (chưa dùng dict/set)
    for existing_code, _amount in book:
        if existing_code == code:
            raise ValueError(f"Mã {code} đã có trong sổ")
    # Số tiền: chỉ gồm chữ số và > 0 (loại "0", "-1", "1.5", "")
    clean_amount = str(amount_text).strip()
    if not (clean_amount.isdigit() and clean_amount.isascii()) or int(clean_amount) <= 0:
        raise ValueError("Số tiền phải là số nguyên dương")
    # Mọi kiểm tra đã qua mới ghi vào sổ, nên lỗi thì sổ giữ nguyên
    new_tx = [code, int(clean_amount)]
    book.append(new_tx)
    return new_tx


def summary(book):
    """(số giao dịch, tổng tiền)."""
    total_amount = 0
    for _code, amount in book:
        total_amount += amount
    return (len(book), total_amount)


def find_amount(book, code):
    """Tìm tuyến tính mã code trong sổ; trả về số tiền, không có thì None. Dùng cho giải pháp 1."""
    for book_code, amount in book:
        if book_code == code:
            return amount
    return None


def reconcile_v1(system, bank):
    """Giải pháp 1. Trả về bộ (mã chỉ có ở hệ thống, mã chỉ có ở ngân hàng, list bộ (mã, tiền hệ thống, tiền ngân hàng)
    của các giao dịch lệch tiền); ba list đều xếp tăng dần theo mã; không làm đổi system, bank."""
    only_system, only_bank, mismatched = [], [], []
    # Với mỗi giao dịch hệ thống, tìm tuyến tính trong cả sổ ngân hàng: O(n * m)
    for code, system_amount in system:
        bank_amount = find_amount(bank, code)
        if bank_amount is None:
            only_system.append(code)
        elif bank_amount != system_amount:
            mismatched.append((code, system_amount, bank_amount))
    # Với mỗi giao dịch ngân hàng, tìm tuyến tính trong sổ hệ thống: O(m * n)
    for code, _bank_amount in bank:
        if find_amount(system, code) is None:
            only_bank.append(code)
    # sorted/sort chỉ sắp các list kết quả mới tạo, không đụng tới hai sổ
    only_system.sort()
    only_bank.sort()
    mismatched.sort()
    return (only_system, only_bank, mismatched)


def reconcile_v2(system, bank):
    """Giải pháp 2: cùng đầu ra với reconcile_v1, cách làm khác và nhanh hơn rõ rệt khi sổ lớn."""
    # Bước 1: sắp BẢN SAO của hai sổ theo mã, O(n log n + m log m); sổ gốc giữ nguyên thứ tự
    sorted_system = sorted(system, key=lambda tx: tx[0])
    sorted_bank = sorted(bank, key=lambda tx: tx[0])
    only_system, only_bank, mismatched = [], [], []
    # Bước 2: hai con trỏ đi song song trên hai list đã sắp, mỗi bước tiến ít nhất một con trỏ: O(n + m)
    i, j = 0, 0
    while i < len(sorted_system) and j < len(sorted_bank):
        system_code, system_amount = sorted_system[i]
        bank_code, bank_amount = sorted_bank[j]
        if system_code == bank_code:
            # Có ở cả hai sổ: chỉ ghi nhận nếu lệch tiền
            if system_amount != bank_amount:
                mismatched.append((system_code, system_amount, bank_amount))
            i += 1
            j += 1
        elif system_code < bank_code:
            # Mã nhỏ hơn mọi mã còn lại bên ngân hàng -> không thể có ở ngân hàng
            only_system.append(system_code)
            i += 1
        else:
            only_bank.append(bank_code)
            j += 1
    # Bước 3: phần còn dư của một sổ (kể cả khi sổ kia rỗng) đều thuộc nhóm "chỉ có ở"
    while i < len(sorted_system):
        only_system.append(sorted_system[i][0])
        i += 1
    while j < len(sorted_bank):
        only_bank.append(sorted_bank[j][0])
        j += 1
    # Duyệt theo thứ tự mã tăng dần nên ba list đã tự xếp tăng dần
    return (only_system, only_bank, mismatched)


def benchmark(sizes, number=1):
    """Với từng n trong sizes, trên make_big_books(n): đo bằng timeit thời gian một lần reconcile_v1 và reconcile_v2 (ms).
    Trả về list bộ (n, ms giải pháp 1, ms giải pháp 2)."""
    rows = []
    for size in sizes:
        system, bank = make_big_books(size)  # tạo dữ liệu ngoài phần đo
        v1_seconds = timeit.timeit(lambda: reconcile_v1(system, bank), number=number)
        v2_seconds = timeit.timeit(lambda: reconcile_v2(system, bank), number=number)
        # Tổng giây cho number lần -> mili giây cho một lần
        rows.append((size, v1_seconds * 1000 / number, v2_seconds * 1000 / number))
    return rows
