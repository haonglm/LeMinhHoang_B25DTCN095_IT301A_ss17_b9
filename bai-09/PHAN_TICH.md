# Phân tích và thiết kế: bảng xếp hạng shop

## 1. Input / Output

| Phương thức | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `add` | `code`: `str` (mã shop)<br>`rating`: `int \| float` (điểm đánh giá 0 đến 5) | `"Đã thêm <MÃ>: <điểm> sao"` | - **Bẫy 1 (mã viết khác kiểu):** tự chuẩn hóa `.strip().upper()` rồi kiểm tra; sai dạng (`SL10`, `SL1A4`, `SL1001`) → `"Mã không hợp lệ: <MÃ>"`.<br>- **Bẫy 3 (điểm ngoài khoảng `[0, 5]` hoặc không phải số):** `"Điểm không hợp lệ: <điểm>"`.<br>- **Trùng mã đã có:** `"Shop đã có: <MÃ>"`.<br>- **Bẫy 2 (cùng điểm):** tự động chèn theo mã tăng dần. |
| `update` | `code`: `str`<br>`rating`: `int \| float` | `"Đã cập nhật <MÃ>: <điểm cũ> -> <điểm mới> sao"` | - **Bẫy 3 (điểm ngoài khoảng `[0, 5]`):** kiểm tra điểm trước → `"Điểm không hợp lệ: <điểm>"`.<br>- **Mã không tồn tại trong bảng:** `"Không có shop <MÃ>"`.<br>- **Bẫy 4 (đổi điểm làm đổi hạng):** xóa shop khỏi vị trí cũ rồi chèn lại vào vị trí mới; không bị trùng, số shop không đổi. |
| `top` | `k`: `int` (số lượng shop đầu bảng cần lấy) | `list[str]` gồm `k` dòng dạng `"<hạng>. <MÃ> <điểm> sao"` | - `k <= 0`: trả về `[]`.<br>- `k > len(_board)`: trả về toàn bộ bảng hiện có. |
| `rank_of` | `code`: `str` | `"<MÃ> đứng thứ <hạng>/<tổng số shop>"` | - **Bẫy 1 (mã có khoảng trắng/chữ thường):** tự chuẩn hóa trước khi tra.<br>- **Mã không tồn tại:** `"Không có shop <MÃ>"`. |

## 2. Thiết kế dữ liệu và hàm so sánh

- **Cấu trúc lưu trữ trong `SellerRanking`:**
  - `self._board`: `list[tuple[float, str]]` — lưu các cặp `(rating, code)` luôn ở trạng thái đã sắp xếp đúng thứ tự (không dùng `sort()`, `sorted()`, `insert()`).
  - `self._ratings`: `dict[str, float]` — ánh xạ `code -> rating` để kiểm tra "shop đã có chưa" và lấy điểm cũ khi `update` với độ phức tạp trung bình **`O(1)`**.

- **Hàm so sánh "cặp `a` đứng trước cặp `b`" (`_comes_before(a, b)`):**
  - **Bằng lời:** So sánh điểm đánh giá của hai shop trước; shop nào có **điểm cao hơn** thì đứng trước. Nếu hai shop có **cùng điểm**, so sánh mã shop theo thứ tự chuỗi (từ điển); shop nào có **mã nhỏ hơn** thì đứng trước.
  - **Bằng mã giả:**

```text
hàm _comes_before(a, b):
    rating_a, code_a = a
    rating_b, code_b = b
    nếu rating_a != rating_b:
        trả về (rating_a > rating_b)
    trả về (code_a < code_b)
```

## 3. Giải thuật `update` từng bước và lưu đồ

**Các bước thực hiện `update(code, rating)`:**
- **B1:** Kiểm tra `rating` có phải số thực/nguyên (không phải `bool`) nằm trong đoạn `[0, 5]` không. Nếu sai → trả về `"Điểm không hợp lệ: <rating>"`.
- **B2:** Chuẩn hóa mã shop: `norm_code = normalize(code)`.
- **B3:** Kiểm tra `norm_code` có trong `self._ratings` không. Nếu không → trả về `"Không có shop <norm_code>"`.
- **B4:** Lưu điểm cũ `old_rating = self._ratings[norm_code]`.
- **B5:** Duyệt `self._board` tìm và xóa phần tử có mã `norm_code` (`_remove_by_code`).
- **B6:** Cập nhật `self._ratings[norm_code] = rating`.
- **B7:** Chèn cặp mới `(rating, norm_code)` vào cuối `self._board`, sau đó dịch dần sang trái theo ý tưởng 1 lượt Insertion sort cho tới khi gặp phần tử không đứng sau nó (`_insert_sorted`).
- **B8:** Trả về `"Đã cập nhật <norm_code>: <old_rating> -> <rating> sao"`.

**Vì sao phải bỏ shop khỏi bảng trước khi chèn lại?**
Nếu không xóa bản ghi cũ trước khi chèn cặp `(rating mới, code)`, bảng sẽ tồn tại đồng thời **hai bản ghi** của cùng một shop (một với điểm cũ và một với điểm mới), làm sai lệch số lượng shop, thứ hạng của tất cả các shop phía sau và vi phạm yêu cầu của **Bẫy 4**.

