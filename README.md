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
- Bấm số thứ tự ở cột trái để chọn câu (câu đã giải xong vẫn bấm lại được để xem câu hỏi và đáp án hiển thị).
- Nhập đáp án vào ô (**không dấu hoặc có dấu** đều được tự chuẩn hóa) rồi bấm **Trả lời** hoặc nhấn `Enter`.
- Khi trả lời đúng, hàng ngang sẽ hiện đáp án (có dấu). Cột dọc “Ô chữ bí mật” cũng được mở dần.

### Gợi ý theo ô & Đoán từ khóa
- Bấm **Gợi ý 1 ô** rồi click vào ô chưa mở bất kỳ trong grid để mở 1 ký tự (bấm `Esc` hoặc bấm lại nút để hủy).
- Bấm **Đoán từ khóa** ở mục **Ô chữ bí mật** để trả lời nhanh toàn bộ cột dọc.
- Có nút **Âm thanh**, **Bàn phím**, **Chơi lại** ngay trên thanh công cụ.

### Bàn phím ảo
- Bên phải có bàn phím QWERTY để nhập nhanh.
- Có thể ẩn/hiện nhanh bằng nút **Bàn phím** hoặc phím tắt `Ctrl+K`.

### Phím tắt
- `Enter`: Trả lời
- `Esc`: Hủy chế độ gợi ý (nếu đang bật) hoặc xóa nhanh nội dung đang nhập
- `Ctrl+K`: Ẩn/hiện bàn phím ảo
- `↑/↓/←/→`: Chuyển câu trước / câu kế (`←/→` hoạt động khi ô nhập trống hoặc không focus)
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

- Tạo/sửa/xóa **Bộ đề** và **Câu hỏi**, có tìm kiếm nhanh câu hỏi và xem trước **Từ khóa hàng dọc**.
- Tự động tạo đáp án không dấu từ hiển thị có dấu, xem trước chỉ số từng ký tự và kiểm tra hợp lệ ngay trong hộp thoại.
- Có nút **Đánh số hàng dọc 1..N**, **Nhập JSON** / **Xuất JSON** bộ đề, và cảnh báo thay đổi chưa lưu khi đóng cửa sổ.
- Có kiểm tra và highlight ngay các vấn đề liên quan `vertical_row` (trùng/thiếu/không hợp lệ) để tránh lỗi khi ghép cột dọc.

## Giao diện

- Có nút **Sáng/Tối** để đổi theme; trạng thái theme (`is_dark`) và âm thanh (`sound_enabled`) được lưu tự động trong `settings.json`.
- Áp dụng bảng màu tương phản chuẩn WCAG AA (≥ 4.5:1), thông báo trạng thái theo ngữ nghĩa (thành công, lỗi, cảnh báo, gợi ý), focus ring rõ ràng khi điều hướng bàn phím, và thông báo hướng dẫn khi chưa có bộ đề.
- UI tự co giãn theo kích thước cửa sổ; grid nằm trong vùng scroll khi nội dung lớn.

## Kiểm thử (Testing)

```bash
python -m py_compile main.py crossword_app/*.py crossword_app/**/*.py tests/*.py
python -m unittest discover -s tests -v
```

## Đóng gói & Phát hành (Release)

- Khi đẩy tag có tiền tố `v*` (ví dụ `v1.1.0`), workflow [`.github/workflows/release.yml`](.github/workflows/release.yml) tự động chạy bộ test kiểm tra, sau đó build bản phát hành bằng PyInstaller cho **Windows**, **Linux**, và **macOS (.app)** rồi tạo GitHub Release.
- Pull request và push lên `main` được kiểm tra tự động qua [`.github/workflows/ci.yml`](.github/workflows/ci.yml) (compile, unit test, và smoke test PyQt6 headless).

Xem chi tiết lịch sử thay đổi tại [CHANGELOG.md](CHANGELOG.md).
