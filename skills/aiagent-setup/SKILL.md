---
name: aiagent-setup
description: Khởi tạo nhanh cấu hình Project Binding và cấp quyền chạy mượt mà cho AIAgent trong dự án hiện tại.
---

# AIAgent Setup & Project Binding

Khởi tạo và cấu hình nhanh môi trường làm việc cho AIAgent trong dự án hiện tại.

## Cách sử dụng

- **Trên Codex**: Gõ `$aiagent:aiagent-setup` hoặc `Cấu hình aiagent cho dự án này`.
- **Trên Claude Code**: Gõ `/aiagent:aiagent-setup` (hoặc dạng ngắn `/aiagent-setup`).
- **Trên Antigravity**: Gõ `/aiagent-setup` hoặc `Dùng skill aiagent-setup cho dự án này`.

## Các bước thực hiện

1. Đọc hướng dẫn tích hợp tại `docs/QUICKSTART_INTEGRATION.md`.
2. Kiểm tra cấu trúc thư mục dự án hiện tại qua `skills/ops-project-discovery/SKILL.md`.
3. Nhắc nhở cấu hình Project Binding Section trong `rules/architecture.md` (BaseController, DbContext/UoW, MessageProvider, ExceptionHandler).

## Done when:
- Project Binding Context đã được xác nhận và cấu hình cấp quyền tự động đã hoàn tất.

## Next step:
- Sẵn sàng nhận yêu cầu kỹ thuật đầu tiên thông qua `aiagent-flow`.
