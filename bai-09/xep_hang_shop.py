"""Bảng xếp hạng shop theo điểm đánh giá trên Lazada."""


def normalize(code):
    """Có sẵn. Bỏ khoảng trắng hai đầu, đổi sang chữ hoa."""
    return code.strip().upper()


def is_valid_code(code):
    """Có sẵn. Mã shop hợp lệ: SL và đúng 3 chữ số, ví dụ SL101."""
    return len(code) == 5 and code[:2] == "SL" and code[2:].isdigit()


def _comes_before(a, b):
    """Trả về True nếu shop a = (rating_a, code_a) đứng trước shop b = (rating_b, code_b).
    Quy tắc: điểm cao đứng trước; cùng điểm thì mã nhỏ hơn đứng trước.
    """
    rating_a, code_a = a
    rating_b, code_b = b
    if rating_a != rating_b:
        return rating_a > rating_b
    return code_a < code_b


def _is_valid_rating(rating):
    """Kiểm tra điểm đánh giá là số trong đoạn [0, 5]."""
    return isinstance(rating, (int, float)) and not isinstance(rating, bool) and 0 <= rating <= 5


class SellerRanking:
    def __init__(self):
        # _board: list các tuple (rating, code) luôn được giữ ở trạng thái đã xếp
        self._board = []
        # _ratings: dict ánh xạ code -> rating để kiểm tra tồn tại và lấy điểm cũ trong O(1)
        self._ratings = {}

    def _insert_sorted(self, item):
        """Chèn item = (rating, code) vào đúng vị trí trong self._board theo ý tưởng Insertion sort (không dùng insert())."""
        self._board.append(item)
        i = len(self._board) - 1
        while i > 0 and _comes_before(item, self._board[i - 1]):
            self._board[i] = self._board[i - 1]
            i -= 1
        self._board[i] = item

    def _remove_by_code(self, code):
        """Xóa phần tử có mã code khỏi self._board (dịch các phần tử sau lên 1 bậc)."""
        for i in range(len(self._board)):
            if self._board[i][1] == code:
                self._board.pop(i)
                return

    def add(self, code, rating):
        """Thêm shop mới với điểm rating (0 đến 5); trả về thông báo."""
        norm_code = normalize(code)
        # Kiểm tra theo đúng thứ tự yêu cầu: mã -> điểm -> trùng
        if not is_valid_code(norm_code):
            return f"Mã không hợp lệ: {norm_code}"
        if not _is_valid_rating(rating):
            return f"Điểm không hợp lệ: {rating}"
        if norm_code in self._ratings:
            return f"Shop đã có: {norm_code}"

        self._ratings[norm_code] = rating
        self._insert_sorted((rating, norm_code))
        return f"Đã thêm {norm_code}: {rating} sao"

    def update(self, code, rating):
        """Đổi điểm của shop đã có, giữ bảng đúng thứ tự; trả về thông báo."""
        # Kiểm tra điểm trước, rồi mới tra shop
        if not _is_valid_rating(rating):
            return f"Điểm không hợp lệ: {rating}"

        norm_code = normalize(code)
        if norm_code not in self._ratings:
            return f"Không có shop {norm_code}"

        old_rating = self._ratings[norm_code]
        self._remove_by_code(norm_code)
        self._ratings[norm_code] = rating
        self._insert_sorted((rating, norm_code))
        return f"Đã cập nhật {norm_code}: {old_rating} -> {rating} sao"

    def top(self, k):
        """List k dòng đầu bảng dạng "1. SL103 4.9 sao"; k <= 0 trả về []."""
        if k <= 0:
            return []
        limit = min(k, len(self._board))
        return [
            f"{i + 1}. {self._board[i][1]} {self._board[i][0]} sao"
            for i in range(limit)
        ]

    def rank_of(self, code):
        """Thông báo hạng của shop dạng "SL103 đứng thứ 2/4"."""
        norm_code = normalize(code)
        if norm_code not in self._ratings:
            return f"Không có shop {norm_code}"

        total = len(self._board)
        for i in range(total):
            if self._board[i][1] == norm_code:
                return f"{norm_code} đứng thứ {i + 1}/{total}"


if __name__ == "__main__":
    ranking = SellerRanking()
    for code, rating in (("SL101", 4.6), ("SL102", 4.9), (" sl103 ", 4.6), ("SL1A4", 4.0),
                         ("SL104", 5.3), ("SL101", 3.0), ("SL105", 3.8)):
        print(ranking.add(code, rating))
    print("\n".join(ranking.top(3)))
    print(ranking.update("SL105", 4.95))
    print(ranking.update("SL999", 4.0))
    print(ranking.rank_of("sl103"), "|", ranking.rank_of("SL105"))
    print(ranking.top(0), len(ranking.top(10)))