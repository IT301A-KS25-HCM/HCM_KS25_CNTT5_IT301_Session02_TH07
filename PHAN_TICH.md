# Phân tích và thiết kế: đối soát VNPAY

Dữ liệu: mỗi sổ là list các giao dịch `[mã, số tiền]`, mã không trùng trong cùng sổ, thứ tự là thứ tự ghi nhận. Gọi **n** = số giao dịch sổ hệ thống, **m** = số giao dịch sao kê ngân hàng.

Tách hai lớp:
- `doi_soat.py` — hàm nghiệp vụ, không `input()`/`print()`; dữ liệu sai thì `raise ValueError("<thông báo>")`. Không dùng `dict`, `set`, `collections`.
- `main.py` — menu: đọc phím, gọi hàm nghiệp vụ, bắt `ValueError` và in `Lỗi: <thông báo>`.

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Tóm tắt hai sổ | không | `Hệ thống: 5 giao dịch, tổng 4.299.000đ` và `Ngân hàng: 5 giao dịch, tổng 3.793.000đ` | Sổ rỗng → `0 giao dịch, tổng 0đ` |
| 2. Thêm giao dịch | menu phụ `1`/`2` (chuỗi); mã: chuỗi, bỏ khoảng trắng, không phân biệt hoa thường; số tiền: chuỗi → `int` | `Đã thêm VP1005 560.000đ. Sổ có 6 giao dịch.` — thêm vào cuối sổ đã chọn | Bẫy 3: `VP12`, `AB1234` → `Lỗi: Mã giao dịch phải gồm VP và 4 chữ số trở lên`; `VP1001` đã có trong sổ đó → `Lỗi: Mã VP1001 đã có trong sổ`; `0`, `-1`, `1.5`, rỗng → `Lỗi: Số tiền phải là số nguyên dương`. Lỗi thì sổ giữ nguyên. Bẫy 5: chọn sổ khác `1`/`2` → `Lựa chọn không hợp lệ.` |
| 3. Đối soát | menu phụ `1`/`2` (chuỗi) | Ba dòng, mã tăng dần: `Chỉ có ở hệ thống: VP1005` / `Chỉ có ở ngân hàng: VP1004` / `Lệch số tiền: VP1003 hệ thống 89.000đ, ngân hàng 98.000đ`. Nhiều mã cách nhau `, ` (nhóm lệch tiền cách nhau `; `) | Bẫy 1: hai sổ khác thứ tự vẫn ra đúng. Bẫy 2: một/cả hai sổ rỗng → mọi giao dịch sổ còn lại vào nhóm “chỉ có ở”, nhóm rỗng in `(không có)`. Bẫy 4: hai sổ giữ nguyên thứ tự sau đối soát. Bẫy 5: chọn khác `1`/`2` → `Lựa chọn không hợp lệ.` |
| 4. Đo so sánh | không | Bảng `n \| giải pháp 1 (ms) \| giải pháp 2 (ms)` với n = 1000, 2000, 4000; từ dòng 2 có `(xR)` = tỉ lệ so với n trước | — |
| 5. Thoát | không | `Đã lưu biên bản đối soát. Tạm biệt!` rồi kết thúc | — |
| Menu chính | chuỗi | Gọi chức năng 1–5 | Bẫy 5: `6`, `x`, rỗng → `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` rồi hỏi lại |

## 2. Luồng chương trình

```text
main():
    system, bank ← make_books()
    lặp mãi:
        show_menu(); choice ← input("Chọn chức năng (1-5): ").strip()
        "1": in summary(system), summary(bank) với money()
        "2": add_menu(system, bank)
        "3": reconcile_menu(system, bank)
        "4": benchmark_menu()
        "5": in "Đã lưu biên bản đối soát. Tạm biệt!"; dừng
        khác: in "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5."
        (mỗi vòng bọc try/except: lỗi bất ngờ chỉ in "Lỗi: ...", không dừng chương trình)

add_menu: in menu phụ chọn sổ → sai thì "Lựa chọn không hợp lệ."
          hỏi mã, số tiền → add_tx(book, mã, tiền) → in "Đã thêm ..." hoặc "Lỗi: ..."

add_tx(book, code_text, amount_text):        # kiểm tra hết rồi mới ghi
    code ← strip + upper; sai dạng VP + ≥4 chữ số → lỗi mã
    duyệt book, gặp mã trùng → lỗi "Mã <MÃ> đã có trong sổ"
    tiền không toàn chữ số hoặc ≤ 0 → lỗi số tiền
    book.append([code, int(tiền)])

reconcile_menu: in menu phụ chọn giải pháp → print_result(reconcile_v1 / v2) hoặc "Lựa chọn không hợp lệ."
print_result: mỗi nhóm rỗng in "(không có)"

benchmark(sizes, number): với mỗi n: (system, bank) ← make_big_books(n) (ngoài phần đo)
    ms1 ← timeit(reconcile_v1) / number × 1000; ms2 ← timeit(reconcile_v2) / number × 1000
benchmark_menu: in bảng, tỉ lệ = ms(n) / ms(n trước)
```

