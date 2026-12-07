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
2. Khảo sát cấu trúc thư mục, base classes, persistence và exception wrapper của dự án hiện tại qua `skills/ops-project-discovery/SKILL.md`.
3. Điền **Project Binding Section** tại đầu `rules/architecture.md` (hoặc file rule cục bộ của dự án) theo mẫu cụ thể sau:

```markdown
- BaseController: AppBaseController
- DbContext / UoW: AppDbContext / IUnitOfWork
- MessageProvider: Messages<T>
- GlobalExceptionHandler: ApiExceptionMiddleware
```

4. Xác nhận danh sách lệnh cho phép chạy tự động (`dotnet build`, `dotnet test`, `git status`) và kiểm tra `git status -s` sạch trước khi bắt đầu task đầu tiên.
5. **Local Customization Layer (Không sửa plugin core)**:
   - Khi dự án đích cần rule riêng, override convention, hoặc template bổ sung, lưu tại `.aiagent/custom/` (ví dụ `.aiagent/custom/rules.md` cho team, hoặc `.aiagent/custom/personal.local.md` được gitignore cho cá nhân) và khai báo con trỏ trong `AGENTS.md` của repo đích.
   - Tuyệt đối không sửa trực tiếp vào thư mục cài đặt plugin `aiagent` để khi nâng cấp phiên bản plugin không bị mất cấu hình riêng.

## Done when:
- Project Binding Context đã được xác nhận với tên class thực tế của dự án và cấu hình cấp quyền tự động đã hoàn tất.

## Next step:
- Sẵn sàng nhận yêu cầu kỹ thuật đầu tiên thông qua `aiagent-flow`.
