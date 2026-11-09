# Khởi tạo Git Flow và kiểm tra remote

Dùng hướng dẫn này chỉ khi repository và nhóm phát triển đã chọn Git Flow. Nhiều dự án dùng trunk-based development hoặc quy ước branch khác.

## Pre-check

1. Chạy `git status --short` và xử lý hoặc lưu các thay đổi đang dang dở.
2. Xem remote hiện có bằng `git remote -v`.
3. Xác nhận branch chính và branch phát triển theo quy ước repository.

## Khởi tạo

```bash
git flow init
```

Trả lời các câu hỏi bằng tên branch đã được nhóm xác nhận, không sao chép tên branch từ một dự án khác.

## Verify

```bash
git branch --show-current
git remote -v
git config --get-regexp '^gitflow\.' || true
```

Trước khi thêm, đổi hoặc xóa remote, cần explicit confirmation từ người sở hữu repository vì remote sai có thể gửi mã nguồn đến đích không mong muốn.
