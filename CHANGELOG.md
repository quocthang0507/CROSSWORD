# Changelog

## v1.1.0 (2026-12-15)

### Sửa lỗi
- **Quản lý câu hỏi (`ManageWindow`)**: sửa lỗi thiếu import `QPalette` khi highlight hàng dọc trùng/lỗi.
- **Màn hình trình chiếu (`PresenterWindow`)**: sửa lỗi ghi đè biến `base` gây crash khi tô nền ô chữ; bổ sung `refresh_theme()` đồng bộ Light/Dark tức thì và ngắt kết nối signal màn hình khi đóng cửa sổ.
- **Chế độ chơi (`PlayWindow`)**: sửa xung đột phím tắt `Enter` và `←`/`→` khi đang gõ; chuẩn hóa đáp án tiếng Việt kể cả khi người chơi nhập có dấu hoặc khoảng trắng; kiểm tra hoàn thành bộ đề khi bấm **Hiện đáp án**; xử lý an toàn khi nhập rỗng.
- **Hiệu ứng & Âm thanh**: khắc phục trôi vị trí khi rung liên tiếp (`shake_widget`), bắt lỗi widget đã bị xóa khi nháy nền (`flash_background`), tránh rò rỉ thư mục tạm âm thanh và hỗ trợ fallback `_MEIPASS` khi đóng gói.
- **Xử lý chuỗi & Lưu file**: sửa `strip_diacritics` cho `Đ`/`đ`, mở rộng dấu câu hợp lệ trong câu hỏi, ghi file JSON nguyên tử qua `tempfile.NamedTemporaryFile` + `os.replace`.

### Tính năng mới
- **Đoán từ khóa hàng dọc**: cho phép đoán trực tiếp từ khóa cột dọc trong **Ô chữ bí mật**.
- **Thanh công cụ chơi nâng cao**: thêm nút bật/tắt **Âm thanh**, ẩn/hiện **Bàn phím**, **Chơi lại** bộ đề, đếm số gợi ý đã dùng, và giữ nút câu đã giải bấm lại được để xem đáp án.
- **Trình chiếu**: hiển thị tiến độ giải, từ khóa bí mật dạng ẩn, và phần trăm zoom ngay trên thanh tiêu đề trình chiếu.
- **Quản lý câu hỏi**: cảnh báo thay đổi chưa lưu khi thoát (`Save`/`Discard`/`Cancel`), tìm kiếm câu hỏi, xem trước từ khóa hàng dọc, nút **Đánh số hàng dọc 1..N**, **Nhập/Xuất JSON** bộ đề (làm sạch tên file xuất và giới hạn file nhập 2 MiB), tự tạo đáp án không dấu và xem trước chỉ số ký tự trong `QuestionDialog`.
- **Tùy chỉnh**: lưu `is_dark` và `sound_enabled` trong `settings.json`, hiển thị số bộ đề & câu hỏi tại màn hình chọn chế độ.

### Nâng cấp UI & Accessibility
- Tách `VirtualKeyboardWidget` và `SecretWordView` thành widget độc lập trong `crossword_app/ui/widgets/`.
- Nâng cấp bảng màu Light/Dark với token ngữ nghĩa (`success`, `error`, `warning`, `info`, `muted`) đạt chuẩn tương phản WCAG AA (≥ 4.5:1), thêm focus ring cho bàn phím, tooltip/tên truy cập (`AccessibleName`), và trạng thái rỗng rõ ràng.

### Kiểm thử & CI/CD
- Bổ sung bộ unit test `tests/test_core.py` (13 test case cho xử lý chuỗi, layout, validate, repository, settings, `PuzzleService`).
- Thêm `.github/workflows/ci.yml` (compile, unit test, PyQt6 headless smoke check) và tích hợp bước chạy test vào `.github/workflows/release.yml`.

## v1.0.4
- Các bản phát hành trước đó trên Windows, Linux và macOS.
