"""Nghiệp vụ lịch sử giao dịch ví ZaloPay của một người dùng.

Mỗi giao dịch là một list: [mã giao dịch, loại "NAP" hoặc "CHI", số tiền (đồng)]. Lịch sử xếp theo thời gian.
Số dư = tổng NAP - tổng CHI. Có hai cách cài: ĐỆ QUY (theo chỉ số, không cắt list) và VÒNG LẶP.
"""
import timeit

RECURSION_SAFE = 500           # lịch sử dài hơn mức này thì không dùng bản đệ quy
SAMPLE_TXS = [
    ["ZP001", "NAP", 500000], ["ZP002", "CHI", 45000], ["ZP003", "CHI", 120000],
    ["ZP004", "NAP", 200000], ["ZP005", "CHI", 89000], ["ZP006", "CHI", 35000],
]


def make_txs():
    """Có sẵn. Trả về bản sao lịch sử mẫu."""
    return [t[:] for t in SAMPLE_TXS]


def make_big_txs(n):
    """Có sẵn. Lịch sử giả lập n giao dịch."""
    return [[f"ZP{k}", "NAP" if k % 3 == 0 else "CHI", 1000 + k % 9 * 1000] for k in range(n)]


def money(amount):
    """Có sẵn. 411000 -> "411.000đ"."""
    return f"{amount:,}".replace(",", ".") + "đ"


def net_rec(txs, i=0):
    """Số dư của txs[i:]. Đệ quy theo chỉ số i (không cắt list), không vòng lặp."""
    if i >= len(txs):
        return 0
    _, tx_type, amount = txs[i]
    delta = amount if tx_type == "NAP" else -amount
    return delta + net_rec(txs, i + 1)


def net_loop(txs):
    """Số dư, viết bằng vòng lặp."""
    current_balance = 0
    for _, tx_type, amount in txs:
        if tx_type == "NAP":
            current_balance += amount
        else:
            current_balance -= amount
    return current_balance


def balance(txs):
    """Trả về bộ (số dư, "đệ quy" hoặc "vòng lặp"): dùng net_rec khi len(txs) <= RECURSION_SAFE, ngược lại dùng net_loop."""
    if len(txs) <= RECURSION_SAFE:
        return net_rec(txs), "đệ quy"
    return net_loop(txs), "vòng lặp"


def largest_spend(txs, i=0):
    """Khoản CHI lớn nhất trong txs[i:] (giao dịch, list) hoặc None; bằng nhau lấy khoản đứng trước.
    Đệ quy theo chỉ số, không vòng lặp, không max()."""
    if i >= len(txs):
        return None

    tx = txs[i]
    rest_best = largest_spend(txs, i + 1)
    current_spend = tx if tx[1] == "CHI" else None

    if current_spend is None:
        return rest_best
    if rest_best is None:
        return current_spend
    if current_spend[2] > rest_best[2]:
        return current_spend
    return rest_best


def add_tx(txs, kind_text, amount_text):
    """Ghi giao dịch vào cuối lịch sử, mã "ZP" + số thứ tự 3 chữ số; trả về giao dịch. Lỗi (lịch sử giữ nguyên):
    "Loại phải là NAP hoặc CHI", "Số tiền phải là số nguyên dương", "Số dư không đủ: còn <tiền>"."""
    normalized_kind = kind_text.strip().upper() if isinstance(kind_text, str) else ""
    if normalized_kind not in ("NAP", "CHI"):
        raise ValueError("Loại phải là NAP hoặc CHI")

    cleaned_amount = amount_text.strip() if isinstance(amount_text, str) else ""
    if not cleaned_amount.isdigit():
        raise ValueError("Số tiền phải là số nguyên dương")

    amount_value = int(cleaned_amount)
    if amount_value <= 0:
        raise ValueError("Số tiền phải là số nguyên dương")

    current_balance = net_loop(txs)
    if normalized_kind == "CHI" and amount_value > current_balance:
        raise ValueError(f"Số dư không đủ: còn {money(current_balance)}")

    next_code = f"ZP{len(txs) + 1:03d}"
    new_tx = [next_code, normalized_kind, amount_value]
    txs.append(new_tx)
    return new_tx


def benchmark(sizes, number=20):
    """Với từng n trong sizes, trên make_big_txs(n): đo bằng timeit một lần net_rec và net_loop (ms).
    Trả về list bộ (n, ms đệ quy, ms vòng lặp)."""
    rows = []
    for n in sizes:
        sample_data = make_big_txs(n)
        rec_sec = timeit.timeit(lambda: net_rec(sample_data), number=number)
        loop_sec = timeit.timeit(lambda: net_loop(sample_data), number=number)
        rows.append((n, rec_sec * 1000, loop_sec * 1000))
    return rows


def recursion_fails(n):
    """True nếu net_rec trên make_big_txs(n) gặp RecursionError, False nếu chạy được."""
    sample_data = make_big_txs(n)
    try:
        net_rec(sample_data)
        return False
    except RecursionError:
        return True