**Lưu đồ (dạng văn bản):**

```text
[Bắt đầu update(code, rating)]
       │
       ▼
  Điểm hợp lệ? ──Không──► Trả về "Điểm không hợp lệ: ..."
       │ Có
       ▼
  Chuẩn hóa mã shop -> norm_code
       │
       ▼
  Có trong _ratings? ──Không──► Trả về "Không có shop ..."
       │ Có
       ▼
  Lưu old_rating -> Xóa khỏi _board -> Cập nhật _ratings
       │
       ▼
  Chèn (rating, norm_code) vào đúng vị trí trong _board
       │
       ▼
  Trả về "Đã cập nhật ... -> ... sao"
       │
       ▼
   [Kết thúc]
```

## 4. Chạy tay bảy lệnh `add`

| Lệnh | Thông báo | Bảng sau lệnh |
|---|---|---|
| 1. `add("SL101", 4.6)` | `"Đã thêm SL101: 4.6 sao"` | `[(4.6, "SL101")]` |
| 2. `add("SL102", 4.9)` | `"Đã thêm SL102: 4.9 sao"` | `[(4.9, "SL102"), (4.6, "SL101")]` |
| 3. `add(" sl103 ", 4.6)` | `"Đã thêm SL103: 4.6 sao"` | `[(4.9, "SL102"), (4.6, "SL101"), (4.6, "SL103")]` |
| 4. `add("SL1A4", 4.0)` | `"Mã không hợp lệ: SL1A4"` | *(Không đổi)* |
| 5. `add("SL104", 5.3)` | `"Điểm không hợp lệ: 5.3"` | *(Không đổi)* |
| 6. `add("SL101", 3.0)` | `"Shop đã có: SL101"` | *(Không đổi)* |
| 7. `add("SL105", 3.8)` | `"Đã thêm SL105: 3.8 sao"` | `[(4.9, "SL102"), (4.6, "SL101"), (4.6, "SL103"), (3.8, "SL105")]` |

## 5. Bộ dữ liệu thử

| Đầu vào | Kết quả mong đợi | Kết quả chạy thật |
|---|---|---|
| **Bẫy 1 (Mã viết khác kiểu):** `add(" sl103 ", 4.6)`, `add("SL10", 4.0)`, `add("SL1001", 4.0)` | `"Đã thêm SL103: 4.6 sao"`, `"Mã không hợp lệ: SL10"`, `"Mã không hợp lệ: SL1001"` | Đúng như mong đợi |
| **Bẫy 2 (Cùng điểm):** Thêm lần lượt `("SL109", 4.6)`, `("SL101", 4.6)`, `("SL105", 4.6)` | `top(3)` trả: `1. SL101 4.6 sao`, `2. SL105 4.6 sao`, `3. SL109 4.6 sao` | Đúng như mong đợi |
| **Bẫy 3 (Điểm ngoài khoảng):** `add("SL200", -0.5)`, `update("SL101", 7)` | `"Điểm không hợp lệ: -0.5"`, `"Điểm không hợp lệ: 7"`, bảng giữ nguyên | Đúng như mong đợi |
| **Bẫy 4 (Đổi hạng đầu/cuối):** `update("SL105", 4.95)` (từ cuối lên đầu bảng) | `"Đã cập nhật SL105: 3.8 -> 4.95 sao"`, `rank_of("SL105") = "SL105 đứng thứ 1/4"`, không trùng | Đúng như mong đợi |
| **Biên `top(k)`:** `top(0)`, `top(-2)`, `top(10)` (khi có 4 shop) | `[]`, `[]`, list đủ 4 dòng | Đúng như mong đợi |
| **Bẫy 5 (Dữ liệu lớn):** `1.000` shop và `2.000` lần cập nhật điểm | Chạy xong dưới 3 giây và bảng luôn đúng thứ tự | Đạt (độ phức tạp `O(n)` mỗi lần cập nhật) |

## 6. Độ phức tạp

Gọi `n` là số shop hiện có trong bảng xếp hạng.

| Phương thức | Thời gian | Bộ nhớ phụ |
|---|---|---|
| `add` | `O(n)` — kiểm tra trùng trong `_ratings` tốn `O(1)` trung bình, nhưng chèn phần tử vào đúng vị trí trong `_board` phải dịch chuyển tối đa `n` phần tử (như 1 lượt Insertion sort). | `O(1)` (chỉ thêm 1 cặp vào `_board` và 1 khóa vào `_ratings`). |
| `update` | `O(n)` — kiểm tra điểm và lấy điểm cũ trong `_ratings` tốn `O(1)`, xóa phần tử cũ `_remove_by_code` và chèn lại `_insert_sorted` đều tốn tối đa `O(n)`. | `O(1)`. |
| `top(k)` | `O(min(k, n))` — duyệt từ đầu bảng lấy tối đa `k` dòng đầu tiên. | `O(min(k, n))` để tạo danh sách chuỗi kết quả trả về. |
| `rank_of` | `O(n)` — kiểm tra tồn tại trong `_ratings` tốn `O(1)`, sau đó duyệt tuyến tính `_board` tìm vị trí của mã shop. | `O(1)`. |