## 3. Hai giải pháp đối soát

Dữ liệu mẫu:

```text
Hệ thống : VP1001 150.000 | VP1002 2.300.000 | VP1003 89.000 | VP1005 560.000 | VP1006 1.200.000
Ngân hàng: VP1006 1.200.000 | VP1001 150.000 | VP1003 98.000 | VP1004 45.000 | VP1002 2.300.000
```

### Giải pháp 1 — Tìm tuyến tính (so từng giao dịch với cả sổ kia)

**Ý tưởng:** với mỗi giao dịch hệ thống, quét toàn bộ sổ ngân hàng để tìm cùng mã: không thấy → “chỉ có ở hệ thống”; thấy mà tiền khác → “lệch tiền”. Làm ngược lại với từng giao dịch ngân hàng để tìm “chỉ có ở ngân hàng”. Cuối cùng sắp ba list kết quả theo mã.

**Minh họa:**

```text
VP1001 → quét ngân hàng: VP1006 ✗, VP1001 ✓ (150.000 = 150.000)         → khớp
VP1002 → quét: VP1006 ✗, VP1001 ✗, VP1003 ✗, VP1004 ✗, VP1002 ✓          → khớp
VP1003 → quét: VP1006 ✗, VP1001 ✗, VP1003 ✓ (89.000 ≠ 98.000)            → lệch tiền
VP1005 → quét hết 5 giao dịch, không thấy                                → chỉ có ở hệ thống
VP1006 → quét: VP1006 ✓                                                  → khớp
Chiều ngược: VP1004 quét hết sổ hệ thống, không thấy                     → chỉ có ở ngân hàng
```

**Mã giả:**

```text
reconcile_v1(system, bank):
    only_system, only_bank, mismatched ← [], [], []
    với (code, s_amt) trong system:
        b_amt ← find_amount(bank, code)          # duyệt tuyến tính, O(m)
        nếu b_amt = None: only_system.append(code)
        ngược lại nếu b_amt ≠ s_amt: mismatched.append((code, s_amt, b_amt))
    với (code, _) trong bank:
        nếu find_amount(system, code) = None: only_bank.append(code)   # O(n)
    sắp ba list kết quả theo mã; trả về
```

### Giải pháp 2 — Sắp xếp bản sao + hai con trỏ (trộn)

**Ý tưởng:** tạo **bản sao** hai sổ đã sắp theo mã bằng `sorted()` (sổ gốc không đổi). Đặt hai con trỏ `i`, `j` ở đầu hai list và so mã:
- bằng nhau → có ở cả hai, so tiền; tiến cả hai con trỏ;
- mã hệ thống nhỏ hơn → mã này không thể xuất hiện ở phần còn lại của ngân hàng (vì đã sắp tăng) → “chỉ có ở hệ thống”, tiến `i`;
- mã ngân hàng nhỏ hơn → “chỉ có ở ngân hàng”, tiến `j`.
Khi một list hết, phần còn lại của list kia đều là “chỉ có ở” (xử lý luôn trường hợp sổ rỗng). Vì duyệt theo mã tăng dần nên kết quả tự xếp tăng dần.

**Minh họa:**

```text
Sau sắp:  S = 1001 1002 1003 1005 1006        B = 1001 1002 1003 1004 1006
i→1001 j→1001  bằng, tiền khớp                 → i++, j++
i→1002 j→1002  bằng, tiền khớp                 → i++, j++
i→1003 j→1003  bằng, 89.000 ≠ 98.000           → lệch tiền; i++, j++
i→1005 j→1004  1004 < 1005                     → VP1004 chỉ có ở ngân hàng; j++
i→1005 j→1006  1005 < 1006                     → VP1005 chỉ có ở hệ thống; i++
i→1006 j→1006  bằng, tiền khớp                 → i++, j++ → hết cả hai
```

Chỉ 6 bước so sánh, so với khoảng 5×5 + 5×5 bước của giải pháp 1.

**Mã giả:**

```text
reconcile_v2(system, bank):
    S ← sorted(system theo mã); B ← sorted(bank theo mã)     # bản sao, O(n log n + m log m)
    i, j ← 0, 0
    trong khi i < |S| và j < |B|:                            # O(n + m)
        nếu S[i].mã = B[j].mã:
            nếu tiền khác: mismatched.append((mã, S[i].tiền, B[j].tiền))
            i++, j++
        ngược lại nếu S[i].mã < B[j].mã: only_system.append(S[i].mã); i++
        ngược lại: only_bank.append(B[j].mã); j++
    phần còn lại của S → only_system; phần còn lại của B → only_bank
    trả về (only_system, only_bank, mismatched)
```

(Một giải pháp thứ ba nhanh hơn nữa là dùng bảng băm `dict`, O(n + m), nhưng đề chưa cho dùng; sẽ so sánh ở buổi bảng băm.)

