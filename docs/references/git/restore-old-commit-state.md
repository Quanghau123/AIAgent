# Hoàn tác về trạng thái của commit cũ

Ưu tiên tạo commit hoàn tác mới thay vì viết lại lịch sử đã chia sẻ. Chỉ dùng reset hoặc force push khi chủ repository đã xác nhận rõ phạm vi và ảnh hưởng.

## Pre-check

1. Xác nhận branch đích, commit mốc và repository bằng `git status`, `git branch --show-current` và `git log --oneline`.
2. Lưu hoặc commit các thay đổi chưa commit.
3. Đọc phạm vi thay đổi bằng `git diff --stat <target-commit> HEAD`.
4. Lấy explicit confirmation trước khi tạo revert, cập nhật remote hoặc dùng thao tác viết lại lịch sử.

## Tạo patch hoàn tác có thể review

```bash
git diff --binary <target-commit> HEAD | git apply -R
git diff --stat
git add -A
git commit -m "Revert branch to <target-commit> state"
```

Cách này tạo commit mới, giữ lịch sử và cho phép review trước khi gửi lên remote.

## Recovery

Nếu patch tạo thay đổi không mong muốn trước khi commit:

```bash
git restore --staged .
git restore .
```

Chỉ dùng `git reset --hard` sau khi xác nhận không còn thay đổi cần giữ; thao tác này phá hủy working tree chưa commit.

## Verify

```bash
git status
git diff --stat <target-commit> HEAD
git log --oneline -n 5
```

Push chỉ sau khi Verify kết quả và có confirmation cho branch/remote đích.
