# Ô chữ bí mật

Ứng dụng ô chữ (PyQt6) gồm 2 chế độ:
- **Chơi ngay**: giải ô chữ theo từng hàng ngang, đồng thời mở dần **ô chữ bí mật** theo cột dọc.
- **Quản lý câu hỏi**: tạo/sửa/xóa bộ đề và câu hỏi, có kiểm tra dữ liệu trước khi lưu.

## Cài đặt & chạy

```bash
pip install -r requirements.txt
python main.py
```

## Dữ liệu câu hỏi (JSON)

- Khi chạy **source/dev**: dùng file [data/puzzles.json](data/puzzles.json).
- Khi chạy bản **đóng gói (exe/app)**: app tự chọn đường dẫn ghi được:
  - Windows: `%APPDATA%\Crossword\puzzles.json`
  - macOS: `~/Library/Application Support/Crossword/puzzles.json`
  - Linux: `~/.local/share/Crossword/puzzles.json`

Cấu trúc chính:
- `sets[]`: danh sách bộ đề
- `questions[]`: danh sách câu hỏi trong bộ đề

Mỗi câu hỏi có các trường quan trọng:
- `clue`: nội dung gợi ý/câu hỏi
- `answer_plain`: đáp án **không dấu** để nhập (A–Z), ví dụ `VIXULY`
- `answer_display`: đáp án **có dấu** để hiển thị, ví dụ `VI XỬ LÝ`
- `vertical_row`: số thứ tự hàng (1-based) để ghép thành cột dọc
- `vertical_letter_index`: vị trí ký tự (1-based) trong đáp án hàng ngang dùng cho cột dọc

Lưu ý: app có bước validate khi đọc và khi lưu để chặn ký tự đặc biệt không hợp lệ.

## Chế độ “Chơi ngay”

### Cách chơi
- Chọn **Bộ đề**.
- Bấm số thứ tự ở cột trái để chọn câu.
- Nhập đáp án vào ô (không dấu) rồi bấm **Trả lời** (hoặc nhấn Enter).
- Khi trả lời đúng, hàng ngang sẽ hiện đáp án (có dấu). Cột dọc “Ô chữ bí mật” cũng được mở dần.

### Gợi ý theo ô bất kỳ
- Bấm **Gợi ý 1 ô** rồi click vào bất kỳ ô chữ nào trong grid để mở 1 ký tự.

### Bàn phím ảo
- Bên phải có bàn phím QWERTY để nhập nhanh.
- Có thể ẩn/hiện nhanh bằng phím tắt.

### Phím tắt
- `Enter`: Trả lời
- `Esc`: Xóa nhanh nội dung đang nhập
- `Ctrl+K`: Ẩn/hiện bàn phím ảo
- `↑/↓/←/→`: Chuyển câu trước / câu kế
- `Ctrl +` / `Ctrl -`: Phóng to / thu nhỏ (cả ô chữ và chữ)

### Trình chiếu (màn hình phụ)
- Bấm **Trình chiếu** để mở cửa sổ trình chiếu trên **màn hình thứ 2** (nếu có).
- Cửa sổ trình chiếu chỉ hiển thị:
  - Grid ô chữ
  - Câu hỏi hiện tại
  - Nội dung “đáp án/gợi ý” hiện tại
  - Ô chữ bí mật (cột dọc)
- Có nút **Thoát** và phím `Esc` để đóng cửa sổ trình chiếu.
- Có nút `+`/`-` và `Ctrl +`/`Ctrl -` để zoom ngay trên màn hình phụ.

## Chế độ “Quản lý câu hỏi”

- Tạo/sửa/xóa **Bộ đề** và **Câu hỏi**.
- Khi thêm câu hỏi, app có thể tự gợi ý `vertical_row` tiếp theo để nhập nhanh.
- Có kiểm tra và highlight ngay các vấn đề liên quan `vertical_row` (trùng/thiếu/không hợp lệ) để tránh lỗi khi ghép cột dọc.

## Giao diện

- Có nút **Sáng/Tối** để đổi theme.
- UI tự co giãn theo kích thước cửa sổ; grid nằm trong vùng scroll khi nội dung lớn.