## 4. So sánh

| Tiêu chí | Giải pháp 1 (tìm tuyến tính) | Giải pháp 2 (sắp xếp + hai con trỏ) |
|---|---|---|
| Tốc độ (Big-O, số đo) | O(n·m) ≈ O(n²) khi hai sổ cỡ nhau (+ sắp kết quả). n gấp đôi → thời gian ~**x4** (đo: x4.0–x4.6). n = 4000: ~370–394 ms; n = 20.000: ~9,9 s; ước tính n = 100.000 cỡ **4 phút** | O(n log n + m log m) cho sắp xếp + O(n + m) cho trộn. n gấp đôi → ~**x2** (đo dao động x1.6–x2.8 vì số đo quá nhỏ). n = 4000: ~2–3 ms; n = 100.000: ~**0,13 s** (giới hạn 2 s) |
| Bộ nhớ phụ | O(1) ngoài ba list kết quả (chỉ vài biến chạy) | O(n + m): hai bản sao đã sắp (chỉ chép tham chiếu tới các giao dịch, không chép giao dịch) + list kết quả |
| Độ dễ đọc | Rất dễ: đúng cách người làm tay “cầm từng phiếu dò cả sổ kia” | Cần hiểu kỹ thuật hai con trỏ và lý do “mã nhỏ hơn thì chắc chắn không có ở bên kia” |
| Dễ bảo trì | Dễ sửa, ít điều kiện biên; nhưng phải duyệt hai chiều riêng | Nhiều nhánh và vòng xử lý phần dư; sửa sai một con trỏ dễ gây lỗi bỏ sót. Bù lại có bộ kiểm tra 200 bộ ngẫu nhiên so với giải pháp 1 làm “chuẩn” |
| Phù hợp ngày sale (>100.000 giao dịch) | **Không phù hợp**: hàng phút, vượt giờ chốt sổ; chỉ ổn với vài nghìn giao dịch | **Phù hợp**: dưới 1 giây với 100.000 giao dịch, tăng gần tuyến tính khi số giao dịch tăng |

Phiên bản Python, máy đo: **Python 3.13.18**, Linux, Intel Xeon 2.30 GHz; `timeit` với `number=1`. Chạy chức năng 4 ba lần liên tiếp:

| n | Giải pháp 1 (ms) — lần 1 / 2 / 3 | Giải pháp 2 (ms) — lần 1 / 2 / 3 |
|---|---|---|
| 1.000 | 21.3 / 23.1 / 21.3 | 0.4 / 0.6 / 0.4 |
| 2.000 | 99.2 (x4.6) / 91.6 (x4.0) / 89.4 (x4.2) | 1.6 (x4.1) / 0.9 (x1.6) / 1.1 (x2.8) |
| 4.000 | 394.1 (x4.0) / 370.4 (x4.0) / 391.5 (x4.4) | 3.0 (x1.9) / 2.2 (x2.4) / 2.0 (x1.7) |

Đo thêm: giải pháp 1 với n = 20.000 mất ~9,9 s; giải pháp 2 với n = 100.000 mất ~134 ms.

Nhận xét số đo:
- Giải pháp 1 ổn định ở **x4** khi n gấp đôi → khớp O(n²).
- Giải pháp 2 trung bình khoảng **x2** → khớp O(n log n) (log n tăng rất chậm nên gần tuyến tính). Tỉ lệ của giải pháp 2 dao động mạnh (x1.6 đến x4.1) vì mỗi lần đo chỉ vài phần nghìn giây, nhiễu hệ thống (bộ thu gom rác, tiến trình khác, bộ nhớ đệm) chiếm tỉ trọng lớn; vì vậy phải chạy nhiều lần và nhìn xu hướng chung, không kết luận từ một lần.
- Ở n = 4000, giải pháp 2 nhanh hơn khoảng **150 lần**; khoảng cách này còn tăng khi n lớn.

Lựa chọn và lý do:

**Chọn giải pháp 2 cho ngày sale.** Với hơn 100.000 giao dịch, giải pháp 1 cần khoảng 10¹⁰ phép so sánh (ước tính vài phút, và tăng gấp 4 mỗi khi lượng giao dịch tăng gấp đôi), đúng là nguyên nhân quy trình kéo dài quá giờ chốt sổ. Giải pháp 2 xử lý 100.000 giao dịch trong khoảng 0,13 giây, trả cùng kết quả (đã kiểm tra trên 200 bộ dữ liệu ngẫu nhiên) và không làm đổi thứ tự sổ gốc nhờ chỉ sắp bản sao. Cái giá là bộ nhớ phụ O(n + m) cho hai bản sao: với 100.000 giao dịch chỉ cỡ vài MB, hoàn toàn chấp nhận được. Giải pháp 1 vẫn được giữ lại làm bản đối chiếu khi kiểm thử vì nó đơn giản, dễ tin là đúng.
