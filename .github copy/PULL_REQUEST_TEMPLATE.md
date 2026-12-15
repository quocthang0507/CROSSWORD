## Mô tả thay đổi

<!-- Tóm tắt ngắn gọn thay đổi và mục tiêu/task liên quan -->

## Loại thay đổi

- [ ] Tính năng mới (`feat`)
- [ ] Sửa lỗi (`fix`)
- [ ] Tái cấu trúc / tối ưu (`refactor` / `perf`)
- [ ] Bảo mật / cấu hình (`security` / `chore`)
- [ ] Tài liệu (`docs`)

## Danh sách kiểm tra trước khi merge

- [ ] Tuân thủ `CONSTRAINTS.md` và chạy `node scripts/floor-guard.mjs --base origin/main` (kết quả `clean`).
- [ ] Không gán cứng tham số vận hành hoặc bí mật (dùng `DynamicConfigService`, chạy kiểm tra không lộ khóa).
- [ ] Backend (`src/backend`): `ruff check .`, `ruff format --check .`, `mypy app`, `pytest -q` PASS.
- [ ] AI Copilot (`src/ai_copilot`): `ruff check .`, `ruff format --check .`, `mypy app`, `pytest -q` PASS.
- [ ] Frontend & Widget (`src/frontend`, `src/widget`): `lint`, `typecheck`, `test`, `build`, `size-limit` PASS.
- [ ] Nếu sửa UI: đã đọc `PRODUCT.md`, `DESIGN.md`, `craft-floor.md` và chạy `sh .agent/skills/impeccable/scripts/impeccable detect --json --changed` (kết quả `[]`).
- [ ] Nếu thay đổi CSDL: migration Alembic có đủ `upgrade` / `downgrade` tường minh.
- [ ] Nếu thay đổi trong `skills/`, `agents/`, `.claude/`, `.gemini/`, `.agent(s)/`, `.opencode/`: đã chạy `python3 scripts/dev/ai_tooling_lock.py write` và `check` khớp.
