# Lấy commit từ branch khác bằng `git cherry-pick`

`git cherry-pick` sao chép thay đổi của commit được chọn và tạo commit mới trên branch hiện tại.

## Pre-check

1. Xác nhận repository, branch nhận và SHA commit nguồn bằng `git status --short` và `git log --oneline`.
2. Đảm bảo working tree sạch hoặc các thay đổi hiện tại đã được commit/stash có chủ đích.
3. Đọc diff commit trước khi áp dụng: `git show --stat <commit-sha>`.
4. Lấy explicit confirmation trước khi cherry-pick vào branch dùng chung hoặc trước khi push.

## Thực hiện

```bash
git fetch <remote-name>
git switch <target-branch>
git pull --ff-only <remote-name> <target-branch>
git cherry-pick <commit-sha>
```

Có thể áp dụng nhiều commit theo thứ tự bằng `git cherry-pick <sha-1> <sha-2>`. Khi conflict, giải quyết đúng convention của repository, stage từng file và chạy `git cherry-pick --continue`.

## Recovery

- Hủy toàn bộ thao tác đang dở: `git cherry-pick --abort`.
- Bỏ qua một commit trong chuỗi chỉ khi owner xác nhận commit đó không cần thiết: `git cherry-pick --skip`.
- Dùng `git cherry-pick --no-commit <commit-sha>` khi cần review kết quả trước khi tạo commit.

## Verify

```bash
git status
git log --oneline -n 5
git show --stat HEAD
```

Chỉ push sau khi review diff, chạy kiểm tra phù hợp và có confirmation cho remote/branch đích.
