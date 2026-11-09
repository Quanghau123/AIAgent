# Lấy commit từ branch khác bằng `git cherry-pick`

`git cherry-pick` sao chép thay đổi của một hoặc nhiều commit và tạo commit tương ứng trên branch hiện tại.

## Quy trình cơ bản

Ví dụ: lấy commit từ branch `feature/source` sang branch `develop`.

### 1. Cập nhật thông tin từ remote

```bash
git fetch origin
```

### 2. Chuyển sang branch nhận commit

```bash
git switch develop
```

### 3. Cập nhật branch nhận commit

```bash
git pull origin develop
```

### 4. Tìm mã commit cần lấy

```bash
git log --oneline origin/feature/source
```

### 5. Cherry-pick commit

```bash
git cherry-pick <COMMIT_SHA>
```

Ví dụ:

```bash
git cherry-pick a1b2c3d
```

### 6. Đẩy thay đổi lên remote

```bash
git push origin develop
```

## Lấy nhiều commit

### Các commit không liên tiếp

Git áp dụng commit theo đúng thứ tự được liệt kê:

```bash
git cherry-pick <COMMIT_1> <COMMIT_2> <COMMIT_3>
```

### Một khoảng commit liên tiếp

Lấy các commit sau `<COMMIT_DAU>` cho đến và bao gồm `<COMMIT_CUOI>`:

```bash
git cherry-pick <COMMIT_DAU>..<COMMIT_CUOI>
```

Lấy cả `<COMMIT_DAU>` và `<COMMIT_CUOI>`:

```bash
git cherry-pick <COMMIT_DAU>^..<COMMIT_CUOI>
```

## Xử lý conflict

Khi xảy ra conflict:

1. Mở và sửa các file bị conflict.
2. Kiểm tra trạng thái:

   ```bash
   git status
   ```

3. Stage các file đã xử lý:

   ```bash
   git add <FILE_PATH>
   ```

4. Tiếp tục cherry-pick:

   ```bash
   git cherry-pick --continue
   ```

## Hủy cherry-pick

Hủy toàn bộ quá trình và khôi phục trạng thái trước khi bắt đầu:

```bash
git cherry-pick --abort
```

## Bỏ qua commit đang lỗi

Chỉ dùng khi đang cherry-pick nhiều commit và chắc chắn không cần commit đang gây lỗi:

```bash
git cherry-pick --skip
```

## Cherry-pick nhưng chưa tạo commit ngay

Áp dụng thay đổi vào working tree và staging area để kiểm tra hoặc chỉnh sửa trước khi commit:

```bash
git cherry-pick --no-commit <COMMIT_SHA>
```

Sau khi kiểm tra:

```bash
git commit -m "Apply changes from <COMMIT_SHA>"
```

> [!IMPORTANT]
> Trước khi cherry-pick, hãy commit hoặc stash các thay đổi hiện tại và xác nhận đang đứng trên đúng branch nhận commit.

> [!NOTE]
> Cherry-pick tạo commit mới với SHA mới. Nếu cần tích hợp toàn bộ lịch sử của một branch, hãy cân nhắc dùng `git merge` hoặc `git rebase` thay vì cherry-pick từng commit.
